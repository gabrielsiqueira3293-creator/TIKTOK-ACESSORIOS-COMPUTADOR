#!/usr/bin/env python3
"""Coletor de elementos livres para criativos e vídeos (rode com `python3 -I`: só biblioteca padrão + Pillow).
Tudo o que vem da internet cai numa pasta nova e vazia, é conferido (imagem, áudio, SVG, JSON) e só então
entra no acervo, com fonte e licença anotadas no catálogo.

Fontes e licenças (todas permitem uso comercial e em anúncio sem crédito):
  iconify   api.iconify.design — ícones planos SVG (tabler MIT, lucide ISC, ph MIT, mdi Apache-2.0; NÃO usar CC-BY)
  undraw    undraw.co — ilustrações SVG (licença unDraw), recoloridas com a cor da marca
  mixkit    mixkit.co — efeitos sonoros (Mixkit Sound Effects Free License)
  lottie    lottiefiles.com — animações Lottie grátis (Lottie Simple License) para o Remotion (@remotion/lottie)
  animado   github.com/microsoft/fluentui-emoji-animated — emojis 3D animados (MIT), convertidos para WebP animado

Uso:
  python3 -I motor/lib/fontes_livres.py iconify buscar seta [--sets tabler,lucide,ph]
  python3 -I motor/lib/fontes_livres.py iconify baixar tabler:arrow-right lucide:check [--cor #10B981]
  python3 -I motor/lib/fontes_livres.py undraw dinheiro-termo-em-ingles [--max 4] [--cor #10B981]
  python3 -I motor/lib/fontes_livres.py mixkit whoosh [--max 6]          (categoria do mixkit.co/free-sound-effects/<categoria>/)
  python3 -I motor/lib/fontes_livres.py lottie money [--max 4]           (busca do lottiefiles.com/free-animations/<termo>)
  python3 -I motor/lib/fontes_livres.py animado "Rocket" "Fire" ...      (nomes em inglês do fluentui-emoji-animated)
Depois: `python3 motor/lib/acervo.py verificar` e `python3 motor/lib/midiateca.py verificar`.
"""
from __future__ import annotations

import argparse
import io
import json
import re
import ssl
import sys
import time
import urllib.parse
import urllib.request
import zipfile
from datetime import datetime
from pathlib import Path

RAIZ = Path(__import__("os").environ["MOTOR_RAIZ"]).resolve() if __import__("os").environ.get("MOTOR_RAIZ") else Path(__file__).resolve().parents[2]
MOTOR = RAIZ / "motor"
ACERVO = MOTOR / "acervo"
SVG, PNG, ANIM, SFX = ACERVO / "svg", ACERVO / "png", ACERVO / "animados", ACERVO / "sons" / "sfx"
CAT_PNG, CAT_SONS = ACERVO / "catalogo.json", ACERVO / "sons" / "catalogo.json"
BAIXADOS = MOTOR / "cache" / "_baixados"
CORES = {"#10b981": "verde", "#e5484d": "coral", "#0b1f3a": "tinta", "#f5b301": "amarelo", "#ffffff": "branco", "#047857": "verde-esc"}
SETS_LIVRES = {"tabler": "MIT", "lucide": "ISC", "ph": "MIT", "mdi": "Apache-2.0", "fluent-emoji-flat": "MIT"}
UNDRAW_COR = "#6c63ff"


def hoje() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def pegar(url: str, limite: int = 12_000_000) -> bytes:
    ctx = ssl.create_default_context(cafile=__import__("os").environ["MOTOR_CA_BUNDLE"]) if __import__("os").environ.get("MOTOR_CA_BUNDLE") else None
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (motor-acervo)"})
    with urllib.request.urlopen(req, timeout=60, context=ctx) as r:
        dados = r.read(limite + 1)
    if len(dados) > limite:
        raise ValueError(f"arquivo grande demais: {url}")
    return dados


def pasta_nova(fonte: str) -> Path:
    p = BAIXADOS / f"{fonte}-{datetime.now():%Y%m%d-%H%M%S-%f}"
    p.mkdir(parents=True, exist_ok=False)
    return p


def slug(t: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:60]


def svg_seguro(texto: str) -> bool:
    t = texto.lower()
    return "<svg" in t and "<script" not in t and "onload=" not in t and "javascript:" not in t and "<foreignobject" not in t


