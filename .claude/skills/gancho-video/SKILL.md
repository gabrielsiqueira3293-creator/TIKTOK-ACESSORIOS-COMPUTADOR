---
name: gancho-video
description: >-
  Cria, dá nota, produz, testa e guarda GANCHOS DE VÍDEO (os 3 primeiros segundos) para anúncio pago na Meta,
  Reels orgânico, Stories, YouTube Shorts e TikTok. SEMPRE pergunta primeiro a finalidade. Escreve 10 a 15 ganchos
  com as 4 camadas (fala, texto na tela, imagem e som) a partir de 31 fórmulas em português, dá nota com
  eliminatórias (saudação, preâmbulo, "pare de rolar", políticas da Meta), renderiza a abertura de 3 s em Remotion
  num catálogo de 6 aberturas (explosão de páginas, zoom no número, carimbo MITO, produto com cursor, pergunta
  digitada, antes × depois) com a marca e som, costura cada gancho no mesmo corpo para o teste A/B em −14 LUFS, mede
  a taxa de gancho e a retenção do teste e salva tudo no banco de ganchos DENTRO DO REPOSITÓRIO (ganchos/). Use
  SEMPRE que pedirem "gancho", "ganchos para vídeo", "abertura do vídeo", "primeiros 3 segundos", "hook", "teste de
  ganchos", "qual gancho ganhou", "melhora esse gancho" ou "faz variações de gancho para esse vídeo".
---

# Ganchos de vídeo

O gancho são os 3 primeiros segundos, em 4 camadas que trabalham juntas: **fala**, **texto na tela**,
**imagem** (o que se mexe) e **som**. Esta skill cuida do gancho do começo ao fim: escreve, dá nota, produz a
abertura, monta o teste, mede e guarda o aprendizado **no repositório**, para cada uso ficar melhor que o anterior.

Pastas da skill: `references/formulas.json` (31 fórmulas), `references/finalidades.json` (regras por uso),
`references/aberturas.md` (o catálogo), `references/termos-motion.md` (acabamento), `scripts/` (nota, banco, costura, medição), `assets/projeto/` (Remotion).
Abaixo, `$G` = pasta desta skill.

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

Nos 3 s do gancho valem sobretudo: split text no tempo da fala, círculo na palavra-dor, rastro no que entra rápido,
pullback quando a abertura começa num detalhe, grão por cima. Peças prontas em `assets/projeto/src/acabamento.tsx`.
O gancho do molde "glossário animado" (fórmula `glossario`) está em `references/formulas.json`.

Quando o vídeo não tem interface para mostrar e o texto é a cena, siga a dinâmica tipográfica (§7 da referência): frase
centrada no terço de cima, palavra por palavra nascendo cinza e assentando na cor, uma palavra por frase em serifa
itálica maior, troca de tema escuro ↔ claro por desfoque e um objeto que demonstra o verbo de cada item.

## 1. SEMPRE perguntar a finalidade primeiro

Antes de escrever qualquer gancho, pergunte com AskUserQuestion, mesmo que o pedido pareça óbvio:
**"Para qual finalidade é o gancho?"** com as opções Anúncio pago (Meta) · Reels orgânico · Stories ·
YouTube Shorts / TikTok, e "outro" (que vem sozinho). Na mesma pergunta, se faltar, pergunte o tema/produto.
Com "outro", pergunte onde o vídeo vai passar, se tem som e quanto tempo a pessoa tem para decidir.
A finalidade muda tudo: som ligado ou não, tamanho da fala, área livre da tela, loop, peso da nota.
Leia as regras dela em `references/finalidades.json` antes de escrever.

## 2. Abrir a sessão no banco do repositório

```bash
python3 $G/scripts/ganchos.py sessao --finalidade <anuncio|reels|stories|shorts|outro> --tema "<tema>" [--projeto X] [--outro "onde passa"]
```
O banco fica em `ganchos/` na raiz do repositório em que você está trabalhando (`banco.jsonl`, `sessoes/`,
`testes/`, `README.md` com o índice). Antes de escrever, veja o que já ganhou nessa finalidade:
`python3 $G/scripts/ganchos.py buscar --finalidade <f> --status vencedor` (e `--texto` com o tema). Se o
motor-viral estiver instalado, `motor/lib/banco.py buscar --tipo gancho` traz os ganchos de referência do nicho.

## 3. Escrever 10 a 15 ganchos

Use as fórmulas de `references/formulas.json` que servem à finalidade (`finalidades`), pelo menos 5 fórmulas
diferentes, e a fórmula dos vencedores do banco. Cada gancho tem as 4 camadas:
- **fala:** até o limite da finalidade (anúncio ~9 palavras); começa pelo assunto, número ou público;
- **texto na tela:** até 7–8 palavras; no anúncio, ele carrega o gancho sozinho (a maioria assiste sem som);
- **imagem:** uma das 6 aberturas + o que entra nela (o print do produto, o número, a crença do carimbo);
- **som:** o efeito da abertura (já vem com ela) e, se houver, a narração.
Use números reais com fonte (ou exemplo marcado como ilustrativo), as palavras do público (comentários,
reclamações) e respeite o campo `alerta` da fórmula. Grave em `propostas.json`:
`[{"fala","texto_tela","formula","abertura","som","imagem","variante"}]` e rode
```bash
python3 $G/scripts/ganchos.py adicionar --sessao <sessão> --arquivo propostas.json
```
Ele calcula a nota (`scripts/nota.py`) e grava no banco. Reescreva todo gancho com ELIMINATÓRIA e os FRACOS
(o motivo vem junto). Mostre à pessoa os 5 melhores numa tabela (nota, fala, texto na tela, abertura) e
pergunte quais produzir (AskUserQuestion, multiSelect). `ganchos.py status <ids> --para aprovado`.
A nota derruba gancho fraco; ela NÃO escolhe o vencedor entre dois bons. Diga isso: quem escolhe é o teste.

