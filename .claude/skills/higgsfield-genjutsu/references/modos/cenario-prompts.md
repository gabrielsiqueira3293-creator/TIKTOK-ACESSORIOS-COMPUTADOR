# Prompts da troca de cenário

Os prompts vão em inglês, porque os modelos seguem melhor. A conversa com a pessoa é em português. Troque tudo que estiver entre `< >` e nunca deixe um `< >` no prompt enviado.

## §1 Bíblia do cenário (`referencias/biblia.md`)

É um bloco fixo, colado **igual** nos prompts da mestre, das placas e da Genjutsu. Se mudar uma palavra, mude nos três e refaça o que depende dele.

```text
SCENE BIBLE: <nome curto do cenário>
Room: <tipo de ambiente e tamanho, ex.: a modern home office, medium size>.
Walls: <material e cor>. Ceiling: <material, cor, luminárias>. Floor: <material>.
Desk top: <material e cor | keep the original desk top>.
Background / window: <o que fica atrás dos monitores, ex.: a large window with blurred green trees, daylight>.
Fixed decor (always in the same place): <3 a 5 itens com posição, ex.: a tall plant to the left of the left monitor; a wooden shelf with books on the back wall, right side>.
Light: <mesma direção e cor do original, ex.: soft overhead white light from ceiling fixtures, slightly from the front-left; no colored light on the hands>.
Never show: people, extra screens (TV, phone, tablet, a second monitor, a framed picture that looks like a screen), readable text, logos or brand names, mirrors.
```

Como escolher bem:
- **Luz igual à do original.** A Genjutsu mantém a luz que bate nas mãos e nas telas. Um cenário com luz muito diferente (pôr do sol alaranjado num vídeo gravado com luz branca de teto) fica falso.
  - Se a pessoa pediu um cenário de luz diferente (estúdio escuro de neon, por exemplo), siga o combinado na Parada 0.
  - O padrão recomendado é manter a luz branca de cima e pôr a cor do estilo só no fundo. Ex.: `neon purple strip lights only on the back wall; the desk area keeps soft white overhead light`.
- **Fundo calmo.** Nada que se mexa (pessoas, TV ligada, ventilador) e nada que pareça uma tela.
- **Decoração fixa e nomeada.** É o que amarra as posições: a planta à esquerda do monitor 1 tem de continuar lá quando a câmera virar.

## §2 Imagem mestre (só para uso interno, nunca vai para a Genjutsu)

Referências: os quadros-chave de todas as posições.

```text
Using the reference photos only to understand the real desk setup, create ONE wide photorealistic photo of the whole room, seen from standing eye height behind the desk, showing every desk position in the same arrangement as in the references: <descrição da disposição, ex.: left, a black monitor on a black V-shaped stand; right, a Dell monitor on a desk arm with an open laptop in front of it>. Keep the monitors, stands and laptop identical to the references, with their screens showing the same content as in the references.
<SCENE BIBLE>
Natural phone-photo look, no stylization, 9:16.
```

Confira se a disposição dos monitores bate com o vídeo, se a decoração fixa aparece e se ninguém aparece.

## §3 Placa (edição do quadro-chave, uma por posição)

Uma placa para cada entrada do `telas.json`: posições e closes como o "1b".

Referências, nesta ordem:
1. o quadro real daquela entrada (a imagem que está sendo editada);
2. a imagem mestre.

```text
Edit the FIRST image. It is a frame from a handheld vertical phone video. Keep EXACTLY as they are, in the same place and size: the camera position, framing, crop, lens and perspective; every monitor, monitor stand or arm, laptop, keyboard and cable; <the hands and rings, se aparecerem>; and everything shown on every screen.
Replace ONLY the room around them (<walls, ceiling, background, window, decor | + desk top>) with the room from the SECOND image, as described:
<SCENE BIBLE>
Match the original light direction and color on the hands and screens. Do not add people, screens, text or logos. Keep the same framing as the first image, 9:16.
```

Depois de gerar:
- escolha a melhor das 2 variações (enquadramento mais fiel primeiro, cenário depois);
- rode o `restaurar_telas.py`;
- se o deslocamento passar de 5%, gere de novo, acrescentando no começo: `The output must overlay the first image exactly: same edges, same monitor positions.`

