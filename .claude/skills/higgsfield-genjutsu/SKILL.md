---
name: higgsfield-genjutsu
description: Faz QUALQUER trabalho na Higgsfield Genjutsu em qualidade máxima, com um vídeo gravado de até 30 s, para trocar cenário ou ambiente; trocar produto, objeto ou roupa; trocar pessoa ou personagem; transferir movimento de um vídeo para outro personagem; redesenhar o vídeo num estilo (massinha, anime, 3D, pintura…); presets da galeria (Higgsfield, em alta, novos, Recreate) e animar um AI Influencer. Mantém o que tem de ficar (câmera, mãos, telas, identidade), sem corte inventado, tela apagada nem produto ou rosto mudando. Raio-X do vídeo, referências a partir dos quadros reais, teste curto barato, conferência contra o original e aprovação a cada etapa. Use SEMPRE que pedirem Genjutsu, troca de cenário, produto, roupa, pessoa ou rosto num vídeo, "faz esse personagem fazer o que eu fiz no vídeo", "deixa meu vídeo em estilo X" ou "recria esse vídeo da galeria", mesmo sem citar a Higgsfield. Não use para gerar vídeo do zero sem vídeo-fonte nem para edição comum (cortes, legendas, trilha).
---

# Higgsfield Genjutsu · qualquer troca, sem erro

Esta skill faz todo tipo de trabalho na Genjutsu com o mesmo método. Ela nasceu de um teste que deu errado: numa troca de cenário, o painel da pessoa virou um gráfico inventado, duas telas apagaram e a virada de câmera virou um corte seco. O caso está em `references/armadilhas.md`.

A lição vale para todos os modos: **a Genjutsu copia o que vê nas imagens de referência e tenta encaixar o vídeo nelas.** Referência errada dá vídeo errado. Por isso a skill monta e confere as referências antes de gastar no vídeo.

**Idioma:** fale com a pessoa no idioma dela. Os prompts enviados aos modelos ficam em inglês, porque eles seguem melhor.

## Física sem erro (obrigatório)

Nenhum vídeo sai com erro de física: nada flutua, nada se mexe sozinho (ferramenta sempre numa mão, braço saindo do
quadro), contato exato, queda que acelera, balanço que assenta, nada atravessa nada, escala e luz coerentes. Antes de
entregar, folha de quadros (começo, meio e fim de cada cena + cada instante de contato) conferida quadro a quadro contra
[`references/fisica.md`](references/fisica.md). Achou erro: corrige e confere de novo antes de mostrar.

## Acabamento de motion (obrigatório)

Todo vídeo sai com o acabamento dos 12 termos de motion: ease em tudo (nada anda linear), rastro na direção do
movimento em toda travessia rápida, nenhum corte seco sem motivo (a troca acontece dentro de um movimento: empurra,
forma que continua na cena seguinte, texto que vira janela, glitch só em virada), legenda palavra por palavra no tempo
da voz, no máximo um círculo à mão e uma cor de destaque por tela, brilho em um elemento só, grão leve por cima e som
em todo movimento. Regras, doses, o molde de roteiro "glossário animado" e a lista de conferência:
[`references/termos-motion.md`](references/termos-motion.md). Confira a lista na mesma folha de quadros da física.

Em vídeo de IA o termo vira vocabulário de câmera no prompt (pullback, parallax, motion blur de obturador de 180°,
match cut entre clipes) e acabamento na pós (grão e rastro com ffmpeg): §6 da referência. Texto sobreposto ao clipe
segue a §7 (palavra por palavra, uma palavra em serifa itálica, cor de destaque só na palavra-chave).

## 1 · Escolha o modo

Leia o pedido e escolha **um** modo. Depois abra a ficha dele e siga junto com as paradas abaixo.

| A pessoa quer… | Modo | Ferramenta | Ficha |
|---|---|---|---|
| o mesmo vídeo em outro lugar (escritório, casa, estúdio, rua) | **Cenário** | `generate_video` · `hf_mult_replace_object` | `references/modos/cenario.md` |
| trocar um produto, objeto ou roupa no vídeo | **Objeto** | `generate_video` · `hf_mult_replace_object` | `references/modos/objeto.md` |
| trocar a pessoa ou o personagem do vídeo | **Pessoa** | `generate_video` · `hf_mult_replace_object` | `references/modos/pessoa.md` |
| outra pessoa ou personagem fazendo os movimentos do vídeo (dança, gestos, andar, câmera) | **Movimento** | `generate_video` · `hf_mult_motion_control` | `references/modos/movimento.md` |
| o vídeo inteiro redesenhado num visual (Soft 3D, Knitted, CG Anime, Oil Paint…) | **Estilo** | `execute_preset` · `genjutsu-style:<id>` | `references/modos/estilo.md` |
| um preset da galeria, um "Recreate" da Home ou animar um AI Influencer sem vídeo próprio | **Galeria** | `get_presets` / `execute_preset` | `references/modos/galeria.md` |
| um vídeo novo do zero, **sem vídeo-fonte** | fora desta skill | — | ofereça o fluxo `/ugc-video` (`get_preset_instructions`) ou o Marketing Studio; se a pessoa gostou de um vídeo da galeria, use **Galeria** com as fotos dela |

