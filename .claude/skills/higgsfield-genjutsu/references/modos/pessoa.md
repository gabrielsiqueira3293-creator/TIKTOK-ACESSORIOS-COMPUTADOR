# Modo Pessoa: trocar a pessoa ou o personagem do vídeo

Modelo: `generate_video` com `hf_mult_replace_object`. Entradas:
- o vídeo-fonte (`video_references`);
- as referências (`image_references`): as **placas** primeiro, em ordem cronológica, depois as **fotos da pessoa nova**.

## Antes de tudo: autorização

Precisa de autorização das **duas** pessoas:
- **quem entra:** a própria pessoa, um ator ou modelo contratado, ou um personagem criado (por exemplo, um AI Influencer);
- **quem sai:** a pessoa do vídeo original, que continua emprestando o corpo, os gestos e a voz.

Não faça com rosto de famoso, de terceiros ou de alguém que não sabe do vídeo. A Higgsfield também pode recusar (`ip_detected`). Se recusar, conte à pessoa e não tente contornar.

## O que cada lei significa aqui

1. **Só a pessoa muda.** O movimento, os gestos, a posição, o cenário, os objetos e as telas ficam.
2. **A câmera faz o mesmo caminho.**
3. **A identidade é estável:** o mesmo rosto de frente, de perfil, falando e piscando, do primeiro ao último quadro. A roupa só muda se foi pedido.
4. **Nada novo:** nenhuma outra pessoa e nenhum acessório que não estava lá.

## Parada 0 · o que pedir e avisar

- **O que troca:** só o rosto? A pessoa inteira? A roupa também? Anote no `plano.md`.
- **Fotos da pessoa nova** (salve como `fonte/pessoa_1.jpg`, `fonte/pessoa_2.jpg`…):
  - 3 a 6 fotos reais: rosto de frente, 3/4 e perfil, mais o corpo inteiro se o vídeo mostra o corpo;
  - luz parecida com a do vídeo, sem óculos escuros nem chapéu (se o vídeo não tem);
  - expressão neutra e pelo menos 1024 px.
- **Personagem criado:** gere uma ficha com várias vistas e use as vistas como referência. Use `get_preset_instructions` com `/character-sheet`, ou o fluxo de AI Influencer.
- **Voz:** o áudio continua o do vídeo original. Se a pessoa nova tem outra voz (outro gênero, outra idade), não vai combinar. Trocar a voz é outro passo (ex.: `voice_change` da Higgsfield, ou ElevenLabs). Avise.
- **Fala:** se a pessoa fala para a câmera, a boca segue a fala original. É o ponto mais sensível; vai para o teste.

## Parada 1 · o que mapear

- No `telas.json`, marque a pessoa em cada quadro-chave com `"troca": true`. Telas que ficam são marcadas normalmente.
- **Momentos difíceis:**
  - rosto de perfil;
  - virada de cabeça;
  - mão passando no rosto;
  - fala rápida;
  - cabelo se mexendo;
  - outra pessoa passando na frente.

## Parada 2 · referências

1. **Fotos limpas da pessoa nova**, recortadas no rosto e no corpo, sem outras pessoas.
2. **Placas:** a edição do quadro real com a pessoa nova, na mesma pose, expressão e enquadramento, uma por enquadramento.
   - Referências do `gpt_image_2_6`: 1º o quadro, depois as fotos da pessoa.
   - Telas: rode o `restaurar_telas.py`.

   Prompt da placa, **pessoa inteira**:
   ```text
   Edit the FIRST image. Replace only the person with the person shown in the other images. Keep the exact same pose, head angle, expression, hand position and framing. Keep the clothes <iguais | trocadas pela roupa das referências>. Keep everything else exactly as it is: camera, background, objects<, screens>. The face must match the reference photos exactly.
   ```

   Prompt da placa, **só o rosto**:
   ```text
   Edit the FIRST image. Replace only the face (and hair, if it differs) with the face of the person shown in the other images. Keep the same body, clothes, hands, pose, head angle and expression. Keep everything else exactly as it is: camera, background, objects<, screens>. The face must match the reference photos exactly; skin tone matched to the scene light.
   ```
3. **Confira:**
   - é a mesma pessoa das fotos;
   - a pose é idêntica;
   - as mãos e as bordas do cabelo estão limpas.

## Prompt da Genjutsu

**Pessoa inteira:**

```text
Replace only the person in the video with the person shown in the reference images. Keep the rest of the shot the same.
Identity: the face, hair and body must match the reference photos in every frame, from the front and in profile. Keep the original facial expressions, lip movements and blinking in sync with the source video.
Motion: keep every gesture, head movement and hand movement exactly as in the source video.
Camera: keep the exact camera path, framing and timing. ONE continuous take, no cuts.
Keep unchanged: <the clothes | (se trocar a roupa, descreva)>, the background, objects<, screens: …>.
No other people.
```

**Só o rosto:**

```text
Replace only the face of the person in the video with the face shown in the reference images. Keep the rest of the shot the same: the same body, clothes, hands, gestures and head movements.
Identity: the face must match the reference photos in every frame, from the front and in profile, with the original expressions, lip movements and blinking in sync with the source video.
Camera: keep the exact camera path, framing and timing. ONE continuous take, no cuts.
Keep unchanged: the background, objects<, screens: …>. No other people.
```

## Teste

- **Trecho:** o mais difícil (perfil, fala, mão no rosto).
- **Conferência:**
  - `comparar.py` (cortes, câmera, telas, áudio em sincronia);
  - `python3 "$SKILL/scripts/folha_referencia.py" teste/gerado.mp4 teste/identidade.png --refs fonte/pessoa_*.jpg --original teste/trecho.mp4 --n 8`;
  - **assista com som** para ver a boca.

## O que conferir no resultado

- **Identidade:** é a mesma pessoa em todos os momentos da `identidade.png`, de frente e de perfil, sem "virar outra" por alguns quadros.
- **Boca:** acompanha a fala.
- **Olhos:** piscam naturalmente.
- **Bordas:** cabelo, orelhas e pescoço sem borrão ou contorno.
- **Pele:** o tom combina com a luz da cena, sem rosto "colado".
- **Mãos:** combinam com a pessoa nova (na troca da pessoa inteira) ou continuam as originais (na troca só de rosto).
- **Roupa:** não muda sozinha.

## Armadilhas próprias deste modo

| Sintoma | Causa provável | Correção |
|---|---|---|
| O rosto vira outra pessoa no perfil | Faltou foto de perfil | Incluir perfil e 3/4; placa no momento do perfil |
| A identidade oscila | Fotos de luz, idade ou maquiagem muito diferentes entre si | Fotos coerentes entre si |
| Boca fora de sincronia | Fala rápida; o rosto novo tem outra proporção | Frase de "lip movements in sync"; aceitar ou trocar o trecho |
| Contorno ou borrão no cabelo | Cabelo muito diferente do original (curto virando longo) | Avisar; pessoa com cabelo parecido |
| A voz não combina | O áudio é o original | Troca de voz em outro passo |
