#!/usr/bin/env python3
"""Ícones 3D do 3dicons.co (licença CC0: uso comercial e em anúncio, sem crédito) para o acervo de PNGs.

Roda com `python3 -I` (só biblioteca padrão + Pillow): o que vem da internet é tratado como dado não
confiável — baixa numa pasta nova e vazia, confere que é imagem de verdade e só então grava o PNG.

Uso:
  python3 -I motor/lib/icones3d.py listar                          nomes disponíveis (lê 3dicons.co/explore; guarda em cache)
  python3 -I motor/lib/icones3d.py baixar calculator:calculadora-mesa-34 clock wallet
          [--angulo dynamic|front|iso] [--tema color|clay|gradient|premium]
  "nome:alvo" grava como motor/acervo/png/<alvo>.png (um item do catálogo); só "nome" grava 3d-<nome>.png.
  python3 -I motor/lib/icones3d.py fluent "Shopping cart:carrinho-mercado" "Receipt" ...
          emojis 3D da Microsoft (github.com/microsoft/fluentui-emoji, licença MIT, 256 px, fundo transparente),
          lidos de um clone parcial em motor/cache/_clones/fluentui-emoji; só "Nome" grava fe-<nome>.png.

Tamanho máximo servido pelo site: 400 px (bom para elemento; para destaque grande, peça versão maior).
O site manda com fundo branco: o script tira o fundo (só o branco ligado à borda) e grava PNG transparente.
Rede: precisa de 3dicons.co e bvconuycpdvgzbvbkijl.supabase.co liberados no ambiente.
"""
from __future__ import annotations

import argparse
import io
import json
import re
import ssl
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__import__("os").environ["MOTOR_RAIZ"]).resolve() if __import__("os").environ.get("MOTOR_RAIZ") else Path(__file__).resolve().parents[2]
MOTOR = RAIZ / "motor"
PNG = MOTOR / "acervo" / "png"
CAT = MOTOR / "acervo" / "catalogo.json"
CACHE = MOTOR / "cache" / "3dicons.json"
BAIXADOS = MOTOR / "cache" / "_baixados"
SITE = "https://3dicons.co/explore"
IMG = "https://bvconuycpdvgzbvbkijl.supabase.co/storage/v1/object/public/sizes/{slug}/{angulo}/400/{tema}.webp"

# nome do ícone → descrição e tags em português (para a busca do motor-criativos)
PT = {
    "calculator": ("calculadora 3D", "calculadora,conta,imposto,simulação"),
    "calendar": ("calendário 3D", "calendário,prazo,data,2027"), "calender": ("calendário 3D (variação)", "calendário,prazo,data"),
    "clock": ("relógio 3D", "relógio,prazo,tempo,urgência"), "mobile": ("celular 3D", "celular,app,whatsapp,instagram"),
    "computer": ("computador 3D", "computador,planilha,notebook,sistema"), "notebook": ("caderno 3D", "caderno,guia,anotação,estudo"),
    "credit-card": ("cartão de crédito 3D", "cartão,pagamento,maquininha,split payment"),
    "file-text": ("documento 3D", "documento,nota fiscal,papel,guia"), "file": ("arquivo 3D", "arquivo,documento,papel"),
    "folder": ("pasta 3D", "pasta,documentos,arquivo,contador"), "money": ("dinheiro 3D", "dinheiro,caixa,lucro,preço"),
    "money-bag": ("saco de dinheiro 3D", "dinheiro,caixa,lucro"), "dollar": ("cifrão 3D", "dinheiro,preço,custo"),
    "3d-coin": ("moeda 3D", "moeda,dinheiro,preço,crédito"), "wallet": ("carteira 3D", "carteira,dinheiro,caixa,pagamento"),
    "chart": ("gráfico 3D", "gráfico,resultado,antes e depois,números"), "tick": ("check 3D", "check,certo,verdade,ok,verde"),
    "shield": ("escudo 3D", "segurança,garantia,proteção"), "lock": ("cadeado 3D", "segurança,privacidade,dados"),
    "bell": ("sino 3D", "alerta,aviso,notificação,novidade"), "megaphone": ("megafone 3D", "notícia,anúncio,saiu,novidade"),
    "zoom": ("lupa 3D", "lupa,análise,detalhe,conferir"), "target": ("alvo 3D", "alvo,meta,objetivo"),
    "rocket": ("foguete 3D", "crescimento,escala,rápido"), "gift-box": ("presente 3D", "bônus,presente,grátis"),
    "bag": ("sacola 3D", "compras,mercado,consumo,carrinho"), "bulb": ("lâmpada 3D", "ideia,dica,clareza"),
    "pencil": ("lápis 3D", "preencher,editar,planilha"), "setting": ("engrenagem 3D", "ajuste,configuração,sistema"),
    "tools": ("ferramentas 3D", "ferramenta,planilha,solução"), "star": ("estrela 3D", "destaque,avaliação"),
    "trophy": ("troféu 3D", "vencedor,ranking,resultado"), "fire": ("fogo 3D", "viral,em alta,quente"),
    "flag": ("bandeira 3D", "marco,meta,começo"), "thumb-up": ("joinha 3D", "aprovado,ok,positivo"),
    "key": ("chave 3D", "chave,acesso,segredo"), "mail": ("e-mail 3D", "e-mail,mensagem,entrega"),
    "chat-bubble": ("balão de conversa 3D", "comentário,direct,mensagem,dúvida"), "thumb-down": ("negativo 3D", "erro,mito,não"),
}


