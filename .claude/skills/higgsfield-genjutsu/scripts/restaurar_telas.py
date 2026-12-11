#!/usr/bin/env python3
"""Cola as telas ORIGINAIS do vídeo de volta numa imagem de referência (placa) gerada pela IA.

Por quê: a Genjutsu copia o que vê nas imagens de referência. Se a tela da referência mostrar
outro programa, ou estiver apagada, o vídeo sai com outro programa ou com a tela apagada.
Depois deste passo, cada tela da referência mostra exatamente o que a mesma tela mostra no vídeo.

Uso:
  conferir os cantos marcados:
    python3 restaurar_telas.py --telas telas.json --posicao 1 --previa saida.png
  colar as telas na placa:
    python3 restaurar_telas.py --telas telas.json --posicao 1 --placa placa.png --saida placa_final.png

telas.json (cantos em 0..1 sobre o quadro-chave, na ordem: cima-esq, cima-dir, baixo-dir, baixo-esq):
{
  "posicoes": [
    {"id": 1, "quadro": "quadros_chave/posicao1_05.20s.png", "tempo_s": 5.2,
     "telas": [{"nome": "Tela 1", "conteudo": "painel de métricas rosa e preto",
                "cantos": [[0, 0.17], [1, 0.168], [1, 0.775], [0, 0.778]]}]}
  ]
}
Saídas: a placa final e <saida>_conferencia.png (original | placa | final, com as telas marcadas).
Deslocamento acima de 5%: a IA mudou o enquadramento, refaça a placa.
"""
import argparse, json, sys
from pathlib import Path

import cv2
import numpy as np


def ler_pos(arq, pid):
    cfg = json.loads(Path(arq).read_text())
    for p in cfg["posicoes"]:
        if str(p["id"]) == str(pid):
            p["_base"] = Path(arq).parent
            return p
    sys.exit(f"posição {pid} não está em {arq}")


def cantos_px(tela, w, h):
    return np.float32([[x * (w - 1), y * (h - 1)] for x, y in tela["cantos"]])


def mascara(quads, w, h):
    m = np.zeros((h, w), np.uint8)
    for q in quads:
        cv2.fillConvexPoly(m, np.int32(np.round(q)), 255)
    return m


