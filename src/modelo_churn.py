r"""Modelo de churn (objetivo 4; decisões D-059 e D-060).

Pergunta: quem vai desligar a renovação ou cancelar pelo site nos próximos 60 dias (rótulo da D-053)?
Quem já anunciou a saída fica fora (D-052).

1. Validação no tempo: treina em 5 fotos da base (31/03, 15/04, 30/04, 15/05 e 31/05/2026; janelas de saída até 30/07)
   e testa na foto de 31/07/2026 (saída até 29/09), um período que o modelo não viu. As fotos extras são montadas
   por src/dimensoes.py (função montar). Compara regressão logística, Random Forest e XGBoost com um "chute"
   (ordenar por dias sem treinar).
2. Teste limpo: só o grupo controle da campanha de 10/08, que não recebeu mensagem.
3. Regra de escolha: quantos desligamentos o modelo pega nos 10% de maior risco (≈ o tamanho do WhatsApp,
   1.500 por mês). Se a diferença para o primeiro cabe no ruído (o intervalo de 95% por reamostragem inclui zero),
   é empate, e desempata o PR-AUC, que também olha o topo da lista.
4. Refino (D-060): compara, no mesmo teste limpo, a versão da D-059 (só a foto de 31/05) com a atual (5 fotos, sem
   as variáveis de momento), com intervalo por reamostragem.
5. Modelo final: o vencedor é treinado nas 5 fotos mais a de 31/07, com a marca "recebeu mensagem", e pontua os
   assinantes de 30/09 como se ninguém tivesse recebido (risco sem contato).

Idade e sexo não entram (LGPD: não são variáveis de decisão).
Grava saidas/modelo_churn.json e dados/processados/score_2026-09-30.parquet (user_id, score, posicao, top10).
Uso, da raiz:  .venv\Scripts\python.exe src\modelo_churn.py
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
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier

warnings.filterwarnings('ignore')
RAIZ = Path(__file__).resolve().parents[1]
PROC = RAIZ / 'dados' / 'processados'
FORA = ['user_id', 'inicio', 'saida_anunciada', 'saiu_60d', 'idade', 'sexo', 'churn']
CATEG = ['plano', 'canal_cobranca', 'canal_aquisicao', 'sistema', 'relogio_conectado', 'versao_app', 'nivel']
TOP = 0.10
# fotos de treino: a cada 15 dias, de 31/03 (os treinos detalhados começam em 01/01/2026 e as variáveis olham 90 dias)
# até 31/05, cuja janela de 60 dias termina em 30/07, antes do teste (D-060)
CORTES_TREINO = ['2026-03-31', '2026-04-15', '2026-04-30', '2026-05-15', '2026-05-31']
# variáveis de momento: explicaram o choque de jun e jul (reajuste) ou mudam com as versões do app, e não se repetem (D-060)
MOMENTO = ['afetado_reajuste', 'versao_app']


def desligamentos():
    ev = pd.read_parquet(PROC / 'eventos_assinatura.parquet')
    return ev[(ev.fase == 'pago') & ev.evento.isin(['renovacao_automatica_desligada', 'cancelamento_web'])].groupby('user_id').data_hora.min()


def base(data, des=None):
    b = pd.read_parquet(PROC / f'base_corte_{data}.parquet')
    if des is not None:
        T = pd.Timestamp(data + ' 23:59:59')
        b['churn'] = b.user_id.isin(des[(des > T) & (des <= T + pd.Timedelta(days=60))].index).astype(int)
    return b[~b.saida_anunciada].reset_index(drop=True)


def matriz(*bases, tirar=MOMENTO):
    """Mesmas colunas para todas as bases (categorias viram colunas 0/1). Por padrão, sem as variáveis de momento (D-060)."""
    tudo = pd.concat(bases, keys=range(len(bases)))
    tudo = tudo.drop(columns=[c for c in list(FORA) + list(tirar) if c in tudo])
    X = pd.get_dummies(tudo, columns=[c for c in CATEG if c in tudo], dummy_na=True).astype(float)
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
    trs = {c: base(c, des) for c in CORTES_TREINO}
    tr, te = pd.concat(trs.values(), ignore_index=True), base('2026-07-31', des)
    Xtr, Xte = matriz(tr, te)
    camp = pd.read_parquet(PROC / 'campanha_ago26.parquet').set_index('user_id').grupo
    controle = te.user_id.map(camp).eq('controle').values
    yc = te.churn.values[controle]

    out = {'treino': {'fotos': CORTES_TREINO, 'linhas': len(tr), 'assinantes': int(tr.user_id.nunique()), 'taxa': round(float(tr.churn.mean()), 4)},
           'teste': {'foto': '31/07/2026', 'n': len(te), 'taxa': round(float(te.churn.mean()), 4), 'n_controle': int(controle.sum())},
           'fora_do_modelo': FORA[:-1] + MOMENTO, 'variaveis': list(Xtr.columns), 'modelos': {}}
    chute = te.dias_desde_ultimo_treino.fillna(999).values
    out['modelos']['Chute esperto (dias sem treinar)'] = {'teste': medir(te.churn, chute), 'controle': medir(yc, chute[controle])}
    notas = {}
    for nome, m in modelos().items():
        m.fit(Xtr, tr.churn)
        s = m.predict_proba(Xte)[:, 1]; notas[nome] = s
        out['modelos'][nome] = {'teste': medir(te.churn, s), 'controle': medir(yc, s[controle]),
                                'auc_treino': round(float(roc_auc_score(tr.churn, m.predict_proba(Xtr)[:, 1])), 3)}
    # o vencedor é escolhido no grupo controle (sem o efeito da campanha de 10/08): captura no topo; diferença dentro
    # do ruído (IC 95% por reamostragem inclui zero) é empate, e desempata o PR-AUC
    rng = np.random.RandomState(1); amostras = [rng.randint(0, len(yc), len(yc)) for _ in range(1000)]
    pegos = lambda yy, ss: medir(yy, ss)['top10']['pegos']  # noqa: E731
    lider = max(notas, key=lambda n: out['modelos'][n]['controle']['top10']['pegos'])
    empatados = []
    for n, s in notas.items():
        d = [pegos(yc[k], notas[lider][controle][k]) - pegos(yc[k], s[controle][k]) for k in amostras]
        out['modelos'][n]['dif_top10_para_o_lider'] = {'media': round(float(np.mean(d)), 1), 'ic95': [float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))]}
        if np.percentile(d, 2.5) <= 0:
            empatados.append(n)
    vencedor = max(empatados, key=lambda n: out['modelos'][n]['controle']['pr_auc'])
    out['vencedor'] = vencedor; out['empate_no_top10'] = empatados

    # refino (D-060) contra a versão da D-059 (só a foto de 31/05, com as variáveis de momento), no mesmo teste limpo
    t05 = trs['2026-05-31']; A, B = matriz(t05, te, tirar=())
    antes = modelos()[vencedor].fit(A, t05.churn).predict_proba(B)[:, 1][controle]
    agora = notas[vencedor][controle]
    rng = np.random.RandomState(0); dif = []
    for _ in range(1000):
        k = rng.randint(0, len(yc), len(yc)); dif.append(roc_auc_score(yc[k], agora[k]) - roc_auc_score(yc[k], antes[k]))
    out['refino'] = {'antes_D059': medir(yc, antes), 'agora_D060': medir(yc, agora), 'ganho_auc': round(float(np.mean(dif)), 3),
                     'ic95': [round(float(np.percentile(dif, 2.5)), 3), round(float(np.percentile(dif, 97.5)), 3)],
                     'melhor_em': round(float(np.mean(np.array(dif) > 0)), 3)}

    t = te.assign(grupo=te.user_id.map(camp).fillna('fora'),
                  inativo=pd.cut(te.dias_desde_ultimo_treino.fillna(999), [-1, 7, 30, 10000], labels=['até 7 dias', '8 a 30 dias', 'mais de 30 dias']))
    t = t[t.grupo != 'fora'].assign(recebeu=lambda x: np.where(x.grupo == 'controle', 'controle', 'recebeu mensagem'))
    out['campanha_x_inatividade'] = {f'{a} · {b}': {'n': int(len(g)), 'saida': round(float(g.churn.mean()), 4)}
                                     for (a, b), g in t.groupby(['inativo', 'recebeu'], observed=True)}

    # o que mais pesa no vencedor (importância global)
    m = modelos()[vencedor].fit(Xtr, tr.churn)
    est = m[-1] if hasattr(m, 'steps') else m
    imp = pd.Series(est.feature_importances_ if hasattr(est, 'feature_importances_') else np.abs(est.coef_[0]), index=Xtr.columns)
    out['importancia'] = {k: round(float(v), 3) for k, v in (imp / imp.sum()).sort_values(ascending=False).head(12).items()}

    # modelo final: as 5 fotos de treino mais a de 31/07, com a marca "recebeu mensagem" (só em 31/07);
    # a nota de 30/09 é dada como se ninguém tivesse recebido (risco sem contato, D-059)
    novo = base('2026-09-30')
    rec = te.user_id.map(camp).isin(['conteudo', 'cupom', 'desafio']).astype(int)
    tudo = pd.concat([tr.assign(recebeu_msg=0), te.assign(recebeu_msg=rec.values)], ignore_index=True)
    Xf, Xs = matriz(tudo, novo.assign(recebeu_msg=0))
    final = modelos()[vencedor].fit(Xf, tudo.churn)
    s = final.predict_proba(Xs)[:, 1]
    sc = pd.DataFrame({'user_id': novo.user_id, 'score': s.round(4)})
    sc['posicao'] = sc.score.rank(ascending=False, method='first').astype(int)
    sc['top10'] = sc.posicao <= int(round(len(sc) * TOP))
    sc.sort_values('posicao').to_parquet(PROC / 'score_2026-09-30.parquet', index=False)
    parado = novo.dias_desde_ultimo_treino.fillna(999).values > 30
    out['score_30_09'] = {'n': len(sc), 'linhas_treino_final': len(tudo), 'top10': int(sc.top10.sum()),
                          'nota_corte_top10': round(float(sc[sc.top10].score.min()), 4),
                          'mensal_no_top10': round(float((novo.plano.values[sc.top10.values] == 'mensal').mean()), 3),
                          'mensal_na_base': round(float((novo.plano == 'mensal').mean()), 3),
                          'parados_30d': int(parado.sum()), 'parados_no_top10': int((parado & sc.top10.values).sum())}

    (RAIZ / 'saidas' / 'modelo_churn.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f"treino {out['treino']}  teste {out['teste']}")
    for nome, r in out['modelos'].items():
        c = r['controle']
        print(f"{nome:34s} controle: AUC {c['auc']:.3f} PR {c['pr_auc']:.3f} top10 {c['top10']['pegos']}/{c['top10']['contatos']} "
              f"prec {c['top10']['precisao']:.1%} recall {c['top10']['recall']:.1%} lift {c['top10']['lift']:.2f} | todos AUC {r['teste']['auc']:.3f} | treino AUC {r.get('auc_treino', '-')}")
    print('empate no top10:', empatados, {n: out['modelos'][n]['dif_top10_para_o_lider'] for n in notas})
    print('vencedor', vencedor, out['modelos'][vencedor]['controle']['matriz'])
    print('refino', {k: (v if not isinstance(v, dict) else {'auc': v['auc'], 'pegos': v['top10']['pegos']}) for k, v in out['refino'].items()})
    print('importância', out['importancia']); print('score', out['score_30_09'])


if __name__ == '__main__':
    main()
