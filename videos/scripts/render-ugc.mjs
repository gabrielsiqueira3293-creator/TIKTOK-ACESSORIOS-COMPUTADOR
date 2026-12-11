#!/usr/bin/env node
// Monta o vídeo UGC de IA a partir do plano (ugc-ia/planos/<id>/plano.json) e das cenas geradas.
// Uso: node scripts/render-ugc.mjs ../ugc-ia/planos/<id>/plano.json [--gancho A|B|C|todos] [--fim serie|carrinho] [--saida out]
// Cenas: ugc-ia/geracoes/<id>/cena-XX.mp4 (a cena 01 pode ter uma por gancho: cena-01-A.mp4 …).
// Faltou cena? Vira quadro provisório, para conferir tempo e texto antes de gastar crédito.
// Narração (opcional): ugc-ia/geracoes/<id>/narracao.mp3. Saída: <saida>/<id>-<letra>-<fim>.mp4 + .png
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { bundle } from "@remotion/bundler";
import { renderMedia, renderStill, selectComposition } from "@remotion/renderer";

const aqui = path.dirname(fileURLToPath(import.meta.url));
const projeto = path.resolve(aqui, "..");
const raiz = path.resolve(projeto, "..");
const args = process.argv.slice(2);
const opt = (n, d) => { const i = args.indexOf(n); return i > -1 ? args[i + 1] : d; };
if (!args[0] || args[0].startsWith("--")) {
  console.error("uso: node scripts/render-ugc.mjs ../ugc-ia/planos/<id>/plano.json [--gancho A] [--fim serie|carrinho]");
  process.exit(1);
}
const plano = JSON.parse(fs.readFileSync(args[0], "utf8"));
if (plano.erros?.length) console.warn(`atenção: o plano tem ${plano.erros.length} erro(s) — veja plano.md antes de postar`);
const saida = path.resolve(projeto, opt("--saida", "out"));
const fim = opt("--fim", "serie");
const pedida = opt("--gancho", "A");
const letras = pedida === "todos" ? Object.keys(plano.ganchos) : [pedida];
const geracoes = path.join(raiz, "ugc-ia/geracoes", plano.id);
const midia = path.join(projeto, "public/_midia");
fs.mkdirSync(midia, { recursive: true });
fs.mkdirSync(saida, { recursive: true });

const achaChrome = () => {
  if (process.env.CHROME) return process.env.CHROME;
  const base = "/opt/pw-browsers";
  if (!fs.existsSync(base)) return undefined;
  for (const d of fs.readdirSync(base).filter((d) => d.startsWith("chromium_headless_shell")).sort().reverse()) {
    for (const sub of fs.readdirSync(path.join(base, d))) {
      const f = path.join(base, d, sub, "chrome-headless-shell");
      if (fs.existsSync(f)) return f;
    }
  }
  return undefined;
};
const CHROME = achaChrome();
const duracao = (f) => {
  try { return parseFloat(execFileSync("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).toString()); }
  catch { return null; }
};
// o Chrome headless às vezes falha no primeiro quadro: tenta de novo uma vez
const deNovo = async (fn) => { try { return await fn(); } catch (e) { console.warn("falhou, tentando de novo…", e.message); return await fn(); } };
const acha = (nome) => {
  for (const ext of [".mp4", ".mov", ".MP4", ".MOV", ".mp3", ".wav", ".png", ".jpg"]) {
    const f = path.join(geracoes, nome + ext);
    if (fs.existsSync(f)) return f;
  }
  return null;
};
const publica = (f, prefixo = plano.id) => {
  const nome = `${prefixo}-${path.basename(f)}`;
  fs.copyFileSync(f, path.join(midia, nome));
  return `_midia/${nome}`;
};

const mestre = path.join(raiz, plano.cenario || "");
const fundo = plano.cenario && fs.existsSync(mestre) ? publica(mestre, "cenario") : null;
const narr = acha("narracao");
const preco = plano.preco_do_dia ? `R$ ${Number(plano.preco_do_dia).toFixed(2).replace(".", ",")}` : null;

console.log("empacotando o projeto…");
const serveUrl = await bundle({ entryPoint: path.join(projeto, "src/index.ts"), publicDir: path.join(projeto, "public") });

for (const letra of letras) {
  if (!plano.ganchos[letra]) { console.warn(`gancho ${letra} não está no plano (falta preço?)`); continue; }
  const cenas = plano.cenas.map((c) => {
    const f = (c.id === "01" ? acha(`cena-01-${letra}`) : null) || acha(`cena-${c.id}`);
    const cena = { id: c.id, dur_s: c.dur_s, acao: c.acao, seta: c.seta ?? null, foley: c.foley ?? [], arquivo: null };
    if (f) {
      cena.arquivo = publica(f);
      const d = duracao(f);
      if (d && d < cena.dur_s) cena.dur_s = Math.max(0.5, d); // geração mais curta manda
    }
    return cena;
  });
  const props = { id: plano.id, gancho: plano.ganchos[letra], fim: plano.fim?.[fim] ?? null, carrinho: fim === "carrinho",
    preco: fim === "carrinho" ? preco : null, narracao: narr ? publica(narr) : null, fundo, cenas };
  const comp = await selectComposition({ serveUrl, id: "Ugc", inputProps: props, browserExecutable: CHROME });
  const base = path.join(saida, `${plano.id}-${letra}-${fim}`);
  await deNovo(() => renderMedia({ composition: comp, serveUrl, codec: "h264", crf: 18, outputLocation: `${base}.mp4`, inputProps: props,
    browserExecutable: CHROME, chromiumOptions: { gl: "swangle" }, timeoutInMilliseconds: 180000 }));
  await deNovo(() => renderStill({ composition: comp, serveUrl, output: `${base}.png`, frame: 0, inputProps: props, browserExecutable: CHROME }));
  const faltam = cenas.filter((c) => !c.arquivo).map((c) => c.id);
  console.log(`${base}.mp4  ${(comp.durationInFrames / 30).toFixed(1)} s` +
    (faltam.length ? `  · provisórias: ${faltam.join(", ")}` : "  · todas as cenas geradas") + "  · ao postar: marcar conteúdo de IA");
}
