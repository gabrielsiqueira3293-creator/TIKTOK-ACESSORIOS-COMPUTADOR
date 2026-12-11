#!/usr/bin/env python3
"""Campanha completa a partir do guia do motor: estrutura, copy de cada anúncio, criativos, economia do
low ticket (CPA de equilíbrio), orçamento, regras de corte e escala — e o pacote no formato do Adson
(create_scratch_campaign). Nada sobe daqui: quem sobe é o Claude pelo MCP do Adson, e o Adson pede a
aprovação do usuário. Tudo nasce PAUSADO.

Uso:
  campanha.py montar --base XX-2026-11-ads-004 [--produto chave-do-produto] [--modo teste|escala]
                     [--formato 4x5] [--orcamento 30] [--conta act_...] [--anuncios COD1,COD2]
  campanha.py interesses CAMPANHA.json '<json: [{"id","name","type"}, ...]>' [--salvar NOME]  (search_targeting; --salvar guarda no banco)
  campanha.py midias CAMPANHA.json MIDIAS.json      (resposta do list_media do Adson → mediaId de cada anúncio)
  campanha.py checar CAMPANHA.json                   (texto, tamanhos, links, arquivos, políticas, pendências)
  campanha.py adson CAMPANHA.json                    (imprime os argumentos de create_scratch_campaign)
  campanha.py registrar CAMPANHA.json --scratch ID   (liga cada código de variação ao anúncio, para a medição)
  campanha.py importar ARQUIVO.json                  (campanha colada pelo usuário no formato do campanha.json)

Saída: motor/campanhas/<base>-<modo>-<AAAAMMDD>/campanha.json e campanha.md (o plano legível).
Conta, pixel, Página, Instagram, landing, UTM, públicos e mídias vêm primeiro do banco de recursos
(motor/recursos/, recursos.py); o YAML do nicho é o plano B.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
from comum import NICHO_PADRAO, MOTOR, RAIZ, agora_brt, carregar_nicho, gravar_json, ler_json, manifest  # noqa: E402
from criativos import precos_site, resolver  # noqa: E402
import recursos  # noqa: E402  banco interno: conta, pixel, Página, Instagram, URLs, públicos e mídias já conhecidos

CAMPANHAS = MOTOR / "campanhas"
LIMITE_CONJUNTOS, LIMITE_ANUNCIOS = 5, 10  # limites do create_scratch_campaign do Adson
SELO = "Simulação estimada · não oficial."


# ------------------------------------------------------------------ fontes
def checkouts_site() -> dict:
    cfg = (RAIZ / "site" / "config.js").read_text(encoding="utf-8")
    m = re.search(r"checkout:\s*{([^}]*)}", cfg)
    return dict(re.findall(r'(\w+):\s*"([^"]+)"', m.group(1))) if m else {}


def achar_ficha(base: str) -> tuple[dict, str]:
    for arq in sorted((MOTOR / "execucoes").glob("*/analises/*.json")):
        an = ler_json(arq, {})
        if (an.get("modelagem") or {}).get("codigo_base") == base:
            return an, arq.parent.parent.name
    raise SystemExit(f"Nenhuma ficha com codigo_base {base} (rode a análise e medicao.py novo antes)")


def espec_criativo(base: str, modelagem: dict) -> dict:
    esp = ler_json(MOTOR / "criativos" / f"{base}.json", {})
    if esp:
        return esp
    # sem especificação de criativo: usa os ganchos e CTAs da modelagem ("A: texto", "1: texto")
    g = {x.split(":", 1)[0].strip(): x.split(":", 1)[1].strip() for x in modelagem.get("ganchos", []) if ":" in x}
    c = {x.split(":", 1)[0].strip(): x.split(":", 1)[1].strip() for x in modelagem.get("ctas", []) if ":" in x}
    return {"codigo_base": base, "ganchos": g, "ctas": c, "corpo": modelagem.get("ideia", "")}


def produto_de(esp: dict, modelagem: dict, forcado: str | None) -> str:
    if forcado:
        return forcado
    m = re.search(r"\{preco\.(\w+)\}", json.dumps([esp, modelagem], ensure_ascii=False))
    if not m:
        raise SystemExit("Não achei o produto ({preco.x}) na especificação: passe --produto")
    return m.group(1)


def limpar(t: str, precos: dict) -> str:
    return re.sub(r"==(.+?)==", r"\1", resolver(t or "", precos)).strip()


# ------------------------------------------------------------------ montar
def economia(cfg_c: dict, preco: float) -> dict:
    tx = cfg_c.get("taxa_checkout") or {}
    taxa = round(preco * float(tx.get("pct", 0)) + float(tx.get("fixa", 0)), 2)
    equilibrio = round(preco - taxa, 2)
    alvo = round(equilibrio * float(cfg_c.get("cpa_alvo_fator", 0.8)), 2)
    return {"preco": preco, "taxa_checkout_estimada": taxa, "cpa_equilibrio": equilibrio, "cpa_alvo": alvo,
            "orcamento_escala_diario": round(alvo * 50 / 7),
            "nota": "taxa da plataforma é suposição do YAML (confira no plano da sua plataforma de checkout); escala = CPA alvo × 50 ÷ 7 "
                    "(50 eventos por semana para sair do aprendizado, playbook do Adson)"}


def copy_anuncio(gancho: str, corpo: str, cta_txt: str, cta_id: str, prod: dict, preco_txt: str, comum: list) -> dict:
    bullets = "\n".join(f"✅ {b}" for b in prod.get("beneficios", [])[:3])
    if cta_id == "1":
        linha = "👉 Faça a prévia grátis no site: leva 1 minuto e roda no seu navegador."
        titulo, descricao = "Faça a prévia grátis da sua empresa", "Roda no navegador"
    else:
        linha = f"👉 {prod['nome']} por {preco_txt}: pagamento único e garantia de 7 dias."
        titulo, descricao = f"{prod['nome']} · {preco_txt}"[:40], "Garantia de 7 dias"
    partes = [gancho, corpo, bullets, linha, SELO]
    return {"message": "\n\n".join(p for p in partes if p), "headline": titulo, "description": descricao,
            "_cta_texto": cta_txt}


def montar(a) -> Path:
    an, execucao = achar_ficha(a.base)
    mod = an["modelagem"]
    nicho = manifest(execucao).get("nicho") or NICHO_PADRAO
    cfg = carregar_nicho(nicho)
    cfg_c = cfg.get("campanha") or {}
    kit = recursos.kit(nicho)          # o banco de recursos manda; o YAML é o plano B
    midias_conhecidas = recursos.midia_por_nome()
    precos, checkouts = precos_site(), checkouts_site()
    esp = espec_criativo(a.base, mod)
    chave_prod = produto_de(esp, mod, a.produto)
    prod = dict((cfg_c.get("produtos") or {}).get(chave_prod) or {"nome": chave_prod, "beneficios": []})
    preco = float(precos[chave_prod])
    preco_txt = resolver(f"{{preco.{chave_prod}}}", precos)
    eco = economia(cfg_c, preco)
    bumps = (recursos.carregar("produtos").get(chave_prod) or {}).get("bumps") or []
    if bumps:
        eco["order_bumps"] = bumps
        eco["nota_bump"] = "bump aceito sobe o ticket médio sem mudar o CPA; o CPA de equilíbrio acima não conta bump"
    formato = a.formato or cfg_c.get("formato", "4x5")
    pasta_cri = MOTOR / "criativos" / a.base
    botoes = cfg_c.get("botoes") or {"1": "LEARN_MORE", "2": "SHOP_NOW"}

    anuncios, faltam = [], []
    for g, gancho in (esp.get("ganchos") or {}).items():
        for c, cta in (esp.get("ctas") or {}).items():
            cod = f"{a.base}-gancho-{g}-cta-{c}"
            if a.anuncios and cod not in a.anuncios.split(","):
                continue
            arq = pasta_cri / f"{cod}_{formato}.png"
            if not arq.exists():
                faltam.append(arq.name)
            cp = copy_anuncio(limpar(gancho, precos), limpar(esp.get("corpo", ""), precos), limpar(cta, precos), c,
                              prod, preco_txt, cfg_c.get("comum", []))
            mid = midias_conhecidas.get(arq.stem.lower())  # já está na biblioteca do Adson? reaproveita o mediaId
            anuncios.append({"name": cod, "media": {"mediaId": mid or f"BUSCAR:{arq.name}"}, "message": cp["message"],
                             "headline": cp["headline"], "description": cp["description"],
                             "cta": botoes.get(c, "LEARN_MORE"),
                             **({"url": checkouts[chave_prod]} if a.destino == "checkout" and c == "2" else {})})
    if not anuncios:
        raise SystemExit("Nenhuma variação: confira ganchos/CTAs da especificação ou --anuncios")

    idade = cfg_c.get("idade") or [25, 60]
    pais = cfg_c.get("pais") or {"key": "BR", "name": "Brasil"}
    geo = {"included": [{"type": "country", "key": pais["key"], "name": pais["name"], "countryCode": pais["key"]}]}
    teste = a.modo == "teste"
    orc = float(a.orcamento or cfg_c.get("orcamento_teste_por_conjunto", 30))
    conjuntos = [{"name": f"{a.base} · aberto", "audience": {"advantagePlus": True, "ageMin": idade[0], "ageMax": idade[1], "geo": geo},
                  "ads": anuncios[:LIMITE_ANUNCIOS]}]
    if teste:
        salvos = list((kit.get("publicos") or {}).items())
        if salvos:  # público já resolvido antes: entra pronto, sem search_targeting
            nome_pub, itens = salvos[0]
            detalhado, nome_cj = [{"items": itens}], f"{a.base} · {nome_pub}"
        else:
            detalhado, nome_cj = [{"items": [], "BUSCAR": cfg_c.get("interesses", [])}], f"{a.base} · interesses"
        conjuntos.append({"name": nome_cj, "audience": {"ageMin": idade[0], "ageMax": idade[1], "geo": geo, "detailed": detalhado},
                          "ads": anuncios[:LIMITE_ANUNCIOS]})
        for cj in conjuntos:
            cj["dailyBudget"] = orc

    data = agora_brt().strftime("%Y%m%d")
    nome = f"[RT] {a.base} · {chave_prod} · {a.modo} · {agora_brt():%d/%m}"
    adson = {"accountIds": [a.conta or kit.get("conta") or "PREENCHER:act_..."], "name": nome,
             "objective": "OUTCOME_SALES", "optimizationGoal": "OFFSITE_CONVERSIONS", "conversionLocation": "WEBSITE",
             "customEventType": cfg_c.get("evento", "INITIATED_CHECKOUT"), "pixelId": kit.get("pixel"),
             "pageId": kit.get("pagina"), "instagramId": kit.get("instagram"),
             "budgetMode": "ABO" if teste else "CBO", "bidStrategy": "VOLUME", "cta": botoes.get("1", "LEARN_MORE"),
             "destination": {"url": kit.get("landing"), "urlParams": (kit.get("utm") or "").replace("{base}", a.base)},
             "adsets": conjuntos, "active": False}
    if not teste:
        adson["dailyBudget"] = eco["orcamento_escala_diario"]

    ref_fonte = an.get("fonte") or {}
    camp = {
        "codigo": f"{a.base}-{a.modo}-{data}", "base": a.base, "execucao": execucao, "nicho": nicho, "modo": a.modo,
        "criado_em": agora_brt().isoformat(timespec="minutes"), "status": "rascunho",
        "produto": {"chave": chave_prod, **prod, "preco": preco, "preco_texto": preco_txt,
                    "checkout": checkouts.get(chave_prod), "landing": cfg_c.get("landing")},
        "economia": eco,
        "referencia": {
            "item": an.get("item_id"), "concorrente": ref_fonte.get("autor"), "link": ref_fonte.get("link"),
            "metricas": ref_fonte.get("metricas"),
            "o_que_modelamos": [x for x in [mod.get("logica"), an.get("estrutura_nome"),
                                            (an.get("oferta") or {}).get("funil"), mod.get("diferencas")] if x],
            "o_que_nao_copiamos": "texto, marca, logo, imagem, rosto e oferta literal do concorrente: copy e criativos são nossos",
        },
        "ideia": mod.get("ideia"), "pilar": mod.get("pilar"),
        "regras": cfg_c.get("regras", []), "riscos": mod.get("riscos", []),
        "faltando_criativos": faltam,
        "adson": adson,
    }
    pasta = CAMPANHAS / camp["codigo"]
    gravar_json(pasta / "campanha.json", camp)
    escrever_md(camp, pasta / "campanha.md")
    return pasta / "campanha.json"


# ------------------------------------------------------------------ pendências e checagem
def pendencias(camp: dict) -> list[str]:
    ad, p = camp["adson"], []
    if any(str(x).startswith("PREENCHER") or not x for x in ad.get("accountIds", [])):
        p.append("conta de anúncios: escolha uma das contas (recursos.py listar contas) e grave com "
                 "recursos.py usar --nicho <nicho> --conta act_...")
    for cj in ad["adsets"]:
        if any("BUSCAR" in grupo for grupo in (cj.get("audience", {}).get("detailed") or [])):
            p.append(f"interesses do conjunto '{cj['name']}': search_targeting e depois campanha.py interesses")
        for x in cj["ads"]:
            if str(x["media"].get("mediaId", "")).startswith("BUSCAR:"):
                p.append(f"mídia {x['media']['mediaId'][7:]}: subir na biblioteca do Adson e rodar campanha.py midias")
    if ad.get("customEventType") == "PURCHASE":
        p.append("confirme que a plataforma de checkout envia Purchase ao pixel (Pixel + API de Conversões ligados) — senão use INITIATED_CHECKOUT")
    return list(dict.fromkeys(p))


def checar(camp: dict) -> dict:
    cfg = carregar_nicho(None)
    proibidos = [t.lower() for t in cfg.get("nunca_dizer", []) + (cfg.get("politica_meta") or {}).get("termos_risco", [])]
    erros, avisos = [], []
    ad = camp["adson"]
    if len(ad["adsets"]) > LIMITE_CONJUNTOS:
        erros.append(f"{len(ad['adsets'])} conjuntos (o Adson aceita até {LIMITE_CONJUNTOS})")
    for cj in ad["adsets"]:
        if len(cj["ads"]) > LIMITE_ANUNCIOS:
            erros.append(f"conjunto '{cj['name']}' com {len(cj['ads'])} anúncios (máx. {LIMITE_ANUNCIOS})")
        for x in cj["ads"]:
            texto = " ".join(str(x.get(k, "")) for k in ("message", "headline", "description")).lower()
            for t in proibidos:
                if t and t in texto:
                    erros.append(f"{x['name']}: termo proibido/arriscado '{t}'")
            if len(x.get("headline", "")) > 40:
                avisos.append(f"{x['name']}: título com {len(x['headline'])} caracteres (ideal 27–40)")
            if len(x.get("description", "")) > 30:
                avisos.append(f"{x['name']}: descrição com {len(x['description'])} caracteres (ideal 25–30)")
            primeira = (x.get("message") or "").split("\n")[0]
            if len(primeira) > 125:
                avisos.append(f"{x['name']}: 1ª linha com {len(primeira)} caracteres (aparecem ~125)")
            if SELO.lower().rstrip(".") not in (x.get("message") or "").lower():
                avisos.append(f"{x['name']}: sem o selo '{SELO}'")
    if "utm_content" not in (ad.get("destination") or {}).get("urlParams", ""):
        erros.append("destino sem utm_content={{ad.name}}: a medição D+7 não liga a venda ao código")
    if ad.get("active"):
        avisos.append("active=true: a campanha sobe ATIVA (só se o usuário pediu)")
    return {"erros": list(dict.fromkeys(erros)), "avisos": list(dict.fromkeys(avisos)), "pendencias": pendencias(camp)}


# ------------------------------------------------------------------ preenchimentos
def preencher_midias(camp: dict, midias) -> int:
    itens = midias if isinstance(midias, list) else (midias.get("items") or midias.get("rows") or midias.get("data") or [])
    por_nome = {}
    for m in itens:
        nome = str(m.get("name") or m.get("nome") or "")
        por_nome[nome.lower()] = m.get("mediaId") or m.get("id")
        por_nome[Path(nome).stem.lower()] = m.get("mediaId") or m.get("id")
    n = 0
    for cj in camp["adson"]["adsets"]:
        for x in cj["ads"]:
            mid = str(x["media"].get("mediaId", ""))
            if mid.startswith("BUSCAR:"):
                arq = mid[7:]
                achado = por_nome.get(arq.lower()) or por_nome.get(Path(arq).stem.lower())
                if achado:
                    x["media"]["mediaId"] = achado
                    n += 1
    return n


def preencher_interesses(camp: dict, itens: list[dict]) -> int:
    n = 0
    for cj in camp["adson"]["adsets"]:
        det = cj.get("audience", {}).get("detailed")
        if det and any("BUSCAR" in g for g in det):
            cj["audience"]["detailed"] = [{"items": [{"id": str(i["id"]), "name": i["name"], "type": i.get("type", "interests")}
                                                     for i in itens]}]
            n += 1
    return n


# ------------------------------------------------------------------ plano legível
def brl(v) -> str:
    v = float(v)
    txt = f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return "R$ " + (txt[:-3] if txt.endswith(",00") else txt)


def escrever_md(camp: dict, destino: Path) -> None:
    ad, eco, prod, ref = camp["adson"], camp["economia"], camp["produto"], camp["referencia"]
    L = [f"# Campanha {camp['codigo']}", "",
         f"**Ideia:** {camp.get('ideia') or ''}  ", f"**Produto:** {prod['nome']} · {prod['preco_texto']} · checkout {prod.get('checkout')}  ",
         f"**Modelo:** {ref.get('concorrente')} ({ref.get('link')})  ",
         f"**O que modelamos:** {' · '.join(ref['o_que_modelamos'])}  ", f"**O que não copiamos:** {ref['o_que_nao_copiamos']}", "",
         "## Economia (low ticket)", "", "| preço | taxa estimada | CPA de equilíbrio | CPA alvo | orçamento de escala/dia |",
         "|---|---|---|---|---|",
         f"| {brl(eco['preco'])} | {brl(eco['taxa_checkout_estimada'])} | {brl(eco['cpa_equilibrio'])} | {brl(eco['cpa_alvo'])} | {brl(eco['orcamento_escala_diario'])} |",
         "", f"_{eco['nota']}_", "",
         "## Estrutura", "",
         f"- Campanha **{ad['name']}** · objetivo Vendas no site · meta {ad['optimizationGoal']} · evento {ad['customEventType']} · "
         f"{ad['budgetMode']}{' ' + brl(ad['dailyBudget']) + '/dia' if ad.get('dailyBudget') else ''} · lance {ad['bidStrategy']} · "
         f"**{'ATIVA' if ad.get('active') else 'PAUSADA'}**",
         f"- Destino: {ad['destination']['url']} ?{ad['destination']['urlParams']}", ""]
    for cj in ad["adsets"]:
        aud = cj.get("audience", {})
        publico = "Advantage+ (aberto)" if aud.get("advantagePlus") else "interesses: " + ", ".join(
            [i.get("name") for g in aud.get("detailed", []) for i in g.get("items", [])] or
            [f"(a buscar) {', '.join(g.get('BUSCAR', []))}" for g in aud.get("detailed", [])])
        L.append(f"### Conjunto: {cj['name']}  ")
        L.append(f"{publico} · {aud.get('ageMin')}–{aud.get('ageMax')} anos · Brasil"
                 f"{' · ' + brl(cj['dailyBudget']) + '/dia' if cj.get('dailyBudget') else ''} · {len(cj['ads'])} anúncios")
        L.append("")
    L += ["## Anúncios (nome = código da variação; é o que a medição lê)", ""]
    vistos = set()
    for cj in ad["adsets"]:
        for x in cj["ads"]:
            if x["name"] in vistos:
                continue
            vistos.add(x["name"])
            L += [f"### {x['name']}", f"- Mídia: `{x['media'].get('mediaId')}`",
                  f"- Título: **{x['headline']}** · Descrição: {x['description']} · Botão: {x['cta']}", "",
                  "```", x["message"], "```", ""]
    L += ["## Regras de corte e escala", ""] + [f"- {r}" for r in camp.get("regras", [])]
    L += ["", "## Riscos", ""] + [f"- {r}" for r in camp.get("riscos", [])]
    pend = pendencias(camp)
    L += ["", "## Pendências antes de subir", ""] + ([f"- {p}" for p in pend] or ["- nenhuma"])
    destino.write_text("\n".join(L) + "\n", encoding="utf-8")


# ------------------------------------------------------------------ CLI
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["montar", "interesses", "midias", "checar", "adson", "registrar", "importar"])
    ap.add_argument("pos", nargs="*")
    ap.add_argument("--base")
    ap.add_argument("--produto")
    ap.add_argument("--modo", choices=["teste", "escala"], default="teste")
    ap.add_argument("--formato")
    ap.add_argument("--orcamento", type=float)
    ap.add_argument("--conta")
    ap.add_argument("--anuncios", help="só estas variações (escala: os vencedores)")
    ap.add_argument("--destino", choices=["landing", "checkout"], default="landing")
    ap.add_argument("--scratch")
    ap.add_argument("--salvar", help="interesses: nome para guardar o público no banco de recursos")
    a = ap.parse_args()

    if a.cmd == "montar":
        caminho = montar(a)
        camp = ler_json(caminho)
        print(json.dumps({"campanha": str(caminho.relative_to(RAIZ)), "plano": str(caminho.with_name("campanha.md").relative_to(RAIZ)),
                          **checar(camp)}, ensure_ascii=False, indent=1))
        return 0
    caminho = Path(a.pos[0])
    camp = ler_json(caminho)
    if a.cmd == "importar":  # campanha colada pelo usuário: valida e grava na pasta padrão
        if "adson" not in camp:
            raise SystemExit("O JSON precisa ter a chave 'adson' (formato do campanha.json)")
        camp.setdefault("codigo", f"importada-{agora_brt():%Y%m%d%H%M}")
        destino = CAMPANHAS / camp["codigo"] / "campanha.json"
        gravar_json(destino, camp)
        escrever_md(camp, destino.with_name("campanha.md"))
        print(json.dumps({"campanha": str(destino.relative_to(RAIZ)), **checar(camp)}, ensure_ascii=False, indent=1))
        return 0
    if a.cmd == "interesses":
        itens = json.loads(a.pos[1])
        n = preencher_interesses(camp, itens)
        if a.salvar:  # guarda o público resolvido para as próximas campanhas do nicho
            subprocess.run([sys.executable, str(Path(__file__).with_name("recursos.py")), "publico", "salvar", a.salvar,
                            json.dumps(itens, ensure_ascii=False), "--nicho", camp.get("nicho", NICHO_PADRAO)], check=True,
                           capture_output=True)
            subprocess.run([sys.executable, str(Path(__file__).with_name("recursos.py")), "usar", "--nicho",
                            camp.get("nicho", NICHO_PADRAO), "--publico", a.salvar], check=True, capture_output=True)
    elif a.cmd == "midias":
        n = preencher_midias(camp, json.loads(Path(a.pos[1]).read_text(encoding="utf-8")))
        subprocess.run([sys.executable, str(Path(__file__).with_name("recursos.py")), "midias", "importar", a.pos[1]],
                       check=False, capture_output=True)  # o banco de mídias guarda mediaId ↔ arquivo para reaproveitar
    elif a.cmd == "checar":
        r = checar(camp)
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return 2 if r["erros"] else (3 if r["pendencias"] else 0)
    elif a.cmd == "adson":
        r = checar(camp)
        if r["erros"] or r["pendencias"]:
            print(json.dumps({"status": "nao_pronta", **r}, ensure_ascii=False, indent=1))
            return 2 if r["erros"] else 3
        print(json.dumps(camp["adson"], ensure_ascii=False, indent=1))
        return 0
    elif a.cmd == "registrar":
        codigos = sorted({x["name"] for cj in camp["adson"]["adsets"] for x in cj["ads"]})
        for cod in codigos:
            subprocess.run([sys.executable, str(Path(__file__).with_name("medicao.py")), "registrar", cod,
                            "--canal", "meta_ads", "--identificador", cod], check=False, capture_output=True)
        camp["status"], camp["adson_scratch_id"] = "enviada ao Adson (aguardando aprovação)", a.scratch
        gravar_json(caminho, camp)
        subprocess.run([sys.executable, str(Path(__file__).with_name("recursos.py")), "campanha", "registrar", str(caminho),
                        "--scratch", a.scratch or "", "--nicho", camp.get("nicho", NICHO_PADRAO)], check=False, capture_output=True)
        n = len(codigos)
    gravar_json(caminho, camp)
    escrever_md(camp, caminho.with_name("campanha.md"))
    print(json.dumps({"ok": True, "alterados": n, "pendencias": pendencias(camp)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
