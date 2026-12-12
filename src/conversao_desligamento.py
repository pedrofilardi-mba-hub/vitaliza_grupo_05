r"""De quem desliga a renovação, quantos saem de fato quando o período pago acaba? (D-067, proposta)

Unidade: um ciclo pago (início ou renovação) em que houve desligamento da renovação ou cancelamento pelo site.
Só entram ciclos cuja data de renovar passou há pelo menos 30 dias, para o desfecho já ter aparecido.
Desfecho: o primeiro evento seguinte que for expiração (saiu) ou início/renovação (ficou).

Só lê dados/processados/eventos_assinatura.parquet e imprime. Não grava nada.
Uso, da raiz:  .venv\Scripts\python.exe src\conversao_desligamento.py
"""
import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
EVENTOS = RAIZ / 'dados' / 'processados' / 'eventos_assinatura.parquet'
FIM_DA_BASE = pd.Timestamp('2026-09-30 23:59')
FOLGA_DIAS = 30
DIAS_CICLO = {'anual': 365, 'mensal': 30}
INICIO = ['assinatura_iniciada', 'renovacao']
DESLIGAMENTO = ['renovacao_automatica_desligada', 'cancelamento_web']


def ciclos_com_desligamento(eventos):
    casos = []
    for _, g in eventos.groupby('user_id', sort=False):
        ev, quando, plano = g.evento.tolist(), g.data_hora.tolist(), g.plano.tolist()
        ini, visto = None, False
        for i, x in enumerate(ev):
            if x in INICIO:
                ini, visto = i, False
            elif x in DESLIGAMENTO and ini is not None and not visto:
                visto = True  # conta uma vez por ciclo
                depois = next((j for j in range(i + 1, len(ev)) if ev[j] in INICIO + ['assinatura_expirada']), None)
                casos.append({
                    'plano': plano[ini], 'inicio': quando[ini], 'desligou': quando[i],
                    'saiu': depois is not None and ev[depois] == 'assinatura_expirada',
                    'quando_desfecho': None if depois is None else quando[depois],
                    'religou': 'renovacao_automatica_religada' in ev[i + 1:depois],
                })
    return pd.DataFrame(casos)


def pct(serie):
    return f'{100 * serie.mean():.1f}%'.replace('.', ',')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    e = pd.read_parquet(EVENTOS).sort_values(['user_id', 'data_hora'], kind='stable')
    casos = ciclos_com_desligamento(e[e.fase == 'pago'])

    for plano, dias in DIAS_CICLO.items():
        d = casos[casos.plano == plano]
        fim_ciclo = d.inicio + pd.Timedelta(days=dias)
        m = d[fim_ciclo <= FIM_DA_BASE - pd.Timedelta(days=FOLGA_DIAS)].assign(fim_ciclo=fim_ciclo)
        em_60 = m.saiu & ((m.quando_desfecho - m.desligou).dt.days <= 60)
        print(f'\n=== {plano.upper()} ===')
        print(f'ciclos com desligamento: {len(d)} | com a data de renovar já vencida: {len(m)}')
        print(f'saíram de fato: {pct(m.saiu)} | em até 60 dias do desligamento: {pct(em_60)} | religaram: {pct(m.religou)}')
        print(f'mediana de dias entre desligar e a data de renovar: {(m.fim_ciclo - m.desligou).dt.days.median():.0f}')
        if plano == 'anual':
            print('por trimestre da data de renovar:')
            for tri, g in m.groupby(m.fim_ciclo.dt.to_period('Q')):
                print(f'  {tri}: {len(g)} casos, saíram {pct(g.saiu)}')


if __name__ == '__main__':
    main()
