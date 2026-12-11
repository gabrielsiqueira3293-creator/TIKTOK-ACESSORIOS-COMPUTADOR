#!/usr/bin/env python3
"""Única ponte do motor com o Manifold: cache local, limites, registro de gasto.

Dois modos:
  API      o script chama o Manifold sozinho (precisa da chave de API salva no ambiente: o proxy injeta
           o cabeçalho Authorization para mcp.manifoldmcp.com, ou a variável MANIFOLD_API_KEY).
  conector o Claude chama a ferramenta pelo conector "manifold" e entrega a resposta ao script
           (importar / importar-linhas). O script faz o resto igual.

Uso:
  manifold.py cache     <ferramenta> '<args-json>'                 HIT/MISS e caminho (sem gastar)
  manifold.py orcamento --execucao ID                              créditos usados e restantes
  manifold.py chamar    <ferramenta> '<args-json>' --execucao ID   modo API (cai para o modo conector se não houver chave)
  manifold.py importar  <ferramenta> '<args-json>' <arquivo> --execucao ID
  manifold.py importar-linhas <arquivo-compacto> --execucao ID     {"ferramenta","args","rows","meta"} escrito pelo Claude
  manifold.py importar-sessao [--arquivo T.jsonl] [--execucao ID] [--desde ISO]
                  lê a transcrição desta sessão do Claude Code e importa TODAS as chamadas mcp__manifold__*
                  com a resposta inteira (modo conector sem reescrever nada: é o jeito barato)
  manifold.py gasto     [--mes AAAA-MM] [--execucao ID]

Só ferramentas de leitura passam (lista FERRAMENTAS). Toda chamada vai para motor/cache/manifold e para
motor/gastos/AAAA-MM.csv; com --execucao, também para o manifest da execução.
"""
from __future__ import annotations

import argparse
import json
import os
import ssl
import sys
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(__file__))
from comum import (MOTOR, agora, agora_brt, anexar_csv, carregar_nicho, chave, gravar_json, ler_csv,  # noqa: E402
                   ler_data, ler_json, ler_resposta, limite, manifest, salvar_manifest, slug)

URL = "https://mcp.manifoldmcp.com/mcp"
CACHE = MOTOR / "cache" / "manifold"
GASTOS = MOTOR / "gastos"
COLUNAS_GASTO = ["quando_brt", "execucao", "ferramenta", "resumo", "creditos", "origem", "saldo", "request_id"]

# ferramenta -> categoria de validade do cache (horas em limites.validade_cache_horas do nicho)
FERRAMENTAS = {
    "instagram_get_profile": "perfil", "facebook_get_profile": "perfil",
    "instagram_get_reels": "reels", "instagram_get_posts": "reels", "instagram_search_posts": "reels",
    "instagram_get_post": "reels",
    "instagram_get_comments": "comentarios", "facebook_get_comments": "comentarios",
    "instagram_get_transcript": "transcricao", "facebook_get_transcript": "transcricao",
    "ads_search_ads": "ads", "ads_get_advertiser_ads": "ads", "ads_get_ad": "ads",
    "seo_get_page": "pagina",
}
VALIDADE_PADRAO = {"perfil": 72, "reels": 24, "comentarios": 72, "transcricao": 720, "ads": 24, "pagina": 168}


class SemChave(Exception):
    pass


# ------------------------------------------------------------------ cache
def caminho_cache(ferramenta: str, args: dict):
    rotulo = args.get("handle") or args.get("query") or args.get("advertiser") or args.get("url") or args.get("id") or ""
    return CACHE / ferramenta / f"{slug(str(rotulo), 30)}-{chave(ferramenta, args)}.json"


def validade_horas(cfg: dict, ferramenta: str) -> float:
    cat = FERRAMENTAS.get(ferramenta, "reels")
    tabela = {**VALIDADE_PADRAO, **(limite(cfg, "validade_cache_horas", {}) or {})}
    return float(tabela.get(cat, 24))


