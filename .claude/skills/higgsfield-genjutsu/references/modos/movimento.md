# Modo Movimento: outro personagem fazendo os movimentos do vídeo

Modelo: `generate_video` com `hf_mult_motion_control`. Entradas:
- **o vídeo do movimento** (`video_references`, 1 só, de 4 a 30 s);
- **as imagens dos sujeitos** (`image_references`, 1 a 49).

O resultado é o sujeito das imagens fazendo o movimento do vídeo. A câmera e o enquadramento seguem o vídeo. **O quadro inteiro é redesenhado:** o cenário vem das imagens, e qualquer tela do vídeo deixa de ser a tela real.

Custo (26/11/2026): 3, 7 e 20 créditos por segundo em 480p, 720p e 1080p. Um vídeo de 30 s em 1080p fica em ≈ 600.

## O que cada lei significa aqui

1. **O que vem do vídeo:** o movimento, o tempo e a câmera, exatamente. **O que vem das imagens:** o sujeito e o cenário.
2. **A câmera não inventa:** nenhum corte, nenhum salto.
3. **O sujeito é fiel e estável:** rosto, roupa e proporções iguais à referência, inclusive de costas e girando.
4. **Nada novo:** nenhuma pessoa a mais, e o cenário não muda no meio.

## Parada 0 · o que pedir e avisar

- **O vídeo do movimento.** É ele que manda, então precisa ser bom:
  - uma tomada só, sem corte;
  - o corpo que vai se mexer inteiro no quadro;
  - luz estável;
  - ninguém cruzando na frente;
  - pouca coisa tapando o corpo.
- **O sujeito.** Fotos reais da pessoa (salve como `fonte/sujeito_1.jpg`, `fonte/sujeito_2.jpg`…) ou a ficha de um personagem criado (AI Influencer ou `/character-sheet`). Peça frente, costas (se o movimento vira) e rosto.
- **O cenário onde ele vai aparecer.** Pergunte: "em que lugar o personagem dança?". Sem resposta, use um cenário neutro parecido com o do vídeo e diga qual.
- **Tipo de corpo:** compare o sujeito com quem se mexe no vídeo. Proporções muito diferentes (personagem baixinho numa dança de corpo inteiro) dão defeito nos membros. Avise.
- **Quantos sujeitos:** duas pessoas dançando pedem duas referências, cada uma descrita no prompt pelo lugar no quadro (à esquerda, à direita).
- **Telas:** se o vídeo mostra tela que precisa ficar legível, este modo não serve. Diga isso e proponha o modo Pessoa.

## Parada 1 · o que mapear

- Rode o `raio_x.py` no vídeo do movimento: cortes (não pode ter nenhum), viradas, closes.
- Anote os **momentos difíceis**: giro de 360°, mãos rápidas, pulo, mão no rosto.
- **Não precisa de `telas.json` nem de mapa.** Mande à pessoa a `raio-x/folha.png` com o plano: sujeito, cenário, trecho do teste e custo.

## Parada 2 · referências

A peça principal é a **imagem de partida**: o sujeito, no cenário combinado, **no mesmo enquadramento e na mesma pose do 1º quadro do vídeo que vai ser gerado**.
- O vídeo do teste é um trecho, então ele tem a própria imagem de partida, feita do 1º quadro do trecho.
- O final tem outra, feita do 1º quadro do vídeo inteiro.
- **Para economizar, comece o trecho do teste em 0 s.** Assim a mesma imagem de partida serve ao teste e ao final. Só faça o teste em outro lugar se a parte difícil estiver longe do começo.

1. **Tire o 1º quadro:**
   ```bash
   ffmpeg -ss 0 -i fonte/movimento.mp4 -frames:v 1 referencias/quadro0_final.png      # vídeo inteiro
   ffmpeg -ss 0 -i teste/trecho.mp4   -frames:v 1 referencias/quadro0_teste.png      # trecho do teste
   ```
2. **Monte a imagem de partida** com `gpt_image_2_6`. Referências: 1º o quadro0, depois as fotos ou a ficha do sujeito. Salve como `referencias/partida_teste.png` e `referencias/partida_final.png`.
   ```text
   Edit the FIRST image. Replace the person with the character shown in the other images, in exactly the same pose, framing and position. Replace the background with <cenário>. Keep the camera angle and lens. The character's face, clothes and proportions must match the reference images exactly.
   ```
3. **Vistas do sujeito:** frente, costas e rosto, com fundo neutro. Use as fotos reais ou as vistas da ficha; se faltar a de costas e o movimento vira, gere e confira.
4. **Ordem no `generate_video`:** a imagem de partida primeiro, depois as vistas do sujeito.
5. **Confira:** a partida sobreposta ao quadro0 tem o mesmo enquadramento e a mesma pose, e o sujeito é igual às fotos.

## Prompt da Genjutsu

```text
Animate the character from the reference images performing exactly the motion of the source video: same movements, timing, gestures and camera movement. The first frame matches the first reference image.
Identity: the character's face, clothes and proportions stay exactly as in the reference images in every frame, including when turning around.
Scene: <cenário>, stable for the whole video.
ONE continuous take, no cuts. No other people.
```

## Teste

- **Trecho:** de preferência começando em 0 s (veja acima), com o movimento difícil dentro, em 720p, com `referencias/partida_teste.png`.
- **Conferência:**
  ```bash
  python3 "$SKILL/scripts/comparar.py" teste/trecho.mp4 teste/gerado.mp4 teste/conf --inicio <inicio> --video-inteiro fonte/movimento.mp4
  python3 "$SKILL/scripts/folha_referencia.py" teste/gerado.mp4 teste/identidade.png --refs referencias/partida_teste.png fonte/sujeito_*.jpg --original teste/trecho.mp4 --n 8
  ```

## O que conferir no resultado

- **Pose:** em cada segundo, a mesma do vídeo (`lado_a_lado.png`).
- **Identidade:** mesmo rosto e mesma roupa de frente, de lado e de costas (`identidade.png`).
- **Membros:** mãos e pés sem dedo a mais, sem braço derretido e sem pé escorregando.
- **Cenário:** estável.
- **Câmera:** o movimento de câmera do vídeo foi mantido.

## Armadilhas próprias deste modo

| Sintoma | Causa provável | Correção |
|---|---|---|
| Rosto ou roupa mudam de costas | Faltou vista de costas | Incluir vista de costas |
| Mãos e pés deformam | Movimento rápido; proporções muito diferentes | Sujeito de proporções parecidas; avisar |
| O sujeito escorrega ou flutua | Câmera chacoalhando; pés fora do quadro no vídeo | Vídeo mais estável, com os pés no quadro |
| O cenário muda no meio | Imagem de partida vaga | Cenário descrito e fixo na partida |
| Começa noutro enquadramento e "pula" | A partida não é do 1º quadro do trecho gerado | Partida feita do quadro0 daquele trecho |
