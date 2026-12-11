# Motor de social media e criativos

Descobre o que viraliza num nicho (orgânico e anúncios), entende por quê, transforma em roteiros e
criativos para os nossos perfis e aprende com o resultado do que publicamos. Genérico: o nicho é um
arquivo em `motor/nichos/` (modelo em `_modelo.yaml`, exemplo em `motor/exemplos/nichos/`).

## Como pedir (no chat)

| Você diz | O que acontece |
|---|---|
| "o que viralizou essa semana sobre <seu tema>" | pesquisa nos dois trilhos, pausa para você escolher, PDFs 1 e 2 |
| "pesquisa viral sobre <assunto>, sem pausa" | igual, escolhendo os 8 melhores sozinho |
| "o que os concorrentes estão anunciando" / "ofertas escalando" | só o trilho pago, com a análise das páginas de oferta |
| "o que está bombando no Reels sobre Simples" | só o trilho orgânico |
| "me dá 10 ganchos de mito/verdade que funcionaram" | resposta do banco, sem gastar crédito |
| "quero um criativo sobre <assunto>" | banco → (pesquisa curta se faltar) → guia → criativos com variações |
| "gera os criativos do item 2 do guia" | PNGs 4:5, 1:1 e 9:16 com ganchos × CTAs e nomes padronizados |
| "produz o item 3 do guia" | briefing para as skills de produção do seu projeto (`producao` no YAML) |
| "como foram os nossos posts" / "o que aprendemos" | medição D+7, relatório de aprendizado, banco repontuado |
| "monta a campanha do XX-2026-11-ads-004 e sobe no Adson" | campanha completa (estrutura, copy, orçamento, regras) → Adson, pausada |
| "cria um nicho novo para <perfil low ticket>" | arquivo de nicho a partir do modelo |

A skill de entrada é `motor-orquestrador`; as outras `motor-*` são etapas.

## Skills

| Skill | Faz |
|---|---|
| `motor-orquestrador` | comando único, decide o caminho, pausa ou modo automático |
| `motor-config` | nicho e marca (`motor/nichos/*.yaml`) |
| `motor-tema` | tema livre → palavras-chave, hashtags, perfis, anunciantes |
| `motor-manifold` | única ponte com o Manifold: cache, limites, gasto |
| `motor-banco` | banco de ganchos, estruturas, CTAs e ofertas |
| `motor-ads` | trilho pago + análise da oferta (preço, bônus, garantia, checkout, funil) |
| `motor-organico` | trilho orgânico + índice de viralização relativo ao tamanho do perfil |
| `motor-noticias` | notícias e assuntos em alta (busca na web) |
| `motor-analise` | ficha de cada item + a nossa versão (roteiro, pacote de teste) |
| `motor-pdf` | PDF 1 (relatório de mercado) e PDF 2 (guia de modelagem) |
| `motor-criativos` | acervo de PNGs + criativos estáticos com variações e nomes padronizados |
| `motor-ponte` | briefing para as skills de produção existentes |
| `motor-aprendizado` | medição dos nossos resultados, aprendizado, alertas e agenda semanal |
| `motor-campanha` | campanha completa no formato do Adson (estrutura, copy, economia low ticket, regras) e envio pelo MCP |
| `motor-recursos` | banco interno de contas, pixels, Páginas, Instagram, URLs, públicos, produtos, mídias, campanhas e kits |
| `motor-video` | vídeo em Remotion a partir de Reels viral: formatos, identidades, sons; só produz com autorização |

## Pastas

```
motor/
  lib/            código (python + render.cjs) e templates dos PDFs e criativos
  nichos/         um YAML por nicho (+ _modelo.yaml)
  cache/          respostas do Manifold com data (manifold/<ferramenta>/), histórico de seguidores
  gastos/         AAAA-MM.csv: crédito por chamada e por execução
  execucoes/      AAAA-MM-DD-<tema>/: manifest, rankings, analises/, sintese, noticias, relatorio.pdf, guia.pdf
  banco/          ganchos, estruturas, ctas, ofertas (.jsonl)
  acervo/         catalogo.json + png/ · sons/ (sfx, músicas, catalogo.json) · video/ (elementos MP4)
  criativos/      <codigo_base>/<codigo>-gancho-X-cta-Y_<formato>.png
  resultados/     codigos.csv, métricas, desempenho, aprendizado-*.md
  campanhas/      <base>-<modo>-<data>/campanha.json (formato do Adson) + campanha.md (plano legível)
  recursos/       banco de recursos reaproveitáveis (um JSON por tipo; só IDs, nunca credencial),
                  formatos_video.json (formatos de Remotion) e identidades.json (cara de cada perfil)
  producao/       <codigo_base>/briefing.json|md dos vídeos (status e autorização) e os MP4 entregues
```

## Códigos de rastreio

`XX-2026-11-ads-014` é uma ideia modelada (base); `XX-2026-11-ads-014-gancho-B-cta-1` é uma variação.
O código vai no nome do arquivo e no **nome do anúncio** no Gerenciador; no orgânico, a medição liga o
código ao media_id do post. Cada código aponta para a referência e para os padrões do banco de origem.

## Crédito do Manifold

Custos validados: 1 crédito por perfil, por página de Reels (12), por página de anúncios (30), por
transcrição e por página de comentários; página de oferta é grátis. Uma pesquisa semanal completa fica
em ~50 créditos. Limites por execução e por mês no YAML do nicho; tudo fica no cache e não é raspado de
novo dentro da validade. `python3 motor/lib/manifold.py gasto` mostra o gasto do mês.

## O que depende de você

1. **Acervo:** começa vazio (o repositório não distribui arquivos de terceiros). O catálogo
   (`motor/acervo/catalogo.json`) lista o que os criativos usam. Baixe de fontes livres:
   `python3 -I motor/lib/icones3d.py baixar <nome>` (3dicons.co, CC0; `icones3d.py listar` mostra os 182),
   `icones3d.py fluent "Nome"` (emojis 3D da Microsoft, MIT) e `python3 -I motor/lib/fontes_livres.py`
   (ícones planos, ilustrações, sons, Lottie). Celular e notebook já vêm desenhados em CSS. Fotos próprias
   vão em `motor/acervo/png/` e depois `python3 motor/lib/acervo.py verificar`. Licenças: `licencas-do-acervo.md`.
2. **Chave de API do Manifold** (opcional): com ela salva no ambiente, o script coleta sozinho. Sem ela, o
   motor usa o conector e grava tudo com `manifold.py importar-sessao --execucao ID`, que lê as respostas
   direto da transcrição da sessão (nada é reescrito à mão; o custo de conversa é só o da chamada).
3. **Rede**: liberar `*.fbcdn.net` e `*.cdninstagram.com` na rede (proxy/firewall), se houver bloqueio, para ver as
   imagens dos anúncios.
4. **Vídeos para análise visual**: gravação de tela dos itens escolhidos em
   `motor/execucoes/<id>/videos/<codigo>.mp4`.
5. **Perfis low ticket** e anúncios: preencher `perfis_meus.low_ticket` no YAML; usar o código da
   variação como nome do anúncio.

## Limitações (ditas também nos relatórios)

Salvamentos e compartilhamentos de terceiros não são públicos; a Biblioteca de Anúncios não mostra gasto,
impressões nem resultado de anúncios comerciais no Brasil ("vencedor" é inferência por dias no ar e
variações); o Manifold não entrega o arquivo de vídeo; página de venda feita só em JavaScript pode vir vazia.
