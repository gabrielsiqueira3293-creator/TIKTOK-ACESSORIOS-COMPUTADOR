#!/usr/bin/env python3
"""Raio-X de um vídeo antes da Genjutsu.

Mede o vídeo quadro a quadro e entrega:
  tecnico.json      duração, tamanho, fps, áudio
  folha.png         1 quadro por segundo, com o tempo escrito
  movimento.csv     por quadro: tempo, mudança em relação ao anterior, nitidez
  relatorio.md      trechos de câmera, cortes, viradas rápidas e quadros-chave sugeridos
  quadros_chave/    o quadro mais nítido de cada trecho, em tamanho cheio

Uso: python3 raio_x.py <video> <pasta_saida>
Precisa de: ffmpeg/ffprobe, numpy, pillow, opencv-python-headless.
Os números são candidatos: sempre confira olhando a folha.png.
"""
import json, subprocess, sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONTES = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
          "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
          "C:/Windows/Fonts/arialbd.ttf"]


def fonte(tam):
    for f in FONTES:
        if Path(f).exists():
            return ImageFont.truetype(f, tam)
    return ImageFont.load_default()


def sonda(video):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                          "format=duration:stream=codec_type,width,height,r_frame_rate,nb_frames,sample_rate",
                          "-of", "json", video], capture_output=True, text=True, check=True).stdout
    d = json.loads(out)
    v = next(s for s in d["streams"] if s["codec_type"] == "video")
    a = [s for s in d["streams"] if s["codec_type"] == "audio"]
    num, den = v["r_frame_rate"].split("/")
    return {"duracao_s": round(float(d["format"]["duration"]), 3), "largura": v["width"], "altura": v["height"],
            "fps": round(int(num) / int(den), 3), "tem_audio": bool(a)}


