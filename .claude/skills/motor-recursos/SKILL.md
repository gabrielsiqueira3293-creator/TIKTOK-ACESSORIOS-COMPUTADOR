---
name: motor-recursos
description: >-
  Banco interno de recursos reaproveitáveis do motor de social media (motor/recursos/), no estilo dos
  Recursos do Adson: contas de anúncio, pixels (e onde cada um está instalado), Páginas, perfis do
  Instagram, URLs (landing, checkouts, UTMs), públicos já resolvidos (ids de interesse), produtos (preço,
  checkout, id na plataforma de checkout, order bumps), mídias já na biblioteca do Adson (mediaId ↔ arquivo), campanhas
  criadas, modelos de estrutura e o KIT de cada nicho (o que as campanhas dele usam). Use para "quais pixels
  eu tenho", "qual conta/pixel/página usar", "salva esse público", "atualiza os recursos do Adson", "qual o
  kit do nicho", ou antes de montar campanha (a motor-campanha lê daqui).
---

# Banco de recursos

Um arquivo por tipo em `motor/recursos/` (`contas`, `pixels`, `paginas`, `instagram`, `urls`, `publicos`,
`produtos`, `midias`, `campanhas`, `modelos`, `kits`, mais `adson_objetivos.json` com metas e botões aceitos).
Guarda **IDs e metadados**. Token, senha, chave de API ou token da API de Conversões **nunca** entram (o
script recusa campo com cara de credencial).

## Manter atualizado
- **Do Adson:** chame `mcp__CLAUDE_ADSON__campaign_setup` (só leitura) e rode
  `python3 motor/lib/recursos.py sincronizar-adson` (lê a resposta mais recente desta sessão; ou
  `--arquivo` com a resposta salva). Traz contas, Páginas, Instagram, pixels, URLs salvas, públicos salvos e
  a matriz de objetivos.
- **Do seu site (opcional):** `recursos.py sincronizar-site` — lê os caminhos de `campanha.site` no YAML:
  pixel da landing, produtos com preço, checkout, id na plataforma e order bumps, landing e UTMs do nicho.
- **Mídias:** depois de um `list_media` do Adson salvo em arquivo: `recursos.py midias importar <arquivo>`
  (a `motor-campanha` já faz isso ao rodar `campanha.py midias`).
- **Públicos:** interesses achados no `search_targeting` viram público reutilizável:
  `campanha.py interesses <campanha.json> '<json>' --salvar <nome>` (ou `recursos.py publico salvar <nome> '<json>'`).
- **Campanhas:** `campanha.py registrar` grava a campanha criada (scratch id, conta, pixel, evento, anúncios).

## Kit do nicho (o que cada campanha usa)
`recursos.py usar --nicho <nicho> [--conta act_...] [--pixel ID] [--pagina ID] [--instagram ID] [--publico nome]`
— só aceita IDs que já estão no banco (sincronize antes). `recursos.py kit --nicho <nicho>` mostra o pacote;
o `campanha.py montar` usa o kit primeiro e o YAML do nicho como plano B. Perfil low ticket novo = nicho novo
com o próprio kit (outra conta, outro pixel, outra Página).

## Ver
`recursos.py listar` (contagem por tipo) · `recursos.py listar pixels` (detalhe de um tipo).
Pixel com `compra_na_plataforma: a confirmar` = a compra na plataforma de checkout ainda não foi confirmada nesse pixel: campanha
de vendas otimiza `INITIATED_CHECKOUT` até confirmar.

Os `modelos` guardam as estruturas de campanha reaproveitáveis (teste-abo, escala-cbo e as dos concorrentes
do relatório: guia-ancora, decisao-planilha, portfolio-segmentos, conteudo-palavra), com o que já é
automático e o que ainda é montado à mão.
