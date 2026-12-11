import React from "react";
import { interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { Fundo, Som, cores, fonte, nbsp, useArea } from "../comum";
import { GanchoProps } from "../tipos";

const norm = (s: string) => s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/[^\w$%]/g, "");

// A pergunta aparece sendo digitada, com cursor piscando; no fim, a palavra-chave ganha o marca-texto.
export const PerguntaDigitada: React.FC<{ p: GanchoProps }> = ({ p }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const area = useArea(p);
  const c = cores(p);
  const texto = nbsp(p.texto);
  const porLetra = Math.max(0.6, Math.min(1.4, 48 / Math.max(1, texto.length)));
  const fim = 4 + texto.length * porLetra;
  const n = Math.floor(interpolate(frame, [4, fim], [0, texto.length], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
  const visivel = texto.slice(0, n);
  const destaque = new Set((p.destaque || "").split(/\s+/).map(norm).filter(Boolean));
  const marca = interpolate(frame, [fim + 3, fim + 11], [0, 100], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const tam = texto.length > 50 ? width * 0.075 : width * 0.095;
  const teclas = Array.from({ length: Math.min(10, Math.floor(texto.length / 4)) }, (_, i) => 4 + i * ((fim - 4) / Math.min(10, Math.floor(texto.length / 4))));
  return (
    <Fundo p={p}>
      <div style={{ position: "absolute", left: area.left, right: area.right, top: area.top + (height - area.top - area.bottom) * 0.28,
        fontFamily: fonte(p), fontWeight: 800, fontSize: tam, lineHeight: 1.12, color: c.texto, letterSpacing: "-0.02em" }}>
        {visivel.split(/( +)/).map((w, i) => {
          const d = destaque.has(norm(w));
          return <span key={i} style={{ backgroundImage: d && c.claro ? `linear-gradient(transparent 58%, ${c.destaque} 58%)` : undefined,
            backgroundSize: `${marca}% 100%`, backgroundRepeat: "no-repeat", color: d && !c.claro && marca > 0 ? c.destaque : undefined }}>{w}</span>;
        })}
        <span style={{ display: "inline-block", width: tam * 0.08, height: tam * 0.95, marginLeft: 6, verticalAlign: "text-bottom",
          background: c.acao, opacity: Math.floor(frame / 8) % 2 === 0 || frame < fim ? 1 : 0 }} />
      </div>
      {teclas.map((t, i) => <Som key={i} p={p} nome="tecla" em={t} volume={0.35} />)}
      <Som p={p} nome="pop" em={fim + 3} volume={0.5} />
    </Fundo>
  );
};