def quadros_pequenos(video, largura=160):
    """Lê o vídeo inteiro, pequeno e colorido, direto do ffmpeg."""
    info = sonda(video)
    alt = int(round(info["altura"] * largura / info["largura"] / 2) * 2)
    cmd = ["ffmpeg", "-v", "error", "-i", video, "-vf", f"scale={largura}:{alt}", "-f", "rawvideo",
           "-pix_fmt", "bgr24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    q = np.frombuffer(raw, np.uint8).reshape(-1, alt, largura, 3)
    return q, info


def _residuo(a, b, janela):
    """Quanto o quadro b NÃO se explica pelo quadro a deslocado (0 = igual, 1 = nada a ver)."""
    (dx, dy), _ = cv2.phaseCorrelate(a, b, janela)
    h, w = a.shape
    aw = cv2.warpAffine(a, np.float32([[1, 0, dx], [0, 1, dy]]), (w, h), borderMode=cv2.BORDER_REFLECT)
    m = 8
    A, B = aw[m:-m, m:-m], b[m:-m, m:-m]
    A = (A - A.mean()) / (A.std() + 1e-6); B = (B - B.mean()) / (B.std() + 1e-6)
    return 1 - float((A * B).mean())


def medir(q, fps):
    cinza = np.array([cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in q]).astype(np.float32)
    janela = cv2.createHanningWindow((cinza.shape[2], cinza.shape[1]), cv2.CV_32F)
    hist = []
    for f in q:
        h = cv2.calcHist([cv2.cvtColor(f, cv2.COLOR_BGR2HSV)], [0, 1, 2], None, [8, 4, 4], [0, 180, 0, 256, 0, 256])
        cv2.normalize(h, h); hist.append(h)
    linhas = []
    for i in range(len(q)):
        nit = float(cv2.Laplacian(cinza[i].astype(np.uint8), cv2.CV_64F).var())
        if i == 0:
            mud = res = hd = 0.0
        else:
            mud = float(np.mean(np.abs(cinza[i] - cinza[i - 1])) / 255)
            res = _residuo(cinza[i - 1], cinza[i], janela)
            hd = float(cv2.compareHist(hist[i - 1], hist[i], cv2.HISTCMP_BHATTACHARYYA))
        linhas.append((i / fps, mud, nit, res, hd))
    return linhas


def eventos(linhas, fps):
    """Viradas rápidas (vários quadros borrados e mexendo), cortes secos e saltos de cor.

    Corte seco = num único quadro a imagem deixa de se explicar pelo quadro anterior (resíduo)
    E as cores mudam de uma vez (histograma), os dois muito acima dos vizinhos.
    Só o histograma pular = salto de cor/exposição (comum na compressão do WhatsApp), não é corte.
    """
    t = np.array([l[0] for l in linhas]); mud = np.array([l[1] for l in linhas]); nit = np.array([l[2] for l in linhas])
    res = np.array([l[3] for l in linhas]); hd = np.array([l[4] for l in linhas])
    base_nit = np.median(nit)
    base_mud = np.median(mud[1:]) if len(mud) > 1 else 0
    borrado = nit < 0.45 * base_nit
    mexendo = mud > max(3.5 * base_mud, 0.035)
    ev = []
    janela = (borrado | mexendo).astype(int)
    janela = np.convolve(janela, np.ones(3, int), "same") >= 2
    i = 0
    while i < len(janela):
        if janela[i]:
            j = i
            while j + 1 < len(janela) and janela[j + 1]:
                j += 1
            if (j - i + 1) / fps >= 0.2:
                ev.append({"tipo": "virada rápida", "inicio": round(t[i], 2), "fim": round(t[j], 2)})
            i = j + 1
        else:
            i += 1
    # junta viradas separadas por menos de 0,3 s (é o mesmo movimento)
    juntas = []
    for e in ev:
        if juntas and e["inicio"] - juntas[-1]["fim"] < 0.3:
            juntas[-1]["fim"] = e["fim"]
        else:
            juntas.append(e)
    ev = juntas
    for k in range(3, len(res) - 3):
        vr = np.median(np.r_[res[k - 3:k], res[k + 1:k + 4]]); vh = np.median(np.r_[hd[k - 3:k], hd[k + 1:k + 4]])
        pula_res = res[k] >= 0.2 and res[k] >= 2.5 * max(vr, 1e-3)
        pula_cor = hd[k] >= 0.15 and hd[k] >= 2.5 * max(vh, 1e-3)
        if pula_res and pula_cor:
            ev.append({"tipo": "CORTE SECO", "inicio": round(t[k], 2), "fim": round(t[k], 2)})
        elif pula_cor and hd[k] >= 0.2:
            ev.append({"tipo": "salto de cor/exposição (não é corte)", "inicio": round(t[k], 2), "fim": round(t[k], 2), "so_aviso": True})
    return sorted(ev, key=lambda e: e["inicio"]), nit


def _homografia(a, b):
    orb = cv2.ORB_create(1500)
    ga = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY); gb = cv2.cvtColor(b, cv2.COLOR_BGR2GRAY)
    ka, da = orb.detectAndCompute(ga, None); kb, db = orb.detectAndCompute(gb, None)
    if da is None or db is None or len(ka) < 10 or len(kb) < 10:
        return None, 0
    pares = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(da, db)
    if len(pares) < 10:
        return None, 0
    pa = np.float32([ka[m.queryIdx].pt for m in pares]); pb = np.float32([kb[m.trainIdx].pt for m in pares])
    H, masc = cv2.findHomography(pa, pb, cv2.RANSAC, 4.0)
    return H, (int(masc.sum()) if masc is not None else 0)


def mesma_posicao(a, b, minimo=25):
    """Dois quadros mostram o mesmo lugar? Conta pontos que casam numa homografia."""
    orb = cv2.ORB_create(1500)
    ga = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY); gb = cv2.cvtColor(b, cv2.COLOR_BGR2GRAY)
    ka, da = orb.detectAndCompute(ga, None); kb, db = orb.detectAndCompute(gb, None)
    if da is None or db is None or len(ka) < 10 or len(kb) < 10:
        return False, 0
    pares = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(da, db)
    if len(pares) < 10:
        return False, 0
    pa = np.float32([ka[m.queryIdx].pt for m in pares]); pb = np.float32([kb[m.trainIdx].pt for m in pares])
    _, masc = cv2.findHomography(pa, pb, cv2.RANSAC, 4.0)
    n = int(masc.sum()) if masc is not None else 0
    return n >= minimo, n


