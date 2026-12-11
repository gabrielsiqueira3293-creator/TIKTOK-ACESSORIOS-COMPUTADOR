---
name: motor-criativos
description: >-
  Motor de geração de criativos estáticos de anúncio do motor de social media: lê a modelagem de uma
  referência, decide a composição, usa os PNGs do acervo (celular, notebook, calculadora, nota fiscal,
  maquininha…) e o print do produto, monta em HTML e exporta 4:5, 1:1 e 9:16 com todas as variações
  do pacote de teste (ganchos × CTAs) e nomes padronizados para subir no Gerenciador de Anúncios
  (XX-2026-11-ads-014-gancho-B-cta-1_4x5.png). Também cuida do catálogo do acervo. Use para "gera os
  criativos desse guia", "faz as variações do anúncio", "quais PNGs faltam", "adiciona PNG ao acervo".
---

# Criativos e acervo

## Acervo
- PNGs em `motor/acervo/png/<nome>.png`; catálogo com tags e a área da tela de cada aparelho em
  `motor/acervo/catalogo.json`. Depois de subir PNG novo: `python3 motor/lib/acervo.py verificar`.
- **Ícones 3D (3dicons.co, CC0):** `python3 -I motor/lib/icones3d.py listar` (182) e
  `python3 -I motor/lib/icones3d.py baixar calculator:calculadora-mesa-34 wallet --angulo dynamic --tema color`
  (ângulos dynamic/front/iso; acabamentos color/clay/gradient/premium; até 400 px; o fundo branco sai
  sozinho). Rode `acervo.py verificar` depois. Rede: 3dicons.co e o host de imagens dele liberados no ambiente.
- **Emojis 3D da Microsoft (github.com/microsoft/fluentui-emoji, MIT, 256 px, transparentes):** 84 já no
  acervo (`fe-*.png`): itens do carrinho (arroz, feijão, leite, carne, café, pão, queijo, ovo, peixe, camarão,
  mel, salsicha, biscoito, chocolate, sorvete), Imposto Seletivo (cerveja, refrigerante, vinho, destilado,
  carro, apostas), segmentos (salão, academia, oficina, clínica, pet shop, restaurante, mercadinho, obra, agro,
  transporte, aluguel, escola, escritório, loja, e-commerce) e finanças (nota fiscal, etiqueta de preço,
  moedas, dinheiro voando, gráficos, calendário, alerta, check, mito ✗). Mais um:
  `python3 -I motor/lib/icones3d.py fluent "Nome em inglês[:item]"` (clone parcial em
  `motor/cache/_clones/fluentui-emoji`; nomes em `assets/<Nome>/3D/`).
- **Fontes livres (sem crédito, uso em anúncio):** `python3 -I motor/lib/fontes_livres.py` — `iconify`
  (ícones planos SVG nas cores da marca: `ic-tabler-<nome>-verde|coral|tinta`), `undraw` (ilustrações SVG
  recoloridas com o verde: `ud-*`), `mixkit` (efeitos sonoros), `lottie` (animações para vídeo) e `animado`
  (emojis 3D animados da Microsoft). SVG entra no criativo igual ao PNG (`elementos`). Pixabay bloqueia acesso
  automático (só por API com chave na URL, que o formulário seguro não injeta).
- **Aparelho com o print real, sem PNG:** `"aparelho": "css:<estilo>"` + `"tela": <print>` — estilos
  `celular` (escuro, inclinado), `celular-claro`, `celular-reto`, `celular-deitado` (print largo), `tablet`,
  `notebook`, `monitor` (molduras desenhadas no próprio criativo; combine `celular-claro-reto` etc.).
- O que falta, em ordem de prioridade: `acervo.py listar --faltando`. Sugerir por assunto:
  `acervo.py sugerir --tags "celular,calculadora"`.
- Google Drive: o conector entrega imagem dentro da conversa (pesado); para lote, o usuário baixa a pasta
  do Drive e sobe pelo GitHub em `motor/acervo/png/`. Um PNG avulso pode vir pelo Drive.

## Gerar
1. Garanta o código base (`medicao.py novo …`, já feito na análise) e escreva a especificação
   `motor/criativos/<codigo_base>.json` (formato no topo de `motor/lib/criativos.py`):
   pilar (ensina/prova/proposta = papel/tinta/verde), kicker, ganchos A–E do guia (com `==marca-texto==`),
   corpo, CTAs 1–2, `preco` como `{preco.produto-a}` (sai de `campanha.produtos` do YAML, nunca digitado), elementos e
   aparelho do acervo e `tela` (print real da planilha). Prints reais de cada produto estão em `site/tour/*.webp`
   (sim-, msim-, prec-, cx-, ct-, guia-); recortes prontos para criativo ficam em `motor/acervo/telas/`
   (ex.: `resultado-grafico.png`, o print do resultado que o seu produto entrega).
   Sem PNG de aparelho no acervo, a tela vai numa **janela de planilha**: `"janela": "título da barra"`,
   `"janela_ratio": "2.5"` (largura ÷ altura do recorte com a barra) e `"janela_ajuste": "contain"`.
   `"preco"` aceita `{"2": "{preco.produto-a}"}` para mostrar a etiqueta só junto do CTA 2.
2. `python3 motor/lib/criativos.py motor/criativos/<codigo_base>.json`
   - bloqueia se o texto tiver `nunca_dizer` ou termo de risco da Meta do nicho (mostre o aviso; só use
     `--forcar` se o usuário decidir);
   - gera `motor/criativos/<codigo_base>/<codigo>-gancho-X-cta-Y_<formato>.png` e registra cada variação em
     `motor/resultados/codigos.csv`;
   - avisa os PNGs que faltam (o criativo sai sem eles).
3. Olhe 2–3 PNGs (Read) antes de entregar: texto cortado, contraste, zona segura do 9:16.
4. Entregue a pasta e lembre: o **nome do anúncio** no Gerenciador deve ser o código da variação (é assim
   que a medição liga o resultado à referência).

Criativo com números de empresa, telas animadas ou peça do feed vai pelas skills de produção
(`motor-ponte` → as skills de produção do seu projeto, definidas em `producao` no YAML). Photoshop entra quando houver
conector; até lá a composição é em HTML/Remotion.
