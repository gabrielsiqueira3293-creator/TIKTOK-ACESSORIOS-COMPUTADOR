#!/usr/bin/env python3
"""Folha de identidade: as imagens de referência ao lado de quadros do vídeo gerado.

Serve para conferir se o que entrou no vídeo (produto, roupa, pessoa, personagem, estilo)
continua IGUAL à referência do começo ao fim: logo, cor, proporção, rosto, cabelo, detalhes.

Uso: python3 folha_referencia.py <gerado.mp4> <identidade.png> --refs ref1.png [ref2.png ...] [--n 8] [--original fonte.mp4]
  --n         quantos momentos do vídeo mostrar (espalhados do início ao fim; padrão 8)
  --original  mostra também o mesmo momento do vídeo-fonte, em cima de cada quadro gerado
"""
import argparse, subprocess, sys
from pathlib import Path

sys.dont_write_bytecode = True
import cv2
import numpy as np


def dur(v):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", v],
                                capture_output=True, text=True, check=True).stdout.strip())


def quadro(v, t):
    png = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", v, "-frames:v", "1", "-f", "image2pipe",
                          "-vcodec", "png", "-"], capture_output=True, check=True).stdout
    return cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_COLOR)


def alt(img, h):
    return cv2.resize(img, (max(1, int(img.shape[1] * h / img.shape[0])), h))


def rotulo(img, txt, cor=(0, 214, 255)):
    cv2.rectangle(img, (0, 0), (14 * len(txt) + 12, 28), (0, 0, 0), -1)
    cv2.putText(img, txt, (6, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, cor, 2)
    return img


def faixa(imgs, largura_max=None, fundo=(20, 20, 20)):
    h = max(i.shape[0] for i in imgs)
    imgs = [cv2.copyMakeBorder(i, 0, h - i.shape[0], 0, 6, cv2.BORDER_CONSTANT, value=fundo) for i in imgs]
    return np.hstack(imgs)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gerado"); ap.add_argument("saida")
    ap.add_argument("--refs", nargs="+", required=True); ap.add_argument("--n", type=int, default=8)
    ap.add_argument("--original")
    a = ap.parse_args()
    H = 300
    refs = []
    for r in a.refs:
        im = cv2.imread(r)
        if im is None:
            sys.exit(f"não abri {r}")
        refs.append(rotulo(alt(im, 220), "REF " + Path(r).stem[:16], (80, 200, 120)))
    d = dur(a.gerado)
    if a.original:
        d = min(d, dur(a.original))  # compara só o tempo que existe nos dois
    tempos = np.linspace(0.3, max(0.31, d - 0.3), a.n)
    cols = []
    for t in tempos:
        g = quadro(a.gerado, t)
        if g is None:
            continue
        g = rotulo(alt(g, H), f"{t:.1f}s")
        if a.original:
            o = quadro(a.original, t)
            if o is not None:
                o = rotulo(alt(o, H), f"orig {t:.1f}s", (200, 200, 200))
                w = max(o.shape[1], g.shape[1])
                o = cv2.copyMakeBorder(o, 0, 0, 0, w - o.shape[1], cv2.BORDER_CONSTANT, value=(20, 20, 20))
                g = cv2.copyMakeBorder(g, 0, 0, 0, w - g.shape[1], cv2.BORDER_CONSTANT, value=(20, 20, 20))
                g = np.vstack([o, np.full((4, w, 3), 255, np.uint8), g])
        cols.append(g)
    if not cols:
        sys.exit("não consegui tirar quadros do vídeo gerado")
    # 1ª linha: as referências; depois os momentos do vídeo, 4 por linha
    linhas = [faixa(refs)]
    for i in range(0, len(cols), 4):
        linhas.append(faixa(cols[i:i + 4]))
    w = max(l.shape[1] for l in linhas)
    linhas = [cv2.copyMakeBorder(l, 0, 10, 0, w - l.shape[1], cv2.BORDER_CONSTANT, value=(20, 20, 20)) for l in linhas]
    cv2.imwrite(a.saida, np.vstack(linhas))
    print(a.saida)


if __name__ == "__main__":
    main()
