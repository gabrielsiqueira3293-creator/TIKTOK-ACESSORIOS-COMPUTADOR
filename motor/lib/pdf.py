#!/usr/bin/env python3
"""Gera os dois PDFs de uma execução.

  PDF 1 · relatorio.pdf  Relatório de mercado: resumo, ranking de anúncios e ofertas escalando, ranking de
                         Reels e perfis para seguir, padrões, notícias e a análise completa de cada item.
  PDF 2 · guia.pdf       Guia de modelagem: para cada item escolhido, a nossa versão, o pacote de teste
                         (3 a 5 ganchos + 2 CTAs), elementos do acervo, skill de produção, perfil e riscos.

Uso: pdf.py relatorio ID | pdf.py guia ID | pdf.py ambos ID

Lê da pasta da execução: manifest.json, ofertas.csv, ofertas_detalhe.json, reels.csv, perfis.csv,
analises/*.json, sintese.md (resumo escrito pelo Claude) e noticias.md. O que faltar some do PDF.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
from comum import MOTOR, RAIZ, carregar_nicho, ler_csv, ler_json, manifest, pasta_execucao  # noqa: E402
from manifold import gasto_execucao  # noqa: E402

TEMPLATES = Path(__file__).parent / "templates"


def md_para_html(texto: str) -> str:
    if not texto.strip():
        return ""
    r = subprocess.run(["pandoc", "-f", "markdown", "-t", "html"], input=texto, capture_output=True, text=True)
    return r.stdout


def contexto(execucao: str) -> dict:
    pasta = pasta_execucao(execucao)
    m = manifest(execucao)
    cfg = carregar_nicho(m.get("nicho"))
    analises = [ler_json(p) for p in sorted((pasta / "analises").glob("*.json"))]
    ordem = {iid: i for i, iid in enumerate((m.get("escolhidos") or {}).get("ads", []) + (m.get("escolhidos") or {}).get("organico", []))}
    analises.sort(key=lambda a: ordem.get(a.get("item_id"), 999))
    for a in analises:
        a["_html_extra"] = md_para_html(a.get("observacoes", "") or "")
    return {
        "m": m, "cfg": cfg, "ofertas": ler_csv(pasta / "ofertas.csv")[:15],
        "ofertas_detalhe": ler_json(pasta / "ofertas_detalhe.json", {}),
        "reels": ler_csv(pasta / "reels.csv")[:15], "perfis": ler_csv(pasta / "perfis.csv")[:12],
        "analises": analises,
        "sintese": md_para_html((pasta / "sintese.md").read_text(encoding="utf-8") if (pasta / "sintese.md").exists() else ""),
        "noticias": md_para_html((pasta / "noticias.md").read_text(encoding="utf-8") if (pasta / "noticias.md").exists() else ""),
        "creditos": gasto_execucao(execucao),
        "acervo": {x["nome"]: x.get("status") for x in (ler_json(MOTOR / "acervo" / "catalogo.json", {}) or {}).get("itens", [])},
        "logo": __import__("comum").logo_uri(),
        "css": (TEMPLATES / "base.css").as_uri(),
    }


def render(execucao: str, qual: str) -> Path:
    from jinja2 import Environment, FileSystemLoader, select_autoescape

    env = Environment(loader=FileSystemLoader(TEMPLATES), autoescape=select_autoescape(["html"]))
    env.filters["milhar"] = lambda v: (f"{int(float(v)):,}".replace(",", ".") if str(v).replace(".", "").isdigit() else v)
    pasta = pasta_execucao(execucao)
    html = pasta / f"{qual}.html"
    html.write_text(env.get_template(f"{qual}.html").render(**contexto(execucao)), encoding="utf-8")
    pdf = pasta / f"{qual}.pdf"
    r = subprocess.run(["node", str(Path(__file__).parent / "render.cjs"), "pdf", str(html), str(pdf)],
                       capture_output=True, text=True, cwd=RAIZ)
    if r.returncode:
        raise SystemExit(r.stderr[-800:])
    return pdf


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("qual", choices=["relatorio", "guia", "ambos"])
    ap.add_argument("id")
    a = ap.parse_args()
    feitos = [render(a.id, q) for q in (["relatorio", "guia"] if a.qual == "ambos" else [a.qual])]
    print(json.dumps({"pdfs": [str(p.relative_to(MOTOR.parent)) for p in feitos]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
