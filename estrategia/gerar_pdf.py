#!/usr/bin/env python3
"""Junta os documentos de estrategia/ num PDF com o visual do motor-viral.

Uso: python3 estrategia/gerar_pdf.py            -> estrategia/estrategia-setup-tiktok.pdf
Precisa de pandoc e do Playwright (o render.cjs do motor).
"""
from __future__ import annotations

import datetime as dt
import re
import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PASTA = RAIZ / "estrategia"
CSS = RAIZ / "motor/lib/templates/base.css"
RENDER = RAIZ / "motor/lib/render.cjs"
DOCS = [
    ("01-pesquisa-produtos.md", "Pesquisa"),
    ("02-plano-seguidores-afiliado.md", "Plano"),
    ("03-roteiros.md", "Roteiros"),
    ("04-roteiros-reais-tiktok-shop.md", "Roteiros reais do TikTok Shop"),
]
SAIDA = PASTA / "estrategia-setup-tiktok.pdf"

EXTRA_CSS = """
.capa h1 { font-size: 34pt; }
.capa .kicker { align-self: flex-start; }
.capa .sub { font-size: 13pt; color: var(--tinta2); max-width: 150mm; }
.capa ol { font-size: 11pt; margin-top: 28px; }
.doc { break-before: page; }
.doc h1 { font-size: 22pt; }
td { word-break: normal; }
pre { background: var(--papel); padding: 8px 10px; border-radius: 6px; white-space: pre-wrap; }
hr { border: 0; border-top: 1px dashed var(--linha); margin: 14px 0; }
"""


def md_para_html(texto: str) -> str:
    r = subprocess.run(["pandoc", "-f", "markdown", "-t", "html", "--wrap=none"],
                       input=texto, capture_output=True, text=True, check=True)
    return r.stdout


def selos(html: str) -> str:
    """Pinta 'medido', 'inferido' e 'indisponível' no começo das células como selos do motor."""
    def troca(m: re.Match) -> str:
        palavra = m.group(1)
        classe = {"medido": "medido", "inferido": "inferido"}.get(palavra.lower(), "indisp")
        return f'<td><span class="b {classe}" style="margin-left:0">{palavra}</span>'
    return re.sub(r"<td>(medido|inferido|indisponível)", troca, html)


def links_internos(html: str) -> str:
    """Links entre os .md viram âncoras dentro do PDF."""
    for i, (nome, _) in enumerate(DOCS, 1):
        html = html.replace(f'href="{nome}#', 'href="#').replace(f'href="{nome}"', f'href="#doc{i}"')
    return html


def main() -> None:
    hoje = dt.date.today().strftime("%d/%m/%Y")
    partes = []
    for i, (nome, _) in enumerate(DOCS, 1):
        corpo = md_para_html((PASTA / nome).read_text(encoding="utf-8"))
        partes.append(f'<section class="doc" id="doc{i}">{selos(links_internos(corpo))}</section>')
    indice = "".join(f'<li><a href="#doc{i}">{t}</a></li>' for i, (_, t) in enumerate(DOCS, 1))
    html = f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">
<title>Setup no TikTok Shop</title>
<style>{CSS.read_text(encoding='utf-8')}{EXTRA_CSS}</style></head><body>
<section class="capa">
  <span class="kicker">Motor viral · nicho setup</span>
  <h1>Setup de computador no TikTok Shop</h1>
  <p class="sub">O que vende, como chegar a 1.000 e 2.000 seguidores para virar afiliado, e 10 roteiros para a primeira semana.</p>
  <ol>{indice}</ol>
  <p class="legenda">Gerado em {hoje}. <span class="b medido" style="margin-left:0">medido</span> número publicado pela fonte ·
  <span class="b inferido">inferido</span> conclusão nossa · <span class="b indisp">indisponível</span> o TikTok não publica.</p>
</section>
{''.join(partes)}
</body></html>"""
    entrada = PASTA / "estrategia-setup-tiktok.html"
    entrada.write_text(html, encoding="utf-8")
    subprocess.run(["node", str(RENDER), "pdf", str(entrada), str(SAIDA)], check=True)
    entrada.unlink()
    print(SAIDA)


if __name__ == "__main__":
    main()
