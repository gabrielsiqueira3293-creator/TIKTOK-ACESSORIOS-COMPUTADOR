#!/usr/bin/env python3
"""Mede o teste de ganchos e grava o resultado no banco do repositório (ganchos/).

Uso:
  medir.py metricas.csv --variantes variantes/variantes.json [--min-impressoes 1000] [--gravar]

metricas.csv: uma linha por anúncio. Serve a exportação do Gerenciador de Anúncios (em português ou inglês), o
get_data do Windsor (campos ad_name, impressions, video_3_sec_watched / video_plays_3s, video_thruplay_watched, spend,
purchases) ou o get_metrics do Adson salvo em CSV. O nome do anúncio precisa ter "<codigo>-gancho-<letra>"
(é o nome que o costurar.py dá aos arquivos).

Para cada variante: taxa de gancho = reproduções de 3 s ÷ impressões; retenção = ThruPlays ÷ reproduções de 3 s;
CPA = gasto ÷ compras. Vencedor = maior taxa de gancho com diferença significativa (teste z de duas proporções,
95%) contra cada outra variante e com o mínimo de impressões em todas. Sem isso: "ainda sem vencedor".
--gravar: grava o resultado de cada gancho no ganchos/banco.jsonl (status vencedor/perdedor quando houver
vencedor) e o relatório em ganchos/testes/<codigo>.md.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

COLUNAS = {
    "nome": ["nome do anuncio", "anuncio", "ad name", "ad_name", "nome"],
    "impressoes": ["impressoes", "impressions"],
    "plays3s": ["reproducoes de video de 3 segundos", "reproducoes de 3 segundos", "video_3_sec_watched", "video_plays_3s",
                "3-second video plays", "video_3_sec_watched_actions", "reproducoes de 3s"],
    "thruplays": ["thruplays", "thruplay", "video_thruplay_watched", "video_thruplay_watched_actions", "reproducoes ate o fim"],
    "gasto": ["valor usado (brl)", "valor usado", "valor gasto", "gasto", "spend", "amount spent (brl)", "amount spent"],
    "compras": ["compras", "purchases", "resultados", "results", "actions_purchase", "purchase"],
}


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.strip().lower())
    return "".join(c for c in s if not unicodedata.combining(c))


def numero(v: str | None) -> float | None:
    if v is None or str(v).strip() in ("", "-", "—"):
        return None
    s = str(v).strip().replace("R$", "").replace("%", "").strip()
    if re.match(r"^-?\d{1,3}(\.\d{3})*(,\d+)?$", s) or ("," in s and "." not in s):
        s = s.replace(".", "").replace(",", ".")
    else:
        s = s.replace(",", "")
    try:
        return float(s)
    except ValueError:
        return None


def ler_csv(arq: Path) -> list[dict]:
    texto = arq.read_text(encoding="utf-8-sig")
    sep = ";" if texto.splitlines()[0].count(";") > texto.splitlines()[0].count(",") else ","
    linhas = list(csv.DictReader(texto.splitlines(), delimiter=sep))
    if not linhas:
        sys.exit("CSV vazio.")
    cab = {norm(c): c for c in linhas[0]}
    mapa = {}
    for campo, nomes in COLUNAS.items():
        achou = next((cab[n] for n in nomes if n in cab), None)
        if achou is None:  # aceita "contém" (ex.: "Reproduções de vídeo de 3 segundos (todas)")
            achou = next((orig for c, orig in cab.items() if any(n in c for n in nomes)), None)
        mapa[campo] = achou
    if not mapa["nome"] or not mapa["impressoes"] or not mapa["plays3s"]:
        sys.exit(f"Faltam colunas: preciso de nome do anúncio, impressões e reproduções de 3 s. Achei: {list(linhas[0])}")
    return [{k: (l[c] if c else None) for k, c in mapa.items()} for l in linhas]


def z_duas(p1: float, n1: float, p2: float, n2: float) -> float:
    p = (p1 * n1 + p2 * n2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2)) if 0 < p < 1 else 0
    return (p1 - p2) / se if se else 0.0


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv")
    ap.add_argument("--variantes", required=True)
    ap.add_argument("--min-impressoes", type=int, default=1000)
    ap.add_argument("--gravar", action="store_true")
    a = ap.parse_args()
    var = json.loads(Path(a.variantes).read_text(encoding="utf-8"))
    codigo = var["codigo"]
    por_letra = {v["letra"]: v for v in var["variantes"]}
    soma: dict[str, dict] = {}
    for l in ler_csv(Path(a.csv)):
        m = re.search(re.escape(codigo) + r"-gancho-([A-Z])\b", l["nome"] or "", re.I)
        if not m:
            continue
        s = soma.setdefault(m.group(1).upper(), {"impressoes": 0.0, "plays3s": 0.0, "thruplays": 0.0, "gasto": 0.0, "compras": 0.0})
        for k in s:
            s[k] += numero(l.get(k)) or 0.0
    if not soma:
        sys.exit(f"Nenhum anúncio com '{codigo}-gancho-<letra>' no nome. Renomeie os anúncios como os arquivos do costurar.py.")
    res = []
    for letra, s in sorted(soma.items()):
        tg = s["plays3s"] / s["impressoes"] if s["impressoes"] else 0
        res.append({"letra": letra, "gancho_id": por_letra.get(letra, {}).get("gancho_id", "?"), **s, "taxa_gancho": tg,
                    "retencao": s["thruplays"] / s["plays3s"] if s["plays3s"] and s["thruplays"] else None,
                    "cpa": s["gasto"] / s["compras"] if s["compras"] else None})
    res.sort(key=lambda r: -r["taxa_gancho"])
    melhor = res[0]
    poucos = [r["letra"] for r in res if r["impressoes"] < a.min_impressoes]
    zs = {r["letra"]: z_duas(melhor["taxa_gancho"], melhor["impressoes"], r["taxa_gancho"], r["impressoes"]) for r in res[1:]}
    vencedor = melhor["letra"] if res[1:] and not poucos and all(z >= 1.96 for z in zs.values()) else None
    pct = lambda x: "—" if x is None else f"{x:.1%}".replace(".", ",")
    brl = lambda x: "—" if x is None else f"R$ {x:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    L = [f"# Teste de ganchos: {codigo}", "", f"Medido em {date.today().isoformat()} · corpo: `{var.get('corpo', '')}`", "",
         "| var. | gancho | impressões | taxa de gancho | retenção | gasto | compras | CPA | z contra o 1º |", "|---|---|---|---|---|---|---|---|---|"]
    for r in res:
        z = "—" if r is melhor else f"{zs[r['letra']]:.2f}".replace(".", ",")
        L.append(f"| {r['letra']} | {r['gancho_id']} | {r['impressoes']:,.0f}".replace(",", ".") +
                 f" | {pct(r['taxa_gancho'])} | {pct(r['retencao'])} | {brl(r['gasto'])} | {r['compras']:.0f} | {brl(r['cpa'])} | {z} |")
    L.append("")
    if vencedor:
        L.append(f"**Vencedor: {vencedor} ({melhor['gancho_id']})**, taxa de gancho {pct(melhor['taxa_gancho'])}, com diferença "
                 "significativa (95%) contra todas as outras. Pause as outras variantes e teste o próximo lote contra ele.")
    elif poucos:
        L.append(f"**Ainda sem vencedor:** {', '.join(poucos)} têm menos de {a.min_impressoes} impressões. Espere juntar mais.")
    else:
        fracas = [l for l, z in zs.items() if z < 1.96]
        L.append(f"**Ainda sem vencedor:** {melhor['letra']} lidera, mas a diferença para {', '.join(fracas)} pode ser acaso. "
                 "Deixe rodar mais ou corte só as que perderam com folga.")
    L += ["", "Taxa de gancho mede o gancho; CPA mede o anúncio inteiro. Um gancho que segura muito e vende pouco promete o que o "
          "corpo não entrega: confira a coerência antes de escalar."]
    relatorio = "\n".join(L) + "\n"
    print(relatorio)
    if a.gravar:
        import ganchos as G
        itens = G.carregar()
        por_id = {i["id"]: i for i in itens}
        gravados = 0
        for r in res:
            g = por_id.get(r["gancho_id"])
            if not g:
                continue
            g["resultado"] = {"impressoes": int(r["impressoes"]), "plays3s": int(r["plays3s"]), "thruplays": int(r["thruplays"]),
                              "gasto": round(r["gasto"], 2), "compras": int(r["compras"]), "taxa_gancho": round(r["taxa_gancho"], 4),
                              "retencao": round(r["retencao"], 4) if r["retencao"] is not None else None,
                              "cpa": round(r["cpa"], 2) if r["cpa"] else None, "teste": codigo, "medido_em": date.today().isoformat()}
            if vencedor:
                g["status"] = "vencedor" if r["letra"] == vencedor else "perdedor"
            gravados += 1
        G.salvar(itens)
        (G.BASE / "testes").mkdir(parents=True, exist_ok=True)
        (G.BASE / "testes" / f"{codigo}.md").write_text(relatorio, encoding="utf-8")
        G.indice(None)
        print(f"Gravado no banco: {gravados} gancho(s); relatório em {G.BASE / 'testes' / (codigo + '.md')}")
        if gravados < len(res):
            print("Atenção: variantes cujo gancho não tem id do banco (G0001…) não foram gravadas. Renderize com o id do banco.")


if __name__ == "__main__":
    main()
