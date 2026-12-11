# higgsfield-genjutsu

Skill para o Claude fazer **qualquer trabalho na Higgsfield Genjutsu** com qualidade de produção: trocar o cenário, um produto, uma roupa ou a pessoa de um vídeo gravado; transferir movimento para outro personagem; redesenhar o vídeo num estilo; usar os presets da galeria.

A skill muda só o que foi pedido. Câmera, mãos, telas de computador e identidade ficam como no original, sem corte inventado, sem tela apagada e sem produto ou rosto mudando no meio.

> Versão 1.0 · 26/11/2026 · preços e catálogo conferidos nessa data.

## Por que existe

A Genjutsu **copia o que vê nas imagens de referência**. Se a foto do cenário mostra outro programa na tela, um monitor desligado ou a sala vista de longe, o vídeo sai com tela trocada, tela preta e corte seco. Foi exatamente o que aconteceu no teste que deu origem à skill.

Por isso ela:
- monta as referências a partir dos **quadros reais** do vídeo;
- **cola de volta as telas originais** nessas referências;
- **testa num trecho curto e barato** antes de gerar o vídeo inteiro;
- **confere o resultado quadro a quadro** contra o original.

## Os 6 modos

| Modo | Para quê | Ferramenta na Higgsfield |
|---|---|---|
| Cenário | o mesmo vídeo em outro lugar | `hf_mult_replace_object` |
| Objeto | trocar produto, objeto ou roupa | `hf_mult_replace_object` |
| Pessoa | trocar a pessoa ou só o rosto (com autorização) | `hf_mult_replace_object` |
| Movimento | outro personagem fazendo os movimentos do vídeo | `hf_mult_motion_control` |
| Estilo | o vídeo inteiro em outro visual (Soft 3D, Knitted, CG Anime…) | `execute_preset` · `genjutsu-style` |
| Galeria | presets da Higgsfield, em alta, novos, Recreate, AI Influencer | `get_presets` / `execute_preset` |

## Como funciona: 5 etapas, cada uma com aprovação

0. **Pedido e orçamento:** escolhe o modo, confere o vídeo e estima o custo.
1. **Raio-X (grátis):** mede o vídeo quadro a quadro (posições de câmera, viradas, cortes, closes) e faz o mapa do que fica, sai ou troca.
2. **Referências (barato):** imagens feitas a partir dos quadros reais com o GPT Image 2.6, com as telas originais coladas de volta.
3. **Teste curto (barato):** de 5 a 8 s em 720p no trecho mais difícil, conferido contra o original.
4. **Final:** o vídeo inteiro em 1080p, conferido de novo, com o áudio original.

## Custos (créditos Higgsfield, 26/11/2026)

| Vídeo | 480p | 720p | 1080p |
|---|---|---|---|
| Troca e movimento, por segundo | 3 | 7 | 20 |
| 5 s | 15 | 35 | 100 |
| 30 s | 90 | 210 | 600 |

- Cada imagem de referência (GPT Image 2.6, high, 2k) custa 2 créditos.
- Um trabalho típico de 30 s sai por **≈ 650 a 680 créditos**: referências, um teste e o final.
- Tabela completa em [`references/higgsfield.md`](references/higgsfield.md).

## Requisitos

- **Claude com a Higgsfield conectada** (conector/MCP oficial da Higgsfield), numa conta com créditos.
- **ffmpeg** (com ffprobe) instalado e no PATH.
- **Python 3.9+** e as dependências:
  ```bash
  pip install -r requirements.txt
  ```

Os scripts são em Python puro e rodam em Windows, macOS e Linux.

## Instalação

**No app ou no site do Claude:** baixe `dist/higgsfield-genjutsu.skill` deste repositório e envie na área de Skills das configurações do Claude.

**No Claude Code:** copie esta pasta para `~/.claude/skills/higgsfield-genjutsu/` (para você) ou `.claude/skills/higgsfield-genjutsu/` (para um projeto).

## Como usar

Basta pedir, com o vídeo anexado:
- "Troca o cenário desse vídeo por um home office claro"
- "Coloca a minha garrafa no lugar da caneca" (com as fotos da garrafa)
- "Quero o meu personagem fazendo essa dança"
- "Deixa esse vídeo no estilo CG Anime"
- "Abre os presets em alta da Genjutsu"

A skill conduz o resto e pede o seu ok antes de cada gasto.

## Estrutura

```
higgsfield-genjutsu/
  SKILL.md                 o passo a passo comum e a escolha do modo
  requirements.txt
  references/
    modos/                 uma ficha por modo (cenário, objeto, pessoa, movimento, estilo, galeria)
    higgsfield.md          modelos, chamadas, custos completos
    armadilhas.md          o que dá errado e como evitar
    conferencia.md         o que conferir antes de entregar
    telas-json.md          formato das regiões (o que fica, sai, troca)
  scripts/
    raio_x.py              posições de câmera, viradas, cortes, quadros-chave
    grade.py               grade de coordenadas para marcar regiões
    mapa_telas.py          mapa do que fica, sai e troca
    restaurar_telas.py     cola as telas originais nas imagens de referência
    subir_higgsfield.py    envia arquivos para a Higgsfield
    cortar_trecho.py       corta o trecho do teste
    comparar.py            gerado contra o original: cortes, telas, áudio, lado a lado
    folha_referencia.py    referências ao lado do vídeo gerado, do começo ao fim
    finalizar.py           áudio original e MP4 final
```

## Limites conhecidos

- Pessoas que surgem no fundo, anéis que mudam e cenário piscando **não são detectados pelos scripts**. A skill manda assistir antes de entregar.
- Se o texto das telas "derreter" mesmo com tudo certo, o plano B é recolocar as telas originais no vídeo quadro a quadro. Esse plano B ainda não tem script.
- A Genjutsu Lite não aparece na conexão com o Claude (só no site).
- Os modos Movimento e Estilo redesenham o quadro inteiro, então texto de tela não fica legível neles.
- Preços e catálogo mudam: a skill sempre recota antes de gerar.

## Uso responsável

Só troque o rosto de quem autorizou, tanto a pessoa que entra quanto a que aparece no vídeo original. Não use para enganar, difamar ou imitar outra pessoa.

## Licença

MIT. Veja [`LICENSE`](../LICENSE).
