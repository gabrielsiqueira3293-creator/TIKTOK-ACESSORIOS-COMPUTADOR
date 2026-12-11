# Catálogo de aberturas (3 s, Remotion)

Cada gancho em `ganchos.json` escolhe uma abertura e preenche só os campos dela. Campos comuns a todas:

| campo | o que é | padrão |
|---|---|---|
| `id` | o id do banco (`G0007`): vira o nome do arquivo | obrigatório |
| `abertura` | uma das 6 abaixo | obrigatório |
| `finalidade` | `anuncio`, `reels`, `stories`, `shorts`, `outro`: define a área livre da tela | `anuncio` |
| `formato` | `9x16` (1080×1920), `4x5` (1080×1350), `1x1` | `9x16` |
| `fundo` | `escuro` (tinta) ou `claro` (papel) | `escuro` |
| `texto` | o texto do gancho na tela | — |
| `destaque` | palavra(s) do texto que ganham marca-texto (claro) ou a cor de destaque (escuro) | — |
| `legenda` | a fala, palavra por palavra na base, para quem assiste sem som | sem legenda |
| `voz` | arquivo de narração do gancho | sem voz |
| `som` | `false` desliga os efeitos | com som |
| `duracao_s` | duração | 3 |

Caminhos de imagem e voz podem estar em qualquer pasta (relativos ao `ganchos.json`): o `render.mjs` copia para
`public/_midia/`. Exemplos prontos de todas: `exemplos/ganchos-exemplo.json` da skill.

## `explosao`: o produto inteiro na mesa
Páginas ou prints do produto voam para a mesa, um atrás do outro (com som de papel), e um selo bate no meio
com impacto. Para: "tudo em um lugar", "eu fiz por você", preço, chamada ao público.
- `imagens`: 3 a 12 prints reais do produto · `selo`: a frase curta do selo ("12 mapas + 12 antes e depois")

## `zoom-numero`: o número que choca
O número entra gigante, assenta com impacto e conta até o valor; o rótulo explica o que ele significa. Para:
número que choca, erro caro, contagem regressiva, "fiz a conta", lista.
- `numero`: "28%", "R$ 4 mil", "31" · `rotulo`: "de imposto num pão de queijo"

## `carimbo`: mito, verdade, erro
A crença aparece; no segundo 1 o carimbo bate por cima e a tela treme. Para: mito × verdade, polêmica, aviso.
- `carimbo`: "MITO", "VERDADE", "ERRO", "PARA" · `carimbo_cor`: `alerta` (padrão) ou `acao` (para VERDADE)

## `produto-cursor`: olha isso aqui
O print do produto aparece, a câmera aproxima, o cursor vai até o ponto e clica; o ponto ganha um destaque.
Para: "olha o que acontece quando…", passo único, promessa com prazo, segredo dos profissionais.
- `imagem`: o print (planilha, tela, página) · `foco`: `[x, y]` de 0 a 1, onde o cursor clica

## `pergunta-digitada`: a pergunta sendo escrita
A pergunta aparece sendo digitada, com o som das teclas, e a palavra-chave ganha o destaque no fim. Para:
pergunta que dói, dúvida, curiosidade, humor, desafio. Fica bem com fundo claro.
- só `texto` e `destaque`

## `antes-depois`: a virada
ANTES em cima (cor de alerta); no segundo 1 o DEPOIS entra varrendo (cor de ação). Para: antes × depois de
processo/produto/número, comparação, objeção, "eu achava que…".
- `antes`: `{"texto": "5 impostos"}` · `depois`: `{"texto": "2 impostos"}` (e `rotulo` se não for ANTES/DEPOIS)
- Na Meta, nada de antes e depois de corpo ou saúde.

## Sons (public/sons, CC0)
`whoosh`, `impacto`, `carimbo`, `riser`, `papel`, `pop`, `clique`, `tecla`, `brilho` (créditos em
`public/sons/CREDITOS.md`). Cada abertura já marca os seus no tempo certo. Para trocar, ponha outro mp3 com o
mesmo nome, ou procure na `biblioteca-audio` do banco (`python3 biblioteca-audio/buscar.py impact`).

## Fontes (public/fontes, OFL)
`Inter` (padrão) e `Bricolage Grotesque`. A fonte vem de `marca.fonte_titulo`. Para outra: o .woff2 em
`public/fontes/` e uma linha em `FONTES` no `src/comum.tsx`.

## Nova abertura
Copie a mais parecida em `src/aberturas/`, registre em `ABERTURAS` (`src/Gancho.tsx`) e no tipo `Abertura`
(`src/tipos.ts`), acrescente em `references/formulas.json` → `aberturas`, e renderize um exemplo para conferir.
