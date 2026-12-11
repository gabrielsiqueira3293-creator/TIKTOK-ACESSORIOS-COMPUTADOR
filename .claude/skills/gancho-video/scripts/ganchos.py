#!/usr/bin/env python3
"""Banco de ganchos SALVO NO REPOSITÓRIO: ganchos/ na raiz do repositório (versionado no Git).

  ganchos/banco.jsonl              um gancho por linha, com finalidade, fórmula, as 4 camadas, nota, status e resultado
  ganchos/sessoes/<data>-<tema>.md cada vez que a skill foi usada: a finalidade, o tema e os ganchos propostos
  ganchos/README.md                índice gerado (vencedores por finalidade, últimos testes); não edite à mão

Uso:
  ganchos.py sessao --finalidade anuncio --tema "reforma tributária para MEI" [--projeto X] [--outro "onde passa"]
  ganchos.py adicionar --sessao S --arquivo propostas.json     calcula a nota e grava (lista de ganchos, ver abaixo)
  ganchos.py status G0001 G0002 --para aprovado|produzido|no-ar|vencedor|perdedor|descartado [--arquivo caminho]
  ganchos.py resultado G0001 --impressoes 12000 --plays3s 3600 [--thruplays 900] [--gasto 150] [--compras 4]
  ganchos.py buscar [--finalidade anuncio] [--categoria mito-verdade] [--status vencedor] [--texto "MEI"] [--top 10]
  ganchos.py indice                                           refaz ganchos/README.md
  ganchos.py exportar-motor [--status vencedor] > entradas.json   para o motor-viral: banco.py adicionar --arquivo

Formato de cada gancho em propostas.json:
  {"fala": "...", "texto_tela": "...", "formula": "mito", "abertura": "carimbo", "som": "impacto",
   "imagem": "o que aparece nos 3 primeiros segundos", "variante": "A"}
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import unicodedata
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nota import FIN, FORM, avaliar  # noqa: E402

STATUS = ["proposto", "aprovado", "produzido", "no-ar", "vencedor", "perdedor", "descartado"]
CATEGORIA = {f["id"]: f["categoria"] for f in FORM}


def raiz() -> Path:
    try:
        r = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True)
        return Path(r.stdout.strip())
    except (subprocess.CalledProcessError, FileNotFoundError):
        return Path.cwd()


BASE = raiz() / "ganchos"
BANCO = BASE / "banco.jsonl"


def pct(x: float | None) -> str:
    return "—" if x is None else f"{x:.1%}".replace(".", ",")


def slug(t: str) -> str:
    t = unicodedata.normalize("NFKD", t.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:40] or "sem-tema"


def carregar() -> list[dict]:
    if not BANCO.exists():
        return []
    return [json.loads(l) for l in BANCO.read_text(encoding="utf-8").splitlines() if l.strip()]


def salvar(itens: list[dict]) -> None:
    BASE.mkdir(parents=True, exist_ok=True)
    BANCO.write_text("".join(json.dumps(i, ensure_ascii=False) + "\n" for i in itens), encoding="utf-8")


def proximo_id(itens: list[dict]) -> int:
    nums = [int(i["id"][1:]) for i in itens if re.match(r"G\d+$", i["id"])]
    return (max(nums) if nums else 0) + 1


def sessao(a) -> None:
    if a.finalidade == "outro" and not a.outro:
        sys.exit("Finalidade 'outro': diga onde o vídeo vai passar com --outro \"...\" (fica anotado no banco).")
    (BASE / "sessoes").mkdir(parents=True, exist_ok=True)
    nome = f"{date.today().isoformat()}-{slug(a.tema)}"
    arq = BASE / "sessoes" / f"{nome}.md"
    n = 2
    while arq.exists():
        arq = BASE / "sessoes" / f"{nome}-{n}.md"
        n += 1
    f = FIN[a.finalidade]
    linhas = [f"# Ganchos: {a.tema}", "", f"- Data: {date.today().isoformat()}",
              f"- Finalidade: **{f['nome']}**" + (f" ({a.outro})" if a.outro else ""),
              f"- Projeto: {a.projeto or '—'}", "", "## Regras desta finalidade", ""]
    linhas += [f"- {r}" for r in f["regras"]]
    linhas += ["", "## Ganchos", "", "_(preenchido por `ganchos.py adicionar`)_", ""]
    arq.write_text("\n".join(linhas), encoding="utf-8")
    meta = {"sessao": arq.stem, "finalidade": a.finalidade, "outro": a.outro or "", "tema": a.tema, "projeto": a.projeto or ""}
    (BASE / "sessoes" / f"{arq.stem}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(arq.stem)


def adicionar(a) -> None:
    meta_arq = BASE / "sessoes" / f"{a.sessao}.json"
    if not meta_arq.exists():
        sys.exit(f"Sessão {a.sessao} não existe. Crie com: ganchos.py sessao --finalidade ... --tema ...")
    meta = json.loads(meta_arq.read_text(encoding="utf-8"))
    propostas = json.loads(Path(a.arquivo).read_text(encoding="utf-8"))
    itens = carregar()
    n = proximo_id(itens)
    novos = []
    existentes = {(i["finalidade"], i["fala"].strip().lower()) for i in itens}
    for p in propostas:
        if (meta["finalidade"], p["fala"].strip().lower()) in existentes:
            print(f"já está no banco, pulei: {p['fala'][:60]}")
            continue
        av = avaliar(p["fala"], p.get("texto_tela", ""), meta["finalidade"])
        formula = p.get("formula") or av["formula"] or ""
        g = {"id": f"G{n:04d}", "data": date.today().isoformat(), "sessao": meta["sessao"], "projeto": meta["projeto"],
             "tema": meta["tema"], "finalidade": meta["finalidade"], "finalidade_outro": meta.get("outro", ""),
             "formula": formula, "categoria": CATEGORIA.get(formula, p.get("categoria", "")),
             "fala": p["fala"], "texto_tela": p.get("texto_tela", ""), "abertura": p.get("abertura", ""),
             "som": p.get("som", ""), "imagem": p.get("imagem", ""), "variante": p.get("variante", ""),
             "nota": av["nota"], "faixa": av["faixa"], "criterios": av["criterios"], "eliminatorias": av["eliminatorias"],
             "status": "proposto", "arquivos": [], "resultado": None}
        novos.append(g)
        n += 1
    salvar(itens + novos)
    md = BASE / "sessoes" / f"{a.sessao}.md"
    tab = ["| id | nota | fala | texto na tela | abertura | som |", "|---|---|---|---|---|---|"]
    for g in sorted(novos + [i for i in itens if i["sessao"] == a.sessao], key=lambda g: -g["nota"]):
        alerta = " ⚠️" if g["eliminatorias"] else ""
        tab.append(f"| {g['id']} | {g['nota']:.0f} {g['faixa']}{alerta} | {g['fala']} | {g['texto_tela']} | {g['abertura']} | {g['som']} |")
    corpo = md.read_text(encoding="utf-8").split("## Ganchos")[0]
    md.write_text(corpo + "## Ganchos\n\n" + "\n".join(tab) + "\n", encoding="utf-8")
    for g in sorted(novos, key=lambda g: -g["nota"]):
        print(f"{g['id']}  {g['nota']:5.1f} {g['faixa']:<6} {g['fala'][:70]}" + ("  [ELIMINATÓRIA]" if g["eliminatorias"] else ""))
    indice(None)


def achar(itens: list[dict], ids: list[str]) -> list[dict]:
    por = {i["id"]: i for i in itens}
    falta = [x for x in ids if x not in por]
    if falta:
        sys.exit("Não achei: " + ", ".join(falta))
    return [por[x] for x in ids]


def status(a) -> None:
    if a.para not in STATUS:
        sys.exit("Status: " + ", ".join(STATUS))
    itens = carregar()
    for g in achar(itens, a.ids):
        g["status"] = a.para
        if a.arquivo and a.arquivo not in g["arquivos"]:
            g["arquivos"].append(a.arquivo)
        print(f"{g['id']} → {a.para}")
    salvar(itens)
    indice(None)


def taxa(x: float | None, y: float | None) -> float | None:
    return round(x / y, 4) if x is not None and y else None


def resultado(a) -> None:
    itens = carregar()
    g = achar(itens, [a.id])[0]
    r = {"impressoes": a.impressoes, "plays3s": a.plays3s, "thruplays": a.thruplays, "gasto": a.gasto, "compras": a.compras,
         "taxa_gancho": taxa(a.plays3s, a.impressoes), "retencao": taxa(a.thruplays, a.plays3s),
         "cpa": round(a.gasto / a.compras, 2) if a.gasto and a.compras else None, "medido_em": date.today().isoformat(),
         "fonte": a.fonte}
    g["resultado"] = {k: v for k, v in r.items() if v is not None}
    salvar(itens)
    print(f"{g['id']}: taxa de gancho {pct(r['taxa_gancho'])}" if r["taxa_gancho"] is not None else f"{g['id']}: gravado")
    indice(None)


def buscar_itens(a) -> list[dict]:
    res = carregar()
    if a.finalidade:
        res = [g for g in res if g["finalidade"] == a.finalidade]
    if a.categoria:
        res = [g for g in res if g["categoria"] == a.categoria]
    if a.status:
        res = [g for g in res if g["status"] == a.status]
    if a.texto:
        t = a.texto.lower()
        res = [g for g in res if t in (g["fala"] + " " + g["texto_tela"] + " " + g["tema"]).lower()]
    # testado primeiro (pela taxa de gancho), depois pela nota
    res.sort(key=lambda g: (-(g.get("resultado") or {}).get("taxa_gancho", -1), -g["nota"]))
    return res[: a.top]


def buscar(a) -> None:
    for g in buscar_itens(a):
        r = g.get("resultado") or {}
        tg = f" · gancho {pct(r['taxa_gancho'])}" if "taxa_gancho" in r else ""
        print(f"{g['id']} {g['finalidade']:<8} {g['status']:<10} {g['nota']:5.1f}{tg}  {g['fala'][:70]}")


def indice(_a) -> None:
    itens = carregar()
    L = ["# Banco de ganchos", "", "Gerado por `ganchos.py indice` a partir de `banco.jsonl`. Não edite à mão.", "",
         f"Total: **{len(itens)}** ganchos · " + " · ".join(f"{s}: {sum(1 for g in itens if g['status'] == s)}" for s in STATUS), ""]
    for fid, f in FIN.items():
        doF = [g for g in itens if g["finalidade"] == fid]
        if not doF:
            continue
        testados = sorted([g for g in doF if (g.get("resultado") or {}).get("taxa_gancho") is not None],
                          key=lambda g: -g["resultado"]["taxa_gancho"])
        L += [f"## {f['nome']} ({len(doF)})", ""]
        if testados:
            L += ["Melhores no teste (taxa de gancho = reproduções de 3 s ÷ impressões):", "",
                  "| id | taxa de gancho | retenção | CPA | fala | fórmula | abertura |", "|---|---|---|---|---|---|---|"]
            for g in testados[:10]:
                r = g["resultado"]
                cpa = f"R$ {r['cpa']:.2f}".replace(".", ",") if r.get("cpa") else "—"
                ret = pct(r.get("retencao"))
                L.append(f"| {g['id']} | {pct(r['taxa_gancho'])} | {ret} | {cpa} | {g['fala']} | {g['formula']} | {g['abertura']} |")
            L.append("")
        prontos = sorted([g for g in doF if g["status"] in ("aprovado", "produzido", "no-ar") and not g.get("resultado")], key=lambda g: -g["nota"])
        if prontos:
            L += ["Aprovados e ainda sem teste:", ""] + [f"- {g['id']} ({g['nota']:.0f}) {g['fala']}" for g in prontos[:15]] + [""]
    L += ["## Sessões", ""] + [f"- [{p.stem}](sessoes/{p.name})" for p in sorted((BASE / "sessoes").glob("*.md"), reverse=True)] if (BASE / "sessoes").exists() else []
    BASE.mkdir(parents=True, exist_ok=True)
    (BASE / "README.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    if _a is not None:
        print(f"{BASE / 'README.md'}")


def exportar_motor(a) -> None:
    res = [g for g in carregar() if not a.status or g["status"] == a.status]
    out = [{"tipo": "gancho", "texto": g["fala"], "explicacao": f"fórmula {g['formula']}; abertura {g['abertura']}; texto na tela: {g['texto_tela']}",
            "tags": {"categoria": g["categoria"], "formato": "video", "trilho": "ads" if g["finalidade"] == "anuncio" else "organico",
                     "finalidade": g["finalidade"]},
            "fonte": {"tipo": "nosso", "id": g["id"], "data": g["data"]},
            "desempenho_fonte": g.get("resultado") or {}} for g in res]
    print(json.dumps(out, ensure_ascii=False, indent=2))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = ap.add_subparsers(dest="cmd", required=True)
    x = s.add_parser("sessao"); x.add_argument("--finalidade", required=True, choices=list(FIN)); x.add_argument("--tema", required=True)
    x.add_argument("--projeto"); x.add_argument("--outro"); x.set_defaults(f=sessao)
    x = s.add_parser("adicionar"); x.add_argument("--sessao", required=True); x.add_argument("--arquivo", required=True); x.set_defaults(f=adicionar)
    x = s.add_parser("status"); x.add_argument("ids", nargs="+"); x.add_argument("--para", required=True); x.add_argument("--arquivo")
    x.set_defaults(f=status)
    x = s.add_parser("resultado"); x.add_argument("id")
    for k in ("impressoes", "plays3s", "thruplays", "compras"):
        x.add_argument(f"--{k}", type=int)
    x.add_argument("--gasto", type=float); x.add_argument("--fonte", default="Gerenciador de Anúncios"); x.set_defaults(f=resultado)
    x = s.add_parser("buscar")
    for k in ("finalidade", "categoria", "status", "texto"):
        x.add_argument(f"--{k}")
    x.add_argument("--top", type=int, default=10); x.set_defaults(f=buscar)
    x = s.add_parser("indice"); x.set_defaults(f=indice)
    x = s.add_parser("exportar-motor"); x.add_argument("--status"); x.set_defaults(f=exportar_motor)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
