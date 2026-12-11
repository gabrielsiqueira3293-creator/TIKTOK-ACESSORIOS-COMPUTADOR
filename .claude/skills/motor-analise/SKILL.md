---
name: motor-analise
description: >-
  Análise e modelagem de cada item escolhido no motor de social media (Reels ou anúncio): gancho (tipo,
  fala, texto na tela, primeira imagem), estrutura com tempos, copy, CTA, visual, por que funcionou (medido
  × inferido), quando e em que contexto, notícias, oferta — e a NOSSA versão: roteiro adaptado cena a cena,
  pacote de teste (3 a 5 ganchos com o mesmo corpo + 2 CTAs), elementos do acervo, skill de produção,
  perfil (principal ou low ticket), riscos de política e código de rastreio. Use como etapa do
  motor-orquestrador, ou quando pedirem "analisa esse Reels/anúncio", "por que isso viralizou",
  "como a gente faz a nossa versão disso".
---

# Análise e modelagem

Saída: uma ficha por item em `motor/execucoes/$ID/analises/<item_id>.json`, no formato de
`references/ficha.md` (leia antes da primeira ficha). O relatório (PDF 1), o guia (PDF 2), o banco e os
criativos leem dessas fichas.

## Dois níveis
- **Texto** (sempre): legenda ou copy do anúncio, fala (transcrição do Manifold), métricas, oferta,
  comentários, notícias. `nivel: "texto"`; primeira imagem e texto na tela ficam `null`.
- **Visual** (quando houver o arquivo): vídeo gravado pelo usuário em `motor/execucoes/$ID/videos/<codigo>.mp4`.
  Rode `python3 motor/lib/raio_x.py <video> --perfil <perfil> --link <url>
  --saida motor/execucoes/$ID/videos`, olhe `gancho.jpg` e `roteiro.jpg` e preencha primeira imagem, texto
  na tela, estrutura com tempos, ritmo, legendas, objetos e se é feito com IA (`nivel: "visual"`).
  Fala com tempo por frase: transcrição da ElevenLabs (`creative_transcribe_audio`) — opcional, gasta crédito.
  Imagem de anúncio estático: só se a rede liberar `*.fbcdn.net` (baixe `media_url` para `imagens/`).

## Para cada item
1. Junte os dados: a linha em `reels.csv` ou `ofertas.csv` + `ads.csv` (mesmo `oferta_id`), a fala
   (`transcricoes` no cache), `ofertas_detalhe.json`, comentários e `noticias.md`.
2. Preencha a ficha. Regras:
   - número só o que veio medido (copie; não arredonde para mais); o resto é `inferido`;
   - "por que funcionou": 3–5 motivos, cada um com evidência (número, trecho da fala, comentário, data
     da notícia) e o tipo `medido` ou `inferido`; compare com o normal do mesmo perfil/anunciante;
   - gancho: classifique com os rótulos da `motor-banco` (checagem-pessoal, saiu-agora, polemica…).
3. **Modelagem** (a nossa versão), no mesmo arquivo:
   - a **lógica** (o que faz funcionar) em uma frase; a **ideia** nossa com tema e números do nosso
     universo (nosso produto, a lei, dados medidos), nunca os do concorrente;
   - **roteiro** cena a cena (vídeo) ou lâmina a lâmina (carrossel/estático), com tempos;
   - **pacote de teste:** 3 a 5 ganchos (A–E) com o MESMO corpo e 2 CTAs (1–2), seguindo `tom`,
     `nunca_dizer` e `politica_meta` do nicho. Com a skill `gancho-video` instalada, os ganchos de vídeo passam
     por ela (nota, abertura de 3 s em Remotion, costura das variantes, medição e banco `ganchos/` do repositório);
   - **elementos do acervo** (`python3 motor/lib/acervo.py sugerir --tags "..."`; pode pedir PNG que falta);
   - **skill**: `producao.video` (vídeo), `producao.lamina` (estático/story/anúncio) ou `producao.carrossel` do YAML;
   - **perfil**: `principal` ou `low_ticket` (oferta barata, público amplo → low ticket);
   - **diferenças**: o que muda para não ser cópia (tema, visual, texto, estrutura); passe pelo teste "um
     seguidor da referência acharia que é o mesmo post?";
   - **riscos**: promessa financeira, garantia de resultado, "de/por" sem preço praticado, atributo pessoal.
4. Depois de todas as fichas:
   ```bash
   python3 motor/lib/banco.py importar-analises $ID        # grava os padrões e anota os ids em cada ficha
   python3 motor/lib/medicao.py novo --trilho ads|org --ref <item_id> --execucao $ID --padroes <ids>   # um por ficha
   ```
   e escreva o código devolvido em `modelagem.codigo_base` da ficha.
