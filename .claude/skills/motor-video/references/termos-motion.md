# Termos de motion: o acabamento que tira a cara de amador

> "A animação com cara própria é a soma desses detalhes."

Esta referência vem da decupagem de um Reels de 55 s que ensina 12 termos de motion **demonstrando cada um
na própria tela**. Vale para toda skill que produz vídeo: Remotion, HTML gravado, 3D ou vídeo de IA.
O código está em `acabamento.tsx` (um arquivo só, depende apenas de `react` e `remotion`; copie para o
`src/` do projeto). Na `motion-interface` há três composições de exemplo:
- `Termos-Recriacao` (`src/termos/`): o vídeo de referência **recriado com fidelidade** (layout, cores e o quadro de
  cada palavra medidos na referência; `roteiro.json` + `scripts/som_termos.py` com trilha e efeitos). É o gabarito de
  acabamento: quando a pessoa disser "está fraco", compare o seu vídeo com ele quadro a quadro.
- `Termos-9x16` (`src/termos/TermosDemo.tsx`): as 12 peças, uma por cena, no jeito mais simples de usar.
- `Dinamica-9x16` (`src/dinamica/Dinamica.tsx`): as peças 13–23 (§7), do segundo vídeo de referência.

**Copie a técnica, não a estética.** O vídeo de referência é escuro com verde neon; a sua marca manda nas
cores. Em marca clara (papel, editorial), o grão vai em `multiply`, o brilho quase some e o glitch só entra
se o tom da marca aceitar.

## Índice
1. O que o vídeo de referência faz (números medidos)
2. Os 12 termos: o que é, quando usar, parâmetros, peça do kit e som
3. Quanto usar de cada um num vídeo
4. Lista de conferência do acabamento (antes de cada render)
5. Molde de roteiro: "glossário animado"
6. Fora do Remotion: HTML/CSS, vídeo de IA e ffmpeg
7. Dinâmica tipográfica: quando o texto é a cena (segundo vídeo de referência)

## 1. O que o vídeo de referência faz (números medidos)

| Medida | Valor | O que tirar disso |
|---|---|---|
| Duração | 55 s, 9:16, 30 fps | teto do Reels educativo que ainda segura |
| Gancho | 4,5 s ("O segredo para a animação não parecer **amadora** está nesses termos de motion") | a promessa + a palavra-dor circulada |
| Ritmo | 12 termos em ~46 s = **3,5 s por termo** | novidade visual a cada 3–4 s; nenhum termo passa de 4 s |
| Capítulo | "Agora as transições" com flash de tela cheia na cor de destaque | virada de bloco com 1 s de respiro |
| Fecho | 3 s de soma (todas as etiquetas juntas) + 5 s de CTA | resume o que foi visto antes de pedir |
| Corte seco | **nenhum**: toda troca de cena é com movimento (empurra, rastro, forma que continua, glitch) | o corte "some" dentro do movimento |
| Som | áudio contínuo (voz + trilha sem buraco) e um efeito a cada **0,5–1 s** | todo movimento tem som |
| Legenda | três níveis: termo 80 px/800, frase 46 px/600, complemento 32 px/500 cinza | o termo é o título; a frase explica |
| Entrada das palavras | cada palavra sobe com rastro vertical, no tempo da voz | split text, não legenda em bloco |
| Ênfase | círculo à mão em volta de UMA palavra (amadora, janela, split text, Salva) + cor de destaque em outra | no máximo uma de cada por tela |
| Composição | demonstração num cartão no terço de cima (y 25–45%), legenda em 58–65% | o olho desce do exemplo para o nome |
| Fundo | quase preto com halo suave atrás da ação + grão leve | nunca preto chapado, nunca gradiente liso |
| CTA | "Salva esse vídeo e comenta: qual desses efeitos você ainda não usou?" | salvar (lista de referência) + pergunta de autoavaliação |

**Gabarito de tela (1080×1920, medido quadro a quadro; é o que a `Termos-Recriacao` usa):**

