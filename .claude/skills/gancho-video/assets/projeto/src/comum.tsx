import React from "react";
import { AbsoluteFill, Audio, Sequence, continueRender, delayRender, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { AREAS, GanchoProps } from "./tipos";

// Fontes locais (public/fontes, licença OFL): o render não depende de internet e sai igual em qualquer máquina.
// Para outra fonte: ponha o .woff2 em public/fontes e acrescente aqui.
const FONTES: Record<string, { arquivo: string; pesos: string }> = {
  Inter: { arquivo: "fontes/Inter.woff2", pesos: "600 800" },
  "Bricolage Grotesque": { arquivo: "fontes/BricolageGrotesque.woff2", pesos: "700 800" },
};
if (typeof FontFace !== "undefined") {
  for (const [familia, f] of Object.entries(FONTES)) {
    const h = delayRender(`fonte ${familia}`);
    new FontFace(familia, `url(${staticFile(f.arquivo)}) format('woff2')`, { weight: f.pesos })
      .load()
      .then((ff) => { document.fonts.add(ff); continueRender(h); })
      .catch(() => continueRender(h));
  }
}
export const fonte = (p: GanchoProps) => {
  const nome = FONTES[p.marca.fonte_titulo || ""] ? p.marca.fonte_titulo : "Inter";
  return `'${nome}', system-ui, sans-serif`;
};

export const cores = (p: GanchoProps) => {
  const c = p.marca.cor;
  const claro = (p.fundo || "escuro") === "claro";
  return {
    ...c,
    branco: c.branco || "#FFFFFF",
    acao_esc: c.acao_esc || c.acao,
    fundo: claro ? c.papel : c.tinta,
    texto: claro ? c.tinta : c.branco || "#FFFFFF",
    claro,
  };
};

// a área onde o texto pode ficar (fora da interface do app)
export const useArea = (p: GanchoProps) => {
  const { width, height } = useVideoConfig();
  const a = AREAS[p.finalidade] || AREAS.outro;
  const vertical = height / width > 1.6;
  return {
    top: height * (vertical ? a.topo : 0.06),
    bottom: height * (vertical ? a.base : 0.08),
    left: width * Math.max(0.06, vertical ? a.lados : 0.06),
    right: width * Math.max(0.06, vertical ? a.lados : 0.06),
    width, height,
  };
};

// "R$ 80" nunca quebra entre o símbolo e o número
export const nbsp = (s?: string | null) => (s || "").replace(/R\$ /g, "R$\u00a0").replace(/(\d) (mil|milh)/g, "$1\u00a0$2");

const norm = (s: string) => s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[^\w$%]/g, "");

// título com palavras entrando uma a uma e marca-texto nas palavras de destaque
export const Titulo: React.FC<{ p: GanchoProps; texto: string; inicio?: number; tamanho?: number; alinhamento?: "left" | "center"; cor?: string }> = ({
  p, texto, inicio = 0, tamanho, alinhamento = "left", cor,
}) => {
  const frame = useCurrentFrame();
  const { fps, width } = useVideoConfig();
  const c = cores(p);
  const destaque = new Set((p.destaque || "").split(/\s+/).map(norm).filter(Boolean));
  const palavras = nbsp(texto).split(/ +/).filter(Boolean);
  const base = tamanho || (texto.length > 60 ? width * 0.08 : texto.length > 34 ? width * 0.095 : width * 0.115);
  return (
    <div style={{ fontFamily: fonte(p), fontWeight: 800, fontSize: base, lineHeight: 1.08, color: cor || c.texto, textAlign: alinhamento,
      letterSpacing: "-0.02em", display: "flex", flexWrap: "wrap", gap: `0 ${base * 0.26}px`, justifyContent: alinhamento === "center" ? "center" : "flex-start" }}>
      {palavras.map((w, i) => {
        const s = spring({ frame: frame - inicio - i * 2, fps, config: { damping: 14, stiffness: 220 } });
        const marca = destaque.has(norm(w));
        const risco = interpolate(frame - inicio - palavras.length * 2 - 4, [0, 8], [0, 100], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
        return (
          // fundo claro: marca-texto amarelo atrás da palavra; fundo escuro: a palavra acende na cor de destaque
          <span key={i} style={{ display: "inline-block", opacity: s, transform: `translateY(${(1 - s) * base * 0.5}px) scale(${0.85 + 0.15 * s})`,
            backgroundImage: marca && c.claro ? `linear-gradient(transparent 58%, ${c.destaque} 58%)` : undefined,
            backgroundSize: marca && c.claro ? `${risco}% 100%` : undefined, backgroundRepeat: "no-repeat",
            color: marca && !c.claro && risco > 0 ? c.destaque : undefined }}>
            {w}
          </span>
        );
      })}
    </div>
  );
};

// legenda palavra por palavra (para quem assiste sem som)
export const Legenda: React.FC<{ p: GanchoProps }> = ({ p }) => {
  const frame = useCurrentFrame();
  const { durationInFrames, width } = useVideoConfig();
  const area = useArea(p);
  const c = cores(p);
  if (!p.legenda) return null;
  const ws = p.legenda.split(/\s+/).filter(Boolean);
  const por = (durationInFrames - 6) / ws.length;
  const atual = Math.min(ws.length - 1, Math.floor(frame / por));
  const janela = ws.slice(Math.max(0, atual - 2), atual + 3);
  return (
    <div style={{ position: "absolute", left: area.left, right: area.right, bottom: area.bottom + 10, display: "flex", justifyContent: "center",
      flexWrap: "wrap", gap: 12, fontFamily: fonte(p), fontWeight: 800, fontSize: width * 0.05 }}>
      {janela.map((w, i) => {
        const ativo = w === ws[atual] && i === Math.min(2, atual);
        return <span key={i} style={{ padding: "4px 12px", borderRadius: 10, background: ativo ? c.destaque : "rgba(0,0,0,0.55)",
          color: ativo ? c.tinta : "#fff" }}>{w}</span>;
      })}
    </div>
  );
};

export const Som: React.FC<{ p: GanchoProps; nome: string; em: number; volume?: number }> = ({ p, nome, em, volume = 0.6 }) =>
  p.som === false ? null : (
    <Sequence from={Math.max(0, Math.round(em))} layout="none">
      <Audio src={staticFile(`sons/${nome}.mp3`)} volume={volume} />
    </Sequence>
  );

export const Fundo: React.FC<{ p: GanchoProps; children?: React.ReactNode }> = ({ p, children }) => {
  const c = cores(p);
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  // brilho suave que respira: dá movimento desde o quadro 0
  const r = interpolate(frame, [0, 90], [0.55, 0.75]);
  return (
    <AbsoluteFill style={{ background: c.fundo }}>
      <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 42%, ${c.claro ? "#ffffff" : c.acao}22 0%, transparent ${r * 100}%)` }} />
      <svg width={width} height={height} style={{ position: "absolute", opacity: c.claro ? 0.06 : 0.08 }}>
        {Array.from({ length: Math.ceil(height / 54) }).map((_, i) => (
          <line key={i} x1={0} x2={width} y1={i * 54} y2={i * 54} stroke={c.claro ? c.tinta : "#fff"} strokeWidth={1} />
        ))}
      </svg>
      {children}
    </AbsoluteFill>
  );
};
