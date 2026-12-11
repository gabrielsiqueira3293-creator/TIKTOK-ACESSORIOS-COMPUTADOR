# Plano de geração · UGC-barra-de-luz-F1

## ERROS (resolver antes de gastar crédito)

- faltam as fotos reais do produto (fotos: na ficha): sem elas a IA inventa o produto

## Avisos

- a ficha do produto ainda tem campos CONFERIR: preencha com o anúncio antes de gerar
- falta a imagem mestre do cenário (ugc-ia/cenario/mestre-noite.png): ela é a 1ª geração do plano
- gancho C precisa do preço do dia (preco_do_dia na ficha): fica fora até lá

Produto: **Barra de luz para monitor (CONFERIR nome do anúncio)** · formato F1 · 14.5 s · gerações: 6 imagens + 5 vídeos (o custo em crédito aparece na ferramenta antes de confirmar)

Referências em TODA geração: a imagem mestre do cenário + as fotos do produto.

## Ganchos (texto na tela)

- **A:** isso deveria vir junto com todo monitor
- **B:** setup escuro? 1 clique resolve

## 0 · Imagem mestre do cenário

Prompt em `ugc-ia/cenario/biblia.md`. Gere, escolha uma e salve em `ugc-ia/cenario/mestre-noite.png`.

## Cena 01 · 3 s · quarto escuro; o dedo aperta o botão da barra no topo do monitor e a luz acende sobre o teclado

Função mostrada: acende iluminando o teclado · contato em 1.0 s

**1. Imagem do primeiro quadro** (com as referências):

```
Vertical 9:16, 1080x1920, realistic smartphone UGC look, natural colors, sharp focus. Same desk, wall, light and objects as the reference image: light oak desk, plain off-white wall, black monitor with no logo, white keyboard with no logo, small plant on the right, grey mug. The product is exactly the one in the product reference photos. CONFERIR olhando as fotos. Exemplo: a slim matte black monitor light bar resting on top of the monitor with a small clip, a short USB cable running down the back, one round button on the right end. Keep the product identical in shape, color, buttons and proportions in every frame, with no logo or brand name on it. First frame: Dark room at night, the light bar on top of the monitor is off, the desk is barely visible in dim blue ambient light, no hands yet. No people, no faces, no brand names, no logos, no readable text anywhere (including screens), no extra objects, no cuts, nothing floating, no object moves unless a hand moves it.
```

**2. Vídeo** (imagem → vídeo, a partir da imagem aprovada):

```
Dark room at night, only the desk visible. A hand enters from the bottom edge, the index finger presses the button on the light bar mounted on top of the monitor; at the exact moment the finger touches the button, the light bar turns on and casts warm light down onto the white keyboard. One continuous take, static camera. The product is exactly the one in the product reference photos. CONFERIR olhando as fotos. Exemplo: a slim matte black monitor light bar resting on top of the monitor with a small clip, a short USB cable running down the back, one round button on the right end. Keep the product identical in shape, color, buttons and proportions in every frame, with no logo or brand name on it. Adult hands with medium skin tone, short natural unpolished nails, no rings, grey hoodie sleeves. Arms enter the frame from the bottom edge. Five fingers on each hand, natural proportions. No people, no faces, no brand names, no logos, no readable text anywhere (including screens), no extra objects, no cuts, nothing floating, no object moves unless a hand moves it.
```

Salvar como `ugc-ia/geracoes/UGC-barra-de-luz-F1/cena-01.mp4` (gancho: `cena-01-A.mp4`, `-B`, `-C` se a cena mudar por gancho)

## Cena 02 · 3 s · as duas mãos encaixam a barra no topo do monitor, sem parafuso

Função mostrada: prende no topo do monitor sem parafuso · contato em 1.8 s

**1. Imagem do primeiro quadro** (com as referências):