| Elemento | Valor |
|---|---|
| Cores | fundo `#070909`, destaque `#00FE64`, cartão `#13181A → #0F1315` com borda `rgba(255,255,255,.075)`, texto `#F4F6F5`, complemento `#B9C0BD` |
| Fundo | grade de 54 px a 2,8% de branco, halo verde radial (r ≈ 560 px, 13%) atrás da ação, vinheta, grão 6% |
| Área da demonstração | cartão x 130–950 (820 px), y ≈ 300–1100, raio 26; etiqueta "● NOME" em pílula de 19 px/800 com 0,14 em de espaço |
| Legenda | centrada em x = 540; topo das maiúsculas: linha 1 = 1252, termo na linha 2 = 1330, frase na linha 2 = 1362, complemento = 1436 |
| Palavra entrando | 5 quadros: vem de −26 px com rastro horizontal (desfoque só em x, 30 → 0 px) |
| Saída da legenda | 7–8 quadros: rastro para a direita, picote (glitch) ou cortina verde que varre a linha; nunca some parada |
| Eco | depois de algumas saídas, a última palavra volta sozinha, grande (84 px/500) e cinza, e se desfaz em ~12 quadros |
| Círculo à mão | ~11 quadros depois da palavra assentar; desenhado em 10 |
| Câmera | pullback de 2,7–3,9× até 1× em 38–62 quadros, com desfoque no meio do recuo |
| Som | um efeito em cada movimento (toque nas palavras grandes, swipe nas saídas, tique em cada item que acende, impacto nas viradas); trilha de 112 BPM com o drop no primeiro termo e respiro antes do flash do capítulo |

## 2. Os 12 termos

Tempos em quadros a 30 fps. "Peça" = o componente de `acabamento.tsx`. "Som" = o tipo de efeito e onde ele
cai (busca em `biblioteca-audio/buscar.py`; a tabela também está em `SOM_DO_TERMO` no código).

### 1. Easy (ease in-out)
- **O que é:** o movimento acelera e freia, igual a um objeto real. Nada anda em velocidade constante.
- **Quando:** em tudo. Linear só em rotação contínua, rolagem de fundo e relógio/contador de tempo.
- **Parâmetros:** entrada `CURVA.entra` (expo-out, 12–18 quadros); saída `CURVA.sai` (8–12, mais curta que a
  entrada); travessia e câmera `CURVA.atravessa` (18–45); pop de botão/carimbo `CURVA.passa` (passa ~8% e volta).
- **Peça:** `CURVA`, `andamento(frame, inicio, dur, curva)`.
- **Erro comum:** `interpolate` sem `easing` (linear) em entrada de cartão; saída tão lenta quanto a entrada.

### 2. Motion blur
- **O que é:** o rastro que mostra a velocidade. Câmera de verdade borra o que passa rápido; tela sem
  rastro parece "teleporte quadro a quadro".
- **Quando:** todo objeto que cruza mais de ~1/4 da tela em menos de 10 quadros (> ~800 px/s); palavra subindo;
  cartão entrando de lado; wipe.
- **Parâmetros:** obturador 0,5 quadro (180°), 10–12 amostras; nada de rastro em objeto parado (o `Rastro`
  some sozinho quando a velocidade é zero). Desfoque direcional só no eixo do movimento.
- **Peça:** `<Rastro render={(f) => ...}>` (desenha o objeto no quadro f), `<BorraoDirecional vx vy>`,
  `velocidade(pos, frame)` para dosar rastro e volume do whoosh.
- **Som:** whoosh curto, pico no quadro de maior velocidade.
- **Erro comum:** `filter: blur()` igual nos dois eixos (fica fora de foco, não em movimento); rastro em
  movimento lento (vira borrão sujo).

### 3. Pullback
- **O que é:** a câmera começa colada num detalhe e recua até revelar tudo.
- **Quando:** abrir cena mostrando primeiro o que importa (a barra verde, o número, o botão) e só depois o
  contexto (o painel inteiro). Ótimo no começo de vídeo e em prova de resultado.
- **Parâmetros:** zoom inicial 2,8–3,6×, 35–50 quadros, queda de zoom **exponencial** (`zoom^(1−q)`, parece
  constante ao olho) com `CURVA.atravessa`; desfoque ≤ 6 px só no meio. Segure 6–10 quadros colado antes de recuar.
