#!/usr/bin/env python3
"""Relatório de aprendizado: junta o desempenho dos NOSSOS posts e anúncios (medicao.py consolidar) com os
padrões de origem e atualiza o banco — o que funcionou aqui sobe de prioridade, o que falhou desce.

Uso: aprendizado.py rodar [--dias 7]
Saída: motor/resultados/aprendizado-AAAA-MM-DD.md e o banco atualizado.
Só entra resultado "maduro" (publicado há pelo menos --dias) e cada código é aplicado uma vez só.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import banco  # noqa: E402
import medicao  # noqa: E402
from comum import MOTOR, agora_brt, ler_csv, num  # noqa: E402

RES = MOTOR / "resultados"


def rodar(dias: int) -> dict:
    medicao.consolidar(dias)
    linhas = ler_csv(RES / "desempenho.csv")
    feito = RES / "aplicados.txt"
    aplicados = set(feito.read_text().split()) if feito.exists() else set()
    novos = [l for l in linhas if l["maduro"] == "sim" and num(l.get("indice")) is not None and l["codigo"] not in aplicados]
    for l in novos:
        for pid in filter(None, (l.get("padroes") or "").split(",")):
            try:
                banco.resultado(pid.strip(), float(l["indice"]), l["codigo"])
            except StopIteration:
                pass
        aplicados.add(l["codigo"])
    feito.write_text("\n".join(sorted(aplicados)) + "\n")

    com = [l for l in linhas if num(l.get("indice")) is not None]
    venceram = sorted([l for l in com if num(l["indice"]) >= 1.5], key=lambda l: -num(l["indice"]))
    falharam = sorted([l for l in com if num(l["indice"]) <= 0.7], key=lambda l: num(l["indice"]))
    testados = [e for e in banco.carregar() if (e.get("meu") or {}).get("n")]
    prioridades = sorted(banco.carregar(), key=lambda e: e.get("prioridade") or 0, reverse=True)[:10]
    hoje = agora_brt().date().isoformat()
    md = [f"# Aprendizado · {hoje}", "",
          f"{len(com)} peças com métrica · {len(novos)} novas aplicadas ao banco. Índice = resultado ÷ mediana dos nossos "
          "posts (views) ou anúncios (CTR). Acima de 1,5 venceu; abaixo de 0,7 falhou.", "",
          "## Venceram", "", "| código | canal | índice | padrões |", "|---|---|---|---|"]
    md += [f"| {l['codigo']} | {l['canal']} | {l['indice']} | {l['padroes']} |" for l in venceram] or ["| — | | | |"]
    md += ["", "## Falharam", "", "| código | canal | índice | padrões |", "|---|---|---|---|"]
    md += [f"| {l['codigo']} | {l['canal']} | {l['indice']} | {l['padroes']} |" for l in falharam] or ["| — | | | |"]
    md += ["", "## Concorrente × nós (padrões já testados aqui)", "",
           "| padrão | tipo | na fonte | na nossa conta (n) | prioridade |", "|---|---|---|---|---|"]
    md += [f"| {e['id']} {e['texto'][:60]} | {e['tipo']} | {e.get('desempenho_fonte')} | {e['meu']['media_indice']} ({e['meu']['n']}) | "
           f"{e['prioridade']} |" for e in testados] or ["| — | | | | |"]
    md += ["", "## O que priorizar nas próximas sugestões", "", "| padrão | tipo | prioridade |", "|---|---|---|"]
    md += [f"| {e['id']} {e['texto'][:70]} | {e['tipo']} | {e['prioridade']} |" for e in prioridades]
    (RES / f"aprendizado-{hoje}.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    return {"com_metrica": len(com), "aplicados_agora": len(novos), "venceram": len(venceram), "falharam": len(falharam),
            "relatorio": f"motor/resultados/aprendizado-{hoje}.md"}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["rodar"])
    ap.add_argument("--dias", type=int, default=7)
    a = ap.parse_args()
    print(json.dumps(rodar(a.dias), ensure_ascii=False))


if __name__ == "__main__":
    main()