```
Vertical 9:16, 1080x1920, realistic smartphone UGC look, natural colors, sharp focus. Same desk, wall, light and objects as the reference image: light oak desk, plain off-white wall, black monitor with no logo, white keyboard with no logo, small plant on the right, grey mug. Adult hands with medium skin tone, short natural unpolished nails, no rings, grey hoodie sleeves. Arms enter the frame from the bottom edge. Five fingers on each hand, natural proportions. The product is exactly the one in the product reference photos. CONFERIR olhando as fotos. Exemplo: a slim matte black monitor light bar resting on top of the monitor with a small clip, a short USB cable running down the back, one round button on the right end. Keep the product identical in shape, color, buttons and proportions in every frame, with no logo or brand name on it. First frame: Close-up of the top edge of the monitor, both hands holding the light bar just above it, about to place it. No people, no faces, no brand names, no logos, no readable text anywhere (including screens), no extra objects, no cuts, nothing floating, no object moves unless a hand moves it.
```

**2. Vídeo** (imagem → vídeo, a partir da imagem aprovada):

```
Close-up of the top edge of the monitor. Both hands hold the light bar and rest its clip on top of the monitor until it sits flat and stable; hands let go and the bar stays in place. One continuous take, static camera. The product is exactly the one in the product reference photos. CONFERIR olhando as fotos. Exemplo: a slim matte black monitor light bar resting on top of the monitor with a small clip, a short USB cable running down the back, one round button on the right end. Keep the product identical in shape, color, buttons and proportions in every frame, with no logo or brand name on it. Adult hands with medium skin tone, short natural unpolished nails, no rings, grey hoodie sleeves. Arms enter the frame from the bottom edge. Five fingers on each hand, natural proportions. No people, no faces, no brand names, no logos, no readable text anywhere (including screens), no extra objects, no cuts, nothing floating, no object moves unless a hand moves it.
```

Salvar como `ugc-ia/geracoes/UGC-barra-de-luz-F1/cena-02.mp4`

## Cena 03 · 3 s · close na tela ligada: a luz cai no teclado e não reflete no monitor

Função mostrada: luz não reflete na tela

**1. Imagem do primeiro quadro** (com as referências):

```
Vertical 9:16, 1080x1920, realistic smartphone UGC look, natural colors, sharp focus. Same desk, wall, light and objects as the reference image: light oak desk, plain off-white wall, black monitor with no logo, white keyboard with no logo, small plant on the right, grey mug. The product is exactly the one in the product reference photos. CONFERIR olhando as fotos. Exemplo: a slim matte black monitor light bar resting on top of the monitor with a small clip, a short USB cable running down the back, one round button on the right end. Keep the product identical in shape, color, buttons and proportions in every frame, with no logo or brand name on it. First frame: Medium close-up of the monitor (screen out of focus) and the keyboard below, lit warmly by the light bar. No people, no faces, no brand names, no logos, no readable text anywhere (including screens), no extra objects, no cuts, nothing floating, no object moves unless a hand moves it.
```

**2. Vídeo** (imagem → vídeo, a partir da imagem aprovada):

```
Medium close-up of the monitor screen (out of focus, no readable text) and the keyboard below. The light bar lights the keyboard and desk; the screen shows no glare or reflection of the light. Slow gentle push-in. The product is exactly the one in the product reference photos. CONFERIR olhando as fotos. Exemplo: a slim matte black monitor light bar resting on top of the monitor with a small clip, a short USB cable running down the back, one round button on the right end. Keep the product identical in shape, color, buttons and proportions in every frame, with no logo or brand name on it. No people, no faces, no brand names, no logos, no readable text anywhere (including screens), no extra objects, no cuts, nothing floating, no object moves unless a hand moves it.
```

Salvar como `ugc-ia/geracoes/UGC-barra-de-luz-F1/cena-03.mp4`

## Cena 04 · 3 s · o dedo desliza no controle e a luz passa de quente para fria

Função mostrada: muda de luz quente para fria · contato em 0.6 s

**1. Imagem do primeiro quadro** (com as referências):

