# Como funciona, em uma página

Os vídeos têm **só mãos e o produto funcionando**, gerados por IA a partir das **fotos reais do anúncio**, sempre na mesma mesa.
O acabamento é o do próprio TikTok: texto em caixa branca, seta, preço do dia e "toca no carrinho". O crédito de IA
só é gasto **depois** de o plano passar por uma conferência automática, para não pagar por cena que vai para o lixo.

<div class="fluxo">
<div class="fase">Preparação · uma vez por produto</div>
<div class="passos">
<div class="passo"><b>1</b>Escolher o produto</div>
<div class="passo"><b>2</b>Preencher a ficha</div>
<div class="passo"><b>3</b>Imagem da mesa<small>uma vez só no perfil</small></div>
<div class="passo"><b>4</b>Escrever o roteiro</div>
</div>
<div class="fase">Produção · cada vídeo</div>
<div class="passos">
<div class="passo"><b>5</b>Plano e conferência das regras</div>
<div class="passo credito"><b>6</b>Gerar imagens e vídeos<small>único passo que gasta crédito</small></div>
<div class="passo"><b>7</b>Conferir física e produto</div>
<div class="passo"><b>8</b>Montar 3 versões</div>
</div>
<div class="fase">Publicação · cada vídeo</div>
<div class="passos">
<div class="passo"><b>9</b>Postar com rótulo de IA</div>
<div class="passo"><b>10</b>Medir e repetir o que funcionou</div>
</div>
<p class="legenda-fluxo"><span class="q"></span> não gasta crédito &nbsp; <span class="q credito"></span> gasta crédito (Higgsfield ou outra ferramenta)</p>
</div>

**Quem faz o quê.** Você escolhe o produto, baixa as fotos, aprova as imagens e posta. Os comandos e a conferência ficam
comigo (Claude), e a geração só roda quando você mandar.

# As 5 regras que não mudam

| Regra | Por quê |
|---|---|
| **Marcar "conteúdo gerado por IA"** em todo vídeo | o TikTok pede o rótulo em conteúdo realista feito por IA; vídeo sem rótulo pode perder alcance ou ser removido |
| **O produto do vídeo é o do anúncio** | as fotos reais vão como referência em toda geração, e a cena só mostra o que a ficha diz que ele faz. O TikTok Shop pune produto diferente do link |
| **Nada de depoimento** | a conta não usou o produto, então nunca "comprei", "uso há meses" ou "mudou minha mesa". O texto é de apresentação: "isso deveria vir junto com todo monitor" |
| **Sem repost, logo, rosto ou tela com texto** | conteúdo copiado perde alcance; logo de marca alheia dá problema; a IA "derrete" texto de tela |
| **Preço só o do dia** | conferido no anúncio no dia da postagem e mostrado só na versão "carrinho" |

# Passo a passo {.quebra}

## 1 · Escolher o produto

Use a lista por prioridade da pesquisa (estrategia/01). Bons produtos para UGC de mãos são os que **mostram o resultado
em 2 segundos**: acende, encaixa, organiza, muda de cor. Pegue o **link de afiliado** e baixe **3 a 5 fotos do anúncio**
(frente, detalhe do botão ou encaixe, produto em uso).

**Você entrega:** link e fotos. As fotos ficam em `ugc-ia/produtos/fotos/` e não vão para o GitHub (são do vendedor).

## 2 · Preencher a ficha do produto

A ficha (`ugc-ia/produtos/<produto>.yaml`) é a **única fonte** do que o vídeo pode mostrar e dizer. Tudo sai do anúncio:

| Campo | Exemplo (barra de luz) |
|---|---|
| aparência | preta fosca, alumínio, presilha no topo do monitor, cabo USB, botão na ponta |
| descrição em inglês | a mesma aparência, escrita olhando as fotos (vai direto para a IA) |
| funções | prende sem parafuso · acende iluminando o teclado · não reflete na tela · muda de quente para fria |
| não mostrar | logo, tela com texto, controle sem fio (se o modelo não tiver) |
| nunca dizer | "original", depoimento, promessa de saúde ("protege a vista") |
| preço do dia | só o que está no anúncio no dia; vazio = não mostra preço |

## 3 · Imagem da mesa (uma vez só)

Todo vídeo do perfil acontece **na mesma mesa, com as mesmas mãos**: mesa de carvalho claro, parede off-white,
luz da janela à esquerda, monitor e teclado sem logo, planta e caneca cinza. As mãos têm pele média, unha curta e moletom cinza.
É isso que faz o perfil ser reconhecido, e a mesma imagem serve de referência para todas as cenas.
O texto para gerar está em `ugc-ia/cenario/biblia.md`. Gere uma versão de dia e uma de noite, escolha e guarde.