Como decidir nos casos de dúvida:
- **Troca e movimento:** se o vídeo da pessoa é a base e algo nele muda, é troca. Se o vídeo só empresta o movimento para outro personagem, é **Movimento**.
- **Personagem ou AI Influencer:** se a pessoa tem um vídeo com o movimento ("meu personagem fazendo essa dança"), é **Movimento**, com a ficha do personagem como referência. Se ela quer escolher o movimento na galeria, é **Galeria**.
- **Cenário e estilo:** se a pessoa quer outro lugar com aparência real, é **Cenário**. Se quer outro visual (desenho, massinha, pintura) no vídeo todo, é **Estilo**.
- **Mais de uma troca** (cenário e produto, por exemplo): **uma passada por troca**.
  - Faça primeiro a troca que afeta mais área (em geral o cenário), com as 5 paradas, até o **final aprovado em 1080p**.
  - Esse final vira o vídeo-fonte da segunda passada: rode o raio-X nele de novo, confira o `telas.json` com `--previa` e faça o teste da segunda troca cortado dele.
  - Mais de 2 passadas degrada a imagem: avise.
- **Vídeo com tela de computador ou celular que precisa continuar legível:** só Cenário, Objeto e Pessoa preservam a tela. Movimento e Estilo redesenham o quadro inteiro, telas incluídas. Diga isso antes.
- **Genjutsu Lite** (mais barata, escolhe o modo sozinha, até 10 referências) não aparece nesta conexão. Se a pessoa quiser explorar ideias barato, sugira testar a Lite no site. A skill usa a Genjutsu completa.
- **Editing Room:** dentro de um projeto da Editing Room existe a versão `videoshop_genjutsu` (trechos de 0,5 a 30 s). Use-a só quando o trabalho já estiver na Editing Room (`get_preset_instructions` com `/editing-room`).

## 2 · As leis (valem para todos os modos)

1. **Só muda o que foi pedido.** Tudo o que não faz parte da troca fica como no original: câmera, enquadramento, tempo, mãos, telas, fundo ou pessoa.
2. **A câmera não inventa nada.** Nenhum corte novo, nenhum salto, nenhuma transição que não existe no vídeo-fonte (no modo Movimento, o vídeo-fonte é o vídeo do movimento).
3. **O que entra fica fiel e estável.** Produto com o logo e a cor certos, rosto que não muda de pessoa, estilo que não pisca, do primeiro ao último quadro.
4. **Nada novo roubando a atenção.** Sem pessoas, telas, textos ou logos que ninguém pediu.
5. **Nada é gerado sem orçamento aprovado, nada é entregue sem conferência.**

A ficha de cada modo detalha o que cada lei significa ali.

## 3 · O que precisa ter

- **A Higgsfield conectada ao Claude** (o conector/MCP oficial da Higgsfield), numa conta com créditos. A Genjutsu não aceita geração grátis por essa conexão. Veja o saldo com `balance`.
- **ffmpeg/ffprobe** no PATH e **Python 3.9+** com as dependências: `pip install -r "$SKILL/requirements.txt"` (numpy, pillow, opencv-python-headless).
- **Rede:** se o Claude roda num ambiente com rede restrita (por exemplo, uma sessão na nuvem), libere `upload.higgsfield.ai` e o host de CDN que aparece nas URLs que a Higgsfield devolve. Se um download for bloqueado, libere o host daquela URL.
- **Windows:** use `python` no lugar de `python3` e `$env:SKILL` (PowerShell) no lugar de `$SKILL`. Os scripts são todos em Python e rodam em Windows, macOS e Linux.
- Antes da primeira geração, carregue uma vez `get_preset_instructions` com `{preset: "/genjutsu"}`, como o servidor pede.

## 4 · Pasta de trabalho e scripts

Os comandos rodam **de dentro da pasta do vídeo**, chamando os scripts pelo caminho da skill:

```bash
SKILL=<caminho desta skill>          # a pasta onde está este SKILL.md
mkdir -p genjutsu/<nome>/{fonte,raio-x,referencias,teste,final} && cd genjutsu/<nome>
```

