#!/usr/bin/env python3
"""Gera o PDF do fluxo de UGC de IA a partir de ugc-ia/fluxo-ugc-ia.md.

Uso: python3 ugc-ia/pdf/gerar_pdf.py      -> ugc-ia/fluxo-ugc-ia.pdf
Precisa de pandoc e do Playwright (o render.cjs do motor). As telas de exemplo ficam em ugc-ia/pdf/telas/.
"""
from __future__ import annotations

import datetime as dt
import re
import subprocess
from pathlib import Path

UGC = Path(__file__).resolve().parent.parent
RAIZ = UGC.parent
CSS = RAIZ / "motor/lib/templates/base.css"
RENDER = RAIZ / "motor/lib/render.cjs"
FONTE = UGC / "fluxo-ugc-ia.md"
SAIDA = UGC / "fluxo-ugc-ia.pdf"

EXTRA_CSS = """
.capa h1 { font-size: 34pt; }
.capa .kicker { align-self: flex-start; }
.capa .sub { font-size: 13pt; color: var(--tinta2); max-width: 150mm; }
.capa ol { font-size: 11pt; margin-top: 28px; }
h1 { font-size: 22pt; margin-top: 26px; break-after: avoid; }
h1.quebra { break-before: page; }
.junto { break-after: avoid; margin-bottom: 4px; }
h2 { break-after: avoid; margin-top: 18px; }
table, .fluxo, .telas, ul { break-inside: avoid; }
td { word-break: normal; }
.fluxo { background: var(--papel); border-radius: 10px; padding: 12px 14px 8px; margin: 14px 0; }
.fase { font-size: 8.5pt; font-weight: 800; letter-spacing: .08em; text-transform: uppercase; color: var(--mudo); margin: 6px 0 6px; }
.passos { display: flex; gap: 8px; margin-bottom: 6px; }
.passo { flex: 1; background: #fff; border: 1.5px solid var(--linha); border-radius: 8px; padding: 8px 9px; font-size: 9.5pt;
  font-weight: 700; color: var(--tinta); line-height: 1.25; position: relative; }
.passo b { display: block; font-size: 15pt; color: var(--tinta2); margin-bottom: 2px; }
.passo small { display: block; font-weight: 600; font-size: 8pt; color: var(--mudo); margin-top: 3px; }
.passo.credito { background: #FFF6D6; border-color: var(--selo); }
.passo.credito small { color: #8a6200; }
.passos .passo:not(:last-child)::after { content: "→"; position: absolute; right: -8px; top: 40%; color: var(--mudo); font-size: 10pt; }
.legenda-fluxo { font-size: 8.5pt; color: var(--mudo); margin: 6px 0 0; }
.q { display: inline-block; width: 10px; height: 10px; border: 1.5px solid var(--linha); background: #fff; border-radius: 3px; vertical-align: -1px; }
.q.credito { background: #FFF6D6; border-color: var(--selo); }
.telas { display: flex; gap: 10px; margin: 10px 0 4px; }
.telas figure { flex: 1; margin: 0; }
.telas img { width: 100%; border-radius: 8px; display: block; }
.telas figcaption { font-size: 8.5pt; color: var(--mudo); margin-top: 4px; line-height: 1.3; }
.rodape-doc { font-size: 9pt; color: var(--mudo); margin-top: 20px; border-top: 1px dashed var(--linha); padding-top: 8px; }
"""


def main() -> None:
    corpo = subprocess.run(["pandoc", "-f", "markdown", "-t", "html", "--wrap=none"],
                           input=FONTE.read_text(encoding="utf-8"), capture_output=True, text=True, check=True).stdout
    secoes = [re.sub(r"<[^>]+>", "", l) for l in corpo.splitlines() if l.startswith("<h1")]
    indice = "".join(f"<li>{s}</li>" for s in secoes)
    hoje = dt.date.today().strftime("%d/%m/%Y")
    html = f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">
<title>Fluxo do UGC de IA</title>
<style>{CSS.read_text(encoding='utf-8')}{EXTRA_CSS}</style></head><body>
<section class="capa">
  <span class="kicker">TikTok Shop · setup de computador</span>
  <h1>UGC de IA: do produto ao vídeo postado</h1>
  <p class="sub">O fluxo completo para fazer vídeos de achado só com mãos, gerados por IA a partir do produto real,
  com o acabamento do TikTok e sem gastar crédito à toa.</p>
  <ol>{indice}</ol>
  <p class="legenda">Gerado em {hoje}.</p>
</section>
<section class="doc">{corpo}</section>
</body></html>"""
    entrada = UGC / "_fluxo-ugc-ia.html"  # na pasta ugc-ia/ para os caminhos das imagens (pdf/telas/...) valerem
    entrada.write_text(html, encoding="utf-8")
    try:
        subprocess.run(["node", str(RENDER), "pdf", str(entrada), str(SAIDA)], check=True, cwd=RAIZ)
    finally:
        entrada.unlink()
    print(SAIDA)


if __name__ == "__main__":
    main()
