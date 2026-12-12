r"""Régua de contato e ROI (objetivos 6 e 7; decisão D-061).

Junta três coisas:
1. O risco de cada assinante (modelo de churn, D-059 e D-060).
2. O efeito de cada mensagem por segmento, medido no sorteio da campanha de 10/08 (D-056). O risco de 31/07 vem
   do modelo treinado só com fotos até 31/05, ou seja, fora da amostra. O efeito é a diferença de saída (rótulo da
   D-053) entre quem recebeu e o grupo controle, com intervalo de 95%.
3. As premissas da seção 03 do enunciado: preço, taxa de cada canal de cobrança, custo de servir de R$ 4,20 por mês,
   custo de cada canal de contato e de cada oferta, tetos de 1.500 WhatsApps e 300 atendimentos, e orçamento de
   R$ 40 mil por mês.

Segmentos: plano × atividade (parado há mais de 30 dias ou não) × faixa de risco (10% de maior risco, os 20%
seguintes e os 70% restantes da base). A régua é aplicada aos assinantes de 30/09
(dados/processados/score_2026-09-30.parquet).

Valor de um assinante retido (premissas declaradas):
- mensal: (mensalidade líquida do canal − R$ 4,20) × 3 meses a mais (premissa da Aula 9; loja: R$ 29,72 × 3 = R$ 89,16);
- anual: (anuidade líquida do canal − 12 × R$ 4,20) × 1 ano a mais (loja: R$ 254,92 − R$ 50,40 = R$ 204,52).
Cenário base: efeito medido. Cenário pessimista: o limite do intervalo de 95% mais perto de zero.

Grava saidas/regua_contato.json e dados/processados/regua_2026-09-30.parquet (user_id, segmento, acao).
Uso, da raiz (depois de src/modelo_churn.py):  .venv\Scripts\python.exe src\regua_contato.py
"""
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings('ignore')
RAIZ = Path(__file__).resolve().parents[1]
PROC = RAIZ / 'dados' / 'processados'
sys.path.insert(0, str(RAIZ / 'src'))
import modelo_churn as mc  # noqa: E402

LIQ_MENSAL = {'app_store': 33.92, 'google_play': 33.92, 'web_cartao': 38.50, 'web_pix': 39.50}      # enunciado, seção 03
LIQ_ANUAL = {'app_store': 254.92, 'google_play': 254.92, 'web_cartao': round(299.90 * 0.965, 2), 'web_pix': round(299.90 * 0.9901, 2)}
SERVIR = 4.20
MESES_MENSAL, ANOS_ANUAL = 3, 1
SAIDA_EFETIVA = {'mensal': 0.967, 'anual': 0.836}  # D-067: de quem desliga, quantos saem de fato no fim do período pago
CUSTO = {'push': 0.0, 'email': 0.01, 'whatsapp': 0.40, 'cs': 18.00}
CUPOM = {'mensal': 35.91, 'anual': 25.00}
TETO_WPP, TETO_CS, ORCAMENTO = 1500, 300, 40000
PARADO = 30
MSGS = ['desafio', 'cupom', 'conteudo']


def faixa(score):
    p = score.rank(pct=True, method='first')
    return pd.cut(p, [0, .7, .9, 1], labels=['baixo', 'medio', 'alto'], include_lowest=True).astype(str)


def segmento(b):
    parado = b.dias_desde_ultimo_treino.fillna(999) > PARADO
    return np.where(parado, 'parado', b.plano + ' · ' + b.faixa)


def efeito(g, msg):
    c, t = g[g.grupo == 'controle'].churn, g[g.grupo == msg].churn
    if len(c) < 30 or len(t) < 30:
        return None
    d = t.mean() - c.mean(); se = np.sqrt(t.mean() * (1 - t.mean()) / len(t) + c.mean() * (1 - c.mean()) / len(c))
    return {'efeito_pp': round(d * 100, 1), 'ic95_pp': round(1.96 * se * 100, 1), 'controle': round(c.mean(), 4),
            'n_controle': int(len(c)), 'n_msg': int(len(t))}


