// Edição de um vídeo UGC de IA (ugc-ia/): as cenas geradas, em corte seco, com acabamento NATIVO do TikTok
// (nada de motion): texto do gancho em caixa branca, adesivo de preço, seta apontando, chamada final
// e os sons de verdade (foley). O áudio gerado pela IA fica mudo: ele costuma sair com chiado e voz inventada.
// Cena sem arquivo vira um quadro provisório (imagem mestre do cenário, se houver, ou cartão com a ação).
import React from "react";
import {
  AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, continueRender, delayRender, staticFile, useCurrentFrame,
} from "remotion";
import { CURVA, clamp01, mix } from "./acabamento";
import { AREA, COR, FPS, H, W } from "./tipos";

export type SomUgc = { nome: string; em_s: number; volume?: number };
export type CenaUgc = {
  id: string;
  dur_s: number;
  acao: string;                         // o que acontece (aparece no quadro provisório)
  arquivo?: string | null;              // caminho em public/ (o render preenche)
  seta?: { x: number; y: number; em_s?: number } | null; // onde apontar (0 a 1 da tela)
  foley?: SomUgc[];                     // sons de sons/foley/, no tempo da cena
};
export type UgcProps = {
  id: string;
  gancho: string;                       // texto da tela nos primeiros segundos
  fim?: string | null;                  // chamada final (série ou carrinho)
  carrinho?: boolean;                   // a chamada final aponta para o carrinho (canto de baixo)
  preco?: string | null;                // "R$ 49,90" — só o preço do dia do anúncio
  preco_cena?: string | null;           // id da cena onde o adesivo entra (padrão: a última)
  narracao?: string | null;             // áudio em public/ (opcional; voz de apresentação, nunca depoimento)
  fundo?: string | null;                // imagem mestre do cenário em public/ (para os provisórios)
  cenas: CenaUgc[];
};

if (typeof FontFace !== "undefined") {
  const h = delayRender("fonte Inter");
  new FontFace("Inter", `url(${staticFile("fontes/Inter.woff2")}) format('woff2')`, { weight: "400 900" })
    .load()
    .then((ff) => { document.fonts.add(ff); continueRender(h); })
    .catch(() => continueRender(h));
}
const FONTE = "'Inter', system-ui, sans-serif";
const GANCHO_S = 2.6;
const FIM_S = 2.2;

export const linhaUgc = (cenas: CenaUgc[]) => {
  let t = 0;
  return cenas.map((c) => {
    const dur = Math.max(1, Math.round(c.dur_s * FPS));
    const r = { inicio: t, dur };
    t += dur;
    return r;
  });
};
export const duracaoUgc = (cenas: CenaUgc[]) => cenas.reduce((s, c) => s + Math.max(1, Math.round(c.dur_s * FPS)), 0) || FPS;

const entra = (f: number, dur = 6) => CURVA.atravessa(clamp01(f / dur));

// caixa de texto no estilo do editor do TikTok (fundo branco, letra preta, cantos arredondados)
const CaixaTikTok: React.FC<{ texto: string; f: number; y: number; tamanho?: number }> = ({ texto, f, y, tamanho = 64 }) => {
  const p = entra(f, 5);
  return (
    <div style={{ position: "absolute", left: W * AREA.esquerda, right: W * AREA.direita, top: y, display: "flex",
      justifyContent: "center", transform: `scale(${mix(0.9, 1, p)})`, opacity: p }}>
      <span style={{ background: COR.branco, color: "#111", fontFamily: FONTE, fontWeight: 800, fontSize: tamanho,
        lineHeight: 1.32, padding: "6px 22px", borderRadius: 18, textAlign: "center",
        boxDecorationBreak: "clone", WebkitBoxDecorationBreak: "clone" }}>{texto}</span>
    </div>
  );
};

const Provisorio: React.FC<{ c: CenaUgc; fundo?: string | null }> = ({ c, fundo }) => (
  <AbsoluteFill style={{ background: "#0B0F14", fontFamily: FONTE }}>
    {fundo ? <Img src={staticFile(fundo)} style={{ width: "100%", height: "100%", objectFit: "cover", opacity: 0.55 }} /> : null}
    <div style={{ position: "absolute", left: 100, right: 100, top: H * 0.42, color: COR.branco }}>
      <div style={{ color: COR.destaque, fontWeight: 800, fontSize: 34, letterSpacing: "0.12em" }}>
        CENA {c.id} · GERAR {(Math.round(c.dur_s * 2) / 2).toLocaleString("pt-BR")} S
      </div>
      <div style={{ fontWeight: 700, fontSize: 50, lineHeight: 1.2, marginTop: 16 }}>{c.acao}</div>
      <div style={{ color: COR.mudo, fontWeight: 600, fontSize: 28, marginTop: 20 }}>
        prévia · troque pela geração em ugc-ia/geracoes/
      </div>
    </div>
  </AbsoluteFill>
);

