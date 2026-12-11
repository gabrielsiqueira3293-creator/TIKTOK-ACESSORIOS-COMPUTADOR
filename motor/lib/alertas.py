#!/usr/bin/env python3
"""Alertas da pesquisa semanal:
  1. anúncio de concorrente no ar há X dias ou mais (padrão 30), marcando os que entraram no radar agora;
  2. perfil do nicho crescendo rápido (seguidores, comparando com a medição de 6+ dias atrás);
  3. assunto que disparou nas notícias (linhas de noticias.md que começam com "ALERTA:").

Uso: alertas.py [ID]   (sem ID, usa a execução mais recente)
Saída: alertas.md na pasta da execução e um resumo em JSON.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import defaultdict
from datetime import date

sys.path.insert(0, os.path.dirname(__file__))
from comum import MOTOR, carregar_nicho, ler_csv, manifest, num, pasta_execucao  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("id", nargs="?")
    a = ap.parse_args()
    execs = sorted(p.name for p in (MOTOR / "execucoes").glob("20*"))
    eid = a.id or (execs[-1] if execs else None)
    if not eid:
        raise SystemExit("Nenhuma execução ainda")
    m = manifest(eid)
    cfg = carregar_nicho(m.get("nicho"))
    al = cfg.get("alertas") or {}
    dias_lim, cresc_lim = al.get("anuncio_dias", 30), al.get("crescimento_perfil_pct", 20)
    pasta = pasta_execucao(eid)

    antes = set()
    for e in execs:
        if e < eid:
            antes |= {o["item_id"] for o in ler_csv(MOTOR / "execucoes" / e / "ofertas.csv") if (num(o["dias_max"]) or 0) >= dias_lim}
    todos_ads = [o for o in ler_csv(pasta / "ofertas.csv") if (num(o["dias_max"]) or 0) >= dias_lim and (num(o["n_ativos"]) or 0) > 0]
    # alerta é para o que importa: só as ofertas que o ranking marca como vencedoras (30+ dias, ativas e com
    # 3+ variações) ou que já estão no radar como novas; no máximo 10, na ordem do ranking
    ads = [o for o in todos_ads if o.get("vencedor") == "sim"][:10]
    resto = len(todos_ads) - len(ads)

    hist = defaultdict(list)
    for l in ler_csv(MOTOR / "cache" / "perfis_historico.csv"):
        hist[l["perfil"]].append((l["data"], num(l["seguidores"])))
    crescendo = []
    for p, xs in hist.items():
        xs.sort()
        ult_d, ult = xs[-1]
        antigos = [x for x in xs if (date.fromisoformat(ult_d) - date.fromisoformat(x[0])).days >= 6]
        if antigos and antigos[-1][1] and ult:
            pct = (ult - antigos[-1][1]) / antigos[-1][1] * 100
            if pct >= cresc_lim:
                crescendo.append((p, antigos[-1][1], ult, round(pct, 1)))

    noticias = []
    nmd = pasta / "noticias.md"
    if nmd.exists():
        noticias = [l.strip()[7:].strip() for l in nmd.read_text(encoding="utf-8").splitlines() if l.strip().upper().startswith("ALERTA:")]

    md = [f"# Alertas · {eid}", "", f"## Anúncios no ar há {dias_lim}+ dias", ""]
    md += [f"- {'🆕 ' if o['item_id'] not in antes else ''}**{o['anunciante']}** · {o['dias_max']} dias · {o['n_anuncios']} anúncios "
           f"({o['n_ativos']} ativos) · {o['destino'][:90]}" for o in ads] or ["- nenhum"]
    if resto > 0:
        md.append(f"- (+{resto} ofertas com 30+ dias no ar e menos variações: ver ofertas.csv)")
    md += ["", f"## Perfis crescendo {cresc_lim}%+ na semana", ""]
    md += [f"- @{p}: {int(a0)} → {int(a1)} seguidores (+{pct}%)" for p, a0, a1, pct in crescendo] or ["- nenhum (precisa de 2 medições com 6+ dias de intervalo)"]
    md += ["", "## Notícias", ""] + ([f"- {n}" for n in noticias] or ["- nenhum assunto disparou"])
    (pasta / "alertas.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(json.dumps({"execucao": eid, "anuncios": len(ads), "anuncios_novos": sum(1 for o in ads if o["item_id"] not in antes),
                      "perfis_crescendo": len(crescendo), "noticias": len(noticias)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
