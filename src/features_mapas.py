"""Variáveis tiradas dos mapas de calor das rotas (aula 5 de tecnologia, nível 1: regra).

Cada mapa (192 × 192 px, últimos 90 dias de corridas ao ar livre) é lido só por cor de pixel:
  rota     = laranja da corrida, pela regra da aula (r > 190, r − b > 70 e g < 200), mais o amarelo forte
             do trecho mais repetido, menos o contorno fixo dos lagos (ajustes da conferência a olho, D-057 e D-058)
  parque   = verde (197, 226, 175)   ·   orla = água (170, 207, 230) ou areia (240, 228, 196)
  avenida  = amarelo claro (250, 236, 190)
Para cada mapa:
  tem_mapa          existe mapa na data (quem não tem não correu ao ar livre com GPS)
  rota_px           quantos pixels de rota (volume do que foi desenhado)
  pct_parque        fração da rota a até 2 px do verde   (a regra do slide "rota no parque")
  pct_orla          fração da rota a até 2 px da água
  pct_avenida       fração da rota a até 2 px de avenida
  alcance           espalhamento da rota (desvio-padrão da posição dos pixels, em px)
  concentracao      fração da rota dentro da janela de 32 × 32 px mais cheia (voltas no mesmo lugar)
  intensidade       saturação média da rota (r − b): traço forte = rota repetida muitas vezes
  n_trechos         em quantos trechos separados a rota se divide (falhas de até 2 px juntas; trechos ≥ 15 px)
  cobertura         fração das 256 casas de uma grade 16 × 16 que a rota toca (quanto da cidade percorre)
Datas: 31/07 (entra no modelo, nada posterior ao corte) e 30/09 (descreve a base de hoje).

Grava dados/processados/features_mapas.parquet (user_id, data, variáveis) — os brutos não mudam.
Uso, da raiz:  .venv\\Scripts\\python.exe src\\features_mapas.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from scipy import ndimage

RAIZ = Path(__file__).resolve().parents[1]
BRUTOS = RAIZ / 'dados' / 'brutos' / 'heatmap'
PROC = RAIZ / 'dados' / 'processados'
DATAS = ['2026-07-31', '2026-09-30']
PERTO = np.ones((5, 5), bool)          # vizinhança de 2 px


def perto_de(a, cor, tol):
    m = (np.abs(a - np.array(cor)) <= tol).all(axis=2)
    return ndimage.binary_dilation(m, structure=PERTO)


def ler(caminho):
    a = np.asarray(Image.open(caminho).convert('RGB')).astype(int)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    # regra da aula (laranja), com dois ajustes da conferência a olho (D-057):
    #  + o amarelo forte do trecho mais repetido (azul < 160; o amarelo das avenidas tem azul 190)
    #  − o contorno fixo dos lagos (214, 150, 120), que é desenho do mapa e não corrida
    laranja = (r > 190) & (r - b > 70) & (g < 200)
    amarelo = (r > 240) & (g >= 200) & (b < 160)
    contorno_lago = (np.abs(a - np.array((214, 150, 120))) <= 3).all(axis=2)
    rota = (laranja | amarelo) & ~contorno_lago
    n = int(rota.sum())
    if n == 0:
        return dict(rota_px=0, pct_parque=np.nan, pct_orla=np.nan, pct_avenida=np.nan, alcance=np.nan, concentracao=np.nan, intensidade=np.nan,
                    n_trechos=0, cobertura=0.0)
    ys, xs = np.nonzero(rota)
    soma = ndimage.uniform_filter(rota.astype(float), size=32, mode='constant') * 32 * 32
    lab, k = ndimage.label(ndimage.binary_dilation(rota, iterations=2))
    tam = np.bincount(lab.ravel())[1:] if k else np.array([0])
    return dict(
        rota_px=n,
        pct_parque=float((rota & perto_de(a, (197, 226, 175), 14)).sum() / n),
        pct_orla=float((rota & (perto_de(a, (170, 207, 230), 6) | perto_de(a, (240, 228, 196), 4))).sum() / n),   # água ou faixa de areia
        pct_avenida=float((rota & perto_de(a, (250, 236, 190), 4)).sum() / n),
        alcance=float(np.sqrt(xs.var() + ys.var())),
        concentracao=float(min(soma.max() / n, 1.0)),
        intensidade=float((r - b)[rota].mean()),
        n_trechos=int((tam >= 15).sum()),
        cobertura=float((rota.reshape(16, 12, 16, 12).any(axis=(1, 3))).mean()),
    )


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    linhas = []
    for d in DATAS:
        fs = sorted((BRUTOS / d).glob('u_*.png'))
        for i, f in enumerate(fs):
            linhas.append({'user_id': f.stem, 'data': d, **ler(f)})
            if (i + 1) % 3000 == 0:
                print(d, i + 1, 'de', len(fs))
    df = pd.DataFrame(linhas)
    df.to_parquet(PROC / 'features_mapas.parquet', index=False)
    print(df.groupby('data').size())
    print(df.groupby('data')[['rota_px', 'pct_parque', 'pct_orla', 'pct_avenida', 'alcance', 'concentracao', 'intensidade', 'n_trechos', 'cobertura']].describe().T.round(3).to_string())


if __name__ == '__main__':
    main()
