# Higgsfield: o que usar e como chamar

Conferido em 26/11/2026 pelo conector oficial da Higgsfield (MCP). Preços e limites mudam: recote sempre. Se um parâmetro for recusado, consulte `models_explore` com `action: "get"` e o `model_id`.

## Modelos e ferramentas da Genjutsu

| Modo | Como chamar | Entradas | Resolução |
|---|---|---|---|
| Cenário, Objeto, Pessoa | `generate_video` · `hf_mult_replace_object` | 1 vídeo de 4 a 30 s (`video_references`) + 1 a 30 imagens (`image_references`) | 480p, 720p, 1080p |
| Movimento | `generate_video` · `hf_mult_motion_control` | 1 vídeo de movimento (`video_references`) + 1 a 49 imagens (`image_references`) | 480p, 720p, 1080p |
| Estilo | `execute_preset` · `genjutsu-style:<id>` | `video` (1), `references` (0 a 5), `resolution`, `prompt` | 480p, 720p, 1080p |
| Galeria | `get_presets` (abrir ou preparar); gerar pelo modelo direto (caminho A), `execute_preset` com o preset como está (caminho B) ou o widget (caminho C) | conforme o `input_schema` do preset | conforme o preset |
| Dentro da Editing Room | `generate_video` · `videoshop_genjutsu` | 1 trecho de 0,5 a 30 s + 1 a 30 imagens | 480p, 720p, 1080p |
| Imagens de referência | `generate_image` · `gpt_image_2_6` | até 16 imagens | 1k, 2k, 4k |

- A **Genjutsu Lite** (out/2026: ~1/3 do preço, até 10 referências, escolhe o modo sozinha) não aparece nesta conexão. Só existe no site.
- Não existe máscara nem pincel. O controle é o prompt mais as referências.
- Comportamento observado: a saída da troca veio em **24 fps** (o original tinha 30) e com o áudio original em sincronia.

## Custos (cotação completa de 26/11/2026)

Cotado com `estimate_video_cost` e `estimate_image_cost` em vídeos de 5, 10, 15 e 29,3 s. Os preços mudam: a skill sempre recota antes de gerar.

**Vídeo, créditos por segundo do vídeo-fonte:**

| Modelo | 480p | 720p | 1080p |
|---|---|---|---|
| `hf_mult_replace_object` (Cenário, Objeto, Pessoa) | 3 | 7 | 20 |
| `hf_mult_motion_control` (Movimento) | 3 | 7 | 20 |
| `videoshop_genjutsu` (Editing Room) | 3 | 7 | 20 |

**Exemplos prontos (créditos):**

| Duração | 480p | 720p | 1080p |
|---|---|---|---|
| 5 s (teste curto) | 15 | 35 | 100 |
| 8 s (teste longo) | 24 | 56 | 160 |
| 10 s | 30 | 70 | 200 |
| 15 s | 45 | 105 | 300 |
| 30 s (máximo) | 90 | 210 | 600 |

- **Arredondamento:** num vídeo de 29,3 s, a troca cobrou 30 s (90 / 210 / 600) e o movimento cobrou 29 s (87 / 203 / 580). Conte com o segundo cheio para cima.
- **Quantidade de referências** (1 ou mais imagens) não mudou o preço.
- **Estilo** (`execute_preset` com `genjutsu-style:<id>`): a API não informou preço antes de gerar (o `get_presets` não trouxe `execution.cost_credits`). Avise a pessoa e confira o gasto pelo `balance` depois do teste.
- **Genjutsu Lite:** não está nesta conexão. No site, é anunciada por ~1/3 do preço.

**Imagens de referência, `gpt_image_2_6` em 9:16 (créditos por imagem):**

| Qualidade | 1k | 2k | 4k |
|---|---|---|---|
| low | 0,75 | 1,25 | 1,75 |
| medium | 1 | 1,75 | 2,75 |
| high | 1,25 | **2** | 3,25 |
| xhigh | 2 | 3,5 | 5,5 |
| max | 4,5 | 7 | 12 |

- A skill usa **high, 2k** (2 créditos).
- `count: 2` cobra 2 imagens (4 créditos em high, 2k).
- As imagens de referência que entram no pedido não mudam o preço.

**Orçamento típico de um trabalho de 30 s:**
- de 4 a 10 imagens de referência: 8 a 20 créditos;
- 1 teste de 5 a 8 s em 720p: 35 a 56 créditos;
- 1 final em 1080p: 600 créditos.

Total: **≈ 650 a 680 créditos**. Com um teste refeito, some mais 35 a 56.

A conta gratuita não compra créditos avulsos. `show_plans_and_credits` mostra os planos e os links.

