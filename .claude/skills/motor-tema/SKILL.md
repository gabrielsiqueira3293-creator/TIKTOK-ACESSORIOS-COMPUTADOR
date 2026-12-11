---
name: motor-tema
description: >-
  Transforma um tema livre ("planilha de precificação", "o que viralizou essa semana sobre <seu tema>",
  "quero um criativo sobre <assunto>") no plano de busca do motor de social media: palavras-chave para a
  Biblioteca de Anúncios, hashtags, perfis e anunciantes a puxar, respeitando os limites de crédito do
  nicho e o que o banco de padrões já sabe. Etapa chamada pelo motor-orquestrador antes de qualquer coleta.
---

# Tema → plano de busca

Entrada: o pedido do usuário e o nicho. Saída: `execucao.py plano $ID ...` gravado no manifest.

1. **Banco primeiro:** `python3 motor/lib/banco.py buscar --texto "<palavra do tema>" --top 10 --md`.
   Se já houver padrões fortes e recentes para o tema, diga e reduza a coleta (menos palavras e perfis).
2. **Palavras-chave** (até `limites.palavras_por_execucao`): a palavra do tema na forma que anunciante usa
   ("<assunto>", "<ferramenta> <assunto>", "curso <assunto>") + as do nicho que
   cobrem oferta low ticket. Tema genérico ("essa semana") = as 3 primeiras de `busca.palavras_chave`.
3. **Hashtags** (1–2): a do tema sem acento e espaço (`splitpayment`) + a principal do nicho. A busca por
   hashtag traz poucos posts: serve para descobrir perfis, não para o ranking.
4. **Perfis** (até `limites.perfis_max`): `busca.perfis_semente` + candidatos que caibam no orçamento
   (`perfis_candidatos`, contas relacionadas vindas de `instagram_get_profile` em execuções anteriores,
   autores que apareceram nas hashtags). Prefira quem fala do tema.
5. **Anunciantes** (até `limites.anunciantes_max`): `busca.anunciantes_semente` + quem tiver aparecido
   com oferta ativa nas buscas da semana passada (`motor/execucoes/*/ofertas.csv`).
6. Grave:
   ```bash
   python3 motor/lib/execucao.py plano $ID --palavras "a;b;c" --hashtags "x;y" --perfis "p1;p2" --anunciantes "id1;id2"
   ```
7. Estime o custo (1 crédito por página/perfil/anunciante/transcrição; página de oferta é grátis) e
   confira com `manifold.py orcamento --execucao $ID`. Se passar do limite, corte perfis e anunciantes
   que já estão no cache recente (eles saem de graça).
