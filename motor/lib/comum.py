"""Funções comuns do motor de social media: caminhos, nicho, datas, arquivos e números."""
from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path

RAIZ = Path(os.environ["MOTOR_RAIZ"]).resolve() if os.environ.get("MOTOR_RAIZ") else Path(__file__).resolve().parents[2]
MOTOR = RAIZ / "motor"
BRT = timezone(timedelta(hours=float(os.environ.get("MOTOR_FUSO_HORAS", "-3"))))  # fuso do usuário (padrão: Brasília)
def _nicho_padrao() -> str:
    """MOTOR_NICHO, ou o único motor/nichos/*.yaml que não seja modelo/exemplo."""
    if os.environ.get("MOTOR_NICHO"):
        return os.environ["MOTOR_NICHO"]
    achados = [a.stem for a in (MOTOR / "nichos").glob("*.yaml") if not a.stem.startswith(("_", "exemplo-"))]
    return achados[0] if len(achados) == 1 else "meu-nicho"


NICHO_PADRAO = _nicho_padrao()


# ---------------------------------------------------------------- configuração
def carregar_nicho(nome: str | None = None) -> dict:
    import yaml

    nome = nome or NICHO_PADRAO
    arq = MOTOR / "nichos" / f"{nome}.yaml"
    if not arq.exists():
        raise SystemExit(f"Nicho não encontrado: {arq.relative_to(RAIZ)} (copie motor/nichos/_modelo.yaml)")
    cfg = yaml.safe_load(arq.read_text(encoding="utf-8")) or {}
    cfg.setdefault("nicho", nome)
    cfg.setdefault("limites", {})
    cfg.setdefault("busca", {})
    return cfg


def limite(cfg: dict, chave: str, padrao):
    return (cfg.get("limites") or {}).get(chave, padrao)


# ---------------------------------------------------------------- datas
def agora() -> datetime:
    return datetime.now(timezone.utc)


def agora_brt() -> datetime:
    return datetime.now(BRT)


def ler_data(valor) -> datetime | None:
    """ISO 8601 (com Z, +0000 ou só a data) -> datetime com fuso."""
    if not valor:
        return None
    v = str(valor).strip().replace("Z", "+00:00")
    v = re.sub(r"([+-]\d{2})(\d{2})$", r"\1:\2", v)
    try:
        d = datetime.fromisoformat(v)
    except ValueError:
        try:
            d = datetime.fromisoformat(v[:10])
        except ValueError:
            return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=timezone.utc)
    return d


def para_brt(valor) -> datetime | None:
    d = ler_data(valor)
    return d.astimezone(BRT) if d else None


# ---------------------------------------------------------------- texto e chaves
def slug(texto: str, tam: int = 40) -> str:
    t = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    t = re.sub(r"[^a-zA-Z0-9]+", "-", t).strip("-").lower()
    return t[:tam].strip("-") or "x"


def chave(ferramenta: str, args: dict) -> str:
    canon = json.dumps({"f": ferramenta, "a": args}, sort_keys=True, ensure_ascii=False)
    return hashlib.sha1(canon.encode()).hexdigest()[:12]


def num(valor) -> float | None:
    if valor is None or valor == "":
        return None
    if isinstance(valor, (int, float)):
        return float(valor)
    v = str(valor).strip().replace(" ", "")
    if "," in v:
        v = v.replace(".", "").replace(",", ".")
    try:
        return float(v)
    except ValueError:
        return None


def mediana(valores: list[float]) -> float | None:
    v = sorted(x for x in valores if x is not None)
    if not v:
        return None
    m = len(v) // 2
    return v[m] if len(v) % 2 else (v[m - 1] + v[m]) / 2


# ---------------------------------------------------------------- arquivos
def ler_json(caminho, padrao=None):
    p = Path(caminho)
    if not p.exists():
        return padrao
    return json.loads(p.read_text(encoding="utf-8"))


def gravar_json(caminho, obj) -> Path:
    p = Path(caminho)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
    return p


def ler_csv(caminho) -> list[dict]:
    p = Path(caminho)
    if not p.exists():
        return []
    with p.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def gravar_csv(caminho, linhas: list[dict], colunas: list[str]) -> Path:
    p = Path(caminho)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=colunas, extrasaction="ignore")
        w.writeheader()
        for l in linhas:
            w.writerow({c: ("" if l.get(c) is None else l.get(c)) for c in colunas})
    return p


def anexar_csv(caminho, linha: dict, colunas: list[str]) -> None:
    p = Path(caminho)
    p.parent.mkdir(parents=True, exist_ok=True)
    novo = not p.exists()
    with p.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=colunas, extrasaction="ignore")
        if novo:
            w.writeheader()
        w.writerow({c: ("" if linha.get(c) is None else linha.get(c)) for c in colunas})


def ler_resposta(arquivo) -> dict:
    """Lê o que o conector devolveu, salvo num arquivo: JSON puro, JSON com texto antes, ou a lista
    [{type: text, text: ...}] que o Claude Code grava quando a resposta é grande."""
    bruto = Path(arquivo).read_text(encoding="utf-8").strip()
    if bruto.startswith("["):
        try:
            lista = json.loads(bruto)
            if lista and isinstance(lista[0], dict) and "text" in lista[0]:
                bruto = "".join(x.get("text", "") for x in lista)
        except json.JSONDecodeError:
            pass
    ini = bruto.find("{")
    if ini < 0:
        raise SystemExit(f"{arquivo}: não achei JSON")
    obj, _ = json.JSONDecoder().raw_decode(bruto[ini:])
    if isinstance(obj, dict) and "structuredContent" in obj:
        obj = obj["structuredContent"]
    return obj


# ---------------------------------------------------------------- execuções
def pasta_execucao(execucao: str) -> Path:
    p = MOTOR / "execucoes" / execucao
    if not p.exists():
        raise SystemExit(f"Execução não encontrada: {execucao} (crie com execucao.py nova)")
    return p


def manifest(execucao: str) -> dict:
    return ler_json(pasta_execucao(execucao) / "manifest.json", {})


def salvar_manifest(execucao: str, m: dict) -> None:
    gravar_json(pasta_execucao(execucao) / "manifest.json", m)


# ---------------------------------------------------------------- marca (logo dos criativos e PDFs)
VAZIO_SVG = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='1' height='1'/%3E"


def logo_uri(negativo: bool = False) -> str:
    """Logo do YAML do nicho (marca.logo / marca.logo_negativo, caminho relativo à raiz do projeto);
    sem logo configurado, usa brand/logo-horizontal[-neg].svg se existir; senão, nada."""
    try:
        marca = carregar_nicho(None).get("marca") or {}
    except SystemExit:
        marca = {}
    marca = marca if isinstance(marca, dict) else {}
    rel = marca.get("logo_negativo" if negativo else "logo") or ("brand/logo-horizontal-neg.svg" if negativo else "brand/logo-horizontal.svg")
    arq = RAIZ / rel
    return arq.as_uri() if arq.exists() else VAZIO_SVG
