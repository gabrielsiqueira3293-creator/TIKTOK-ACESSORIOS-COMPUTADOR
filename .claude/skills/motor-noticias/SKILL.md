---
name: motor-noticias
description: >-
  Notícias e assuntos em alta do nicho para o motor de social media: o que saiu na semana (lei, decisão,
  prazo, polêmica) que explica a demanda e o timing do que viralizou, e o alerta de assunto que disparou.
  Usa busca na web (não gasta crédito do Manifold). Use como etapa do motor-orquestrador ou quando pedirem
  "o que está em alta sobre X", "notícias da semana do nicho".
---

# Notícias e tendências

Saída: `motor/execucoes/$ID/noticias.md` (o PDF e os alertas leem este arquivo).

1. Busque na web (WebSearch, modo standard, várias buscas na mesma vez): "<tema do nicho> <mês e ano>",
   "<palavra-chave principal> hoje", e 1 busca por item que estourou ("<assunto do Reels> notícia").
2. Fique só com o que é da semana (ou do período da execução) e de fonte jornalística ou oficial. Para
   fato de lei ou regra confira na fonte oficial do nicho (`fontes_oficiais` no YAML).
3. Escreva `noticias.md`:
   ```markdown
   ## O que saiu na semana
   - **<data>** · <título curto> · <fonte> — <1 linha: por que importa para o nicho> ([link](url))
   ## Assuntos em alta
   - <assunto>: <evidência — quantas matérias, se aparece nos Reels/anúncios que estouraram>
   ALERTA: <assunto> disparou — <motivo em 1 linha>     (só quando há pico claro: notícia nova + vários Reels/anúncios)
   ```
4. Na análise de cada item, a `motor-analise` liga o "quando viralizou" à notícia daqui (data e link).
   Notícia é contexto: marque como inferência a ligação "viralizou por causa de".
