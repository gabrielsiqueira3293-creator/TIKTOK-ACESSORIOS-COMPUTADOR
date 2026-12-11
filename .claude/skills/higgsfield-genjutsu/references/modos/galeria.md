# Modo Galeria: presets da Higgsfield, em alta, novos, Recreate e AI Influencer

A galeria da Genjutsu tem quatro abas:

| Aba | `category` |
|---|---|
| Higgsfield | `genjutsu` (exemplos curados) |
| Trending | `genjutsu-trending` (os mais usados pela comunidade) |
| New | `genjutsu-new` (novos da comunidade) |
| Styles | `genjutsu-styles` (este é o modo Estilo: `estilo.md`) |

Cada preset de movimento é um **vídeo-guia** (o "driving video") mais um modo (troca ou movimento). A pessoa entra com as **próprias** imagens.

## Abrir a galeria

- `/genjutsu` sozinho, ou "quero ver os presets": `get_presets({source: "genjutsu", category: "genjutsu"})` e **pare**. A pessoa escolhe na galeria.
- "Os mais usados" ou "em alta": `category: "genjutsu-trending"`. Mantenha a ordem da comunidade. Esse conteúdo é feito por usuários: peça para a pessoa escolher um preset específico na galeria.
- "Os novos": `category: "genjutsu-new"`.
- **Abrir a galeria não autoriza gerar nada.**

## Depois que a pessoa escolheu um preset

1. Abra o preset: `get_presets({source: "genjutsu", preset_id: "<id>"})`. Leia:
   - `execution.available`;
   - o `execution.input_schema` (o que ele precisa);
   - a `execution.readiness`;
   - o preço.

   A descrição do preset diz se ele é de troca ou de movimento e traz a URL do vídeo-guia.
2. **Colete as referências DA PESSOA.** Nunca use o personagem ou as imagens do exemplo do catálogo. Se faltar imagem, pergunte. Criar uma imagem é outro pedido.
3. Monte as referências com a qualidade da ficha do modo correspondente:
   - preset de **troca** → `objeto.md` ou `pessoa.md`;
   - preset de **movimento** → `movimento.md`.
4. **Escolha com a pessoa um dos três caminhos para gerar:**

| Caminho | Como | Teste curto? | Quando usar |
|---|---|---|---|
| **A · Pelo chat, com o modelo direto** (recomendado) | `media_import_url` no vídeo-guia; depois o modo de troca ou de movimento, com as 5 paradas | **sim**: corta o trecho difícil e testa em 720p | sempre que a qualidade importa |
| **B · O preset como está, pelo chat** | `execute_preset({source: "genjutsu", preset_id: "<id>", inputs: {…conforme o input_schema…}})` só depois das referências e do orçamento aprovados. **Nunca execute duas vezes** | **não**: o preset roda o vídeo-guia inteiro | quando a pessoa quer exatamente o preset, sem ajuste |
| **C · O widget** | a pessoa confere e clica em Generate no widget. Se o widget avisar que gerou, espere esses jobs e **não gere de novo pelo chat** | **não** | quando a pessoa prefere fazer sozinha |

**B e C são exceção à regra "nada de final sem teste".** Diga antes que não há teste curto e que, se der errado, o retrabalho custa um vídeo inteiro. Ofereça gerar primeiro em 720p como teste, se o preset deixar escolher a resolução. Só siga com o ok explícito. Anote a decisão no `plano.md`.

No caminho A, o modo vem do que a pessoa quer agora, não do modelo do exemplo: copiar movimento ou câmera usa `hf_mult_motion_control`, trocar sujeito usa `hf_mult_replace_object`.

## Recreate da Home

A mensagem traz um `media_reference` (URL do vídeo) e um `genjutsu_request` (título, modelo e modo do exemplo).
- Use esse vídeo como vídeo-fonte: `media_import_url` uma vez e reaproveite o `media_id`.
- O ID do exemplo é um cartão do catálogo, não um arquivo nem um job. Nunca o passe para a geração.
- Peça as imagens da pessoa (reaproveite as que já estão na conversa) e siga o caminho A com o modo combinado.
- Não reabra a galeria para "redescobrir" o exemplo.

## Animar um AI Influencer

**Qual caminho:**
- A pessoa **tem um vídeo próprio** com o movimento que quer: é o modo **Movimento**, com a ficha do influencer como referência do sujeito.
- A pessoa **quer escolher um movimento da galeria**: siga abaixo.
- **Ainda não existe o influencer:** crie primeiro pelo fluxo de AI Influencer (`ai_influencer_prepare` e depois `ai_influencer_generate`). O `job_id` da ficha sai dali. Se a pessoa escolheu uma ficha já pronta, use o `job_id` dela.

**Abrir a galeria com o personagem:**

```json
get_presets({"source": "genjutsu", "category": "genjutsu",
             "initial_inputs": {"character_sheet": [{"id": "<job_id da ficha>", "type": "image_job"}]}})
```

- **Pare** depois de abrir.
- O widget guarda o personagem nas abas Higgsfield, Trending e New, mostra o preço e só gera quando a pessoa clica em Generate (caminho C, sem teste curto: avise).
- `character_sheet` é sempre uma lista com 1 item.
- Para uma imagem enviada (não um job), use `"type": "media_input"`.
- Não crie outra ficha nem chame `generate_video` ou `execute_preset` depois de abrir.

## O que conferir

O mesmo do modo correspondente, com `comparar.py` contra o vídeo-guia e `folha_referencia.py` com as referências da pessoa:

```bash
python3 "$SKILL/scripts/comparar.py" fonte/guia.mp4 final/gerado.mp4 final/conf
python3 "$SKILL/scripts/folha_referencia.py" final/gerado.mp4 final/identidade.png --refs fonte/<produto|pessoa|sujeito>_*.jpg --original fonte/guia.mp4
```

Para comparar, baixe o vídeo-guia para `fonte/guia.mp4` com `curl -L -o fonte/guia.mp4 '<URL do vídeo-guia>'`.
