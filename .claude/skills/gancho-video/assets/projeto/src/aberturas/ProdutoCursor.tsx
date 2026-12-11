import React from "react";
import { Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import { Fundo, Som, Titulo, cores, useArea } from "../comum";
import { GanchoProps } from "../tipos";

// O produto real na tela, a câmera aproxima, o cursor vai até o ponto e clica; o ponto ganha um destaque.
export const ProdutoCursor: React.FC<{ p: GanchoProps }> = ({ p }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const area = useArea(p);
  const c = cores(p);
  const [fx, fy] = p.foco || [0.5, 0.5];
  const cardW = width - area.left - area.right;
  const cardH = cardW * 0.72;
  const cardTop = area.top + height * 0.25; // abaixo de um título de até 3 linhas
  const zoom = interpolate(frame, [0, 80], [1, 1.32], { easing: Easing.inOut(Easing.cubic), extrapolateRight: "clamp" });
  const entra = spring({ frame, fps, config: { damping: 18 } });
  const clique = 40;
  const t = interpolate(frame, [8, clique], [0, 1], { easing: Easing.inOut(Easing.quad), extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const alvoX = area.left + cardW * fx, alvoY = cardTop + cardH * fy;
  const curX = interpolate(t, [0, 1], [width * 0.92, alvoX]);
  const curY = interpolate(t, [0, 1], [height * 0.82, alvoY]);
  const ondas = interpolate(frame, [clique, clique + 14], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const aperto = frame >= clique && frame < clique + 4 ? 0.85 : 1;
  return (
    <Fundo p={p}>
      <div style={{ position: "absolute", top: area.top, left: area.left, right: area.right }}>
        <Titulo p={p} texto={p.texto || ""} inicio={0} tamanho={width * 0.082} />
      </div>
      <div style={{ position: "absolute", left: area.left, top: cardTop, width: cardW, height: cardH, borderRadius: 24, overflow: "hidden",
        boxShadow: "0 30px 60px rgba(0,0,0,0.4)", background: "#fff", transform: `translateY(${(1 - entra) * 80}px)`, opacity: entra }}>
        {p.imagem && <Img src={staticFile(p.imagem)} style={{ width: "100%", height: "100%", objectFit: "cover",
          transformOrigin: `${fx * 100}% ${fy * 100}%`, transform: `scale(${zoom})` }} />}
      </div>
      <div style={{ position: "absolute", left: alvoX - 90 * ondas, top: alvoY - 90 * ondas, width: 180 * ondas, height: 180 * ondas,
        borderRadius: "50%", border: `8px solid ${c.destaque}`, opacity: 1 - ondas }} />
      {frame >= clique + 2 && (
        <div style={{ position: "absolute", left: alvoX - 110, top: alvoY - 46, width: 220, height: 92, borderRadius: 14,
          border: `6px solid ${c.destaque}`, opacity: interpolate(frame, [clique + 2, clique + 8], [0, 1], { extrapolateRight: "clamp" }) }} />
      )}
      <svg width={70} height={70} viewBox="0 0 24 24" style={{ position: "absolute", left: curX - 8, top: curY - 4, transform: `scale(${aperto})`,
        filter: "drop-shadow(0 4px 6px rgba(0,0,0,0.5))" }}>
        <path d="M4 2 L4 20 L9 15 L12.5 22 L15.5 20.5 L12 14 L19 14 Z" fill="#fff" stroke="#111" strokeWidth={1.4} strokeLinejoin="round" />
      </svg>
      <Som p={p} nome="whoosh" em={0} volume={0.35} />
      <Som p={p} nome="clique" em={clique} volume={0.9} />
      <Som p={p} nome="brilho" em={clique + 3} volume={0.35} />
    </Fundo>
  );
};
