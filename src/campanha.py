"""Efeito da campanha sorteada de 10/08/2026 (campanha_ago26), regra da D-038.

Todos os 14.120 sorteados, como foram sorteados (intenção de tratar). Cada mensagem (desafio, cupom,
conteúdo) é comparada com o controle, que não recebeu nada. Janela de 10/08 a 30/09 (51 dias).
Duas medidas de resultado (D-038):
  saiu      = assinatura expirada no período;
  anunciou  = renovação desligada ou cancelamento pelo site no período, sem religar até 30/09
              (medida só em quem ainda não tinha anunciado a saída antes do envio).
Resultados no total, por plano (mensal e anual, no dia do envio) e por persona. A persona usa a régua
da segmentação (D-054) aplicada ao que se sabia em 31/07, antes do envio, para não usar nada que a
própria campanha possa ter mudado.

Grava saidas/campanha_ago26.json e saidas/campanha_ago26.md. Uso, da raiz:
    .venv\\Scripts\\python.exe src\\campanha.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
PROC = RAIZ / 'dados' / 'processados'
sys.path.insert(0, str(RAIZ / 'src'))
from clusters import Regua, bruto_30, nomear  # noqa: E402
from clusters_cenarios import montar_base  # noqa: E402

ENVIO = pd.Timestamp('2026-08-10 10:00:00')
FIM = pd.Timestamp('2026-09-30 23:59:59')
MSGS = ['desafio', 'cupom', 'conteudo']
NOME = {'desafio': 'Desafio', 'cupom': 'Cupom', 'conteudo': 'Conteúdo', 'controle': 'Controle'}
PERSONA = {'Novatos': 'O novato', 'Intensos': 'O atleta', 'Longões': 'O atleta',
           'Rua no ritmo leve': 'O corredor de rua', 'Treino em casa': 'Quem treina em casa'}


def diff_ic(p1, n1, p0, n0):
    """Diferença de proporções (grupo − controle), IC de 95% e p-valor bilateral (aproximação normal)."""
    d = p1 - p0
    se = np.sqrt(p1 * (1 - p1) / n1 + p0 * (1 - p0) / n0)
    pp = (p1 * n1 + p0 * n0) / (n1 + n0)
    se0 = np.sqrt(pp * (1 - pp) * (1 / n1 + 1 / n0))
    z = d / se0 if se0 > 0 else 0.0
    from math import erf, sqrt
    p = 2 * (1 - 0.5 * (1 + erf(abs(z) / sqrt(2))))
    return d, d - 1.96 * se, d + 1.96 * se, p


def regua_31_07():
    """Grupo de segmentação de cada assinante com o que se sabia em 31/07 (antes do envio)."""
    b = montar_base()
    regua = Regua().fit(bruto_30(b))
    g = b.assign(g=regua.km.labels_)
    prof = g.groupby('g')[['tempo_casa_meses', 'treinos_semana', 'min_por_treino']].median()
    prof['pct_ar_livre'] = g.groupby('g').pct_ar_livre_2026.median()
    nomes = nomear(prof)
    T = pd.Timestamp('2026-07-31 23:59:59')
    b7 = pd.read_parquet(PROC / 'base_corte_2026-07-31.parquet')
    pu = pd.read_parquet(PROC / 'painel_uso_assinantes.parquet')
    gg = pu[pu.mes.isin(['2026-05', '2026-06', '2026-07'])].groupby('user_id')
    tre, minu = b7.user_id.map(gg.atividades.sum()).fillna(0), b7.user_id.map(gg.minutos.sum()).fillna(0)
    at = pd.read_parquet(PROC / 'atividades.parquet', columns=['user_id', 'inicio', 'modalidade'])
    at = at[(at.inicio >= '2026-01-01') & (at.inicio <= T)]
    tot, ar = at.groupby('user_id').size(), at[at.modalidade == 'ar_livre'].groupby('user_id').size()
    raw = pd.DataFrame({'tempo_casa_meses': b7.tempo_casa_meses, 'treinos_semana': tre / 13, 'min_por_treino': minu / tre.replace(0, np.nan),
                        'pct_ar_livre': b7.user_id.map(ar).fillna(0) / b7.user_id.map(tot), 'seguidores': b7.seguidores}, index=b7.index)
    return pd.Series(pd.Series(regua.prever(raw), index=b7.index).map(nomes).values, index=b7.user_id)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    c = pd.read_parquet(PROC / 'campanha_ago26.parquet')
    ev = pd.read_parquet(PROC / 'eventos_assinatura.parquet')
    pago = ev[ev.fase == 'pago'] if 'fase' in ev else ev

    antes = ev[ev.data_hora < ENVIO]
    c['plano'] = c.user_id.map(antes.dropna(subset=['plano']).groupby('user_id').plano.last())
    c['plano'] = c.plano.fillna(c.user_id.map(ev.dropna(subset=['plano']).groupby('user_id').plano.first()))
    ult = antes[antes.evento.isin(['renovacao_automatica_desligada', 'cancelamento_web', 'renovacao_automatica_religada', 'assinatura_iniciada', 'renovacao'])].groupby('user_id').evento.last()
    c['ja_anunciado'] = c.user_id.map(ult).isin(['renovacao_automatica_desligada', 'cancelamento_web'])

    jan = ev[(ev.data_hora >= ENVIO) & (ev.data_hora <= FIM)]
    c['saiu'] = c.user_id.isin(jan[jan.evento == 'assinatura_expirada'].user_id)
    des = pago[(pago.data_hora >= ENVIO) & (pago.data_hora <= FIM) & pago.evento.isin(['renovacao_automatica_desligada', 'cancelamento_web'])].groupby('user_id').data_hora.min()
    rel = jan[jan.evento == 'renovacao_automatica_religada'].groupby('user_id').data_hora.max()
    religou = rel.reindex(des.index).notna() & (rel.reindex(des.index) > des)
    c['anunciou'] = c.user_id.isin(des[~religou].index) & ~c.ja_anunciado
    c['nome_grupo'] = c.user_id.map(regua_31_07())
    c['persona'] = c.nome_grupo.map(PERSONA)

    def tabela(df, medida, base_mask=None):
        d = df if base_mask is None else df[base_mask(df)]
        ctl = d[d.grupo == 'controle'][medida]
        linhas = [{'grupo': 'controle', 'n': int(len(ctl)), 'taxa': round(float(ctl.mean()), 4)}]
        for m in MSGS:
            x = d[d.grupo == m][medida]
            dd, lo, hi, p = diff_ic(float(x.mean()), len(x), float(ctl.mean()), len(ctl))
            linhas.append({'grupo': m, 'n': int(len(x)), 'taxa': round(float(x.mean()), 4), 'efeito_pp': round(dd * 100, 2),
                           'ic95_pp': [round(lo * 100, 2), round(hi * 100, 2)], 'p': round(p, 4)})
        return linhas

    livre = lambda d: ~d.ja_anunciado
    out = {'n': int(len(c)), 'janela': '10/08 a 30/09/2026 (51 dias)', 'regra': 'D-038, intenção de tratar',
           'balanco': c.groupby('grupo').agg(n=('user_id', 'size'), pct_mensal=('plano', lambda s: round(float((s == 'mensal').mean()), 3)),
                                             pct_ja_anunciado=('ja_anunciado', lambda s: round(float(s.mean()), 3))).reset_index().to_dict('records'),
           'atencao': c[c.grupo != 'controle'].groupby('grupo').agg(abriu_push=('abriu_push', 'mean'), abriu_email=('abriu_email', 'mean'), clicou=('clicou', 'mean')).round(3).reset_index().to_dict('records'),
           'total': {'saiu': tabela(c, 'saiu'), 'anunciou': tabela(c, 'anunciou', livre)},
           'plano': {p: {'saiu': tabela(c[c.plano == p], 'saiu'), 'anunciou': tabela(c[c.plano == p], 'anunciou', livre)} for p in ['mensal', 'anual']},
           'persona': {}, 'cupom_oferta': {}}
    for per in ['O novato', 'O atleta', 'O corredor de rua', 'Quem treina em casa']:
        d = c[c.persona == per]
        out['persona'][per] = {'n': int(len(d)), 'saiu': tabela(d, 'saiu'), 'anunciou': tabela(d, 'anunciou', livre)}
    out['sem_persona'] = int(c.persona.isna().sum())
    # conferência D-036: sem os 48 que estavam em teste no envio
    out['conferencia_sem_teste'] = {'saiu': tabela(c[~c.em_teste_no_envio], 'saiu'), 'anunciou': tabela(c[~c.em_teste_no_envio], 'anunciou', livre)}
    (RAIZ / 'saidas' / 'campanha_ago26.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')

    def show(titulo, t):
        print(f'\n{titulo}')
        for r in t:
            extra = f"  efeito {r['efeito_pp']:+.2f} pp  IC [{r['ic95_pp'][0]:+.2f}; {r['ic95_pp'][1]:+.2f}]  p={r['p']:.3f}" if 'efeito_pp' in r else ''
            print(f"  {r['grupo']:9s} n={r['n']:5d}  taxa {r['taxa']:.2%}{extra}")
    print('balanço', out['balanco']); print('atenção', out['atencao']); print('sem persona', out['sem_persona'])
    show('TOTAL · saiu', out['total']['saiu']); show('TOTAL · anunciou', out['total']['anunciou'])
    for p in ['mensal', 'anual']:
        show(f'{p} · saiu', out['plano'][p]['saiu']); show(f'{p} · anunciou', out['plano'][p]['anunciou'])
    for per, v in out['persona'].items():
        show(f'{per} (n={v["n"]}) · saiu', v['saiu']); show(f'{per} · anunciou', v['anunciou'])


if __name__ == '__main__':
    main()