def agora() -> str:
    return datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M")


def baixar_bytes(url: str, limite: int = 3_000_000) -> bytes:
    ctx = ssl.create_default_context(cafile=__import__("os").environ["MOTOR_CA_BUNDLE"]) if __import__("os").environ.get("MOTOR_CA_BUNDLE") else None
    req = urllib.request.Request(url, headers={"User-Agent": "motor-acervo/1.0"})
    with urllib.request.urlopen(req, timeout=30, context=ctx) as r:
        dados = r.read(limite + 1)
    if len(dados) > limite:
        raise ValueError(f"arquivo grande demais: {url}")
    return dados


def slugs(forcar: bool = False) -> dict:
    if CACHE.exists() and not forcar:
        return json.loads(CACHE.read_text(encoding="utf-8"))["slugs"]
    html = baixar_bytes(SITE, 5_000_000).decode("utf-8", "ignore")
    achados = sorted(set(re.findall(r"public/sizes/([0-9a-f]{6}-[a-z0-9-]+)/", html)))
    mapa = {s.split("-", 1)[1]: s for s in achados}
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps({"lido_em": agora(), "fonte": SITE, "licenca": "CC0", "slugs": mapa}, ensure_ascii=False, indent=1),
                     encoding="utf-8")
    return mapa


def registrar(alvo: str, nome: str, slug: str, angulo: str, tema: str, url: str, tamanho: tuple) -> None:
    cat = json.loads(CAT.read_text(encoding="utf-8")) if CAT.exists() else {"itens": []}
    desc, tags = PT.get(nome, (f"{nome} 3D", nome.replace("-", " ")))
    fonte = {"site": "3dicons.co", "nome": nome, "slug": slug, "angulo": angulo, "tema": tema, "url": url,
             "licenca": "CC0 (uso comercial, sem crédito)", "baixado_em": agora()}
    item = next((i for i in cat["itens"] if i["nome"] == alvo), None)
    if item:
        item.update({"status": "ok", "fonte": fonte, "tamanho": f"{tamanho[0]}x{tamanho[1]}",
                     "tags": sorted(set(item.get("tags", [])) | {t.strip() for t in tags.split(",")})})
    else:
        cat["itens"].append({"nome": alvo, "prioridade": 60, "descricao": desc, "angulo": angulo, "estilo": "ícone 3D",
                             "tags": [t.strip() for t in tags.split(",")], "tamanho": f"{tamanho[0]}x{tamanho[1]}",
                             "status": "ok", "fonte": fonte})
    CAT.write_text(json.dumps(cat, ensure_ascii=False, indent=1), encoding="utf-8")


