#!/usr/bin/env python3
"""Confere o vídeo gerado pela Genjutsu contra o original, antes de mostrar para a pessoa.

Uso: python3 comparar.py <original.mp4> <gerado.mp4> <pasta_saida> [--telas telas.json] [--inicio S]

  --inicio S  use no TESTE: o "original" é o trecho cortado e S é onde o trecho começa no vídeo
              inteiro (os tempos do telas.json são do vídeo inteiro e serão deslocados).
  --video-inteiro fonte/video.mp4   (no TESTE) pega as viradas de câmera do vídeo inteiro, que
              são mais confiáveis do que as medidas só no trecho.

Gera na pasta:
  lado_a_lado.png    original (esq.) e gerado (dir.) no mesmo segundo, 1 par por segundo
  telas_posN.png     cada tela recortada e endireitada: original em cima, gerado embaixo
  relatorio.md       lista de REPROVADO / ATENÇÃO / OK
Os números ajudam, mas a decisão é olhando as imagens. Nunca entregue com um REPROVADO aberto.
"""
import argparse, json, subprocess, sys
from pathlib import Path

sys.dont_write_bytecode = True  # não sujar a pasta da skill com __pycache__

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import raio_x  # noqa: E402
import restaurar_telas as rt  # noqa: E402


def quadro_em(video, t):
    png = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1",
                          "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True, check=True).stdout
    return cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_COLOR)


def endireitar(img, q, w=480, h=300):
    dst = np.float32([[0, 0], [w - 1, 0], [w - 1, h - 1], [0, h - 1]])
    return cv2.warpPerspective(img, cv2.getPerspectiveTransform(np.float32(q), dst), (w, h))


def _hist_cor(img):
    """Histograma de matiz pesado pela saturação (pixels cinza quase não contam)."""
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
    peso = (hsv[..., 1] / 255) * (hsv[..., 2] > 50)
    h, _ = np.histogram(hsv[..., 0], bins=18, range=(0, 180), weights=peso)
    return h.astype(np.float32), float(peso.mean())


def parecido(a, b):
    """Semelhança entre a tela original (a) e a gerada (b): detalhe, cor e se a gerada está apagada.

    Retorna (nota de 0 a 1, apagada?, detalhes). Nota baixa = conteúdo trocado.
    """
    ga = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY); gb = cv2.cvtColor(b, cv2.COLOR_BGR2GRAY)
    ea = cv2.Canny(ga, 40, 120).mean(); eb = cv2.Canny(gb, 40, 120).mean()
    if gb.std() < 6 or (ea > 2 and eb < 0.15 * ea):
        return 0.0, True, "sem detalhe"
    fa = cv2.GaussianBlur(ga.astype(np.float32), (0, 0), 2); fb = cv2.GaussianBlur(gb.astype(np.float32), (0, 0), 2)
    fa = (fa - fa.mean()) / (fa.std() + 1e-6); fb = (fb - fb.mean()) / (fb.std() + 1e-6)
    detalhe = float((fa * fb).mean())
    ha, na = _hist_cor(a); hb, nb = _hist_cor(b)
    if na < 0.03 and nb < 0.03:
        cor = 1.0  # as duas telas quase sem cor: a cor não decide
    elif min(na, nb) < 0.3 * max(na, nb):
        cor = 0.0  # uma colorida e a outra cinza
    else:
        cor = float(np.corrcoef(ha, hb)[0, 1]) if ha.std() > 0 and hb.std() > 0 else 1.0
    # estrutura quase idêntica = mesmo conteúdo (só a cor/luz mudou); senão a cor também precisa bater
    nota = detalhe if detalhe >= 0.85 else max(0.0, min(detalhe, cor))
    return nota, False, f"detalhe {detalhe:.2f} · cor {cor:.2f}"


def loudness(video):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", video, "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    vals = [ln.split("I:")[1].split("LUFS")[0].strip() for ln in out.splitlines() if " I:" in ln and "LUFS" in ln]
    return float(vals[-1]) if vals else None


def envelope(video, seg=20):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-t", str(seg), "-ac", "1", "-ar", "8000",
                          "-f", "s16le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32)
    if len(x) < 8000:
        return None
    hop = 80  # 10 ms
    e = np.array([np.abs(x[i:i + hop]).mean() for i in range(0, len(x) - hop, hop)])
    return (e - e.mean()) / (e.std() + 1e-6)


def atraso_audio(orig, ger):
    a, b = envelope(orig), envelope(ger)
    if a is None or b is None:
        return None
    n = min(len(a), len(b)); a, b = a[:n], b[:n]
    c = np.correlate(b, a, "full"); lag = int(np.argmax(c)) - (n - 1)
    return lag * 10  # ms; positivo = áudio do gerado atrasado


