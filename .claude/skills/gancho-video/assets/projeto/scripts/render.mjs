#!/usr/bin/env node
// Renderiza as aberturas de 3 s de uma lista de ganchos.
// Uso: node scripts/render.mjs <ganchos.json> [--marca marca.json] [--saida out] [--so G0001,G0002] [--sem-capa]
//   ganchos.json: lista de GanchoProps (src/tipos.ts) sem "marca"; caminhos de imagem/voz podem ser de qualquer pasta:
//   são copiados para public/_midia/ antes do render.
// Saída: <saida>/<id>.mp4 (H.264 + AAC) e <saida>/<id>.png (capa, quadro final).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { bundle } from "@remotion/bundler";
import { renderMedia, renderStill, selectComposition } from "@remotion/renderer";

const aqui = path.dirname(fileURLToPath(import.meta.url));
const projeto = path.resolve(aqui, "..");
const args = process.argv.slice(2);
const opt = (n, d) => { const i = args.indexOf(n); return i > -1 ? args[i + 1] : d; };
const lista = args[0];
if (!lista || lista.startsWith("--")) { console.error("uso: node scripts/render.mjs <ganchos.json> [--marca m.json] [--saida out] [--so ids]"); process.exit(1); }
const saida = path.resolve(opt("--saida", "out"));
const so = opt("--so", "") ? new Set(opt("--so").split(",")) : null;
const base = path.dirname(path.resolve(lista));
const marcaArq = opt("--marca");
let marca = JSON.parse(fs.readFileSync(path.join(projeto, "src/marca.json"), "utf8"));
if (marcaArq) {
  const m = JSON.parse(fs.readFileSync(marcaArq, "utf8"));
  marca = { nome: m.nome, fonte_titulo: m.fonte_titulo || marca.fonte_titulo, cor: { ...marca.cor, ...m.cor } };
}
// navegador: variável CHROME, ou o headless_shell do Playwright se existir; senão o Remotion baixa o dele
const achaChrome = () => {
  if (process.env.CHROME) return process.env.CHROME;
  const raiz = "/opt/pw-browsers";
  if (!fs.existsSync(raiz)) return undefined;
  for (const d of fs.readdirSync(raiz).filter(d => d.startsWith("chromium_headless_shell")).sort().reverse()) {
    for (const sub of fs.readdirSync(path.join(raiz, d))) {
      const f = path.join(raiz, d, sub, "chrome-headless-shell");
      if (fs.existsSync(f)) return f;
    }
  }
  return undefined;
};
const CHROME = achaChrome();

// copia a mídia para public/_midia e troca o caminho
const midia = path.join(projeto, "public/_midia");
fs.mkdirSync(midia, { recursive: true });
const publica = (c) => {
  if (!c) return c;
  if (fs.existsSync(path.join(projeto, "public", c))) return c;
  const origem = path.isAbsolute(c) ? c : path.join(base, c);
  if (!fs.existsSync(origem)) { console.error(`não achei: ${c}`); process.exit(1); }
  const nome = path.basename(path.dirname(origem)) + "-" + path.basename(origem);
  fs.copyFileSync(origem, path.join(midia, nome));
  return `_midia/${nome}`;
};

const ganchos = JSON.parse(fs.readFileSync(lista, "utf8")).filter(g => !so || so.has(g.id));
if (!ganchos.length) { console.error("Nenhum gancho para renderizar."); process.exit(1); }
const OPCIONAIS = ["formato", "duracao_s", "fundo", "texto", "destaque", "numero", "rotulo", "carimbo", "carimbo_cor", "imagens",
  "selo", "imagem", "foco", "antes", "depois", "legenda", "voz", "som"];
for (const g of ganchos) {
  for (const k of OPCIONAIS) if (!(k in g)) g[k] = null; // sem isso, o Remotion completaria com o exemplo padrão do Root.tsx
  g.imagens = (g.imagens || []).map(publica);
  g.imagem = publica(g.imagem);
  g.voz = publica(g.voz);
  g.marca = marca;
  g.finalidade = g.finalidade || "anuncio";
}
fs.mkdirSync(saida, { recursive: true });
console.log("empacotando o projeto…");
const serveUrl = await bundle({ entryPoint: path.join(projeto, "src/index.ts"), publicDir: path.join(projeto, "public") });
for (const g of ganchos) {
  const comp = await selectComposition({ serveUrl, id: "Gancho", inputProps: g, browserExecutable: CHROME });
  const mp4 = path.join(saida, `${g.id}.mp4`);
  await renderMedia({ composition: comp, serveUrl, codec: "h264", crf: 18, outputLocation: mp4, inputProps: g,
    browserExecutable: CHROME, chromiumOptions: { gl: "swangle" }, timeoutInMilliseconds: 120000 });
  if (!args.includes("--sem-capa")) {
    await renderStill({ composition: comp, serveUrl, output: path.join(saida, `${g.id}.png`), frame: comp.durationInFrames - 6,
      inputProps: g, browserExecutable: CHROME });
  }
  console.log(`${mp4}  (${g.abertura}, ${comp.width}x${comp.height}, ${(comp.durationInFrames / comp.fps).toFixed(1)} s)`);
}
