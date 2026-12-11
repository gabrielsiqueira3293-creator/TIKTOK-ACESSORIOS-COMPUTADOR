# Modo Estilo: o vídeo inteiro redesenhado num visual

Ferramenta: `execute_preset` com `source: "genjutsu"` e `preset_id: "genjutsu-style:<id>"`.

Entradas (`inputs`):

| Campo | O que é | Obrigatório? |
|---|---|---|
| `video` | 1 vídeo, de 4 a 30 s, o vídeo da pessoa (nunca o exemplo do estilo) | sim |
| `references` | 0 a 5 imagens de personagens, produtos ou roupas que devem aparecer | não |
| `resolution` | `480p`, `720p` ou `1080p` | sim |
| `prompt` | texto | não |

O estilo **redesenha cada quadro no visual escolhido**. O movimento, a câmera e o enquadramento ficam como foram filmados. **Tudo** é redesenhado, inclusive rostos e telas: texto de tela não fica legível.

## Estilos disponíveis (página 1 da galeria em 26/11/2026)

Mission · Classic Cel · Knitted · Bold Toon · Vinyl Toy · Felt Puppet · Street Doll · Soft 3D · Graphic Cel · Gouache · Sculpted · Low-Poly · CG Anime · Painted 3D · Flat Cel · Oil Paint · Neon Graphic · Rough Gouache · Comic 3D · Retro Game. A galeria tem mais páginas.

Os IDs mudam. **Sempre procure pelo nome:** `get_presets({source: "genjutsu", category: "genjutsu-styles", query: "<nome>"})`. Se a pessoa não sabe o nome, abra a galeria sem `query` e deixe ela escolher. Nunca invente um ID nem troque o estilo por um preset de movimento.

## O que cada lei significa aqui

1. **Só o visual muda:** o que acontece no vídeo continua igual (quem, o quê, onde).
2. **Movimento, câmera e tempo iguais.** Nenhum corte novo.
3. **O estilo é estável:** o mesmo visual do primeiro ao último quadro, sem piscar e sem o rosto mudando de cara. Produtos e marcas continuam reconhecíveis.
4. **Nada novo:** nenhum objeto ou texto que não estava lá.

## Parada 0 · o que combinar

- **Estilo:** mostre 2 ou 3 opções com o `preview_url` que a galeria devolve e deixe a pessoa escolher. A prévia é o exemplo do estilo, nunca o vídeo dela.
- **Telas e texto:** avise que vão ser redesenhados e não ficam legíveis. Se precisam ficar, o modo certo é outro.
- **Produto ou personagem que precisa ser reconhecido:** peça fotos reais (até 5).
- **Preço:** na Parada 0, avise que o preço exato só aparece depois de subir o vídeo. Na Parada 3, com o trecho já subido:
  - chame `get_presets` com o `preset_id` e `initial_inputs: {video: ["<media_id>"], references: [...], resolution: "720p"}`;
  - use o `execution.cost_credits` se vier;
  - se não vier preço, diga que o preço não apareceu e que vai gastar créditos mesmo assim.

## Parada 1 · o que mapear

- Rode o `raio_x.py`: cortes e viradas do original servem para conferir depois. Não precisa de `telas.json` nem de mapa: mande a `raio-x/folha.png` com o plano.
- Anote os **momentos difíceis**: rosto em close, mãos rápidas, produto aparecendo pequeno.

## Parada 2 · referências

- 0 a 5 imagens reais e limpas do que precisa ser reconhecido: produto com logo, personagem, roupa. Salve como `fonte/produto_1.jpg`, `fonte/pessoa_1.jpg`…
- Prompt curto e opcional:
  ```text
  Keep the <produto> recognizable, with its logo and colors. Keep each person's face consistent for the whole video. No new objects or text.
  ```

## Teste

- Corte o trecho difícil com `cortar_trecho.py` (5 a 8 s), suba e use **esse trecho como `video`**, em 720p.
- Gere com `execute_preset({source: "genjutsu", preset_id: "genjutsu-style:<id>", inputs: {video: [...], references: [...], resolution: "720p", prompt: "..."}})`.
- **Não execute duas vezes.** Um estilo recusado não devolve job.
- **Conferência:**
  - `python3 "$SKILL/scripts/comparar.py" teste/trecho.mp4 teste/gerado.mp4 teste/conf --inicio <inicio> --video-inteiro fonte/video.mp4` (cortes, tempo, áudio);
  - `python3 "$SKILL/scripts/folha_referencia.py" teste/gerado.mp4 teste/identidade.png --refs fonte/produto_*.jpg --original teste/trecho.mp4` (troque `produto_*` pelas fotos que a pessoa mandou).

## O que conferir no resultado

- **Estilo:** o mesmo do início ao fim (`identidade.png`), sem quadros "voltando" para o real.
- **Rostos:** estáveis, sem mudar de pessoa.
- **Produto:** reconhecível, com o logo e as cores.
- **Ritmo:** cortes e movimento iguais ao original (lado a lado).
