#!/usr/bin/env python3
"""Monta o plano de geração de um vídeo UGC de IA, SEM chamar nenhuma ferramenta paga.

Uso: python3 ugc-ia/scripts/plano.py ugc-ia/roteiros/barra-de-luz-f1.json

Junta a bíblia do cenário, a ficha do produto e as cenas do roteiro nos prompts finais (imagem do primeiro
quadro + vídeo de cada cena), confere as regras antes de gastar crédito e grava:
  ugc-ia/planos/<id>/plano.md    para ler e aprovar
  ugc-ia/planos/<id>/plano.json  para o render (videos/scripts/render-ugc.mjs) e a conferência
Sai com código 1 se houver ERRO (o plano é gravado mesmo assim, com os erros no topo).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml

UGC = Path(__file__).resolve().parent.parent
RAIZ = UGC.parent
NICHO = RAIZ / "motor/nichos/setup-tiktok.yaml"

MAOS = ("Adult hands with medium skin tone, short natural unpolished nails, no rings, grey hoodie sleeves. "
        "Arms enter the frame from the bottom edge. Five fingers on each hand, natural proportions.")
CENARIO = ("Same desk, wall, light and objects as the reference image: light oak desk, plain off-white wall, black "
           "monitor with no logo, white keyboard with no logo, small plant on the right, grey mug.")
NUNCA = ("No people, no faces, no brand names, no logos, no readable text anywhere (including screens), "
         "no extra objects, no cuts, nothing floating, no object moves unless a hand moves it.")
FORMATO = "Vertical 9:16, 1080x1920, realistic smartphone UGC look, natural colors, sharp focus."

# depoimento falso: a conta é de IA, então nada de experiência pessoal
DEPOIMENTO = re.compile(r"\b(comprei|uso há|eu uso|minha mesa|meu setup|mudou minha vida|testei por|recomendo demais)\b", re.I)


def carregar(caminho: Path):
    return yaml.safe_load(caminho.read_text(encoding="utf-8")) if caminho.suffix in (".yaml", ".yml") else json.loads(caminho.read_text(encoding="utf-8"))


def termos_proibidos(produto: dict) -> list[str]:
    nicho = carregar(NICHO) if NICHO.exists() else {}
    lista = list(nicho.get("politica_meta", {}).get("termos_risco", []))
    for t in (produto.get("nunca_dizer") or []) + (nicho.get("nunca_dizer") or []):
        for q in re.findall(r'"([^"]+)"', t):  # termos entre aspas viram busca literal
            lista.append(q)
    return sorted({t.lower() for t in lista if t})


def descrever_produto(p: dict) -> str:
    partes = ["The product is exactly the one in the product reference photos."]
    if p.get("descricao_en"):
        partes.append(p["descricao_en"].strip().rstrip(".") + ".")
    partes.append("Keep the product identical in shape, color, buttons and proportions in every frame, "
                  "with no logo or brand name on it.")
    return " ".join(partes)


def main() -> None:
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    rot_arq = Path(sys.argv[1]).resolve()
    rot = carregar(rot_arq)
    prod_arq = UGC / "produtos" / f"{rot['produto']}.yaml"
    prod = carregar(prod_arq)
    erros: list[str] = []
    avisos: list[str] = []

    # ficha do produto
    if "CONFERIR" in json.dumps(prod, ensure_ascii=False):
        avisos.append("a ficha do produto ainda tem campos CONFERIR: preencha com o anúncio antes de gerar")
    if not (prod.get("descricao_en") or "").strip():
        erros.append("falta descricao_en na ficha (a aparência do produto em inglês, para o prompt)")
    fotos = [UGC / f for f in (prod.get("fotos") or [])]
    if not fotos or not all(f.exists() for f in fotos):
        erros.append("faltam as fotos reais do produto (fotos: na ficha): sem elas a IA inventa o produto")
    mestre = UGC / "cenario" / f"{rot.get('cenario', 'mestre')}.png"
    if not mestre.exists():
        avisos.append(f"falta a imagem mestre do cenário ({mestre.relative_to(RAIZ)}): ela é a 1ª geração do plano")

    # cenas
    funcoes = set(prod.get("funcoes") or [])
    total = sum(c["dur_s"] for c in rot["cenas"])
    if not 8 <= total <= 16:
        avisos.append(f"duração total {total:.1f} s (o formato pede 8 a 16 s)")
    for c in rot["cenas"]:
        f = c.get("funcao")
        if f and f not in funcoes:
            erros.append(f"cena {c['id']}: a função \"{f}\" não está na ficha do produto (a cena mostraria algo que o produto pode não fazer)")

    # textos (ganchos, fim, narração)
    proibidos = termos_proibidos(prod)
    textos = [("gancho " + k, g["texto"]) for k, g in rot["ganchos"].items()]
    textos += [("fim " + k, v) for k, v in rot.get("fim", {}).items()]
    if rot.get("narracao"):
        textos.append(("narração", rot["narracao"]))
    for onde, t in textos:
        if DEPOIMENTO.search(t):
            erros.append(f"{onde}: \"{t}\" soa como depoimento pessoal (avaliação falsa numa conta de IA)")
        for termo in proibidos:
            if termo in t.lower():
                erros.append(f"{onde}: \"{t}\" usa termo proibido \"{termo}\"")
    preco = prod.get("preco_do_dia")
    ganchos = {}
    for k, g in rot["ganchos"].items():
        if g.get("precisa_preco") and not preco:
            avisos.append(f"gancho {k} precisa do preço do dia (preco_do_dia na ficha): fica fora até lá")
            continue
        ganchos[k] = g["texto"].replace("{preco}", f"R$ {preco:.2f}".replace(".", ",") if preco else "")

    # prompts finais
    produto_txt = descrever_produto(prod)
    cenas = []
    for c in rot["cenas"]:
        mao = re.compile(r"\b(hands?|fingers?|fingertip)\b", re.I)
        tem_mao = mao.search(c["prompt"]) is not None
        quadro = c.get("primeiro_quadro") or c["prompt"].split(".")[0] + "."
        imagem = " ".join([FORMATO, CENARIO, MAOS if mao.search(re.sub(r"\bno hands?\b", "", quadro, flags=re.I)) else "", produto_txt,
                           "First frame: " + quadro, NUNCA])
        video = " ".join([c["prompt"], produto_txt, MAOS if tem_mao else "", NUNCA])
        cenas.append({**c, "prompt_imagem": re.sub(r"\s+", " ", imagem).strip(),
                      "prompt_video": re.sub(r"\s+", " ", video).strip()})

    plano = {
        "id": rot["id"], "produto": rot["produto"], "formato": rot["formato"], "preco_do_dia": preco,
        "cenario": str(mestre.relative_to(RAIZ)), "fotos_produto": [str(f.relative_to(RAIZ)) for f in fotos],
        "ganchos": ganchos, "fim": rot.get("fim", {}), "narracao": rot.get("narracao"), "cenas": cenas,
        "geracoes": {"imagens": len(cenas) + (0 if mestre.exists() else 1), "videos": len(cenas)},
        "erros": erros, "avisos": avisos,
    }
    pasta = UGC / "planos" / rot["id"]
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / "plano.json").write_text(json.dumps(plano, ensure_ascii=False, indent=2), encoding="utf-8")

    md = [f"# Plano de geração · {rot['id']}", ""]
    if erros:
        md += ["## ERROS (resolver antes de gastar crédito)", ""] + [f"- {e}" for e in erros] + [""]
    if avisos:
        md += ["## Avisos", ""] + [f"- {a}" for a in avisos] + [""]
    md += [f"Produto: **{prod.get('nome')}** · formato {rot['formato']} · {total:.1f} s · "
           f"gerações: {plano['geracoes']['imagens']} imagens + {plano['geracoes']['videos']} vídeos "
           "(o custo em crédito aparece na ferramenta antes de confirmar)", "",
           "Referências em TODA geração: a imagem mestre do cenário + as fotos do produto.", "",
           "## Ganchos (texto na tela)", ""] + [f"- **{k}:** {t}" for k, t in ganchos.items()] + [""]
    if not mestre.exists():
        md += ["## 0 · Imagem mestre do cenário", "", "Prompt em `ugc-ia/cenario/biblia.md`. Gere, escolha uma e salve em "
               f"`{mestre.relative_to(RAIZ)}`.", ""]
    for c in cenas:
        md += [f"## Cena {c['id']} · {c['dur_s']} s · {c['acao']}", "",
               f"Função mostrada: {c.get('funcao') or '(plano final)'}" + (f" · contato em {c['contato_s']} s" if c.get("contato_s") else ""), "",
               "**1. Imagem do primeiro quadro** (com as referências):", "", "```", c["prompt_imagem"], "```", "",
               "**2. Vídeo** (imagem → vídeo, a partir da imagem aprovada):", "", "```", c["prompt_video"], "```", "",
               f"Salvar como `ugc-ia/geracoes/{rot['id']}/cena-{c['id']}.mp4`" +
               (" (gancho: `cena-01-A.mp4`, `-B`, `-C` se a cena mudar por gancho)" if c["id"] == "01" else ""), ""]
    md += ["## Depois de gerar", "", f"1. `python3 ugc-ia/scripts/conferir.py ugc-ia/planos/{rot['id']}/plano.json`",
           f"2. `cd videos && node scripts/render-ugc.mjs ../ugc-ia/planos/{rot['id']}/plano.json --gancho A --fim serie`",
           "3. Ao postar: marcar **conteúdo gerado por IA** no TikTok.", ""]
    (pasta / "plano.md").write_text("\n".join(md), encoding="utf-8")

    print(f"{pasta.relative_to(RAIZ)}/plano.md · {len(erros)} erro(s), {len(avisos)} aviso(s)")
    for e in erros:
        print("  ERRO:", e)
    for a in avisos:
        print("  aviso:", a)
    sys.exit(1 if erros else 0)


if __name__ == "__main__":
    main()