def tirar_fundo_branco(img, limiar: int = 232, tolerancia: int = 14):
    """Fundo branco → transparente. Só some o branco LIGADO À BORDA (os brancos de dentro do objeto ficam) e a
    faixa de 2 px da borda do objeto recebe 'cor para alfa', para o contorno ficar limpo em fundo escuro."""
    import numpy as np
    from collections import deque
    from PIL import Image

    rgb = np.asarray(img.convert("RGB")).astype(np.float32)
    h, w, _ = rgb.shape
    mn, mx = rgb.min(axis=2), rgb.max(axis=2)
    candidato = (mn >= limiar) & ((mx - mn) <= tolerancia)
    fundo = np.zeros((h, w), bool)
    fila = deque([(y, x) for x in range(w) for y in (0, h - 1)] + [(y, x) for y in range(h) for x in (0, w - 1)])
    while fila:
        y, x = fila.popleft()
        if fundo[y, x] or not candidato[y, x]:
            continue
        fundo[y, x] = True
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and not fundo[ny, nx] and candidato[ny, nx]:
                fila.append((ny, nx))
    faixa = fundo.copy()
    for _ in range(2):  # dilata 2 px: a borda antisserrilhada do objeto
        d = faixa.copy()
        d[1:, :] |= faixa[:-1, :]; d[:-1, :] |= faixa[1:, :]; d[:, 1:] |= faixa[:, :-1]; d[:, :-1] |= faixa[:, 1:]
        faixa = d
    alfa = np.ones((h, w), np.float32)
    a = np.clip((255.0 - rgb).max(axis=2) / 255.0, 0, 1)          # cor para alfa sobre branco
    alfa[faixa] = a[faixa]
    alfa[fundo & (a < 0.06)] = 0.0
    seguro = np.maximum(alfa, 1e-3)[..., None]
    cor = np.where(faixa[..., None], np.clip((rgb - (1 - seguro) * 255.0) / seguro, 0, 255), rgb)
    rgba = np.dstack([cor, alfa * 255.0]).round().astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


def baixar(pedidos: list[str], angulo: str, tema: str) -> list[dict]:
    from PIL import Image  # só aqui: decodifica a imagem baixada para conferir que é imagem mesmo

    mapa = slugs()
    pasta = BAIXADOS / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    pasta.mkdir(parents=True, exist_ok=False)  # pasta nova e vazia para o que veio da internet
    PNG.mkdir(parents=True, exist_ok=True)
    saida = []
    for pedido in pedidos:
        nome, _, alvo = pedido.partition(":")
        alvo = alvo or f"3d-{nome}"
        if nome not in mapa:
            saida.append({"nome": nome, "erro": "não existe no 3dicons (rode listar)"})
            continue
        url = IMG.format(slug=mapa[nome], angulo=angulo, tema=tema)
        try:
            bruto = baixar_bytes(url)
            (pasta / f"{nome}.webp").write_bytes(bruto)
            img = Image.open(io.BytesIO(bruto))
            img.verify()
            img = Image.open(io.BytesIO(bruto)).convert("RGBA")
            if img.getextrema()[3][0] == 255:  # sem transparência: o site manda com fundo branco
                # acabamento "clay" é branco: só o branco puro do fundo sai, senão o objeto some junto
                img = tirar_fundo_branco(img, 251, 3) if tema == "clay" else tirar_fundo_branco(img)
            if max(img.size) > 4000:
                raise ValueError("dimensão fora do esperado")
            img.save(PNG / f"{alvo}.png", optimize=True)
            registrar(alvo, nome, mapa[nome], angulo, tema, url, img.size)
            saida.append({"nome": nome, "arquivo": f"motor/acervo/png/{alvo}.png", "tamanho": img.size})
        except Exception as e:  # noqa: BLE001
            saida.append({"nome": nome, "erro": str(e)[:120]})
        time.sleep(0.3)
    return saida


