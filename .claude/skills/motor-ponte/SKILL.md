---
name: motor-ponte
description: >-
  Ponte entre o motor de social media e as skills de produção do seu projeto: transforma a
  modelagem de um item do guia (roteiro, ganchos, CTAs, pilar, números) num briefing pronto para
  a skill de vídeo/Reels, de post/story/anúncio estático ou de carrossel
  (definidas em `producao` no YAML do nicho), e garante código de rastreio no nome de cada saída. Use para "produz o item 3 do
  guia", "faz o vídeo dessa modelagem", "manda esse roteiro pro carrossel".
---

# Ponte com as skills de produção

O motor não refaz o que as skills de produção já fazem: ele entrega o briefing e segue a skill certa.

1. Leia a ficha (`motor/execucoes/$ID/analises/<item>.json` → `modelagem`) e a skill alvo
   (`modelagem.skill`, que vem de `producao.video`, `producao.lamina` ou `producao.carrossel` no YAML). As regras dela valem por cima das do motor.
2. Escreva `motor/execucoes/$ID/producao/<codigo_base>.md`:
   - skill, formato, pilar (ENSINA/PROVA/PROPOSTA) e onde entra no feed;
   - roteiro cena a cena (ou lâmina a lâmina) da modelagem;
   - **números:** de onde sai cada número (seu produto, dado medido, preço via `{preco.chave}`) —
     nunca o número escrito;
   - fonte de cada fato (lei, estudo, dado oficial) e o selo exigido (`selos` no YAML);
   - o pacote de teste: cada gancho (A–E) é uma variação da peça; CTA 1 e 2 idem;
   - **nomes de saída:** `<codigo_base>-gancho-A[-cta-1]` no arquivo final (e no id da composição do
     Remotion, quando a skill usar).
3. Siga a skill de produção com esse briefing. Se o projeto for um clone de low ticket (`lowticket/<p>/`
   existe), a marca sai de `lowticket/<p>/3-marca/exportado/` (um arquivo por skill) e as peças vão para
   `lowticket/<p>/7-criativos/`, onde a `lowticket-criativos` separa os definitivos.
4. Registre cada saída: `python3 motor/lib/medicao.py variante <codigo_base> --gancho A [--cta 1] --arquivo <caminho>`.
5. Publicação: quando o post sair (tarefa agendada ou à mão), registre o media_id para a medição:
   `medicao.py registrar <codigo> --canal instagram --identificador <media_id>`. Anúncio: o nome do
   anúncio no Gerenciador = o código da variação (`--canal meta_ads --identificador <nome do anúncio>`).
