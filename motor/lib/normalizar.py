"""Transforma as respostas do Manifold (guardadas no cache) em linhas com nomes do motor.

Campos que o Instagram/Meta não publicam viram "indisponível" — nunca um número inventado.
"""
from __future__ import annotations

import re
from datetime import date
from urllib.parse import urlparse

from comum import MOTOR, agora_brt, ler_json, manifest, num, para_brt

INDISPONIVEL = "indisponível"


def respostas(execucao: str, ferramentas: set[str]) -> list[tuple[dict, dict]]:
    """(chamada, resposta) de cada chamada da execução cujas ferramentas interessam, sem repetir arquivo."""
    vistos, saida = set(), []
    for c in manifest(execucao).get("chamadas", []):
        if c["ferramenta"] not in ferramentas or c["arquivo"] in vistos:
            continue
        vistos.add(c["arquivo"])
        reg = ler_json(MOTOR / c["arquivo"], {})
        if reg.get("resposta"):
            saida.append((c, reg["resposta"]))
    return saida


def linhas_de(resposta: dict) -> list[dict]:
    if isinstance(resposta.get("rows"), list):
        return resposta["rows"]
    return [resposta] if resposta.get("url") or resposta.get("id") else []


def codigo_post(url: str) -> str:
    m = re.search(r"/(?:reel|reels|p|tv)/([^/?#]+)", url or "")
    return m.group(1) if m else ""


def _valor(v):
    return INDISPONIVEL if v is None else v


# ------------------------------------------------------------------ Instagram
def reel(r: dict) -> dict:
    d = para_brt(r.get("created_at"))
    texto = (r.get("text") or "").strip()
    cod = codigo_post(r.get("url", ""))
    return {
        "item_id": f"org-{cod}" if cod else f"org-{r.get('id', '')}",
        "perfil": (r.get("author") or "").lower(), "link": r.get("url", ""), "codigo": cod,
        "criado_utc": r.get("created_at", ""), "data": d.date().isoformat() if d else "",
        "hora": d.strftime("%H:%M") if d else "", "dia_semana": ["seg", "ter", "qua", "qui", "sex", "sáb", "dom"][d.weekday()] if d else "",
        "formato": r.get("media") or "", "duracao_s": r.get("duration_s"),
        "visualizacoes": _valor(r.get("views")), "curtidas": _valor(r.get("likes")),
        "comentarios": _valor(r.get("comments")), "compartilhamentos": _valor(r.get("shares")),
        "salvamentos": _valor(r.get("saves")),
        "primeira_linha": texto.splitlines()[0][:160] if texto else "", "legenda": texto,
        "hashtags": " ".join(f"#{h}" for h in (r.get("hashtags") or [])),
        "audio": r.get("music") or "", "publi": "sim" if r.get("is_ad") else "não",
    }


def perfil(r: dict) -> dict:
    return {
        "perfil": (r.get("handle") or "").lower(), "nome": r.get("name") or "", "seguidores": r.get("followers"),
        "verificado": "sim" if r.get("verified") else "não", "tipo": r.get("kind") or "", "bio": r.get("bio") or "",
        "relacionados": [x.get("url", "").rstrip("/").split("/")[-1] for x in (r.get("related") or []) if x.get("url")],
    }


# ------------------------------------------------------------------ Biblioteca de Anúncios
def destino_normalizado(url: str) -> str:
    if not url:
        return ""
    u = urlparse(url)
    return f"{u.netloc.lower().removeprefix('www.')}{u.path.rstrip('/')}"


def anuncio(r: dict) -> dict:
    primeira, ultima = para_brt(r.get("first_shown")), para_brt(r.get("last_shown"))
    ativo = bool(r.get("active"))
    fim = ultima.date() if ultima else (agora_brt().date() if ativo else None)
    dias = (fim - primeira.date()).days if (primeira and fim) else None
    textos = " ".join(str(r.get(k) or "") for k in ("headline", "body", "description"))
    destino = r.get("destination_url") or ""
    return {
        "item_id": f"ad-{r.get('id', '')}", "id": r.get("id", ""), "url": r.get("url", ""),
        "anunciante": r.get("advertiser") or "", "anunciante_id": r.get("advertiser_id") or "",
        "seguidores_anunciante": r.get("advertiser_followers"), "categorias": ", ".join(r.get("categories") or []),
        "titulo": r.get("headline") or "", "texto": r.get("body") or "", "descricao": r.get("description") or "",
        "formato": r.get("format") or "", "primeira": primeira.date().isoformat() if primeira else "",
        "ultima": ultima.date().isoformat() if ultima else "", "ativo": "sim" if ativo else "não",
        "dias_no_ar": dias, "versoes": r.get("versions") if r.get("versions") is not None else "",
        "posicionamentos": ", ".join(r.get("placements") or []), "cta": r.get("cta") or "",
        "destino": destino, "destino_norm": destino_normalizado(destino),
        "dominio": urlparse(destino).netloc.lower().removeprefix("www.") if destino else "",
        "media_url": r.get("media_url") or "", "dinamico": "sim" if "{{" in textos else "não",
        "impressoes": _valor(r.get("impressions")), "gasto": _valor(r.get("spend")),
    }


# ------------------------------------------------------------------ transcrições e páginas
def transcricoes(execucao: str) -> dict[str, str]:
    """url -> texto falado (Reels e anúncios em vídeo)."""
    saida = {}
    for c, r in respostas(execucao, {"instagram_get_transcript", "facebook_get_transcript"}):
        url = c["args"].get("url") or r.get("url", "")
        if r.get("text"):
            saida[url] = r["text"]
            cod = codigo_post(url)
            if cod:
                saida[cod] = r["text"]
            m = re.search(r"[?&]id=(\d+)", url)
            if m:
                saida[f"ad-{m.group(1)}"] = r["text"]
    return saida


def paginas(execucao: str) -> dict[str, dict]:
    """destino_norm -> página lida (texto, links, títulos)."""
    saida = {}
    for c, r in respostas(execucao, {"seo_get_page"}):
        url = r.get("final_url") or r.get("url") or c["args"].get("url", "")
        ant = saida.get(destino_normalizado(url)) or {}
        reg = {"url": url, "status": r.get("status") or ant.get("status"), "titulo": r.get("title") or ant.get("titulo", ""),
               "h2": r.get("h2") or ant.get("h2") or [], "texto": r.get("text") or ant.get("texto", ""),
               "links": r.get("links") or ant.get("links") or [], "palavras": r.get("word_count") or ant.get("palavras")}
        saida[destino_normalizado(url)] = reg  # a mesma página pedida duas vezes (texto e links) vira uma só
        saida[destino_normalizado(c["args"].get("url", ""))] = reg
    return saida


def hoje() -> date:
    return agora_brt().date()


__all__ = ["INDISPONIVEL", "anuncio", "codigo_post", "destino_normalizado", "hoje", "linhas_de", "num", "paginas",
           "perfil", "reel", "respostas", "transcricoes"]