# ------------------------------------------------------------------ Fluent Emoji 3D (Microsoft, MIT)
FLUENT = MOTOR / "cache" / "_clones" / "fluentui-emoji"
PT_FLUENT = {
    "Shopping cart": "carrinho de mercado,compras,mercado,cesta", "Credit card": "cartão,pagamento,maquininha,split payment",
    "Receipt": "nota fiscal,cupom,recibo,compra", "Label": "etiqueta,preço,oferta", "Coin": "moeda,dinheiro,crédito",
    "Dollar banknote": "dinheiro,nota,pagamento", "Money with wings": "dinheiro saindo,imposto,custo,gasto",
    "Money bag": "dinheiro,lucro,caixa", "Bank": "banco,financeiro,governo", "Chart increasing": "gráfico subindo,aumento,mais imposto",
    "Chart decreasing": "gráfico caindo,queda,redução", "Bar chart": "gráfico,comparação,antes e depois", "Abacus": "conta,cálculo,simulação",
    "Clipboard": "checklist,lista,prancheta", "Memo": "anotação,documento,preencher", "Card index dividers": "arquivo,organização,contador",
    "Pushpin": "fixado,destaque,importante", "Warning": "atenção,alerta,cuidado", "Check mark button": "check,verdade,certo,ok",
    "Cross mark": "mito,errado,não", "Spiral calendar": "calendário,prazo,data", "Alarm clock": "despertador,prazo,urgência",
    "Hourglass not done": "ampulheta,tempo,prazo", "Megaphone": "notícia,saiu,anúncio", "Light bulb": "ideia,dica",
    "Magnifying glass tilted left": "lupa,análise,conferir", "Bell": "alerta,notificação", "Handshake": "acordo,parceria,contador e cliente",
    "Thumbs up": "aprovado,joinha,positivo", "Index pointing up": "atenção,dica,importante", "Backhand index pointing right": "mão apontando,clique,olha",
    "Writing hand": "escrever,preencher,assinar", "Party popper": "comemoração,resultado", "Fire": "viral,em alta", "Rocket": "crescimento,escala",
    "Gem stone": "valor,premium", "Laptop": "notebook,computador,planilha", "Mobile phone": "celular,app,instagram,whatsapp",
    "Briefcase": "empresa,negócio,escritório", "Office building": "empresa,escritório,lucro real", "Department store": "loja,varejo,comércio",
    "Convenience store": "mercadinho,loja,comércio", "Shopping bags": "compras,varejo,consumidor", "Package": "e-commerce,entrega,mercadoria",
    "Barber pole": "salão,barbearia,serviço", "Scissors": "salão,corte,cabeleireiro", "Person lifting weights": "academia,personal,serviço",
    "Wrench": "oficina,mecânico,serviço", "Hammer and wrench": "manutenção,ferramenta,serviço", "Automobile": "carro,oficina,imposto seletivo",
    "Hospital": "clínica,saúde,médico", "Stethoscope": "médico,saúde,clínica", "Pill": "farmácia,remédio,saúde", "Dog face": "pet shop,cachorro",
    "Paw prints": "pet shop,veterinário", "Fork and knife with plate": "restaurante,bar,alimentação", "Building construction": "construção civil,obra",
    "Tractor": "agro,produtor rural", "Delivery truck": "transporte,frete,logística", "House": "aluguel,imóvel,casa", "School": "escola,educação",
    "Graduation cap": "curso,educação,estudo", "Cooked rice": "arroz,cesta básica,imposto zero", "Beans": "feijão,cesta básica,imposto zero",
    "Glass of milk": "leite,cesta básica", "Cut of meat": "carne,cesta básica", "Hot beverage": "café,cesta básica", "Bread": "pão,cesta básica",
    "Cheese wedge": "queijo,cesta básica", "Egg": "ovo,cesta básica", "Fish": "peixe,salmão,atum", "Shrimp": "camarão,redução de 60%",
    "Honey pot": "mel,redução de 60%", "Hot dog": "salsicha,alíquota cheia", "Bacon": "presunto,bacon,alíquota cheia",
    "Cookie": "biscoito,alíquota cheia", "Chocolate bar": "chocolate,alíquota cheia", "Ice cream": "sorvete,alíquota cheia",
    "Lobster": "lagosta,alíquota cheia", "Beer mug": "cerveja,imposto seletivo,bar", "Cup with straw": "refrigerante,imposto seletivo",
    "Wine glass": "vinho,imposto seletivo", "Tumbler glass": "destilado,whisky,imposto seletivo", "Slot machine": "apostas,bets,imposto seletivo",
}


