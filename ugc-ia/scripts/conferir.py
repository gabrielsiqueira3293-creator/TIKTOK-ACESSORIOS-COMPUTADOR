#!/usr/bin/env python3
"""Confere as cenas geradas ANTES de editar e postar (offline, não gasta crédito).

Uso: python3 ugc-ia/scripts/conferir.py ugc-ia/planos/<id>/plano.json

Para cada cena em ugc-ia/geracoes/<id>/cena-XX.mp4 (ou cena-01-A.mp4 etc.):
  - técnica (ffprobe): vertical 9:16, pelo menos 1080x1920 (menor vira aviso: o TikTok comprime e perde nitidez),
    fps, duração >= a da cena;
  - folha de quadros para a conferência de física: começo, meio, fim e o instante de contato (contato_s),
    em ugc-ia/geracoes/<id>/conferencia/cena-XX.jpg.
Grava ugc-ia/geracoes/<id>/conferencia/conferencia.md com o resultado técnico e a lista de física para marcar
olhando as folhas. Sai com código 1 se faltar cena ou houver ERRO técnico.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

UGC = Path(__file__).resolve().parent.parent
RAIZ = UGC.parent

FISICA = [
    "O produto é igual às fotos do anúncio em todos os quadros (forma, cor, botões, tamanho perto do teclado)",
    "Mãos: 5 dedos, unhas e pele iguais em todas as cenas, braço sempre saindo pela borda de baixo",
    "Nada flutua: produto apoiado, cabo caindo com peso, sombra encostando no objeto",
    "Nada se mexe sozinho: só se move o que a mão toca",
    "Contato de verdade: o dedo toca o botão no instante em que a luz/ação acontece (quadro de contato)",
    "Nada atravessa nada (dedo no botão, barra no monitor, mão na mesa)",
    "Luz e sombra na direção certa; reflexo só onde reflete; tela sem texto legível nem logo",
    "Cenário igual à bíblia (mesa, parede, planta, caneca) e sem objeto novo aparecendo",
]


def sonda(arq: Path) -> dict:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "stream=codec_type,width,height,r_frame_rate:format=duration", "-of", "json", str(arq)],
                       capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    v = next(s for s in d["streams"] if s["codec_type"] == "video")
    n, den = v["r_frame_rate"].split("/")
    return {"w": int(v["width"]), "h": int(v["height"]), "fps": round(int(n) / int(den), 2),
            "dur": float(d["format"]["duration"]), "audio": any(s["codec_type"] == "audio" for s in d["streams"])}


def folha(arq: Path, tempos: list[tuple[str, float]], saida: Path) -> None:
    """Extrai um quadro por instante e monta lado a lado (com o rótulo de cada um)."""
    tmp = saida.parent / f"_{saida.stem}"
    tmp.mkdir(parents=True, exist_ok=True)
    quadros = []
    for i, (rotulo, t) in enumerate(tempos):
        q = tmp / f"{i:02d}.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(t, 0):.3f}", "-i", str(arq), "-frames:v", "1",
                        "-vf", f"scale=360:-2,drawtext=text='{rotulo}':x=10:y=10:fontsize=26:fontcolor=yellow:"
                        "box=1:boxcolor=black@0.6:boxborderw=6", str(q)], check=True)
        quadros.append(q)
    entradas = sum([["-i", str(q)] for q in quadros], [])
    subprocess.run(["ffmpeg", "-v", "error", "-y", *entradas, "-filter_complex",
                    "".join(f"[{i}:v]" for i in range(len(quadros))) + f"hstack=inputs={len(quadros)}",
                    str(saida)], check=True)
    for q in quadros:
        q.unlink()
    tmp.rmdir()


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    plano = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    pasta = UGC / "geracoes" / plano["id"]
    conf = pasta / "conferencia"
    conf.mkdir(parents=True, exist_ok=True)
    erros, linhas = [], []

    for c in plano["cenas"]:
        arquivos = sorted(pasta.glob(f"cena-{c['id']}.*")) + sorted(pasta.glob(f"cena-{c['id']}-?.*"))
        arquivos = [a for a in arquivos if a.suffix.lower() in (".mp4", ".mov")]
        if not arquivos:
            erros.append(f"cena {c['id']}: falta o arquivo cena-{c['id']}.mp4")
            linhas.append(f"| {c['id']} | (falta) | | | | |")
            continue
        for arq in arquivos:
            s = sonda(arq)
            notas = []
            if abs(s["w"] / s["h"] - 9 / 16) > 0.01:
                erros.append(f"{arq.name}: não é 9:16 ({s['w']}x{s['h']})")
                notas.append("ERRO formato")
            elif s["w"] < 1080:
                notas.append(f"aviso: {s['w']}x{s['h']}, faça upscale para 1080x1920")
            if s["dur"] + 0.05 < c["dur_s"]:
                notas.append(f"aviso: {s['dur']:.1f} s < {c['dur_s']} s da cena (a edição encurta)")
            if s["fps"] < 24:
                notas.append(f"aviso: {s['fps']} fps")
            tempos = [("inicio", 0.05), ("meio", s["dur"] / 2), ("fim", s["dur"] - 0.1)]
            if c.get("contato_s") is not None:
                tempos.insert(1, ("contato", min(c["contato_s"], s["dur"] - 0.1)))
                tempos.insert(2, ("contato+0,2s", min(c["contato_s"] + 0.2, s["dur"] - 0.1)))
            img = conf / f"{arq.stem}.jpg"
            folha(arq, tempos, img)
            linhas.append(f"| {arq.name} | {s['w']}x{s['h']} | {s['fps']} | {s['dur']:.1f} s | "
                          f"{'sim' if s['audio'] else 'não'} | {'; '.join(notas) or 'ok'} |")

    md = [f"# Conferência · {plano['id']}", "",
          "| Arquivo | Resolução | fps | Duração | Áudio | Situação |", "|---|---|---|---|---|---|", *linhas, ""]
    if erros:
        md += ["## ERROS", ""] + [f"- {e}" for e in erros] + [""]
    md += ["## Física e fidelidade (marque olhando cada folha em `conferencia/`)", "",
           "Achou um erro: gere a cena de novo (mesma imagem do primeiro quadro, prompt corrigido). "
           "Vídeo com erro de física ou produto diferente do anúncio não vai para o ar.", ""]
    md += [f"- [ ] {item}" for item in FISICA]
    md += ["", "Áudio gerado pela IA sai no render: o som vem do foley (videos/public/sons/foley/).", ""]
    (conf / "conferencia.md").write_text("\n".join(md), encoding="utf-8")

    print(f"{conf.relative_to(RAIZ)}/conferencia.md · {len(erros)} erro(s)")
    for e in erros:
        print("  ERRO:", e)
    sys.exit(1 if erros else 0)


if __name__ == "__main__":
    main()
