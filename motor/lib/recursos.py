#!/usr/bin/env python3
"""Banco interno de recursos reaproveitáveis do motor (como os Recursos do Adson): contas de anúncio,
pixels, Páginas, perfis do Instagram, URLs (landing, checkout, UTMs), públicos já resolvidos, produtos
(preço, checkout, id do produto na plataforma, order bumps), mídias já na biblioteca do Adson, campanhas criadas,
modelos de estrutura e o KIT de cada nicho (o que cada campanha daquele nicho usa).

Guarda IDs e metadados. NUNCA token, senha, chave de API ou token da API de Conversões.

Uso:
  recursos.py sincronizar-adson [--arquivo setup.json]   resposta do campaign_setup (sem --arquivo: a mais recente desta sessão)
  recursos.py sincronizar-site                            lê o site do usuário pelos caminhos de campanha.site no YAML (opcional)
  recursos.py usar --nicho N [--conta act_] [--pixel ID] [--pagina ID] [--instagram ID] [--publico NOME]
  recursos.py publico salvar NOME '<json [{"id","name","type"}]>' [--nicho N]
  recursos.py midias importar ARQUIVO.json               list_media do Adson: mediaId ↔ nome do arquivo (e código)
  recursos.py campanha registrar CAMPANHA.json [--scratch ID] [--meta-campanha ID] [--status S]
  recursos.py listar [tipo]                               tipos: contas pixels paginas instagram urls publicos produtos midias campanhas modelos kits
  recursos.py kit --nicho N                               o pacote que a campanha usa (JSON)
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
from comum import NICHO_PADRAO, MOTOR, RAIZ, agora_brt, carregar_nicho, gravar_json, ler_json  # noqa: E402

PASTA = MOTOR / "recursos"
TIPOS = ["contas", "pixels", "paginas", "instagram", "urls", "publicos", "produtos", "midias", "campanhas", "modelos", "kits"]
PROIBIDO = re.compile(r"(token|secret|senha|password|api[_-]?key|access)", re.I)


def carregar(tipo: str) -> dict:
    return ler_json(PASTA / f"{tipo}.json", {}) or {}


def salvar(tipo: str, dados: dict) -> None:
    for item in dados.values():  # trava de segurança: nada de credencial no banco
        if isinstance(item, dict) and any(PROIBIDO.search(k) for k in item):
            raise SystemExit(f"{tipo}: campo com cara de credencial não entra no banco de recursos")
    gravar_json(PASTA / f"{tipo}.json", dict(sorted(dados.items())))


def hoje() -> str:
    return agora_brt().strftime("%Y-%m-%d %H:%M")


def negocio(nome: str) -> str | None:
    n = (nome or "").lower()
    for chave, termos in (carregar_nicho(None).get("negocios") or {}).items():  # negocios: {minha-marca: [termo, ...]}
        if any(str(t).lower() in n for t in termos):
            return chave
    return None


def upsert(tipo: str, chave: str, novo: dict) -> None:
    dados = carregar(tipo)
    atual = dados.get(chave, {})
    dados[chave] = {**atual, **{k: v for k, v in novo.items() if v not in (None, "")}, "visto_em": hoje()}
    dados[chave].setdefault("criado_em", hoje())
    salvar(tipo, dados)


# ------------------------------------------------------------------ Adson
def ultima_resposta_da_sessao(ferramenta: str) -> dict:
    from manifold import transcricao_atual
    usos, ultima = {}, None
    with open(transcricao_atual(), encoding="utf-8") as f:
        for linha in f:
            try:
                ev = json.loads(linha)
            except json.JSONDecodeError:
                continue
            cont = (ev.get("message") or {}).get("content")
            if not isinstance(cont, list):
                continue
            for b in cont:
                if not isinstance(b, dict):
                    continue
                if b.get("type") == "tool_use" and b.get("name") == ferramenta:
                    usos[b["id"]] = True
                elif b.get("type") == "tool_result" and b.get("tool_use_id") in usos:
                    c = b.get("content")
                    ultima = "".join(x.get("text", "") for x in c if isinstance(x, dict)) if isinstance(c, list) else str(c)
    if not ultima:
        raise SystemExit(f"Nenhuma resposta de {ferramenta} nesta sessão: chame a ferramenta antes ou passe --arquivo")
    return json.loads(ultima[ultima.find("{"):])


def sincronizar_adson(setup: dict) -> dict:
    n = {}
    for c in (setup.get("accounts") or {}).get("items", []):
        upsert("contas", c["accountId"], {"id": c["accountId"], "nome": c.get("label"), "moeda": c.get("currency"),
                                         "status": c.get("status"), "negocio": negocio(c.get("label")), "fonte": "adson"})
        n["contas"] = n.get("contas", 0) + 1
    for p in (setup.get("pages") or {}).get("items", []):
        upsert("paginas", p["pageId"], {"id": p["pageId"], "nome": p.get("name"), "negocio": negocio(p.get("name")), "fonte": "adson"})
        n["paginas"] = n.get("paginas", 0) + 1
    for p in (setup.get("messagingOptions") or {}).get("pages", []):  # business id de cada Página
        if p.get("id") in carregar("paginas"):
            upsert("paginas", p["id"], {"business_id": p.get("businessId")})
    for i in (setup.get("instagram") or {}).get("items", []):
        upsert("instagram", i["instagramId"], {"id": i["instagramId"], "handle": i.get("name"), "negocio": negocio(i.get("name")),
                                               "fonte": "adson"})
        n["instagram"] = n.get("instagram", 0) + 1
    for x in (setup.get("pixels") or {}).get("items", []):
        upsert("pixels", x["pixelId"], {"id": x["pixelId"], "nome": x.get("name"), "negocio": negocio(x.get("name")), "fonte": "adson"})
        n["pixels"] = n.get("pixels", 0) + 1
    for u in (setup.get("savedUrls") or {}).get("items", []):
        nome = u.get("name") or u.get("url")
        upsert("urls", nome, {"nome": nome, "url": u.get("url"), "params": u.get("urlParams"), "adson_url_id": u.get("id") or u.get("urlId"),
                              "fonte": "adson"})
        n["urls"] = n.get("urls", 0) + 1
    for a in (setup.get("audiences") or {}).get("items", []):
        nome = a.get("name") or a.get("id")
        upsert("publicos", nome, {"nome": nome, "adson_audience_id": a.get("id") or a.get("audienceId"), "fonte": "adson"})
        n["publicos"] = n.get("publicos", 0) + 1
    objetivos = {o["objective"]: {"metas": [g["optimizationGoal"] for g in o.get("goals", [])], "botoes": o.get("ctas", []),
                                  "botao_padrao": o.get("defaultCta")} for o in setup.get("objectives", [])}
    gravar_json(PASTA / "adson_objetivos.json", {"atualizado_em": hoje(), "objetivos": objetivos,
                                                  "nao_suportado": setup.get("notSupported")})
    return n


# ------------------------------------------------------------------ site do usuário (opcional)
def sincronizar_site() -> dict:
    """Lê do YAML (campanha.site) onde estão o pixel e os produtos do SEU site:
    campanha:
      site:
        config: site/config.js          # arquivo com o id do pixel
        pixel_regex: 'pixelMeta:\\s*"(\\d+)"'
        produtos: data/produtos.json     # {chave: {preco, checkout, product_id}, _bumps: {chave: [{oferece, preco}]}}
    """
    nicho = carregar_nicho(None)
    cfg_c = nicho.get("campanha") or {}
    site = cfg_c.get("site") or {}
    marca = nicho.get("marca") or nicho.get("nicho")
    pixel = None
    if site.get("config") and (RAIZ / site["config"]).exists():
        cfg = (RAIZ / site["config"]).read_text(encoding="utf-8")
        pixel = (re.search(site.get("pixel_regex") or r'pixel\w*:\s*"(\d+)"', cfg) or [None, None])[1]
    if pixel:
        upsert("pixels", pixel, {"id": pixel, "instalado_em": [f"landing ({site['config']})"],
                                 "compra_na_plataforma": "a confirmar (Pixel + API de Conversões no painel da plataforma de checkout)"})
    landing = cfg_c.get("landing")
    if landing:
        upsert("urls", "landing", {"nome": "landing", "tipo": "landing", "url": landing, "params": cfg_c.get("utm"), "negocio": marca})
    plat = ler_json(RAIZ / site["produtos"], {}) if site.get("produtos") else {}
    plat = plat or {}
    bumps = plat.get("_bumps") or {}
    n = 0
    for chave, prod in (cfg_c.get("produtos") or {}).items():
        k = plat.get(chave) or {}
        upsert("produtos", chave, {"chave": chave, "nome": prod.get("nome"), "preco": float(prod.get("preco") or k.get("preco") or 0),
                                   "checkout": k.get("checkout") or prod.get("checkout"), "product_id": k.get("product_id"),
                                   "beneficios": prod.get("beneficios"), "negocio": marca,
                                   "bumps": [{"oferece": b.get("oferece"), "preco": b.get("preco")} for b in bumps.get(chave, [])]})
        if k.get("checkout") or prod.get("checkout"):
            upsert("urls", f"checkout-{chave}", {"nome": f"checkout-{chave}", "tipo": "checkout",
                                                 "url": k.get("checkout") or prod.get("checkout"), "produto": chave, "negocio": marca})
        n += 1
    return {"pixel_landing": pixel, "produtos": n, "landing": landing}


# ------------------------------------------------------------------ kit do nicho
def kit(nicho: str) -> dict:
    """O que uma campanha desse nicho usa: primeiro o banco de recursos, depois o YAML do nicho."""
    k = carregar("kits").get(nicho, {})
    cfg_c = (carregar_nicho(nicho).get("campanha") or {})
    urls = carregar("urls")
    publicos = carregar("publicos")
    nomes_pub = k.get("publicos") or []
    return {
        "nicho": nicho,
        "conta": k.get("conta") or cfg_c.get("conta") or None,
        "pixel": k.get("pixel") or cfg_c.get("pixel"),
        "pagina": k.get("pagina") or cfg_c.get("pagina"),
        "instagram": k.get("instagram") or cfg_c.get("instagram"),
        "landing": (urls.get(k.get("landing", "landing")) or {}).get("url") or cfg_c.get("landing"),
        "utm": (urls.get(k.get("landing", "landing")) or {}).get("params") or cfg_c.get("utm"),
        "publicos": {n: publicos[n].get("itens", []) for n in nomes_pub if n in publicos},
    }


def midia_por_nome() -> dict:
    return {Path(m.get("nome", "")).stem.lower(): mid for mid, m in carregar("midias").items()}


# ------------------------------------------------------------------ CLI
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["sincronizar-adson", "sincronizar-site", "usar", "publico", "midias", "campanha", "listar", "kit"])
    ap.add_argument("pos", nargs="*")
    ap.add_argument("--arquivo")
    ap.add_argument("--nicho", default=NICHO_PADRAO)
    ap.add_argument("--conta")
    ap.add_argument("--pixel")
    ap.add_argument("--pagina")
    ap.add_argument("--instagram")
    ap.add_argument("--publico", action="append")
    ap.add_argument("--scratch")
    ap.add_argument("--meta-campanha")
    ap.add_argument("--status")
    a = ap.parse_args()

    if a.cmd == "sincronizar-adson":
        setup = json.loads(Path(a.arquivo).read_text(encoding="utf-8")) if a.arquivo else ultima_resposta_da_sessao(
            "mcp__CLAUDE_ADSON__campaign_setup")
        print(json.dumps({"sincronizado": sincronizar_adson(setup)}, ensure_ascii=False))
    elif a.cmd == "sincronizar-site":
        print(json.dumps(sincronizar_site(), ensure_ascii=False))
    elif a.cmd == "usar":
        kits = carregar("kits")
        atual = kits.get(a.nicho, {})
        for campo, valor, tipo in (("conta", a.conta, "contas"), ("pixel", a.pixel, "pixels"),
                                   ("pagina", a.pagina, "paginas"), ("instagram", a.instagram, "instagram")):
            if valor:
                if valor not in carregar(tipo):
                    raise SystemExit(f"{valor} não está em {tipo}: sincronize com o Adson antes (sincronizar-adson)")
                atual[campo] = valor
        if a.publico:
            atual["publicos"] = sorted(set((atual.get("publicos") or []) + a.publico))
        atual["atualizado_em"] = hoje()
        kits[a.nicho] = atual
        salvar("kits", kits)
        print(json.dumps(kit(a.nicho), ensure_ascii=False, indent=1))
    elif a.cmd == "publico":
        if not a.pos or a.pos[0] != "salvar" or len(a.pos) < 3:
            raise SystemExit("uso: recursos.py publico salvar NOME '<json>'")
        itens = [{"id": str(i["id"]), "name": i["name"], "type": i.get("type", "interests")} for i in json.loads(a.pos[2])]
        upsert("publicos", a.pos[1], {"nome": a.pos[1], "itens": itens, "fonte": "search_targeting", "nicho": a.nicho})
        print(json.dumps({"publico": a.pos[1], "itens": len(itens)}, ensure_ascii=False))
    elif a.cmd == "midias":
        dados = json.loads(Path(a.pos[1] if a.pos and a.pos[0] == "importar" else a.pos[0]).read_text(encoding="utf-8"))
        itens = dados if isinstance(dados, list) else (dados.get("items") or dados.get("rows") or dados.get("data") or [])
        n = 0
        for m in itens:
            mid = m.get("mediaId") or m.get("id")
            nome = m.get("name") or m.get("nome") or ""
            cod = re.match(r"([A-Z]{2,}-\d{4}-\d{2}-(?:ads|org)-\d{3}(?:-gancho-[A-Z](?:-cta-\d)?)?)", Path(nome).stem)
            fmt = re.search(r"_(4x5|1x1|9x16)$", Path(nome).stem)
            if mid:
                upsert("midias", mid, {"mediaId": mid, "nome": nome, "tipo": m.get("kind") or m.get("type"),
                                       "codigo": cod.group(1) if cod else None, "formato": fmt.group(1) if fmt else None,
                                       "fonte": "adson list_media"})
                n += 1
        print(json.dumps({"midias": n}, ensure_ascii=False))
    elif a.cmd == "campanha":
        camp = ler_json(Path(a.pos[1] if a.pos and a.pos[0] == "registrar" else a.pos[0]))
        ad = camp.get("adson") or {}
        upsert("campanhas", camp["codigo"], {
            "codigo": camp["codigo"], "base": camp.get("base"), "nicho": a.nicho, "conta": (ad.get("accountIds") or [None])[0],
            "nome": ad.get("name"), "pixel": ad.get("pixelId"), "evento": ad.get("customEventType"),
            "adson_scratch_id": a.scratch or camp.get("adson_scratch_id"), "meta_campanha_id": a.meta_campanha,
            "status": a.status or camp.get("status"), "anuncios": sorted({x["name"] for cj in ad.get("adsets", []) for x in cj.get("ads", [])})})
        print(json.dumps({"campanha": camp["codigo"]}, ensure_ascii=False))
    elif a.cmd == "listar":
        tipos = [a.pos[0]] if a.pos else TIPOS
        print(json.dumps({t: carregar(t) for t in tipos} if a.pos else {t: len(carregar(t)) for t in tipos},
                         ensure_ascii=False, indent=1))
    elif a.cmd == "kit":
        print(json.dumps(kit(a.nicho), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