def fluent(pedidos: list[str]) -> list[dict]:
    import subprocess
    from PIL import Image

    if not (FLUENT / ".git").exists():
        raise SystemExit("Clone parcial ausente: GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 --filter=blob:none --no-checkout "
                         "https://github.com/microsoft/fluentui-emoji " + str(FLUENT))
    arvore = subprocess.run(["git", "-C", str(FLUENT), "ls-tree", "-r", "--name-only", "HEAD"], capture_output=True, text=True,
                            check=True).stdout.splitlines()
    pasta = BAIXADOS / ("fluent-" + datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
    pasta.mkdir(parents=True, exist_ok=False)
    PNG.mkdir(parents=True, exist_ok=True)
    saida = []
    for pedido in pedidos:
        nome, _, alvo = pedido.partition(":")
        alvo = alvo or "fe-" + re.sub(r"[^a-z0-9]+", "-", nome.lower()).strip("-")
        caminhos = [c for c in arvore if re.match(rf"assets/{re.escape(nome)}/(Default/)?3D/[^/]+\.png$", c, re.I)]
        if not caminhos:
            saida.append({"nome": nome, "erro": "não existe em 3D no fluentui-emoji"})
            continue
        bruto = subprocess.run(["git", "-C", str(FLUENT), "show", f"HEAD:{caminhos[0]}"], capture_output=True, check=True).stdout
        if len(bruto) > 3_000_000:
            saida.append({"nome": nome, "erro": "arquivo grande demais"})
            continue
        (pasta / Path(caminhos[0]).name).write_bytes(bruto)
        try:
            img = Image.open(io.BytesIO(bruto)); img.verify()
            img = Image.open(io.BytesIO(bruto)).convert("RGBA")
            img.save(PNG / f"{alvo}.png", optimize=True)
        except Exception as e:  # noqa: BLE001
            saida.append({"nome": nome, "erro": str(e)[:120]})
            continue
        cat = json.loads(CAT.read_text(encoding="utf-8")) if CAT.exists() else {"itens": []}
        tags = [t.strip() for t in PT_FLUENT.get(nome, nome.lower()).split(",")]
        fonte = {"site": "github.com/microsoft/fluentui-emoji", "nome": nome, "arquivo": caminhos[0],
                 "licenca": "MIT (Microsoft) — uso comercial liberado", "baixado_em": agora()}
        item = next((i for i in cat["itens"] if i["nome"] == alvo), None)
        if item:
            item.update({"status": "ok", "fonte": fonte, "tamanho": f"{img.size[0]}x{img.size[1]}",
                         "tags": sorted(set(item.get("tags", [])) | set(tags))})
        else:
            cat["itens"].append({"nome": alvo, "prioridade": 70, "descricao": f"{nome} (emoji 3D)", "estilo": "emoji 3D",
                                 "tags": tags, "tamanho": f"{img.size[0]}x{img.size[1]}", "status": "ok", "fonte": fonte})
        CAT.write_text(json.dumps(cat, ensure_ascii=False, indent=1), encoding="utf-8")
        saida.append({"nome": nome, "arquivo": f"motor/acervo/png/{alvo}.png", "tamanho": img.size})
    return saida


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["listar", "baixar", "fluent"])
    ap.add_argument("nomes", nargs="*")
    ap.add_argument("--angulo", default="dynamic", choices=["dynamic", "front", "iso"])
    ap.add_argument("--tema", default="color", choices=["color", "clay", "gradient", "premium"])
    ap.add_argument("--atualizar", action="store_true", help="relê a lista do site")
    a = ap.parse_args()
    if a.cmd == "listar":
        m = slugs(a.atualizar)
        print(json.dumps({"total": len(m), "nomes": sorted(m)}, ensure_ascii=False))
    elif a.cmd == "fluent":
        print(json.dumps(fluent(a.nomes or list(PT_FLUENT)), ensure_ascii=False, indent=1))
    else:
        print(json.dumps(baixar(a.nomes, a.angulo, a.tema), ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