## §4 Prompt da Genjutsu (`hf_mult_replace_object`)

```text
Replace only the location around the desk with the room shown in the reference images. Keep the rest of the shot the same.
Camera: keep the exact camera path, framing, zoom and timing of the source video. It is ONE continuous handheld take with no cuts<; the fast pan at X–Y s must stay a continuous pan>.
Keep unchanged: the hands and rings, every monitor, stand, laptop, keyboard and cable.
Screens: every screen keeps exactly the content it shows in the source video at every moment. <Screen 1, left monitor: pink-and-black analytics dashboard (0–19 s)>. <Screen 2, Dell monitor: campaign comparison charts (19–29 s)>. <Screen 3, laptop: code editor text (19–29 s)>. Never turn a screen off, never move content from one screen to another, never add screens, TVs or phones.
No people. No new text or logos. Keep the original lighting on the hands and screens.
```

Notas:
- **Tempos:** no TESTE, conte do início do trecho (0 s = começo do trecho cortado). No FINAL, refaça os tempos para o vídeo inteiro e inclua as telas e posições que não estavam no trecho.
- **Viradas:** use a virada como o raio-X entrega (as vizinhas já vêm juntas, ex.: 18,6–19,4 s).
- Se aparecem telas alheias só de relance (na virada), acrescente: `The only screens in the room are the ones listed above.`
- Descreva cada tela **pelo lugar e pelo que mostra**, nunca só pelo número: o modelo não sabe o que é "Tela 2".
- Não ponha a bíblia inteira aqui: as placas já mostram o cenário, e texto demais compete com as regras de câmera e tela. Se o cenário sair errado no teste, aí acrescente 1 ou 2 frases da bíblia.
- Prompt curto e direto, com no máximo ~1.000 caracteres.

## Exemplo preenchido (ugc01, cenário de exemplo "home office claro")

Bíblia:
```text
SCENE BIBLE: bright home office
Room: a modern home office, medium size.
Walls: matte off-white plaster. Ceiling: white, with two flat round LED ceiling lights. Floor: light oak wood.
Desk top: light oak wood.
Background / window: a large window behind the monitors with sheer white curtains and soft daylight; blurred trees outside.
Fixed decor (always in the same place): a tall green plant in a white pot to the left of the left monitor; a low oak shelf with a few closed books and a ceramic vase on the back wall, right side; a small round speaker next to the laptop.
Light: soft overhead white light, slightly from the front-left, plus soft daylight from the window; no colored light on the hands.
Never show: people, extra screens (TV, phone, tablet, a second monitor, a framed picture that looks like a screen), readable text, logos or brand names, mirrors.
```

Genjutsu:
```text
Replace only the location around the desk with the room shown in the reference images. Keep the rest of the shot the same.
Camera: keep the exact camera path, framing, zoom and timing of the source video. It is ONE continuous handheld take with no cuts; the fast pan to the right at 18.6–19.4 s must stay a continuous pan.
Keep unchanged: the hand and its silver ring, both monitors, the V-shaped stand, the monitor arm, the laptop, keyboard and cables.
Screens: every screen keeps exactly the content it shows in the source video at every moment. Left monitor (0–18.6 s): pink-and-black analytics dashboard. Right Dell monitor (19.4–29.3 s): campaign comparison charts. Laptop below it (19.4–29.3 s): code editor text. Never turn a screen off, never move content from one screen to another, never add screens, TVs or phones.
No people. No new text or logos. Keep the original lighting on the hands and screens.
```

No TESTE do ugc01 (trecho de 16,4 a 21,4 s), a mesma frase vira `the fast pan to the right at 2.2–3.0 s must stay a continuous pan`. Ali só entram as telas do trecho: o close do menu na Tela 1 até 2,2 s, e as Telas 2 e 3 depois de 3,0 s.

## Vários cenários para o mesmo vídeo

O raio-X, o `telas.json` e o vídeo já subido são reaproveitados. Para cada cenário novo, faça uma bíblia, uma mestre e as placas, e rode o teste curto de cada cenário antes do final. Gere os finais um de cada vez, conferindo cada um, e não em lote às cegas.
