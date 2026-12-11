# Armadilhas: o que deu errado, por quê e como evitar

Cada ficha de modo (`modos/*.md`) tem a tabela de armadilhas própria. Aqui estão o caso que originou a skill (modo Cenário), o que vale para todos os modos e o plano B das telas.

## O caso que originou esta skill (ugc01, 26/11/2026)

**Vídeo-fonte.** Vídeo UGC vertical de 29,3 s, câmera na mão, chegou pelo WhatsApp (464×832, 30 fps). Três telas:
- **Tela 1** (0–18,6 s): monitor da esquerda, um painel de métricas rosa e preto.
- **Virada rápida para a direita** (18,6–19,4 s), contínua, sem corte.
- **Tela 2** (19,4–29,3 s): monitor Dell, comparação de campanhas.
- **Tela 3** (19,4–29,3 s): notebook embaixo dele, com um editor de código.
- Na virada aparece ainda um 4º monitor escuro ao fundo.

**Resultado da Genjutsu, feito fora desta skill, com fotos de cenário do ChatGPT.** Saiu em 480×854 e 24 fps. O `comparar.py` reprova esse resultado em todos os pontos abaixo:

| # | Defeito | Lei quebrada |
|---|---|---|
| 1 | Tela 1 trocada: o painel rosa virou um gráfico azul genérico, o menu lateral virou um menu inventado, o texto ficou ilegível | 1 |
| 2 | **Corte seco aos 19,25 s** no lugar da virada contínua: a câmera pulou para outro lugar | 2 |
| 3 | Depois do corte, a câmera ficou recuada, mostrando o escritório inteiro em vez do close das telas | 2 |
| 4 | Telas 2 e 3 **apagadas** (pretas) até o fim | 1 |
| 5 | Pessoas inventadas andando ao fundo | 4 |
| 6 | 480p | qualidade |

O que funcionou: o áudio veio inteiro e em sincronia, o tempo geral bateu e o ambiente realmente mudou.

**Causas prováveis.** São deduzidas do resultado; confirme com as imagens e o prompt usados, se a pessoa tiver.
- A Genjutsu **copia o que vê nas referências**:
  - foto do ChatGPT com o monitor mostrando outro programa → tela trocada;
  - foto com monitores desligados → telas apagadas;
  - foto de longe, do escritório inteiro → câmera recuada e corte para chegar naquele enquadramento.
- Fotos com ângulo diferente do vídeo, ou incoerentes entre si → o modelo "monta" cenas e corta entre elas.
- Fonte do WhatsApp com o texto das telas borrado → o modelo não tem o que preservar e redesenha.
- Escritório aberto com mesas vazias → o modelo põe gente nas mesas.
- 480p escolhido na geração.

**O que a skill faz diferente:**
1. As referências são **edições dos quadros reais**: mesmo enquadramento, uma por posição.
2. As **telas originais são coladas de volta** nas referências.
3. O prompt descreve cada tela pelo lugar e pelo conteúdo.
4. A bíblia proíbe pessoas e telas extras.
5. Usa a fonte original, testa em 720p e entrega em 1080p.

## Vale para todos os modos

| Sintoma | Causa mais provável | Correção |
|---|---|---|
| Corte seco, salto ou câmera em outro lugar | Uma referência de cena tem enquadramento que não existe no vídeo | Referências de cena só a partir de quadros reais do trecho; nada de foto "de longe" |
| Algo apareceu no vídeo sem ninguém pedir (tela apagada, outra pessoa, texto) | Estava numa referência | Limpar a referência; a Genjutsu copia o que vê |
| O que entrou muda ao longo do vídeo (logo, rosto, estilo) | Referência pequena, borrada ou incoerente com as outras | Referências nítidas e coerentes; frase de fidelidade no prompt; placa no momento difícil |
| Ficou borrado | 480p, ou fonte do WhatsApp | 1080p no final; arquivo original |
| Várias trocas de uma vez saíram instáveis | Duas mudanças numa passada só | Uma troca por passada |

