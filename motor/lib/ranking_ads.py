#!/usr/bin/env python3
"""Trilho pago: junta os anúncios coletados, filtra o que é do nicho, agrupa as variações de cada oferta e
ranqueia pelo sinal de vencedor (dias no ar + número de variações + ainda ativo).

Uso: ranking_ads.py ID [--top 8]

Saídas na pasta da execução:
  ads.csv            um anúncio por linha (só os do nicho), com dias no ar
  ofertas.csv        uma oferta por linha (mesmo anunciante + mesmo destino), ranqueada
  ranking_ads.md     a tabela curta da pausa ("achei N, estes parecem os melhores")

Medido: datas de primeira/última exibição, ativo, versões, formato, destino.
Inferido: "vencedor" (a Biblioteca não mostra gasto nem resultado no Brasil).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(__file__))
from comum import carregar_nicho, chave, gravar_csv, manifest, pasta_execucao, slug  # noqa: E402
from normalizar import anuncio, linhas_de, respostas  # noqa: E402

COLS_ADS = ["item_id", "id", "url", "impressoes", "gasto", "anunciante", "anunciante_id", "seguidores_anunciante", "formato", "titulo", "texto",
            "descricao", "cta", "destino", "dominio", "primeira", "ultima", "ativo", "dias_no_ar", "versoes",
            "posicionamentos", "dinamico", "media_url", "oferta_id"]
COLS_OF = ["pos", "item_id", "anunciante", "anunciante_id", "seguidores_anunciante", "destino", "tipo_destino",
           "n_anuncios", "n_ativos", "dias_max", "primeira", "versoes_max", "formatos", "ctas", "vencedor", "score",
           "anuncio_exemplo", "url_exemplo", "titulo_exemplo", "texto_exemplo", "gasto_visivel"]
REDES = ("instagram.com", "facebook.com", "fb.me", "api.whatsapp.com", "wa.me", "m.me")


def relevante(ad: dict, termos: list[str], excluir: list[str]) -> bool:
    if any(x.lower() in str(ad.get("anunciante") or "").lower() for x in excluir):
        return False
    alvo = " ".join(str(ad.get(k) or "") for k in ("titulo", "texto", "descricao", "destino", "anunciante")).lower()
    return not termos or any(t.lower() in alvo for t in termos)


def tipo_destino(dominio: str, destino: str) -> str:
    if not destino:
        return "sem link"
    if "whatsapp" in dominio or dominio == "wa.me":
        return "WhatsApp"
    if dominio.endswith(REDES[:3]) or "instagram.com" in dominio:
        return "perfil/rede social"
    if any(p in dominio for p in ("pay.", "checkout", "kiwify", "hotmart", "eduzz", "monetizze", "ticto", "perfectpay",
                                  "braip", "greenn", "cakto", "lastlink", "pepper")):
        return "checkout direto"
    if "quiz" in destino.lower():
        return "quiz"
    return "página"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("id")
    ap.add_argument("--top", type=int, default=8)
    a = ap.parse_args()
    m = manifest(a.id)
    cfg = carregar_nicho(m.get("nicho"))
    busca = cfg.get("busca", {})
    termos, excluir = busca.get("termos_relevancia", []), busca.get("excluir_anunciantes", [])
    dias_alerta = (cfg.get("alertas") or {}).get("anuncio_dias", 30)

    todos: dict[str, dict] = {}
    for _, resp in respostas(a.id, {"ads_search_ads", "ads_get_advertiser_ads", "ads_get_ad"}):
        for r in linhas_de(resp):
            ad = anuncio(r)
            if ad["id"]:
                todos[ad["id"]] = {**(todos.get(ad["id"]) or ad), **{k: v for k, v in ad.items() if v not in ("", None)}}
    ads = [ad for ad in todos.values() if relevante(ad, termos, excluir)]

    grupos: dict[str, list[dict]] = defaultdict(list)
    for ad in ads:
        k = ad["destino_norm"] if ad.get("destino_norm") and not ad.get("dominio", "").endswith(REDES) \
            else f"{ad['anunciante_id']}|{ad.get('dominio', '')}"
        ad["oferta_id"] = f"of-{slug(ad['anunciante'], 20)}-{chave('oferta', {'k': k})[:6]}"
        grupos[ad["oferta_id"]].append(ad)

    ofertas = []
    for oid, g in grupos.items():
        g.sort(key=lambda x: (x.get("dias_no_ar") or 0), reverse=True)
        ex = g[0]
        dias = max((x.get("dias_no_ar") or 0) for x in g)
        ativos = sum(1 for x in g if x.get("ativo") == "sim")
        vers = [int(x["versoes"]) for x in g if str(x.get("versoes", "")).isdigit()]
        variacoes = len(g) + max(0, sum(vers) - len(vers))
        score = math.log1p(dias) * math.log1p(variacoes) * (1.0 if ativos else 0.5)
        ofertas.append({
            "item_id": oid, "anunciante": ex["anunciante"], "anunciante_id": ex["anunciante_id"],
            "seguidores_anunciante": ex.get("seguidores_anunciante"), "destino": ex.get("destino", ""),
            "tipo_destino": tipo_destino(ex.get("dominio", ""), ex.get("destino", "")),
            "n_anuncios": len(g), "n_ativos": ativos, "dias_max": dias,
            "primeira": min((x["primeira"] for x in g if x.get("primeira")), default=""),
            "versoes_max": max(vers) if vers else "", "formatos": ", ".join(sorted({x["formato"] for x in g if x.get("formato")})),
            "ctas": ", ".join(sorted({x["cta"] for x in g if x.get("cta")})),
            "vencedor": "sim" if (dias >= dias_alerta and ativos and (len(g) >= 3 or (vers and max(vers) >= 3))) else "não",
            "score": round(score, 2), "anuncio_exemplo": ex["id"], "url_exemplo": ex["url"],
            "titulo_exemplo": ex.get("titulo", "")[:120], "texto_exemplo": " ".join(ex.get("texto", "").split())[:300],
            # a Biblioteca às vezes mostra alcance e gasto (faixas) de anúncios encerrados: é dado MEDIDO
            "gasto_visivel": "; ".join(f"{x['gasto']} ({x.get('impressoes', '')} impr., {x.get('primeira', '')}→{x.get('ultima', '')})"
                                       for x in g if x.get("gasto") not in (None, "", "indisponível")),
        })
    ofertas.sort(key=lambda o: o["score"], reverse=True)
    for i, o in enumerate(ofertas, 1):
        o["pos"] = i

    pasta = pasta_execucao(a.id)
    gravar_csv(pasta / "ads.csv", sorted(ads, key=lambda x: (x.get("dias_no_ar") or 0), reverse=True), COLS_ADS)
    gravar_csv(pasta / "ofertas.csv", ofertas, COLS_OF)
    linhas = [f"# Anúncios · {m.get('tema', '')}", "",
              f"{len(todos)} anúncios coletados, {len(ads)} do nicho, {len(ofertas)} ofertas "
              f"(variações agrupadas por anunciante + destino). **Medido:** dias no ar, ativos, nº de anúncios. "
              f"**Inferido:** vencedor = no ar há {dias_alerta}+ dias, ativo e com 3+ variações.", "",
              "Gasto e impressões aparecem só quando a Biblioteca mostra (faixas, anúncios encerrados): é dado medido.", "",
              "| # | anunciante | destino | anúncios (ativos) | dias no ar | formatos | vencedor | gasto visível |", "|---|---|---|---|---|---|---|---|"]
    for o in ofertas[: max(a.top * 2, 15)]:
        linhas.append(f"| {o['pos']} | {o['anunciante']} | {o['tipo_destino']}: {o['destino'][:50]} | "
                      f"{o['n_anuncios']} ({o['n_ativos']}) | {o['dias_max']} | {o['formatos']} | {o['vencedor']} | "
                      f"{o['gasto_visivel'][:90] or '—'} |")
    (pasta / "ranking_ads.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(json.dumps({"anuncios": len(todos), "do_nicho": len(ads), "ofertas": len(ofertas),
                      "vencedores": sum(1 for o in ofertas if o["vencedor"] == "sim"),
                      "sugeridos": [o["item_id"] for o in ofertas[: a.top]]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
