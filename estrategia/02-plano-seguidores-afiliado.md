# Plano: do zero a afiliado do TikTok Shop no nicho de setup

Meta 1: **1.000 seguidores** (libera o afiliado em piloto de 30 dias).
Meta 2: **2.000 seguidores** (tira os limites do piloto).
Requisitos e fontes em [01-pesquisa-produtos.md](01-pesquisa-produtos.md#2-requisitos-para-virar-afiliado-brasil);
confira no TikTok Studio antes de começar.

Prazo: não há dado confiável de "quantos dias leva". O plano abaixo é de 30 dias para a meta 1 e 30 para a
meta 2, e é **inferido** da prática do nicho, não uma promessa. A régua é a seção 6: o que os números da sua
conta mostrarem manda mais que este calendário.

## 1. A ideia central

**Views não viram seguidores sozinhas. Série vira.** Vídeo solto de "achadinho" dá view e a pessoa vai embora.
Quem segue é quem quer ver o próximo capítulo. Por isso o perfil inteiro gira em torno de uma série:

> **"Montando o setup dos sonhos gastando pouco"**: a sua mesa real, começando feia, melhorando item por item,
> com o valor gasto acumulado na tela (R$ 0 → R$ 90 → R$ 210…).

Cada item novo vira de 3 a 5 vídeos (antes × depois, teste, som, "valeu ou não", erro). Quando o afiliado
liberar, esses mesmos itens viram o carrinho amarelo, e a audiência já confia nas suas escolhas.

## 2. Perfil (dia 0)

- **Nome:** curto e com a palavra setup (ex.: "Setup de R$ 500", "Setup do <seu nome>"). Escolha você.
- **Bio:** promessa da série em 1 linha + "parte nova todo dia". Ex.: *Montando o setup dos sonhos gastando
  pouco · parte nova todo dia*.
- **Foto:** a mesa (ou você na mesa) com luz ligada.
- **Conta pessoal** (afiliado é pessoa física com CPF; conta Business limita músicas).
- **3 vídeos fixados** assim que existirem: o "antes" (parte 1), o melhor antes × depois e o "quanto já gastei".

## 3. Pilares e mistura

| Pilar | % dos vídeos | Formato (estrutura do banco) | Gancho típico (fórmula) |
|---|---|---|---|
| **Série da mesa** (capítulo novo) | 35% | antes-depois | antes-depois, continua, reveal |
| **Som e luz** (ASMR de teclado, luz ligando, clique magnético) | 20% | tela-produto | tela-produto, desafio |
| **Vale a pena?** (barato × caro, teste honesto) | 20% | comparacao / estudo-de-caso | comparacao, preco, polemica |
| **Erro de setup** (altura do monitor, cabo, postura, compra errada) | 15% | explicacao-unica / lista | erro-caro, aviso, lista |
| **Comunidade** (avaliar setup de seguidor, responder comentário) | 10% | pergunta-resposta | endereco, humor |

## 4. Cadência

- **2 vídeos por dia** nos 30 primeiros dias (1 da série + 1 de outro pilar). Mais volume = mais testes de
  gancho; abaixo de 1/dia o aprendizado fica lento. (inferido)
- **Horários:** comece testando 12h, 19h e 21h. Depois de 7 dias, use o horário que o TikTok Studio mostrar
  em "Seguidores → horários de atividade".
- **Duração:** 12–30 s. A série pode ir a 45 s. Loop: a última frase puxa a primeira.
- **Grave em lote:** 1 sessão de 2 h por semana gera os 14 vídeos (luz da noite filma melhor setup).
- **Responder comentários com vídeo** todos os dias nos primeiros 30 min de cada post.

## 5. Calendário (fases)

### Dias 1–7: arrancar a série
- D1: **Parte 1, o "antes"** (a mesa feia, honesta, com "vou transformar isso com R$ X; me segue pra ver").
- D2–D7: 1 item novo da lista de início (barra de luz, desk mat, cabos, suporte) por capítulo, + vídeos de
  som/luz e "vale a pena?" do mesmo item.
- Comprar os itens 3, 4, 5 e 6 da [lista de produtos](01-pesquisa-produtos.md#3-lista-de-produtos-para-o-perfil-por-prioridade).

### Dias 8–21: dobrar o que funcionou
- Toda segunda: olhar a régua (seção 6). Vídeo "fora da curva" → 3 variações em 48 h (mesmo corpo, gancho
  novo; outra cena com o mesmo gancho; versão "parte 2").
- Entram teclado e fone (vídeos de som: o pilar que mais engaja em periférico).
- Começa o pilar "comunidade": "manda o seu setup nos comentários que eu avalio".

### Dias 22–30: preparar a venda
- Ao bater 1.000: ativar afiliado no TikTok Studio, escolher no marketplace os **mesmos itens que já
  apareceram** na série (ou o equivalente mais próximo) e anotar preço/comissão em
  `estrategia/produtos-monitorados.csv`.
- Abaixo de 1.000, testar o Linkshare se aparecer para você.
- Regra 70/30: 7 de cada 10 vídeos continuam sem venda; 3 levam carrinho.

### Dias 31–60: rumo a 2.000 e às primeiras vendas
- Vídeo com carrinho = produto **igual** ao do link, preço "do dia", benefício mostrado (não dito).
- Primeira **live** quando passar de 1.000 e tiver 5+ produtos na vitrine (o TikTok Shop está empurrando
  lives e promoções relâmpago): "montando o setup ao vivo".
- Datas de campanha do TikTok Shop (Black Friday vai até 12/12/2026; depois Natal, volta às aulas): fazer
  vídeo de "kit" (ex.: "setup completo até R$ 300") nesses dias.

## 6. A régua (como saber o que funciona)

Por vídeo, anote no `estrategia/registro-videos.csv` (código `ST-AAAA-MM-org-NNN`, gancho usado, views,
% que assistiu até o fim, novos seguidores, cliques no produto quando houver).

- **Índice do vídeo** = views ÷ mediana das views dos seus últimos 10 vídeos (é a lógica do
  `ranking_organico` do motor, aplicada à sua conta).
- **≥ 3×**: vencedor. 3 variações em 48 h e o gancho vai para o banco (`banco.py resultado`).
- **< 0,5×** em 2 vídeos seguidos do mesmo pilar: troca o gancho, não o pilar.
- **Seguidores por 1.000 views**: a métrica que importa para a meta. A série tem que ganhar dos avulsos; se
  não ganhar, o "parte 1/2/3" não está claro na tela.

## 7. O que derruba a conta (evitar)

- Repostar vídeo do vendedor ou de outro criador (conteúdo não original perde distribuição).
- Mandar para Shopee/Mercado Livre na bio ou no vídeo antes do afiliado: a meta aqui é seguidor, não clique
  para fora. (inferido)
- Prometer saúde ("acaba com a dor nas costas"), chamar réplica de "original", preço que não é o do dia.
  A lista completa está em `nunca_dizer` no `motor/nichos/setup-tiktok.yaml`.
- Sumir: o requisito pede post recente; e a série perde força com buracos.
