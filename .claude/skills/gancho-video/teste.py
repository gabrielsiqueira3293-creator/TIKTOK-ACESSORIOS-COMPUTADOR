#!/usr/bin/env python3
"""Teste de ponta a ponta dos scripts da gancho-video, num repositório Git temporário.

Uso: python3 gancho-video/teste.py            (nota, banco, costura, medição; precisa de ffmpeg)
     python3 gancho-video/teste.py --render   (também instala o projeto Remotion e renderiza os 7 exemplos)
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SKILL = Path(__file__).resolve().parent
S = SKILL / "scripts"
OK = 0


def roda(*cmd: str, cwd: Path, espera: int = 0) -> str:
    r = subprocess.run(list(cmd), cwd=cwd, capture_output=True, text=True, timeout=900)
    if r.returncode != espera:
        print(f"FALHOU ({r.returncode}): {' '.join(cmd)}\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
        sys.exit(1)
    return r.stdout


def ok(msg: str) -> None:
    global OK
    OK += 1
    print(f"  ok  {msg}")


def video(arq: Path, cor: str, seg: float, cwd: Path) -> None:
    roda("ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c={cor}:s=1080x1920:d={seg}", "-f", "lavfi", "-i",
         f"sine=frequency=440:duration={seg}", "-shortest", "-c:v", "libx264", "-c:a", "aac", str(arq), cwd=cwd)


def main() -> None:
    tmp = Path(tempfile.mkdtemp(prefix="gancho-teste-"))
    py = lambda script, *a, espera=0: roda(sys.executable, str(S / script), *a, cwd=tmp / "sub", espera=espera)
    try:
        (tmp / "sub").mkdir()
        roda("git", "init", "-q", cwd=tmp)
        out = py("nota.py", "--finalidade", "anuncio", "--texto", "Oi gente, hoje eu vou falar da reforma", "--texto",
                 "Esse erro custa R$ 4 mil para quem é MEI", "--json")
        r = json.loads(out)
        assert r[0]["fala"].startswith("Esse erro") and r[0]["faixa"] == "FORTE" and r[1]["eliminatorias"], r
        out = py("nota.py", "--finalidade", "anuncio", "--texto", "Você está endividado? Isso resolve", "--json")
        assert any("Meta" in e for e in json.loads(out)[0]["eliminatorias"])
        ok("nota: forte no topo, saudação e política da Meta eliminadas")

        py("ganchos.py", "sessao", "--finalidade", "outro", "--tema", "x", espera=1)
        sessao = py("ganchos.py", "sessao", "--finalidade", "anuncio", "--tema", "Preço de doce").strip()
        prop = tmp / "sub" / "p.json"
        prop.write_text(json.dumps([
            {"fala": "Doce caseiro dá pouco lucro? Mito.", "texto_tela": "Doce dá pouco lucro? MITO", "formula": "mito", "abertura": "carimbo"},
            {"fala": "Seu bolo de R$ 80 te dá R$ 6 de lucro", "texto_tela": "R$ 6 de lucro", "abertura": "zoom-numero"},
            {"fala": "Quem vende doce calcula o preço no olho?", "texto_tela": "Preço no olho?", "abertura": "pergunta-digitada"},
        ], ensure_ascii=False), encoding="utf-8")
        py("ganchos.py", "adicionar", "--sessao", sessao, "--arquivo", str(prop))
        banco = tmp / "ganchos" / "banco.jsonl"
        itens = [json.loads(l) for l in banco.read_text().splitlines()]
        assert len(itens) == 3 and itens[0]["id"] == "G0001" and itens[0]["categoria"] == "mito-verdade"
        assert (tmp / "ganchos" / "README.md").exists() and (tmp / "ganchos" / "sessoes" / f"{sessao}.md").exists()
        py("ganchos.py", "adicionar", "--sessao", sessao, "--arquivo", str(prop))
        assert len(banco.read_text().splitlines()) == 3
        ok("banco na raiz do repositório (rodando de uma subpasta), sem duplicar, com sessão e índice")

        for gid, cor in (("G0001", "red"), ("G0002", "green"), ("G0003", "blue")):
            video(tmp / "sub" / f"{gid}.mp4", cor, 3, tmp / "sub")
        video(tmp / "sub" / "corpo.mp4", "gray", 5, tmp / "sub")
        py("costurar.py", "--corpo", "corpo.mp4", "--ganchos", "G0001.mp4", "G0002.mp4", "G0003.mp4", "--codigo", "doce-v1",
           "--saida", "var")
        var = json.loads((tmp / "sub" / "var" / "variantes.json").read_text())
        assert [v["gancho_id"] for v in var["variantes"]] == ["G0001", "G0002", "G0003"]
        assert all(7.8 < v["duracao_s"] < 8.3 and -15.5 < v["lufs"] < -12.5 for v in var["variantes"]), var
        ok("costura: 3 variantes de 8 s em torno de −14 LUFS")

        (tmp / "sub" / "m.csv").write_text(
            "Nome do anúncio;Impressões;Reproduções de vídeo de 3 segundos;ThruPlays;Valor usado (BRL);Compras\n"
            "doce-v1-gancho-A;12.400;3.906;610;182,40;6\ndoce-v1-gancho-B;11.980;2.900;402;176,10;4\n"
            "doce-v1-gancho-C;12.050;1.760;190;179,00;1\n", encoding="utf-8")
        out = py("medir.py", "m.csv", "--variantes", "var/variantes.json", "--gravar")
        assert "Vencedor: A (G0001)" in out
        itens = {json.loads(l)["id"]: json.loads(l) for l in banco.read_text().splitlines()}
        assert itens["G0001"]["status"] == "vencedor" and itens["G0002"]["status"] == "perdedor"
        assert abs(itens["G0001"]["resultado"]["taxa_gancho"] - 0.315) < 0.001
        assert (tmp / "ganchos" / "testes" / "doce-v1.md").exists()
        ok("medição: vencedor com teste estatístico, gravado no banco e relatório em ganchos/testes/")

        if "--render" in sys.argv:
            proj = tmp / "projeto"
            shutil.copytree(SKILL / "assets" / "projeto", proj, ignore=shutil.ignore_patterns("node_modules", "out", "_midia"))
            roda("npm", "install", "--no-audit", "--no-fund", "--loglevel=error", cwd=proj)
            roda("npx", "tsc", "--noEmit", cwd=proj)
            roda("node", "scripts/render.mjs", str(SKILL / "exemplos" / "ganchos-exemplo.json"), "--saida", "out", cwd=proj)
            mp4 = sorted((proj / "out").glob("*.mp4"))
            assert len(mp4) == 7
            ok(f"render: {len(mp4)} aberturas de exemplo")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"\n{OK} verificações ok.")


if __name__ == "__main__":
    main()
