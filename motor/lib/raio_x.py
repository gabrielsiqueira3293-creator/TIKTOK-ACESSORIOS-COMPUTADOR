#!/usr/bin/env python3
"""Raio-x de um vídeo curto (Reels/TikTok): mede o que dá para medir e separa os quadros para olhar.

Uso:
    python3 raio_x.py video.mp4 [outro.mp4 ...] [--perfil X] [--link URL] [--saida social/radar/videos]
    python3 raio_x.py --manifesto social/radar/videos-ref/manifesto.csv --apagar

Para cada vídeo grava em <saida>/<nome>/:
    gancho.jpg    quadros em 0 · 0,5 · 1 · 1,5 · 2 · 3 s (o que a pessoa vê antes de decidir rolar)
    roteiro.jpg   um quadro por plano (depois de cada corte), até 24
    medidas.json  as medidas abaixo
e acrescenta/atualiza uma linha em <saida>/videos.csv.

Medidas (só ffmpeg):
    duracao_s, formato (9:16 etc.), detalhe_inicial_pct e quadro_inicial_vazio (o quadro 0 tem quanto do detalhe
    dos 3 primeiros segundos; abaixo de 35% = o Reels entra na tela vazio ou só com fundo), cortes, cortes_por_10s, seg_ate_1o_corte, plano_mais_longo_s,
    mudancas, mudancas_por_10s, seg_ate_1a_mudanca, maior_trecho_sem_mudanca_s (mudança visual = troca
    de tela, texto novo grande, zoom forte; pega o motion design que não tem corte seco),
    seg_parado (trechos sem movimento ≥ 1 s), pct_parado, lufs (volume integrado), seg_ate_som,
    pct_silencio, tem_audio.
O que só o olho mede (texto na tela, estilo da legenda, tipo de visual, narração, loop) fica nas colunas
de classificação do CSV, preenchidas depois de olhar gancho.jpg e roteiro.jpg (veja references/ficha-video.md).
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import statistics
import subprocess
import sys

COLUNAS_MEDIDAS = ["duracao_s", "formato", "detalhe_inicial_pct", "quadro_inicial_vazio", "cortes", "cortes_por_10s", "seg_ate_1o_corte", "plano_mais_longo_s",
                   "mudancas", "mudancas_por_10s", "seg_ate_1a_mudanca", "maior_trecho_sem_mudanca_s",
                   "seg_parado", "pct_parado", "lufs", "seg_ate_som", "pct_silencio", "tem_audio"]
COLUNAS_FICHA = ["gancho_visual", "gancho_falado", "seg_ate_promessa", "tipo_visual", "legenda_estilo",
                 "legenda_posicao", "textos_simultaneos", "palavras_por_seg", "narracao", "musica", "loop", "cta",
                 "amplitude_tema", "publico_alvo", "motivo_compartilhar", "observacoes"]
COLUNAS = ["video", "perfil", "link"] + COLUNAS_MEDIDAS + COLUNAS_FICHA
TEMPOS_GANCHO = [0, 0.5, 1, 1.5, 2, 3]


def rodar(cmd: list[str]) -> str:
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.stdout + r.stderr


def sondar(video: str) -> dict:
    out = rodar(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height",
                 "-of", "json", video])
    info = json.loads(out[out.index("{"):])
    dur = float(info["format"]["duration"])
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    audio = any(s["codec_type"] == "audio" for s in info["streams"])
    w, h = v["width"], v["height"]
    proporcoes = {"9:16": 9 / 16, "4:5": 4 / 5, "1:1": 1, "16:9": 16 / 9}
    formato = min(proporcoes, key=lambda k: abs(proporcoes[k] - w / h))
    return {"duracao_s": round(dur, 2), "formato": formato, "tem_audio": audio, "_w": w, "_h": h}


def notas_de_cena(video: str) -> list[tuple[float, float]]:
    """(tempo, nota de mudança de cena 0–1) de cada quadro, num único passe em baixa resolução."""
    out = rodar(["ffmpeg", "-hide_banner", "-i", video, "-vf",
                 "scale=270:-2,select='gte(scene,0)',metadata=print:key=lavfi.scene_score", "-an", "-f", "null", "-"])
    tempos = [float(t) for t in re.findall(r"pts_time:([\d.]+)", out)]
    notas = [float(n) for n in re.findall(r"scene_score=([\d.]+)", out)]
    return list(zip(tempos, notas))


def eventos(notas: list[tuple[float, float]], limiar: float, intervalo: float) -> list[float]:
    """Tempos em que a nota passa do limiar, ignorando repetições a menos de `intervalo` segundos."""
    saida: list[float] = []
    for t, n in notas:
        if n > limiar and (not saida or t - saida[-1] >= intervalo):
            saida.append(t)
    return saida


def parados(video: str) -> list[tuple[float, float]]:
    out = rodar(["ffmpeg", "-hide_banner", "-i", video, "-vf", "freezedetect=n=0.003:d=1", "-an", "-f", "null", "-"])
    ini = [float(x) for x in re.findall(r"freeze_start: ([\d.]+)", out)]
    fim = [float(x) for x in re.findall(r"freeze_end: ([\d.]+)", out)]
    return list(zip(ini, fim + [None] * (len(ini) - len(fim))))


def detalhe(video: str, t: float) -> float | None:
    """Quantidade de bordas (texto, rosto, objetos) no quadro do instante t. Fundo liso ≈ 0."""
    out = rodar(["ffmpeg", "-hide_banner", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1", "-vf",
                 "scale=270:-2,edgedetect=low=0.1:high=0.3,signalstats,metadata=print:key=lavfi.signalstats.YAVG",
                 "-f", "null", "-"])
    m = re.search(r"YAVG=([\d.]+)", out)
    return float(m.group(1)) if m else None


def quadro_inicial(video: str, dur: float) -> dict:
    """Compara o quadro 0 com os 3 primeiros segundos: o quadro 0 é o que aparece quando o Reels entra na tela."""
    d0 = detalhe(video, 0)
    refs = [d for d in (detalhe(video, t) for t in (0.5, 1, 1.5, 2, 3) if t < dur) if d]
    if d0 is None or not refs:
        return {"detalhe_inicial_pct": None, "quadro_inicial_vazio": ""}
    pct = d0 / statistics.median(refs) * 100
    return {"detalhe_inicial_pct": round(pct), "quadro_inicial_vazio": "sim" if pct < 35 else "não"}


def audio(video: str, dur: float) -> dict:
    out = rodar(["ffmpeg", "-hide_banner", "-i", video, "-af", "silencedetect=n=-40dB:d=0.3,ebur128", "-vn",
                 "-f", "null", "-"])
    lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", out)
    ini = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", out)]
    fim = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
    silencio = sum((fim[i] if i < len(fim) else dur) - max(ini[i], 0) for i in range(len(ini)))
    ate_som = fim[0] if ini and ini[0] <= 0.05 and fim else 0.0
    return {"lufs": float(lufs[-1]) if lufs else None, "seg_ate_som": round(ate_som, 2),
            "pct_silencio": round(silencio / dur * 100, 1) if dur else None}


def folha(video: str, tempos: list[float], destino: str, largura: int, colunas: int) -> None:
    """Monta uma folha de contato com os quadros nos tempos pedidos (um ffmpeg por quadro, depois tile)."""
    pasta = os.path.dirname(destino)
    quadros = []
    for i, t in enumerate(tempos):
        q = os.path.join(pasta, f"_q{i:02d}.jpg")
        rodar(["ffmpeg", "-hide_banner", "-y", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1", "-vf",
               f"scale={largura}:-2,drawtext=text='{t:.1f}s':x=10:y=10:fontsize=28:fontcolor=white:box=1:boxcolor=black@0.6",
               "-q:v", "4", q])
        if os.path.exists(q):
            quadros.append(q)
    if not quadros:
        return
    linhas = -(-len(quadros) // colunas)
    lista = os.path.join(pasta, "_lista.txt")
    with open(lista, "w") as f:
        for q in quadros:
            f.write(f"file '{os.path.abspath(q)}'\n")
    rodar(["ffmpeg", "-hide_banner", "-y", "-f", "concat", "-safe", "0", "-i", lista, "-vf",
           f"tile={colunas}x{linhas}:padding=6:color=white", "-frames:v", "1", "-q:v", "3", destino])
    for q in quadros + [lista]:
        os.remove(q)


def analisar(video: str, saida: str, limiar: float) -> dict:
    nome = os.path.splitext(os.path.basename(video))[0]
    pasta = os.path.join(saida, nome)
    os.makedirs(pasta, exist_ok=True)
    m = sondar(video)
    dur = m["duracao_s"]
    m.update(quadro_inicial(video, dur))
    notas = notas_de_cena(video)
    c = [t for t in eventos(notas, limiar, 0.2) if 0.2 < t < dur - 0.1]
    mud = [t for t in eventos(notas, 0.05, 0.5) if 0.2 < t < dur - 0.1]
    planos = [b - a for a, b in zip([0.0] + c, c + [dur])]
    trechos = [b - a for a, b in zip([0.0] + mud, mud + [dur])]
    p = parados(video)
    seg_parado = sum((f if f is not None else dur) - i for i, f in p)
    m.update({
        "cortes": len(c),
        "cortes_por_10s": round(len(c) / dur * 10, 1) if dur else None,
        "seg_ate_1o_corte": round(c[0], 2) if c else dur,
        "plano_mais_longo_s": round(max(planos), 2) if planos else dur,
        "mudancas": len(mud),
        "mudancas_por_10s": round(len(mud) / dur * 10, 1) if dur else None,
        "seg_ate_1a_mudanca": round(mud[0], 2) if mud else dur,
        "maior_trecho_sem_mudanca_s": round(max(trechos), 2) if trechos else dur,
        "seg_parado": round(seg_parado, 1),
        "pct_parado": round(seg_parado / dur * 100, 1) if dur else None,
    })
    if m["tem_audio"]:
        m.update(audio(video, dur))
    folha(video, [t for t in TEMPOS_GANCHO if t < dur], os.path.join(pasta, "gancho.jpg"), 360, 6)
    pontos = [0.0] + [t + 0.25 for t in mud]
    preenchidos: list[float] = []
    for a, b in zip(pontos, pontos[1:] + [dur]):  # no máximo 4 s sem quadro na folha
        preenchidos.append(a)
        while b - preenchidos[-1] > 4:
            preenchidos.append(preenchidos[-1] + 4)
    pontos = preenchidos
    if len(pontos) > 24:
        passo = len(pontos) / 24
        pontos = [pontos[int(i * passo)] for i in range(24)]
    folha(video, [t for t in pontos if t < dur], os.path.join(pasta, "roteiro.jpg"), 240, 8)
    m["_cortes_em"] = [round(t, 2) for t in c]
    m["_mudancas_em"] = [round(t, 2) for t in mud]
    m["_parado_em"] = [[round(i, 1), round(f, 1) if f is not None else None] for i, f in p]
    with open(os.path.join(pasta, "medidas.json"), "w") as f:
        json.dump(m, f, ensure_ascii=False, indent=2)
    return m


def gravar_csv(caminho: str, linha: dict) -> None:
    linhas: list[dict] = []
    if os.path.exists(caminho):
        with open(caminho, newline="", encoding="utf-8") as f:
            linhas = list(csv.DictReader(f))
    atual = next((l for l in linhas if l.get("video") == linha["video"]), None)
    if atual:
        atual.update({k: v for k, v in linha.items() if v not in ("", None)})
    else:
        linhas.append(linha)
    with open(caminho, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUNAS, extrasaction="ignore")
        w.writeheader()
        for l in linhas:
            w.writerow({c: l.get(c, "") for c in COLUNAS})


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("videos", nargs="*")
    ap.add_argument("--manifesto", help="CSV com arquivo,perfil,link (o coletar.py --baixar escreve um)")
    ap.add_argument("--perfil", default="")
    ap.add_argument("--link", default="", help="só quando é um vídeo")
    ap.add_argument("--saida", default="social/radar/videos")
    ap.add_argument("--limiar", type=float, default=0.3, help="sensibilidade do corte (0,2 a 0,4)")
    ap.add_argument("--apagar", action="store_true",
                    help="apaga o vídeo depois de analisar (para vídeos de referência baixados só para estudo)")
    a = ap.parse_args()
    fila = [(v, a.perfil, a.link if len(a.videos) == 1 else "") for v in a.videos]
    if a.manifesto:
        with open(a.manifesto, newline="", encoding="utf-8") as f:
            fila += [(l["arquivo"], l.get("perfil", ""), l.get("link", "")) for l in csv.DictReader(f)]
    if not fila:
        ap.error("passe os vídeos ou --manifesto")
    for v, perfil, link in fila:
        if not os.path.exists(v):
            print(f"{v}: não encontrado", file=sys.stderr)
            continue
        m = analisar(v, a.saida, a.limiar)
        nome = os.path.splitext(os.path.basename(v))[0]
        gravar_csv(os.path.join(a.saida, "videos.csv"),
                   {"video": nome, "perfil": perfil.lstrip("@").lower(), "link": link,
                    **{k: m.get(k, "") for k in COLUNAS_MEDIDAS}})
        if a.apagar:
            os.remove(v)
        print(f"{nome}: {m['duracao_s']} s · quadro 0 com {m['detalhe_inicial_pct']}% do detalhe do gancho · {m['cortes']} cortes ({m['cortes_por_10s']}/10 s) · 1º corte "
              f"{m['seg_ate_1o_corte']} s · {m['mudancas']} mudanças visuais ({m['mudancas_por_10s']}/10 s, maior trecho "
              f"igual {m['maior_trecho_sem_mudanca_s']} s) · parado {m['pct_parado']}% · {m.get('lufs')} LUFS · "
              f"som em {m.get('seg_ate_som')} s", file=sys.stderr)


if __name__ == "__main__":
    main()
