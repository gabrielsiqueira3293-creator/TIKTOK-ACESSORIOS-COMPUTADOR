---
name: motor-video
description: >-
  Vídeo pronto em Remotion a partir de um Reels que viralizou, no motor de social media: classifica a
  referência (UGC com pessoa falando não vira Remotion), escolhe o formato no catálogo de formatos de vídeo
  (motor/recursos/formatos_video.json), aplica a identidade do perfil (motor/recursos/identidades.json),
  puxa efeitos, músicas e elementos da midiateca (motor/acervo/sons, motor/acervo/video) e produz o vídeo —
  SEMPRE com autorização prévia do usuário antes de voz, trilha e render. Também cadastra formatos novos
  quando o usuário mandar vídeos de referência, e sons/músicas/MP4 novos. Use para "faz esse vídeo igual a
  esse Reels", "copia esse formato", "segue esse estilo", "vídeo do item X do guia", "novo formato de
  vídeo", "guarda esse som/música/elemento", "quais formatos/sons a gente tem".
---

# Vídeo a partir de referência viral

Modelamos o **formato** (ritmo, estrutura, tipo de cena, uso de som), nunca o material: nada de imagem,
rosto, marca, voz ou música com direitos do concorrente. Números só de fonte verificável; fatos com fonte;
selo "simulação estimada · não oficial" onde a skill de produção exige.

## Física sem erro (obrigatório)

Nenhum vídeo sai com erro de física: nada flutua, nada se mexe sozinho (ferramenta sempre numa mão, braço saindo do
quadro), contato exato, queda que acelera, balanço que assenta, nada atravessa nada, escala e luz coerentes. Antes de
entregar, folha de quadros (começo, meio e fim de cada cena + cada instante de contato) conferida quadro a quadro contra
[`references/fisica.md`](references/fisica.md). Achou erro: corrige e confere de novo antes de mostrar.

## Acabamento de motion (obrigatório)

Todo vídeo sai com o acabamento dos 12 termos de motion: ease em tudo (nada anda linear), rastro na direção do
movimento em toda travessia rápida, nenhum corte seco sem motivo (a troca acontece dentro de um movimento: empurra,
forma que continua na cena seguinte, texto que vira janela, glitch só em virada), legenda palavra por palavra no tempo
da voz, no máximo um círculo à mão e uma cor de destaque por tela, brilho em um elemento só, grão leve por cima e som
em todo movimento. Regras, doses, o molde de roteiro "glossário animado" e a lista de conferência:
[`references/termos-motion.md`](references/termos-motion.md). Confira a lista na mesma folha de quadros da física.

Em formato Remotion, copie o `acabamento.tsx` da skill `motion-interface` (`assets/projeto/src/motion/`) para o projeto.
Referência que ensina uma lista de itens demonstrando cada um vira o formato `glossario-animado` do catálogo.

Quando o vídeo não tem interface para mostrar e o texto é a cena, siga a dinâmica tipográfica (§7 da referência): frase
centrada no terço de cima, palavra por palavra nascendo cinza e assentando na cor, uma palavra por frase em serifa
itálica maior, troca de tema escuro ↔ claro por desfoque e um objeto que demonstra o verbo de cada item.

## Autorização prévia (obrigatória)
Voz e trilha gastam crédito da ElevenLabs e cada render leva ~10–15 min. **Nada de gerar voz, trilha,
efeito ou renderizar sem o usuário autorizar ESTE vídeo.** Fluxo: briefing → mostrar → o usuário diz
"pode produzir" (ou já disse isso no pedido, sobre este vídeo) → registre com
`python3 motor/lib/video.py autorizar <codigo_base> --texto "<frase dele>"` → antes de cada etapa cara,
`video.py pode-produzir <codigo_base>` (sai 4 = parar). Autorização de um vídeo não vale para outro.

## Passo a passo
1. **Referência:** o item do guia (`org-…`) ou o link do Reels que o usuário mandou (rode antes a análise da
   `motor-analise` se não houver ficha). Veja/peça o vídeo: gravação de tela em
   `motor/execucoes/<id>/videos/<codigo>.mp4` (o `motor/lib/raio_x.py` mede cortes e ritmo).
2. **UGC ou não?** Pessoa falando para a câmera = **UGC**: não vira Remotion; entregue o roteiro para
   gravar (ou avatar, se o usuário pedir). Motion, texto, tela, gráfico, maquete ou clipe de IA = segue.
   Grave a classificação: `video.py briefing … --producao ugc|motion|ia|misto` (e em `visual.producao` da ficha).