```
Vertical 9:16, 1080x1920, realistic smartphone UGC look, natural colors, sharp focus. Same desk, wall, light and objects as the reference image: light oak desk, plain off-white wall, black monitor with no logo, white keyboard with no logo, small plant on the right, grey mug. Adult hands with medium skin tone, short natural unpolished nails, no rings, grey hoodie sleeves. Arms enter the frame from the bottom edge. Five fingers on each hand, natural proportions. The product is exactly the one in the product reference photos. CONFERIR olhando as fotos. Exemplo: a slim matte black monitor light bar resting on top of the monitor with a small clip, a short USB cable running down the back, one round button on the right end. Keep the product identical in shape, color, buttons and proportions in every frame, with no logo or brand name on it. First frame: Close-up of the light bar control with a fingertip resting on it, warm yellow light on the keyboard. No people, no faces, no brand names, no logos, no readable text anywhere (including screens), no extra objects, no cuts, nothing floating, no object moves unless a hand moves it.
```

**2. Vídeo** (imagem → vídeo, a partir da imagem aprovada):

```
Close-up of the light bar control. A fingertip touches the control and slides; the light color shifts smoothly from warm yellow to cool white on the keyboard. The finger stays in contact while the color changes. One continuous take. The product is exactly the one in the product reference photos. CONFERIR olhando as fotos. Exemplo: a slim matte black monitor light bar resting on top of the monitor with a small clip, a short USB cable running down the back, one round button on the right end. Keep the product identical in shape, color, buttons and proportions in every frame, with no logo or brand name on it. Adult hands with medium skin tone, short natural unpolished nails, no rings, grey hoodie sleeves. Arms enter the frame from the bottom edge. Five fingers on each hand, natural proportions. No people, no faces, no brand names, no logos, no readable text anywhere (including screens), no extra objects, no cuts, nothing floating, no object moves unless a hand moves it.
```

Salvar como `ugc-ia/geracoes/UGC-barra-de-luz-F1/cena-04.mp4`

## Cena 05 · 2.5 s · plano aberto da mesa iluminada; a mão sai pela borda de baixo

Função mostrada: (plano final)

**1. Imagem do primeiro quadro** (com as referências):

```
Vertical 9:16, 1080x1920, realistic smartphone UGC look, natural colors, sharp focus. Same desk, wall, light and objects as the reference image: light oak desk, plain off-white wall, black monitor with no logo, white keyboard with no logo, small plant on the right, grey mug. Adult hands with medium skin tone, short natural unpolished nails, no rings, grey hoodie sleeves. Arms enter the frame from the bottom edge. Five fingers on each hand, natural proportions. The product is exactly the one in the product reference photos. CONFERIR olhando as fotos. Exemplo: a slim matte black monitor light bar resting on top of the monitor with a small clip, a short USB cable running down the back, one round button on the right end. Keep the product identical in shape, color, buttons and proportions in every frame, with no logo or brand name on it. First frame: Wide shot of the whole desk at night lit only by the light bar, one hand resting on the keyboard. No people, no faces, no brand names, no logos, no readable text anywhere (including screens), no extra objects, no cuts, nothing floating, no object moves unless a hand moves it.
```

**2. Vídeo** (imagem → vídeo, a partir da imagem aprovada):

```
Wide shot of the whole desk at night lit only by the light bar, cozy and clean. The hand moves away and exits through the bottom edge of the frame. Static camera. The product is exactly the one in the product reference photos. CONFERIR olhando as fotos. Exemplo: a slim matte black monitor light bar resting on top of the monitor with a small clip, a short USB cable running down the back, one round button on the right end. Keep the product identical in shape, color, buttons and proportions in every frame, with no logo or brand name on it. Adult hands with medium skin tone, short natural unpolished nails, no rings, grey hoodie sleeves. Arms enter the frame from the bottom edge. Five fingers on each hand, natural proportions. No people, no faces, no brand names, no logos, no readable text anywhere (including screens), no extra objects, no cuts, nothing floating, no object moves unless a hand moves it.
```

Salvar como `ugc-ia/geracoes/UGC-barra-de-luz-F1/cena-05.mp4`

## Depois de gerar

1. `python3 ugc-ia/scripts/conferir.py ugc-ia/planos/UGC-barra-de-luz-F1/plano.json`
2. `cd videos && node scripts/render-ugc.mjs ../ugc-ia/planos/UGC-barra-de-luz-F1/plano.json --gancho A --fim serie`
3. Ao postar: marcar **conteúdo gerado por IA** no TikTok.
