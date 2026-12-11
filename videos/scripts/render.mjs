#!/usr/bin/env node
// Renderiza um roteiro com as suas gravações (ou quadros provisórios no que faltar).
// Uso: node scripts/render.mjs roteiros/R2.json [--gancho A|B|C|todos] [--saida out]
// Gravações: gravacoes/<ID do roteiro>/<tomada>.mp4 (ou .mov), e o gancho em <tomada>-<letra>.mp4
//   ex.: gravacoes/R2/01-A.mp4, gravacoes/R2/01-B.mp4, gravacoes/R2/02.mp4 …
// Saída: <saida>/<ID>-gancho-<letra>.mp4 (1080x1920, H.264 + AAC) e a capa .png.
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { bundle } from "@remotion/bundler";
import { renderMedia, renderStill, selectComposition } from "@remotion/renderer";

const aqui = path.dirname(fileURLToPath(import.meta.url));
const projeto = path.resolve(aqui, "..");
const args = process.argv.slice(2);
const opt = (n, d) => { const i = args.indexOf(n); return i > -1 ? args[i + 1] : d; };
const arq = args[0];
if (!arq || arq.startsWith("--")) { console.error("uso: node scripts/render.mjs roteiros/R2.json [--gancho A|B|C|todos] [--saida out]"); process.exit(1); }
const roteiro = JSON.parse(fs.readFileSync(arq, "utf8"));
const saida = path.resolve(projeto, opt("--saida", "out"));
const pedida = opt("--gancho", "A");
const letras = pedida === "todos" ? Object.keys(roteiro.ganchos || { A: {} }) : [pedida];

const achaChrome = () => {
  if (process.env.CHROME) return process.env.CHROME;
  const raiz = "/opt/pw-browsers";
  if (!fs.existsSync(raiz)) return undefined;
  for (const d of fs.readdirSync(raiz).filter((d) => d.startsWith("chromium_headless_shell")).sort().reverse()) {
    for (const sub of fs.readdirSync(path.join(raiz, d))) {
      const f = path.join(raiz, d, sub, "chrome-headless-shell");
      if (fs.existsSync(f)) return f;
    }
  }
  return undefined;
};
const CHROME = achaChrome();

const duracao = (f) => {
  try {
    return parseFloat(execFileSync("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).toString());
  } catch { return null; }
};
const gravacao = (nome) => {
  for (const ext of [".mp4", ".mov", ".MP4", ".MOV"]) {
    const f = path.join(projeto, "gravacoes", roteiro.id, nome + ext);
    if (fs.existsSync(f)) return f;
  }
  return null;
};
const midia = path.join(projeto, "public/_midia");
fs.mkdirSync(midia, { recursive: true });
fs.mkdirSync(saida, { recursive: true });

console.log("empacotando o projeto…");
const serveUrl = await bundle({ entryPoint: path.join(projeto, "src/index.ts"), publicDir: path.join(projeto, "public") });

for (const letra of letras) {
  const gancho = (roteiro.ganchos || {})[letra] || {};
  const tomadas = roteiro.tomadas.map((t) => {
    const tm = { ...t, ...(t.id === "01" ? gancho : {}) };
    const f = gravacao(t.id === "01" ? `01-${letra}` : t.id) || (t.id === "01" ? gravacao("01") : null);
    if (f) {
      const nome = `${roteiro.id}-${path.basename(f)}`;
      fs.copyFileSync(f, path.join(midia, nome));
      tm.arquivo = `_midia/${nome}`;
      const d = duracao(f);
      if (d && d - (tm.inicio_s || 0) < tm.dur_s) tm.dur_s = Math.max(0.5, d - (tm.inicio_s || 0)); // gravação mais curta manda
    } else {
      tm.arquivo = null;
      // prévia: a tomada dura pelo menos o tempo da fala (~15 caracteres por segundo)
      if (tm.fala) tm.dur_s = Math.max(tm.dur_s, tm.fala.replace(/[*[\]_~|]/g, "").length / 15 + 0.6);
    }
    return tm;
  });
  const props = { id: roteiro.id, titulo: roteiro.titulo, parte: roteiro.parte ?? null, meta: roteiro.meta ?? null,
    gasto_inicial: roteiro.gasto_inicial ?? 0, tomadas };
  const comp = await selectComposition({ serveUrl, id: "Roteiro", inputProps: props, browserExecutable: CHROME });
  const base = path.join(saida, `${roteiro.id}-gancho-${letra}`);
  await renderMedia({ composition: comp, serveUrl, codec: "h264", crf: 20, outputLocation: `${base}.mp4`, inputProps: props,
    browserExecutable: CHROME, chromiumOptions: { gl: "swangle" }, timeoutInMilliseconds: 180000 });
  await renderStill({ composition: comp, serveUrl, output: `${base}.png`, frame: Math.min(comp.durationInFrames - 1, 20),
    inputProps: props, browserExecutable: CHROME });
  const provisorias = tomadas.filter((t) => !t.arquivo).map((t) => t.id);
  console.log(`${base}.mp4  ${(comp.durationInFrames / 30).toFixed(1)} s` +
    (provisorias.length ? `  · provisórias: ${provisorias.join(", ")}` : "  · todas gravadas"));
}