const Seta: React.FC<{ x: number; y: number; f: number }> = ({ x, y, f }) => {
  const p = entra(f, 6);
  const bob = Math.sin(f / 5) * 10;
  return (
    <div style={{ position: "absolute", left: x * W - 60, top: y * H - 190 + bob - (1 - p) * 60, opacity: p }}>
      <svg width="120" height="170" viewBox="0 0 120 170">
        <path d="M60 8 V120 M18 82 L60 132 L102 82" stroke="#111" strokeWidth="30" fill="none" strokeLinecap="round" strokeLinejoin="round" />
        <path d="M60 8 V120 M18 82 L60 132 L102 82" stroke={COR.destaque} strokeWidth="18" fill="none" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
    </div>
  );
};

const AdesivoPreco: React.FC<{ preco: string; f: number }> = ({ preco, f }) => {
  const p = CURVA.atravessa(clamp01(f / 7));
  const pulo = f < 7 ? mix(0.4, 1.08, p) : mix(1.08, 1, clamp01((f - 7) / 5));
  return (
    <div style={{ position: "absolute", right: W * AREA.direita + 10, top: H * 0.3, transform: `rotate(-6deg) scale(${pulo})`,
      background: COR.destaque, color: "#111", fontFamily: FONTE, fontWeight: 900, fontSize: 70, padding: "14px 30px",
      borderRadius: 22, border: "6px solid #111", boxShadow: "0 10px 0 #111" }}>
      <div style={{ fontSize: 26, fontWeight: 800, letterSpacing: "0.08em" }}>PREÇO DO DIA</div>
      {preco}
    </div>
  );
};

export const Ugc: React.FC<UgcProps> = (props) => {
  const f = useCurrentFrame();
  const linha = linhaUgc(props.cenas);
  const total = duracaoUgc(props.cenas);
  const iPreco = props.preco_cena ? props.cenas.findIndex((c) => c.id === props.preco_cena) : props.cenas.length - 1;
  const fimIni = total - Math.round(FIM_S * FPS);

  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {props.cenas.map((c, i) => {
        const l = linha[i];
        return (
          <Sequence key={c.id} from={l.inicio} durationInFrames={l.dur}>
            {c.arquivo ? (
              <OffthreadVideo src={staticFile(c.arquivo)} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
            ) : (
              <Provisorio c={c} fundo={props.fundo} />
            )}
            {(c.foley || []).map((s, k) => (
              <Sequence key={k} from={Math.round(s.em_s * FPS)} durationInFrames={FPS * 3} layout="none">
                <Audio src={staticFile(`sons/foley/${s.nome}.mp3`)} volume={s.volume ?? 0.8} />
              </Sequence>
            ))}
            {c.seta ? (
              <Sequence from={Math.round((c.seta.em_s ?? 0.3) * FPS)} layout="none">
                <SetaNaCena x={c.seta.x} y={c.seta.y} />
              </Sequence>
            ) : null}
          </Sequence>
        );
      })}

      {/* gancho: caixa branca no topo, logo no primeiro quadro (o quadro 0 já tem o texto inteiro) */}
      <Sequence durationInFrames={Math.round(GANCHO_S * FPS)} layout="none">
        <CaixaTikTok texto={props.gancho} f={f + 5} y={H * 0.17} />
      </Sequence>

      {props.preco && iPreco >= 0 ? (
        <Sequence from={linha[iPreco].inicio} durationInFrames={linha[iPreco].dur} layout="none">
          <PrecoNaCena preco={props.preco} />
          <Audio src={staticFile("sons/foley/pop.mp3")} volume={0.7} />
        </Sequence>
      ) : null}

      {props.fim ? (
        <Sequence from={Math.max(0, fimIni)} layout="none">
          <FimNaCena texto={props.fim} carrinho={!!props.carrinho} />
        </Sequence>
      ) : null}

      {props.narracao ? <Audio src={staticFile(props.narracao)} volume={1} /> : null}
    </AbsoluteFill>
  );
};

// componentes que leem o quadro local da própria Sequence
const SetaNaCena: React.FC<{ x: number; y: number }> = ({ x, y }) => <Seta x={x} y={y} f={useCurrentFrame()} />;
const PrecoNaCena: React.FC<{ preco: string }> = ({ preco }) => <AdesivoPreco preco={preco} f={useCurrentFrame()} />;
const FimNaCena: React.FC<{ texto: string; carrinho: boolean }> = ({ texto, carrinho }) => {
  const f = useCurrentFrame();
  return (
    <>
      <CaixaTikTok texto={texto} f={f} y={H * (1 - AREA.base) - 230} tamanho={56} />
      {/* o carrinho do TikTok Shop fica acima da legenda, à esquerda: a seta aponta para lá */}
      {carrinho ? <Seta x={0.2} y={1 - AREA.base + 0.04} f={f - 4} /> : null}
    </>
  );
};
