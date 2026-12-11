# UGC de IA: vídeos de achado só com mãos

Estrutura para produzir vídeos no estilo das 4 referências ([referencias.md](referencias.md)): mãos + produto
funcionando, uma ação por cena, texto mínimo, chamada para o carrinho. Tudo aqui roda **offline e sem gastar
crédito**. O crédito só é gasto no passo 6, e só depois de o plano sair sem erro.

## Regras que não mudam

1. **Marcar "conteúdo gerado por IA"** ao postar, em todo vídeo daqui. O TikTok pede o rótulo em conteúdo realista feito por IA.
2. **O produto é o do anúncio**: as fotos reais vão como referência em toda geração. A cena só mostra o que está em `funcoes` da ficha.
3. **Nada de depoimento**: a conta não usou o produto, então nunca "comprei", "uso há meses" ou "mudou minha mesa". O texto é de apresentação.
4. **Não repostar** vídeo de outro perfil ou do vendedor. Nada de logo de marca, rosto ou tela com texto legível.
5. **Preço só o do dia**, conferido no anúncio, e só na versão "carrinho".

## Pastas

| Caminho | O que é |
|---|---|
| [fluxo-ugc-ia.pdf](fluxo-ugc-ia.pdf) | o fluxo explicado em PDF (texto em [fluxo-ugc-ia.md](fluxo-ugc-ia.md); refazer com `python3 ugc-ia/pdf/gerar_pdf.py`) |
| [referencias.md](referencias.md) | análise das 4 referências e os defeitos que vamos evitar |
| [formatos.md](formatos.md) | os 6 formatos (F1 demo, F2 antes × depois, F3 problema → solução, F4 comparação, F5 uso inesperado, F6 ASMR) e as regras de cena |
| [cenario/biblia.md](cenario/biblia.md) | a mesa e as mãos fixas do perfil, com o prompt da imagem mestre |
| `produtos/<slug>.yaml` | ficha do produto (modelo em [produtos/_modelo.yaml](produtos/_modelo.yaml), exemplo em [barra-de-luz.yaml](produtos/barra-de-luz.yaml)) |
| `produtos/fotos/` | fotos do anúncio (fora do git: são do vendedor) |
| `roteiros/*.json` | cenas, ganchos A/B/C, foley, seta e chamada final (exemplo: [barra-de-luz-f1.json](roteiros/barra-de-luz-f1.json)) |
| `planos/<id>/` | plano gerado: `plano.md` (para ler e aprovar) e `plano.json` |
| `geracoes/<id>/` | as cenas geradas, `cena-01.mp4`… (fora do git), mais a pasta `conferencia/` |
| `scripts/plano.py` | monta os prompts e confere as regras antes de gastar crédito |
| `scripts/conferir.py` | confere as cenas geradas: formato, duração e folhas de quadros para a física |
| `../videos/src/Ugc.tsx` + `../videos/scripts/render-ugc.mjs` | montagem final em 1080×1920 |

## Passo a passo de um vídeo

1. **Produto**: escolher na lista de [estrategia/01](../estrategia/01-pesquisa-produtos.md). Pegar o link de afiliado e baixar 3–5 fotos do anúncio (frente, detalhe, em uso) para `produtos/fotos/`.
2. **Ficha**: copiar `_modelo.yaml` para `produtos/<slug>.yaml` e preencher olhando o anúncio: aparência, `descricao_en` (a mesma aparência em inglês), `funcoes`, `nao_mostrar` e o `preco_do_dia`.
3. **Imagem mestre** (uma vez só para o perfil inteiro): gerar a mesa com o prompt da [bíblia](cenario/biblia.md) e salvar `cenario/mestre.png` (e `mestre-noite.png`).
4. **Roteiro**: copiar o exemplo, escolher o formato e escrever 4–6 cenas de 2–3 s, cada uma com uma `funcao` da ficha. A cena tem o `primeiro_quadro` (a imagem parada) e o `prompt` (o movimento), mais `contato_s` quando a mão toca algo.
5. **Plano**: rodar o comando abaixo e ler `planos/<id>/plano.md`. Ele recusa função que não está na ficha, depoimento e termo proibido (da ficha e do nicho), e avisa o que falta: fotos, imagem mestre, CONFERIR, preço.

   ```bash
   python3 ugc-ia/scripts/plano.py ugc-ia/roteiros/<roteiro>.json
   ```
