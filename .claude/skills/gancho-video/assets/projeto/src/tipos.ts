// O que cada gancho pode pedir. Só preencha o que a abertura escolhida usa (veja references/aberturas.md).
export type Abertura = "explosao" | "zoom-numero" | "carimbo" | "produto-cursor" | "pergunta-digitada" | "antes-depois";
export type Finalidade = "anuncio" | "reels" | "stories" | "shorts" | "outro";

export type Cores = {
  tinta: string; papel: string; acao: string; acao_esc?: string; alerta: string; destaque: string; branco?: string;
};

export type Marca = { nome?: string; fonte_titulo?: string; cor: Cores };

// todo campo opcional pode vir null (o render.mjs manda null no que o gancho não usa)
export type GanchoProps = {
  id: string;
  abertura: Abertura;
  finalidade: Finalidade;
  formato?: "9x16" | "4x5" | "1x1" | null;
  duracao_s?: number | null;            // padrão 3
  fundo?: "escuro" | "claro" | null;
  texto?: string | null;                // o texto do gancho na tela
  destaque?: string | null;             // palavra(s) do texto com marca-texto
  numero?: string | null;               // zoom-numero: "28%", "R$ 4 mil", "31"
  rotulo?: string | null;               // zoom-numero: o que o número significa
  carimbo?: string | null;              // carimbo: "MITO", "VERDADE", "ERRO", "PARA"
  carimbo_cor?: "alerta" | "acao" | null;
  imagens?: string[] | null;            // explosao: prints do produto (caminhos dentro de public/)
  selo?: string | null;                 // explosao: o selo que bate no meio
  imagem?: string | null;               // produto-cursor: print da tela/produto
  foco?: [number, number] | null;       // produto-cursor: onde o cursor clica (0–1, 0–1)
  antes?: { rotulo?: string | null; texto: string } | null;
  depois?: { rotulo?: string | null; texto: string } | null;
  legenda?: string | null;              // a fala, palavra por palavra na base (para quem assiste sem som)
  voz?: string | null;                  // narração do gancho (public/...)
  som?: boolean | null;                 // efeitos sonoros (padrão: sim)
  marca: Marca;
};

// fração da tela coberta pela interface de cada plataforma (references/finalidades.json)
export const AREAS: Record<Finalidade, { topo: number; base: number; lados: number }> = {
  anuncio: { topo: 0.14, base: 0.2, lados: 0.06 },
  reels: { topo: 0.14, base: 0.22, lados: 0.12 },
  stories: { topo: 0.14, base: 0.18, lados: 0.06 },
  shorts: { topo: 0.12, base: 0.25, lados: 0.15 },
  outro: { topo: 0.12, base: 0.18, lados: 0.06 },
};

export const TAMANHOS = { "9x16": [1080, 1920], "4x5": [1080, 1350], "1x1": [1080, 1080] } as const;
