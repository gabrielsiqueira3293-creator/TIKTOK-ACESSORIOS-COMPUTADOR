---
name: motor-organico
description: >-
  Trilho orgânico do motor de social media (Instagram): descobre e classifica perfis do nicho, puxa os
  Reels recentes com métricas e calcula o índice de viralização relativo ao tamanho do perfil (views ÷
  mediana do próprio perfil e views ÷ seguidores), para não premiar só perfil grande; diz quais perfis
  vale seguir e, depois da pausa, puxa a fala e os comentários dos escolhidos. Use para "o que está
  bombando no Reels sobre X", "quais perfis do nicho estão performando", "quem vale seguir", ou como
  etapa do motor-orquestrador.
---

# Trilho orgânico

Toda chamada passa pela `motor-manifold`. `$ID` é a execução.

## Coleta leve
1. **Perfis** do plano: `instagram_get_profile` `{"handle":"x"}` (seguidores e contas relacionadas; cache
   de 72 h, então perfil repetido na semana sai de graça).
2. **Reels**: `instagram_get_reels` `{"handle":"x"}` — 1 página (12 Reels) por perfil
   (`limites.paginas_reels_por_perfil`). Os primeiros podem ser Reels fixados antigos: o ranking filtra
   pelo período.
3. **Descoberta** (opcional, se sobrar orçamento): `instagram_search_posts` `{"query":"<hashtag>","since":"week"}`
   e as contas `related` dos perfis. Autor novo com Reels forte entra em `perfis_candidatos` do nicho
   (sugira ao usuário; não edite o YAML sem avisar).
4. `python3 motor/lib/ranking_organico.py $ID` → `reels.csv`, `perfis.csv`, `ranking_organico.md` e o
   histórico de seguidores (para o alerta de crescimento).

O índice usa só o que é medido: views, curtidas, comentários, seguidores. Salvamentos e
compartilhamentos de terceiros são "indisponível" — nunca estime.

## Pausa
Mostre `ranking_organico.md` (top 8) e pergunte; grave com `execucao.py escolher $ID --organico 1,3`.

## Coleta completa (só os escolhidos)
1. **Fala**: `instagram_get_transcript` `{"url":"https://www.instagram.com/reel/COD/"}` (1 crédito, cache de
   30 dias).
2. **Comentários** dos 1–3 maiores (`limites.comentarios_max`): `instagram_get_comments` `{"url": …}` —
   servem para inferir o público ("quem comenta e pede o quê").
3. **Áudio**: vem em `instagram_get_post` (1 crédito, `/p/COD/`) se a análise precisar.
4. **Vídeo**: o Manifold não entrega o arquivo. Se o usuário gravar a tela do Reels e subir em
   `motor/execucoes/$ID/videos/<codigo>.mp4`, a `motor-analise` faz a análise visual cena a cena.

## Perfis para seguir
`perfis.csv` marca `seguir = sim` quando o perfil tem Reels fora da curva e views por seguidor acima da
mediana do conjunto. No relatório, explique o porquê com os números.
