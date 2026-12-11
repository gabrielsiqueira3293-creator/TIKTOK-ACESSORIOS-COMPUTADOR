#!/usr/bin/env python3
"""Prepara a entrega: MP4 final (H.264, yuv420p, faststart) com o áudio certo.

Uso: python3 finalizar.py <gerado.mp4> <original.mp4> <saida.mp4> [manter|original]
  manter   = usa o áudio que veio no vídeo gerado (quando o comparar.py disse "em sincronia")
  original = troca pelo áudio do vídeo original (gerado sem áudio ou fora de sincronia) — padrão
Precisa de ffmpeg/ffprobe no PATH.
"""
import subprocess
import sys


def tem_audio(v):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                          "-of", "csv=p=0", v], capture_output=True, text=True).stdout.strip()
    return bool(out)


def main():
    if len(sys.argv) not in (4, 5):
        sys.exit(__doc__)
    gerado, original, saida = sys.argv[1:4]
    modo = sys.argv[4] if len(sys.argv) == 5 else "original"
    base = ["ffmpeg", "-hide_banner", "-loglevel", "error"]
    if modo == "manter" and tem_audio(gerado):
        cmd = base + ["-i", gerado, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", saida, "-y"]
    else:
        if modo == "manter":
            print("o gerado não tem áudio: usando o áudio do original")
        cmd = base + ["-i", gerado, "-i", original, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
                      "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", saida, "-y"]
    subprocess.run(cmd, check=True)
    info = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                           "format=duration:stream=codec_type,width,height,r_frame_rate", "-of", "compact", saida],
                          capture_output=True, text=True).stdout
    print(info.strip())
    print(f"pronto: {saida}")


if __name__ == "__main__":
    main()
