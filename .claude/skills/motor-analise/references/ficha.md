# Ficha de análise (analises/<item_id>.json)

Campos lidos pelo relatório (PDF 1), pelo guia (PDF 2), pelo banco e pelos criativos. Use `null` quando
não houver o dado; nunca invente número.

```json
{
  "item_id": "org-DfkJVTigDXf",
  "trilho": "organico",
  "titulo": "Carrinho do mercado em 3 grupos (cesta básica)",
  "tema": "cesta-basica",
  "fonte": {
    "link": "https://www.instagram.com/reel/DfkJVTigDXf/",
    "autor": "@perfil_exemplo",
    "data": "2026-11-10 11:43",
    "metricas": {"visualizacoes": 4194952, "curtidas": 302088, "comentarios": 5635, "indice_perfil": 122.3, "seguidores": 46518}
  },
  "nivel": "texto",
  "gancho": {
    "tipo": "checagem-pessoal",
    "fala": "Arroz e feijão vão ficar sem imposto. Mas o carrinho do mercado não é todo igual.",
    "texto_tela": null,
    "primeira_imagem": null,
    "por_que": "promessa boa + 'mas' que obriga a ficar para ver o próprio item"
  },
  "estrutura_tipo": "lista-checagem",
  "estrutura_nome": "3 grupos com itens do dia a dia + pegadinha + salvar",
  "estrutura": [
    {"tempo": "0–4 s", "o_que_acontece": "boa notícia (arroz e feijão sem imposto) e o 'mas'"},
    {"tempo": "4–35 s", "o_que_acontece": "3 grupos: zero, −60%, cheia, com itens que todo mundo compra"},
    {"tempo": "35–55 s", "o_que_acontece": "pegadinha: salmão, atum e bacalhau pagam cheio"},
    {"tempo": "55–66 s", "o_que_acontece": "quando muda (2027/2033) e 'salva pra conferir na próxima compra'"}
  ],
  "copy": {"legenda": "lista dos 3 grupos + pegadinha + fonte da lei", "fala": "(trecho)", "texto_tela": null},
  "cta": {"tipo": "salvar", "onde": "fim da fala e da legenda", "como": "Salva pra conferir na próxima compra"},
  "visual": {"formato": "Reels 66 s", "producao": "ugc | motion | ia | misto | não verificado", "edicao": null, "ritmo": null, "legendas": null, "objetos": [], "estilo": null, "ia": "não verificado"},
  "por_que": [
    {"motivo": "a pessoa se procura na lista (o meu arroz, o meu queijo)", "evidencia": "comentários pedindo item a item", "tipo": "inferido"},
    {"motivo": "122× a mediana do próprio perfil", "evidencia": "4,19 mi views × mediana 34 mil", "tipo": "medido"}
  ],
  "quando": {"data": "2026-11-10", "contexto": "dias depois da MP 1.399 (Imposto Seletivo); assunto do bolso em alta"},
  "noticias": [{"titulo": "...", "fonte": "...", "data": "2026-11-05", "link": "..."}],
  "oferta": null,
  "observacoes": "texto livre em markdown (opcional)",
  "modelagem": {
    "ideia": "O seu serviço vai ficar mais caro em 2027? A lista por tipo de serviço",
    "logica": "lista concreta em que a pessoa se procura + pegadinha no meio + salvar",
    "skill": "minha-skill-de-video",
    "formato": "Reels 9:16, 45–60 s",
    "pilar": "ENSINA",
    "perfil": "principal",
    "codigo_base": "XX-2026-11-org-001",
    "roteiro": [
      {"cena": 1, "tempo": "0–3 s", "fala": "...", "tela": "..."},
      {"cena": 2, "tempo": "3–15 s", "fala": "...", "tela": "..."}
    ],
    "ganchos": ["A: ...", "B: ...", "C: ..."],
    "ctas": ["1: Salva e manda para quem tem empresa", "2: Faça a prévia grátis no link da bio"],
    "elementos_acervo": ["3d-calculator"],
    "diferencas": "tema adaptado ao nosso público, números do nosso produto, visual da nossa marca",
    "riscos": ["não prometer economia; números como exemplo fictício"]
  }
}
```

Anúncio (`trilho: "ads"`): `item_id` é o `of-…` da oferta; `fonte.metricas` traz `dias_no_ar`,
`n_anuncios`, `n_ativos`, `versoes_max`; `oferta` copia o bloco de `ofertas_detalhe.json` com a
`promessa` preenchida. O banco usa `gancho`, `estrutura_*`, `cta` e `oferta`; o guia usa `modelagem`.