- **Peça:** `<Pullback inicio dur foco={[x, y]} zoom>`.
- **Som:** whoosh grave longo ou riser invertido, do começo do recuo até assentar.
- **Erro comum:** zoom com interpolação linear (começa rápido demais e "freia" no fim); detalhe inicial que
  não é o assunto; recuar até mostrar a borda do cenário.

### 4. Parallax
- **O que é:** camadas em velocidades diferentes, criando profundidade.
- **Quando:** câmera que anda de lado ou desce por uma tela/fundo; plano de estabelecimento; transição lenta.
- **Parâmetros:** fundo 0,2–0,4 × o movimento da câmera; meio 0,6–0,8; frente 1–1,4. Quanto mais longe,
  menor o contraste (opacidade 0,4–0,6) e, se quiser, desfoque 1–3 px. Nunca a camada de trás mais nítida que a da frente.
- **Peça:** `<Parallax camera={{x, y}} camadas={[{ profundidade, desfoque, opacidade, conteudo }]}>`.
- **Som:** ar/ambiente baixo (−18 dB sob a voz) enquanto a câmera anda.
- **Erro comum:** todas as camadas na mesma velocidade (vira um bloco só); camada da frente cobrindo texto.

### 5. Match cut
- **O que é:** a forma de uma cena continua na próxima: o círculo da gravação vira o botão do interruptor;
  o ponto vira a bolinha do gráfico; a barra vira a linha da tabela.
- **Quando:** trocar de assunto sem corte seco; ligar causa e efeito ("isto vira aquilo").
- **Parâmetros:** a forma comum fica no mesmo lugar e tamanho no quadro do corte (ou se transforma em 12–18
  quadros com `formaEntre`); o resto da cena troca embaixo dela; o olho segue a forma.
- **Peça:** `formaEntre(a, b, p)` + `<Forma caixa cor>`.
- **Som:** clique ou pop seco no quadro em que as formas coincidem.
- **Erro comum:** a forma pula de lugar no corte; forma diferente de cor entre as cenas (quebra a continuidade).

### 6. Track matte
- **O que é:** o texto vira janela para outra cena: a outra cena aparece **por dentro das letras**. Duas formas:
  - **Janela viva** (a do vídeo de referência): a palavra entra só com o contorno e fica ~1 s vazada; o miolo
    sobe de baixo para cima em ~6 quadros (cinza escuro com listras diagonais lentas) e a "outra cena" (uma mancha
    de luz verde, um print, um vídeo) atravessa por dentro das letras da direita para a esquerda em ~30 quadros e
    para na primeira letra. Um traço curto verde (~96×6 px) nasce embaixo, centrado. Sai esticando para baixo
    (`scaleY` 1→1,6 + rastro vertical) em ~5 quadros, e a próxima cena entra com rastro.
  - **Abre**: as letras crescem até a janela tomar a tela e a outra cena vira a cena principal.
- **Quando:** a janela viva explica o termo sem trocar de cena; a abre é virada de capítulo ou revelação do
  produto/tela por trás da palavra-chave. Uma vez por vídeo.
- **Parâmetros:** palavra curta (até 6 letras), peso 800–900, 200–260 px no 9:16, centrada. Contorno de 2,5 px
  cinza-claro **só por fora**: em fonte variável o `-webkit-text-stroke` desenha as sobreposições internas dos
  contornos (o "A" ganha uma caixa no meio); use um filtro SVG (`feMorphology dilate` menos a silhueta). Na abre:
  contorno 6–10 quadros, interior acende 10–14, abre em 25–35 quadros com escala até ~40× e `CURVA.sai`, mirando
  numa haste grossa (`centroAbertura`), não no vão entre letras.
- **Peça:** janela viva: `CenaMatte` em `src/termos/cenas.tsx` (texto com `background-clip: text` + camadas
  listras/luz/base e `clip-path: inset()` subindo; contorno por filtro). Abre:
  `<Janela texto fonte tamanho abre acende contorno centroAbertura>{próxima cena}</Janela>`.
- **Som:** janela viva: shimmer quando o miolo sobe e whoosh grave na saída. Abre: whoosh que sobe acompanhando
  a escala, com pico quando a janela toma a tela.
