---
name: motor-pdf
description: >-
  Entregáveis em PDF de cada execução do motor de social media: PDF 1, Relatório de mercado (ranking de
  Reels e anúncios, perfis para seguir, ofertas escalando, notícias, padrões e a análise completa de cada
  item, separando dado medido de estimativa) e PDF 2, Guia de modelagem (a nossa versão de cada item com
  roteiro, pacote de teste de ganchos e CTAs, elementos do acervo, skill de produção e perfil). Use no fim
  da execução ou quando pedirem "gera o relatório", "manda o PDF", "refaz o guia".
---

# PDFs da execução

Os PDFs são montados de `manifest.json`, `ofertas.csv`, `ofertas_detalhe.json`, `reels.csv`, `perfis.csv`,
`analises/*.json`, `noticias.md` e do resumo `sintese.md`, com o visual de `motor/lib/templates/base.css` (troque pelas cores da sua marca) e o logo de `marca.logo` no YAML.

## 1. Escreva `motor/execucoes/$ID/sintese.md` (é o "Resumo" do PDF 1)
Markdown curto, nesta ordem:
- **Em 5 linhas:** o que estourou, por quê, o que se repete entre perfis/anunciantes, o que fazer.
- **Ofertas que estão escalando:** 3–5 linhas (anunciante, preço, dias no ar, variações, funil).
- **Padrões que se repetem:** ganchos, estruturas e CTAs, cada um com onde aparece e o número.
- **Perfis para seguir** e por quê.
- **O que testar na nossa conta** (aponta para o guia).
Diga "medido" ou "inferido" quando não estiver óbvio. Sem números que não estejam nos CSVs/fichas.

## 2. Gere
```bash
python3 motor/lib/pdf.py ambos $ID      # relatorio.pdf e guia.pdf (e os .html) na pasta da execução
```

## 3. Confira antes de entregar
Leia as 2 primeiras páginas de cada PDF (Read com `pages: "1-2"`): capa, tabelas sem estouro de texto,
acentos certos. Corrija a fonte do problema (ficha, CSV ou síntese) e gere de novo.

## 4. Entregue
SendUserFile com os 2 PDFs, uma linha de legenda cada, e commit/push da pasta da execução.