def consultar_cache(cfg: dict, ferramenta: str, args: dict):
    p = caminho_cache(ferramenta, args)
    reg = ler_json(p)
    if not reg:
        return None, p
    salvo = ler_data(reg.get("salvo_em"))
    if salvo and (agora() - salvo).total_seconds() / 3600 <= validade_horas(cfg, ferramenta):
        return reg, p
    return None, p


def gravar_cache(ferramenta: str, args: dict, resposta: dict, origem: str):
    p = caminho_cache(ferramenta, args)
    gravar_json(p, {"ferramenta": ferramenta, "args": args, "salvo_em": agora().isoformat(), "origem": origem,
                    "resposta": resposta})
    return p


# ------------------------------------------------------------------ gasto e orçamento
def creditos_de(resposta: dict) -> float:
    meta = (resposta or {}).get("meta") or {}
    try:
        return float(meta.get("credits_charged") or 0)
    except (TypeError, ValueError):
        return 0.0


def registrar_gasto(execucao: str | None, ferramenta: str, args: dict, resposta: dict, origem: str, quando=None) -> None:
    meta = (resposta or {}).get("meta") or {}
    resumo = args.get("handle") or args.get("query") or args.get("advertiser") or args.get("url") or args.get("id") or ""
    quando = quando or agora_brt()
    anexar_csv(GASTOS / f"{quando:%Y-%m}.csv", {
        "quando_brt": quando.strftime("%Y-%m-%d %H:%M"), "execucao": execucao or "",
        "ferramenta": ferramenta, "resumo": str(resumo)[:80], "creditos": creditos_de(resposta) if origem != "cache" else 0,
        "origem": origem, "saldo": meta.get("credits_remaining", ""), "request_id": meta.get("request_id", ""),
    }, COLUNAS_GASTO)


def gasto_execucao(execucao: str) -> float:
    total = 0.0
    for arq in GASTOS.glob("*.csv"):
        for l in ler_csv(arq):
            if l.get("execucao") == execucao:
                try:
                    total += float(l.get("creditos") or 0)
                except ValueError:
                    pass
    return total


def gasto_mes(mes: str | None = None) -> float:
    mes = mes or f"{agora_brt():%Y-%m}"
    return sum(float(l.get("creditos") or 0) for l in ler_csv(GASTOS / f"{mes}.csv"))


def orcamento(cfg: dict, execucao: str | None) -> dict:
    lim_exec = float(limite(cfg, "creditos_por_execucao", 60))
    lim_mes = float(limite(cfg, "creditos_por_mes", 230))
    usado_exec = gasto_execucao(execucao) if execucao else 0.0
    usado_mes = gasto_mes()
    return {"execucao": execucao, "usado_execucao": usado_exec, "limite_execucao": lim_exec,
            "usado_mes": usado_mes, "limite_mes": lim_mes,
            "restante": max(0.0, min(lim_exec - usado_exec, lim_mes - usado_mes))}


def anotar_execucao(execucao: str | None, ferramenta: str, args: dict, caminho, resposta: dict, origem: str,
                    quando=None) -> None:
    if not execucao:
        return
    m = manifest(execucao)
    rel = str(caminho.relative_to(MOTOR))
    m["chamadas"] = [c for c in m.get("chamadas", []) if c.get("arquivo") != rel]  # a mesma consulta conta uma vez
    m["chamadas"].append({
        "ferramenta": ferramenta, "args": args, "arquivo": rel, "origem": origem,
        "creditos": 0 if origem == "cache" else creditos_de(resposta),
        "quando_brt": (quando or agora_brt()).strftime("%Y-%m-%d %H:%M"),
    })
    salvar_manifest(execucao, m)