def catalogar_png(nome: str, descricao: str, tags: list[str], fonte: dict, arquivo_rel: str, tamanho: str = "") -> None:
    cat = json.loads(CAT_PNG.read_text(encoding="utf-8")) if CAT_PNG.exists() else {"itens": []}
    item = next((i for i in cat["itens"] if i["nome"] == nome), None)
    novo = {"nome": nome, "prioridade": 75, "descricao": descricao, "tags": tags, "status": "ok", "fonte": fonte,
            "arquivo": arquivo_rel, **({"tamanho": tamanho} if tamanho else {})}
    if item:
        item.update(novo)
    else:
        cat["itens"].append(novo)
    CAT_PNG.write_text(json.dumps(cat, ensure_ascii=False, indent=1), encoding="utf-8")


def catalogar_som(iid: str, tipo: str, arquivo_rel: str, uso: list[str], direitos: str, origem: str, extra: dict | None = None) -> None:
    cat = json.loads(CAT_SONS.read_text(encoding="utf-8")) if CAT_SONS.exists() else {}
    cat[iid] = {**cat.get(iid, {}), "id": iid, "tipo": tipo, "arquivo": arquivo_rel, "uso": uso, "direitos": direitos,
                "origem": origem, "status": "disponível", "criado_em": hoje()[:10], **(extra or {})}
    CAT_SONS.write_text(json.dumps(dict(sorted(cat.items())), ensure_ascii=False, indent=1), encoding="utf-8")


# ------------------------------------------------------------------ Iconify
def iconify_buscar(termo: str, sets: list[str]) -> list[str]:
    q = urllib.parse.urlencode({"query": termo, "limit": 64, "prefixes": ",".join(sets)})
    return json.loads(pegar(f"https://api.iconify.design/search?{q}"))["icons"]


def iconify_baixar(nomes: list[str], cor: str) -> list[dict]:
    SVG.mkdir(parents=True, exist_ok=True)
    tmp, saida = pasta_nova("iconify"), []
    for n in nomes:
        prefixo, _, nome = n.partition(":")
        if prefixo not in SETS_LIVRES:
            saida.append({"nome": n, "erro": f"coleção {prefixo} fora das livres sem crédito ({', '.join(SETS_LIVRES)})"})
            continue
        url = f"https://api.iconify.design/{prefixo}/{nome}.svg?" + urllib.parse.urlencode({"color": cor, "height": 512})
        texto = pegar(url).decode("utf-8", "ignore")
        (tmp / f"{prefixo}-{nome}.svg").write_text(texto, encoding="utf-8")
        if not svg_seguro(texto):
            saida.append({"nome": n, "erro": "SVG recusado"})
            continue
        alvo = f"ic-{prefixo}-{slug(nome)}-{CORES.get(cor.lower(), slug(cor))}"  # a cor faz parte do nome
        (SVG / f"{alvo}.svg").write_text(texto, encoding="utf-8")
        catalogar_png(alvo, f"ícone {nome} ({prefixo})", [nome.replace("-", " "), "ícone"],
                      {"site": "api.iconify.design", "colecao": prefixo, "nome": nome, "cor": cor,
                       "licenca": f"{SETS_LIVRES[prefixo]} — uso comercial sem crédito", "baixado_em": hoje()},
                      f"motor/acervo/svg/{alvo}.svg")
        saida.append({"nome": n, "arquivo": f"motor/acervo/svg/{alvo}.svg"})
    return saida