- **Erro comum:** palavra longa e fina (a janela fica ilegível); pintar a palavra inteira de verde (aí é só cor,
  não janela: a outra cena precisa **passar** por dentro); contorno com as linhas internas da fonte; usar em toda cena.

### 7. Wipe (empurra)
- **O que é:** uma cena empurra a outra; as duas andam juntas, sem vão entre elas.
- **Quando:** passo seguinte de uma sequência (passo 1 → passo 2, antes → depois em lista).
- **Parâmetros:** 18–24 quadros, `CURVA.atravessa`, desfoque direcional até 18 px no meio, borda fina na cor
  de destaque na frente da cena que entra (some quando a travessia acaba). Direção coerente com a ordem
  (próximo = da direita para a esquerda).
- **Peça:** `<Empurra p de para direcao borda>`.
- **Som:** swipe com pico no meio da travessia.
- **Erro comum:** wipe linear (sem freio); trocar de direção no meio do vídeo sem motivo.

### 8. Glitch
- **O que é:** o corte picota para marcar virada: fatias deslocadas e canais de cor separados por 4–8 quadros.
- **Quando:** só em virada: mito → verdade, antes → depois, "corte seco" → "nova cena". 1 por vídeo (2 no máximo).
- **Parâmetros:** 4–8 quadros (6 é o padrão), mais forte no meio; a troca de conteúdo acontece no quadro do
  meio do glitch; concentre as fatias na faixa do conteúdo (`faixa={[30, 50]}`).
- **Peça:** `<Glitch inicio dur faixa forca>`.
- **Som:** glitch digital exatamente nos quadros do picote (nem antes, nem depois).
- **Erro comum:** glitch longo (cansa e parece defeito de verdade); glitch em marca séria sem virada.

### 9. Mask reveal
- **O que é:** a palavra surge de trás de uma linha: a linha se desenha, o texto sobe cortado pela borda.
- **Quando:** título de capítulo, número grande, palavra de impacto em tela cheia.
- **Parâmetros:** linha 0–40% do tempo (da esquerda), texto 20–100% (de baixo, `CURVA.entra`), total 18–24
  quadros; duas linhas com defasagem de 6–8 quadros; saída inversa e mais rápida (12–15).
- **Peça:** `<Revela p saida cor de>texto</Revela>`.
- **Som:** tique suave quando o texto termina de subir, ou nenhum.
- **Erro comum:** texto que aparece por fade (não é reveal); linha que fica sobrando depois que o texto sai.

### 10. Split text
- **O que é:** o texto anima palavra por palavra **no tempo da voz**.
- **Quando:** toda legenda falada. A palavra aparece quando é dita, nem antes, nem depois.
- **Parâmetros:** cada palavra sobe 0,35 em em 6–8 quadros, com desfoque vertical e opacidade. Tempo das
  palavras: do alinhamento da ElevenLabs (`text-to-speech/with-timestamps` → `palavrasDoAlinhamento`) ou,
  sem ele, do ritmo de fala (`palavrasNoRitmo`, ~15 caracteres/s). `*palavra*` = cor de destaque;
  `[palavra]` = círculo à mão.
- **Peça:** `<FalaPalavras palavras tamanho cor destaque>`.
- **Som:** nenhum por palavra (a voz é o som).
- **Erro comum:** stagger fixo de 2 quadros por palavra (o texto corre na frente da voz); frase inteira de uma vez.

### 11. Grain
- **O que é:** grão de filme por cima de tudo: tira a cara de digital (gradiente liso, preto chapado).
- **Quando:** sempre, como última camada, bem fraco.
- **Parâmetros:** muda a cada 2 quadros (15 fps de grão); fundo escuro `overlay` 0,06–0,09; fundo claro
  (papel) `multiply` 0,04–0,06. Mais que isso vira sujeira e pesa na compressão do Instagram (confira o
  tamanho do MP4 final).
- **Peça:** `<Grao opacidade modo>` (última camada da composição).
- **Erro comum:** grão parado (vira textura suja); grão forte em texto pequeno.

### 12. Glow
- **O que é:** brilho destaca o que importa.
- **Quando:** só no UM elemento que a fala está apontando (o botão, o número, a barra que cresce). Entra com
  um pico e assenta. O halo de fundo (`<Halo>`) é a luz ambiente atrás da área de ação, bem fraca (0,1–0,2).