# ------------------------------------------------------------------ modo API (MCP por HTTP)
def _post(corpo: dict, sessao: str | None) -> tuple[dict | None, str | None]:
    token = os.environ.get("MANIFOLD_API_KEY", "chave-injetada-pelo-proxy")
    cab = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream",
           "MCP-Protocol-Version": "2025-06-18", "Authorization": f"Bearer {token}"}
    if sessao:
        cab["Mcp-Session-Id"] = sessao
    cafile = os.environ.get("MOTOR_CA_BUNDLE")  # CA extra (proxy corporativo), opcional
    req = urllib.request.Request(URL, data=json.dumps(corpo).encode(), headers=cab, method="POST")
    try:
        with urllib.request.urlopen(req, context=ssl.create_default_context(cafile=cafile), timeout=180) as r:
            sid = r.headers.get("mcp-session-id") or sessao
            texto = r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            raise SemChave(f"Manifold recusou ({e.code}): falta a chave de API")
        raise SystemExit(f"Manifold respondeu {e.code}: {e.read()[:300]!r}")
    if not texto.strip():
        return None, sid
    if texto.lstrip().startswith("{"):
        return json.loads(texto), sid
    ultimo = None  # text/event-stream: pega o último "data:" com JSON
    for linha in texto.splitlines():
        if linha.startswith("data:"):
            try:
                ultimo = json.loads(linha[5:].strip())
            except json.JSONDecodeError:
                pass
    return ultimo, sid