```
genjutsu/<nome>/
  fonte/        vídeo ORIGINAL (nunca o que passou pelo WhatsApp) e as fotos que a pessoa mandou
  raio-x/       relatório, folha, quadros-chave, telas.json, mapa
  referencias/  bíblia ou ficha do que entra, imagens montadas e conferências
  teste/        trecho, resultado, conferência
  final/        resultado, conferência, vídeo entregue
  plano.md      modo, media_ids, job_ids, custos, decisões e aprovações (o diário do vídeo)
```

| Script | Para quê | Modos |
|---|---|---|
| `raio_x.py` | posições de câmera, viradas, cortes, closes, quadros-chave | todos |
| `grade.py` | grade de coordenadas para marcar regiões | Cenário, Objeto, Pessoa |
| `mapa_telas.py` | mapa do que fica (amarelo), sai (vermelho) e troca (azul) | Cenário, Objeto, Pessoa |
| `restaurar_telas.py` | cola as telas originais nas imagens de referência | Cenário, Objeto, Pessoa |
| `subir_higgsfield.py` | envia arquivos para a Higgsfield | todos |
| `cortar_trecho.py` | corta o trecho do teste (4 a 30 s) | todos |
| `comparar.py` | gerado contra o original: cortes, viradas, telas, áudio, lado a lado | todos |
| `folha_referencia.py` | referências ao lado do gerado, do início ao fim (identidade) | Objeto, Pessoa, Movimento, Estilo |
| `finalizar.py` | áudio original e MP4 final | todos |

Cada script explica o próprio uso se rodar sem argumentos.

## 5 · As 5 paradas (iguais em todos os modos)

Nunca pule uma parada. A ficha do modo diz o que fazer em cada uma.

### Parada 0 · Pedido e orçamento
1. **Modo:** escolha pela tabela da seção 1 e anote no `plano.md`.
2. **Vídeo-fonte:** arquivo original, de 4 a 30 s.
   - Vídeo do WhatsApp chega em ~464p, borrado: sirva-se dele só para prévia e peça o original (no chat ou pelo Drive, como arquivo).
   - Quando o original chegar, refaça o raio-X.
   - Maior que 30 s: divida nas viradas de câmera.
3. **O que entra:** fotos do produto ou da pessoa, descrição do cenário, nome do estilo, preset escolhido. A ficha diz o que é obrigatório.
   - Salve as fotos com nome fixo, porque os comandos usam esses nomes: `fonte/produto_1.jpg`, `fonte/pessoa_1.jpg`, `fonte/sujeito_1.jpg`…
4. **Orçamento estimado:**
   - rode `balance` e estime pela tabela de `references/higgsfield.md`: troca e movimento custam 3, 7 e 20 créditos por segundo em 480p, 720p e 1080p; cada imagem de referência em alta qualidade, 2k, custa 2;
   - diga a estimativa do teste e do final antes de começar.
   - A **cotação exata** só sai depois de subir os arquivos, na Parada 3; a do Estilo vem do `get_presets` com o vídeo já subido.
5. **Conflitos:** antes de seguir, avise o que o modo não consegue manter. Exemplos: tela legível no Estilo; voz que não combina com a pessoa nova; luz muito diferente no Cenário.

### Parada 1 · Raio-X e mapa (grátis)
1. Rode `python3 "$SKILL/scripts/raio_x.py" fonte/video.mp4 raio-x/`. Olhe a `folha.png` e os quadros-chave, e corrija o que o olho discordar.
2. **Cenário, Objeto e Pessoa** (e Galeria em modo de troca): marque as regiões no `raio-x/telas.json` (formato em `references/telas-json.md`):
   - o que **fica igual**, principalmente telas;
   - o que **sai** (`"remover": true`);
   - o que **é trocado** (`"troca": true`).
   - Use o `grade.py` e confira com `restaurar_telas.py --previa`, que desenha todas as regiões nas cores do mapa.
   - Depois rode `python3 "$SKILL/scripts/mapa_telas.py" raio-x/telas.json raio-x/mapa.png`.
3. **Movimento e Estilo** não precisam de `telas.json` nem de mapa: mande a `raio-x/folha.png`.
4. **Mande o mapa ou a folha com o plano:** modo, o que muda, o que fica, as referências que serão feitas e o custo estimado. **Só siga com o ok.**

### Parada 2 · Referências (barato)
É aqui que o resultado se decide. A ficha do modo diz quais imagens montar e como.

Regras gerais:
- **Toda referência é verdade.** Tudo o que aparece nela pode ir para o vídeo, inclusive telas apagadas, outro programa ou outra pessoa ao fundo.
- **Enquadramento:**
  - Referência de cena: só com enquadramento que existe no trecho gerado.
  - Referência de objeto ou pessoa: fundo limpo, sem cena.