## Subir um arquivo

1. Chame `media_upload` com `filename` e `content_type`, ou `files: [...]`. Ele devolve `upload_url` e `media_id`.
2. Rode `python3 "$SKILL/scripts/subir_higgsfield.py" <arquivo> '<upload_url>' [content-type]`.
   - O PUT precisa do cabeçalho `If-None-Match: *`; o script já manda.
   - 403 de proxy: a rede do seu ambiente está bloqueando `upload.higgsfield.ai`. Libere esse host.
3. Chame `media_confirm` com `type` (`video` ou `image`) e os `media_ids`.

Cada `media_id` aceita um envio só.

**Vídeo ou imagem que está numa URL** (vídeo-guia de preset, Recreate): `media_import_url` uma vez, e reaproveite o `media_id` que ele devolver.

## Gerar imagem de referência

```json
generate_image({"params": {
  "model": "gpt_image_2_6",
  "prompt": "<prompt da ficha do modo>",
  "medias": [
    {"role": "image_references", "value": "<quadro real: a imagem sendo editada vai PRIMEIRO>"},
    {"role": "image_references", "value": "<mestre, foto do produto ou da pessoa>"}
  ],
  "quality": "high", "resolution": "2k", "aspect_ratio": "9:16", "count": 2
}})
```

Uma geração pronta pode entrar como referência pelo `job_id`. Para cotar, use `estimate_image_cost` com os mesmos `params`.

## Gerar vídeo com modelo direto (troca e movimento)

1. Cote:

```json
estimate_video_cost({"params": {
  "model": "hf_mult_replace_object",
  "prompt": "<prompt da ficha>",
  "medias": [
    {"role": "video_references", "value": "<media_id do vídeo ou trecho>"},
    {"role": "image_references", "value": "<referência 1>"},
    {"role": "image_references", "value": "<referência 2>"}
  ],
  "resolution": "720p"
}})
```

   No modo Movimento, `"model": "hf_mult_motion_control"`.
2. A cotação devolve `quote_ref` e `input_check`. Diga o custo à pessoa.
3. Gere exatamente o cotado: `generate_video({"params": {"ref": "<quote_ref>"}})`.
4. Espere com `jobs_wait({"jobs": [{"index": 0, "job_id": "<id>"}], "timeout_seconds": 15})`, repetindo enquanto `all_terminal` for falso.
5. Baixe: `curl -L -o <pasta>/gerado.mp4 '<url do resultado>'`.

## Campos do `get_presets` usados pela skill

| Campo | Para quê |
|---|---|
| `source: "genjutsu"` + `category` | `genjutsu`, `genjutsu-trending`, `genjutsu-new` ou `genjutsu-styles` |
| `query` | procurar pelo nome (ex.: o nome do estilo); não combina com `preset_id` |
| `preset_id` | abrir um preset específico (`genjutsu:…` ou `genjutsu-style:…`) |
| `initial_inputs` | preencher o preset com media_ids confirmados (`video`, `references`, `resolution`) ou com `character_sheet: [{id, type: "image_job" \| "media_input"}]` |
| resposta: `items[].preview_url` | vídeo de exemplo do preset, para mostrar à pessoa (nunca é entrada) |
| resposta: `execution.available` / `input_schema` / `readiness` | se dá para gerar, o que falta e o formato das entradas |
| resposta: `execution.cost_credits` | o preço, quando vem; se não vier, diga que não apareceu |

## Gerar com preset (estilo e galeria)

1. Abra o preset e prepare:

```json
get_presets({"source": "genjutsu", "preset_id": "genjutsu-style:<id>",
             "initial_inputs": {"video": ["<media_id>"], "references": ["<media_id>"], "resolution": "720p"}})
```

2. Leia `execution.available`, `execution.input_schema`, `execution.readiness` e o preço (se vier).
3. Só quando a pessoa pedir para gerar:

```json
execute_preset({"source": "genjutsu", "preset_id": "genjutsu-style:<id>",
                "inputs": {"video": ["<media_id>"], "references": [], "resolution": "720p", "prompt": "<opcional>"}})
```

4. Siga as instruções de job que voltarem. **Nunca execute duas vezes.**
5. Se o widget já gerou (a pessoa clicou em Generate), espere esses jobs e não gere de novo.

## Regras de dinheiro

- **Timeout em geração:** não reenvie. O pedido pode ter entrado; consulte o job antes.
- **Job `failed`, `nsfw` ou `ip_detected`:** o motivo vem em `error`. Conte à pessoa e não tente contornar uma recusa.
- **Papéis das mídias:** `video`/`image` viram `video_references`/`image_references` sozinhos (o retorno avisa em `adjustments`).
