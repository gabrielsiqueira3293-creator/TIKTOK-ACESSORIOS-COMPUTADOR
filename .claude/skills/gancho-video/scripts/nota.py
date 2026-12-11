#!/usr/bin/env python3
"""Nota de gancho em português (0 a 100), ajustada à finalidade.

Uso:
  nota.py --finalidade anuncio ganchos.txt        um gancho por linha: "fala" ou "fala | texto na tela"
  nota.py --finalidade reels --texto "Esse erro custa R$ 4 mil para quem é MEI"
  (como módulo: from nota import avaliar)

Cinco critérios (os pesos mudam com a finalidade, em references/finalidades.json):
  FRENTE    o assunto, o número ou o público aparece nas primeiras 4 palavras
  CONCRETO  números, valores, datas, nomes, coisas que dá para ver
  TENSÃO    perda, erro, mito, contraste, pergunta, algo que fica em aberto
  ENDEREÇO  fala com alguém ("você", "quem é MEI", "dono de restaurante")
  TAMANHO   cabe em 3 s (fala) e se lê num relance (texto na tela)
Eliminatórias (a nota cai para no máximo 30): saudação, preâmbulo ("nesse vídeo"), "pare de rolar", nada
concreto nem tensão nem público, e, em anúncio, característica pessoal sensível ou promessa de ganho (políticas da Meta).

O que esta nota faz bem: derrubar gancho fraco antes de gravar. O que ela NÃO faz: escolher o vencedor entre
dois bons. Quem escolhe é o teste (medir.py) e o histórico do banco.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

AQUI = Path(__file__).resolve().parent
FIN = json.loads((AQUI.parent / "references" / "finalidades.json").read_text(encoding="utf-8"))["finalidades"]
FORM = json.loads((AQUI.parent / "references" / "formulas.json").read_text(encoding="utf-8"))["formulas"]

NUM_EXT = r"\b(um|uma|dois|duas|tres|quatro|cinco|seis|sete|oito|nove|dez|doze|quinze|vinte|trinta|cem|cento|mil|milhao|milhoes|metade|dobro|triplo)\b"
VAZIAS_INICIO = {"entao", "bom", "olha", "gente", "hoje", "vou", "vamos", "pessoal", "galera", "e", "ai", "tipo", "assim", "bem", "ola", "oi", "fala"}
TENSAO = (r"\b(erro|errad|perd|prejuizo|cuidado|mito|verdade|ninguem|nunca|segredo|acab|muda|mudou|vai mudar|"
          r"para de|caro|custa|multa|risco|golpe|problema|pior|melhor|ao inves|em vez|mas|so que|ate|antes|depois|"
          r"aposto|duvida|por que|porque|como|faltam|ultim|novo|saiu|ninguem te conta|esqueceu|deixa de)\b")
ENDERECO = r"\b(voce|seu|sua|seus|suas|te|quem|se voce|dono|dona|mei|empresari|autonom|confeiteir|contador|vendedor|lojista|profissional|mae|pai)\w*"
ELIMINA = [
    (r"^(oi|ola|e ai|fala|bom dia|boa tarde|boa noite|eai)\b|\b(oi gente|ola pessoal|fala galera|e ai gente|tudo bem com voce)", "saudação: ninguém abriu o vídeo para ser cumprimentado"),
    (r"\b(nesse|neste|no) video( de hoje)?\b|\bhoje (eu )?(vou|vamos)\b|\bvem comigo\b|\bdeixa eu (te )?(mostrar|contar)\b|\bnesse conteudo\b", "preâmbulo: anuncia o vídeo em vez de começar"),
    (r"\b(pare|para) de rolar\b|\bpara tudo\b|\bnao pule\b|\bespera\b.*\bnao (sai|pula)", "pede atenção em vez de ganhar: 'pare de rolar' / 'para tudo'"),
]
ELIMINA_ANUNCIO = [
    (r"\bvoce (esta|e|anda|vive|tem) (endividad|desempregad|doente|deprimid|ansios|gord|acima do peso|obes|divorciad|solteir|gay|lesbic|cristao|evangelic|catolic|diabetic|careca|calv|pobre|negativad|com divida|com cancer)",
     "Meta: afirma característica pessoal sensível de quem assiste"),
    (r"\b(fique rico|ganhe r\$|renda extra garantida|dinheiro facil|lucro garantido|ganhar dinheiro rapido|seja milionari)", "Meta: promessa de ganho financeiro"),
]


def norm(t: str) -> str:
    t = unicodedata.normalize("NFKD", t.lower())
    return "".join(c for c in t if not unicodedata.combining(c))


def palavras(t: str) -> list[str]:
    return re.findall(r"[\w$%]+(?:[.,]\d+)*", t)


def concretos(t: str) -> int:
    n = norm(t)
    pontos = len(re.findall(r"\d+(?:[.,]\d+)*", t))
    pontos += len(re.findall(r"r\$|%|\breais\b|\bdias?\b|\bhoras?\b|\bminutos?\b|\bmeses\b|\banos?\b", n))
    pontos += len(re.findall(NUM_EXT, n))
    # nomes próprios / siglas no meio da frase (CBS, ICMS, Pix, MEI, Simples)
    pontos += len([w for i, w in enumerate(t.split()) if i > 0 and (w[:1].isupper() or (w.isupper() and len(w) > 1))])
    return pontos


def classificar(fala: str) -> str | None:
    n = norm(fala)
    regras = [
        ("mito", r"\bmito\b|\?\s*mito"), ("antes-depois", r"\bantes\b.*\bdepois\b"), ("contagem", r"\bfaltam\b"),
        ("saiu-agora", r"^saiu\b|\bsaiu (hoje|agora)"), ("erro-caro", r"\berro\b.*\bcusta|\bcusta\b"),
        ("verdade-incomoda", r"ninguem (te )?conta"), ("eu-fiz", r"^eu (fiz|destrinchei|juntei|resumi|calculei)"),
        ("tudo-em-um", r"^tudo (o que|da|sobre)"), ("aposto", r"^aposto"), ("checagem", r"^se voce\b.*\bou\b"),
        ("comparacao", r"\bou\b.*\bqual\b"), ("lista", r"^\d+ (coisas|mudancas|erros|dicas|passos|motivos)"),
        ("aviso", r"^se voce .*,? para"), ("promessa-prazo", r"^como .* em \d+"), ("simulacao", r"fiz a conta"),
        ("reveal", r"eu achava"), ("pergunta-curiosa", r"^por que"), ("preco", r"r\$ ?\d+.*preco final|^\d+ .* por r\$"),
        ("pergunta-dor", r"\?$"), ("numero-choque", r"^\d"),
    ]
    for fid, pad in regras:
        if re.search(pad, n):
            return "desafio" if fid == "aposto" else fid
    return None


def avaliar(fala: str, texto_tela: str = "", finalidade: str = "anuncio") -> dict:
    f = FIN.get(finalidade) or FIN["outro"]
    n = norm(fala)
    ws = palavras(fala)
    nw = len(ws)
    # FRENTE: as 4 primeiras palavras têm algo concreto, tensão ou o público?
    ini = " ".join(ws[:4])
    vazias = 0
    for w in ws[:3]:
        if norm(w) in VAZIAS_INICIO:
            vazias += 1
        else:
            break
    frente = 100 if (concretos(ini) or re.search(TENSAO, norm(ini)) or re.search(ENDERECO, norm(ini))) else 45
    frente = max(0, frente - 30 * vazias)
    c = concretos(fala + " " + texto_tela)
    concreto = min(100, 30 * c) if c else 0
    t = len(re.findall(TENSAO, n)) + (1 if fala.strip().endswith("?") else 0)
    tensao = min(100, 40 + 30 * t) if t else 20
    endereco = 100 if re.search(ENDERECO, n) else 40
    tf = len(palavras(texto_tela)) if texto_tela else 0
    tamanho = 100
    if nw > f["fala_max"]:
        tamanho -= 12 * (nw - f["fala_max"])
    if nw < 3:
        tamanho -= 40
    if tf > f["texto_max"]:
        tamanho -= 10 * (tf - f["texto_max"])
    tamanho = max(0, tamanho)
    crit = {"frente": frente, "concreto": concreto, "tensao": tensao, "endereco": endereco, "tamanho": tamanho}
    nota = sum(crit[k] * p for k, p in f["pesos"].items())
    elim = [msg for pad, msg in ELIMINA if re.search(pad, n)]
    if finalidade == "anuncio":
        elim += [msg for pad, msg in ELIMINA_ANUNCIO if re.search(pad, n)]
    if not c and t == 0 and endereco < 100:
        elim.append("nada concreto, nada em aberto e ninguém chamado: não há motivo para continuar assistindo")
    if elim:
        nota = min(nota, 30)
    fraco = min(crit, key=crit.get)
    return {"fala": fala, "texto_tela": texto_tela, "finalidade": finalidade, "nota": round(nota, 1),
            "faixa": "FORTE" if nota >= 75 else "OK" if nota >= 55 else "FRACO", "criterios": crit,
            "mais_fraco": fraco, "eliminatorias": elim, "formula": classificar(fala), "palavras": nw,
            "segundos_fala": round(nw / 2.8, 1)}


DICA = {
    "frente": "comece pelo assunto, número ou público; corte o que vem antes",
    "concreto": "ponha um número, valor, data ou nome que dê para ver",
    "tensao": "abra uma pergunta, um erro, um contraste ou algo que vai mudar",
    "endereco": "diga com quem está falando ('quem é MEI', 'você que vende doce')",
    "tamanho": "encurte: a fala precisa caber em 3 s e o texto num relance",
}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("arquivo", nargs="?")
    ap.add_argument("--texto", action="append", help="um gancho (repita para vários); 'fala | texto na tela'")
    ap.add_argument("--finalidade", required=True, choices=list(FIN))
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    linhas = list(a.texto or [])
    if a.arquivo:
        linhas += [l for l in Path(a.arquivo).read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]
    if not linhas:
        sys.exit("Passe um arquivo ou --texto.")
    res = []
    for l in linhas:
        fala, _, tela = l.partition("|")
        res.append(avaliar(fala.strip(), tela.strip(), a.finalidade))
    res.sort(key=lambda r: -r["nota"])
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return
    print(f"NOTA DOS GANCHOS · finalidade: {FIN[a.finalidade]['nome']}\n" + "=" * 78)
    for i, r in enumerate(res):
        seta = "->" if i == 0 else "  "
        print(f"{seta} {r['nota']:5.1f} {r['faixa']:<6} {r['fala'][:62]}")
        print(f"        {r['palavras']} palavras (~{r['segundos_fala']} s) · fórmula: {r['formula'] or '—'} · "
              f"mais fraco: {r['mais_fraco'].upper()} ({r['criterios'][r['mais_fraco']]:.0f}): {DICA[r['mais_fraco']]}")
        for e in r["eliminatorias"]:
            print(f"        ELIMINATÓRIA: {e}")
    print("\nA nota derruba gancho fraco; entre os bons, quem decide é o teste.")


if __name__ == "__main__":
    main()