- **Fotos reais vencem fotos geradas.** Logo, rosto e roupa vêm de foto real sempre que houver.
- **Telas:** se o vídeo tem telas que ficam, cole as originais nas referências de cena com `restaurar_telas.py`.
- **Antes do vídeo:** mostre as referências e as conferências e **só siga com o ok.** Depois suba tudo e anote os media_ids.

### Parada 3 · Teste curto (barato)
1. **Corte o trecho mais difícil** com `python3 "$SKILL/scripts/cortar_trecho.py" fonte/video.mp4 <inicio> <duracao> teste/trecho.mp4`, de 5 a 8 s. O mais difícil é a virada, a mão na frente do objeto ou o rosto de perfil.
2. **Suba o trecho e as referências** que valem para ele, e faça a **cotação exata** em 720p. Diga o valor e espere o ok.
3. **Gere em 720p**, com os tempos do prompt contados a partir do início do trecho:
   - **Cenário, Objeto, Pessoa, Movimento** (e Galeria pelo caminho A): `estimate_video_cost`, depois `generate_video({"params": {"ref": "<quote_ref>"}})`, depois `jobs_wait`;
   - **Estilo:** preço pelo `get_presets` com `initial_inputs`, depois `execute_preset` (veja a ficha);
   - **Se der timeout, não reenvie** antes de conferir o job.
4. **Confira:**
   ```bash
   python3 "$SKILL/scripts/comparar.py" teste/trecho.mp4 teste/gerado.mp4 teste/conf --inicio <inicio> --video-inteiro fonte/video.mp4 [--telas raio-x/telas.json]
   python3 "$SKILL/scripts/folha_referencia.py" teste/gerado.mp4 teste/identidade.png --refs <fotos de fonte/> --original teste/trecho.mp4   # Objeto, Pessoa, Movimento, Estilo
   ```
   Depois **assista com som.**
5. **Mostre à pessoa** e **só siga com o ok.**
   - Reprovado: diagnostique pela ficha e por `references/armadilhas.md`, corrija a causa e teste de novo.
   - Depois de 2 reprovações, pare e converse antes de gastar mais.

### Parada 4 · Final e entrega
1. **Gere o vídeo inteiro em 1080p** com as referências aprovadas e o prompt do teste, com os tempos refeitos para o vídeo inteiro.
2. **Confira de novo** e assista do começo ao fim com som (`references/conferencia.md`):
   ```bash
   python3 "$SKILL/scripts/comparar.py" fonte/video.mp4 final/gerado.mp4 final/conf [--telas raio-x/telas.json]
   python3 "$SKILL/scripts/folha_referencia.py" final/gerado.mp4 final/identidade.png --refs <fotos de fonte/> --original fonte/video.mp4 --n 12
   ```
3. **Áudio:** `python3 "$SKILL/scripts/finalizar.py" final/gerado.mp4 fonte/video.mp4 final/<nome>_final.mp4 manter`. Use `original` se o áudio veio ausente ou fora de sincronia.
4. **Entregue:**
   - o MP4;
   - o `lado_a_lado.png`;
   - o resumo da conferência;
   - os créditos gastos.

   Nunca esconda um REPROVADO.

## 6 · Nunca

- Gerar o final sem teste aprovado, ou entregar em 480p. A única exceção são os presets da galeria rodados como estão e o widget do AI Influencer, que não deixam cortar um trecho: diga antes que não há teste e só siga com o ok explícito.
- Mandar para a Genjutsu:
  - referência com tela apagada ou diferente, ou com gente ou objeto que não deveria aparecer;
  - referência com enquadramento que não existe no vídeo.
- Usar o personagem ou as imagens de exemplo de um preset da galeria no lugar das referências da pessoa.
- Trocar o rosto de alguém que não autorizou. Só a própria pessoa, um ator contratado ou um personagem criado.
- Reenviar uma geração por timeout sem conferir o job.
- Entregar sem `comparar.py`, sem olhar as imagens e sem assistir.

## 7 · Referências

- **Fichas dos modos:** `references/modos/cenario.md` (com `cenario-prompts.md`), `objeto.md`, `pessoa.md`, `movimento.md`, `estilo.md`, `galeria.md`.
- `references/higgsfield.md`: modelos, parâmetros, custos, upload e download, formato exato das chamadas.
- `references/armadilhas.md`: o caso que originou a skill, a tabela de diagnóstico e o plano B das telas.
- `references/conferencia.md`: o que olhar nas referências, no teste e no final, por modo.
- `references/telas-json.md`: formato do `telas.json` (regiões que ficam, saem ou trocam).
