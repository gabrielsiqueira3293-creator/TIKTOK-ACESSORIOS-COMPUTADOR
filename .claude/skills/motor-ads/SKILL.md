---
name: motor-ads
description: >-
  Trilho pago do motor de social media: busca anúncios na Biblioteca de Anúncios da Meta por palavra-chave e
  por anunciante concorrente, agrupa as variações de cada oferta, mede dias no ar e detecta os vencedores
  (tempo no ar + variações + ativo), para pausa, e depois analisa a OFERTA de cada escolhido (página de
  destino: preço, promessa, bônus, garantia, order bump, planos, funil e plataforma de checkout). Use para
  "o que os concorrentes estão anunciando", "ofertas escalando no nicho", "anúncios vencedores",
  "anúncios de <concorrente>", ou como etapa do motor-orquestrador.
---

# Trilho pago

Toda chamada passa pela `motor-manifold` (cache, limites, gasto). `$ID` é a execução.

## Coleta leve
1. Para cada palavra do plano: `ads_search_ads` `{"platform":"facebook","query":"<palavra>","country":"BR","active_only":true}`
   — 1 página (30 anúncios) por palavra (`limites.paginas_por_palavra`).
2. Para cada anunciante do plano: `ads_get_advertiser_ads` `{"platform":"facebook","advertiser":"<id>","country":"BR"}`
   — 1 página. Anunciantes novos com oferta ativa que aparecerem nas buscas também entram, até
   `limites.anunciantes_max`.
3. `python3 motor/lib/ranking_ads.py $ID` → `ads.csv`, `ofertas.csv`, `ranking_ads.md`.
   O ranking filtra o nicho (`termos_relevancia`, `excluir_anunciantes`), agrupa por anunciante + destino
   e calcula `score = ln(1+dias no ar) × ln(1+variações) × (ativo ? 1 : 0,5)`. "Vencedor" = 30+ dias,
   ativo e 3+ variações (é inferência: a Biblioteca não mostra gasto nem resultado no Brasil).

## Pausa
Mostre `ranking_ads.md` (top 8) e pergunte quais aprofundar; grave com `execucao.py escolher $ID --ads 1,2,4`.
Prefira ofertas low ticket (página de vendas/checkout) às de perfil/WhatsApp, a não ser que o usuário peça.

## Coleta completa (só os escolhidos)
1. **Página da oferta** (grátis): `seo_get_page` `{"url":"<destino>","include":["text","links"]}` para o
   destino de cada oferta escolhida. Depois: `python3 motor/lib/oferta.py $ID` → `ofertas_detalhe.json/.md`
   (preços, de/por, bônus, garantia, planos, urgência, order bump, entrega, prova social, checkout,
   funil). Leia o texto e complete à mão o campo `promessa` (a frase principal da página) no JSON.
   Página vazia = "não lida (JavaScript)", nunca invente. Se o projeto tiver o `lowticket-clone`
   (`lowticket/lib/funil.cjs`), abra a página com o navegador, que lê JavaScript e ainda grava um print por
   bloco, os links de checkout, o pixel e o visual: `node lowticket/lib/funil.cjs <destino> motor/execucoes/$ID/funil/<oferta_id>`
   e `python3 lowticket/lib/funil.py mapa motor/execucoes/$ID/funil/<oferta_id>` (o `funil.md` entra na análise).
2. **Fala dos anúncios em vídeo** (1 crédito cada, até `limites.transcricoes_max` somando os dois trilhos):
   `facebook_get_transcript` `{"url":"https://www.facebook.com/ads/library?id=<anuncio_exemplo>"}`.
3. Se a oferta tiver várias versões de texto, leia 2–3 em `ads.csv` (mesmo `oferta_id`) para ver o que
   o anunciante testa (gancho, preço, CTA).

## Saída para a análise
Para cada oferta escolhida, a `motor-analise` usa: a linha de `ofertas.csv`, os anúncios dela em `ads.csv`,
`ofertas_detalhe.json` e a transcrição. A imagem do anúncio (`media_url`) só abre se a rede do ambiente
liberar `*.fbcdn.net`; senão a análise visual fica "indisponível".