def folha_pares(orig, ger, dur, saida, por_linha=5, alt=360, deslocar=0.0):
    pares = []
    for t in range(0, int(dur)):
        o = quadro_em(orig, t + 0.5); g = quadro_em(ger, t + 0.5)
        if o is None or g is None:
            continue
        def r(x): return cv2.resize(x, (int(x.shape[1] * alt / x.shape[0]), alt))
        par = np.hstack([r(o), np.full((alt, 4, 3), 255, np.uint8), r(g)])
        rot = f"{t + 0.5 + deslocar:.1f}s"
        cv2.rectangle(par, (0, 0), (18 * len(rot) + 10, 30), (0, 0, 0), -1)
        cv2.putText(par, rot, (5, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 214, 255), 2)
        pares.append(par)
    if not pares:
        return
    w = max(p.shape[1] for p in pares)
    pares = [cv2.copyMakeBorder(p, 6, 6, 6, 6 + w - p.shape[1], cv2.BORDER_CONSTANT, value=(20, 20, 20)) for p in pares]
    linhas = []
    for i in range(0, len(pares), por_linha):
        lin = pares[i:i + por_linha]
        while len(lin) < por_linha:
            lin.append(np.full_like(pares[0], 20))
        linhas.append(np.hstack(lin))
    cv2.imwrite(saida, np.vstack(linhas))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("original"); ap.add_argument("gerado"); ap.add_argument("saida"); ap.add_argument("--telas")
    ap.add_argument("--inicio", type=float, default=0.0)
    ap.add_argument("--video-inteiro")
    a = ap.parse_args()
    out = Path(a.saida); out.mkdir(parents=True, exist_ok=True)
    io, ig = raio_x.sonda(a.original), raio_x.sonda(a.gerado)
    rep, falhas = [f"# Conferência: {Path(a.gerado).name}", ""], 0

    def item(nivel, txt):
        nonlocal falhas
        falhas += nivel == "REPROVADO"
        rep.append(f"- **{nivel}** · {txt}")

    rep += ["## Técnico", ""]
    menor = min(ig["largura"], ig["altura"])
    item("OK" if menor >= 1080 else ("ATENÇÃO" if menor >= 720 else "REPROVADO"),
         f"resolução {ig['largura']}×{ig['altura']} (final pede 1080p; 720p só para teste)")
    item("OK" if abs(ig["fps"] - io["fps"]) < 0.5 else "ATENÇÃO", f"fps {ig['fps']} (original {io['fps']})")
    dd = ig["duracao_s"] - io["duracao_s"]
    item("OK" if abs(dd) < 0.5 else "ATENÇÃO", f"duração {ig['duracao_s']} s (original {io['duracao_s']} s, diferença {dd:+.2f} s)")
    if not ig["tem_audio"]:
        item("REPROVADO", "o gerado veio SEM áudio: rode finalizar.py para devolver o áudio original")
    else:
        lo, lg = loudness(a.original), loudness(a.gerado); atr = atraso_audio(a.original, a.gerado)
        item("OK" if lo is not None and lg is not None and abs(lo - lg) < 1.5 else "ATENÇÃO",
             f"volume {lg} LUFS (original {lo} LUFS)")
        if atr is not None:
            item("OK" if abs(atr) <= 40 else "REPROVADO", f"áudio fora de sincronia em {atr} ms" if abs(atr) > 40 else f"áudio em sincronia ({atr} ms)")

    rep += ["", "## Câmera (cortes e saltos)", "", f"(tempos do vídeo inteiro{'' if not a.inicio else ', trecho começa em ' + str(a.inicio) + ' s'})", ""]
    qg, _ = raio_x.quadros_pequenos(a.gerado)
    evg, _ = raio_x.eventos(raio_x.medir(qg, ig["fps"]), ig["fps"])
    if a.video_inteiro:
        qo, ivi = raio_x.quadros_pequenos(a.video_inteiro)
        evo, _ = raio_x.eventos(raio_x.medir(qo, ivi["fps"]), ivi["fps"])
        dur_g = ig["duracao_s"]
        evo = [dict(e, inicio=round(e["inicio"] - a.inicio, 2), fim=round(e["fim"] - a.inicio, 2)) for e in evo
               if e["fim"] - a.inicio > -0.5 and e["inicio"] - a.inicio < dur_g + 0.5]
    else:
        qo, _ = raio_x.quadros_pequenos(a.original)
        evo, _ = raio_x.eventos(raio_x.medir(qo, io["fps"]), io["fps"])
    T = lambda t: f"{t + a.inicio:.2f} s"
    cortes_o = [e["inicio"] for e in evo if e["tipo"] == "CORTE SECO"]
    novos = [e["inicio"] for e in evg if e["tipo"] == "CORTE SECO" and not any(abs(e["inicio"] - x) < 0.3 for x in cortes_o)]
    usados = set()
    for e in [e for e in evo if e["tipo"] == "virada rápida"]:
        perto = [t for t in novos if e["inicio"] - 1.0 <= t <= e["fim"] + 1.0]
        usados.update(perto)
        if perto:
            item("REPROVADO", f"a virada de câmera {T(e['inicio'])}–{T(e['fim'])} virou CORTE SECO (aos {', '.join(T(t) for t in perto)})")
        else:
            item("OK", f"virada de câmera {T(e['inicio'])}–{T(e['fim'])} continua contínua")
    for t in novos:
        if t not in usados:
            item("REPROVADO", f"CORTE SECO aos {T(t)} que não existe no original (a Genjutsu pulou de câmera)")
    if not novos:
        item("OK", "nenhum corte novo")

    folha_pares(a.original, a.gerado, min(io["duracao_s"], ig["duracao_s"]), str(out / "lado_a_lado.png"), deslocar=a.inicio)
    rep += ["", "## Telas", ""]
    if a.telas:
        cfg = json.loads(Path(a.telas).read_text())
        dur_trecho = min(io["duracao_s"], ig["duracao_s"])
        for p in cfg["posicoes"]:
            ini, fim = p.get("inicio_s"), p.get("fim_s")
            if ini is None:
                tempos = [p["tempo_s"] - a.inicio]
            else:
                ini, fim = max(ini - a.inicio, 0.0), min(fim - a.inicio, dur_trecho)
                if fim - ini < 0.6:
                    continue  # posição fora do trecho
                tempos = list(np.linspace(ini + 0.3, fim - 0.3, 3).round(2))
            tempos = [t for t in tempos if 0 <= t < dur_trecho]
            linhas_img = []
            for t in tempos:
                fo, fg = quadro_em(a.original, t), quadro_em(a.gerado, t)
                if fo is None or fg is None:
                    continue
                ho, wo = fo.shape[:2]
                ref = cv2.imread(str(Path(a.telas).parent / p["quadro"]))
                # leva os cantos do quadro-chave para o quadro do tempo t do original, depois para o gerado
                telas_p = [tl for tl in p["telas"] if not tl.get("remover") and not tl.get("troca")]
                if not telas_p:
                    if t == tempos[0]:
                        rep.append(f"- (posição {p['id']}: nenhuma tela que fica igual; nada a conferir aqui)")
                    continue
                quads_k = [rt.cantos_px(tl, ref.shape[1], ref.shape[0]) for tl in telas_p]
                Hk, _, dk = rt.alinhar(ref, fo, quads_k)
                if dk is None:
                    item("ATENÇÃO", f"{T(t)}: não consegui seguir as telas do quadro-chave até este momento do original; amostra pulada (olhe o lado_a_lado)")
                    continue
                quads_o = [cv2.perspectiveTransform(q.reshape(-1, 1, 2), Hk).reshape(-1, 2) for q in quads_k]
                Hg, met, desl = rt.alinhar(fo, fg, quads_o)
                quads_g = [cv2.perspectiveTransform(q.reshape(-1, 1, 2), Hg).reshape(-1, 2) for q in quads_o]
                if desl is None:
                    item("REPROVADO", f"{T(t)}: não achei as telas do original no gerado (tela trocada/apagada ou câmera em outro lugar)")
                elif desl > 5:
                    item("REPROVADO", f"{T(t)}: o enquadramento do gerado está {desl:.0f}% diferente do original")
                cols = []
                for tl, qo_, qg_ in zip(telas_p, quads_o, quads_g):
                    ro, rg = endireitar(fo, qo_), endireitar(fg, qg_)
                    sim, apagada, det = parecido(ro, rg)
                    if apagada:
                        item("REPROVADO", f"{T(t)} · {tl['nome']}: tela APAGADA no gerado")
                    elif sim < 0.5:
                        item("REPROVADO", f"{T(t)} · {tl['nome']}: conteúdo diferente do original (nota {sim:.2f}: {det})")
                    elif sim < 0.7:
                        item("ATENÇÃO", f"{T(t)} · {tl['nome']}: parecido mas não igual (nota {sim:.2f}: {det}), olhe a imagem")
                    else:
                        item("OK", f"{T(t)} · {tl['nome']}: mesmo conteúdo (nota {sim:.2f}: {det})")
                    lab = np.vstack([ro, np.full((4, ro.shape[1], 3), 255, np.uint8), rg])
                    cv2.putText(lab, f"{tl['nome']} {t + a.inicio:.1f}s", (6, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 214, 255), 2)
                    cols.append(lab)
                linhas_img.append(np.hstack(cols))
            if linhas_img:
                w = max(x.shape[1] for x in linhas_img)
                linhas_img = [cv2.copyMakeBorder(x, 0, 8, 0, w - x.shape[1], cv2.BORDER_CONSTANT, value=(20, 20, 20)) for x in linhas_img]
                cv2.imwrite(str(out / f"telas_pos{p['id']}.png"), np.vstack(linhas_img))
    else:
        rep.append("- (sem telas.json: confira as telas olhando o lado_a_lado.png)")
    rep += ["", "## O olho ainda precisa conferir (o script não vê)", "",
            "- pessoas ou objetos que surgem no fundo; anéis, dedos e braço; o cenário piscando entre quadros.", ""]
    rep += ["", f"**Resultado: {'REPROVADO' if falhas else 'sem reprovação automática'}** ({falhas} item(ns) reprovado(s)). "
            "Olhe lado_a_lado.png e telas_pos*.png antes de decidir.", ""]
    (out / "relatorio.md").write_text("\n".join(rep))
    print("\n".join(rep))


if __name__ == "__main__":
    main()