def trechos(ev, dur):
    pontos, ini = [], 0.0
    for e in ev:
        if e.get("so_aviso"):
            continue
        if e["inicio"] - ini >= 0.5:
            pontos.append((ini, e["inicio"]))
        ini = e["fim"]
    if dur - ini >= 0.5:
        pontos.append((ini, dur))
    return pontos


def quadro(video, t, largura=360):
    png = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1",
                          "-vf", f"scale={largura}:-2", "-f", "image2pipe", "-vcodec", "png", "-"],
                         capture_output=True, check=True).stdout
    return cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_COLOR)


def mais_nitido(nit, fps, a, b):
    ia, ib = int((a + 0.3) * fps), int((b - 0.3) * fps)
    if ib <= ia:
        ia, ib = int(a * fps), max(int(a * fps) + 1, int(b * fps))
    ib = min(ib, len(nit))
    return (ia + int(np.argmax(nit[ia:ib]))) / fps


def mais_aberto(video, grupo, nit, fps, passo=0.5):
    """Dentro de uma posição: o quadro nítido mais aberto (mais ambiente à vista) e o quanto a câmera se aproxima.

    Mede a escala entre amostras vizinhas (0,5 s) e acumula; assim acompanha zooms grandes
    que não casam direto com um quadro só. Retorna (t_aberto, t_mais_perto, quanto_mais_perto).
    """
    tempos = []
    for a, b in grupo:
        t = a + 0.2
        while t < b - 0.2:
            tempos.append(round(t, 2)); t += passo
    if len(tempos) < 2:
        t = mais_nitido(nit, fps, *grupo[0])
        return t, t, 1.0
    quadros = [quadro(video, t, 480) for t in tempos]
    esc = [1.0]
    for i in range(1, len(tempos)):
        H, n = _homografia(quadros[i - 1], quadros[i])  # leva o quadro anterior para o atual
        f = float(np.sqrt(abs(np.linalg.det(H[:2, :2])))) if H is not None and n >= 25 else 1.0
        if not (0.6 < f < 1.6):
            f = 1.0  # elo duvidoso (borrão, mão na frente): não conta
        esc.append(esc[-1] * f)  # >1: este quadro mostra a cena maior = câmera mais perto
    nits = np.array([nit[min(int(t * fps), len(nit) - 1)] for t in tempos])
    bons = [i for i in range(len(tempos)) if nits[i] >= np.median(nits)]
    i_aberto = min(bons, key=lambda i: esc[i])
    i_perto = max(range(len(tempos)), key=lambda i: esc[i])
    return tempos[i_aberto], tempos[i_perto], esc[i_perto] / esc[i_aberto]


def juntar_posicoes(video, tr, nit, fps):
    """Junta trechos vizinhos que mostram o mesmo lugar (a câmera só balançou entre eles)."""
    grupos = [[seg] for seg in tr]
    k = 0
    while k < len(grupos) - 1:
        ta = mais_nitido(nit, fps, *grupos[k][-1]); tb = mais_nitido(nit, fps, *grupos[k + 1][0])
        igual, _ = mesma_posicao(quadro(video, ta), quadro(video, tb))
        if igual:
            grupos[k] += grupos.pop(k + 1)
        else:
            k += 1
    return grupos


