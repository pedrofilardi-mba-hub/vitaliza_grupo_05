"""Modelo de churn (objetivo 4; decisão D-059).

Pergunta: quem vai desligar a renovação ou cancelar pelo site nos próximos 60 dias (rótulo da D-053)?
Quem já anunciou a saída fica fora (D-052).

1. Validação no tempo: treina na foto de 31/05/2026 (saída até 30/07) e testa na de 31/07/2026 (saída até 29/09),
   um período que o modelo não viu. Compara regressão logística, Random Forest e XGBoost com um "chute esperto"
   (ordenar por dias sem treinar).
2. Regra de escolha: quantos desligamentos o modelo pega nos 10% de maior risco (≈ o tamanho do WhatsApp,
   1.500 por mês), com AUC e PR-AUC ao lado. O teste também é medido só no grupo controle da campanha de 10/08,
   que não recebeu mensagem.
3. Modelo final: o vencedor é treinado de novo na foto de 31/07 com as medidas do mapa (D-058), que não existem
   para 31/05, e pontua os assinantes de 30/09. O ganho do mapa é conferido por validação cruzada em 31/07.

Idade e sexo não entram (LGPD: não são variáveis de decisão).
Grava saidas/modelo_churn.json e dados/processados/score_2026-09-30.parquet (user_id, score, posicao, top10).
Uso, da raiz:  .venv\\Scripts\\python.exe src\\modelo_churn.py
"""
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, confusion_matrix, roc_auc_score
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

warnings.filterwarnings('ignore')
RAIZ = Path(__file__).resolve().parents[1]
PROC = RAIZ / 'dados' / 'processados'
FORA = ['user_id', 'inicio', 'saida_anunciada', 'saiu_60d', 'idade', 'sexo', 'churn']
CATEG = ['plano', 'canal_cobranca', 'canal_aquisicao', 'sistema', 'relogio_conectado', 'versao_app', 'nivel']
MAPA = ['rota_px', 'pct_parque', 'pct_orla', 'pct_avenida', 'alcance', 'concentracao', 'intensidade', 'n_trechos', 'cobertura']
TOP = 0.10


def desligamentos():
    ev = pd.read_parquet(PROC / 'eventos_assinatura.parquet')
    return ev[(ev.fase == 'pago') & ev.evento.isin(['renovacao_automatica_desligada', 'cancelamento_web'])].groupby('user_id').data_hora.min()


def base(data, des=None):
    b = pd.read_parquet(PROC / f'base_corte_{data}.parquet')
    if des is not None:
        T = pd.Timestamp(data + ' 23:59:59')
        b['churn'] = b.user_id.isin(des[(des > T) & (des <= T + pd.Timedelta(days=60))].index).astype(int)
    return b[~b.saida_anunciada].reset_index(drop=True)


def com_mapa(b, data):
    f = pd.read_parquet(PROC / 'features_mapas.parquet')
    f = f[f.data == data].set_index('user_id')
    b = b.copy()
    for v in MAPA:
        b[v] = b.user_id.map(f[v]).astype(float)
    b['sem_mapa'] = (b.rota_px.fillna(0) <= 0).astype(int)
    return b


def matriz(*bases):
    """Mesmas colunas para todas as bases (categorias viram colunas 0/1)."""
    tudo = pd.concat(bases, keys=range(len(bases)))
    X = pd.get_dummies(tudo.drop(columns=[c for c in FORA if c in tudo]), columns=CATEG, dummy_na=True).astype(float)
    return [X.xs(i) for i in range(len(bases))]


def modelos():
    return {
        'Regressão logística': make_pipeline(SimpleImputer(strategy='median'), StandardScaler(), LogisticRegression(max_iter=2000, C=0.1)),
        'Random Forest': make_pipeline(SimpleImputer(strategy='median'),
                                       RandomForestClassifier(n_estimators=500, min_samples_leaf=20, max_features='sqrt', n_jobs=-1, random_state=0)),
        'XGBoost': XGBClassifier(n_estimators=300, max_depth=4, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8,
                                 min_child_weight=5, eval_metric='logloss', n_jobs=-1, random_state=0),
    }


