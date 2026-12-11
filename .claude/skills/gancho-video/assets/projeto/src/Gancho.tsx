import React from "react";
import { AbsoluteFill, Audio, staticFile } from "remotion";
import { Legenda } from "./comum";
import { GanchoProps } from "./tipos";
import { Explosao } from "./aberturas/Explosao";
import { ZoomNumero } from "./aberturas/ZoomNumero";
import { Carimbo } from "./aberturas/Carimbo";
import { ProdutoCursor } from "./aberturas/ProdutoCursor";
import { PerguntaDigitada } from "./aberturas/PerguntaDigitada";
import { AntesDepois } from "./aberturas/AntesDepois";

const ABERTURAS = {
  explosao: Explosao,
  "zoom-numero": ZoomNumero,
  carimbo: Carimbo,
  "produto-cursor": ProdutoCursor,
  "pergunta-digitada": PerguntaDigitada,
  "antes-depois": AntesDepois,
};

export const Gancho: React.FC<GanchoProps> = (p) => {
  const A = ABERTURAS[p.abertura] || PerguntaDigitada;
  return (
    <AbsoluteFill>
      <A p={p} />
      <Legenda p={p} />
      {p.voz && <Audio src={staticFile(p.voz)} />}
    </AbsoluteFill>
  );
};
