# TikTok Shop · acessórios e setup de computador

Perfil de TikTok no nicho de setup (computador, home office e gamer) para virar afiliado do TikTok Shop.

| Arquivo | O que tem |
|---|---|
| [estrategia/01-pesquisa-produtos.md](estrategia/01-pesquisa-produtos.md) | pesquisa: o que vende, requisitos do afiliado e lista de produtos por prioridade (medido × inferido, com fontes) |
| [estrategia/02-plano-seguidores-afiliado.md](estrategia/02-plano-seguidores-afiliado.md) | plano de 0 a 1.000 e 2.000 seguidores: série, pilares, cadência, calendário e régua |
| [estrategia/03-roteiros.md](estrategia/03-roteiros.md) | 10 roteiros com 3 ganchos cada para a primeira semana |
| [estrategia/04-roteiros-reais-tiktok-shop.md](estrategia/04-roteiros-reais-tiktok-shop.md) | pesquisa dos roteiros que os afiliados usam no TikTok Shop e o que mudou nos nossos |
| `estrategia/registro-videos.csv` | um vídeo por linha, para medir o que funciona |
| `estrategia/produtos-monitorados.csv` | preço, comissão e vendas dos produtos no TikTok Shop |
| [ugc-ia/](ugc-ia/README.md) | **UGC de IA só com mãos**: referências, cenário fixo, ficha do produto, formatos, roteiro, plano de geração e conferência (sem gastar crédito até o plano sair limpo) |
| [videos/](videos/README.md) | edição em Remotion: roteiros gravados (R1–R3, [lista de tomadas](videos/LISTA-DE-TOMADAS.md)) e a montagem do UGC de IA (`Ugc`, `scripts/render-ugc.mjs`) |
| `motor/` e `.claude/skills/motor-*` | motor-viral (do banco de skills) instalado; nicho em `motor/nichos/setup-tiktok.yaml` |

Banco de padrões do nicho: `python3 motor/lib/banco.py buscar --nicho setup-tiktok --md`.

## Skills no repositório (`.claude/skills/`)

| Skill | Para quê aqui | Origem |
|---|---|---|
| `motor-*` (16) | pesquisa viral, análise, banco de padrões e aprendizado | banco de skills (motor-viral) |
| `gancho-video` | escrever, dar nota e testar os 3 primeiros segundos (os ganchos A/B/C dos roteiros) | banco de skills |
| `higgsfield-genjutsu` | trocar cenário, produto ou pessoa de um vídeo gravado; tem a lista de física usada na conferência | banco de skills |
| `ig-reel`, `ig-viral`, `ig-caption`, `ig-human`, `ig-reply`, `ig-comment`, `ig-plan`, `ig-profile`, `ig-audit` | roteiro curto, achar vídeos vencedores, legenda sem cara de IA, resposta a comentários, calendário, perfil e auditoria. Foram escritas para Instagram e valem para o TikTok com a mesma lógica | [instagram-agent](.claude/skills/ig-reel/LICENSE) (MIT, licença em cada pasta) |

Ficaram de fora de propósito: as skills oficiais de Remotion (sem licença declarada, e este repositório é público) e a
biblioteca de áudio inteira (só entraram os 10 sons de foley CC0 em `videos/public/sons/foley/`).