## Diagnóstico rápido do modo Cenário (sintoma → causa → correção)

| Sintoma no resultado | Causa mais provável | Correção |
|---|---|---|
| Tela mostra outro programa | Placa com tela diferente; fonte borrada; prompt sem descrever as telas | `restaurar_telas.py` em todas as placas; pedir o arquivo original; descrever cada tela no prompt (§4) |
| Tela apagada/preta | Alguma referência tem o monitor desligado | Nunca mandar referência com tela apagada; restaurar as telas |
| Conteúdo de uma tela aparece em outra | Placas com telas trocadas, ou o prompt não diz qual tela mostra o quê | Conferir placa por placa; descrever "lugar + conteúdo" de cada tela |
| Corte seco ou salto de câmera | Referência com enquadramento que não existe no trecho gerado; placas incoerentes entre si | Só placas editadas de quadros reais do trecho, em ordem; mestre fora da Genjutsu; frase "ONE continuous take" no prompt |
| Câmera mais longe ou mais perto que o original | Mesma causa acima | Mesma correção; placa com deslocamento > 5% é refeita |
| Pessoas novas no fundo | Cenário com lugares de gente (escritório aberto, café) | Bíblia com "Never show: people"; preferir ambientes privados; prompt "No people" |
| Cenário muda entre um momento e outro / pisca | Placas incoerentes; bíblia vaga | Imagem mestre + decoração fixa nomeada; refazer a placa que destoa |
| Mão, anel ou braço diferentes (no ugc01 o anel virou anel duplo) | Mão diferente na placa; movimento rápido | Placa com a mão idêntica (a colagem das telas leva junto a mão que está na frente da tela); avisar a pessoa se mudou |
| Luz falsa (mão com outra cor de luz) | Luz da bíblia diferente da luz do original | Bíblia com a mesma direção e cor de luz do original |
| Saiu borrado ou pixelado | 480p, ou fonte do WhatsApp | 1080p no final; fonte original |
| Texto das telas "derretendo" com tudo certo | Limite do modelo com texto miúdo em movimento | Plano B (abaixo) |

## Plano B: recolocar as telas originais no vídeo gerado

Use só quando o resto estiver aprovado (câmera, cenário, sem cortes) e apenas as telas tiverem ficado ruins.

A ideia é, quadro a quadro:
1. achar os 4 cantos de cada tela no vídeo original;
2. achar a mesma tela no vídeo gerado;
3. colar os pixels originais com borda suave.

As funções `alinhar` e `cantos_px` do `restaurar_telas.py` (que o `comparar.py` já usa por amostragem) são a base.

Para ficar bom, é preciso:
- suavizar os cantos no tempo, senão a tela "treme";
- pular os quadros borrados das viradas e deixar o gerado nesses quadros;
- conferir com o `comparar.py`.

**Ainda não existe script pronto e validado para isso.** Antes de fazer:
- avise a pessoa que é um passo extra;
- teste num trecho;
- mostre o resultado antes de aplicar no vídeo inteiro.

## Armadilhas de ambiente e ferramenta

- **Upload 403:** a rede do ambiente bloqueia `upload.higgsfield.ai`. Libere o host; não há outro jeito.
- **Upload falha com 412:** o `media_id` já recebeu um arquivo. Peça outro `media_upload`.
- **PUT sem `If-None-Match: *`:** a assinatura não confere. Use o `subir_higgsfield.py`.
- **Timeout no `generate_video`:** o pedido pode ter entrado. Não reenvie antes de olhar o job, ou paga duas vezes.
- **Conta gratuita:** não compra crédito avulso e a Genjutsu não roda grátis por esta conexão.
- **O raio-X marca "salto de cor" no vídeo do WhatsApp:** é a compressão trocando de bloco, não um corte. Só "CORTE SECO" é corte.
