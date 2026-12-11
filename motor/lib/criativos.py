#!/usr/bin/env python3
"""Gerador de criativos estáticos de anúncio: compõe texto + PNGs do acervo + print do produto (prova) e exporta
4:5, 1:1 e 9:16 com todas as variações do pacote de teste (ganchos × CTAs), com nome padronizado.

Uso: criativos.py ESPEC.json [--forcar] [--so-html]

ESPEC (o Claude escreve a partir do guia de modelagem):
{
  "codigo_base": "XX-2026-11-ads-001",            criado antes com medicao.py novo
  "pilar": "ensina" | "prova" | "proposta",        cor do fundo (papel, tinta, verde)
  "kicker": "§ TEMA · assunto do gancho",
  "ganchos": {"A": "Parte da sua venda ==nem passa== pela sua conta", "B": "..."},
  "corpo": "texto curto (opcional)",
  "ctas": {"1": "Faça a prévia grátis", "2": "Veja o seu caso em 1 minuto"},
  "preco": "{preco.chave}" (opcional; preços saem do YAML ou do site, nunca digitados),
  "elementos": ["maquininha-cartao"],              nomes do acervo (motor/acervo/catalogo.json)
  "aparelho": "celular-mao-frente" | "css:celular" | "css:notebook" (desenhados em CSS, sem PNG),
  "tela": "caminho/do/print.png" (opcional; sem aparelho,
  a tela vai numa janela de planilha com o título "janela": "Simulador · Resultado"),
  "formatos": ["4x5", "1x1", "9x16"]
}
==texto== vira marca-texto amarelo. {preco.X} vira "R$ X" com o preço do YAML do nicho.

Saída: motor/criativos/<codigo_base>/<codigo_base>-gancho-A-cta-1_4x5.png … e os códigos em resultados/codigos.csv.
Antes de gerar, confere o texto contra "nunca_dizer" e os riscos de política da Meta do nicho.
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
import medicao  # noqa: E402
from acervo import carregar as carregar_acervo  # noqa: E402
from comum import MOTOR, RAIZ, carregar_nicho, gravar_json  # noqa: E402

FORMATOS = {"4x5": (1080, 1350), "1x1": (1080, 1080), "9x16": (1080, 1920)}
TAM = {"4x5": dict(topo=72, base=64, fonte_titulo=84, fonte_corpo=36, fonte_cta=34),
       "1x1": dict(topo=64, base=56, fonte_titulo=72, fonte_corpo=32, fonte_cta=32),
       "9x16": dict(topo=230, base=330, fonte_titulo=92, fonte_corpo=38, fonte_cta=36)}  # zonas seguras do Reels/Stories


def precos_site() -> dict:
    """Preços de verdade: campanha.produtos.<chave>.preco do YAML do nicho; se o YAML apontar
    campanha.site.config, completa com o bloco `preco: {chave: valor}` desse arquivo."""
    from comum import carregar_nicho
    cfg_n = carregar_nicho(None).get("campanha") or {}
    precos = {k: v.get("preco") for k, v in (cfg_n.get("produtos") or {}).items() if isinstance(v, dict) and v.get("preco")}
    arq = (cfg_n.get("site") or {}).get("config")
    if arq and (RAIZ / arq).exists():
        m = re.search(r"preco:\s*{([^}]*)}", (RAIZ / arq).read_text(encoding="utf-8"))
        if m:
            precos.update(dict(re.findall(r"(\w+):\s*([\d.]+)", m.group(1))))
    return precos


def resolver(texto: str, precos: dict) -> str:
    def troca(mt):
        v = precos.get(mt.group(1))
        if v is None:
            raise SystemExit(f"Preço '{mt.group(1)}' não existe em campanha.produtos do YAML do nicho")
        return f"R$ {float(v):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".").replace(",00", "")
    return re.sub(r"\{preco\.(\w+)\}", troca, texto or "")


def marcar(texto: str) -> str:
    t = html.escape(texto)
    t = re.sub(r"==(.+?)==", r"<mark>\1</mark>", t)
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)


def checar(textos: list[str], cfg: dict) -> list[str]:
    alvo = " ".join(textos).lower()
    avisos = [f"nunca dizer: '{t}'" for t in cfg.get("nunca_dizer", []) if t.lower() in alvo]
    avisos += [f"risco Meta: '{t}'" for t in (cfg.get("politica_meta") or {}).get("termos_risco", []) if t.lower() in alvo]
    return avisos


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("espec")
    ap.add_argument("--forcar", action="store_true", help="gera mesmo com aviso de política")
    ap.add_argument("--so-html", action="store_true")
    a = ap.parse_args()
    from jinja2 import Environment, FileSystemLoader

    esp = json.loads(Path(a.espec).read_text(encoding="utf-8"))
    cfg = carregar_nicho(esp.get("nicho"))
    precos = precos_site()
    textos = [resolver(t, precos) for t in [*esp["ganchos"].values(), *esp["ctas"].values(), esp.get("corpo", "")]]
    avisos = checar(textos, cfg)
    if avisos and not a.forcar:
        print(json.dumps({"status": "bloqueado", "avisos": avisos}, ensure_ascii=False))
        sys.exit(2)

    acervo = {i["nome"]: i for i in carregar_acervo()["itens"]}
    png = MOTOR / "acervo" / "png"
    faltando = []

    def caminho(nome):
        for p in (png / f"{nome}.png", png.parent / "svg" / f"{nome}.svg"):  # PNG ou SVG (ícones e ilustrações)
            if p.exists():
                return p.as_uri()
        faltando.append(nome)
        return None

    elementos = [u for u in (caminho(n) for n in esp.get("elementos", [])) if u]
    aparelho = None
    aparelho_css = esp["aparelho"][4:] if str(esp.get("aparelho", "")).startswith("css:") else None
    if esp.get("aparelho") and not aparelho_css and caminho(esp["aparelho"]):
        aparelho = {"src": (png / f"{esp['aparelho']}.png").as_uri(),
                    "tela": acervo.get(esp["aparelho"], {}).get("tela", {"x": .25, "y": .1, "w": .5, "h": .6})}
    tela = (RAIZ / esp["tela"]).as_uri() if esp.get("tela") and (RAIZ / esp["tela"]).exists() else None
    logo_neg = esp.get("pilar") in ("prova", "proposta")
    from comum import logo_uri
    logo = logo_uri(logo_neg)
    selo = esp.get("selo") or (cfg.get("selos") or ["Conteúdo educativo · não oficial"])[0]

    base = esp["codigo_base"]
    saida = MOTOR / "criativos" / base
    (saida / "_html").mkdir(parents=True, exist_ok=True)
    env = Environment(loader=FileSystemLoader(Path(__file__).parent / "templates"))
    tpl = env.get_template("criativo.html")
    tarefas, gerados = [], []
    for fmt in esp.get("formatos", list(FORMATOS)):
        w, h = FORMATOS[fmt]
        for g, gancho in esp["ganchos"].items():
            for c, cta in esp["ctas"].items():
                cod = medicao.variante(base, g, c, None)
                pagina = tpl.render(w=w, h=h, **TAM[fmt], pilar=esp.get("pilar", "ensina"), kicker=esp.get("kicker", ""),
                                    titulo=marcar(resolver(gancho, precos)), corpo=marcar(resolver(esp.get("corpo", ""), precos)),
                                    cta=resolver(cta, precos),
                                    # "preco" pode ser um texto (todas as variações) ou {"2": "{preco.x}"} (só com o CTA 2)
                                    preco=resolver(esp["preco"].get(c, "") if isinstance(esp.get("preco"), dict)
                                                   else esp.get("preco", ""), precos) or None,
                                    elementos=elementos, aparelho=aparelho, tela=tela, selo=selo, logo=logo,
                                    aparelho_css=aparelho_css, janela=esp.get("janela"), janela_ratio=esp.get("janela_ratio"),
                                    janela_ajuste=esp.get("janela_ajuste"))
                entrada = saida / "_html" / f"{cod}_{fmt}.html"
                entrada.write_text(pagina, encoding="utf-8")
                png_saida = saida / f"{cod}_{fmt}.png"
                tarefas.append({"modo": "png", "entrada": str(entrada), "saida": str(png_saida), "tamanho": f"{w}x{h}"})
                gerados.append((cod, png_saida))
    if not a.so_html:
        lote = gravar_json(saida / "_html" / "lote.json", tarefas)
        r = subprocess.run(["node", str(Path(__file__).parent / "render.cjs"), "lote", str(lote)], capture_output=True, text=True)
        if r.returncode:
            raise SystemExit(r.stderr[-800:])
        for cod, p in gerados:
            medicao.variante(base, cod.split("-gancho-")[1].split("-cta-")[0], cod.split("-cta-")[1], str(p.relative_to(RAIZ)))
    print(json.dumps({"status": "ok", "arquivos": len(gerados), "pasta": str(saida.relative_to(RAIZ)),
                      "avisos": avisos, "faltando_no_acervo": sorted(set(faltando))}, ensure_ascii=False))


if __name__ == "__main__":
    main()
