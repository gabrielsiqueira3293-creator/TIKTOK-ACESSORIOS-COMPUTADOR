#!/usr/bin/env python3
"""Cria e acompanha uma execução do motor (uma pesquisa com os seus arquivos).

Uso:
  execucao.py nova --tema "o que viralizou essa semana" [--nicho meu-nicho] [--trilhos ads,organico]
                   [--dias 7] [--pausa sim|nao]
  execucao.py plano ID --palavras "a;b;c" --hashtags "x;y" --perfis "p1;p2" --anunciantes "id1;id2"
  execucao.py escolher ID --ads "1,3,5" --organico "2,4"     (posições do ranking; "todos" ou "top8")
  execucao.py status ID
  execucao.py ultima                                          id da execução mais recente

Pasta: motor/execucoes/AAAA-MM-DD-<tema>/ com manifest.json, rankings, analises/, relatorio.pdf, guia.pdf.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from comum import MOTOR, agora_brt, carregar_nicho, gravar_json, ler_csv, manifest, pasta_execucao, salvar_manifest, slug  # noqa: E402


def nova(a) -> str:
    cfg = carregar_nicho(a.nicho)
    base = f"{agora_brt():%Y-%m-%d}-{slug(a.tema, 30)}"
    pasta, n = MOTOR / "execucoes" / base, 2
    while pasta.exists():
        pasta, n = MOTOR / "execucoes" / f"{base}-{n}", n + 1
    (pasta / "analises").mkdir(parents=True)
    pausa = cfg.get("pausa", True) if a.pausa is None else a.pausa == "sim"
    gravar_json(pasta / "manifest.json", {
        "id": pasta.name, "nicho": cfg["nicho"], "tema": a.tema,
        "trilhos": [t.strip() for t in a.trilhos.split(",") if t.strip()],
        "dias": a.dias or cfg.get("periodo_padrao_dias", 7), "pausa": pausa,
        "criado_em": agora_brt().isoformat(timespec="minutes"), "status": "criada",
        "plano": {}, "chamadas": [], "escolhidos": {"ads": [], "organico": []},
    })
    print(pasta.name)
    return pasta.name


def plano(a) -> None:
    m = manifest(a.id)
    sep = lambda s: [x.strip() for x in (s or "").split(";") if x.strip()]  # noqa: E731
    m["plano"] = {"palavras": sep(a.palavras), "hashtags": sep(a.hashtags), "perfis": sep(a.perfis),
                  "anunciantes": sep(a.anunciantes)}
    m["status"] = "plano"
    salvar_manifest(a.id, m)
    print(json.dumps(m["plano"], ensure_ascii=False, indent=1))


def escolher(a) -> None:
    m = manifest(a.id)
    pasta = pasta_execucao(a.id)
    for trilho, valor, arq in (("ads", a.ads, "ofertas.csv"), ("organico", a.organico, "reels.csv")):
        if not valor:
            continue
        linhas = ler_csv(pasta / arq)
        if valor.startswith("top"):
            pos = list(range(1, int(valor[3:]) + 1))
        elif valor == "todos":
            pos = list(range(1, len(linhas) + 1))
        else:
            pos = [int(x) for x in valor.split(",") if x.strip()]
        m["escolhidos"][trilho] = [linhas[p - 1].get("item_id") for p in pos if 0 < p <= len(linhas)]
    m["status"] = "escolhidos"
    salvar_manifest(a.id, m)
    print(json.dumps(m["escolhidos"], ensure_ascii=False))


def status(a) -> None:
    m = manifest(a.id)
    resumo = {k: m.get(k) for k in ("id", "nicho", "tema", "trilhos", "dias", "pausa", "status", "escolhidos")}
    resumo["chamadas"] = len(m.get("chamadas", []))
    resumo["creditos"] = sum(float(c.get("creditos") or 0) for c in m.get("chamadas", []))
    resumo["arquivos"] = sorted(p.name for p in pasta_execucao(a.id).iterdir())
    print(json.dumps(resumo, ensure_ascii=False, indent=1))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("nova")
    n.add_argument("--tema", required=True)
    n.add_argument("--nicho")
    n.add_argument("--trilhos", default="ads,organico")
    n.add_argument("--dias", type=int)
    n.add_argument("--pausa", choices=["sim", "nao"])
    p = sub.add_parser("plano")
    p.add_argument("id")
    for c in ("palavras", "hashtags", "perfis", "anunciantes"):
        p.add_argument(f"--{c}")
    e = sub.add_parser("escolher")
    e.add_argument("id")
    e.add_argument("--ads")
    e.add_argument("--organico")
    s = sub.add_parser("status")
    s.add_argument("id")
    sub.add_parser("ultima")
    a = ap.parse_args()
    if a.cmd == "ultima":
        execs = sorted((MOTOR / "execucoes").glob("20*"))
        print(execs[-1].name if execs else "")
        return
    {"nova": nova, "plano": plano, "escolher": escolher, "status": status}[a.cmd](a)


if __name__ == "__main__":
    main()
