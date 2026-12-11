---
name: motor-aprendizado
description: >-
  O que faz o motor de social media aprender e rodar sozinho: mede os NOSSOS posts e anúncios (Windsor:
  Instagram; Adson: Meta Ads) D+7, liga cada resultado ao código de origem, gera o relatório de aprendizado
  (o que funcionou nos concorrentes × conosco, ganchos e estruturas que venceram e falharam), sobe ou desce
  a prioridade dos padrões no banco, dispara os alertas (anúncio de concorrente 30+ dias no ar, perfil
  crescendo rápido, assunto que disparou) e cuida do agendamento semanal. Use para "como foram os nossos
  posts", "o que aprendemos", "relatório de aprendizado", "agenda o motor toda segunda", "alertas".
---

# Medição, aprendizado, alertas e agenda

## 1. Puxar os nossos resultados
- **Instagram (Windsor)**: `get_data` com connector `instagram`, conta do seu perfil
  (id em `motor/recursos/instagram.json`, criado por `python3 motor/lib/recursos.py sincronizar-adson`
  (veja a `motor-recursos`); se ele ainda não existir, use `perfis_meus.principal` no YAML), últimos 30 dias, campos `media_id, media_permalink, timestamp, media_type,
  media_views, media_reach, media_like_count, media_comments_count, media_shares, media_saved,
  media_reel_avg_watch_time, media_reel_skip_rate`. Salve a resposta (arquivo que o Claude Code gravar, ou
  escreva o JSON) e rode `python3 motor/lib/medicao.py importar-instagram <arquivo>`.
  O cache do Windsor no plano atual não atualiza sob demanda: use `force_refresh` só se o plano permitir.
- **Anúncios (Adson)**: carregue `mcp__CLAUDE_ADSON__get_metrics` (ToolSearch), peça métricas por anúncio
  do período (impressões, cliques, CTR, gasto, compras/resultados, CPA), salve e rode
  `medicao.py importar-ads <arquivo>`. Se o usuário ligar o Meta Ads no Windsor (`facebook`), dá para usar
  o Windsor no lugar — mesmo comando.
- Posts publicados pelas tarefas agendadas devolvem o media_id: registre com
  `medicao.py registrar <codigo> --canal instagram --identificador <media_id>`.

## 2. Aprender
```bash
python3 motor/lib/aprendizado.py rodar --dias 7
```
Consolida (índice = nosso resultado ÷ nossa mediana: views no Instagram, CTR nos anúncios), aplica cada
código maduro uma vez ao banco (`meu.media_indice` → `prioridade`) e escreve
`motor/resultados/aprendizado-AAAA-MM-DD.md` (venceram, falharam, concorrente × nós, próximas prioridades).
Mostre ao usuário o resumo e mande o arquivo.

## 3. Alertas
`python3 motor/lib/alertas.py $ID` depois de cada pesquisa: anúncios 30+ dias no ar (🆕 = entrou no radar
agora), perfis crescendo 20%+ (precisa de 2 medições com 6+ dias), notícias com `ALERTA:` em
`noticias.md`. Limites em `alertas` do nicho.

## 4. Agenda semanal
Uma tarefa agendada (create_trigger, `create_new_session_on_fire: true`, connectors `["manifold"]`,
cron `CRON_TZ=America/Sao_Paulo 41 7 * * 1`) com o prompt:
"Rode o motor de social media no modo automático: skill motor-orquestrador, nicho <seu-nicho>,
'o que viralizou essa semana sobre <seu tema>', os dois trilhos, sem pausa. Depois rode o
motor-aprendizado (medição D+7, aprendizado, alertas). Commit e push na branch do motor e me mande os
2 PDFs, o aprendizado e os alertas." Antes de criar, confirme com o usuário o dia, a hora e o gasto
(~50 créditos/semana). Se a branch do motor ainda não estiver na principal, o prompt manda fazer checkout
dela primeiro.
