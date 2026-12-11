import React from "react";
import { Composition } from "remotion";
import { Roteiro } from "./Roteiro";
import { Ugc, UgcProps, duracaoUgc } from "./Ugc";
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

const ugcPadrao: UgcProps = {
  id: "exemplo-ugc",
  gancho: "isso deveria vir junto com todo monitor",
  fim: "toca no carrinho aqui embaixo",
  carrinho: true,
  preco: null,
  cenas: [
    { id: "01", dur_s: 3, acao: "o dedo aperta o botão e a luz acende", foley: [{ nome: "botao", em_s: 1 }] },
    { id: "02", dur_s: 3, acao: "plano aberto da mesa iluminada" },
  ],
};

export const RemotionRoot: React.FC = () => (
  <>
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
  <Composition
    id="Ugc"
    component={Ugc}
    fps={FPS}
    width={W}
    height={H}
    durationInFrames={180}
    defaultProps={ugcPadrao}
    calculateMetadata={({ props }) => ({ durationInFrames: duracaoUgc(props.cenas) })}
  />
  </>
);
