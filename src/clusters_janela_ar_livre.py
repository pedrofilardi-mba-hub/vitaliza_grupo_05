"""Respaldo da D-071: por que o % ao ar livre da segmentação fica em jan-set e não em jul-set.

Compara duas janelas para o % ao ar livre, com os Parados já separados (D-070) e o resto igual ao src/clusters.py:
  A (escolhida): jan-set em 30/09 (jan-mai em 31/05)
  B (testada):   jul-set em 30/09 (mar-mai em 31/05), a mesma janela dos treinos por semana
Mostra a qualidade, quem muda de grupo, a saída histórica e quantas pessoas têm poucos treinos em cada janela.
Não grava nada: só imprime. Leva cerca de 1 minuto.

Uso, da raiz do projeto:
    Windows:      .venv\\Scripts\\python.exe src\\clusters_janela_ar_livre.py
    Mac ou Linux: .venv/bin/python src/clusters_janela_ar_livre.py
"""
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score

warnings.filterwarnings('ignore')
sys.path.insert(0, str(Path(__file__).resolve().parent))
import clusters as cl  # noqa: E402
from clusters_cenarios import montar_base  # noqa: E402

pd.set_option('display.width', 220)
at_all = pd.read_parquet(cl.PROC / 'atividades.parquet', columns=['user_id', 'inicio', 'modalidade'])


def pct_ar(ids, ini, fim):
    a = at_all[(at_all.inicio >= ini) & (at_all.inicio <= fim)]
    tot, ar = a.groupby('user_id').size(), a[a.modalidade == 'ar_livre'].groupby('user_id').size()
    return ids.map(ar).fillna(0) / ids.map(tot)


b = montar_base()
rawA = cl.bruto_30(b)
rawB = rawA.copy()
rawB['pct_ar_livre'] = pct_ar(b.user_id, '2026-07-01', '2026-09-30 23:59:59').values
ativo = ~cl.eh_parado(rawA)
print(f'Quem treinou (K-means): {ativo.sum():,}')
print(f'Buracos no % ao ar livre entre quem treinou: A (jan-set) {rawA[ativo].pct_ar_livre.isna().sum()} | '
      f'B (jul-set) {rawB[ativo].pct_ar_livre.isna().sum()}  (treino no resumo mensal, mas nenhum no detalhe de atividades)')
d = (rawB[ativo].pct_ar_livre - rawA[ativo].pct_ar_livre).abs()
print(f'Diferença entre as janelas, por pessoa: mediana {100 * d.median():.1f} pp | mudou mais de 20 pp: {(d > .2).sum():,} ({(d > .2).mean():.1%})')
print(f'Correlação entre as duas medidas: {rawA[ativo].pct_ar_livre.corr(rawB[ativo].pct_ar_livre):.3f}')

# o argumento principal: um percentual sobre poucos treinos oscila (com 1 treino, só pode dar 0% ou 100%)
n_jul = b.user_id.map(at_all[(at_all.inicio >= '2026-07-01') & (at_all.inicio <= '2026-09-30 23:59:59')].groupby('user_id').size()).fillna(0)
n_jan = b.user_id.map(at_all[(at_all.inicio >= '2026-01-01') & (at_all.inicio <= '2026-09-30 23:59:59')].groupby('user_id').size()).fillna(0)
print('\nTREINOS NO DETALHE DE ATIVIDADES, entre quem treinou (base do percentual):')
print(f'  mediana por pessoa: jul-set {n_jul[ativo].median():.0f} | jan-set {n_jan[ativo].median():.0f}')
for lim in [1, 3, 5]:
    print(f'  com até {lim} treino(s): jul-set {(ativo & (n_jul <= lim)).sum():,} pessoas | jan-set {(ativo & (n_jan <= lim)).sum():,}')


