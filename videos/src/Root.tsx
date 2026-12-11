import React from "react";
import { Composition } from "remotion";
import { Roteiro } from "./Roteiro";
import { FPS, H, RoteiroProps, W, duracaoTotal } from "./tipos";

const padrao: RoteiroProps = {
  id: "exemplo",
  titulo: "Exemplo",
  parte: 1,
  meta: 300,
  gasto_inicial: 0,
  tomadas: [
    { id: "01", desc: "plano aberto da mesa", dur_s: 3, textos: [{ em_s: 0, texto: "PARTE 1" }], fala: "Essa é a minha mesa." },
    { id: "02", desc: "close nos fios", dur_s: 2, fala: "Fio pra todo lado." },
  ],
};

export const RemotionRoot: React.FC = () => (
  <Composition
    id="Roteiro"
    component={Roteiro}
    fps={FPS}
    width={W}
    height={H}
    durationInFrames={150}
    defaultProps={padrao}
    calculateMetadata={({ props }) => ({ durationInFrames: duracaoTotal(props.tomadas) })}
  />
);
