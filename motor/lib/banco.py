#!/usr/bin/env python3
"""Banco permanente de padrões: ganchos, estruturas, CTAs e ofertas, com tags, desempenho na fonte e
desempenho na NOSSA conta. É o que deixa o motor mais barato (responde sem raspar) e mais esperto (o que
funciona aqui sobe; o que falha desce).

Uso:
  banco.py buscar [--tipo gancho|estrutura|cta|oferta] [--categoria X] [--trilho ads|organico] [--formato X]
                  [--nicho X] [--texto palavra] [--top 10] [--md]
  banco.py adicionar --arquivo entradas.json       (uma entrada ou lista; repetida não entra de novo)
  banco.py importar-analises ID                    (lê analises/*.json da execução e grava os padrões)
  banco.py resultado ID_PADRAO INDICE [--codigo X] (desempenho na nossa conta; chamado pelo aprendizado)
  banco.py resumo
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
from comum import MOTOR, agora_brt, ler_json, manifest, pasta_execucao, slug  # noqa: E402

BANCO = MOTOR / "banco"
TIPOS = {"gancho": "g", "estrutura": "e", "cta": "c", "oferta": "o"}


def arquivo(tipo: str) -> Path:
    return BANCO / f"{tipo}s.jsonl" if tipo != "cta" else BANCO / "ctas.jsonl"


def carregar(tipo: str | None = None) -> list[dict]:
    saida = []
    for t in ([tipo] if tipo else TIPOS):
        p = arquivo(t)
        if p.exists():
            saida += [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]
    return saida


def salvar(tipo: str, entradas: list[dict]) -> None:
    BANCO.mkdir(parents=True, exist_ok=True)
    arquivo(tipo).write_text("".join(json.dumps(e, ensure_ascii=False) + "\n" for e in entradas), encoding="utf-8")


def prioridade(e: dict) -> float:
    base = min(math.log1p(max(float(e.get("desempenho_fonte") or 0), 0)), 6) / 6
    meu = e.get("meu") or {}
    if meu.get("n"):
        return round(0.4 * base + 0.6 * max(0.0, min((meu.get("media_indice") or 0) / 2, 1.5)), 3)
    return round(base, 3)


def adicionar(novas: list[dict]) -> list[str]:
    ids = []
    for n in novas:
        tipo = n["tipo"]
        todas = carregar(tipo)
        alvo = slug(n.get("texto", ""), 80)
        existente = next((e for e in todas if slug(e.get("texto", ""), 80) == alvo), None)
        if existente:
            fontes = existente.setdefault("outras_fontes", [])
            if n.get("fonte") and n["fonte"] not in fontes and n["fonte"] != existente.get("fonte"):
                fontes.append(n["fonte"])
                existente["desempenho_fonte"] = max(float(existente.get("desempenho_fonte") or 0),
                                                    float(n.get("desempenho_fonte") or 0))
            existente["prioridade"] = prioridade(existente)
            salvar(tipo, todas)
            ids.append(existente["id"])
            continue
        nmax = max([int(e["id"].split("-")[1]) for e in todas] or [0])
        e = {"id": f"{TIPOS[tipo]}-{nmax + 1:04d}", "tipo": tipo, "texto": n.get("texto", ""),
             "explicacao": n.get("explicacao", ""), "tags": n.get("tags", {}), "fonte": n.get("fonte", {}),
             "desempenho_fonte": n.get("desempenho_fonte"), "meu": {"n": 0, "media_indice": None, "codigos": []},
             "criado_em": agora_brt().date().isoformat()}
        e["prioridade"] = prioridade(e)
        todas.append(e)
        salvar(tipo, todas)
        ids.append(e["id"])
    return ids


def buscar(a) -> list[dict]:
    res = []
    for e in carregar(a.tipo):
        t = e.get("tags") or {}
        if a.categoria and a.categoria.lower() not in str(t.get("categoria", "")).lower():
            continue
        if a.trilho and t.get("trilho") != a.trilho:
            continue
        if a.formato and a.formato.lower() not in str(t.get("formato", "")).lower():
            continue
        if a.nicho and t.get("nicho") not in (a.nicho, "geral"):
            continue
        if a.texto and a.texto.lower() not in (e.get("texto", "") + " " + e.get("explicacao", "")).lower():
            continue
        res.append(e)
    res.sort(key=lambda e: e.get("prioridade") or 0, reverse=True)
    return res[: a.top]


def importar_analises(execucao: str) -> list[str]:
    from comum import gravar_json

    m = manifest(execucao)
    todos = []
    for arq in sorted((pasta_execucao(execucao) / "analises").glob("*.json")):
        an = ler_json(arq, {})
        novas = _padroes_da_ficha(an, m, execucao)
        ids = adicionar(novas)
        an["padroes_banco"] = ids  # o código de rastreio aponta para estes padrões
        gravar_json(arq, an)
        todos += ids
    return todos


def _padroes_da_ficha(an: dict, m: dict, execucao: str) -> list[dict]:
    novas = []
    if True:
        fonte = {"link": (an.get("fonte") or {}).get("link"), "autor": (an.get("fonte") or {}).get("autor"),
                 "data": (an.get("fonte") or {}).get("data"), "execucao": execucao, "item": an.get("item_id")}
        met = (an.get("fonte") or {}).get("metricas") or {}
        desemp = met.get("indice_perfil") or met.get("score") or met.get("dias_no_ar") or 0
        base_tags = {"nicho": m.get("nicho"), "trilho": an.get("trilho"), "formato": (an.get("visual") or {}).get("formato", ""),
                     "tema": an.get("tema", "")}
        g = an.get("gancho") or {}
        if g.get("fala") or g.get("texto_tela"):
            novas.append({"tipo": "gancho", "texto": g.get("fala") or g.get("texto_tela"), "explicacao": g.get("por_que", ""),
                          "tags": {**base_tags, "categoria": g.get("tipo", "")}, "fonte": fonte, "desempenho_fonte": desemp})
        est = an.get("estrutura") or []
        if est:
            passos = " → ".join(x.get("o_que_acontece", "")[:60] for x in est[:6])
            novas.append({"tipo": "estrutura", "texto": an.get("estrutura_nome") or passos, "explicacao": passos,
                          "tags": {**base_tags, "categoria": an.get("estrutura_tipo", "")}, "fonte": fonte,
                          "desempenho_fonte": desemp})
        c = an.get("cta") or {}
        if c.get("como"):
            novas.append({"tipo": "cta", "texto": c["como"], "explicacao": f"{c.get('tipo', '')} · {c.get('onde', '')}",
                          "tags": {**base_tags, "categoria": c.get("tipo", "")}, "fonte": fonte, "desempenho_fonte": desemp})
        o = an.get("oferta") or {}
        if o.get("lida") or o.get("promessa"):
            resumo = f"{o.get('promessa', '')} · {' / '.join((o.get('precos') or [])[:3])} · {o.get('bonus', 0)} bônus · " \
                     f"garantia {o.get('garantia_dias') or '—'} · {', '.join(o.get('plataformas') or [])}"
            novas.append({"tipo": "oferta", "texto": resumo.strip(" ·"), "explicacao": o.get("funil", ""),
                          "tags": {**base_tags, "categoria": o.get("funil", ""), "preco": o.get("menor_preco")},
                          "fonte": fonte, "desempenho_fonte": desemp})
    return novas


def resultado(id_padrao: str, indice: float, codigo: str | None) -> None:
    tipo = next(t for t, p in TIPOS.items() if id_padrao.startswith(p + "-"))
    todas = carregar(tipo)
    for e in todas:
        if e["id"] == id_padrao:
            meu = e.setdefault("meu", {"n": 0, "media_indice": None, "codigos": []})
            n = meu.get("n", 0)
            meu["media_indice"] = round(((meu.get("media_indice") or 0) * n + indice) / (n + 1), 3)
            meu["n"] = n + 1
            if codigo:
                meu.setdefault("codigos", []).append(codigo)
            e["prioridade"] = prioridade(e)
    salvar(tipo, todas)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["buscar", "adicionar", "importar-analises", "resultado", "resumo"])
    ap.add_argument("pos", nargs="*")
    ap.add_argument("--tipo", choices=list(TIPOS))
    ap.add_argument("--categoria")
    ap.add_argument("--trilho")
    ap.add_argument("--formato")
    ap.add_argument("--nicho")
    ap.add_argument("--texto")
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--md", action="store_true")
    ap.add_argument("--arquivo")
    ap.add_argument("--codigo")
    a = ap.parse_args()
    if a.cmd == "buscar":
        res = buscar(a)
        if a.md:
            print("| id | tipo | categoria | texto | fonte | prioridade | na nossa conta |\n|---|---|---|---|---|---|---|")
            for e in res:
                meu = e.get("meu") or {}
                print(f"| {e['id']} | {e['tipo']} | {(e.get('tags') or {}).get('categoria', '')} | {e['texto'][:90]} | "
                      f"{(e.get('fonte') or {}).get('autor', '')} | {e.get('prioridade')} | "
                      f"{meu.get('media_indice') if meu.get('n') else '—'} |")
        else:
            print(json.dumps(res, ensure_ascii=False, indent=1))
    elif a.cmd == "adicionar":
        dados = json.loads(Path(a.arquivo).read_text(encoding="utf-8"))
        print(json.dumps(adicionar(dados if isinstance(dados, list) else [dados])))
    elif a.cmd == "importar-analises":
        print(json.dumps(importar_analises(a.pos[0])))
    elif a.cmd == "resultado":
        resultado(a.pos[0], float(a.pos[1]), a.codigo)
        print("ok")
    else:
        tudo = carregar()
        por = {}
        for e in tudo:
            k = f"{e['tipo']}/{(e.get('tags') or {}).get('categoria', '')}"
            por[k] = por.get(k, 0) + 1
        print(json.dumps({"total": len(tudo), "por_tipo_categoria": dict(sorted(por.items()))}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