## 4 · Escrever o roteiro

<p class="junto">Escolha um dos 6 formatos e escreva <b>4 a 6 cenas de 2 a 3 segundos</b>, uma ação por cena:</p>

| Formato | Ideia |
|---|---|
| F1 · Demo de função | uma função por cena, do clique ao resultado |
| F2 · Antes × depois | mesa bagunçada ou escura → resolvida |
| F3 · Problema → solução | mostra a dor (fio, reflexo, pulso) e o produto resolvendo |
| F4 · Comparação | com e sem o produto, lado a lado |
| F5 · Uso inesperado | um jeito de usar que ninguém espera |
| F6 · Detalhe ASMR | close no som e no encaixe, sem texto |

Cada cena tem a **ação** (em português, para você ler), o **primeiro quadro** (a imagem parada), o **movimento**
(texto para a IA), a **função da ficha** que ela prova e, quando a mão toca algo, o **instante do toque**, que serve
para o som e para a conferência. O roteiro também traz **3 ganchos** e as duas chamadas finais (série e carrinho).

<p class="junto"><b>Exemplo, barra de luz (F1, 14,5 s):</b></p>

| Cena | Tempo | O que acontece | Prova | Som |
|---|---|---|---|---|
| 01 | 3 s | quarto escuro; o dedo aperta o botão e a luz acende sobre o teclado | acende iluminando o teclado | botão no toque |
| 02 | 3 s | as duas mãos encaixam a barra no topo do monitor | prende sem parafuso | clique no encaixe |
| 03 | 3 s | close: a luz cai no teclado e não reflete na tela | não reflete na tela | seta amarela |
| 04 | 3 s | o dedo desliza no controle e a luz vai de quente para fria | muda de quente para fria | botão macio |
| 05 | 2,5 s | plano aberto da mesa iluminada, a mão sai do quadro | (fechamento) | |

Ganchos: **A** "isso deveria vir junto com todo monitor" · **B** "setup escuro? 1 clique resolve" · **C** "menos de R$ …"
(só entra quando houver o preço do dia).

## 5 · Plano e conferência das regras (sem crédito)

Eu rodo o plano e você recebe um documento (`plano.md`) com **cada texto pronto para colar na IA**: a imagem do primeiro
quadro e o vídeo de cada cena, já com a mesa, as mãos, o produto e as proibições. Antes disso, ele **trava**:

- cena mostrando função que não está na ficha (a IA inventaria algo que o produto talvez não faça);
- gancho ou chamada com depoimento ("comprei") ou termo proibido ("garantido", "protege a vista", "original");

e **avisa** o que falta: fotos do produto, imagem da mesa, campo ainda "CONFERIR", preço para o gancho C.
**Só seguimos para o passo 6 quando o plano sai sem erro.**

## 6 · Gerar (o único passo que gasta crédito)

Para cada cena, em duas etapas:

1. **Imagem do primeiro quadro**, com a imagem da mesa e as fotos do produto como referência. Você olha e aprova:
   o produto está igual ao anúncio? As mãos estão certas? Tem logo ou texto? A imagem custa bem menos que o vídeo,
   então o erro é pego aqui.
2. **Vídeo a partir da imagem aprovada**, com o texto do movimento.

O exemplo da barra de luz dá **5 imagens + 5 vídeos**, mais a imagem da mesa uma única vez. A ferramenta mostra o custo
em crédito antes de confirmar. Os ganchos A, B e C **não custam nada a mais**, porque o texto entra só na montagem.

## 7 · Conferir física e produto (sem crédito)

Eu confiro cada cena gerada: formato vertical, resolução 1080×1920 (se vier menor, avisa para aumentar), duração e quadros por segundo.
Também tiro **folhas de quadros** no começo, no toque, logo depois do toque, no meio e no fim. Você olha cada folha contra esta lista:

- o produto é igual às fotos em todos os quadros (forma, cor, botões, tamanho perto do teclado);
- as mãos têm 5 dedos, a mesma pele e unha em todas as cenas, e o braço sai pela borda de baixo;
- nada flutua (produto apoiado, cabo com peso, sombra encostando);
- nada se mexe sozinho: só se move o que a mão toca;
- o dedo encosta no botão no instante em que a luz acende;
- nada atravessa nada;
- luz e sombra na direção certa, e a tela sem texto legível nem logo;
- a mesa igual à da imagem mestre, sem objeto novo.