def rodar(raw):
    r = cl.Regua().fit(raw[ativo])
    z, lab = r.z(raw[ativo]), r.km.labels_
    ba = b[ativo].assign(g=lab, pct=raw[ativo].pct_ar_livre.values)
    prof = ba.groupby('g')[['tempo_casa_meses', 'treinos_semana', 'min_por_treino']].median()
    prof['pct_ar_livre'] = ba.groupby('g').pct.median()
    nomes = cl.nomear(prof)
    rng = np.random.RandomState(42)
    am = rng.choice(len(ba), 8000, replace=False)
    met = rng.choice(len(ba), len(ba) // 2, replace=False)
    q = {'silhueta': silhouette_score(z[am], lab[am]),
         'ari_semente': adjusted_rand_score(lab, KMeans(5, n_init=10, random_state=1).fit_predict(z)),
         'ari_metade': adjusted_rand_score(lab, KMeans(5, n_init=10, random_state=0).fit(z[met]).predict(z))}
    g = pd.Series(cl.PARADOS, index=b.index)
    g[ativo] = pd.Series(lab, index=b.index[ativo]).map(nomes)
    return r, nomes, g, q, prof


rA, nA, gA, qA, pA = rodar(rawA)
rB, nB, gB, qB, pB = rodar(rawB)
for nome, q in [('A (jan-set)', qA), ('B (jul-set)', qB)]:
    print(f'QUALIDADE {nome}: silhueta {q["silhueta"]:.3f} | estabilidade {q["ari_semente"]:.3f} / {q["ari_metade"]:.3f}')
print('\nCENTROS (medianas por grupo), B:')
print(pB.rename(index=nB).round(2).to_string())

b['gA'], b['gB'] = gA, gB
ordem = cl.ORDEM
print('\nA (linhas) x B (colunas):')
print(pd.crosstab(b.gA, b.gB).reindex(index=ordem, columns=ordem, fill_value=0).to_string())
mud = b.gA != b.gB
print(f'Mudaram de grupo: {mud.sum():,} ({mud.mean():.1%} da base)')


def perfil(s, pct):
    return pd.Series({'n': len(s), '% base': 100 * len(s) / len(b), 'treinos/sem': s.treinos_semana.median(),
                      'min/treino': s.min_por_treino.median(), '% ar livre (jul-set)': 100 * pct[s.index].median(),
                      '% ar livre (jan-set)': 100 * s.pct_ar_livre_2026.median(), 'meses casa': s.tempo_casa_meses.median(),
                      '% mensal': 100 * (s.plano == 'mensal').mean()})


print('\nPERFIL B (jul-set):')
print(pd.DataFrame({g: perfil(b[b.gB == g], rawB.pct_ar_livre) for g in ordem}).T.round(1).to_string())

# quem mudou: de onde para onde, e como era o % ao ar livre nas duas janelas
m = b[mud & ativo]
if len(m):
    print('\nQUEM MUDOU (entre quem treinou), medianas:')
    t = m.assign(arA=100 * rawA.pct_ar_livre[m.index], arB=100 * rawB.pct_ar_livre[m.index]) \
         .groupby(['gA', 'gB']).agg(n=('user_id', 'size'), ar_jan_set=('arA', 'median'), ar_jul_set=('arB', 'median'),
                                    treinos_sem=('treinos_semana', 'median'))
    print(t.sort_values('n', ascending=False).round(1).to_string())

# saída histórica: régua aplicada a 31/05 com a janela correspondente (A: jan-mai; B: mar-mai)
b5, raw5A = cl.base_31_05()
raw5B = raw5A.copy()
raw5B['pct_ar_livre'] = pct_ar(b5.user_id, '2026-03-01', '2026-05-31 23:59:59').values
p5 = cl.eh_parado(raw5A)
print(f'\nSAÍDA EM 60 DIAS (31/05, sem quem já tinha anunciado; base {b5[~b5.saida_anunciada].desligou_60d.mean():.1%}):')
for nome, r, nomes, raw5 in [('A (jan-mai)', rA, nA, raw5A), ('B (mar-mai)', rB, nB, raw5B)]:
    g5 = np.full(len(b5), 5)
    g5[~p5] = r.prever(raw5[~p5])
    nn = {**nomes, 5: cl.PARADOS}
    h = b5.assign(g=pd.Series(g5, index=b5.index).map(nn))
    h = h[~h.saida_anunciada]
    t = h.groupby('g').desligou_60d.agg(['size', 'mean']).reindex(ordem)
    print(f'  {nome}: ' + ' | '.join(f'{g} {x["mean"]:.1%} (n={int(x["size"])})' for g, x in t.iterrows()))
    print(f'     buracos no % ao ar livre em 31/05 entre quem treinou: {raw5[~p5].pct_ar_livre.isna().sum()}')