3. **Formato:** `video.py formatos --para <item>` lista os que casam com a estrutura da referência.
   Formato `pronto` = já existe a composição (tabela abaixo). `aguardando_referencia` = ainda não existe:
   construa a partir dos vídeos que o usuário mandar (passo 8) antes de produzir.
4. **Briefing:** `video.py briefing <item> --formato <id> [--identidade <perfil>]` →
   `motor/producao/<codigo_base>/briefing.md` (roteiro da modelagem, ganchos = uma versão por gancho, CTAs,
   saídas com o código no nome, riscos, custo). Ajuste o roteiro ao formato e mostre. **Peça autorização.**
5. **Sons e elementos:** `python3 motor/lib/midiateca.py sugerir --uso "<momento>"` para cada momento
   (entrada, revelação, número, contagem, fecho…). Música: a do catálogo com `status: disponível`; se for
   `gerar`, gere na ElevenLabs Music com o `prompt` do catálogo (só depois da autorização) e salve em
   `motor/acervo/sons/musicas/<id>.mp3`. No projeto Remotion: `midiateca.py remotion <projeto>` copia os
   arquivos para `public/acervo/` e escreve `src/acervo/midias.ts` (`SONS`, `MUSICAS`, `VIDEOS`) —
   `<Audio src={staticFile(SONS.impact.src)} />`.
6. **Produzir** (só com `pode-produzir` = 0), seguindo o `como_produzir` do formato:
   - `interface-planilha` → a skill de vídeo do seu projeto (`producao.video` no YAML);
   - `ranking-curiosidade`, `suspense-resolve`, `explicador-com-filmagem`, `explicador-fluxo` → composições
     de `<seu projeto Remotion>/src/virais/` (copie a composição, troque roteiro e dados; números pelo
     `scripts/dados.mjs` do seu projeto Remotion (não vem com o motor; se não existir, escreva os números
     direto na composição); voz por cena na ElevenLabs; mix e finalização com os scripts da sua skill de vídeo).
   Uma versão por gancho: `<codigo_base>-gancho-A_9x16.mp4`.
7. **Entregar e registrar:** `video.py concluir <codigo_base> --arquivo <mp4> --gancho A` (vira variação
   rastreável em `motor/resultados/codigos.csv`). Mande o vídeo, a capa e a legenda.
8. **Formato novo** (quando o usuário mandar vídeos de referência de um estilo): estude os vídeos
   (raio-x: cortes, ritmo, legenda, tipo de cena, som), construa a composição parametrizada em
   `<seu projeto Remotion>/src/formatos/<id>/` com tema vindo da identidade (cores, fontes, logo), e cadastre:
   `video.py registrar-formato <id> --json '{"status":"pronto","producao":"motion","descricao":"…",
   "quando_usar":["…"],"como_produzir":"…","identidades":["…"],"referencias":["…"]}'`.

## Identidades (perfis com cara própria)
`motor/recursos/identidades.json`: cores, fontes, logo, tom, selo e voz de cada perfil. O
modelo é o `_modelo` desse arquivo. Perfil novo: copie o `_modelo`, preencha e use
`--identidade <id>`; o mesmo formato sai com outra cara.

## Midiateca (sons, músicas e elementos em vídeo)
- Começa vazia (o repositório não distribui arquivos de terceiros). Baixe de fontes livres, cada uma com a
  sua licença (veja `motor/docs/licencas-do-acervo.md`): efeitos do Mixkit, animações Lottie e emojis 3D animados
  (Fluent, MIT) com `python3 -I motor/lib/fontes_livres.py mixkit|lottie|animado …`. No Remotion: `ANIMADOS`
  com `<AnimatedImage>` e `LOTTIES` com `@remotion/lottie` (depois de `midiateca.py remotion <projeto>`).
- Arquivos novos do usuário: solte em `motor/acervo/sons/sfx/`, `motor/acervo/sons/musicas/` ou
  `motor/acervo/video/` e rode `midiateca.py verificar` (cadastra, mede a duração); depois dê os usos:
  `midiateca.py novo <id> --tipo sfx --uso "revelacao,numero"` (atualiza o mesmo id).
- Para gerar depois: `midiateca.py novo <id> --tipo musica --uso … --prompt "…"` (fica `gerar`).
- **Música de Reels viral:** áudio em alta só pode entrar pelo app do Instagram, no orgânico. No arquivo
  renderizado e em anúncio, use a versão livre gerada no mesmo clima e BPM (campo `direitos`; guarde o link
  da original em `referencia`).