def desenhar(img, quads, nomes, cor=(0, 214, 255)):
    out = img.copy()
    esp = max(2, img.shape[1] // 300)
    for q, n in zip(quads, nomes):
        cv2.polylines(out, [np.int32(np.round(q))], True, cor, esp)
        c = q.mean(axis=0)
        cv2.putText(out, n, (int(c[0]) - 40, int(c[1])), cv2.FONT_HERSHEY_SIMPLEX, img.shape[1] / 700, cor, esp)
    return out


def _plausivel(H, wo, ho, wp, hp):
    """A transformação é um enquadramento possível? (sem espelhar, sem esmagar, escala razoável)"""
    if H is None or not np.all(np.isfinite(H)):
        return False
    c = np.float32([[0, 0], [wo, 0], [wo, ho], [0, ho]]).reshape(-1, 1, 2)
    d = cv2.perspectiveTransform(c, H).reshape(-1, 2)
    area = cv2.contourArea(d.astype(np.float32))
    esperado = wp * hp
    return cv2.isContourConvex(d.astype(np.float32)) and 0.2 * esperado < area < 5 * esperado


def alinhar(orig, placa, quads_o):
    """Acha a transformação quadro original -> placa.

    Retorna (H, método, deslocamento em % da largura ou None se NÃO confirmado).
    Tenta, nesta ordem: pontos casados perto das telas; pontos casados na imagem toda; bordas (ECC).
    Nunca esconde um deslocamento grande: devolve o valor medido, qualquer que seja.
    """
    ho, wo = orig.shape[:2]; hp, wp = placa.shape[:2]
    base = np.float64([[wp / wo, 0, 0], [0, hp / ho, 0], [0, 0, 1]])
    k = min(1.0, (2 * wo) / wp)
    pl = cv2.resize(placa, (int(wp * k), int(hp * k)), interpolation=cv2.INTER_AREA)
    S = np.float64([[k, 0, 0], [0, k, 0], [0, 0, 1]])
    go = cv2.cvtColor(orig, cv2.COLOR_BGR2GRAY); gp = cv2.cvtColor(pl, cv2.COLOR_BGR2GRAY)
    m_o = cv2.dilate(mascara(quads_o, wo, ho), np.ones((25, 25), np.uint8))

    def desloc(H):
        c = np.float32([[0, 0], [wo, 0], [wo, ho], [0, ho]]).reshape(-1, 1, 2)
        a = cv2.perspectiveTransform(c, base); b = cv2.perspectiveTransform(c, H)
        return float(np.max(np.linalg.norm(a - b, axis=2)) / wp * 100)

    orb = cv2.ORB_create(5000)
    kp, dp = orb.detectAndCompute(gp, None)
    for nome, masc in (("pontos casados perto das telas", m_o), ("pontos casados na imagem toda", None)):
        ko, do = orb.detectAndCompute(go, masc)
        if do is None or dp is None or len(ko) < 20 or len(kp) < 20:
            continue
        pares = sorted(cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(do, dp), key=lambda m: m.distance)[:1000]
        if len(pares) < 20:
            continue
        a = np.float32([ko[m.queryIdx].pt for m in pares]); b = np.float32([kp[m.trainIdx].pt for m in pares])
        H, ms = cv2.findHomography(a, b, cv2.RANSAC, 3.0)
        if H is not None and ms.sum() >= 30:
            Hf = np.linalg.inv(S) @ H
            if _plausivel(Hf, wo, ho, wp, hp):
                return Hf, f"{nome} ({int(ms.sum())})", desloc(Hf)
    try:
        bo = cv2.Canny(cv2.resize(go, (pl.shape[1], pl.shape[0])), 50, 150).astype(np.float32)
        bp = cv2.Canny(gp, 50, 150).astype(np.float32)
        bo = cv2.GaussianBlur(bo, (9, 9), 0); bp = cv2.GaussianBlur(bp, (9, 9), 0)
        W = np.eye(2, 3, dtype=np.float32)
        cc, W = cv2.findTransformECC(bo, bp, W, cv2.MOTION_AFFINE,
                                     (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-5), None, 5)
        A = np.vstack([W, [0, 0, 1]]).astype(np.float64)
        Hf = np.linalg.inv(S) @ A @ S @ base
        if cc > 0.5 and _plausivel(Hf, wo, ho, wp, hp):
            return Hf, f"bordas (ECC {cc:.2f})", desloc(Hf)
    except cv2.error:
        pass
    return base, "NÃO CONFIRMADO", None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--telas", required=True); ap.add_argument("--posicao", required=True)
    ap.add_argument("--placa"); ap.add_argument("--saida"); ap.add_argument("--previa")
    ap.add_argument("--original", help="quadro original (padrão: o do telas.json)")
    ap.add_argument("--borda", type=float, default=0.004, help="suavização da borda, fração da largura")
    a = ap.parse_args()
    pos = ler_pos(a.telas, a.posicao)
    orig = cv2.imread(str(a.original or (pos["_base"] / pos["quadro"])))
    if orig is None:
        sys.exit("não consegui abrir o quadro original")
    ho, wo = orig.shape[:2]
    if a.previa:  # mostra TODAS as regiões: amarelo fica, vermelho sai, azul troca
        prev = orig.copy()
        for t in pos["telas"]:
            cor = (90, 90, 255) if t.get("remover") else ((255, 160, 90) if t.get("troca") else (0, 214, 255))
            prev = desenhar(prev, [cantos_px(t, wo, ho)], [t["nome"]], cor)
        cv2.imwrite(a.previa, prev); print(a.previa); return
    telas = [t for t in pos["telas"] if not t.get("remover") and not t.get("troca")]  # só as regiões que ficam iguais são coladas
    if not telas:
        sys.exit("esta posição não tem tela que fica igual: nada para colar (use a placa como está)")
    quads = [cantos_px(t, wo, ho) for t in telas]; nomes = [t["nome"] for t in telas]
    if not (a.placa and a.saida):
        sys.exit("use --previa, ou --placa e --saida")
    placa = cv2.imread(a.placa)
    hp, wp = placa.shape[:2]
    H, metodo, desl = alinhar(orig, placa, quads)
    orig_na_placa = cv2.warpPerspective(orig, H, (wp, hp), flags=cv2.INTER_LANCZOS4)
    quads_p = [cv2.perspectiveTransform(q.reshape(-1, 1, 2), H).reshape(-1, 2) for q in quads]
    m = mascara(quads_p, wp, hp).astype(np.float32) / 255
    b = max(1, int(a.borda * wp))
    m = cv2.erode(m, np.ones((b, b), np.uint8)); m = cv2.GaussianBlur(m, (0, 0), b)
    final = (orig_na_placa * m[..., None] + placa * (1 - m[..., None])).astype(np.uint8)
    cv2.imwrite(a.saida, final)
    alt = 900
    def r(x): return cv2.resize(x, (int(x.shape[1] * alt / x.shape[0]), alt))
    conf = np.hstack([r(desenhar(orig, quads, nomes)), r(desenhar(placa, quads_p, nomes, (0, 0, 255))), r(final)])
    p_conf = str(Path(a.saida).with_name(Path(a.saida).stem + "_conferencia.png"))
    cv2.imwrite(p_conf, conf)
    if desl is None:
        print("alinhamento: NÃO CONFIRMADO. Não achei o quadro original dentro da placa: as telas foram coladas na")
        print("posição de escala simples e podem estar no lugar errado. Olhe a conferência; se não bater, refaça a placa.")
        print(a.saida); print(p_conf); return
    print(f"alinhamento: {metodo} · deslocamento do enquadramento: {desl:.1f}% da largura")
    if desl > 5:
        print("ATENÇÃO: a placa saiu com o enquadramento deslocado em relação ao vídeo (mais de 5%). Refaça a edição da imagem.")
    elif desl > 2:
        print("Aviso: leve deslocamento (2 a 5%). Aceitável; se a Genjutsu der salto de câmera, refaça esta placa primeiro.")
    if metodo.startswith("escala"):
        print("ATENÇÃO: não deu para confirmar o alinhamento. Olhe a conferência com cuidado.")
    print(a.saida); print(p_conf)


if __name__ == "__main__":
    main()
