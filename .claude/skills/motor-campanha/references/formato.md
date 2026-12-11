# Formato do campanha.json

Um arquivo por campanha em `motor/campanhas/<codigo>/campanha.json`. O bloco `adson` é exatamente o que vai
para `mcp__CLAUDE_ADSON__create_scratch_campaign`; o resto é contexto, economia e rastreio.

```json
{
  "codigo": "XX-2026-11-ads-004-teste-20261125",
  "base": "XX-2026-11-ads-004", "execucao": "2026-11-25-o-que-viralizou-sobre-meu-nicho", "modo": "teste",
  "status": "rascunho",
  "produto": {"chave": "produto-a", "nome": "Produto A", "preco": 47, "preco_texto": "R$ 47",
              "checkout": "https://pay.exemplo.com/…", "landing": "https://meusite.exemplo.com/",
              "beneficios": ["…", "…", "…"]},
  "economia": {"preco": 67, "taxa_checkout_estimada": 8.51, "cpa_equilibrio": 58.49, "cpa_alvo": 46.79,
               "orcamento_escala_diario": 334},
  "referencia": {"item": "of-…", "concorrente": "…", "link": "…", "metricas": {},
                 "o_que_modelamos": ["…"], "o_que_nao_copiamos": "texto, marca, logo, imagem, rosto e oferta literal"},
  "regras": ["Corte: …", "Escala: …"], "riscos": ["…"],
  "adson": {
    "accountIds": ["act_…"],
    "name": "[XX] XX-2026-11-ads-004 · produto-a · teste · 25/11",
    "objective": "OUTCOME_SALES", "optimizationGoal": "OFFSITE_CONVERSIONS", "conversionLocation": "WEBSITE",
    "customEventType": "INITIATED_CHECKOUT",
    "pixelId": "<id do pixel>", "pageId": "<id da Página>", "instagramId": "<id do Instagram>",
    "budgetMode": "ABO", "bidStrategy": "VOLUME", "cta": "LEARN_MORE",
    "destination": {"url": "https://meusite.exemplo.com/",
                    "urlParams": "utm_source=meta&utm_medium=paid&utm_campaign=XX-2026-11-ads-004&utm_content={{ad.name}}&utm_term={{adset.name}}"},
    "active": false,
    "adsets": [
      {"name": "XX-2026-11-ads-004 · aberto", "dailyBudget": 30,
       "audience": {"advantagePlus": true, "ageMin": 25, "ageMax": 60,
                    "geo": {"included": [{"type": "country", "key": "BR", "name": "Brasil", "countryCode": "BR"}]}},
       "ads": [
         {"name": "XX-2026-11-ads-004-gancho-A-cta-1", "media": {"mediaId": "<id da biblioteca do Adson>"},
          "message": "Gancho na 1ª linha…\n\n✅ …\n\n👉 …\n\nSimulação estimada · não oficial.",
          "headline": "até 40 caracteres", "description": "até 30 caracteres", "cta": "LEARN_MORE"}
       ]},
      {"name": "XX-2026-11-ads-004 · interesses", "dailyBudget": 30,
       "audience": {"ageMin": 25, "ageMax": 60, "geo": {"…": "…"},
                    "detailed": [{"items": [{"id": "…", "name": "Empreendedorismo", "type": "interests"}]}]},
       "ads": ["…mesmas variações…"]}
    ]
  }
}
```

Limites do Adson: até 5 conjuntos, até 10 anúncios por conjunto, 1 mídia por anúncio (mediaId da biblioteca
ou `post`). Botões aceitos em Vendas: SHOP_NOW, BUY_NOW, ORDER_NOW, LEARN_MORE, SIGN_UP, SUBSCRIBE,
GET_OFFER, DOWNLOAD, CONTACT_US, SEND_MESSAGE, GET_QUOTE, APPLY_NOW. Metas de Vendas no site:
OFFSITE_CONVERSIONS (número de conversões) ou VALUE (valor; aceita lance ROAS). Marcadores que o script deixa
para o Claude resolver: `PREENCHER:act_…` (conta), `BUSCAR:<arquivo.png>` (mídia), `"BUSCAR": [...]` em
`detailed` (interesses). O `campanha.py adson` recusa enquanto houver marcador.
