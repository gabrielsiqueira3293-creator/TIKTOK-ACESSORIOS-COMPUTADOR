---
name: motor-orquestrador
description: >-
  Comando único do MOTOR DE SOCIAL MEDIA E CRIATIVOS (pesquisa viral, análise, modelagem, geração e
  aprendizado contínuo), genérico por nicho (motor/nichos/*.yaml). Recebe
  pedido livre e decide o caminho: pesquisa de mercado (trilho orgânico do Instagram, trilho pago da
  Biblioteca de Anúncios da Meta, ou os dois), pausa para o usuário escolher o que aprofundar (ou modo
  automático), análise, relatório de mercado em PDF, guia de modelagem em PDF, criativos e medição. Use
  SEMPRE que pedirem "o que viralizou essa semana", "pesquisa viral sobre X", "o que os concorrentes estão
  anunciando", "ofertas escalando", "quero um criativo sobre Y", "relatório da semana", "roda o motor",
  "pesquisa de anúncios", "o que está funcionando no nicho", ou pedirem ganchos/estruturas que funcionaram.
  As outras skills motor-* são etapas chamadas por esta.
---

# Motor de social media · orquestrador

O motor descobre o que viraliza num nicho (orgânico e anúncios), entende por quê, transforma em roteiros e
criativos para os nossos perfis e aprende com o resultado do que publicamos. Tudo fica em `motor/`
(código em `motor/lib/`, dados no resto) e é genérico: o nicho vem de `motor/nichos/<nicho>.yaml`
(variável `MOTOR_NICHO` ou o único YAML da pasta). Leia `motor/docs/arquitetura.md` uma vez para ver o mapa.

## 1. Entender o pedido (sem perguntar o que dá para deduzir)

| O usuário pede | Caminho |
|---|---|
| "me dá 10 ganchos de mito/verdade", "quais CTAs funcionaram" | só `motor-banco` (não raspa nada) |
| "o que viralizou essa semana sobre X", "pesquisa viral", "relatório da semana" | pesquisa completa (seção 2) |
| "o que os concorrentes estão anunciando", "ofertas escalando" | pesquisa só do trilho pago |
| "o que está bombando no Reels sobre X" | pesquisa só do trilho orgânico |
| "quero um criativo sobre Y" | `motor-banco` primeiro; com 3+ padrões bons sobre Y, pula a pesquisa e vai à seção 3; senão, pesquisa curta focada em Y |
| "como foram os nossos posts", "o que aprendemos" | `motor-aprendizado` |
| "monta a campanha", "sobe no Adson", "automação low ticket", JSON de campanha colado | `motor-campanha` |
| "quais pixels/contas eu tenho", "salva esse público", "kit do nicho" | `motor-recursos` |
| "faz esse vídeo igual a esse Reels", "novo formato de vídeo", "guarda esse som/música" | `motor-video` (com autorização prévia) |

Padrões: os dois trilhos, últimos 7 dias, pausa ligada (`pausa` do nicho). "Sem pausa", "automático" ou
execução agendada = modo automático (escolhe os `top_sugeridos` do ranking).

## 2. Pesquisa

```bash
ID=$(python3 motor/lib/execucao.py nova --tema "<pedido do usuário>" --trilhos ads,organico [--dias 7] [--pausa nao])
```
1. **Plano de busca:** `motor-tema` (tema livre → palavras-chave, hashtags, perfis, anunciantes) grava com
   `execucao.py plano`. Antes, `motor-banco` responde o que já se sabe.
2. **Coleta leve:** `motor-ads` e/ou `motor-organico`, sempre pela ponte `motor-manifold` (cache, limites,
   gasto). Ninguém chama o Manifold fora dela.
3. **Ranking:** `ranking_ads.py $ID` e `ranking_organico.py $ID`.
4. **Pausa** (se ligada): mostre em poucas linhas "achei N anúncios em M ofertas e K Reels; estes 8 parecem
   os melhores: …" com as tabelas curtas de `ranking_ads.md` e `ranking_organico.md` e pergunte quais
   aprofundar (AskUserQuestion com multiSelect, ou texto). Grave com
   `execucao.py escolher $ID --ads 1,3,5 --organico 2,4`. Modo automático: `--ads top4 --organico top4`.
5. **Coleta completa** só dos escolhidos (transcrições, páginas de oferta, comentários) — `motor-ads`,
   `motor-organico`.
6. **Notícias:** `motor-noticias`.
7. **Análise e modelagem:** `motor-analise` (uma ficha por item + a nossa versão) e
   `banco.py importar-analises $ID`.
8. **Entrega:** `motor-pdf` (relatório + guia), alertas (`alertas.py $ID`), commit e push, e no chat:
   o resumo em 5 linhas, os 2 PDFs (SendUserFile) e quantos créditos a execução gastou
   (`manifold.py gasto --execucao $ID`).

## 3. Produção (quando pedirem ou no modo automático, se o nicho mandar)

Para cada item do guia: `motor-criativos` (estático de anúncio com variações) ou `motor-ponte` (vídeo,
lâmina ou carrossel nas skills de produção). Toda peça nasce com código (`medicao.py novo`), e o código vai
no nome do arquivo e do anúncio — é por ele que o `motor-aprendizado` mede depois.
Com os criativos prontos, a `motor-campanha` monta a campanha completa (estrutura, copy, orçamento, regras)
e sobe no Adson pausada, com a aprovação do usuário.

## Regras que valem em todas as etapas

- **Dado medido × inferido:** nos relatórios, número coletado leva "medido"; conclusão nossa, "inferido";
  o que a plataforma não publica (salvamentos e compartilhamentos de terceiros; gasto e resultado de
  anúncio no Brasil), "indisponível". Nunca invente.
- **Modelar, não copiar:** a lógica da referência, com tema, números, texto e visual nossos. Nada de marca,
  logo, rosto, imagem ou frase literal de concorrente.
- **Números do produto** só da fonte verificável (seu site, a lei, o dado medido), nunca digitados; o selo do nicho (`selos` no YAML) onde as skills
  de produção exigem; `nunca_dizer` e `politica_meta` do nicho valem para todo texto gerado.
- **Crédito:** respeite `limites` do nicho; antes de cada etapa cara, `manifold.py orcamento --execucao $ID`.
- Tudo vai para o repositório (a máquina é apagada entre sessões): commit e push no fim de cada execução.
