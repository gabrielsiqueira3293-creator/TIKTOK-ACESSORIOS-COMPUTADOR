import React from "react";
import { Img, interpolate, random, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Fundo, Som, Titulo, cores, fonte, useArea } from "../comum";
import { GanchoProps } from "../tipos";

// Páginas/prints do produto voam para a mesa, uma atrás da outra, e o selo bate no meio.
export const Explosao: React.FC<{ p: GanchoProps }> = ({ p }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const area = useArea(p);
  const c = cores(p);
  const imgs = (p.imagens || []).slice(0, 12);
  const largura = width * (imgs.length > 4 ? 0.3 : 0.4);
  const meioY = area.top + (height - area.top - area.bottom) * 0.55;
  const seloEm = 10 + imgs.length * 3 + 8;
  const sSelo = spring({ frame: frame - seloEm, fps, config: { damping: 9, stiffness: 180 } });
  const tremor = frame >= seloEm && frame < seloEm + 6 ? Math.sin(frame * 3) * 10 * (1 - (frame - seloEm) / 6) : 0;
  return (
    <Fundo p={p}>
      <div style={{ position: "absolute", inset: 0, transform: `translate(${tremor}px, ${tremor * 0.6}px)` }}>
        {imgs.map((src, i) => {
          const atraso = 4 + i * 3;
          const s = spring({ frame: frame - atraso, fps, config: { damping: 15, stiffness: 120 } });
          const ang = random(`a${i}`) * Math.PI * 2;
          const deX = width / 2 + Math.cos(ang) * width * 1.2;
          const deY = meioY + Math.sin(ang) * height * 0.9;
          const col = i % 3, lin = Math.floor(i / 3);
          const paraX = width * (0.19 + col * 0.31) + (random(`x${i}`) - 0.5) * width * 0.06;
          const paraY = meioY + (lin - (Math.ceil(imgs.length / 3) - 1) / 2) * largura * 0.55 + (random(`y${i}`) - 0.5) * 60;
          const rot = (random(`r${i}`) - 0.5) * 28;
          const x = interpolate(s, [0, 1], [deX, paraX]);
          const y = interpolate(s, [0, 1], [deY, paraY]);
          return (
            <Img key={i} src={staticFile(src)} style={{ position: "absolute", width: largura, left: x - largura / 2, top: y - largura * 0.35,
              transform: `rotate(${rot * s + (1 - s) * 90}deg) scale(${0.6 + 0.4 * s})`, borderRadius: 14, border: `6px solid #fff`,
              boxShadow: "0 18px 40px rgba(0,0,0,0.35)", opacity: frame >= atraso ? 1 : 0 }} />
          );
        })}
      </div>
      <div style={{ position: "absolute", top: area.top, left: area.left, right: area.right }}>
        <Titulo p={p} texto={p.texto || ""} inicio={2} />
      </div>
      {p.selo && (
        <div style={{ position: "absolute", left: 0, right: 0, top: meioY - width * 0.07, display: "flex", justifyContent: "center",
          opacity: frame >= seloEm ? 1 : 0 }}>
          <div style={{ background: c.destaque, color: c.tinta, fontFamily: fonte(p), fontWeight: 800, fontSize: width * 0.07,
            padding: `${width * 0.025}px ${width * 0.05}px`, borderRadius: 999, transform: `scale(${2.4 - 1.4 * sSelo}) rotate(-4deg)`,
            boxShadow: "0 14px 0 rgba(0,0,0,0.25)", textAlign: "center", maxWidth: width * 0.86 }}>{p.selo}</div>
        </div>
      )}
      <Som p={p} nome="riser" em={0} volume={0.45} />
      {imgs.slice(0, 5).map((_, i) => <Som key={i} p={p} nome="papel" em={6 + i * 3} volume={0.5} />)}
      <Som p={p} nome="impacto" em={seloEm - 9} volume={0.8} />
    </Fundo>
  );
};
