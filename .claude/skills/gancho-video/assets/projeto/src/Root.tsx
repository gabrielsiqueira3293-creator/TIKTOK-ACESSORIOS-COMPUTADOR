import React from "react";
import { Composition } from "remotion";
import { Gancho } from "./Gancho";
import { GanchoProps, TAMANHOS } from "./tipos";
import marca from "./marca.json";

const FPS = 30;

const padrao: GanchoProps = {
  id: "exemplo",
  abertura: "carimbo",
  finalidade: "anuncio",
  formato: "9x16",
  fundo: "escuro",
  texto: "Doce caseiro dá pouco lucro?",
  destaque: "lucro",
  carimbo: "MITO",
  legenda: "Doce caseiro dá pouco lucro? Mito.",
  marca,
};

export const RemotionRoot: React.FC = () => (
  <Composition
    id="Gancho"
    component={Gancho}
    fps={FPS}
    width={1080}
    height={1920}
    durationInFrames={90}
    defaultProps={padrao}
    calculateMetadata={({ props }) => {
      const [w, h] = TAMANHOS[props.formato || "9x16"];
      return { width: w, height: h, durationInFrames: Math.round((props.duracao_s || 3) * FPS) };
    }}
  />
);