# ------------------------------------------------------------------ unDraw
def undraw(termo: str, maximo: int, cor: str) -> list[dict]:
    SVG.mkdir(parents=True, exist_ok=True)
    html = pegar(f"https://undraw.co/search/{urllib.parse.quote(termo)}", 3_000_000).decode("utf-8", "ignore")
    nomes = list(dict.fromkeys(re.findall(r"cdn\.undraw\.co/illustration/([a-z0-9_-]+)\.svg", html)))[:maximo]
    tmp, saida = pasta_nova("undraw"), []
    for n in nomes:
        texto = pegar(f"https://cdn.undraw.co/illustration/{n}.svg").decode("utf-8", "ignore")
        (tmp / f"{n}.svg").write_text(texto, encoding="utf-8")
        if not svg_seguro(texto):
            saida.append({"nome": n, "erro": "SVG recusado"})
            continue
        texto = re.sub(UNDRAW_COR, cor, texto, flags=re.I)  # cor principal da ilustração → cor da marca
        alvo = f"ud-{slug(n.rsplit('_', 1)[0])}"
        (SVG / f"{alvo}.svg").write_text(texto, encoding="utf-8")
        catalogar_png(alvo, f"ilustração {n.rsplit('_', 1)[0].replace('-', ' ')} (unDraw)", [termo, "ilustração"] +
                      n.rsplit("_", 1)[0].split("-"), {"site": "undraw.co", "nome": n, "cor": cor,
                                                        "licenca": "unDraw License — uso comercial sem crédito", "baixado_em": hoje()},
                      f"motor/acervo/svg/{alvo}.svg")
        saida.append({"nome": n, "arquivo": f"motor/acervo/svg/{alvo}.svg"})
        time.sleep(0.3)
    return saida


# ------------------------------------------------------------------ Mixkit
def mixkit(categoria: str, maximo: int) -> list[dict]:
    import subprocess
    SFX.mkdir(parents=True, exist_ok=True)
    html = pegar(f"https://mixkit.co/free-sound-effects/{urllib.parse.quote(categoria)}/", 3_000_000).decode("utf-8", "ignore")
    ids = list(dict.fromkeys(re.findall(r"active_storage/sfx/(\d+)/\1-preview\.mp3", html)))[:maximo]
    tmp, saida = pasta_nova("mixkit"), []
    for i in ids:
        dados = pegar(f"https://assets.mixkit.co/active_storage/sfx/{i}/{i}-preview.mp3", 6_000_000)
        bruto = tmp / f"{i}.mp3"
        bruto.write_bytes(dados)
        dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(bruto)],
                             capture_output=True, text=True).stdout.strip()
        if not dur:
            saida.append({"id": i, "erro": "não é áudio"})
            continue
        alvo = f"mixkit-{slug(categoria)}-{i}"
        (SFX / f"{alvo}.mp3").write_bytes(dados)
        catalogar_som(alvo, "sfx", f"motor/acervo/sons/sfx/{alvo}.mp3", [categoria],
                      "Mixkit Sound Effects Free License — uso comercial sem crédito", "mixkit.co",
                      {"duracao_s": round(float(dur), 2), "fonte_url": f"https://mixkit.co/free-sound-effects/{categoria}/"})
        saida.append({"id": i, "arquivo": f"motor/acervo/sons/sfx/{alvo}.mp3", "duracao_s": round(float(dur), 2)})
        time.sleep(0.3)
    return saida


# ------------------------------------------------------------------ LottieFiles
def lottie(termo: str, maximo: int) -> list[dict]:
    ANIM.mkdir(parents=True, exist_ok=True)
    html = pegar(f"https://lottiefiles.com/free-animations/{urllib.parse.quote(termo)}", 4_000_000).decode("utf-8", "ignore")
    urls = list(dict.fromkeys(re.findall(r"https://assets-v2\.lottiefiles\.com/a/[0-9a-f-]+/\w+\.lottie", html)))[:maximo]
    tmp, saida = pasta_nova("lottie"), []
    for u in urls:
        dados = pegar(u, 8_000_000)
        (tmp / u.rsplit("/", 1)[-1]).write_bytes(dados)
        try:  # .lottie é um zip: lê só o JSON da animação na memória (nada é extraído para o disco)
            with zipfile.ZipFile(io.BytesIO(dados)) as z:
                membro = next(n for n in z.namelist() if n.startswith("animations/") and n.endswith(".json"))
                info = z.getinfo(membro)
                if info.file_size > 15_000_000:
                    raise ValueError("JSON grande demais")
                anim = json.loads(z.read(membro))
            if not {"v", "layers"} <= set(anim):
                raise ValueError("não é Lottie")
        except Exception as e:  # noqa: BLE001
            saida.append({"url": u, "erro": str(e)[:80]})
            continue
        alvo = f"lottie-{slug(termo)}-{u.rsplit('/', 1)[-1].split('.')[0].lower()}"
        (ANIM / f"{alvo}.json").write_text(json.dumps(anim, separators=(",", ":")), encoding="utf-8")
        dur = round((anim.get("op", 0) - anim.get("ip", 0)) / max(anim.get("fr", 30), 1), 2)
        catalogar_som(alvo, "lottie", f"motor/acervo/animados/{alvo}.json", [termo],
                      "Lottie Simple License (LottieFiles, animação grátis) — uso comercial sem crédito", "lottiefiles.com",
                      {"duracao_s": dur, "tamanho": f"{anim.get('w')}x{anim.get('h')}", "fonte_url": u})
        saida.append({"url": u, "arquivo": f"motor/acervo/animados/{alvo}.json", "duracao_s": dur})
        time.sleep(0.3)
    return saida


