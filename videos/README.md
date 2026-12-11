# videos/ · edição dos roteiros (Remotion)

Edita os vídeos da série com as suas gravações: texto na tela, legenda palavra por palavra, etiqueta
"PARTE N", contador de gasto, transição empurra com rastro, sons de edição e grão. Tomada sem gravação vira
um quadro provisório com a descrição do que gravar.

- O que gravar: [LISTA-DE-TOMADAS.md](LISTA-DE-TOMADAS.md)
- Roteiros: `roteiros/R1.json`, `R2.json`, `R3.json` (os ganchos A, B e C trocam a tomada 01)
- Gravações: `gravacoes/<R>/01-A.mp4`, `02.mp4`…
- Saída: `out/<R>-gancho-<letra>.mp4` (1080×1920) e a capa `.png`

```bash
npm install
node scripts/render.mjs roteiros/R2.json --gancho A
node scripts/render.mjs roteiros/R2.json --gancho todos
npm run dev        # Remotion Studio, para ajustar ao vivo
```

Base: projeto da skill `gancho-video` do banco de skills (sons CC0 em `public/sons`, fonte Inter OFL em
`public/fontes`, kit de acabamento `src/acabamento.tsx`).
