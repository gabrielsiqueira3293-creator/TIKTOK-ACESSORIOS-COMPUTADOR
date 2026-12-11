# Configuração

## Variáveis de ambiente (todas opcionais)

| Variável | Para quê |
|---|---|
| `MOTOR_NICHO` | nicho padrão; sem ela, o motor usa o único `motor/nichos/*.yaml` que não for modelo nem exemplo |
| `MOTOR_RAIZ` | raiz do projeto, se `motor/lib` estiver em outro lugar |
| `MOTOR_FUSO_HORAS` | fuso das datas (padrão `-3`, Brasília) |
| `MANIFOLD_API_KEY` | coleta pelo script; sem ela, o motor usa o conector do Manifold no Claude |
| `MOTOR_CA_BUNDLE` | certificado extra, para rede com proxy corporativo |
| `MOTOR_KIT_SFX` | pasta com um kit de efeitos sonoros próprio |

Nunca grave chave ou token em YAML, JSON ou código: o `recursos.py` recusa campos com cara de credencial.

## Fontes de dados

- **Manifold:** perfis, Reels, transcrições, comentários, Biblioteca de Anúncios e páginas de venda. É pago
  por crédito, e os limites por execução e por mês ficam em `limites` no YAML. Só a skill `motor-manifold`
  fala com ele, sempre consultando o cache antes.
- **Busca na web:** notícias (`motor-noticias`), sem crédito do Manifold.
- **Windsor.ai (opcional):** métricas dos seus posts do Instagram para o aprendizado.
- **Conector de anúncios (opcional):** a `motor-campanha` foi escrita para o MCP do Adson
  (`create_scratch_campaign`), e a campanha sempre sobe pausada. Sem conector, use o `campanha.json` e o
  `campanha.md` para montar a campanha à mão no Gerenciador.
- **ElevenLabs (opcional):** voz e transcrição com tempo, nos vídeos.

## Skills de produção

O motor entrega briefings. Quem produz o post, o vídeo e o carrossel são as skills do seu projeto,
informadas em `producao` no YAML:

```yaml
producao: {video: minha-skill-de-video, lamina: minha-skill-de-post, carrossel: minha-skill-de-carrossel, regras: []}
```
