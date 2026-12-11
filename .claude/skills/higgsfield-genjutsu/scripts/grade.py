#!/usr/bin/env python3
"""Desenha uma grade com coordenadas (0 a 1) sobre um quadro, para ler onde ficam os cantos das telas.

Uso: python3 grade.py <quadro.png> <saida.png> [passo=0.05]
Abra a saída, leia os 4 cantos de cada tela (x, y entre 0 e 1, a partir do canto de cima à esquerda)
e anote no telas.json. Depois confira com:  python3 restaurar_telas.py --previa ...
"""
import sys
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path


def fonte(t):
    for f in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"]:
        if Path(f).exists():
            return ImageFont.truetype(f, t)
    return ImageFont.load_default()


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    im = Image.open(sys.argv[1]).convert("RGB"); passo = float(sys.argv[3]) if len(sys.argv) > 3 else 0.05
    esc = 1000 / im.width; im = im.resize((1000, int(im.height * esc)))
    W, H = im.size; mg = 46
    tela = Image.new("RGB", (W + mg, H + mg), (0, 0, 0)); tela.paste(im, (mg, mg))
    cam = Image.new("RGBA", tela.size, (0, 0, 0, 0)); d = ImageDraw.Draw(cam); f = fonte(15)
    n = int(round(1 / passo))
    for k in range(n + 1):
        v = k * passo; forte = k % 2 == 0
        cor = (255, 214, 0, 150) if forte else (255, 255, 255, 70)
        x = mg + v * (W - 1); y = mg + v * (H - 1)
        d.line([(x, mg), (x, mg + H)], fill=cor, width=1); d.line([(mg, y), (mg + W, y)], fill=cor, width=1)
        if forte:
            d.text((x - 14, 4), f"{v:.1f}" if v in (0, 1) else f"{v:.2f}"[1:], fill=(255, 214, 0, 255), font=f)
            d.text((2, y - 8), f"{v:.2f}"[1:] if 0 < v < 1 else f"{v:.0f}", fill=(255, 214, 0, 255), font=f)
    Image.alpha_composite(tela.convert("RGBA"), cam).convert("RGB").save(sys.argv[2])
    print(sys.argv[2])


if __name__ == "__main__":
    main()
