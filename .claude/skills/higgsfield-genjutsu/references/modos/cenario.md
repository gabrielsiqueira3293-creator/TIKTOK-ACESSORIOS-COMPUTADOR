# Modo Cenário: o mesmo vídeo em outro lugar

Modelo: `generate_video` com `hf_mult_replace_object`. Entradas:
- o vídeo-fonte (`video_references`);
- as placas do cenário (`image_references`), uma por enquadramento.

Prompts: `cenario-prompts.md`.

## O que cada lei significa aqui

1. **Só o ambiente muda:** paredes, teto, fundo, janela, decoração e, se combinado, o tampo da mesa. Mãos, anéis, monitores, suportes, notebook, teclado e cabos ficam.
2. **A câmera faz o mesmo caminho:** mesmas viradas, mesmo zoom, nenhum corte novo.
3. **Cada tela mostra sempre o mesmo programa, na mesma tela.** Nenhuma tela apaga, troca de conteúdo ou recebe o conteúdo de outra.
4. **Sem pessoas, sem telas a mais** (TV, celular, tablet, segundo monitor), sem texto ou logo nas paredes.

## Parada 0 · o que combinar

- **Cenário:** descrição ou foto. Pergunte só o que faltar: estilo, hora do dia, cor dominante, o que não pode aparecer.
- **Luz:** se o cenário pedido tem luz muito diferente da do vídeo (estúdio escuro de neon num vídeo gravado com luz branca de teto), explique a troca e deixe a pessoa escolher.
  - (a) **Recomendado:** manter a luz do original e pôr o estilo na cor e nos materiais do fundo. Ex.: neon só na parede de trás.
  - (b) Mudar a luz, com risco de as mãos e as telas mudarem.
- **Tampo da mesa:** confirme se pode mudar.

## Parada 1 · enquadramentos e telas

1. O `raio_x.py` entrega as posições de câmera, o quadro-chave (o nítido mais aberto) e um aviso quando a câmera chega 1,4× mais perto ou mais.
2. **Defina as placas.** Regra: toda placa é a edição de um quadro real, com um enquadramento que existe no trecho gerado.
   - Uma placa por posição de câmera.
   - Mais uma placa quando o close mostra ambiente ou partes da tela que não estão no quadro-chave. Registre como "1b" no `telas.json`.
   - Close que só mostra a tela, sem ambiente: não precisa de placa.
3. **Liste todas as telas** e marque os cantos de cada uma.
   - Tela alheia que aparece num quadro-chave: `"remover": true`.
   - Tela que só aparece de relance numa virada: fica fora do `telas.json`; a bíblia e o prompt cuidam dela.

## Parada 2 · bíblia, mestre e placas

1. **Bíblia** (`referencias/biblia.md`, modelo em `cenario-prompts.md` §1): texto fixo, colado igual em todos os prompts. Contém:
   - materiais e cores;
   - decoração fixa e onde ela fica;
   - a luz combinada;
   - o que nunca pode aparecer.
2. **Suba os quadros-chave** com `media_upload`, depois `subir_higgsfield.py`, depois `media_confirm`.
3. **Imagem mestre** (§2): a sala inteira, com a disposição real das mesas, gerada com os quadros-chave como referência.
   - Obrigatória quando houver 2 posições ou mais.
   - **Nunca vai para a Genjutsu.**
4. **Placas** (§3): edição do quadro real, com a mestre como segunda referência.
   - Parâmetros: `gpt_image_2_6`, `quality: "high"`, `resolution: "2k"`, `aspect_ratio` do vídeo, `count: 2`.
5. **Cole as telas originais:**

   ```bash
   python3 "$SKILL/scripts/restaurar_telas.py" --telas raio-x/telas.json --posicao <id> --placa referencias/placa_<id>.png --saida referencias/placa_final_<id>.png
   ```

   - Deslocamento acima de 5%: refaça a placa.
   - "NÃO CONFIRMADO": olhe a conferência; se as telas não caírem no lugar, refaça.
6. **Confira** cada placa (`../conferencia.md`, seção Referências), mostre à pessoa e só siga com o ok.

## Parada 3 · teste

- **Trecho:** a virada de câmera ou a passagem entre posições, com ~2 s antes e depois.
- **Placas:** só as dos enquadramentos que aparecem no trecho, em ordem. Ex. ugc01, trecho 16,4–21,4 s: placa 1b (close do menu) e placa 2; nunca a placa 1 aberta.
- **Prompt:** §4, com os tempos contados do início do trecho.
- **Conferência:** `comparar.py` com `--telas`, `--inicio` e `--video-inteiro`.

## Parada 4 · final

- **Geração:** todas as placas, em ordem cronológica, e o prompt com os tempos do vídeo inteiro.
- **Conferência:** `comparar.py` com `--telas`. Assista com som.

## Armadilhas próprias deste modo

| Sintoma | Causa provável | Correção |
|---|---|---|
| Tela com outro programa | Placa com tela diferente; fonte borrada; prompt sem as telas | `restaurar_telas.py`; arquivo original; descrever cada tela no prompt |
| Tela apagada | Alguma referência com monitor desligado | Nunca mandar tela apagada |
| Corte seco ou câmera pulando | Placa com enquadramento que não existe no trecho; placas incoerentes | Placas só de quadros reais do trecho; mestre fora; "ONE continuous take" |
| Câmera mais longe ou mais perto | Mesma causa acima | Refazer a placa com deslocamento acima de 5% |
| Pessoas no fundo | Cenário com lugar para gente (escritório aberto, café) | "Never show: people"; preferir ambientes privados |
| Cenário pisca ou muda | Placas incoerentes; bíblia vaga | Mestre e decoração fixa nomeada |
| Luz falsa nas mãos | Luz da bíblia diferente da original | Mesma direção e cor de luz |

O caso completo do ugc01 e o plano B das telas estão em `../armadilhas.md`.
