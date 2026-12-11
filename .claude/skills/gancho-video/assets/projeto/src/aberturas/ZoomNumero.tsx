import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { Fundo, Som, Titulo, cores, fonte, nbsp, useArea } from "../comum";
import { GanchoProps } from "../tipos";

// O número entra gigante, assenta com impacto e conta até o valor; o rótulo explica o que ele significa.
export const ZoomNumero: React.FC<{ p: GanchoProps }> = ({ p }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const area = useArea(p);
  const c = cores(p);
  const num = p.numero || "0";
  const m = num.match(/^(\D*?)([\d.,]+)(.*)$/);
  const s = spring({ frame: frame - 3, fps, config: { damping: 11, stiffness: 170 } });
  let mostra = nbsp(num);
  if (m) {
    const alvo = parseFloat(m[2].replace(/\./g, "").replace(",", "."));
    const casas = (m[2].split(",")[1] || "").length;
    const v = interpolate(frame, [3, 20], [0, alvo], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    mostra = nbsp(m[1]) + v.toLocaleString("pt-BR", { minimumFractionDigits: casas, maximumFractionDigits: casas }) + m[3];
  }
  const anel = interpolate(frame, [6, 22], [0, 1.6], { extrapolateRight: "clamp" });
  const anelOp = interpolate(frame, [6, 22], [0.5, 0], { extrapolateRight: "clamp" });
  const rot = spring({ frame: frame - 22, fps, config: { damping: 200 } });
  const tam = Math.min(width * 0.34, (width * 1.5) / Math.max(3, mostra.length));
  const meio = area.top + (height - area.top - area.bottom) * 0.52;
  return (
    <Fundo p={p}>
      <div style={{ position: "absolute", left: width / 2 - width * 0.4, top: meio - width * 0.4, width: width * 0.8, height: width * 0.8,
        borderRadius: "50%", border: `${width * 0.02}px solid ${c.destaque}`, transform: `scale(${anel})`, opacity: anelOp }} />
      <div style={{ position: "absolute", left: 0, right: 0, top: meio - tam * 0.6, textAlign: "center", fontFamily: fonte(p), fontWeight: 800,
        fontSize: tam, color: c.claro ? c.tinta : c.destaque, transform: `scale(${4 - 3 * s})`, opacity: Math.min(1, s * 2),
        letterSpacing: "-0.04em", lineHeight: 1 }}>{mostra}</div>
      {p.rotulo && (
        <div style={{ position: "absolute", left: area.left, right: area.right, top: meio + tam * 0.55, textAlign: "center", fontFamily: fonte(p),
          fontWeight: 700, fontSize: width * 0.06, color: c.texto, opacity: rot, transform: `translateY(${(1 - rot) * 30}px)` }}>{nbsp(p.rotulo)}</div>
      )}
      {p.texto && (
        <div style={{ position: "absolute", top: area.top, left: area.left, right: area.right }}>
          <Titulo p={p} texto={p.texto} inicio={0} tamanho={width * 0.075} />
        </div>
      )}
      <Som p={p} nome="whoosh" em={0} volume={0.5} />
      <Som p={p} nome="impacto" em={0} volume={0.75} />
      <Som p={p} nome="pop" em={22} volume={0.4} />
    </Fundo>
  );
};
