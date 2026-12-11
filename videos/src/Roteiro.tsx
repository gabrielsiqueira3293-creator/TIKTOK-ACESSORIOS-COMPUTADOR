// Edição de um roteiro do TikTok de setup: as tomadas que você grava + tudo que não é filmagem
// (texto na tela, legenda palavra por palavra, etiqueta da parte, contador de gasto, transições, sons, grão).
// Tomada sem arquivo vira um quadro provisório com a descrição do que gravar, para conferir tempo e layout.
import React from "react";
import {
  AbsoluteFill, Audio, OffthreadVideo, Sequence, continueRender, delayRender, staticFile, useCurrentFrame,
} from "remotion";
import { CURVA, FalaPalavras, Grao, clamp01, mix, palavrasNoRitmo } from "./acabamento";
import { AREA, COR, FPS, H, RoteiroProps, Tomada, W, linhaDoTempo } from "./tipos";

// fonte local (public/fontes, OFL): o render não depende de internet
if (typeof FontFace !== "undefined") {
  const h = delayRender("fonte Inter");
  new FontFace("Inter", `url(${staticFile("fontes/Inter.woff2")}) format('woff2')`, { weight: "400 900" })
    .load()
    .then((ff) => { document.fonts.add(ff); continueRender(h); })
    .catch(() => continueRender(h));
}
const FONTE = "'Inter', system-ui, sans-serif";
const contorno = (px: number): React.CSSProperties => ({ WebkitTextStroke: `${px}px ${COR.tinta}`, paintOrder: "stroke fill" });
const real = (v: number) => `R$ ${Math.round(v)}`;

const Som: React.FC<{ nome: string; em: number; volume?: number }> = ({ nome, em, volume = 0.5 }) => (
  <Sequence from={Math.max(0, Math.round(em))} durationInFrames={FPS * 3} layout="none">
    <Audio src={staticFile(`sons/${nome}.mp3`)} volume={volume} />
  </Sequence>
);