def folha(video, saida, dur, colunas=6):
    pasta = Path(saida).parent / "_folha"; pasta.mkdir(exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", "fps=1,scale=240:-2", str(pasta / "f_%03d.png"), "-y"], check=True)
    arqs = sorted(pasta.glob("f_*.png"))
    ims = [Image.open(a).convert("RGB") for a in arqs]
    w, h = ims[0].size; lin = (len(ims) + colunas - 1) // colunas
    tela = Image.new("RGB", (colunas * w, lin * h), (0, 0, 0)); d = ImageDraw.Draw(tela); f = fonte(22)
    for k, im in enumerate(ims):
        x, y = (k % colunas) * w, (k // colunas) * h
        tela.paste(im, (x, y)); rot = f"{k:.0f}s"  # quadro k = segundo k (fps=1 começa em 0)
        d.rectangle((x, y, x + 58, y + 30), fill=(0, 0, 0)); d.text((x + 6, y + 3), rot, fill=(255, 214, 0), font=f)
    tela.save(saida)
    for a in arqs:
        a.unlink()
    pasta.rmdir()


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    video, out = sys.argv[1], Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    q, info = quadros_pequenos(video)
    fps = info["fps"]
    linhas = medir(q, fps)
    (out / "tecnico.json").write_text(json.dumps(info, indent=2, ensure_ascii=False))
    with open(out / "movimento.csv", "w") as fh:
        fh.write("tempo_s,mudanca,nitidez,residuo,salto_cor\n")
        for t, m, n, r_, h_ in linhas:
            fh.write(f"{t:.3f},{m:.4f},{n:.1f},{r_:.4f},{h_:.4f}\n")
    ev, nit = eventos(linhas, fps)
    tr = trechos(ev, info["duracao_s"])
    grupos = juntar_posicoes(video, tr, nit, fps)
    (out / "quadros_chave").mkdir(exist_ok=True)
    chaves = []
    for n_p, grupo in enumerate(grupos, 1):
        tk, t_perto, zoom = mais_aberto(video, grupo, nit, fps)
        arq = out / "quadros_chave" / f"posicao{n_p}_{tk:05.2f}s.png"
        subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{tk:.3f}", "-i", video, "-frames:v", "1", str(arq), "-y"], check=True)
        chaves.append((n_p, grupo, tk, arq.name, t_perto, zoom))
    folha(video, str(out / "folha.png"), info["duracao_s"])
    r = [f"# Raio-X de {Path(video).name}", "",
         f"- Duração: {info['duracao_s']} s · {info['largura']}×{info['altura']} · {fps} fps · áudio: {'sim' if info['tem_audio'] else 'NÃO'}"]
    if min(info["largura"], info["altura"]) < 720:
        r.append(f"- ATENÇÃO: resolução baixa ({min(info['largura'], info['altura'])}p). Provável vídeo comprimido (WhatsApp). Peça o arquivo original.")
    if info["duracao_s"] > 30:
        r.append("- ATENÇÃO: passa de 30 s. A Genjutsu aceita de 4 a 30 s: divida em partes.")
    if info["duracao_s"] < 4:
        r.append("- ATENÇÃO: menos de 4 s. A Genjutsu exige no mínimo 4 s.")
    r += ["", "## Eventos de câmera (candidatos, confira na folha.png)", ""]
    r += [f"- {e['tipo']}: {e['inicio']} s" + (f" a {e['fim']} s" if e["fim"] != e["inicio"] else "") for e in ev] or ["- Nenhum: uma tomada só, sem virada rápida."]
    r += ["", "## Posições de câmera e quadros-chave sugeridos", "",
          "Cada posição = um lugar diferente para onde a câmera aponta. Uma placa por posição, mais uma para cada close forte avisado abaixo (se mostrar ambiente que o quadro-chave não mostra).", ""]
    for n, grupo, tk, nome, t_perto, zoom in chaves:
        faixas = " + ".join(f"{a:.2f}–{b:.2f} s" for a, b in grupo)
        r.append(f"- Posição {n}: {faixas} → quadro-chave {tk:.2f} s (`quadros_chave/{nome}`)")
        if zoom >= 1.4:
            r.append(f"  - a câmera chega {zoom:.1f}× mais perto (≈ {t_perto:.2f} s). Se esse close mostra parte do ambiente "
                     f"que não está no quadro-chave, faça também uma placa desse momento (veja references/modos/cenario.md, Parada 1).")
    (out / "relatorio.md").write_text("\n".join(r) + "\n")
    print("\n".join(r))


if __name__ == "__main__":
    main()
