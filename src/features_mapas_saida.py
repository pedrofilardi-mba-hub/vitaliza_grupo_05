"""Grupos de mapa e saída por grupo (aula 5 de tecnologia, passo 5; decisão D-058).

Base: assinantes ativos em 31/07/2026 sem saída anunciada (D-052). Rótulo da D-053: desligou a renovação ou
cancelou pelo site entre 01/08 e 29/09 (60 dias). Só o mapa de 31/07 entra: nada posterior ao corte.

1. Grupos de mapa: K-means com 5 grupos sobre 8 medidas de forma (sem a posição da rota na imagem),
   padronizadas; quem não tem mapa forma um 6º grupo. Os grupos recebem nome pelo perfil (não pelo número):
   Parque (mais % no parque), Orla (mais % na orla), Avenida (mais % em avenida), Explorador (mais rota),
   Rua curta (o que sobra). Estabilidade conferida com outro sorteio inicial (ARI).
2. Saída de cada grupo no total, por plano e por persona (régua da D-054 aplicada em 31/07).
3. Saída por faixa de % da rota no parque.
4. Quanto o mapa acrescenta a um modelo de árvores (LightGBM), em 4 × 5 rodadas pareadas.

Grava dados/processados/grupo_rota_2026-07-31.parquet (user_id, grupo_mapa), saidas/features_mapas.json
e as montagens de exemplo em saidas/figuras/mapas_grupos.png.
Uso, da raiz (depois de src/features_mapas.py):  .venv\\Scripts\\python.exe src\\features_mapas_saida.py
"""
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, roc_auc_score, silhouette_score
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings('ignore')
RAIZ = Path(__file__).resolve().parents[1]
PROC = RAIZ / 'dados' / 'processados'
sys.path.insert(0, str(RAIZ / 'src'))
T = pd.Timestamp('2026-07-31 23:59:59')
VARS = ['rota_px', 'pct_parque', 'pct_orla', 'pct_avenida', 'alcance', 'concentracao', 'intensidade', 'n_trechos', 'cobertura']
FORMA = ['pct_parque', 'pct_orla', 'pct_avenida', 'volume_log', 'concentracao', 'intensidade', 'trechos', 'cobertura']
ORDEM = ['Explorador', 'Rua curta', 'Parque', 'Orla', 'Avenida', 'Sem mapa']
DESC = {'Explorador': 'muita rota, em 2 ou mais trechos, misturando rua e parque',
        'Rua curta': 'uma rota só, curta, na rua, quase sem parque',
        'Parque': 'voltas em torno do lago, quase tudo no parque',
        'Orla': 'rota colada à água ou na faixa de areia',
        'Avenida': 'rota curta seguindo as avenidas',
        'Sem mapa': 'não correu ao ar livre com GPS nos 90 dias'}


def base():
    b = pd.read_parquet(PROC / 'base_corte_2026-07-31.parquet')
    ev = pd.read_parquet(PROC / 'eventos_assinatura.parquet')
    des = ev[(ev.fase == 'pago') & ev.evento.isin(['renovacao_automatica_desligada', 'cancelamento_web'])].groupby('user_id').data_hora.min()
    b['desligou_60d'] = b.user_id.isin(des[(des > T) & (des <= T + pd.Timedelta(days=60))].index)
    b = b[~b.saida_anunciada].copy()
    f = pd.read_parquet(PROC / 'features_mapas.parquet')
    f = f[f.data == '2026-07-31'].set_index('user_id')
    for v in VARS:
        b[v] = b.user_id.map(f[v])
    b['tem_mapa'] = b.user_id.isin(f.index) & (b.rota_px.fillna(0) > 0)
    return b


def medidas_forma(q):
    return pd.DataFrame({'pct_parque': q.pct_parque, 'pct_orla': q.pct_orla, 'pct_avenida': q.pct_avenida, 'volume_log': np.log1p(q.rota_px),
                         'concentracao': q.concentracao, 'intensidade': q.intensidade, 'trechos': q.n_trechos.clip(upper=8),
                         'cobertura': q.cobertura}, index=q.index).fillna(0)