def medir(y, s, top=TOP):
    y, s = np.asarray(y), np.asarray(s)
    k = int(round(len(s) * top)); idx = np.argsort(-s, kind='stable')[:k]
    pegos, total, taxa = int(y[idx].sum()), int(y.sum()), float(y.mean())
    pred = np.zeros(len(s), int); pred[idx] = 1
    tn, fp, fn, tp = confusion_matrix(y, pred).ravel()
    return {'n': int(len(y)), 'saidas': total, 'taxa': round(taxa, 4), 'auc': round(float(roc_auc_score(y, s)), 3),
            'pr_auc': round(float(average_precision_score(y, s)), 3),
            'top10': {'contatos': k, 'pegos': pegos, 'precisao': round(pegos / k, 4), 'recall': round(pegos / total, 4),
                      'lift': round(pegos / k / taxa, 2)},
            'matriz': {'vp': int(tp), 'fp': int(fp), 'fn': int(fn), 'vn': int(tn)}}


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    des = desligamentos()
    tr, te = base('2026-05-31', des), base('2026-07-31', des)
    Xtr, Xte = matriz(tr, te)
    camp = pd.read_parquet(PROC / 'campanha_ago26.parquet').set_index('user_id').grupo
    controle = te.user_id.map(camp).eq('controle').values

    out = {'treino': {'foto': '31/05/2026', 'n': len(tr), 'taxa': round(float(tr.churn.mean()), 4)},
           'teste': {'foto': '31/07/2026', 'n': len(te), 'taxa': round(float(te.churn.mean()), 4), 'n_controle': int(controle.sum())},
           'variaveis': list(Xtr.columns), 'modelos': {}}
    chute = te.dias_desde_ultimo_treino.fillna(999).values
    out['modelos']['Chute esperto (dias sem treinar)'] = {'teste': medir(te.churn, chute), 'controle': medir(te.churn[controle], chute[controle])}
    notas = {}
    for nome, m in modelos().items():
        m.fit(Xtr, tr.churn)
        s = m.predict_proba(Xte)[:, 1]; notas[nome] = s
        out['modelos'][nome] = {'teste': medir(te.churn, s), 'controle': medir(te.churn[controle], s[controle]),
                                'auc_treino': round(float(roc_auc_score(tr.churn, m.predict_proba(Xtr)[:, 1])), 3)}
    # o vencedor é escolhido no grupo controle: no resto do teste, a campanha de 10/08 mudou quem saiu
    vencedor = max(notas, key=lambda n: (out['modelos'][n]['controle']['top10']['pegos'], out['modelos'][n]['controle']['auc']))
    t = te.assign(grupo=te.user_id.map(camp).fillna('fora'),
                  inativo=pd.cut(te.dias_desde_ultimo_treino.fillna(999), [-1, 7, 30, 10000], labels=['até 7 dias', '8 a 30 dias', 'mais de 30 dias']))
    t = t[t.grupo != 'fora'].assign(recebeu=lambda x: np.where(x.grupo == 'controle', 'controle', 'recebeu mensagem'))
    out['campanha_x_inatividade'] = {f'{a} · {b}': {'n': int(len(g)), 'saida': round(float(g.churn.mean()), 4)}
                                     for (a, b), g in t.groupby(['inativo', 'recebeu'], observed=True)}
    out['vencedor'] = vencedor

    # o que mais pesa no vencedor (importância global)
    m = modelos()[vencedor].fit(Xtr, tr.churn)
    est = m[-1] if hasattr(m, 'steps') else m
    if hasattr(est, 'feature_importances_'):
        imp = pd.Series(est.feature_importances_, index=Xtr.columns)
    else:
        imp = pd.Series(np.abs(est.coef_[0]), index=Xtr.columns)
    out['importancia'] = (imp / imp.sum()).sort_values(ascending=False).head(12).round(3).to_dict()

    # modelo final: vencedor + mapa, treinado em 31/07 (o mapa não existe em 31/05); ganho do mapa por validação cruzada
    te_m, novo = com_mapa(te, '2026-07-31'), com_mapa(base('2026-09-30'), '2026-09-30')
    X0, Xn = matriz(te_m.drop(columns=MAPA + ['sem_mapa']), novo.drop(columns=MAPA + ['sem_mapa']))
    X1, Xn1 = matriz(te_m, novo)
    y = te_m.churn.values; a0, a1, p0, p1 = [], [], [], []
    for rep in range(2):
        for i, j in StratifiedKFold(5, shuffle=True, random_state=rep).split(X1, y):
            s0 = modelos()[vencedor].fit(X0.iloc[i], y[i]).predict_proba(X0.iloc[j])[:, 1]
            s1 = modelos()[vencedor].fit(X1.iloc[i], y[i]).predict_proba(X1.iloc[j])[:, 1]
            a0.append(roc_auc_score(y[j], s0)); a1.append(roc_auc_score(y[j], s1))
            p0.append(medir(y[j], s0)['top10']['pegos']); p1.append(medir(y[j], s1)['top10']['pegos'])
    d = np.array(a1) - np.array(a0)
    out['mapa_31_07'] = {'auc_sem_mapa': round(float(np.mean(a0)), 3), 'auc_com_mapa': round(float(np.mean(a1)), 3),
                         'ganho_auc': round(float(d.mean()), 4), 'positivo_em': f'{int((d > 0).sum())} de {len(d)}',
                         'pegos_top10_por_dobra': [round(float(np.mean(p0)), 1), round(float(np.mean(p1)), 1)]}
    usar_mapa = d.mean() > 0
    Xf, Xs = (X1, Xn1) if usar_mapa else (X0, Xn)
    # a campanha de 10/08 mudou a saída de quem recebeu mensagem: o modelo aprende essa marca e a nota de 30/09
    # é dada como se ninguém tivesse recebido (risco sem contato). Conferido no controle: AUC 0,664 contra 0,629 sem a marca.
    Xf = Xf.assign(recebeu_msg=te.user_id.map(camp).isin(['conteudo', 'cupom', 'desafio']).astype(int).values)
    Xs = Xs.assign(recebeu_msg=0)
    final = modelos()[vencedor].fit(Xf, y)
    s = final.predict_proba(Xs)[:, 1]
    sc = pd.DataFrame({'user_id': novo.user_id, 'score': s.round(4)})
    sc['posicao'] = sc.score.rank(ascending=False, method='first').astype(int)
    sc['top10'] = sc.posicao <= int(round(len(sc) * TOP))
    sc.sort_values('posicao').to_parquet(PROC / 'score_2026-09-30.parquet', index=False)
    out['score_30_09'] = {'n': len(sc), 'com_mapa': bool(usar_mapa), 'top10': int(sc.top10.sum()),
                          'nota_corte_top10': round(float(sc[sc.top10].score.min()), 4),
                          'mensal_no_top10': round(float((novo.plano.values[sc.top10.values] == 'mensal').mean()), 3),
                          'mensal_na_base': round(float((novo.plano == 'mensal').mean()), 3)}

    (RAIZ / 'saidas' / 'modelo_churn.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f"treino {out['treino']}  teste {out['teste']}")
    for nome, r in out['modelos'].items():
        t, c = r['teste'], r['controle']
        print(f"{nome:34s} AUC {t['auc']:.3f} PR {t['pr_auc']:.3f} | top10: {t['top10']['pegos']}/{t['top10']['contatos']} "
              f"prec {t['top10']['precisao']:.1%} recall {t['top10']['recall']:.1%} lift {t['top10']['lift']:.2f} "
              f"| controle AUC {c['auc']:.3f} lift {c['top10']['lift']:.2f} | treino AUC {r.get('auc_treino', '-')}")
    print('vencedor', vencedor, out['modelos'][vencedor]['teste']['matriz'])
    print('importância', out['importancia'])
    print('mapa', out['mapa_31_07']); print('score', out['score_30_09'])


if __name__ == '__main__':
    main()