def chamar_api(ferramenta: str, args: dict) -> dict:
    ini, sid = _post({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
        "protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "motor-social", "version": "1.0"}}}, None)
    _post({"jsonrpc": "2.0", "method": "notifications/initialized"}, sid)
    resp, _ = _post({"jsonrpc": "2.0", "id": 2, "method": "tools/call",
                     "params": {"name": ferramenta, "arguments": args}}, sid)
    if not resp or "result" not in resp:
        raise SystemExit(f"Resposta inesperada do Manifold: {str(resp)[:300]}")
    res = resp["result"]
    if res.get("structuredContent"):
        return res["structuredContent"]
    for parte in res.get("content", []):
        if parte.get("type") == "text":
            try:
                return json.loads(parte["text"])
            except json.JSONDecodeError:
                return {"texto": parte["text"]}
    return res


# ------------------------------------------------------------------ comandos
def validar(ferramenta: str) -> None:
    if ferramenta not in FERRAMENTAS:
        raise SystemExit(f"{ferramenta}: fora da lista de leitura permitida ({', '.join(sorted(FERRAMENTAS))})")


def cmd_chamar(cfg, ferramenta, args, execucao, forcar=False) -> int:
    validar(ferramenta)
    reg, p = consultar_cache(cfg, ferramenta, args)
    if reg and not forcar:
        registrar_gasto(execucao, ferramenta, args, reg["resposta"], "cache")
        anotar_execucao(execucao, ferramenta, args, p, reg["resposta"], "cache")
        print(json.dumps({"status": "cache", "arquivo": str(p)}, ensure_ascii=False))
        return 0
    orc = orcamento(cfg, execucao)
    if orc["restante"] < 1:
        print(json.dumps({"status": "sem_orcamento", **orc}, ensure_ascii=False))
        return 2
    args_envio = {**args, "max_credits": int(min(orc["restante"], args.get("max_credits", orc["restante"])))}
    try:
        resposta = chamar_api(ferramenta, args_envio)
    except SemChave as e:
        print(json.dumps({"status": "modo_conector", "motivo": str(e), "faca": (
            f"chame mcp__manifold__{ferramenta} com {json.dumps(args_envio, ensure_ascii=False)} e depois "
            f"manifold.py importar {ferramenta} '<args>' <arquivo> --execucao {execucao}")}, ensure_ascii=False))
        return 3
    if isinstance(resposta, dict) and resposta.get("error"):
        print(json.dumps({"status": "erro", "erro": resposta.get("error")}, ensure_ascii=False))
        registrar_gasto(execucao, ferramenta, args, resposta, "api")
        return 4
    p = gravar_cache(ferramenta, args, resposta, "api")
    registrar_gasto(execucao, ferramenta, args, resposta, "api")
    anotar_execucao(execucao, ferramenta, args, p, resposta, "api")
    print(json.dumps({"status": "ok", "arquivo": str(p), "creditos": creditos_de(resposta)}, ensure_ascii=False))
    return 0


def cmd_importar(ferramenta, args, arquivo, execucao, origem="conector") -> int:
    validar(ferramenta)
    resposta = ler_resposta(arquivo)
    p = gravar_cache(ferramenta, args, resposta, origem)
    registrar_gasto(execucao, ferramenta, args, resposta, origem)
    anotar_execucao(execucao, ferramenta, args, p, resposta, origem)
    linhas = len(resposta.get("rows") or []) if isinstance(resposta, dict) else 0
    print(json.dumps({"status": "importado", "arquivo": str(p), "linhas": linhas,
                      "creditos": creditos_de(resposta)}, ensure_ascii=False))
    return 0


# ------------------------------------------------------------------ modo conector pela transcrição
PREFIXO = "mcp__manifold__"
ARGS_DE_CONTROLE = {"max_credits", "dry_run"}


def transcricao_atual():
    """A transcrição desta sessão: o .jsonl mais recente da pasta do projeto em ~/.claude/projects."""
    from pathlib import Path
    from comum import RAIZ
    base = Path.home() / ".claude" / "projects"
    pasta = base / str(RAIZ).replace("/", "-")
    candidatos = sorted((pasta if pasta.exists() else base).glob("**/*.jsonl"), key=lambda x: x.stat().st_mtime)
    candidatos = [c for c in candidatos if "subagents" not in c.parts]
    if not candidatos:
        raise SystemExit("Não achei a transcrição da sessão (~/.claude/projects/*/*.jsonl); passe --arquivo")
    return candidatos[-1]


def texto_para_resposta(texto: str):
    """Resposta do conector como texto: JSON (às vezes com texto antes) ou o aviso de resultado grande
    gravado em arquivo pelo Claude Code ("Output has been saved to <caminho>")."""
    import re
    m = re.search(r"saved to (\S+\.txt)", texto)
    if texto.lstrip().startswith("Error: result") and m:
        return ler_resposta(m.group(1))
    ini = texto.find("{")
    if ini < 0:
        return None
    try:
        obj, _ = json.JSONDecoder().raw_decode(texto[ini:])
    except json.JSONDecodeError:
        return None
    return obj.get("structuredContent", obj) if isinstance(obj, dict) else obj


def pares_da_sessao(arquivo) -> list[tuple]:
    usos, pares = {}, []
    with open(arquivo, encoding="utf-8") as f:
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
                if b.get("type") == "tool_use" and str(b.get("name", "")).startswith(PREFIXO):
                    usos[b["id"]] = (ev.get("timestamp"), b["name"][len(PREFIXO):], b.get("input") or {})
                elif b.get("type") == "tool_result" and b.get("tool_use_id") in usos:
                    c = b.get("content")
                    texto = "".join(x.get("text", "") for x in c if isinstance(x, dict)) if isinstance(c, list) else str(c)
                    pares.append((*usos[b["tool_use_id"]], texto))
    return pares


def request_ids_registrados() -> set:
    ids = set()
    for arq in GASTOS.glob("*.csv"):
        ids |= {l.get("request_id") for l in ler_csv(arq) if l.get("request_id")}
    return ids


def cmd_importar_sessao(arquivo, execucao: str | None, desde: str | None) -> int:
    arquivo = arquivo or transcricao_atual()
    inicio_exec = ler_data(manifest(execucao).get("criado_em")) if execucao else None
    corte = ler_data(desde) if desde else None
    ja = request_ids_registrados()
    feitos, pulados = [], []
    for ts, ferramenta, entrada, texto in pares_da_sessao(arquivo):
        quando = ler_data(ts)
        if corte and quando and quando < corte:
            continue
        if ferramenta not in FERRAMENTAS:
            pulados.append({"ferramenta": ferramenta, "motivo": "fora da lista de leitura"})
            continue
        args = {k: v for k, v in entrada.items() if k not in ARGS_DE_CONTROLE}
        resposta = texto_para_resposta(texto)
        if not isinstance(resposta, dict) or resposta.get("error"):
            pulados.append({"ferramenta": ferramenta, "args": args,
                            "motivo": (resposta or {}).get("error", {}).get("error", "sem JSON") if isinstance(resposta, dict) else "sem JSON"})
            continue
        rid = ((resposta.get("meta") or {}).get("request_id")) or ""
        p = caminho_cache(ferramenta, args)
        atual = ler_json(p) or {}
        mais_novo = ler_data(atual.get("salvo_em"))
        if not mais_novo or (quando and quando >= mais_novo):
            gravar_json(p, {"ferramenta": ferramenta, "args": args, "salvo_em": (quando or agora()).isoformat(),
                            "origem": "sessao", "resposta": resposta})
        quando_brt = quando.astimezone(agora_brt().tzinfo) if quando else None
        da_execucao = bool(execucao and inicio_exec and quando and quando >= inicio_exec)
        if rid not in ja:
            registrar_gasto(execucao if da_execucao else "", ferramenta, args, resposta, "conector", quando_brt)
            ja.add(rid)
        # chamada feita antes desta execução entra nela como cache (crédito 0 para ela)
        anotar_execucao(execucao, ferramenta, args, p, resposta, "conector" if da_execucao else "cache", quando_brt)
        feitos.append({"ferramenta": ferramenta, "rotulo": str(args.get("handle") or args.get("query") or
                       args.get("advertiser") or args.get("url") or args.get("id"))[:60],
                       "linhas": len(resposta.get("rows") or []), "creditos": creditos_de(resposta)})
    print(json.dumps({"transcricao": str(arquivo), "importadas": len(feitos), "puladas": pulados, "itens": feitos},
                     ensure_ascii=False, indent=1))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("comando", choices=["cache", "orcamento", "chamar", "importar", "importar-linhas", "importar-sessao", "gasto"])
    ap.add_argument("pos", nargs="*")
    ap.add_argument("--execucao")
    ap.add_argument("--nicho")
    ap.add_argument("--mes")
    ap.add_argument("--forcar", action="store_true", help="ignora o cache")
    ap.add_argument("--arquivo", help="transcrição .jsonl (importar-sessao)")
    ap.add_argument("--desde", help="só chamadas a partir desta data/hora ISO (importar-sessao)")
    a = ap.parse_args()
    cfg = carregar_nicho(a.nicho or (manifest(a.execucao).get("nicho") if a.execucao else None))

    if a.comando == "orcamento":
        print(json.dumps(orcamento(cfg, a.execucao), ensure_ascii=False))
        return 0
    if a.comando == "gasto":
        mes = a.mes or f"{agora_brt():%Y-%m}"
        linhas = [l for l in ler_csv(GASTOS / f"{mes}.csv") if not a.execucao or l.get("execucao") == a.execucao]
        por = {}
        for l in linhas:
            por.setdefault(l["ferramenta"], [0, 0.0])
            por[l["ferramenta"]][0] += 1
            por[l["ferramenta"]][1] += float(l.get("creditos") or 0)
        print(json.dumps({"mes": mes, "execucao": a.execucao, "chamadas": len(linhas),
                          "creditos": sum(v[1] for v in por.values()),
                          "por_ferramenta": {k: {"chamadas": v[0], "creditos": v[1]} for k, v in por.items()}},
                         ensure_ascii=False, indent=1))
        return 0
    if a.comando == "importar-sessao":
        return cmd_importar_sessao(a.arquivo, a.execucao, a.desde)
    if a.comando == "importar-linhas":
        comp = json.loads(open(a.pos[0], encoding="utf-8").read())
        tmp = MOTOR / "cache" / "_tmp_import.json"
        gravar_json(tmp, {"rows": comp.get("rows"), "meta": comp.get("meta", {}), **comp.get("extra", {})})
        r = cmd_importar(comp["ferramenta"], comp.get("args", {}), tmp, a.execucao, origem="conector-compacto")
        tmp.unlink(missing_ok=True)
        return r

    ferramenta, args = a.pos[0], json.loads(a.pos[1]) if len(a.pos) > 1 else {}
    if a.comando == "cache":
        reg, p = consultar_cache(cfg, ferramenta, args)
        print(json.dumps({"status": "HIT" if reg else "MISS", "arquivo": str(p),
                          "validade_horas": validade_horas(cfg, ferramenta)}, ensure_ascii=False))
        return 0
    if a.comando == "chamar":
        return cmd_chamar(cfg, ferramenta, args, a.execucao, a.forcar)
    if a.comando == "importar":
        return cmd_importar(ferramenta, args, a.pos[2], a.execucao)
    return 1


if __name__ == "__main__":
    sys.exit(main())
