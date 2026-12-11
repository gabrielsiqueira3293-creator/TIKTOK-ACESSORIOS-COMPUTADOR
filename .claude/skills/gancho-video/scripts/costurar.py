#!/usr/bin/env python3
"""Costura cada gancho no começo do MESMO corpo de vídeo e gera as variantes do teste A/B, com áudio em −14 LUFS.

Uso:
  costurar.py --corpo corpo.mp4 --ganchos out/G0001.mp4 out/G0002.mp4 ... --codigo mapas-v20 --saida variantes/
              [--cortar-inicio 3] [--formato 9x16]

  --cortar-inicio  segundos a tirar do começo do corpo (quando o corpo já tinha um gancho próprio)
  --codigo         prefixo do nome: <codigo>-gancho-A.mp4, -B, -C… (A = o 1º gancho passado). Use esse mesmo nome
                   no anúncio do Gerenciador: é por ele que o medir.py junta o resultado ao gancho.
Saída: as variantes e variantes/variantes.json (letra → gancho → arquivo), lido pelo ganchos.py e pelo medir.py.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

TAM = {"9x16": (1080, 1920), "4x5": (1080, 1350), "1x1": (1080, 1080)}


def tem_audio(arq: Path) -> bool:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", str(arq)],
                       capture_output=True, text=True)
    return bool(r.stdout.strip())


def duracao(arq: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(arq)], capture_output=True, text=True)
    return float(r.stdout.strip())


def costurar(gancho: Path, corpo: Path, saida: Path, corte: float, w: int, h: int) -> None:
    v = f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,fps=30,format=yuv420p,setsar=1"
    entradas = ["-i", str(gancho), "-ss", str(corte), "-i", str(corpo)]
    filtros = [f"[0:v]{v}[v0]", f"[1:v]{v}[v1]"]
    # trecho sem áudio ganha silêncio, para o concat funcionar
    for i, arq in enumerate((gancho, corpo)):
        if tem_audio(arq):
            filtros.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo[a{i}]")
        else:
            d = duracao(arq) - (corte if i == 1 else 0)
            filtros.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{d:.3f}[a{i}]")
    filtros.append("[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a0c]")
    filtros.append("[a0c]loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    cmd = ["ffmpeg", "-v", "error", "-y", *entradas, "-filter_complex", ";".join(filtros), "-map", "[v]", "-map", "[a]",
           "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
           "-movflags", "+faststart", str(saida)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"ffmpeg falhou em {saida.name}:\n{r.stderr[-1500:]}")


def lufs(arq: Path) -> float | None:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(arq), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True)
    m = re.findall(r"I:\s+(-?\d+\.\d) LUFS", r.stderr)
    return float(m[-1]) if m else None


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--corpo", required=True)
    ap.add_argument("--ganchos", nargs="+", required=True)
    ap.add_argument("--codigo", required=True)
    ap.add_argument("--saida", default="variantes")
    ap.add_argument("--cortar-inicio", type=float, default=0.0)
    ap.add_argument("--formato", default="9x16", choices=list(TAM))
    a = ap.parse_args()
    if len(a.ganchos) > 26:
        sys.exit("No máximo 26 ganchos (A a Z); o recomendado para teste é 3 a 5.")
    saida = Path(a.saida)
    saida.mkdir(parents=True, exist_ok=True)
    w, h = TAM[a.formato]
    mapa = []
    for i, g in enumerate(a.ganchos):
        letra = chr(65 + i)
        arq = saida / f"{a.codigo}-gancho-{letra}.mp4"
        costurar(Path(g), Path(a.corpo), arq, a.cortar_inicio, w, h)
        l = lufs(arq)
        mapa.append({"letra": letra, "gancho_id": Path(g).stem, "arquivo": str(arq), "lufs": l, "duracao_s": round(duracao(arq), 2)})
        print(f"{arq}  ({mapa[-1]['duracao_s']} s, {l} LUFS)")
    (saida / "variantes.json").write_text(json.dumps({"codigo": a.codigo, "corpo": a.corpo, "variantes": mapa}, ensure_ascii=False, indent=2) + "\n",
                                          encoding="utf-8")
    print(f"\nNo Gerenciador, dê a cada anúncio o nome do arquivo (ex.: {a.codigo}-gancho-A) para o medir.py achar o resultado.")


if __name__ == "__main__":
    main()
