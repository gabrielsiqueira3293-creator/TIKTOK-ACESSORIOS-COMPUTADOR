# Física nos vídeos: nenhum erro

Erro de física derruba a qualidade na hora e é o que mais denuncia "vídeo de IA". Vale para 3D, 2D animado e vídeo gerado por IA.

**Regras (todas obrigatórias):**
1. **Nada flutua.** Tudo apoia em algo: prédio na base, degrau maciço até o chão, painel ou tela presos na parede, papel deitado na mesa, pé no chão, sombra encostando no objeto.
2. **Nada se mexe sozinho.** Ferramenta (martelo, caneta, carimbo, mouse) está sempre numa mão, com o braço saindo do quadro (o corpo nunca some no meio da tela). O movimento gira na articulação (cotovelo, punho), que fica parada.
3. **Contato de verdade.** O que bate toca a superfície exatamente (sem vão e sem atravessar); a ponta da caneta encosta no papel e o traço sai dela; o dedo toca o botão quando ele afunda.
4. **Gravidade.** O que cai acelera (posição h·(1−t²), nunca uma curva que freia antes de bater), chega na posição de repouso (moeda deitada) e quica pouco. Uma queda de ~1 m leva ~0,45 s (14 quadros a 30 fps): nada "teleporta".
5. **Inércia.** Balança, pêndulo, placa pendurada, porta: passam do ponto e assentam (oscilação amortecida), nunca param seco. Um empurrão novo soma ao balanço que ainda resta.
6. **Nada atravessa nada** (braço na parede, objeto dentro da mesa, câmera dentro de um prédio) e a câmera nunca mostra a borda do cenário.
7. **Escala e luz coerentes.** Objetos do mesmo plano na mesma escala; sombra na direção da luz; reflexo só em superfície que reflete.

**Conferência obrigatória antes do render final:** quadros no começo, no meio e no fim de cada cena **e** nos instantes de contato (batida, pouso, toque), olhados um a um contra a lista acima. Achou um erro: corrige e confere de novo. Vídeo com erro de física não é entregue.

**Como conferir (qualquer projeto):** renderize quadros soltos (no Remotion, `npx remotion still <comp> --frame=N`, ou
`renderStill`) no começo, meio e fim de cada cena e em cada instante de contato, junte numa folha e olhe quadro a quadro.
Em vídeo gerado por IA (Higgsfield, Kling, Veo...), extraia quadros com `ffmpeg -i v.mp4 -vf fps=4 q%03d.jpg` e confira
mãos, pés, objetos atravessando, gravidade e continuidade antes de mostrar.

**Erros que já aconteceram (não repetir):** rampa de cabeça para baixo flutuando; degraus ocos; painel solto no ar;
martelo se mexendo sozinho e parando antes do bloco; caneta assinando no ar; nota fiscal levitando; moedas caindo
"freando"; balança parando seco; borda do chão do cenário à vista.