def nomear(perf):
    nomes, resto = {}, perf.copy()
    for nome, col in [('Parque', 'pct_parque'), ('Orla', 'pct_orla'), ('Avenida', 'pct_avenida'), ('Explorador', 'volume_log')]:
        g = resto[col].idxmax(); nomes[g] = nome; resto = resto.drop(index=g)
    nomes[resto.index[0]] = 'Rua curta'
    return nomes


def taxa(g):
    p, n = float(g.mean()), len(g)
    return {'n': int(n), 'saida': round(p, 4), 'ic95': round(1.96 * np.sqrt(p * (1 - p) / n), 4) if n else None}


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    import campanha as cp
    b = base()
    b['persona'] = b.user_id.map(cp.regua_31_07()).map(cp.PERSONA)
    q = b[b.tem_mapa].copy()
    F = medidas_forma(q)
    Z = StandardScaler().fit_transform(F)
    km = KMeans(5, n_init=20, random_state=0).fit(Z)
    outro = KMeans(5, n_init=20, random_state=7).fit_predict(Z)
    idx = np.random.RandomState(0).choice(len(Z), 5000, replace=False)
    nomes = nomear(F.assign(g=km.labels_).groupby('g').median())
    q['grupo_mapa'] = pd.Series(km.labels_, index=q.index).map(nomes)
    b['grupo_mapa'] = b.user_id.map(q.set_index('user_id').grupo_mapa).fillna('Sem mapa')
    b[['user_id', 'grupo_mapa']].to_parquet(PROC / 'grupo_rota_2026-07-31.parquet', index=False)

    out = {'n': int(len(b)), 'taxa_base': round(float(b.desligou_60d.mean()), 4), 'corte': '31/07/2026', 'rotulo': 'D-053 (desligou em 60 dias)',
           'qualidade': {'silhueta': round(float(silhouette_score(Z[idx], km.labels_[idx])), 3), 'estabilidade_ari': round(float(adjusted_rand_score(km.labels_, outro)), 3)},
           'grupos': [], 'por_plano': {}, 'por_persona': {}, 'parque_faixas': [], 'auc_variaveis': {}}
    for g in ORDEM:
        s = b[b.grupo_mapa == g]
        d = {'grupo': g, 'descricao': DESC[g], **taxa(s.desligou_60d), 'pct_base': round(len(s) / len(b), 4), 'mensal': round(float((s.plano == 'mensal').mean()), 3)}
        if g != 'Sem mapa':
            d['mediana'] = {v: round(float(s[v].median()), 3) for v in VARS}
        out['grupos'].append(d)
        out['por_plano'][g] = {p: taxa(s[s.plano == p].desligou_60d) for p in ['mensal', 'anual']}
        out['por_persona'][g] = {p: taxa(s[s.persona == p].desligou_60d) for p in ['O novato', 'O atleta', 'O corredor de rua', 'Quem treina em casa']}
    for lo, hi, rot in [(-.01, .1, 'até 10%'), (.1, .3, '10% a 30%'), (.3, .5, '30% a 50%'), (.5, .7, '50% a 70%'), (.7, .9, '70% a 90%'), (.9, 1.0, '90% a 100%')]:
        s = q[(q.pct_parque > lo) & (q.pct_parque <= hi)]
        out['parque_faixas'].append({'faixa': rot, **taxa(s.desligou_60d)})
    y = q.desligou_60d.astype(int)
    for v in VARS:
        s = q[v].astype(float); a = roc_auc_score(y, s.fillna(s.median()))
        out['auc_variaveis'][v] = round(float(max(a, 1 - a)), 3)

    # quanto o mapa acrescenta a um modelo de árvores (mesmas dobras, com e sem mapa)
    try:
        import lightgbm as lgb
        basec = [c for c in ['tempo_casa_meses', 'dias_ate_renovacao', 'treinos_4s', 'variacao_treinos_4s', 'dias_desde_ultimo_treino', 'semanas_ativas_8s',
                             'pct_video_90d', 'sessoes_mes', 'seguidores', 'posts_90d', 'chamados_90d'] if c in b]
        X0 = b[basec].astype(float).assign(mensal=(b.plano == 'mensal').astype(int))
        X1 = X0.assign(sem_mapa=(~b.tem_mapa).astype(int)).join(b[VARS].astype(float)).join(pd.get_dummies(b.grupo_mapa, prefix='mapa').astype(int))
        yy = b.desligou_60d.astype(int).values
        P = dict(n_estimators=300, learning_rate=0.03, num_leaves=15, min_child_samples=80, subsample=.8, subsample_freq=1, colsample_bytree=.8, verbose=-1)
        a0, a1 = [], []
        for rep in range(4):
            for tr, te in StratifiedKFold(5, shuffle=True, random_state=rep).split(X0, yy):
                a0.append(roc_auc_score(yy[te], lgb.LGBMClassifier(**P, random_state=rep).fit(X0.iloc[tr], yy[tr]).predict_proba(X0.iloc[te])[:, 1]))
                a1.append(roc_auc_score(yy[te], lgb.LGBMClassifier(**P, random_state=rep).fit(X1.iloc[tr], yy[tr]).predict_proba(X1.iloc[te])[:, 1]))
        d = np.array(a1) - np.array(a0)
        out['ganho_modelo'] = {'auc_sem_mapa': round(float(np.mean(a0)), 3), 'auc_com_mapa': round(float(np.mean(a1)), 3), 'ganho': round(float(d.mean()), 4),
                               'ic95': [round(float(d.mean() - 1.96 * d.std() / np.sqrt(len(d))), 4), round(float(d.mean() + 1.96 * d.std() / np.sqrt(len(d))), 4)],
                               'positivo_em': f'{int((d > 0).sum())} de {len(d)}'}
    except ImportError:
        out['ganho_modelo'] = None
    (RAIZ / 'saidas' / 'features_mapas.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')

    # montagem: 8 mapas típicos (perto do centro) de cada grupo
    W = 112; grupos = ORDEM[:-1]
    img = Image.new('RGB', (W * 8, (W + 18) * len(grupos)), 'white'); dr = ImageDraw.Draw(img)
    dist = np.linalg.norm(Z - km.cluster_centers_[km.labels_], axis=1)
    inv = {v: k for k, v in nomes.items()}
    for i, g in enumerate(grupos):
        sel = np.where(km.labels_ == inv[g])[0]; sel = sel[np.argsort(dist[sel])][:120]
        for j, u in enumerate(q.user_id.values[np.random.RandomState(i).choice(sel, 8, replace=False)]):
            img.paste(Image.open(RAIZ / 'dados' / 'brutos' / 'heatmap' / '2026-07-31' / f'{u}.png').convert('RGB').resize((W, W)), (j * W, i * (W + 18) + 18))
        gg = next(x for x in out['grupos'] if x['grupo'] == g)
        dr.text((4, i * (W + 18) + 3), f"{g} - {gg['pct_base'] * 100:.0f}% da base - saida {gg['saida'] * 100:.1f}%".replace('.', ','), fill='black')  # fonte padrão do PIL não tem acento
    (RAIZ / 'saidas' / 'figuras').mkdir(parents=True, exist_ok=True)
    img.save(RAIZ / 'saidas' / 'figuras' / 'mapas_grupos.png')

    print(json.dumps({k: out[k] for k in ['n', 'taxa_base', 'qualidade', 'ganho_modelo']}, ensure_ascii=False))
    for g in out['grupos']:
        print(f"{g['grupo']:11s} n={g['n']:5d}  saída {g['saida']:.1%} ±{g['ic95']:.1%}  " + ' · '.join(f"{p}: {v['saida']:.1%} ({v['n']})" for p, v in out['por_persona'][g['grupo']].items()))
    print(out['parque_faixas'])


if __name__ == '__main__':
    main()
