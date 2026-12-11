---
name: motor-config
description: >-
  Configuração de nicho e marca do motor de social media (motor/nichos/<nicho>.yaml): palavras-chave,
  hashtags, perfis-semente, anunciantes concorrentes, público-alvo, dores, tom de voz, ofertas e preços,
  o que nunca dizer, riscos de política da Meta, limites de crédito e período padrão. Use quando pedirem
  para criar um nicho novo, trocar de nicho, adicionar perfil ou concorrente, mudar limite de crédito,
  ajustar tom, público, ofertas ou alertas, ou montar o motor para um perfil low ticket.
---

# Configuração de nicho

Um nicho = um arquivo `motor/nichos/<nicho>.yaml`. Nenhuma skill tem nicho escrito dentro dela; trocar de
nicho é só trocar o arquivo (`--nicho <nome>` nos scripts ou `MOTOR_NICHO=<nome>`).

## Criar um nicho novo
1. `cp motor/nichos/_modelo.yaml motor/nichos/<nicho>.yaml` e preencha com o usuário: o que vende (ofertas
   e preço), quem compra (público, dores, nível), 3–5 perfis de referência, 3–5 concorrentes que anunciam,
   palavras-chave e hashtags, o que nunca dizer e o tom (com 2–3 frases de exemplo).
2. Anunciante: o `id` é o `advertiser_id` da Biblioteca de Anúncios (vem em qualquer busca do
   `motor-manifold`); se só tiver o nome, rode uma busca por palavra e copie o id.
3. `codigo`: 2–3 letras únicas (vão nos códigos de rastreio).
4. Valide: `python3 -c "import sys; sys.path.insert(0,'motor/lib'); from comum import carregar_nicho; print(carregar_nicho('<nicho>')['nome'])"`.

## Perfis low ticket
Cada perfil low ticket entra em `perfis_meus.low_ticket` (handle, produto, `preco_chave` ou `preco`,
público). O guia de modelagem diz para qual perfil cada ideia serve.

## Campos que as outras skills leem
- `busca.*`: `motor-tema`, `motor-ads`, `motor-organico` (e `termos_relevancia`/`excluir_anunciantes`
  no ranking de anúncios).
- `publico`, `tom`, `ofertas`, `nunca_dizer`, `politica_meta`, `selos`: `motor-analise`, `motor-criativos`,
  `motor-ponte`.
- `limites`, `periodo_padrao_dias`, `pausa`, `top_sugeridos`: `motor-orquestrador` e `motor-manifold`.
- `alertas`, `medicao`: `motor-aprendizado`.

Preços: uma fonte só — `campanha.produtos.<chave>.preco` no YAML, ou o arquivo do seu site em `campanha.site.config`.
