---
name: motor-banco
description: >-
  Banco permanente de padrões do motor de social media (motor/banco/): ganchos, estruturas, CTAs e ofertas
  analisados, com tags (nicho, formato, tipo de gancho, trilho, data), desempenho na fonte e desempenho na
  NOSSA conta. Use para responder sem raspar nada ("me dá 10 ganchos de mito/verdade que funcionaram",
  "quais CTAs mais funcionam", "ofertas de R$ 27 a R$ 47 que estão escalando"), antes de toda pesquisa
  (o motor-tema consulta) e depois de toda análise (grava os padrões).
---

# Banco de padrões

Arquivos: `motor/banco/ganchos.jsonl`, `estruturas.jsonl`, `ctas.jsonl`, `ofertas.jsonl` (uma entrada por
linha). Cada entrada: `id` (g-0001, e-…, c-…, o-…), `texto`, `explicacao`, `tags` (nicho, trilho,
formato, categoria, tema), `fonte` (link, autor, data, execução), `desempenho_fonte` (índice do Reels
ou dias no ar do anúncio), `meu` (n, média do índice na nossa conta, códigos) e `prioridade` (0–1+).

## Consultar (sem gastar crédito)
```bash
python3 motor/lib/banco.py buscar --tipo gancho --categoria mito-verdade --top 10 --md
python3 motor/lib/banco.py buscar --tipo oferta --trilho ads --md
python3 motor/lib/banco.py buscar --texto "split" --md
python3 motor/lib/banco.py resumo
```
Ordem = `prioridade`: sem teste nosso, vale o desempenho na fonte; depois de testado aqui, o resultado na
nossa conta pesa 60%. Na resposta ao usuário, mostre fonte (perfil/anunciante + link) e se já foi testado.

## Gravar
- Depois de cada análise: `python3 motor/lib/banco.py importar-analises $ID` (lê `analises/*.json`).
- À mão: `banco.py adicionar --arquivo entradas.json` com `{"tipo","texto","explicacao","tags","fonte","desempenho_fonte"}`.
  Texto repetido não duplica: vira mais uma fonte da mesma entrada.
- Resultado nosso: quem grava é o `motor-aprendizado` (`banco.py resultado ID_PADRAO INDICE --codigo X`).

## Categorias usadas (mantenha os mesmos rótulos)
Gancho: `checagem-pessoal` (a pessoa se procura numa lista), `saiu-agora` (notícia do dia com número),
`polemica`, `mito-verdade`, `erro-caro`, `numero-choque`, `pergunta-dor`, `voce-sabia`, `contagem`,
`comparacao`, `humor`. Estrutura: `lista-checagem`, `noticia`, `estudo-de-caso`, `explicacao-unica`,
`pergunta-resposta`, `ranking`, `checklist-salvavel`, `antes-depois`, `tela-produto`. CTA:
`compartilhar`, `salvar`, `comentar`, `comente-palavra`, `link-bio`, `oferta-preco`. Oferta: o funil
(`página de vendas → checkout`, `checkout direto`, `perfil/rede social`, `WhatsApp`, `quiz`).