Achou erro? A cena é gerada de novo, a partir da mesma imagem e com o texto corrigido. **Vídeo com erro de física ou
produto diferente do anúncio não vai para o ar**: é o que mais denuncia "vídeo de IA" e derruba a retenção.

## 8 · Montar 3 versões (sem crédito)

<p class="junto">A montagem junta as cenas em <b>corte seco</b> e põe o acabamento nativo do TikTok:</p>

<div class="telas">
<figure><img src="pdf/telas/tela-0.png"><figcaption>Gancho em caixa branca desde o primeiro quadro</figcaption></figure>
<figure><img src="pdf/telas/tela-225.png"><figcaption>Seta amarela no detalhe que prova a função</figcaption></figure>
<figure><img src="pdf/telas/tela-420.png"><figcaption>Versão carrinho: preço do dia e seta para o carrinho</figcaption></figure>
</div>

*Prévia com quadros provisórios (as cenas ainda não foram geradas). O preço é ilustrativo.*

- O **áudio da IA fica mudo**, porque costuma sair com chiado e voz inventada. Entra **som de verdade** (clique, botão, tecla) no instante do toque, de uma biblioteca de uso livre.
- **3 ganchos × 2 finais**: a versão **série** ("segue pra ver o próximo achado da mesa") serve para ganhar seguidor, e a versão **carrinho** traz o preço e a seta para o carrinho e serve para vender.
- A **música** entra pelo app do TikTok, que tem as músicas liberadas para uso comercial.

## 9 · Postar

- Ativar **"conteúdo gerado por IA"** nas opções da postagem.
- Ancorar o produto (link de afiliado) quando a conta já tiver liberação. Antes disso, use a versão série.
- Legenda curta, sem cara de IA (skills `ig-caption` e `ig-human`), com "preço do dia" se mostrar preço.
- Quem perguntar "é IA?" nos comentários recebe uma resposta transparente: sim, o produto é real e o link é o do anúncio (skill `ig-reply`).

## 10 · Medir e repetir

Cada vídeo vira uma linha no registro de vídeos (`estrategia/registro-videos.csv`), com o tipo `ugc-ia` e o rótulo de IA marcado.
A régua é a do plano de seguidores. **Índice = views ÷ mediana dos últimos 10 vídeos.** Se o índice passar de 3×, faça 3 variações
em até 48 horas **sem gerar nada de novo**: troque o gancho, a ordem das cenas ou a chamada final.

# Custos e como economizar

| Onde | Como economiza |
|---|---|
| Imagem da mesa | gerada uma vez e usada em todos os vídeos |
| Imagem antes do vídeo | o erro é pego na imagem, que é mais barata |
| Conferência antes de gerar | o plano recusa cena com função inventada ou texto proibido |
| Ganchos e finais | 6 versões de cada vídeo pelo custo de uma |
| Vídeo vencedor | as variações reaproveitam as cenas já geradas |
| Banco de cenas | cenas aprovadas ficam guardadas e montam outros formatos do mesmo produto |

# O que fazemos melhor que as referências

| Nas referências | Aqui |
|---|---|
| cada vídeo num cenário diferente | mesa e mãos fixas: o perfil é reconhecível |
| IA inventou logo de marca de tênis | fotos reais + "não mostrar" + função conferida contra a ficha |
| um gancho só, às vezes nenhum | 3 ganchos testáveis sem custo |
| áudio da IA ou sem som do produto | som real no instante do toque |
| 576×1024 (repost), vinheta de download | 1080×1920 limpo |
| sem preço nem chamada | versão série e versão carrinho |
| vídeo de IA sem rótulo | rótulo de IA em todos |

# Próximos passos

1. **Você escolhe o primeiro produto** e me manda o link e as fotos do anúncio.
2. Eu preencho a ficha e o roteiro e rodo o plano, que precisa sair sem erro.
3. Geramos a imagem da mesa e, com a sua aprovação, as cenas. Daí em diante entram a conferência, a montagem das 6 versões e a postagem.
4. Quando chegar a primeira **amostra grátis** (o afiliado pode pedir ao vendedor), gravamos 1 cena de verdade e
   misturamos com a IA. Vídeo 100% IA tende a ser tratado com mais cautela pela plataforma, e a série gravada mantém a identidade do perfil.

<p class="rodape-doc">Arquivos no repositório: <code>ugc-ia/</code> (ficha, mesa, formatos, roteiros, plano e conferência) e <code>videos/</code> (montagem).
O guia técnico com os comandos está em <code>ugc-ia/README.md</code>.</p>