# ------------------------------------------------------------------ Fluent animado (Microsoft, MIT)
def animado(nomes: list[str]) -> list[dict]:
    from PIL import Image, ImageSequence
    ANIM.mkdir(parents=True, exist_ok=True)
    tmp, saida = pasta_nova("fluent-animado"), []
    arvore = []
    clone = MOTOR / "cache" / "_clones" / "fluentui-emoji-animated"
    if (clone / ".git").exists():  # o clone parcial dá o caminho exato (emojis com tom de pele ficam em Default/)
        import subprocess
        arvore = subprocess.run(["git", "-C", str(clone), "ls-tree", "-r", "--name-only", "HEAD"], capture_output=True,
                                text=True).stdout.splitlines()
    for nome in nomes:
        achado = next((c for c in arvore if re.match(rf"assets/{re.escape(nome)}/(Default/)?animated/[^/]+\.png$", c, re.I)), None)
        caminho = achado or f"assets/{nome}/animated/{nome.lower().replace(' ', '_')}_animated.png"
        arq = caminho.rsplit("/", 1)[-1]
        url = ("https://media.githubusercontent.com/media/microsoft/fluentui-emoji-animated/main/"
               + "/".join(urllib.parse.quote(x) for x in caminho.split("/")))
        try:
            dados = pegar(url, 15_000_000)
            (tmp / arq).write_bytes(dados)
            img = Image.open(io.BytesIO(dados))
            quadros, duracoes = [], []
            for q in ImageSequence.Iterator(img):
                quadros.append(q.convert("RGBA").resize((256, 256)))
                duracoes.append(q.info.get("duration", 33))
            if len(quadros) < 2:
                raise ValueError("não é animado")
            alvo = "fea-" + slug(nome)
            quadros[0].save(ANIM / f"{alvo}.webp", save_all=True, append_images=quadros[1:], duration=duracoes, loop=0,
                            quality=80, method=4)
        except Exception as e:  # noqa: BLE001
            saida.append({"nome": nome, "erro": str(e)[:100]})
            continue
        catalogar_som(alvo, "animado", f"motor/acervo/animados/{alvo}.webp", [nome.lower()],
                      "MIT (Microsoft fluentui-emoji-animated) — uso comercial", "github.com/microsoft/fluentui-emoji-animated",
                      {"duracao_s": round(sum(duracoes) / 1000, 2), "quadros": len(quadros), "tamanho": "256x256"})
        saida.append({"nome": nome, "arquivo": f"motor/acervo/animados/{alvo}.webp", "quadros": len(quadros)})
    return saida


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("fonte", choices=["iconify", "undraw", "mixkit", "lottie", "animado"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--sets", default="tabler,lucide,ph")
    ap.add_argument("--cor", default="#10B981")
    ap.add_argument("--max", type=int, default=4)
    a = ap.parse_args()
    if a.fonte == "iconify":
        if a.args and a.args[0] == "buscar":
            r = iconify_buscar(" ".join(a.args[1:]), [s for s in a.sets.split(",") if s in SETS_LIVRES])
        else:
            r = iconify_baixar(a.args[1:] if a.args and a.args[0] == "baixar" else a.args, a.cor)
    elif a.fonte == "undraw":
        r = undraw(" ".join(a.args), a.max, a.cor)
    elif a.fonte == "mixkit":
        r = mixkit(a.args[0], a.max)
    elif a.fonte == "lottie":
        r = lottie(" ".join(a.args), a.max)
    else:
        r = animado(a.args)
    print(json.dumps(r, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