- **Parâmetros:** raio 18–30 px; pico de 1,4× na entrada; nunca em mais de um elemento por tela.
- **Peça:** `<Brilho cor p>`, `<Halo cor x y forca>`.
- **Som:** brilho curto (sparkle) no pico.
- **Erro comum:** glow em tudo = cara de IA. Em marca clara, prefira sombra colorida suave a brilho neon.

### + Círculo à mão
- Traço de caneta em volta de uma palavra-chave: elipse imperfeita que passa do ponto, levemente torta,
  desenhada em ~10 quadros depois que a palavra assenta. Uma por tela; nunca junto com marca-texto na mesma palavra.
- **Peça:** `<Circulo p largura altura cor>` (ou `[palavra]` dentro do `FalaPalavras`).
- **Som:** risco de caneta durante o traço.

### + Som
- **O som acompanha cada movimento.** Lista de efeitos escrita a partir da linha do tempo, com as MESMAS
  frações da cena; pico do efeito no quadro de maior velocidade (whoosh) ou no quadro de contato (clique, pop).
- Trilha contínua por baixo da voz (sem buraco entre cenas), voz −14 LUFS no total, efeitos 6–10 dB abaixo da voz.
- Um efeito a cada 0,5–1 s em vídeo de ritmo rápido; nunca dois efeitos fortes no mesmo quadro.

## 3. Quanto usar de cada um num vídeo de 30–60 s

| Termo | Dose |
|---|---|
| Easy, split text, grão, som | sempre (em tudo) |
| Motion blur | em toda travessia rápida |
| Pullback | 1–2 (abertura e/ou prova) |
| Parallax | onde a câmera anda de lado |
| Match cut | 1–3 (troca de assunto) |
| Track matte | 1 (virada de capítulo) |
| Wipe | sequências de passos |
| Glitch | 1, no máximo 2, só em virada |
| Mask reveal | títulos e números de tela cheia |
| Glow | 1 elemento por tela |
| Círculo à mão | 1 palavra por tela |

Mais de 4 termos diferentes na mesma cena de 3 s é exibicionismo: escolha o que serve à frase.

## 4. Lista de conferência do acabamento (antes de cada render)

Na folha de quadros (começo, meio e fim de cada cena + o meio de cada transição):
- [ ] Nada anda linear (só rotação contínua, fundo e relógio).
- [ ] Toda travessia rápida tem rastro na direção do movimento; nada parado tem rastro.
- [ ] Nenhum corte seco sem motivo: a troca acontece dentro de um movimento (empurra, forma que continua,
      janela, glitch de virada).
- [ ] Legenda palavra por palavra no tempo da voz; termo grande + frase pequena; no máximo 1 círculo e 1 cor de destaque por tela.
- [ ] Glow em no máximo 1 elemento por tela; glitch só em virada e ≤ 8 quadros.
- [ ] Grão ligado e fraco; fundo nunca chapado.
- [ ] A cada 3–4 s algo novo acontece; nenhuma tela parada fora do quadro final.
- [ ] Toda transição e toda ação visível tem som na lista de efeitos.
- [ ] Física sem erro (`fisica.md`): o acabamento não pode criar flutuação ou atravessamento.

## 5. Molde de roteiro: "glossário animado"

O vídeo de referência é também um **formato** que rende salvamento: uma lista de termos em que cada termo
**se demonstra** na tela enquanto é explicado.

| Bloco | Tempo | O que aparece | Fala (molde) |
|---|---|---|---|
| Gancho | 0–4,5 s | o "todo" (linha do tempo, painel, checklist) em movimento + a palavra-dor circulada | "O segredo para [X] não parecer [dor] está nesses [N] termos." |
| Termo 1…N | 3–4 s cada | cartão com a demonstração do termo + termo grande + definição de 1 linha | "[Termo]. [O que faz, em até 10 palavras]." |
| Capítulo (se N > 6) | 1–1,5 s | palavra de tela cheia (mask reveal ou flash na cor de destaque) | "Agora, [o próximo grupo]." |
| Soma | 3 s | as etiquetas de todos os termos juntas, uma a uma | "[X] com cara própria é a soma desses detalhes." |
| CTA | 4–5 s | ícone de salvar + botão + balão de comentário digitando | "Salva esse vídeo e comenta: qual desses você ainda não usa?" |

