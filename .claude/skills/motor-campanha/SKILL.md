---
name: motor-campanha
description: >-
  Automação de campanha low ticket do motor de social media: pega a análise e o guia de modelagem de uma
  execução (o que o concorrente vencedor faz: estrutura, oferta, funil, ganchos), os criativos gerados e
  os preços do site e monta a CAMPANHA COMPLETA — estrutura (campanha → conjuntos → anúncios), copy de
  cada anúncio, públicos, orçamento pela economia do low ticket (CPA de equilíbrio), regras de corte e
  escala, códigos de rastreio — num JSON no formato do Adson, e sobe pelo MCP do Adson (CLAUDE_ADSON),
  sempre PAUSADA e com a aprovação do usuário no Adson. Também aceita uma campanha colada em JSON. Use para
  "monta a campanha", "campanha completa do guia", "sobe no Adson", "clona a estrutura do concorrente",
  "automação low ticket", "cola essa campanha", "escala os vencedores", "replica nas outras contas".
---

# Campanha completa → Adson

Modelamos a **estrutura e a lógica** do concorrente que está escalando (quantos conjuntos, que público,
quantas variações de gancho, tipo de oferta, funil, preço-âncora). **Copy, criativo, marca e oferta são
nossos**: nunca texto literal, logo, imagem ou rosto de concorrente (regra do projeto, da Meta e de direito
autoral). Números só de fonte verificável; o selo do nicho (`selos` no YAML) em todo anúncio que precisar.

## Regras que não mudam
- Tudo sobe **PAUSADO**. `active: true` só se o usuário pedir com essas palavras.
- O Adson devolve um link de aprovação para cada escrita: mostre o link e espere. **Nunca** aprove nem diga
  que subiu antes do `get_action_status`/`get_scratch_campaign` confirmar.
- Orçamento em reais (30 = R$ 30,00). Escala gasta dinheiro de verdade: confirme o valor antes.
- **Nome de cada anúncio = código da variação** (`XX-2026-11-ads-004-gancho-A-cta-1`). É ele que a medição
  D+7 lê (Adson `get_metrics` por nome do anúncio → `medicao.py importar-ads`).
- Evento `PURCHASE` só depois de confirmar que a plataforma de checkout (Kiwify, Hotmart, Eduzz…) manda a
  compra ao pixel (Pixel + API de Conversões). Até lá: `INITIATED_CHECKOUT` (a landing já dispara).

## Passo a passo
1. **Escolher o que vai virar campanha.** Um `codigo_base` do guia com criativos prontos
   (`motor/criativos/<base>/`). Sem criativo: rode antes a `motor-criativos` (estático) ou a `motor-ponte`
   (vídeo). Se o usuário disser só "monta a campanha da semana", use o item de anúncio de maior prioridade do
   guia que já tem criativo e diga qual escolheu.
2. **Montar:** `python3 motor/lib/campanha.py montar --base <base> [--produto <chave>] [--modo teste]
   [--orcamento 30] [--conta act_...]` → `motor/campanhas/<base>-teste-<data>/campanha.json` + `campanha.md`.
   O script já traz: economia (preço, taxa estimada, CPA de equilíbrio e alvo), 2 conjuntos ABO (aberto
   Advantage+ e interesses), um anúncio por variação gancho × CTA no formato do YAML, copy em rascunho,
   UTMs com `{{ad.name}}`, regras de corte/escala, riscos da ficha e pendências.
3. **Afinar com o manual do Adson:** `mcp__CLAUDE_ADSON__strategy_playbook` com `estruturas`, `orcamento` e
   `copy`. Ajuste no `campanha.json` (Edit) a estrutura do modelo escolhido (tabela abaixo) e a copy de cada
   anúncio: 1ª linha = gancho, benefícios do produto, CTA, selo. Mantenha `name` = código. Rode
   `campanha.py checar <campanha.json>` até sair sem erro.
4. **Resolver pendências** (o `checar` lista). Conta, pixel, Página, Instagram, landing, públicos e mídias
   vêm primeiro do banco de recursos (`motor-recursos`): o que já foi resolvido uma vez não se busca de novo.
   - **conta**: `recursos.py listar contas`; o usuário escolhe uma vez → `recursos.py usar --nicho <nicho> --conta act_...`.
   - **interesses**: `mcp__CLAUDE_ADSON__search_targeting` para cada nome de `campanha.interesses`; junte os
     achados (`id`, `name`, `type`) e rode `campanha.py interesses <campanha.json> '<json>' --salvar <nome>`
     (o público fica no banco e entra pronto nas próximas campanhas do nicho).
   - **mídias**: o MCP do Adson só usa mídia da biblioteca (mediaId) ou publicação. Peça ao usuário para subir
     os PNGs do formato escolhido de `motor/criativos/<base>/` na biblioteca do Adson **sem renomear**;
     depois `mcp__CLAUDE_ADSON__list_media` com `q=<base>`, salve a resposta em arquivo e rode
     `campanha.py midias <campanha.json> <arquivo>`. Post do Instagram que já performou pode entrar como
     `media.post` (`postKind: ig_media`, `postId` = media_id, `instagramId`).
5. **Mostrar o plano** (`campanha.md`: economia, estrutura, cada anúncio com texto, título, descrição e
   botão, regras, riscos) e pedir o "ok".
6. **Subir:** `campanha.py adson <campanha.json>` imprime os argumentos; chame
   `mcp__CLAUDE_ADSON__create_scratch_campaign` com eles. Mostre o link de aprovação. Aprovado o rascunho,
   chame `mcp__CLAUDE_ADSON__run_scratch_campaign` com o id (nova aprovação) e confira com
   `get_scratch_campaign` os ids criados e os erros.
7. **Registrar:** `campanha.py registrar <campanha.json> --scratch <id>` liga cada código ao anúncio.
8. **Opcional, só se pedirem:** replicar em outras contas com `create_clone_job` (origem = conta e id da
   campanha criada; destinos = contas pedidas) e `run_clone_job`; escala com
   `campanha.py montar --modo escala --anuncios COD1,COD2` (CBO, orçamento = CPA alvo × 50 ÷ 7).
9. **Medir:** a `motor-aprendizado` puxa o resultado D+7 por nome de anúncio e repontua o banco.

## Campanha colada pelo usuário
Se o usuário colar um JSON de campanha: grave em arquivo, rode `campanha.py importar <arquivo>` (precisa da
chave `adson`, formato em `references/formato.md`) e siga do passo 3. JSON em outro formato: converta para
o `campanha.json` antes, mostrando o que mudou.

## Estrutura por modelo de concorrente (do relatório)
| Modelo que está escalando | Como fica a nossa campanha de teste |
|---|---|
| Guia barato com âncora e bônus (R$ 19–29) | 1 oferta (Guia R$ 27), 5+ ganchos, imagem e vídeo, 2 conjuntos ABO; ganchos novos toda semana |
| Ferramenta/planilha que responde uma decisão (R$ 37–67) | 1 vídeo de tela do produto + 2–3 estáticos; conjunto de interesses do público e aberto |
| Portfólio por segmento | 1 conjunto por segmento (salão, academia, oficina, clínica…) com o criativo daquele segmento; até 5 |
| Conteúdo + palavra no comentário | Engajamento/mensagens; exige automação de direct — fora do padrão de vendas |

## Saída para o usuário
Plano (`campanha.md`), o JSON (`campanha.json`), o link de aprovação do Adson e as pendências. Depois de
criada: ids, status (pausada) e o lembrete das regras de corte e escala.
