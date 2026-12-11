import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { Fundo, Som, Titulo, cores, fonte, useArea } from "../comum";
import { GanchoProps } from "../tipos";

// A crença aparece; no segundo 1 o carimbo (MITO, VERDADE, ERRO, PARA) bate por cima e a tela treme.
export const Carimbo: React.FC<{ p: GanchoProps }> = ({ p }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const area = useArea(p);
  const c = cores(p);
  const bate = 30;
  const s = spring({ frame: frame - bate, fps, config: { damping: 10, stiffness: 260, mass: 0.7 } });
  const tremor = frame >= bate && frame < bate + 8 ? Math.sin(frame * 2.7) * 16 * (1 - (frame - bate) / 8) : 0;
  const corC = p.carimbo_cor === "acao" ? c.acao : c.alerta;
  const flash = frame < bate ? 0 : interpolate(frame, [bate, bate + 6], [0.35, 0], { extrapolateRight: "clamp" });
  const meio = area.top + (height - area.top - area.bottom) * 0.62;
  return (
    <Fundo p={p}>
      <div style={{ position: "absolute", inset: 0, transform: `translate(${tremor}px, ${-tremor * 0.5}px)` }}>
        <div style={{ position: "absolute", top: area.top + height * 0.04, left: area.left, right: area.right }}>
          <Titulo p={p} texto={p.texto || ""} inicio={0} />
        </div>
        <div style={{ position: "absolute", left: 0, right: 0, top: meio - width * 0.13, display: "flex", justifyContent: "center",
          opacity: frame >= bate ? 1 : 0 }}>
          <div style={{ border: `${width * 0.018}px solid ${corC}`, color: corC, fontFamily: fonte(p), fontWeight: 900,
            fontSize: width * 0.2, letterSpacing: "0.04em", padding: `0 ${width * 0.05}px`, borderRadius: width * 0.03,
            transform: `rotate(-10deg) scale(${3 - 2 * s})`, textTransform: "uppercase", lineHeight: 1.15,
            background: c.claro ? "rgba(255,255,255,0.6)" : "rgba(0,0,0,0.25)" }}>{p.carimbo || "MITO"}</div>
        </div>
      </div>
      <div style={{ position: "absolute", inset: 0, background: corC, opacity: flash }} />
      <Som p={p} nome="whoosh" em={bate - 6} volume={0.45} />
      <Som p={p} nome="carimbo" em={bate} volume={0.9} />
    </Fundo>
  );
};