def valor_retido(b):
    liq = np.where(b.plano == 'mensal', b.canal_cobranca.map(LIQ_MENSAL), b.canal_cobranca.map(LIQ_ANUAL))
    bruto = np.where(b.plano == 'mensal', (liq - SERVIR) * MESES_MENSAL, (liq - 12 * SERVIR) * ANOS_ANUAL)
    return bruto * b.plano.map(SAIDA_EFETIVA).values  # D-067: só vale o desligamento que viraria saída


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    des = mc.desligamentos()

    # 1. risco de 31/07 fora da amostra e efeito de cada mensagem por segmento (sorteio de 10/08)
    tr = pd.concat([mc.base(c, des) for c in mc.CORTES_TREINO], ignore_index=True)
    te = mc.base('2026-07-31', des)
    A, B = mc.matriz(tr, te)
    te['score'] = mc.modelos()['XGBoost'].fit(A, tr.churn).predict_proba(B)[:, 1]
    te['faixa'] = faixa(te.score)
    te['grupo'] = te.user_id.map(pd.read_parquet(PROC / 'campanha_ago26.parquet').set_index('user_id').grupo)
    te = te[te.grupo.notna()].copy()
    te['segmento'] = segmento(te)
    # o mensal de risco médio e alto fica junto: o efeito é parecido e o grupo controle de cada um é pequeno
    te['seg_efeito'] = te.segmento.replace({'mensal · alto': 'mensal · médio ou alto', 'mensal · medio': 'mensal · médio ou alto',
                                            'anual · alto': 'anual · ativo', 'anual · medio': 'anual · ativo', 'anual · baixo': 'anual · ativo'})
    efeitos = {s: {m: efeito(g, m) for m in MSGS} for s, g in te.groupby('seg_efeito')}

    # 2. a base de 30/09, com a nota do modelo final
    b = mc.base('2026-09-30').merge(pd.read_parquet(PROC / 'score_2026-09-30.parquet')[['user_id', 'score']], on='user_id')
    b['faixa'] = faixa(b.score)
    b['segmento'] = segmento(b)
    b['valor'] = valor_retido(b)
    b['seg_efeito'] = b.segmento.replace({'mensal · alto': 'mensal · médio ou alto', 'mensal · medio': 'mensal · médio ou alto',
                                          'anual · alto': 'anual · ativo', 'anual · medio': 'anual · ativo', 'anual · baixo': 'anual · ativo'})

    # 3. a régua: uma linha por segmento (playbook)
    regua = [
        {'segmento': 'mensal · médio ou alto', 'quem': 'Mensal ativo nos 30% de maior risco', 'acao': 'desafio por push e e-mail',
         'canal': 'email', 'oferta': 'desafio de 6 semanas (sem desconto)', 'msg': 'desafio',
         'porque': 'a mensagem reduz a saída; desafio e cupom empatam dentro do ruído, e o desafio não custa nada'},
        {'segmento': 'anual · ativo', 'quem': 'Anual ativo (treinou nos últimos 30 dias)', 'acao': 'desafio por push e e-mail',
         'canal': 'email', 'oferta': 'desafio de 6 semanas; nunca cupom nem conteúdo', 'msg': 'desafio',
         'porque': 'só o desafio reduz a saída no anual; cupom e conteúdo aumentam'},
        {'segmento': 'mensal · baixo', 'quem': 'Mensal ativo nos 70% de menor risco', 'acao': 'desafio por push e e-mail',
         'canal': 'email', 'oferta': 'desafio de 6 semanas (sem desconto)', 'msg': 'desafio',
         'porque': 'efeito pequeno e incerto (−2,2 pontos), mas o contato custa R$ 0,01: no cenário pessimista rende zero, não perde'},
        {'segmento': 'parado', 'quem': 'Parado há mais de 30 dias (quase todos anuais)', 'acao': 'não acordar: nenhum contato',
         'canal': None, 'oferta': '—', 'msg': None,
         'porque': 'qualquer mensagem aumentou a saída em cerca de 23 pontos (7% para 30%)'},
    ]
    linhas, total = [], {'contatos': 0, 'custo': 0.0, 'retidos_base': 0.0, 'retidos_pess': 0.0, 'receita_base': 0.0, 'receita_pess': 0.0}
    for r in regua:
        g = b[b.seg_efeito == r['segmento']]
        e = efeitos.get(r['segmento'], {}).get(r['msg']) if r['msg'] else None
        n = len(g)
        linha = {**{k: r[k] for k in ['segmento', 'quem', 'acao', 'oferta', 'porque']}, 'n_30_09': int(n),
                 'mensal': round(float((g.plano == 'mensal').mean()), 3), 'valor_medio_retido': round(float(g.valor.mean()), 2),
                 'efeito_medido': e}
        if r['canal'] and e and e['efeito_pp'] < 0:
            base_pp = -e['efeito_pp'] / 100
            pess_pp = max(0.0, (-e['efeito_pp'] - e['ic95_pp']) / 100)
            custo = n * CUSTO[r['canal']]
            linha.update({'custo': round(custo, 2), 'retidos_base': round(n * base_pp, 1), 'retidos_pess': round(n * pess_pp, 1),
                          'receita_base': round(n * base_pp * g.valor.mean(), 2), 'receita_pess': round(n * pess_pp * g.valor.mean(), 2)})
            total['contatos'] += n; total['custo'] += custo
            for k in ['retidos_base', 'retidos_pess', 'receita_base', 'receita_pess']:
                total[k] += linha[k]
        linhas.append(linha)

    # 4. o cupom no mensal de risco médio ou alto: por que não
    g = b[b.seg_efeito == 'mensal · médio ou alto']; e_c, e_d = efeitos['mensal · médio ou alto']['cupom'], efeitos['mensal · médio ou alto']['desafio']
    ficam = len(g) * (1 - (e_c['controle'] + e_c['efeito_pp'] / 100))
    cupom = {'contatos': int(len(g)), 'efeito_cupom_pp': e_c['efeito_pp'], 'efeito_desafio_pp': e_d['efeito_pp'],
             'retidos_a_mais_que_desafio': round(len(g) * (e_d['efeito_pp'] - e_c['efeito_pp']) / 100, 1),
             'receita_a_mais': round(len(g) * (e_d['efeito_pp'] - e_c['efeito_pp']) / 100 * g.valor.mean(), 2),
             'custo_desconto': round(ficam * CUPOM['mensal'], 2),
             'leitura': 'o desconto vai para todos que ficam, inclusive quem ficaria de qualquer jeito'}

    # 5. WhatsApp e CS: sem efeito medido (a campanha foi só push e e-mail); entram como teste com grupo controle
    alto = b[(b.segmento == 'mensal · alto')].sort_values('score', ascending=False)
    wpp_n = min(TETO_WPP, len(b[b.seg_efeito == 'mensal · médio ou alto']))
    v = float(b[b.seg_efeito == 'mensal · médio ou alto'].valor.mean())
    whatsapp = {'contatos': int(wpp_n), 'quem': 'os 1.500 ativos de maior nota, mensais ou anuais (D-069), depois do push',
                'custo': round(wpp_n * CUSTO['whatsapp'], 2), 'efeito_minimo_para_pagar_pp': round(CUSTO['whatsapp'] / v * 100, 2),
                'se_somar_1pp': round(wpp_n * 0.01 * v - wpp_n * CUSTO['whatsapp'], 2),
                'se_somar_3pp': round(wpp_n * 0.03 * v - wpp_n * CUSTO['whatsapp'], 2),
                'teste': '1.200 recebem e 300 sorteados ficam sem WhatsApp, para medir o efeito'}
    cs = {'efeito_minimo_para_pagar_pp': round(CUSTO['cs'] / v * 100, 1), 'n_mensal_alto': int(len(alto)),
          'leitura': 'precisa reduzir a saída em cerca de 20 pontos além do push; nada no dado sugere isso. Piloto de 100 com grupo controle.'}

    # 6. comparações: o dano evitado nos parados e o que daria repetir agosto (cupom para todos)
    par = b[b.segmento == 'parado']; e_p = efeitos['parado']
    parados = {'n': int(len(par)), 'efeito_de_qualquer_msg_pp': round(float(np.mean([e_p[m]['efeito_pp'] for m in MSGS])), 1),
               'saidas_evitadas': round(len(par) * np.mean([e_p[m]['efeito_pp'] for m in MSGS]) / 100, 1),
               'receita_preservada': round(len(par) * np.mean([e_p[m]['efeito_pp'] for m in MSGS]) / 100 * float(par.valor.mean()), 2)}
    agosto = {'retidos': 0.0, 'receita': 0.0, 'custo_desconto': 0.0, 'custo_envio': round(len(b) * CUSTO['email'], 2)}
    for seg, g in b.groupby('seg_efeito'):
        e = efeitos[seg]['cupom']; ret = -len(g) * e['efeito_pp'] / 100
        agosto['retidos'] += ret; agosto['receita'] += ret * float(g.valor.mean())
        fica = len(g) * (1 - e['controle'] - e['efeito_pp'] / 100)
        agosto['custo_desconto'] += sum(fica * (g.plano == p).mean() * CUPOM[p] for p in CUPOM)
    agosto = {k: round(v, 2) for k, v in agosto.items()}
    agosto['lucro'] = round(agosto['receita'] - agosto['custo_desconto'] - agosto['custo_envio'], 2)
    agosto['leitura'] = 'repetir agosto: cupom por push e e-mail para todos os 12.503'

    total['custo'] += whatsapp['custo']
    total = {k: round(v, 2) for k, v in total.items()}
    total['lucro_base'] = round(total['receita_base'] - total['custo'], 2)
    total['lucro_pess'] = round(total['receita_pess'] - total['custo'], 2)
    total['dentro_do_orcamento'] = total['custo'] <= ORCAMENTO

    out = {'premissas': {'liquido_mensal': LIQ_MENSAL, 'liquido_anual': LIQ_ANUAL, 'custo_servir_mes': SERVIR, 'meses_a_mais_mensal': MESES_MENSAL,
                         'anos_a_mais_anual': ANOS_ANUAL, 'saida_efetiva': SAIDA_EFETIVA, 'custo_contato': CUSTO, 'custo_cupom': CUPOM, 'tetos': {'whatsapp': TETO_WPP, 'cs': TETO_CS},
                         'orcamento': ORCAMENTO, 'parado_dias': PARADO},
           'efeitos_31_07': efeitos, 'regua_30_09': linhas, 'cupom_mensal': cupom, 'whatsapp': whatsapp, 'cs': cs, 'parados_nao_acordar': parados, 'repetir_agosto': agosto, 'total_por_onda': total,
           'base_30_09': {'n': int(len(b)), 'por_segmento': b.segmento.value_counts().to_dict()}}
    (RAIZ / 'saidas' / 'regua_contato.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    acao = {r['segmento']: r['acao'] for r in regua}
    b.assign(acao=b.seg_efeito.map(acao))[['user_id', 'segmento', 'acao']].to_parquet(PROC / 'regua_2026-09-30.parquet', index=False)

    print(json.dumps(efeitos, ensure_ascii=False))
    for l in linhas:
        print(l['segmento'], l['n_30_09'], l['acao'], l.get('efeito_medido'), l.get('retidos_base'), l.get('retidos_pess'), l.get('receita_base'), l.get('receita_pess'), l.get('custo'))
    print('cupom', cupom); print('parados', parados); print('agosto', agosto); print('whatsapp', whatsapp); print('cs', cs); print('total', total); print(out['base_30_09'])


if __name__ == '__main__':
    main()
