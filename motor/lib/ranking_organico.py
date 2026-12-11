#!/usr/bin/env python3
"""Trilho orgânico: junta os Reels coletados, calcula o índice de viralização relativo ao tamanho do perfil e
ranqueia o período pedido.

  índice do perfil     = visualizações ÷ mediana de visualizações do próprio perfil (precisa de 4+ Reels)
  índice de seguidores = (visualizações ÷ seguidores) ÷ mediana dessa razão entre todos os Reels coletados
  score                = média geométrica dos dois (ou o que existir)
Assim um perfil pequeno com um Reels fora da curva aparece ao lado de um perfil grande.

Uso: ranking_organico.py ID [--top 8] [--dias N]

Saídas: reels.csv (período, ranqueado), perfis.csv (quem performa e quem vale seguir), ranking_organico.md,
e uma linha por perfil em motor/cache/perfis_historico.csv (para o alerta de crescimento).
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from collections import defaultdict
from datetime import timedelta

sys.path.insert(0, os.path.dirname(__file__))
from comum import MOTOR, agora_brt, anexar_csv, gravar_csv, ler_csv, manifest, mediana, num, pasta_execucao  # noqa: E402
from normalizar import linhas_de, perfil, reel, respostas  # noqa: E402

COLS_REELS = ["pos", "item_id", "perfil", "seguidores", "link", "data", "hora", "dia_semana", "duracao_s",
              "visualizacoes", "curtidas", "comentarios", "compartilhamentos", "salvamentos", "indice_perfil",
              "indice_seguidores", "score", "fora_da_curva", "primeira_linha", "hashtags", "audio", "publi"]
COLS_PERFIS = ["perfil", "nome", "seguidores", "n_reels", "mediana_views", "views_por_seguidor", "fora_da_curva",
               "melhor_indice", "melhor_reel", "seguir", "origem"]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("id")
    ap.add_argument("--top", type=int, default=8)
    ap.add_argument("--dias", type=int)
    a = ap.parse_args()
    m = manifest(a.id)
    dias = a.dias or m.get("dias") or 7
    sementes = {p.lower() for p in (m.get("plano") or {}).get("perfis", [])}

    perfis: dict[str, dict] = {}
    for _, r in respostas(a.id, {"instagram_get_profile"}):
        p = perfil(r)
        if p["perfil"]:
            perfis[p["perfil"]] = p
    for l in ler_csv(MOTOR / "cache" / "perfis_historico.csv"):  # seguidores de execuções anteriores
        perfis.setdefault(l["perfil"], {"perfil": l["perfil"], "nome": "", "seguidores": num(l["seguidores"])})

    reels: dict[str, dict] = {}
    for _, r in respostas(a.id, {"instagram_get_reels", "instagram_get_posts", "instagram_search_posts", "instagram_get_post"}):
        for row in linhas_de(r):
            x = reel(row)
            if x["formato"] in ("", "video") and x["link"]:
                reels[x["item_id"]] = {**(reels.get(x["item_id"]) or x), **{k: v for k, v in x.items() if v not in ("", None)}}

    por_perfil = defaultdict(list)
    for x in reels.values():
        por_perfil[x["perfil"]].append(x)
    # mediana do perfil com os Reels dos últimos 120 dias: Reels fixados antigos (anos atrás) distorcem a base
    limite_base = (agora_brt() - timedelta(days=120)).date().isoformat()

    def base(xs):
        recentes = [x for x in xs if (x.get("data") or "") >= limite_base]
        return recentes if len(recentes) >= 4 else xs

    med_perfil = {p: mediana([num(x["visualizacoes"]) for x in base(xs)]) if len(base(xs)) >= 4 else None
                  for p, xs in por_perfil.items()}
    razoes = []
    for x in reels.values():
        seg = num((perfis.get(x["perfil"]) or {}).get("seguidores"))
        v = num(x["visualizacoes"])
        x["seguidores"] = int(seg) if seg else ""
        x["_razao"] = (v / seg) if (v is not None and seg) else None
        if x["_razao"] is not None:
            razoes.append(x["_razao"])
    med_razao = mediana(razoes)

    corte = (agora_brt() - timedelta(days=dias)).date().isoformat()
    periodo = []
    for x in reels.values():
        v, mp = num(x["visualizacoes"]), med_perfil.get(x["perfil"])
        ip = (v / mp) if (v is not None and mp) else None
        iseg = (x["_razao"] / med_razao) if (x["_razao"] is not None and med_razao) else None
        partes = [i for i in (ip, iseg) if i]
        x["indice_perfil"] = round(ip, 2) if ip is not None else ""
        x["indice_seguidores"] = round(iseg, 2) if iseg is not None else ""
        x["score"] = round(math.exp(sum(math.log(i) for i in partes) / len(partes)), 2) if partes else ""
        x["fora_da_curva"] = "sim" if (ip or 0) >= 2 else "não"
        if x.get("data", "") >= corte:
            periodo.append(x)
    periodo.sort(key=lambda x: (x["score"] if x["score"] != "" else -1, num(x["visualizacoes"]) or 0), reverse=True)
    for i, x in enumerate(periodo, 1):
        x["pos"] = i

    linhas_perfis = []
    for p, xs in por_perfil.items():
        info = perfis.get(p, {})
        seg = num(info.get("seguidores"))
        mv = med_perfil.get(p)
        melhor = max(xs, key=lambda x: x["indice_perfil"] if x["indice_perfil"] != "" else 0)
        vps = (mv / seg) if (mv and seg) else None
        fora = sum(1 for x in xs if x["fora_da_curva"] == "sim")
        linhas_perfis.append({
            "perfil": p, "nome": info.get("nome", ""), "seguidores": int(seg) if seg else "", "n_reels": len(xs),
            "mediana_views": int(mv) if mv else "", "views_por_seguidor": round(vps, 2) if vps else "",
            "fora_da_curva": fora, "melhor_indice": melhor["indice_perfil"], "melhor_reel": melhor["link"],
            "seguir": "sim" if (fora >= 1 and (vps or 0) >= (med_razao or 0)) else "não",
            "origem": "semente" if p in sementes else "descoberto",
        })
        if seg:
            anexar_csv(MOTOR / "cache" / "perfis_historico.csv",
                       {"data": agora_brt().date().isoformat(), "perfil": p, "seguidores": int(seg)},
                       ["data", "perfil", "seguidores"])
    linhas_perfis.sort(key=lambda l: (l["fora_da_curva"], l["views_por_seguidor"] or 0), reverse=True)

    pasta = pasta_execucao(a.id)
    gravar_csv(pasta / "reels.csv", periodo, COLS_REELS)
    gravar_csv(pasta / "perfis.csv", linhas_perfis, COLS_PERFIS)
    md = [f"# Reels · {m.get('tema', '')} · últimos {dias} dias", "",
          f"{len(reels)} Reels coletados de {len(por_perfil)} perfis; {len(periodo)} no período. **Medido:** "
          "visualizações, curtidas, comentários, data, duração, seguidores. **Indisponível:** salvamentos e "
          "compartilhamentos (o Instagram não publica para quem não é dono). **Calculado:** índices.", "",
          "| # | perfil | data | views | índice perfil | índice seguidores | primeira linha |", "|---|---|---|---|---|---|---|"]
    for x in periodo[: max(a.top * 2, 15)]:
        md.append(f"| {x['pos']} | @{x['perfil']} | {x['data']} | {x['visualizacoes']} | {x['indice_perfil']} | "
                  f"{x['indice_seguidores']} | {x['primeira_linha'][:70]} |")
    (pasta / "ranking_organico.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(json.dumps({"reels": len(reels), "perfis": len(por_perfil), "no_periodo": len(periodo),
                      "fora_da_curva": sum(1 for x in periodo if x["fora_da_curva"] == "sim"),
                      "sugeridos": [x["item_id"] for x in periodo[: a.top]]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
