#!/usr/bin/env python3
"""Mapa para mostrar à pessoa: cada enquadramento com as regiões numeradas.

Amarelo = fica igual (telas); vermelho = sai ("remover": true); azul = é trocado ("troca": true).

Uso: python3 mapa_telas.py <telas.json> <saida.png>
Lê os quadros-chave e os cantos do telas.json (o mesmo do restaurar_telas.py).
"""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def fonte(t, negrito=True):
    nomes = ["DejaVuSans-Bold.ttf" if negrito else "DejaVuSans.ttf"]
    for base in ["/usr/share/fonts/truetype/dejavu/"]:
        for n in nomes:
            if Path(base + n).exists():
                return ImageFont.truetype(base + n, t)
    return ImageFont.load_default()


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    cfg = json.loads(Path(sys.argv[1]).read_text()); base = Path(sys.argv[1]).parent
    from PIL import Image as _I
    w0, h0 = _I.open(base / cfg["posicoes"][0]["quadro"]).size
    W = 464; H = int(W * h0 / w0); pad, cap = 16, 230
    pos = cfg["posicoes"]
    tela = Image.new("RGB", (pad + len(pos) * (W + pad), pad + H + cap), (18, 18, 20))
    d = ImageDraw.Draw(tela); ft, fb, fs = fonte(22), fonte(26), fonte(17, False)
    for i, p in enumerate(pos):
        x0 = pad + i * (W + pad)
        im = Image.open(base / p["quadro"]).convert("RGB").resize((W, H)); tela.paste(im, (x0, pad))
        for t in p["telas"]:
            pts = [(x0 + x * (W - 1), pad + y * (H - 1)) for x, y in t["cantos"]]
            cor = (255, 90, 90) if t.get("remover") else ((90, 160, 255) if t.get("troca") else (255, 214, 0))
            d.line(pts + [pts[0]], fill=cor, width=3)
            cx = sum(p_[0] for p_ in pts) / 4; cy = sum(p_[1] for p_ in pts) / 4; r = 24
            ult = t["nome"].split()[-1]
            rot = ult if len(ult) <= 2 else t["nome"][:1].upper()
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=cor, outline=(0, 0, 0), width=3)
            d.text((cx - d.textlength(rot, font=fb) / 2, cy - 15), rot, fill=(0, 0, 0), font=fb)
        y = pad + H + 10
        d.text((x0, y), f"Posição {p['id']} · {p.get('trecho', str(p['tempo_s']) + ' s')}", fill=(255, 214, 0), font=ft); y += 32
        for t in p["telas"]:
            txt = f"{t['nome']}: {t['conteudo']}" + (" (SAI do cenário)" if t.get("remover") else (" (TROCA)" if t.get("troca") else ""))
            while txt:
                corte = len(txt)
                while d.textlength(txt[:corte], font=fs) > W and corte > 10:
                    corte = txt.rfind(" ", 0, corte - 1) if " " in txt[:corte - 1] else corte - 1
                d.text((x0, y), txt[:corte], fill=(235, 235, 235), font=fs); y += 23; txt = txt[corte:].lstrip()
    leg = "amarelo fica · vermelho sai · azul troca"
    d.text((pad, tela.height - 34), leg, fill=(170, 170, 170), font=fs)
    tela.save(sys.argv[2]); print(sys.argv[2])


if __name__ == "__main__":
    main()
