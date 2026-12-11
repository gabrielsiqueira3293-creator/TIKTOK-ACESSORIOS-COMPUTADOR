# `telas.json`: as regiões de cada enquadramento (o que fica, sai ou troca)

É usado por `restaurar_telas.py`, `comparar.py` e `mapa_telas.py`. Fica em `raio-x/telas.json`, e os caminhos dos quadros são relativos à pasta `raio-x/`.

Apesar do nome, guarda qualquer região:
- **telas que ficam iguais** (o padrão): são coladas nas referências e conferidas no resultado;
- **o que sai** (`"remover": true`);
- **o que é trocado** (`"troca": true`, como o produto no modo Objeto ou a pessoa no modo Pessoa): aparece em azul no mapa, não é colado nem conferido como tela.

## Estrutura

```
{
  "video": "<nome curto do vídeo>",                 (opcional, só para registro)
  "posicoes": [                                     uma entrada por placa que vai para a Genjutsu
    {
      "id": "1",                                    texto ou número; closes extras: "1b", "2b"...
      "quadro": "quadros_chave/<arquivo>.png",      o quadro real que vira placa
      "tempo_s": 5.2,                               segundo do vídeo de onde saiu o quadro
      "inicio_s": 0.0, "fim_s": 10.0,               trecho em que esse enquadramento vale
      "trecho": "0 a 10 s (aberto)",                texto livre para o mapa
      "telas": [
        {
          "nome": "Tela 1",                          o mesmo nome em todas as entradas onde a tela aparece
          "conteudo": "monitor da esquerda, painel de métricas rosa e preto",
          "cantos": [[x, y], [x, y], [x, y], [x, y]],
          "remover": false,                          true = tela alheia que deve SAIR do cenário
          "troca": false                             true = é o que vai ser TROCADO (produto, pessoa)
        }
      ]
    }
  ]
}
```

Os campos com mais detalhe:
- **`inicio_s` / `fim_s`**: o `comparar.py` confere 3 momentos dentro desse trecho. Sem eles, confere só o `tempo_s`.
- **`cantos`**: 4 pontos (x, y) de 0 a 1 sobre o `quadro`, **nesta ordem**: cima-esquerda, cima-direita, baixo-direita, baixo-esquerda.
  - Marque a **área iluminada da tela**, sem a moldura e sem o "queixo" do monitor (a faixa com a marca).
  - Se a tela passa da borda da imagem, use 0 ou 1 naquele lado.
- **`remover: true`**: a tela não é colada na placa nem conferida, e aparece em vermelho no mapa. Tela que só aparece de relance numa virada não entra aqui; a bíblia e o prompt cuidam dela.
- **`troca: true`**: a região do que vai ser trocado. Marque o contorno aproximado (4 cantos em volta do objeto ou da pessoa). Serve para o mapa e para combinar o plano.

## Exemplo real (ugc01)

```json
{
  "video": "ugc01",
  "posicoes": [
    {"id": 1, "quadro": "quadros_chave/posicao1_05.20s.png", "tempo_s": 5.2,
     "inicio_s": 0.0, "fim_s": 10.0, "trecho": "0 a 10 s (aberto)",
     "telas": [{"nome": "Tela 1", "conteudo": "monitor da esquerda, painel de métricas rosa e preto",
                "cantos": [[0, 0.178], [1, 0.176], [1, 0.776], [0, 0.778]]}]},
    {"id": "1b", "quadro": "quadros_chave/posicao1b_14.20s.png", "tempo_s": 14.2,
     "inicio_s": 10.0, "fim_s": 18.6, "trecho": "close de 10 a 18,6 s (dentro da posição 1)",
     "telas": [{"nome": "Tela 1", "conteudo": "monitor da esquerda, close no menu lateral do painel",
                "cantos": [[0, 0.112], [1, 0.118], [1, 1], [0, 1]]}]},
    {"id": 2, "quadro": "quadros_chave/posicao2_24.60s.png", "tempo_s": 24.6,
     "inicio_s": 19.4, "fim_s": 29.3, "trecho": "19,4 a 29,3 s",
     "telas": [{"nome": "Tela 2", "conteudo": "monitor Dell, comparação de campanhas",
                "cantos": [[0, 0.112], [1, 0.140], [1, 0.625], [0, 0.620]]},
               {"nome": "Tela 3", "conteudo": "notebook, editor de código",
                "cantos": [[0.055, 0.658], [0.80, 0.648], [0.83, 0.945], [0.075, 0.950]]}]}
  ]
}
```

Os nomes dos quadros são os que o `raio_x.py` gerou numa rodada deste vídeo; no seu vídeo, use os nomes que ele gerar.

O "1b" existe porque o raio-X avisou que a câmera chega 1,7× mais perto por volta de 14 s. Esse close mostra o menu lateral do painel e o teto, que não estão no quadro aberto de 5,2 s. O nome do quadro do close é escolhido à mão: extraia com `ffmpeg -ss 14.2 -i fonte/video.mp4 -frames:v 1 raio-x/quadros_chave/posicao1b_14.20s.png`.

## Como marcar sem errar

1. Rode `python3 "$SKILL/scripts/grade.py" raio-x/quadros_chave/<quadro>.png raio-x/grade_<id>.png` e abra a imagem.
2. Leia cada canto pela grade (amarela a cada 0,10, branca a cada 0,05) e estime a segunda casa decimal.
3. Rode `python3 "$SKILL/scripts/restaurar_telas.py" --telas raio-x/telas.json --posicao <id> --previa raio-x/previa_<id>.png` e confira se a linha cai na borda da área iluminada. A prévia desenha todas as regiões: amarelo fica, vermelho sai, azul troca. Ajuste e repita.
4. A mão que está na frente da tela fica **dentro** da área marcada. Assim ela vai junto, igual ao original, para a placa.
