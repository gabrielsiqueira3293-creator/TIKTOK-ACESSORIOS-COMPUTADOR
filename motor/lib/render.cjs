// Renderiza HTML em PDF (A4) ou PNG (tamanho exato) com o Chromium do ambiente.
//   node render.cjs pdf entrada.html saida.pdf
//   node render.cjs png entrada.html saida.png 1080x1350
//   node render.cjs lote tarefas.json          [{"modo":"png","entrada":"a.html","saida":"a.png","tamanho":"1080x1350"}, ...]
const path = require('path');
const fs = require('fs');
const { chromium } = require('playwright');

async function uma(browser, t) {
  const [w, h] = (t.tamanho || '1080x1350').split('x').map(Number);
  const page = await browser.newPage(t.modo === 'png' ? { viewport: { width: w, height: h }, deviceScaleFactor: 1 } : {});
  await page.goto('file://' + path.resolve(t.entrada), { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts && document.fonts.ready);
  if (t.modo === 'pdf') {
    await page.pdf({ path: t.saida, format: 'A4', printBackground: true,
      margin: { top: '12mm', bottom: '14mm', left: '12mm', right: '12mm' },
      displayHeaderFooter: true, headerTemplate: '<span></span>',
      footerTemplate: '<div style="font-size:8px;color:#51607A;width:100%;text-align:center;font-family:Inter,sans-serif">' +
        '<span class="pageNumber"></span> / <span class="totalPages"></span></div>' });
  } else {
    await page.screenshot({ path: t.saida, clip: { x: 0, y: 0, width: w, height: h } });
  }
  await page.close();
}

(async () => {
  const [, , modo, a, b, c] = process.argv;
  const tarefas = modo === 'lote' ? JSON.parse(fs.readFileSync(a, 'utf8')) : [{ modo, entrada: a, saida: b, tamanho: c }];
  const browser = await chromium.launch();
  for (const t of tarefas) await uma(browser, t);
  await browser.close();
  console.log(JSON.stringify({ gerados: tarefas.map((t) => t.saida) }));
})().catch((e) => { console.error(e); process.exit(1); });