## 4. Produzir a abertura (Remotion)

Uma vez por projeto: `cp -r $G/assets/projeto <pasta>/gancho-video && cd <pasta>/gancho-video && npm install`.
Monte `ganchos.json` (um item por gancho aprovado, `id` = o id do banco, ex.: `G0007`; campos em
`references/aberturas.md`) e:
```bash
node scripts/render.mjs ganchos.json --saida out [--marca <marca.json>]
```
Sai `out/<id>.mp4` (3 s, com som) e `out/<id>.png` (capa). `--marca` aceita o `marca.json` do lowticket-clone
ou o `src/marca.json` do projeto. Confira cada um: extraia quadros em 0,3 s, 1,5 s e 2,8 s
(`ffmpeg -ss 1.5 -i out/G0007.mp4 -frames:v 1 q.png`) e olhe texto cortado, palavra escondida pela interface do
app, contraste. Narração (ElevenLabs, voz aprovada pela pessoa): passe em `voz`. Vídeo gravado em vez de
abertura animada (pessoa falando para a câmera, Higgsfield): escreva o roteiro dos 3 s com as 4 camadas e grave;
o resto do processo é igual. `ganchos.py status <ids> --para produzido --arquivo out/<id>.mp4`.

## 5. Montar o teste (anúncio) ou publicar (orgânico)

- **Anúncio:** o MESMO corpo com 3 a 5 ganchos:
  ```bash
  python3 $G/scripts/costurar.py --corpo corpo.mp4 --ganchos out/G0007.mp4 out/G0008.mp4 out/G0009.mp4 \
          --codigo <produto>-v<N> --saida variantes [--cortar-inicio 3] [--formato 9x16]
  ```
  Nome de cada anúncio no Gerenciador = nome do arquivo (`<codigo>-gancho-A`). Um conjunto por gancho, mesma
  verba (ABO), mesmo público. `ganchos.py status <ids> --para no-ar`.
- **Reels, Stories, Shorts/TikTok:** um gancho por post; a última frase do vídeo devolve para a primeira
  (loop). Anote o id do gancho na legenda interna do post (ou no calendário) para medir depois.

## 6. Medir e aprender

Depois de ~3 dias ou 1.000 impressões por variante:
- **Windsor** (conector `facebook`): `get_data` com `ad_name`, `impressions`, `video_plays_3s` (ou o campo de
  reproduções de 3 s que o `get_fields` listar), `video_thruplay_watched`, `spend` e compras, filtrando pelo
  código; salve em CSV. **Adson:** `get_metrics` do período. **Sem conector:** a pessoa exporta a tabela do
  Gerenciador (colunas: nome do anúncio, impressões, reproduções de 3 s, ThruPlays, valor usado, compras).
```bash
python3 $G/scripts/medir.py metricas.csv --variantes variantes/variantes.json --gravar
```
Ele calcula taxa de gancho, retenção e CPA, só declara vencedor com diferença significativa, grava no banco
(`vencedor`/`perdedor`) e o relatório em `ganchos/testes/<codigo>.md`. Orgânico: anote à mão com
`ganchos.py resultado <id> --impressoes <alcance> --plays3s <visualizações além de 3 s>` (Insights do Reels /
YouTube Studio). Se o motor-viral estiver instalado, leve os vencedores para o banco dele:
`ganchos.py exportar-motor --status vencedor > v.json && python3 motor/lib/banco.py adicionar --arquivo v.json`.

## 7. Salvar no repositório

O banco já está em `ganchos/`. Ao fim de cada uso, commit com os ganchos e os relatórios
(`git add ganchos/ && git commit -m "Ganchos: <tema> (<finalidade>)"`) e push quando a pessoa pedir ou quando
o projeto já sobe tudo por padrão. Vídeos renderizados ficam fora do banco (só o caminho em `arquivos`), a não
ser que a pessoa peça para versionar os mp4.

## Regras que não mudam
- Nada de gancho que promete o que o corpo não entrega (sobe a taxa de gancho e afunda a conversão).
- Número com fonte ou marcado como exemplo; preço real; data real em contagem regressiva.
- Anúncio: sem afirmar característica pessoal sensível de quem assiste, sem promessa de ganho, sem antes e depois
  de corpo. Tema social (imposto, política, saúde): conta autorizada para temas sociais.
- Sem copiar o gancho de outra pessoa palavra por palavra: modele a fórmula, troque o conteúdo.
