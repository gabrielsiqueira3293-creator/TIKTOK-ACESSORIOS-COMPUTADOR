#!/usr/bin/env python3
"""Acervo de PNGs do motor (celular, notebook, calculadora, nota fiscal...).

Uso:
  acervo.py verificar                 marca ok/faltando conforme os arquivos em motor/acervo/png/
  acervo.py listar [--faltando]
  acervo.py sugerir --tags "celular,calculadora" [--top 3]
  acervo.py novo <nome> --descricao "..." --tags "a,b" [--angulo ...]   (registra um PNG que não estava no catálogo)

O PNG precisa estar em motor/acervo/png/<nome>.png. Do Google Drive: baixe os arquivos da pasta do acervo
e suba pelo GitHub nessa pasta (o conector do Drive entrega imagem dentro da conversa, pesado demais).
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from comum import MOTOR, gravar_json, ler_json  # noqa: E402

CAT = MOTOR / "acervo" / "catalogo.json"
PNG = MOTOR / "acervo" / "png"


def carregar() -> dict:
    return ler_json(CAT, {"itens": []})


def verificar() -> dict:
    cat = carregar()
    PNG.mkdir(parents=True, exist_ok=True)
    nomes = {i["nome"] for i in cat["itens"]}
    for i in cat["itens"]:
        svg = PNG.parent / "svg" / f"{i['nome']}.svg"
        i["status"] = "ok" if (PNG / f"{i['nome']}.png").exists() or svg.exists() or i.get("css") else "faltando"
    for p in sorted(PNG.glob("*.png")):  # PNG solto que ainda não está no catálogo
        if p.stem not in nomes:
            cat["itens"].append({"nome": p.stem, "prioridade": 99, "descricao": "(sem descrição)", "tags": [p.stem.replace("-", " ")],
                                 "status": "ok"})
    gravar_json(CAT, cat)
    ok = [i["nome"] for i in cat["itens"] if i["status"] == "ok"]
    falta = [i["nome"] for i in sorted(cat["itens"], key=lambda x: x.get("prioridade", 99)) if i["status"] != "ok"]
    return {"ok": ok, "faltando": falta}


def sugerir(tags: list[str], top: int) -> list[dict]:
    alvo = {t.strip().lower() for t in tags if t.strip()}
    res = []
    for i in carregar()["itens"]:
        if i.get("status") != "ok":
            continue
        pontos = len(alvo & {t.lower() for t in i.get("tags", [])})
        if pontos:
            res.append({**i, "pontos": pontos, "arquivo": str(PNG / f"{i['nome']}.png")})
    return sorted(res, key=lambda x: (-x["pontos"], x.get("prioridade", 99)))[:top]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["verificar", "listar", "sugerir", "novo"])
    ap.add_argument("nome", nargs="?")
    ap.add_argument("--tags", default="")
    ap.add_argument("--top", type=int, default=3)
    ap.add_argument("--faltando", action="store_true")
    ap.add_argument("--descricao", default="")
    ap.add_argument("--angulo", default="")
    a = ap.parse_args()
    if a.cmd == "verificar":
        print(json.dumps(verificar(), ensure_ascii=False, indent=1))
    elif a.cmd == "listar":
        for i in sorted(carregar()["itens"], key=lambda x: x.get("prioridade", 99)):
            if not a.faltando or i.get("status") != "ok":
                print(f"{i.get('prioridade', '')}\t{i['status']}\t{i['nome']}\t{i.get('descricao', '')}\t{i.get('tamanho_min', '')}")
    elif a.cmd == "sugerir":
        print(json.dumps(sugerir(a.tags.split(","), a.top), ensure_ascii=False, indent=1))
    else:
        cat = carregar()
        cat["itens"].append({"nome": a.nome, "prioridade": 50, "descricao": a.descricao, "angulo": a.angulo,
                             "tags": [t.strip() for t in a.tags.split(",") if t.strip()], "status": "faltando"})
        gravar_json(CAT, cat)
        print(json.dumps(verificar(), ensure_ascii=False))


if __name__ == "__main__":
    main()
