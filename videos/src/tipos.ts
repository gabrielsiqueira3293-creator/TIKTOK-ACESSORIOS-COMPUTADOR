// Formato de um roteiro (roteiros/R*.json). O render.mjs completa `arquivo` (caminho em public/) e `dur_s`.

export type TextoNaTela = { em_s: number; texto: string };
export type MarcaSom = { nome: string; em_s: number; volume?: number };

export type Tomada = {
  id: string;                       // "01", "02"…  (vira o nome do arquivo que você grava)
  desc: string;                     // o que gravar (aparece no quadro provisório)
  dur_s: number;                    // duração na edição
  inicio_s?: number;                // de onde cortar a gravação (padrão 0)
  arquivo?: string | null;          // caminho em public/ (o render preenche); vazio = quadro provisório
  textos?: TextoNaTela[];           // texto grande na tela; troca nos tempos dados
  fala?: string | null;             // legenda palavra por palavra (o que você fala)
  gasto?: number | null;            // o contador anima até este valor nesta tomada
  transicao?: "empurra" | "corte";  // como esta tomada entra (padrão: empurra)
  sons?: MarcaSom[];                // efeitos (no quadro provisório; na gravação vale o som real)
  volume_gravacao?: number;         // volume do áudio da sua gravação (padrão 1)
};

export type RoteiroProps = {
  id: string;
  titulo: string;
  parte?: number | null;
  meta?: number | null;             // R$ da meta da série
  gasto_inicial?: number | null;    // contador no começo do vídeo
  tomadas: Tomada[];
};

export const FPS = 30;
export const W = 1080;
export const H = 1920;
export const TRANSICAO = 7; // quadros de empurra

// área livre da interface do TikTok (fração da tela)
export const AREA = { topo: 0.12, base: 0.24, direita: 0.15, esquerda: 0.05 };

export const COR = {
  tinta: "#0B0F14",
  branco: "#FFFFFF",
  destaque: "#FFD400", // uma cor de destaque só
  mudo: "#9AA4B2",
};

// início de cada tomada no tempo do vídeo (as transições sobrepõem TRANSICAO quadros)
export const linhaDoTempo = (tomadas: Tomada[]) => {
  let t = 0;
  return tomadas.map((tm, i) => {
    const dur = Math.round(tm.dur_s * FPS);
    const sobre = i > 0 && (tm.transicao || "empurra") === "empurra" ? TRANSICAO : 0;
    const inicio = Math.max(0, t - sobre);
    t = inicio + dur;
    return { inicio, dur, sobre, fim: inicio + dur };
  });
};

export const duracaoTotal = (tomadas: Tomada[]) => {
  const l = linhaDoTempo(tomadas);
  return l.length ? l[l.length - 1].fim : FPS;
};
