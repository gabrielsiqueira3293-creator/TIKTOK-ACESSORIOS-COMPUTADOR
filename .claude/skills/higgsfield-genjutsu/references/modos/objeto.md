# Modo Objeto: trocar um produto, objeto ou roupa no vídeo

Modelo: `generate_video` com `hf_mult_replace_object`. Entradas:
- o vídeo-fonte (`video_references`);
- as referências do que entra (`image_references`, 1 a 30): as **placas** primeiro, em ordem cronológica, depois as **fotos do produto**.

## O que cada lei significa aqui

1. **Só o objeto muda.** A pessoa, as mãos, o cenário e as telas ficam.
2. **A câmera faz o mesmo caminho.**
3. **O produto é fiel em todos os quadros:**
   - logo, texto, cor, material e proporção iguais à foto real;
   - tamanho coerente com a mão que segura;
   - nada do objeto antigo aparecendo ("fantasma").
4. **Nada novo:** nenhum texto, logo ou objeto que não estava lá.

## Parada 0 · o que pedir e avisar

- **Fotos reais do produto novo** (salve como `fonte/produto_1.jpg`, `fonte/produto_2.jpg`…). São a verdade, e o resto é tirado delas.
  - Frente e os lados que o vídeo mostra (se o objeto gira, as costas também) e um close do logo.
  - Fundo neutro, boa luz, sem dedos nem reflexos fortes, com pelo menos 1024 px.
  - Com uma foto só, avise: os ângulos que o vídeo mostra e a foto não, a IA inventa.
- **Compare a forma e o tamanho** do objeto antigo com o novo.
  - Muito diferentes (garrafa alta virando caixa baixa): a mão que segurava o antigo não se encaixa no novo e aparecem defeitos.
  - Avise e proponha regravar segurando algo parecido, ou aceitar o risco.
- **Roupa.**
  - Peça a peça de frente e de costas e, se houver, uma foto no corpo.
  - Caimento e comprimento parecidos com a roupa original. Manga longa virando manga curta faz a IA inventar o braço.
- **Texto miúdo na embalagem** tende a variar entre os quadros. Avise e confira no teste.

## Parada 1 · o que mapear

- O raio-X mostra os enquadramentos e os closes.
- No `telas.json`, marque o objeto em cada quadro-chave com `"troca": true`. Ele aparece em azul no mapa.
- Telas que ficam são marcadas normalmente.
- Anote os **momentos difíceis**: a mão passando na frente, o objeto girando ou saindo do quadro, um close no logo. O teste vai em um deles.

## Parada 2 · referências

1. **Fotos limpas do produto.** Se o fundo estiver sujo, a Higgsfield tem `remove_background`.
   - Faltando ângulo: gere com `gpt_image_2_6` a partir da foto real e **compare o logo e o texto com a foto real**. Se não ficaram idênticos, não use.
2. **Placas (obrigatórias):** a edição do quadro real com o produto novo no lugar, uma para **cada enquadramento em que o objeto aparece**. Sem placa num enquadramento, o objeto antigo volta naquele trecho.
   - Referências do `gpt_image_2_6`: 1º o quadro, 2º a foto do produto.
   - Se houver telas, rode o `restaurar_telas.py` (o objeto marcado com `troca` não é colado).

   Prompt da placa:
   ```text
   Edit the FIRST image. Replace only the <objeto original, ex.: white ceramic mug held in the right hand> with the product shown in the SECOND image (<descrição do produto>). Keep its size and position, the same perspective and lighting, and the way the hand holds it. Copy the product's logo, text, colors and materials exactly from the SECOND image. Keep everything else exactly as it is: camera, framing, hands, <telas>, background. Do not add anything.
   ```

   Prompt da placa para **roupa**:
   ```text
   Edit the FIRST image. Replace only the <peça, ex.: black t-shirt> the person is wearing with the garment shown in the other images. Keep the same body, pose, folds and fit. Copy the garment's color, print and logo exactly from the reference images. Keep the face, hair, hands, background<, screens> and framing exactly as they are. Do not add anything.
   ```
3. **Confira:**
   - logo idêntico à foto;
   - tamanho em relação à mão;
   - perspectiva;
   - a mão encaixada;
   - nada do objeto antigo sobrando.

## Prompt da Genjutsu

```text
Replace only the <objeto original> with the <produto novo> shown in the reference images. Keep the rest of the shot the same.
Product: keep its logo, text, colors and proportions exactly as in the reference photos in every frame; same size as the original object; the hand keeps holding it the same way.
Camera: keep the exact camera path, framing and timing of the source video. ONE continuous take, no cuts.
Keep unchanged: the person, the hands, the background<, screens: …>.
No new people, objects, text or logos.
```

Para roupa, troque as duas primeiras frases por:

```text
Replace only the <peça, ex.: black t-shirt> the person is wearing with the garment in the reference images. Keep its print and logo exactly; natural fit, folds and movement. Keep the face, hair, hands and background unchanged.
```

## Teste

- **Trecho:** o momento mais difícil (mão na frente, objeto girando, close no logo).
- **Conferência:**
  - `comparar.py` (cortes, câmera, telas);
  - `python3 "$SKILL/scripts/folha_referencia.py" teste/gerado.mp4 teste/identidade.png --refs fonte/produto_*.jpg --original teste/trecho.mp4 --n 8`.

## O que conferir no resultado

- **Logo e texto:** iguais e legíveis em todos os momentos da `identidade.png`, sem trocar letra nem cor.
- **Cor e material:** iguais à foto, mesmo com a luz mudando.
- **Tamanho:** constante e coerente com a mão.
- **Bordas:** onde a mão encosta não há dedo atravessando nem borda "derretida".
- **Fantasma:** nenhum quadro mostra o objeto antigo.
- **Sombra e reflexo:** combinam com o resto da cena.

## Armadilhas próprias deste modo

| Sintoma | Causa provável | Correção |
|---|---|---|
| Logo muda ou derrete | Logo pequeno ou borrado na referência; movimento rápido | Close nítido do logo nas referências; frase de logo no prompt; placa no momento do close |
| O objeto antigo aparece em alguns quadros | Faltou placa naquele enquadramento | Placa para cada enquadramento em que o objeto aparece |
| A mão atravessa o objeto | Forma muito diferente do original | Avisar; regravar com objeto de forma parecida |
| O produto muda de tamanho | Placas com tamanhos diferentes entre si | Conferir o tamanho nas placas antes de subir |
| Cor errada | Foto do produto com luz colorida | Foto com luz neutra |
