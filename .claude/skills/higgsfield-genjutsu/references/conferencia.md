# Conferência: o que olhar antes de mostrar à pessoa

Os scripts apontam problemas, mas quem aprova é o olho. Abra as imagens e assista; não se contente com o relatório.

## §Referências (antes de subir para a Genjutsu)

**Em todos os modos:**
- [ ] **Enquadramento** de toda referência de cena igual ao de um quadro real do trecho. O `restaurar_telas.py` mede o deslocamento: até 5%, e o ideal é até 2%.
- [ ] **Nada que não deveria ir para o vídeo:** tela apagada, outro programa, pessoa ao fundo, texto ou logo estranho.
- [ ] **O que entra é fiel à foto real:** logo, cor, rosto, roupa.
- [ ] **Referências coerentes entre si:** mesma luz, mesmo cenário, mesmo tamanho do objeto.
- [ ] **Telas que ficam** foram coladas, sem halo na borda.

**Por modo:**

| Modo | Conferir nas referências |
|---|---|
| Cenário | Mesma parede, teto e luz em todas as placas; decoração fixa no lugar; ninguém no fundo; nenhuma tela a mais |
| Objeto | Logo idêntico à foto; tamanho coerente com a mão; a mão encaixada; nada do objeto antigo sobrando |
| Pessoa | Mesma pessoa das fotos; pose e expressão idênticas ao quadro; bordas do cabelo limpas |
| Movimento | Imagem de partida no mesmo enquadramento e pose do 1º quadro; vistas de frente e de costas do sujeito |
| Estilo | Fotos limpas do que precisa ser reconhecido (até 5) |

O que mostrar à pessoa:
- as referências finais;
- uma conferência por imagem;
- uma frase sobre o que muda e o que fica.

## §Teste (trecho em 720p)

- [ ] `comparar.py` **sem REPROVADO**. Leia cada ATENÇÃO e decida.
- [ ] `lado_a_lado.png`: em cada segundo, a câmera e o tempo batem com o original.
- [ ] `telas_pos*.png` (quando há telas): cada tela com o mesmo conteúdo.
- [ ] `identidade.png` (saída do `folha_referencia.py`; Objeto, Pessoa, Movimento, Estilo): o que entrou continua igual à referência em todos os momentos.
- [ ] **Assista ao trecho em velocidade normal, com som.** O script não vê:
  - pessoas ou objetos surgindo;
  - anéis e dedos mudando;
  - mãos deformando;
  - o cenário ou o estilo piscando;
  - a boca fora da fala.

O que mostrar à pessoa:
- o trecho gerado;
- o `lado_a_lado.png` e a `identidade.png`;
- o veredito em 3 linhas: o que passou, o que não passou e o que muda;
- o custo do final.

## §Final (vídeo inteiro em 1080p)

Tudo do teste, mais:
- [ ] **1080p:** o menor lado com pelo menos 1080.
- [ ] **Duração** igual à do original, com diferença menor que 0,5 s.
- [ ] **Áudio** presente, no volume do original e em sincronia. Se não estiver, rode `finalizar.py ... original`.
- [ ] **Todos os trechos** conferidos no lado a lado e na `identidade.png`, não só o do teste.
- [ ] **Assistido do começo ao fim, com som.**

O que entregar:
- o MP4;
- o `lado_a_lado.png`;
- a `identidade.png`;
- o resumo do relatório;
- os créditos gastos, com o saldo que restou.

Se ficou algum REPROVADO, diga qual, mostre e proponha o caminho.