Regras: 6 a 12 termos; a demonstração É o termo (o wipe é mostrado com um wipe); a ordem vai do básico
(o que todo mundo deveria usar) ao acabamento; a pergunta do CTA é de autoavaliação (comentário fácil).
Serve a qualquer nicho: "termos da reforma tributária", "erros de precificação", "funções do Excel".

## 6. Fora do Remotion

**HTML/CSS (vídeo gravado de página, ex. `video-vitrine-site`):**
- Easy: `cubic-bezier(0.16, 1, 0.3, 1)` (entra), `cubic-bezier(0.7, 0, 0.84, 0)` (sai), `cubic-bezier(0.65, 0, 0.35, 1)` (atravessa).
- Split text: um `<span>` por palavra com `transition-delay` igual ao tempo da fala; `transform: translateY(.35em)` + `filter: blur(4px)` + `opacity: 0` → 0.
- Mask reveal: wrapper `overflow: hidden` + `translateY(105%)` → 0.
- Grão: `<svg>` com `feTurbulence` em `position: fixed`, `mix-blend-mode: overlay`, opacidade 0,06, trocando o `seed` a cada 66 ms.
- Glow: `filter: drop-shadow(0 0 24px <cor>)` num elemento só. Cuidado: filtro em elemento grande que muda a cada quadro trava a gravação.

**Vídeo de IA (Higgsfield, Kling, Veo) e 3D:** o termo vira vocabulário de câmera no prompt e acabamento na pós.
- Pullback: "starts on an extreme close-up of [detalhe], slow dolly out revealing [o todo], smooth ease in and out".
- Parallax: "lateral tracking shot, foreground elements pass faster than background, shallow depth of field".
- Motion blur: "natural motion blur, 180-degree shutter" (e nada de "hyper sharp" em movimento rápido).
- Match cut: gere o fim do clipe A e o começo do clipe B com a MESMA forma no mesmo lugar do quadro
  (use o último quadro de A como referência do primeiro de B).
- Pós com ffmpeg: grão `-vf "noise=alls=8:allf=t"`; rastro leve em clipe sem blur `-vf "tmix=frames=3:weights='1 2 1'"`
  (só em trecho rápido; em trecho parado ele borra detalhe).

## 7. Dinâmica tipográfica: quando o texto é a cena

Segundo vídeo de referência (Reels de 45 s, explicador de ferramentas). Não há interface para mostrar: **a frase é a
cena**, e o movimento vem da tipografia, da troca de tema e de poucos objetos que demonstram a ideia. Peças 13–23 de
`acabamento.tsx`; a composição `Dinamica-9x16` mostra todas com conteúdo genérico. Copie a linguagem, não o assunto.

**Números medidos:**

| Medida | Valor | O que tirar disso |
|---|---|---|
| Composição | texto centrado no terço de cima (topo em y ≈ 16–28%), objeto da demonstração no meio, nada embaixo de 75% | o olho lê e desce para a prova |
| Temas | escuro `#141316` (cantos `#0C0B0E`, luz diagonal suave) ↔ claro `#F8F8F8` (grade de pontos de 22 px); troca a cada 1–3 frases, 9 trocas em 45 s | virar o tema = virar o assunto |
| Troca de tema | desfoque das duas cenas até ~30 px no meio (o quadro passa por um cinza liso), 10–14 quadros | `Inversao` |
| Tipografia | grotesca semibold (600–700, −0,02 em) + UMA palavra por frase em serifa itálica display (Playfair Display 700 itálico), 1,4–1,5× maior | contraste de forma, não só de cor |
| Cores | destaque lima `#D5FD39` com brilho `#FFFF52` no escuro; oliva `#547500` no claro; alerta `#FF5A5F` | a mesma ideia muda de tom para manter contraste |
| Palavra entrando | ~6 quadros, desfoque 12 → 0 px subindo 0,18 em; nasce **cinza** e assenta na cor ~6 quadros depois | a palavra é lida antes de ganhar ênfase |
| Ritmo | 1 frase a cada 2–3 s, 2–4 linhas por frase, palavras no tempo da voz | |
| Números | 90% / 95% em 230 px na cor de destaque, contando com rastro vertical, depois elipse à mão com brilho e a fonte numa pílula cinza embaixo | número sempre com a fonte |
| Itens | "① nome" em pílula preta com a bolinha lima; cada item tem um objeto que demonstra o verbo dele (resume → comprime; guarda → etiquetas voando para uma caixa; passa → órbita) | o objeto É o verbo |
| Fecho | pílula preta com a palavra do comentário + balão lima "te mando…" + assinatura que se decodifica | CTA de palavra-chave |

