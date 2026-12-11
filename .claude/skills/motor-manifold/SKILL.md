---
name: motor-manifold
description: >-
  ÚNICA ponte do motor de social media com o Manifold (Instagram, Biblioteca de Anúncios da Meta, páginas de
  destino): consulta o cache local antes, respeita os limites de crédito do nicho, chama a ferramenta (pelo
  script com chave de API ou pelo conector "manifold"), guarda a resposta com data e registra o gasto. Use
  sempre que qualquer etapa do motor precisar de perfil, Reels, transcrição, comentários, anúncios ou página
  de oferta. Nenhuma outra skill chama mcp__manifold__* direto.
---

# Ponte com o Manifold

Manifold só para o que nenhum outro conector faz: perfis e Reels de terceiros, anúncios da Biblioteca e a
página de destino. Análise e geração acontecem nas skills, fora daqui.

## Sequência de toda chamada

1. **Cache:** `python3 motor/lib/manifold.py cache <ferramenta> '<args>'` — `HIT` dentro da validade
   (`limites.validade_cache_horas`) = use o arquivo, não chame.
2. **Orçamento:** `python3 motor/lib/manifold.py orcamento --execucao $ID` — se `restante` for menor que o
   custo da tabela abaixo, pare e diga ao usuário quanto falta.
3. **Modo API:** `python3 motor/lib/manifold.py chamar <ferramenta> '<args>' --execucao $ID`.
   `ok`/`cache` = pronto. `modo_conector` = não há chave salva; siga para o passo 4.
4. **Modo conector:** chame `mcp__manifold__<ferramenta>` com os mesmos args **mais** `max_credits` (o
   custo da tabela). Pode chamar várias em paralelo. Depois **uma linha só** grava tudo:
   `python3 motor/lib/manifold.py importar-sessao --execucao $ID`
   — lê a transcrição desta sessão do Claude Code (`~/.claude/projects/<projeto>/<sessão>.jsonl`), acha cada
   chamada `mcp__manifold__*` com a resposta inteira (inclusive as grandes, que o Claude Code salvou em
   arquivo), tira `max_credits` dos args, grava no cache com a hora da chamada e registra o gasto uma vez por
   `request_id`. Chamadas feitas antes da execução entram nela como `cache` (crédito 0). Erros (`NoData`) são
   pulados. **Não reescreva resposta nenhuma à mão.**
   - Só se a transcrição não estiver acessível (outro ambiente): `manifold.py importar <ferramenta> '<args>'
     <arquivo> --execucao $ID` para resposta em arquivo, ou `importar-linhas` com `motor/cache/_entrada.json`
     (`{"ferramenta", "args", "rows", "extra", "meta"}`, nomes de campo originais, lista abaixo).
5. **Erros:** `NoData` não se repete (link `/reel/` em `instagram_get_post`: tente `/p/`); `InsufficientCredits`
   ou `SpendCapReached`: pare e avise com o link que vier; `ProviderUnavailable`: espere `retry_after_s`.

`max_credits` **não** entra nos args do cache (senão a chave muda); o script põe sozinho no modo API.

## Ferramentas, args e custo (validados em 25/11/2026)

| Para quê | Ferramenta | Args (sempre nesta forma) | Custo |
|---|---|---|---|
| perfil (seguidores, relacionados) | `instagram_get_profile` | `{"handle": "x"}` | 1 |
| Reels de um perfil (12) | `instagram_get_reels` | `{"handle": "x"}` (+ `"cursor"` na 2ª página) | 1/página |
| posts por hashtag (~4) | `instagram_search_posts` | `{"query": "tag", "since": "week"}` | 1/página |
| um post com áudio e 12 comentários | `instagram_get_post` | `{"url": "https://www.instagram.com/p/COD/"}` | 1 (teto 10) |
| fala de um Reels | `instagram_get_transcript` | `{"url": "https://www.instagram.com/reel/COD/"}` | 1 |
| comentários (12) | `instagram_get_comments` | `{"url": "…"}` | 1/página |
| anúncios por palavra (30) | `ads_search_ads` | `{"platform": "facebook", "query": "…", "country": "BR", "active_only": true}` | 1/página |
| anúncios de um anunciante (30) | `ads_get_advertiser_ads` | `{"platform": "facebook", "advertiser": "<id da página>", "country": "BR"}` | 1/página |
| fala de um anúncio em vídeo | `facebook_get_transcript` | `{"url": "https://www.facebook.com/ads/library?id=<id>"}` | 1 |
| página de destino (preço, bônus, checkout) | `seo_get_page` | `{"url": "…", "include": ["text", "links"]}` | 0 |

`ads_get_ad` (1 crédito) não traz nada além da busca no Brasil; só use se faltar texto de um anúncio.

## Campos que o motor usa (para importar-linhas)

- **Reels/posts** (`rows`): url, author, created_at, duration_s, views, likes, comments, shares, saves,
  text (até 300 caracteres), hashtags, music, media, is_ad
- **Perfil** (`extra`): handle, name, followers, verified, kind, bio, related (lista de `{url}`)
- **Anúncios** (`rows`): id, url, advertiser, advertiser_id, advertiser_followers, headline, body (até 400),
  description, format, first_shown, last_shown, active, versions, placements, cta, destination_url, media_url
- **Transcrição** (`extra`): url, text · **Página** (`extra`): url, final_url, title, h2, text, links, word_count

## O que nunca vem (não invente)

Salvamentos e compartilhamentos de perfis de terceiros; seguidores dentro da lista de Reels (use o
perfil); arquivo de vídeo (Reels e anúncio) — da Biblioteca vem só a imagem de capa; gasto, impressões,
alcance, segmentação e país dos anúncios no Brasil; texto de anúncio dinâmico (vem `{{product.name}}`).

## Gasto

Cada chamada vira uma linha em `motor/gastos/AAAA-MM.csv` (créditos, origem api/conector/cache, saldo).
Resumo: `manifold.py gasto [--execucao $ID] [--mes AAAA-MM]`. Para o modo API, a chave do Manifold é salva
no ambiente (o proxy injeta no host `mcp.manifoldmcp.com`); nunca escreva chave em arquivo.
