#!/usr/bin/env python3
"""Lê a página de destino das ofertas escolhidas e extrai o que dá para medir: preços, "de/por", bônus,
garantia, planos, urgência, order bump, entrega, prova social, checkout e tipo de funil.

A página vem do Manifold (seo_get_page com include ["text","links"], grátis). O Claude completa a
promessa principal e corrige o que o texto não deixar claro. Página montada só por JavaScript volta vazia:
fica marcada "não lida", nunca inventada.

Uso: oferta.py ID            (usa manifest.escolhidos.ads; sem escolha, as 8 primeiras de ofertas.csv)
Saída: ofertas_detalhe.json e ofertas_detalhe.md na pasta da execução.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from comum import gravar_json, ler_csv, manifest, pasta_execucao  # noqa: E402
from normalizar import destino_normalizado, paginas  # noqa: E402

CHECKOUTS = {"hotmart": "Hotmart", "kiwify": "Kiwify", "eduzz": "Eduzz", "monetizze": "Monetizze", "ticto": "Ticto",
             "perfectpay": "PerfectPay", "braip": "Braip", "greenn": "Greenn", "cakto": "Cakto", "lastlink": "Lastlink",
             "pepper": "Pepper", "yampi": "Yampi", "cartpanda": "CartPanda", "stripe": "Stripe", "pagar.me": "Pagar.me",
             "mercadopago": "Mercado Pago", "appmax": "Appmax", "doppus": "Doppus", "celetus": "Celetus",
             "pagtrust": "PagTrust", "payt": "Payt", "sun.eduzz": "Eduzz", "kirvano": "Kirvano", "hubla": "Hubla"}
URGENCIA = ["termina hoje", "só hoje", "apenas hoje", "última chance", "últimas vagas", "tempo limitado",
            "oferta especial", "vagas limitadas", "encerra", "acaba hoje", "por tempo limitado", "lote"]
BUMP = ["order bump", "leve também", "adicione", "aproveite e leve", "oferta exclusiva no checkout", "upsell"]
ENTREGA = {"WhatsApp": "whatsapp", "e-mail": "e-mail", "área de membros": "área de membros",
           "acesso imediato": "acesso imediato", "download": "download", "PDF": "pdf"}
PROVA = ["depoimento", "alunos", "avaliações", "clientes", "⭐", "estrelas", "mil pessoas"]
PRECO = re.compile(r"R\$\s?\d{1,3}(?:\.\d{3})*(?:,\d{2})?")


def reais(s: str) -> float:
    return float(s.replace("R$", "").strip().replace(".", "").replace(",", "."))


NUMEROS = {"um": 1, "uma": 1, "dois": 2, "duas": 2, "três": 3, "tres": 3, "quatro": 4, "cinco": 5, "seis": 6,
           "sete": 7, "oito": 8, "nove": 9, "dez": 10, "quinze": 15, "trinta": 30}
CONTEXTO_PRECO = re.compile(r"(por apenas|apenas|à vista|a vista|pagamento único|pagamento unico|ou \d+x|\d+x de|"
                            r"investimento|de r\$|por r\$|quero|comprar|garantir|liberar|kit completo|pacote|plano|"
                            r"acesso|oferta|desconto|/m[eê]s|valor)", re.I)


def _n(txt: str) -> int | None:
    txt = txt.strip().lower()
    return int(txt) if txt.isdigit() else NUMEROS.get(txt)


def precos_de_venda(t: str) -> list[str]:
    """Preço de venda ≠ qualquer R$ da página (exemplos de cálculo também têm R$). Fica o valor que aparece
    perto de palavras de compra e, de preferência, repetido (preço de venda costuma aparecer 2+ vezes)."""
    contagem, ordem = {}, []
    for m in PRECO.finditer(t):
        v = re.sub(r"\s", " ", m.group(0))
        janela = t[max(0, m.start() - 70): m.end() + 50]
        if not CONTEXTO_PRECO.search(janela):
            continue
        if v not in contagem:
            ordem.append(v)
        contagem[v] = contagem.get(v, 0) + 1
    return sorted(ordem, key=lambda v: (-contagem[v], ordem.index(v)))


def analisar_pagina(pag: dict | None, destino: str) -> dict:
    if not pag or not (pag.get("texto") or "").strip():
        return {"lida": False, "motivo": "página sem texto (montada por JavaScript ou bloqueada)", "destino": destino}
    t = pag["texto"]
    tl = t.lower()
    precos = precos_de_venda(t)
    parcelas = re.findall(r"(\d{1,2})\s?x\s+de\s+(R\$\s?[\d.,]+)", t, flags=re.I)
    de_por = re.findall(r"de\s+(R\$\s?[\d.,]+)\s+(?:por|para)\s*(?:apenas|só|somente)?:?\s+(R\$\s?[\d.,]+)", t, flags=re.I)
    if not de_por:  # "De R$ 197,00 R$ 47,00" (sem o "por")
        de_por = re.findall(r"\bde\s+(R\$\s?[\d.,]+)\s+(R\$\s?[\d.,]+)", t, flags=re.I)
    bonus_nomes = [b.strip(" .:—-") for b in re.findall(r"b[ôo]nus\s*(?:#?\d+)?\s*[:\-—]\s*([^.!?\n]{3,70})", t, flags=re.I)]
    bonus_nomes = list(dict.fromkeys(bonus_nomes))
    presentes = re.search(r"mais\s+(\d+|\w+)\s+(?:presentes|b[ôo]nus)", tl)
    garantia = (re.search(r"garantia[^.]{0,40}?\b(\d{1,2}|sete|quinze|trinta)\s+dias", tl)
                or re.search(r"\b(\d{1,2}|sete|quinze|trinta)\s+dias\s+de\s+garantia", tl))
    checkout = []
    for l in pag.get("links") or []:
        u = (l.get("url") or "").lower()
        for k, nome in CHECKOUTS.items():
            if k in u and not any(c["url"] == l.get("url") for c in checkout):
                checkout.append({"plataforma": nome, "texto": l.get("text", ""), "url": l.get("url")})
                break
    plataformas = sorted({c["plataforma"] for c in checkout})
    planos = max(len({c["url"] for c in checkout}), len(re.findall(r"\b(?:plano|pacote)\s+(?:b[áa]sico|completo|premium|vip|essencial|pro)\b", tl)))
    valor_parcela = {re.sub(r"\s", " ", v) for _, v in parcelas}
    valores = sorted({reais(p) for p in precos if reais(p) > 0 and p not in valor_parcela})
    de_por = list(dict.fromkeys(de_por))
    prova = [p for p in PROVA if p in tl]
    numeros_prova = re.findall(r"([\d.]+\s+(?:pessoas|alunos|clientes)[^.]{0,40})", t)
    return {
        "lida": True, "destino": destino, "titulo": pag.get("titulo", ""), "subtitulos": (pag.get("h2") or [])[:8],
        "palavras": pag.get("palavras"), "precos": precos[:6], "menor_preco": min(valores) if valores else None,
        "parcelas": list(dict.fromkeys(f"{n}x de {v.rstrip('.')}" for n, v in parcelas))[:2],
        "de_por": [{"de": a, "por": b} for a, b in de_por][:3],
        "bonus": max(len(bonus_nomes), (_n(presentes.group(1)) or 0) if presentes else 0,
                     len(set(re.findall(r"b[ôo]nus\s*#\s*(\d+)", tl)))),
        "bonus_nomes": bonus_nomes[:10],
        "garantia_dias": _n(garantia.group(1)) if garantia else None,
        "planos": planos, "urgencia": [u for u in URGENCIA if u in tl],
        "order_bump": [b for b in BUMP if b in tl], "entrega": [k for k, v in ENTREGA.items() if v in tl],
        "prova_social": prova + [n.strip() for n in numeros_prova[:3]], "checkout": checkout, "plataformas": plataformas,
        "funil": "checkout direto" if not t.strip() and checkout else ("página de vendas → checkout"
                                                                         if (precos and checkout) else
                                                                         "página de vendas" if precos else "página de captura/conteúdo"),
        "promessa": "",  # o Claude preenche (frase principal da página)
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("id")
    ap.add_argument("--top", type=int, default=8)
    a = ap.parse_args()
    m = manifest(a.id)
    pasta = pasta_execucao(a.id)
    ofertas = ler_csv(pasta / "ofertas.csv")
    escolhidos = set(m.get("escolhidos", {}).get("ads") or [o["item_id"] for o in ofertas[: a.top]])
    pags = paginas(a.id)
    anuncios = ler_csv(pasta / "ads.csv")
    saida = {}
    for o in ofertas:
        if o["item_id"] not in escolhidos:
            continue
        if o["tipo_destino"] in ("perfil/rede social", "WhatsApp", "sem link"):
            # o anúncio leva para o perfil/WhatsApp, mas outros anúncios do MESMO anunciante podem levar à página de venda
            outras = [ad["destino"] for ad in anuncios if ad.get("anunciante_id") == o.get("anunciante_id")
                      and pags.get(destino_normalizado(ad.get("destino", "")))]
            if outras:
                saida[o["item_id"]] = {"anunciante": o["anunciante"], "destino_do_anuncio": o["destino"],
                                       "nota": f"o anúncio leva para {o['tipo_destino']}; a venda final está em {outras[0]} "
                                               f"(destino de outros anúncios do mesmo anunciante)",
                                       **analisar_pagina(pags.get(destino_normalizado(outras[0])), outras[0])}
            else:
                saida[o["item_id"]] = {"lida": False, "destino": o["destino"],
                                       "motivo": f"destino é {o['tipo_destino']} (a venda acontece fora de uma página)"}
            continue
        saida[o["item_id"]] = {"anunciante": o["anunciante"], **analisar_pagina(pags.get(destino_normalizado(o["destino"])), o["destino"])}
    gravar_json(pasta / "ofertas_detalhe.json", saida)
    md = ["# Ofertas · o que a página mostra", "",
          "| oferta | anunciante | preço(s) | bônus | garantia | checkout | funil | urgência |", "|---|---|---|---|---|---|---|---|"]
    for k, v in saida.items():
        if not v.get("lida"):
            md.append(f"| {k} | {v.get('anunciante', '')} | não lida: {v.get('motivo', '')} | | | | | |")
            continue
        md.append(f"| {k} | {v['anunciante']} | {' / '.join(v['precos'][:3])} | {v['bonus']} | "
                  f"{(str(v['garantia_dias']) + ' dias') if v['garantia_dias'] else '—'} | {', '.join(v['plataformas']) or '—'} | "
                  f"{v['funil']} | {', '.join(v['urgencia'][:3]) or '—'} |")
    (pasta / "ofertas_detalhe.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    faltam = [o["destino"] for o in ofertas if o["item_id"] in escolhidos and o["tipo_destino"] not in
              ("perfil/rede social", "WhatsApp", "sem link") and not pags.get(destino_normalizado(o["destino"]))]
    print(json.dumps({"ofertas": len(saida), "lidas": sum(1 for v in saida.values() if v.get("lida")),
                      "paginas_faltando": faltam}, ensure_ascii=False))


if __name__ == "__main__":
    main()