**As peças:**

| # | Peça | Quando | Parâmetros que funcionam | Som |
|---|---|---|---|---|
| 13 | `FraseViva` | toda frase na tela | `palavrasNoRitmo("Seu *x* \| _y_", inicio)`; `*destaque*`, `_serifa_`, `~alerta~`, `[círculo]`, `\|` quebra | nenhum por palavra (a voz é o som); toque leve na palavra em serifa |
| 14 | `Inversao` | virada de assunto (problema no escuro, explicação no claro) | 12 quadros, desfoque 30 | whoosh grave no meio |
| 15 | `Sublinhado` | sob a palavra em serifa do gancho | 9 quadros, espessura 7–8, brilho só no escuro | risco de caneta |
| 16 | `Contador` | número que importa | 20–26 quadros com CURVA.entra; depois `Circulo` em ~12 | tiques subindo + impacto quando assenta |
| 17 | `Orbita` | UM elemento que "recebe" algo (produto, nome) | 3 anéis, período 50–60 | ar baixo contínuo |
| 18 | `BarraEsvazia` | cota, prazo, atenção acabando | degraus 88% → 71% → 0% com CURVA.atravessa; no zero entra a palavra de alerta | tique por degrau + erro curto no zero |
| 19 | `Comprime` | resumir, comprimir, economizar | 18 quadros; chevrons fecham sobre a caixa e sobra uma barra com o `resumo` | whoosh que fecha + clique no fim |
| 20 | `PilulaNumerada` | começo de cada item da lista | 14 quadros (bolinha com pop, pílula abre) | tap |
| 21 | `Silabas` | mostrar que algo é feito de pedaços | passo de 3 quadros, cores alternadas | tiques em série subindo de tom |
| 22 | `Voa` | etiquetas que vão para dentro de algo | 12–14 quadros, `de` 250–320 px, giro ±15° | swipe curto por etiqueta |
| 23 | `Decodifica` | assinatura/marca no último quadro | ~22 quadros | digitação/glitch baixo |

**Doses:** uma serifa por frase; uma cor de destaque e no máximo uma de alerta por tela; `Inversao` só em virada
(não em toda frase); brilho só no escuro; o objeto da demonstração ocupa o meio e some antes do próximo item.

**Conferência extra (vídeo de texto):**
- [ ] Cada palavra nasce cinza e assenta na cor; nenhuma frase aparece em bloco.
- [ ] Toda frase tem no máximo uma palavra em serifa, e ela é a palavra-chave da fala.
- [ ] Toda troca de tema passa pelo desfoque (nenhum corte seco entre escuro e claro).
- [ ] Todo número tem fonte visível; número animado assenta antes do círculo.
- [ ] O objeto de cada item demonstra o verbo do item, não decora.

**Molde de roteiro "lista de ferramentas" (30–50 s):** gancho no escuro (dor + "instala/usa esses" + **N coisas** em
serifa sublinhada) → explicação do problema no claro (frase viva + pedaços) → consequência no escuro (barra que esvazia
+ alerta) → itens ①…N (pílula numerada + objeto do verbo + número com fonte) → CTA (pílula com a palavra do comentário +
balão + assinatura).

**HTML/CSS:** serifa = `font-style: italic; font-family: "Playfair Display"; font-size: 1.45em`; cinza → cor com
`transition: color .2s .13s`; `Inversao` = duas camadas com `filter: blur()` animado e `opacity`; `Comprime` =
`height` + `transform: scaleY()` no conteúdo e dois SVG de chevron com `top` ligado à altura.
