#!/usr/bin/env python3
"""Vídeo pronto em Remotion a partir de um Reels que viralizou: escolhe o formato do catálogo
(motor/recursos/formatos_video.json), monta o briefing com a identidade do perfil e só deixa produzir
depois da AUTORIZAÇÃO do usuário (render e voz gastam tempo e crédito).

Uso:
  video.py formatos [--para ITEM_ID]                  catálogo; com --para, os formatos que servem para o item
  video.py briefing ITEM_ID --formato F [--identidade ID] [--producao ugc|motion|ia|misto]
  video.py autorizar CODIGO_BASE --texto "frase do usuário autorizando"
  video.py pode-produzir CODIGO_BASE                  sai 0 se autorizado; 4 se não (trava antes de voz/render)
  video.py concluir CODIGO_BASE --arquivo out.mp4 [--gancho A]
  video.py registrar-formato ID --json '{...}'        formato novo construído a partir de vídeos de referência

Referência UGC (pessoa falando para a câmera) não vira Remotion: o briefing sai como roteiro para gravar.
Saída: motor/producao/<codigo_base>/briefing.json e briefing.md.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
from comum import MOTOR, RAIZ, agora_brt, gravar_json, ler_json  # noqa: E402

FORMATOS = MOTOR / "recursos" / "formatos_video.json"
IDENTIDADES = MOTOR / "recursos" / "identidades.json"
PRODUCAO = MOTOR / "producao"


def ficha(item: str) -> tuple[dict, str]:
    for arq in sorted((MOTOR / "execucoes").glob(f"*/analises/{item}.json")):
        return ler_json(arq, {}), arq.parent.parent.name
    raise SystemExit(f"Ficha {item} não encontrada (motor/execucoes/*/analises/)")


def candidatos(an: dict) -> list[dict]:
    chaves = {str(an.get("estrutura_tipo", "")).lower(), str((an.get("gancho") or {}).get("tipo", "")).lower(),
              str((an.get("modelagem") or {}).get("pilar", "")).lower()}
    saida = []
    for f in ler_json(FORMATOS, {}).values():
        casa = [q for q in f.get("quando_usar", []) if q.lower() in chaves]
        nota = len(casa) * 2 + (1 if f.get("status") == "pronto" else 0)
        saida.append({"id": f["id"], "status": f["status"], "casa_com": casa, "nota": nota, "descricao": f["descricao"]})
    return sorted(saida, key=lambda x: (-x["nota"], x["id"]))


def pasta(codigo: str) -> Path:
    return PRODUCAO / codigo


def escrever_md(b: dict) -> None:
    L = [f"# Vídeo {b['codigo_base']} · {b['status']}", "",
         f"**Referência:** {b['referencia'].get('autor')} · {b['referencia'].get('link')}  ",
         f"**Produção da referência:** {b['producao_referencia']}  ",
         f"**Formato:** {b['formato']['id']} ({b['formato']['status']}) — {b['formato']['descricao']}  ",
         f"**Como produzir:** {b['formato'].get('como_produzir')}  ",
         f"**Identidade:** {b['identidade'].get('id')} · {b['identidade'].get('perfil')}  ",
         f"**Custo/tempo:** {b['formato'].get('custo', '—')}", "",
         "## Roteiro", "", "| cena | tempo | fala | tela |", "|---|---|---|---|"]
    L += [f"| {c.get('cena')} | {c.get('tempo')} | {c.get('fala')} | {c.get('tela')} |" for c in b["roteiro"]]
    L += ["", "## Ganchos (uma versão do vídeo por gancho)", ""] + [f"- {g}" for g in b["ganchos"]]
    L += ["", "## CTAs", ""] + [f"- {c}" for c in b["ctas"]]
    L += ["", "## Arquivos de saída", ""] + [f"- `{s}`" for s in b["saidas"]]
    L += ["", "## Riscos", ""] + [f"- {r}" for r in b["riscos"]]
    aut = b.get("autorizacao")
    L += ["", "## Autorização", "", f"- {'AUTORIZADO em ' + aut['em'] + ': “' + aut['texto'] + '”' if aut else 'PENDENTE — nada de voz nem render até o usuário autorizar'}"]
    (pasta(b["codigo_base"]) / "briefing.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["formatos", "briefing", "autorizar", "pode-produzir", "concluir", "registrar-formato"])
    ap.add_argument("pos", nargs="*")
    ap.add_argument("--para")
    ap.add_argument("--formato")
    ap.add_argument("--identidade", default=None, help="padrão: identidade_padrao do YAML do nicho")
    ap.add_argument("--producao", choices=["ugc", "motion", "ia", "misto"])
    ap.add_argument("--texto")
    ap.add_argument("--arquivo")
    ap.add_argument("--gancho")
    ap.add_argument("--json")
    a = ap.parse_args()

    if a.cmd == "formatos":
        if a.para:
            an, _ = ficha(a.para)
            print(json.dumps({"item": a.para, "estrutura_tipo": an.get("estrutura_tipo"),
                              "producao_referencia": (an.get("visual") or {}).get("producao", "não verificado"),
                              "formatos": candidatos(an)[:4]}, ensure_ascii=False, indent=1))
        else:
            print(json.dumps({k: {"status": f["status"], "quando_usar": f.get("quando_usar"), "descricao": f["descricao"]}
                              for k, f in ler_json(FORMATOS, {}).items()}, ensure_ascii=False, indent=1))
        return 0

    if a.cmd == "registrar-formato":
        dados = ler_json(FORMATOS, {})
        novo = json.loads(a.json or "{}")
        dados[a.pos[0]] = {**dados.get(a.pos[0], {}), **novo, "id": a.pos[0], "atualizado_em": agora_brt().strftime("%Y-%m-%d")}
        gravar_json(FORMATOS, dados)
        print(json.dumps({"formato": a.pos[0], "status": dados[a.pos[0]].get("status")}, ensure_ascii=False))
        return 0

    if a.cmd == "briefing":
        an, execucao = ficha(a.pos[0])
        mod = an.get("modelagem") or {}
        base = mod.get("codigo_base") or a.pos[0]
        formatos = ler_json(FORMATOS, {})
        if a.formato not in formatos:
            raise SystemExit(f"Formato '{a.formato}' não existe. Veja: video.py formatos --para {a.pos[0]}")
        f = formatos[a.formato]
        if not a.identidade:
            from comum import carregar_nicho
            a.identidade = carregar_nicho(None).get("identidade_padrao") or "principal"
        ident = (ler_json(IDENTIDADES, {}) or {}).get(a.identidade) or {}
        producao_ref = a.producao or (an.get("visual") or {}).get("producao") or "não verificado"
        ugc = producao_ref == "ugc"
        ganchos = mod.get("ganchos", [])
        b = {
            "codigo_base": base, "item": a.pos[0], "execucao": execucao, "criado_em": agora_brt().isoformat(timespec="minutes"),
            "referencia": an.get("fonte") or {}, "producao_referencia": producao_ref,
            "formato": f, "identidade": {"id": a.identidade, **{k: ident.get(k) for k in ("perfil", "status", "selo", "voz")}},
            "roteiro": mod.get("roteiro", []), "ganchos": ganchos, "ctas": mod.get("ctas", []),
            "saidas": [f"motor/producao/{base}/{base}-gancho-{g.split(':')[0].strip()}_9x16.mp4" for g in ganchos] or
                      [f"motor/producao/{base}/{base}_9x16.mp4"],
            "riscos": mod.get("riscos", []) + ([] if ident.get("status") == "pronta" else ["identidade do perfil ainda em rascunho"]),
            "status": "ugc: roteiro para gravar (não vira Remotion)" if ugc else "aguardando autorização",
            "autorizacao": None,
        }
        if f.get("status") != "pronto" and not ugc:
            b["status"] = "formato aguardando referência: construir o formato antes (vídeos do usuário)"
        pasta(base).mkdir(parents=True, exist_ok=True)
        gravar_json(pasta(base) / "briefing.json", b)
        escrever_md(b)
        print(json.dumps({"briefing": str((pasta(base) / "briefing.md").relative_to(RAIZ)), "status": b["status"]}, ensure_ascii=False))
        return 0

    b = ler_json(pasta(a.pos[0]) / "briefing.json")
    if not b:
        raise SystemExit(f"Sem briefing para {a.pos[0]} (video.py briefing antes)")
    if a.cmd == "autorizar":
        if not a.texto:
            raise SystemExit("--texto com a frase do usuário que autoriza é obrigatório")
        if b["status"].startswith(("ugc", "formato aguardando")):
            raise SystemExit(f"Não dá para autorizar: {b['status']}")
        b["autorizacao"] = {"em": agora_brt().strftime("%Y-%m-%d %H:%M"), "texto": a.texto}
        b["status"] = "autorizado"
    elif a.cmd == "pode-produzir":
        ok = bool(b.get("autorizacao")) and b["status"] in ("autorizado", "em produção")
        print(json.dumps({"codigo": a.pos[0], "pode": ok, "status": b["status"]}, ensure_ascii=False))
        return 0 if ok else 4
    elif a.cmd == "concluir":
        if not b.get("autorizacao"):
            raise SystemExit("Vídeo sem autorização registrada")
        b.setdefault("entregues", []).append({"arquivo": a.arquivo, "gancho": a.gancho, "em": agora_brt().strftime("%Y-%m-%d %H:%M")})
        if a.gancho:  # cada versão por gancho vira variação rastreável
            subprocess.run([sys.executable, str(Path(__file__).with_name("medicao.py")), "variante", b["codigo_base"],
                            "--gancho", a.gancho, "--arquivo", a.arquivo or ""], check=False, capture_output=True)
        b["status"] = "pronto"
    gravar_json(pasta(a.pos[0]) / "briefing.json", b)
    escrever_md(b)
    print(json.dumps({"codigo": a.pos[0], "status": b["status"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
