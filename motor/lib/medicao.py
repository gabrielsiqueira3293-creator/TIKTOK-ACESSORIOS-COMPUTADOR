#!/usr/bin/env python3
"""Códigos de rastreio e medição dos NOSSOS resultados.

Cada peça gerada recebe um código que aponta para a referência e os padrões de origem:
  XX-2026-11-ads-014                  base (uma ideia modelada)
  XX-2026-11-ads-014-gancho-B-cta-1   variação (o que vai no nome do anúncio / do arquivo)

Uso:
  medicao.py novo --trilho ads|org --ref ITEM_ID --execucao ID [--padroes g-0001,c-0002] [--nicho X]
  medicao.py variante BASE --gancho B [--cta 1] [--arquivo caminho]
  medicao.py registrar CODIGO --canal instagram|meta_ads --identificador MEDIA_ID_OU_NOME_DO_ANUNCIO [--publicado AAAA-MM-DD]
  medicao.py importar-instagram ARQUIVO     (resposta do Windsor, conector instagram; campos media_*)
  medicao.py importar-ads ARQUIVO           (Adson get_metrics ou Windsor facebook: ad_name, impressões, CTR, CPA…)
  medicao.py consolidar [--dias 7]          junta código ↔ métrica e calcula o índice (÷ nossa mediana)

Arquivos em motor/resultados/: codigos.csv, metricas_instagram.csv, metricas_ads.csv, desempenho.csv.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import timedelta

sys.path.insert(0, os.path.dirname(__file__))
from comum import (MOTOR, agora_brt, anexar_csv, carregar_nicho, gravar_csv, ler_csv, ler_resposta, manifest,  # noqa: E402
                   mediana, num, para_brt)

RES = MOTOR / "resultados"
CODIGOS = RES / "codigos.csv"
COLS = ["codigo", "base", "tipo", "trilho", "referencia", "execucao", "padroes", "arquivo", "canal", "identificador",
        "publicado_em", "status", "criado_em"]
COLS_IG = ["media_id", "link", "data", "tipo", "views", "alcance", "curtidas", "comentarios", "compartilhamentos",
           "salvamentos", "tempo_medio_s", "taxa_pulo", "atualizado_em"]
COLS_ADS = ["ad_name", "ad_id", "impressoes", "alcance", "cliques", "ctr", "gasto", "resultados", "cpa", "atualizado_em"]


def proximo_base(prefixo: str) -> str:
    bases = {l["base"] for l in ler_csv(CODIGOS) if l["base"].startswith(prefixo)}
    return f"{prefixo}-{len(bases) + 1:03d}"


def novo(a) -> str:
    cfg = carregar_nicho(a.nicho or (manifest(a.execucao).get("nicho") if a.execucao else None))
    hoje = agora_brt()
    base = proximo_base(f"{cfg.get('codigo', 'MX')}-{hoje:%Y}-{hoje:%m}-{a.trilho}")
    anexar_csv(CODIGOS, {"codigo": base, "base": base, "tipo": "base", "trilho": a.trilho, "referencia": a.ref,
                         "execucao": a.execucao or "", "padroes": a.padroes or "", "status": "planejado",
                         "criado_em": hoje.date().isoformat()}, COLS)
    return base


def variante(base: str, gancho: str, cta: str | None, arquivo: str | None) -> str:
    linhas = ler_csv(CODIGOS)
    b = next((l for l in linhas if l["codigo"] == base), None)
    if not b:
        raise SystemExit(f"Base {base} não existe (crie com medicao.py novo)")
    cod = f"{base}-gancho-{gancho}" + (f"-cta-{cta}" if cta else "")
    if any(l["codigo"] == cod for l in linhas):
        if arquivo:
            for l in linhas:
                if l["codigo"] == cod:
                    l["arquivo"] = ";".join(sorted(set(filter(None, (l.get("arquivo") or "").split(";") + [arquivo]))))
            gravar_csv(CODIGOS, linhas, COLS)
        return cod
    anexar_csv(CODIGOS, {**b, "codigo": cod, "tipo": "variante", "arquivo": arquivo or "", "status": "gerado",
                         "criado_em": agora_brt().date().isoformat()}, COLS)
    return cod


def registrar(a) -> None:
    linhas = ler_csv(CODIGOS)
    achou = False
    for l in linhas:
        if l["codigo"] == a.codigo:
            l.update({"canal": a.canal, "identificador": a.identificador, "status": "publicado",
                      "publicado_em": a.publicado or agora_brt().date().isoformat()})
            achou = True
    if not achou:
        raise SystemExit(f"Código {a.codigo} não existe")
    gravar_csv(CODIGOS, linhas, COLS)
    print("ok")


def _upsert(caminho, novas: list[dict], chave: str, colunas: list[str]) -> int:
    atuais = {l[chave]: l for l in ler_csv(caminho)}
    for n in novas:
        if n.get(chave):
            atuais[n[chave]] = {**atuais.get(n[chave], {}), **{k: v for k, v in n.items() if v not in (None, "")}}
    gravar_csv(caminho, list(atuais.values()), colunas)
    return len(novas)


def importar_instagram(arquivo: str) -> int:
    resp = ler_resposta(arquivo)
    rows = resp.get("data") or resp.get("rows") or []
    hoje = agora_brt().date().isoformat()
    novas = []
    for r in rows:
        d = para_brt(r.get("timestamp"))
        novas.append({
            "media_id": str(r.get("media_id") or ""), "link": r.get("media_permalink", ""),
            "data": d.date().isoformat() if d else "", "tipo": r.get("media_type") or r.get("media_product_type", ""),
            "views": r.get("media_views") or r.get("media_video_views") or r.get("media_plays") or r.get("views"),
            "alcance": r.get("media_reach"), "curtidas": r.get("media_like_count"), "comentarios": r.get("media_comments_count"),
            "compartilhamentos": r.get("media_shares"), "salvamentos": r.get("media_saved"),
            "tempo_medio_s": (num(r.get("media_reel_avg_watch_time")) or 0) / 1000 if r.get("media_reel_avg_watch_time") else None,
            "taxa_pulo": r.get("media_reel_skip_rate"), "atualizado_em": hoje})
    return _upsert(RES / "metricas_instagram.csv", novas, "media_id", COLS_IG)


def importar_ads(arquivo: str) -> int:
    resp = ler_resposta(arquivo)
    rows = resp.get("data") or resp.get("rows") or resp.get("ads") or resp.get("items") or []
    hoje = agora_brt().date().isoformat()
    pega = lambda r, *ks: next((r[k] for k in ks if r.get(k) not in (None, "")), None)  # noqa: E731
    novas = [{"ad_name": pega(r, "ad_name", "name", "adName"), "ad_id": pega(r, "ad_id", "id", "adId"),
              "impressoes": pega(r, "impressions"), "alcance": pega(r, "reach"), "cliques": pega(r, "clicks", "link_clicks"),
              "ctr": pega(r, "ctr", "link_ctr"), "gasto": pega(r, "spend"),
              "resultados": pega(r, "purchases", "results", "conversions", "actions_purchase"),
              "cpa": pega(r, "cpa", "cost_per_result", "cost_per_purchase"), "atualizado_em": hoje} for r in rows]
    return _upsert(RES / "metricas_ads.csv", novas, "ad_name", COLS_ADS)


def consolidar(dias: int) -> dict:
    cods = [l for l in ler_csv(CODIGOS) if l.get("status") == "publicado"]
    ig = {l["media_id"]: l for l in ler_csv(RES / "metricas_instagram.csv")}
    ads = ler_csv(RES / "metricas_ads.csv")
    med_views = mediana([num(l["views"]) for l in ig.values()])
    med_ctr = mediana([num(l["ctr"]) for l in ads])
    limite = (agora_brt() - timedelta(days=dias)).date().isoformat()
    saida = []
    for c in cods:
        linha = {"codigo": c["codigo"], "base": c["base"], "padroes": c["padroes"], "canal": c["canal"],
                 "publicado_em": c["publicado_em"], "maduro": "sim" if c["publicado_em"] <= limite else "não"}
        if c["canal"] == "instagram" and c["identificador"] in ig:
            m = ig[c["identificador"]]
            v = num(m["views"])
            linha.update({"views": m["views"], "compartilhamentos": m["compartilhamentos"], "salvamentos": m["salvamentos"],
                          "taxa_pulo": m["taxa_pulo"], "indice": round(v / med_views, 2) if (v is not None and med_views) else ""})
        elif c["canal"] == "meta_ads":
            ms = [x for x in ads if c["codigo"] in (x.get("ad_name") or "")]
            if ms:
                ctr = mediana([num(x["ctr"]) for x in ms])
                linha.update({"ctr": ctr, "cpa": mediana([num(x["cpa"]) for x in ms]), "gasto": sum(num(x["gasto"]) or 0 for x in ms),
                              "indice": round(ctr / med_ctr, 2) if (ctr and med_ctr) else ""})
        saida.append(linha)
    cols = ["codigo", "base", "padroes", "canal", "publicado_em", "maduro", "views", "compartilhamentos", "salvamentos",
            "taxa_pulo", "ctr", "cpa", "gasto", "indice"]
    gravar_csv(RES / "desempenho.csv", saida, cols)
    return {"publicados": len(cods), "com_metrica": sum(1 for l in saida if l.get("indice") not in ("", None)),
            "maduros": sum(1 for l in saida if l["maduro"] == "sim")}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["novo", "variante", "registrar", "importar-instagram", "importar-ads", "consolidar"])
    ap.add_argument("pos", nargs="*")
    ap.add_argument("--trilho")
    ap.add_argument("--ref")
    ap.add_argument("--execucao")
    ap.add_argument("--padroes")
    ap.add_argument("--nicho")
    ap.add_argument("--gancho")
    ap.add_argument("--cta")
    ap.add_argument("--arquivo")
    ap.add_argument("--canal", choices=["instagram", "meta_ads"])
    ap.add_argument("--identificador")
    ap.add_argument("--publicado")
    ap.add_argument("--dias", type=int, default=7)
    a = ap.parse_args()
    if a.cmd == "novo":
        print(novo(a))
    elif a.cmd == "variante":
        print(variante(a.pos[0], a.gancho, a.cta, a.arquivo))
    elif a.cmd == "registrar":
        a.codigo = a.pos[0]
        registrar(a)
    elif a.cmd == "importar-instagram":
        print(json.dumps({"importados": importar_instagram(a.pos[0])}))
    elif a.cmd == "importar-ads":
        print(json.dumps({"importados": importar_ads(a.pos[0])}))
    else:
        print(json.dumps(consolidar(a.dias), ensure_ascii=False))


if __name__ == "__main__":
    main()
