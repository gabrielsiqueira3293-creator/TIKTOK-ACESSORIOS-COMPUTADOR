#!/usr/bin/env python3
"""Midiateca do motor: efeitos sonoros, músicas e elementos em vídeo (MP4) para os vídeos em Remotion.
Os PNGs continuam em acervo.py; aqui fica o que toca e o que se mexe.

Catálogos: motor/acervo/sons/catalogo.json e motor/acervo/video/catalogo.json
Arquivos:  motor/acervo/sons/sfx/, motor/acervo/sons/musicas/, motor/acervo/video/  (+ um kit extra opcional: MOTOR_KIT_SFX=caminho/da/pasta)

Uso:
  midiateca.py verificar                         acha arquivos novos nas pastas, mede a duração, marca disponível/faltando
  midiateca.py listar [--tipo sfx|musica|video] [--uso X] [--faltando]
  midiateca.py sugerir --uso "revelacao,numero" [--tipo sfx] [--top 3]
  midiateca.py novo ID --tipo sfx|musica|video --uso "a,b" [--prompt "..."] [--direitos "..."] [--referencia URL]
  midiateca.py remotion PROJETO                  copia o que está disponível para PROJETO/public/acervo/ e escreve
                                                 PROJETO/src/acervo/midias.ts (SONS, MUSICAS, VIDEOS) para usar no código

Direitos: música de Reels viral (áudio em alta) só pode ser usada pelo app do Instagram, no orgânico; em anúncio
e no arquivo renderizado, use a versão livre (gerada na ElevenLabs no mesmo clima e BPM) — campo "direitos".
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))
from comum import MOTOR, RAIZ, agora_brt, gravar_json, ler_json  # noqa: E402

SONS = MOTOR / "acervo" / "sons"
VIDEO = MOTOR / "acervo" / "video"
KIT = Path(os.environ["MOTOR_KIT_SFX"]) if os.environ.get("MOTOR_KIT_SFX") else RAIZ / "motor" / "acervo" / "sons" / "kit"
EXT_AUDIO, EXT_VIDEO = {".mp3", ".wav", ".m4a", ".ogg"}, {".mp4", ".mov", ".webm"}


def cat_path(tipo: str) -> Path:
    return (VIDEO if tipo == "video" else SONS) / "catalogo.json"


def carregar(tipo: str) -> dict:
    return ler_json(cat_path(tipo), {}) or {}


def todos() -> dict:
    return {**carregar("sons"), **carregar("video")}


def salvar_item(item: dict) -> None:
    tipo = "video" if item["tipo"] == "video" else "sons"
    dados = carregar(tipo)
    dados[item["id"]] = {**dados.get(item["id"], {}), **{k: v for k, v in item.items() if v not in (None, "")}}
    gravar_json(cat_path(tipo), dict(sorted(dados.items())))


def duracao(arq: Path) -> float | None:
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(arq)],
                             capture_output=True, text=True, timeout=20).stdout.strip()
        return round(float(out), 2) if out else None
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return None


def verificar() -> dict:
    novos = 0
    pastas = [(KIT, "sfx", "kit de efeitos do projeto"),
              (SONS / "sfx", "sfx", "enviado pelo usuário"), (SONS / "musicas", "musica", "enviado pelo usuário"),
              (VIDEO, "video", "enviado pelo usuário"), (MOTOR / "acervo" / "animados", "animado", "enviado pelo usuário")]
    conhecidos = todos()
    for pasta, tipo, origem in pastas:
        if not pasta.exists():
            continue
        for arq in sorted(pasta.iterdir()):
            if tipo == "animado":
                if arq.suffix.lower() not in {".webp", ".gif", ".json"}:
                    continue
                tipo_arq = "lottie" if arq.suffix.lower() == ".json" else "animado"
            elif arq.suffix.lower() not in (EXT_VIDEO if tipo == "video" else EXT_AUDIO):
                continue
            iid = re.sub(r"[^a-z0-9_-]+", "_", arq.stem.lower())
            t = tipo_arq if tipo == "animado" else tipo
            if iid not in conhecidos:
                salvar_item({"id": iid, "tipo": t, "origem": origem, "uso": [], "criado_em": agora_brt().strftime("%Y-%m-%d")})
                novos += 1
            atual = conhecidos.get(iid, {})
            salvar_item({"id": iid, "tipo": t, "arquivo": str(arq.relative_to(RAIZ)),
                         "duracao_s": atual.get("duracao_s") if t in ("animado", "lottie") else duracao(arq), "status": "disponível"})
    # o que está no catálogo e não tem arquivo
    for tipo in ("sons", "video"):
        dados = carregar(tipo)
        for iid, it in dados.items():
            if not it.get("arquivo") or not (RAIZ / it["arquivo"]).exists():
                it["status"] = "gerar" if it.get("prompt") else "faltando"
        gravar_json(cat_path(tipo), dados)
    t = todos()
    return {"novos": novos, "disponiveis": sum(1 for x in t.values() if x.get("status") == "disponível"),
            "a_gerar": sum(1 for x in t.values() if x.get("status") == "gerar"),
            "faltando": sum(1 for x in t.values() if x.get("status") == "faltando")}


def remotion(projeto: Path) -> dict:
    pub, src = projeto / "public" / "acervo", projeto / "src" / "acervo"
    src.mkdir(parents=True, exist_ok=True)
    grupos = {"SONS": {}, "MUSICAS": {}, "VIDEOS": {}, "ANIMADOS": {}, "LOTTIES": {}}
    for iid, it in todos().items():
        if it.get("status") != "disponível":
            continue
        origem = RAIZ / it["arquivo"]
        sub = {"sfx": "sons", "musica": "musicas", "video": "videos", "animado": "animados", "lottie": "lotties"}[it["tipo"]]
        destino = pub / sub / origem.name
        destino.parent.mkdir(parents=True, exist_ok=True)
        if not destino.exists() or destino.stat().st_size != origem.stat().st_size:
            shutil.copy2(origem, destino)
        chave = {"sfx": "SONS", "musica": "MUSICAS", "video": "VIDEOS", "animado": "ANIMADOS", "lottie": "LOTTIES"}[it["tipo"]]
        grupos[chave][iid] = {"src": f"acervo/{sub}/{origem.name}", "dur": it.get("duracao_s"), "uso": it.get("uso", [])}
    ts = ["// Gerado por motor/lib/midiateca.py remotion — não edite à mão; rode o comando de novo.",
          "// Uso: <Audio src={staticFile(SONS.whoosh_in.src)} />  ·  <OffthreadVideo src={staticFile(VIDEOS.x.src)} />",
          "// ANIMADOS (WebP animado): <AnimatedImage src={staticFile(ANIMADOS.x.src)} />  ·  LOTTIES: @remotion/lottie com o JSON",
          "export type Midia = { src: string; dur: number | null; uso: string[] };"]
    for chave, itens in grupos.items():
        ts.append(f"export const {chave}: Record<string, Midia> = {json.dumps(itens, ensure_ascii=False, indent=2)};")
    (src / "midias.ts").write_text("\n".join(ts) + "\n", encoding="utf-8")
    ts_path = src / "midias.ts"
    return {k: len(v) for k, v in grupos.items()} | {"arquivo_ts": str(ts_path.relative_to(RAIZ)) if ts_path.is_relative_to(RAIZ) else str(ts_path)}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["verificar", "listar", "sugerir", "novo", "remotion"])
    ap.add_argument("pos", nargs="*")
    ap.add_argument("--tipo", choices=["sfx", "musica", "video", "animado", "lottie"])
    ap.add_argument("--uso")
    ap.add_argument("--faltando", action="store_true")
    ap.add_argument("--top", type=int, default=3)
    ap.add_argument("--prompt")
    ap.add_argument("--direitos")
    ap.add_argument("--referencia")
    a = ap.parse_args()

    if a.cmd == "verificar":
        print(json.dumps(verificar(), ensure_ascii=False))
    elif a.cmd in ("listar", "sugerir"):
        usos = [u.strip().lower() for u in (a.uso or "").split(",") if u.strip()]
        itens = [x for x in todos().values() if (not a.tipo or x["tipo"] == a.tipo)
                 and (not a.faltando or x.get("status") != "disponível")]
        if usos:
            itens = [dict(x, _nota=sum(1 for u in usos if any(u in t for t in x.get("uso", [])))) for x in itens]
            itens = [x for x in itens if x["_nota"]]
            itens.sort(key=lambda x: (-x["_nota"], x.get("status") != "disponível"))
        if a.cmd == "sugerir":
            itens = itens[: a.top]
        print(json.dumps([{k: x.get(k) for k in ("id", "tipo", "status", "uso", "duracao_s", "arquivo", "direitos")} for x in itens],
                         ensure_ascii=False, indent=1))
    elif a.cmd == "novo":
        if not a.tipo:
            raise SystemExit("--tipo sfx|musica|video")
        salvar_item({"id": a.pos[0], "tipo": a.tipo, "uso": [u.strip() for u in (a.uso or "").split(",") if u.strip()],
                     "prompt": a.prompt, "direitos": a.direitos, "referencia": a.referencia,
                     "status": "gerar" if a.prompt else "faltando", "criado_em": agora_brt().strftime("%Y-%m-%d")})
        print(json.dumps({"novo": a.pos[0]}, ensure_ascii=False))
    elif a.cmd == "remotion":
        print(json.dumps(remotion(Path(a.pos[0]).resolve()), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