// ───────────────────────── quadro provisório (tomada ainda não gravada)
const Provisorio: React.FC<{ t: Tomada; dur: number }> = ({ t, dur }) => {
  const f = useCurrentFrame();
  const zoom = mix(1, 1.05, CURVA.atravessa(clamp01(f / Math.max(1, dur))));
  return (
    <AbsoluteFill style={{ background: "linear-gradient(160deg, #17202B 0%, #0B0F14 70%)", fontFamily: FONTE }}>
      <AbsoluteFill style={{ transform: `scale(${zoom})` }}>
        <div style={{ position: "absolute", inset: 46, border: "4px dashed rgba(255,255,255,0.14)", borderRadius: 36 }} />
        <div style={{ position: "absolute", left: 110, right: 110, top: H * 0.43, color: COR.branco }}>
          <div style={{ color: COR.destaque, fontWeight: 800, fontSize: 34, letterSpacing: "0.12em" }}>
            TOMADA {t.id} · GRAVAR {(Math.round(t.dur_s * 2) / 2).toLocaleString("pt-BR")} S
          </div>
          <div style={{ fontWeight: 700, fontSize: 52, lineHeight: 1.18, marginTop: 18 }}>{t.desc}</div>
          <div style={{ color: COR.mudo, fontWeight: 600, fontSize: 30, marginTop: 22 }}>
            prévia · troque pela sua gravação em gravacoes/
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Visual: React.FC<{ t: Tomada; dur: number }> = ({ t, dur }) =>
  t.arquivo ? (
    <AbsoluteFill style={{ background: COR.tinta }}>
      <OffthreadVideo
        src={staticFile(t.arquivo)}
        startFrom={Math.round((t.inicio_s || 0) * FPS)}
        volume={t.volume_gravacao ?? 1}
        style={{ width: "100%", height: "100%", objectFit: "cover" }}
      />
    </AbsoluteFill>
  ) : (
    <Provisorio t={t} dur={dur} />
  );

// ───────────────────────── texto grande na tela (troca nos tempos de `textos`)
const TextoTela: React.FC<{ t: Tomada; inicio: number }> = ({ t, inicio }) => {
  const f = useCurrentFrame();
  const textos = (t.textos || []).map((x) => ({ ...x, f: inicio + Math.round(x.em_s * FPS) }));
  const atual = [...textos].reverse().find((x) => f >= x.f);
  if (!atual) return null;
  return (
    <div style={{ position: "absolute", top: H * 0.17, left: W * 0.07, right: W * 0.07, fontFamily: FONTE }}>
      <FalaPalavras
        key={atual.f}
        palavras={palavrasNoRitmo(atual.texto, atual.f, FPS, 45)}
        tamanho={atual.texto.length > 22 ? 84 : 104}
        cor={COR.branco}
        destaque={COR.destaque}
        peso={900}
        fonte={FONTE}
        durPalavra={6}
        style={{ ...contorno(16), letterSpacing: "-0.01em", textTransform: "uppercase" }}
      />
    </div>
  );
};

// ───────────────────────── legenda da fala, palavra por palavra, acima da interface do app
const Legenda: React.FC<{ t: Tomada; inicio: number }> = ({ t, inicio }) => {
  if (!t.fala) return null;
  return (
    <div style={{ position: "absolute", left: W * AREA.esquerda + 30, right: W * AREA.direita + 10, bottom: H * AREA.base + 20 }}>
      <FalaPalavras
        palavras={palavrasNoRitmo(t.fala, inicio + 4, FPS, 15)}
        tamanho={58}
        cor={COR.branco}
        destaque={COR.destaque}
        peso={800}
        fonte={FONTE}
        alinhamento="left"
        style={contorno(11)}
      />
    </div>
  );
};

// ───────────────────────── etiqueta da parte e contador de gasto (topo, abaixo das abas do app)
const Topo: React.FC<{ props: RoteiroProps; linha: ReturnType<typeof linhaDoTempo> }> = ({ props, linha }) => {
  const f = useCurrentFrame();
  // valor do contador: anima de um gasto para o próximo na tomada que o define
  let valor = props.gasto_inicial || 0;
  let pulso = 0;
  props.tomadas.forEach((t, i) => {
    if (t.gasto == null) return;
    const de = valor;
    const comeco = linha[i].inicio + 10;
    const p = clamp01((f - comeco) / 22);
    valor = f >= comeco ? mix(de, t.gasto, CURVA.entra(p)) : de;
    if (f >= comeco) pulso = Math.max(pulso, Math.sin(Math.PI * clamp01((f - comeco) / 26)));
    if (f >= comeco + 22) valor = t.gasto;
  });
  const entra = CURVA.entra(clamp01(f / 10));
  const pilula: React.CSSProperties = {
    fontFamily: FONTE, fontWeight: 900, fontSize: 38, padding: "12px 24px", borderRadius: 99,
    transform: `translateY(${(1 - entra) * -30}px)`, opacity: entra,
  };
  return (
    <div style={{ position: "absolute", top: H * 0.115, left: W * AREA.esquerda + 20, right: W * 0.05, display: "flex", justifyContent: "space-between" }}>
      {props.parte ? <div style={{ ...pilula, background: COR.destaque, color: COR.tinta }}>PARTE {props.parte}</div> : <div />}
      {props.meta ? (
        <div
          style={{
            ...pilula,
            background: pulso > 0.05 ? COR.destaque : "rgba(11,15,20,0.82)",
            color: pulso > 0.05 ? COR.tinta : COR.branco,
            transform: `${pilula.transform} scale(${1 + pulso * 0.12})`,
            boxShadow: pulso > 0.05 ? `0 0 ${40 * pulso}px ${COR.destaque}` : undefined,
          }}
        >
          {real(valor)} <span style={{ opacity: 0.6 }}>/ {real(props.meta)}</span>
        </div>
      ) : null}
    </div>
  );
};

// ───────────────────────── composição
export const Roteiro: React.FC<RoteiroProps> = (props) => {
  const f = useCurrentFrame();
  const linha = linhaDoTempo(props.tomadas);
  return (
    <AbsoluteFill style={{ background: COR.tinta }}>
      {props.tomadas.map((t, i) => {
        const L = linha[i];
        const prox = linha[i + 1];
        // entra empurrando da direita; sai empurrada para a esquerda quando a próxima entra
        let x = 0;
        let borrao = 0;
        if (L.sobre && f < L.inicio + L.sobre) {
          const p = clamp01((f - L.inicio) / L.sobre);
          x = (1 - CURVA.atravessa(p)) * W;
          borrao = Math.sin(Math.PI * p) * 22;
        }
        if (prox && prox.sobre && f >= prox.inicio) {
          const p = clamp01((f - prox.inicio) / prox.sobre);
          x = -CURVA.atravessa(p) * W;
          borrao = Math.sin(Math.PI * p) * 22;
        }
        const s = Math.round(borrao);
        return (
          <Sequence key={t.id} from={L.inicio} durationInFrames={L.dur}>
            <svg width={0} height={0} style={{ position: "absolute" }}>
              <filter id={`rastro-${t.id}-${s}`} x="-20%" y="0" width="140%" height="100%">
                <feGaussianBlur stdDeviation={`${s} 0`} />
              </filter>
            </svg>
            <AbsoluteFill style={{ transform: `translateX(${x}px)`, filter: s > 0 ? `url(#rastro-${t.id}-${s})` : undefined }}>
              <Visual t={t} dur={L.dur} />
            </AbsoluteFill>
            {/* som do produto: só no quadro provisório (na gravação vale o som real) */}
            {!t.arquivo ? (t.sons || []).map((m, k) => <Som key={k} nome={m.nome} em={m.em_s * FPS} volume={m.volume} />) : null}
          </Sequence>
        );
      })}

      {/* textos e legendas ficam por cima das transições */}
      {props.tomadas.map((t, i) => {
        const L = linha[i];
        const visivel = f >= L.inicio && f < L.fim && !(linha[i + 1] && f >= linha[i + 1].inicio);
        return visivel ? (
          <React.Fragment key={t.id}>
            <TextoTela t={t} inicio={L.inicio} />
            <Legenda t={t} inicio={L.inicio} />
          </React.Fragment>
        ) : null;
      })}

      <Topo props={props} linha={linha} />
      <Grao opacidade={0.05} />

      {/* sons de edição: whoosh em cada empurra, pop em cada texto, brilho no contador */}
      {linha.map((L, i) => (L.sobre ? <Som key={`w${i}`} nome="whoosh" em={L.inicio - 2} volume={0.35} /> : null))}
      {props.tomadas.flatMap((t, i) =>
        (t.textos || []).map((x, k) => <Som key={`p${i}-${k}`} nome="pop" em={linha[i].inicio + x.em_s * FPS} volume={0.3} />),
      )}
      {props.tomadas.map((t, i) => (t.gasto != null ? <Som key={`b${i}`} nome="brilho" em={linha[i].inicio + 10} volume={0.4} /> : null))}
    </AbsoluteFill>
  );
};