6. **Gerar** (este é o único passo que gasta crédito): para cada cena, primeiro a **imagem** do primeiro quadro, com as referências. Só depois de aprovar a imagem vem o **vídeo** (imagem → vídeo). Salvar em `geracoes/<id>/cena-XX.mp4`. A skill [higgsfield-genjutsu](../.claude/skills/higgsfield-genjutsu/SKILL.md) cobre o outro caminho: pegar um vídeo gravado de verdade e trocar o cenário ou o produto.
7. **Conferir**: rodar o comando abaixo e olhar cada folha de quadros (começo, contato, meio, fim) contra a lista de física. Se achou erro, gere a cena de novo; vídeo com erro não vai para o ar.

   ```bash
   python3 ugc-ia/scripts/conferir.py ugc-ia/planos/<id>/plano.json
   ```
8. **Montar** (dentro de `videos/`): `--gancho todos` gera A, B e C de uma vez. `--fim carrinho` troca a chamada final, aponta a seta para o carrinho e mostra o adesivo de preço.

   ```bash
   node scripts/render-ugc.mjs ../ugc-ia/planos/<id>/plano.json --gancho todos --fim serie
   ```
9. **Postar**: com o rótulo de IA, o produto ancorado e a legenda das skills `ig-caption` e `ig-human`. A música entra pelo app do TikTok, que tem as músicas liberadas para uso comercial.
10. **Registrar** em [estrategia/registro-videos.csv](../estrategia/registro-videos.csv) (colunas `tipo` e `rotulo_ia`) e aplicar a régua do [plano](../estrategia/02-plano-seguidores-afiliado.md): ≥ 3× a mediana pede 3 variações em 48 h.

**Custo por vídeo** (exemplo da barra de luz): 5 imagens + 5 vídeos, mais a imagem mestre uma única vez. O valor em
crédito aparece na ferramenta antes de confirmar. Os ganchos A, B e C **não custam nada a mais**, porque mudam só o texto da tela.

## O que melhoramos em relação às referências

| Antes (referências) | Aqui |
|---|---|
| Cada vídeo num cenário diferente | mesa e mãos fixas: o perfil fica reconhecível e a imagem mestre é reaproveitada |
| IA inventa logo, botão ou função | fotos reais como referência, `nao_mostrar` no prompt e a função conferida contra a ficha antes de gerar |
| Um gancho por vídeo | 3 ganchos sem crédito extra (o texto é posto na montagem, não na geração) |
| Áudio da IA (chiado, voz inventada) | áudio da IA mudo; foley de verdade ([videos/public/sons/foley](../videos/public/sons/foley/CREDITOS.md), CC0) no instante do toque |
| 576×1024, repost, vinheta | 1080×1920 (`conferir.py` avisa quando a geração vem menor e precisa de upscale) |
| Sem preço e sem chamada | versão série (seguir) e versão carrinho (preço do dia + seta para o carrinho) |
| Gera e posta | aprova a imagem antes do vídeo (a imagem custa menos), e a física é conferida quadro a quadro antes de montar |

## Próximas melhorias (sugestões)

1. **Misturar IA com gravação real.** Quando a primeira amostra grátis chegar (afiliado pode pedir ao vendedor), grave 1 cena de verdade e use a IA no resto. Vídeo 100% IA tende a ser tratado com mais cautela pela plataforma, e a série gravada (R1–R3 em `videos/`) segura a identidade do perfil.
2. **Reaproveitar o vencedor sem gerar de novo.** Quando um vídeo bater 3×, a variação troca o gancho, a ordem das cenas ou a chamada (`--gancho`, `--fim`), sem gastar crédito.
3. **Banco de cenas por produto.** Guardar as cenas aprovadas em `geracoes/` e montar formatos diferentes (F1, F4, F6) com elas.
4. **Transcrever o áudio das referências**, que ainda não foi feito, para medir o ritmo da fala quando houver narração.
5. **Responder com transparência** quem perguntar "é IA?" nos comentários (skill `ig-reply`): sim, o produto é real, e o link é o do anúncio.
6. **Narração** só se o vídeo pedir: voz de apresentação com o texto da ficha, salva em `geracoes/<id>/narracao.mp3`. A montagem já aceita.
