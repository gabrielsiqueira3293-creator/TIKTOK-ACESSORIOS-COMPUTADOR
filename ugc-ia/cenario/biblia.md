# Bíblia do cenário (a "mesa do perfil")

**Por que existe:** perfil de achados ganha visualização mas segura pouco seguidor, porque cada vídeo parece
de um perfil diferente. Com **a mesma mesa, as mesmas mãos e a mesma luz** em todos os vídeos, a pessoa
reconhece o perfil no segundo 1 e a série volta: "a mesa vai ficando completa a cada achado". Também é o que
evita o modelo de IA inventar coisa (ele copia o que vê na referência: veja
`banco-de-skills-siqueira-/higgsfield-genjutsu/references/armadilhas.md`).

Preencha uma vez, gere a **imagem mestre** e use ela como referência em TODA geração.

## Decoração fixa (nomeada, sempre igual)

| Item | Valor |
|---|---|
| Mesa | tampo de madeira clara (carvalho), 1,40 m, encostada numa parede |
| Parede | branca-gelo lisa, sem quadros com texto |
| Luz | janela à esquerda, luz natural suave de fim de tarde; à noite, só a luz do produto |
| Fixos na mesa | monitor preto sem marca, teclado branco sem marca, uma planta pequena no canto direito, caneca cinza |
| Mãos | mãos adultas, pele média, unhas curtas sem esmalte, sem anel, manga de moletom cinza |
| Câmera | celular em pé, altura dos olhos sentado, levemente de cima (≈20°), lente normal (sem grande-angular) |
| Nunca aparece | pessoas, rosto, logo ou nome de marca, texto legível em tela, outro cômodo, animais |

Mudou um item? Mude aqui e gere uma nova imagem mestre: nunca no meio de uma série.

## Prompt da imagem mestre (em inglês: os modelos seguem melhor)

```
Vertical 9:16 smartphone photo, realistic UGC look, home office desk. Light oak wooden desk against a plain
off-white wall. Soft natural window light from the left, late afternoon. On the desk: a black monitor with no
logo (screen off-focus, no readable text), a white keyboard with no logo, a small green plant on the right
corner, a grey mug. Camera at seated eye level, slightly from above (about 20 degrees), normal lens, sharp
focus, natural colors, no people, no faces, no brand names or logos, no readable text anywhere.
```

Guarde a imagem escolhida em `ugc-ia/cenario/mestre.png` (e a versão noturna em `mestre-noite.png`).

## Prompt das mãos (para cenas com mão)

```
Same desk as the reference image, same light. Adult hands with medium skin tone, short natural unpolished
nails, no rings, grey hoodie sleeves. Arms enter the frame from the bottom edge. Five fingers on each hand,
natural proportions.
```
