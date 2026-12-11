#!/usr/bin/env python3
"""Corta um trecho do vídeo para o TESTE barato na Genjutsu (mínimo 4 s, máximo 30 s), com áudio.

Uso: python3 cortar_trecho.py <video> <inicio_s> <duracao_s> <saida.mp4>
Dica: o teste deve conter a parte mais difícil (a virada de câmera, a mão na frente do objeto,
o rosto de perfil), com ~2 s antes e depois. Precisa de ffmpeg no PATH.
"""
import subprocess
import sys


def main():
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    video, ini, dur, saida = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
    if not 4 <= dur <= 30:
        sys.exit("a duração precisa ficar entre 4 e 30 s (limite da Genjutsu)")
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", str(ini), "-i", video, "-t", str(dur),
                    "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", saida, "-y"], check=True)
    d = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", saida],
                       capture_output=True, text=True, check=True).stdout.strip()
    print(f"trecho: {float(d):.2f} s -> {saida}")


if __name__ == "__main__":
    main()
