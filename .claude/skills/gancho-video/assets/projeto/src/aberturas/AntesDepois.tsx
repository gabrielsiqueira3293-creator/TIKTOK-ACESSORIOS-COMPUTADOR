import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import { Fundo, Som, Titulo, cores, fonte, nbsp, useArea } from "../comum";
import { GanchoProps } from "../tipos";

// ANTES em cima (cor de alerta); no segundo 1 o DEPOIS entra varrendo a tela (cor de ação).
export const AntesDepois: React.FC<{ p: GanchoProps }> = ({ p }) => {
  const frame = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const area = useArea(p);
  const c = cores(p);
  const vira = 28;
  const varre = interpolate(frame, [vira, vira + 10], [0, 100], { easing: Easing.out(Easing.cubic), extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const sA = spring({ frame, fps, config: { damping: 14 } });
  const sD = spring({ frame: frame - vira - 6, fps, config: { damping: 12 } });
  const topo = area.top + (p.texto ? height * 0.12 : 0);
  const util = height - topo - area.bottom - (p.legenda ? height * 0.07 : 0); // a legenda fica abaixo do DEPOIS
  const painel = (rotulo: string, texto: string, cor: string, s: number) => (
    <div style={{ height: "100%", display: "flex", flexDirection: "column", justifyContent: "center", padding: `0 ${area.left}px`,
      transform: `scale(${0.9 + 0.1 * s})`, opacity: s }}>
      <div style={{ alignSelf: "flex-start", background: cor, color: "#fff", fontFamily: fonte(p), fontWeight: 900, fontSize: width * 0.05,
        padding: "8px 22px", borderRadius: 999, letterSpacing: "0.08em" }}>{rotulo}</div>
      <div style={{ fontFamily: fonte(p), fontWeight: 800, fontSize: texto.length > 22 ? width * 0.085 : width * 0.12, color: c.texto,
        marginTop: 18, lineHeight: 1.05, letterSpacing: "-0.02em" }}>{nbsp(texto)}</div>
    </div>
  );
  return (
    <Fundo p={p}>
      {p.texto && (
        <div style={{ position: "absolute", top: area.top, left: area.left, right: area.right }}>
          <Titulo p={p} texto={p.texto} inicio={0} tamanho={width * 0.07} />
        </div>
      )}
      <div style={{ position: "absolute", left: 0, right: 0, top: topo, height: util / 2 }}>
        {painel(p.antes?.rotulo || "ANTES", p.antes?.texto || "", c.alerta, sA)}
      </div>
      <div style={{ position: "absolute", left: area.left, right: area.right, top: topo + util / 2 - 3, height: 6, background: c.claro ? c.tinta : "#fff", opacity: 0.25 }} />
      <div style={{ position: "absolute", left: 0, right: 0, top: topo + util / 2, height: util / 2, clipPath: `inset(0 ${100 - varre}% 0 0)`,
        background: c.claro ? c.papel : c.tinta }}>
        {painel(p.depois?.rotulo || "DEPOIS", p.depois?.texto || "", c.acao_esc, sD)}
      </div>
      <Som p={p} nome="pop" em={2} volume={0.4} />
      <Som p={p} nome="whoosh" em={vira - 2} volume={0.6} />
      <Som p={p} nome="brilho" em={vira + 8} volume={0.35} />
    </Fundo>
  );
};
