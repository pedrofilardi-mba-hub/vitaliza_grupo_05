"""Nota de corte: a partir de qual risco agir com o contato que custa (atividade 3.4; decisão D-069).

A pergunta: o push e o e-mail custam quase nada (R$ 0,01) e vão para todos os ativos (régua da D-061). O WhatsApp
custa R$ 0,40 e tem teto de 1.500 por mês; o CS custa R$ 18. A nota de corte diz quem recebe o contato que custa.

Como a conta é feita:
1. Risco: a nota do XGBoost (D-059, D-060), treinada nas fotos de 31/03 a 31/05 e medida em 31/07, um período que o
   modelo não viu, só no grupo controle da campanha (quem não recebeu mensagem, como na D-060). Para cada corte (os
   x% de maior nota), a precisão, o recall e o lift.
2. Valor: margem que a retenção preserva (critério declarado: valor presente, não potencial). Mensal: (mensalidade
   líquida − R$ 4,20) × 3 meses; anual: (anuidade líquida − 12 × R$ 4,20) × 1 ano. Multiplicado pela saída efetiva
   da D-067 (mensal 96,7%, anual 83,6%).
3. Efeito do desafio por push e e-mail na campanha de 10/08 (D-056), por plano e faixa de risco: mostra onde o
   contato funciona. Esse ganho já está na régua (D-068).
4. O WhatsApp vai para quem já recebe o desafio por push e e-mail. O efeito EXTRA dele nunca foi medido e pode ser
   zero; por isso não somamos lucro do WhatsApp (revisão do Henrique no PR nº 4). Mostramos o que ele custa, a perda
   máxima e quantas saídas ele precisa evitar para se pagar. O WhatsApp entra como teste com grupo controle.
5. Matriz Valor × Risco da base de 30/09 com o corte escolhido.

Grava saidas/nota_corte.json e saidas/nota_corte.md. Não grava nada em dados/.
Uso, da raiz:  .venv\\Scripts\\python.exe src\\nota_corte.py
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

LIQ_MENSAL = {'app_store': 33.92, 'google_play': 33.92, 'web_cartao': 38.50, 'web_pix': 39.50}   # enunciado, seção 03
LIQ_ANUAL = {'app_store': 254.92, 'google_play': 254.92, 'web_cartao': round(299.90 * 0.965, 2), 'web_pix': round(299.90 * 0.9901, 2)}
SERVIR, MESES_MENSAL, ANOS_ANUAL = 4.20, 3, 1
SAIDA_EFETIVA = {'mensal': 0.967, 'anual': 0.836}   # D-067
CUSTO = {'email': 0.01, 'whatsapp': 0.40, 'cs': 18.00}
TETO_WPP, TETO_CS = 1500, 300
CONTROLE_WPP = 300   # dos 1.500, 300 sorteados ficam sem WhatsApp: recebem 1.200
PARADO = 30   # dias sem treinar: zona "não acordar" (D-061)
CORTES = [0.05, 0.10, 0.15, 0.20, 0.30, 0.40, 0.50, 0.70, 1.00]


def valor(b):
    liq = np.where(b.plano == 'mensal', b.canal_cobranca.map(LIQ_MENSAL), b.canal_cobranca.map(LIQ_ANUAL))
    bruto = np.where(b.plano == 'mensal', (liq - SERVIR) * MESES_MENSAL, (liq - 12 * SERVIR) * ANOS_ANUAL)
    return bruto * b.plano.map(SAIDA_EFETIVA).values


def reducao_relativa(g):
    """Redução relativa da saída do desafio contra o controle, com IC 95% (método delta)."""
    c, t = g[g.grupo == 'controle'].churn, g[g.grupo == 'desafio'].churn
    pc, pt = c.mean(), t.mean()
    r = 1 - pt / pc
    se = np.sqrt(pt * (1 - pt) / len(t) / pc ** 2 + pt ** 2 * pc * (1 - pc) / len(c) / pc ** 4)
    return {'controle': round(pc, 4), 'desafio': round(pt, 4), 'n_controle': int(len(c)), 'n_desafio': int(len(t)),
            'central': round(r, 3), 'pessimista': round(max(r - 1.96 * se, 0.0), 3), 'otimista': round(r + 1.96 * se, 3)}


def fmt(v, casas=1):
    return f'{v:,.{casas}f}'.replace(',', 'X').replace('.', ',').replace('X', '.')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    des = mc.desligamentos()

    # 1. risco medido fora da amostra, em 31/07
    tr = pd.concat([mc.base(c, des) for c in mc.CORTES_TREINO], ignore_index=True)
    te = mc.base('2026-07-31', des)
    A, B = mc.matriz(tr, te)
    te['score'] = mc.modelos()['XGBoost'].fit(A, tr.churn).predict_proba(B)[:, 1]
    te['parado'] = te.dias_desde_ultimo_treino.fillna(999) > PARADO
    te['pct'] = te.score.rank(pct=True, method='first')
    te['grupo'] = te.user_id.map(pd.read_parquet(PROC / 'campanha_ago26.parquet').set_index('user_id').grupo)
    # curva medida só no grupo controle (sem mensagem), como na D-060: a campanha mudou a saída dos outros grupos
    ctl = te[te.grupo == 'controle'].copy()
    ctl['pct'] = ctl.score.rank(pct=True, method='first')
    taxa, total = ctl.churn.mean(), int(ctl.churn.sum())
    curva = []
    for k in CORTES:
        s = ctl[ctl.pct > 1 - k]
        curva.append({'top': k, 'n': int(len(s)), 'nota_minima': round(float(s.score.min()), 4), 'precisao': round(float(s.churn.mean()), 4),
                      'recall': round(float(s.churn.sum() / total), 4), 'lift': round(float(s.churn.mean() / taxa), 2)})

    # 2. efeito do desafio por push e e-mail na campanha, entre os ativos (os parados pioram, D-056)
    camp = te[te.grupo.isin(['controle', 'desafio']) & ~te.parado]
    efeito = {p: reducao_relativa(camp[camp.plano == p]) for p in ['mensal', 'anual']}
    efeito['risco alto (top 30%)'] = reducao_relativa(camp[camp.pct > 0.7])
    efeito['risco baixo (70% de baixo)'] = reducao_relativa(camp[camp.pct <= 0.7])

    # 3. a base de 30/09 com a nota do modelo final
    b = mc.base('2026-09-30').merge(pd.read_parquet(PROC / 'score_2026-09-30.parquet')[['user_id', 'score']], on='user_id')
    b['parado'] = b.dias_desde_ultimo_treino.fillna(999) > PARADO
    b['valor'] = valor(b)
    ativos = b[~b.parado].copy()

    # 4. WhatsApp como teste: custo, perda máxima e quantas saídas precisa evitar para se pagar.
    #    Não somamos lucro: o efeito EXTRA do WhatsApp sobre o push e o e-mail nunca foi medido e pode ser zero.
    ordem = ativos.sort_values('score', ascending=False)
    tabela = []
    for n in [250, 500, 750, 1000, 1250, 1500, 2000, 3000]:
        g = ordem.head(n)
        custo = n * CUSTO['whatsapp']
        saidas = custo / float(g.valor.mean())
        tabela.append({'contatos_whatsapp': n, 'nota_minima': round(float(g.score.min()), 4), 'pct_mensal': round(float((g.plano == 'mensal').mean()), 3),
                       'saida_esperada': round(float(g.score.mean()), 4), 'valor_medio': round(float(g.valor.mean()), 2), 'custo_mes': round(custo, 2),
                       'saidas_para_pagar': round(saidas, 1), 'uma_a_cada': int(n / saidas)})
    escolhido = next(t for t in tabela if t['contatos_whatsapp'] == TETO_WPP)
    corte = escolhido['nota_minima']
    recebem = TETO_WPP - CONTROLE_WPP
    custo_teste = round(recebem * CUSTO['whatsapp'], 2)
    saidas_teste = round(custo_teste / escolhido['valor_medio'], 1)
    # o teste (1.200 recebem, 300 não): menor diferença de saída que ele enxerga (95% de confiança, 80% de poder)
    pe = escolhido['saida_esperada']
    menor_diferenca = round(2.8 * float(np.sqrt(pe * (1 - pe) * (1 / 1200 + 1 / 300))), 3)
    # CS: quantas saídas cada atendimento precisa evitar, nos 300 ativos de maior nota
    top_cs = ordem.head(TETO_CS)
    cs_uma_a_cada = round(float(top_cs.valor.mean()) / CUSTO['cs'], 1)

    # 5. matriz Valor × Risco (30/09): risco alto = nota ≥ corte; valor alto = valor acima da mediana dos ativos
    v_med = float(ativos.valor.median())
    def quadrante(r):
        if r.parado:
            return 'Não acordar'
        alto_r, alto_v = r.score >= corte, r.valor > v_med
        return {(True, True): 'Priorizar', (True, False): 'Monitorar', (False, True): 'Proteger', (False, False): 'Manter'}[(alto_r, alto_v)]
    b['quadrante'] = b.apply(quadrante, axis=1)
    acao = {'Priorizar': 'WhatsApp + desafio por push e e-mail', 'Monitorar': 'WhatsApp + desafio por push e e-mail',
            'Proteger': 'desafio por push e e-mail', 'Manter': 'desafio por push e e-mail', 'Não acordar': 'nenhum contato'}
    matriz = []
    for q in ['Priorizar', 'Monitorar', 'Proteger', 'Manter', 'Não acordar']:
        g = b[b.quadrante == q]
        matriz.append({'quadrante': q, 'n': int(len(g)), 'pct_base': round(len(g) / len(b), 3), 'nota_media': round(float(g.score.mean()), 3),
                       'valor_medio': round(float(g.valor.mean()), 2), 'pct_mensal': round(float((g.plano == 'mensal').mean()), 3), 'acao': acao[q]})

    out = {'teste_31_07_controle': {'n': int(len(ctl)), 'taxa': round(float(taxa), 4), 'curva': curva}, 'efeito_desafio_push_email': efeito,
           'valor_mediano_ativos': round(v_med, 2), 'whatsapp': tabela, 'nota_corte': corte, 'whatsapp_teste_menor_diferenca_pp': menor_diferenca, 'whatsapp_teste': {'recebem': recebem, 'controle': CONTROLE_WPP, 'custo_mes': custo_teste, 'saidas_para_pagar': saidas_teste},
           'cs_um_atendimento_a_cada_para_pagar': cs_uma_a_cada, 'matriz_30_09': matriz, 'n_30_09': int(len(b))}
    (RAIZ / 'saidas' / 'nota_corte.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float), encoding='utf-8')


    # relatório
    m = escolhido; c10 = next(x for x in curva if x['top'] == 0.10)
    L = ['# Nota de corte: a partir de qual risco agir (atividade 3.4)', '',
         'Código: `src/nota_corte.py` · números: `saidas/nota_corte.json` · decisão: D-069.', '',
         '## Em uma frase', '',
         f"**O WhatsApp vai, como teste, para os {fmt(m['contatos_whatsapp'], 0)} ativos de maior nota (nota a partir de {fmt(corte * 100)}%).** "
         'Push e e-mail com o desafio vão para todos os ativos, porque custam quase nada; quem está parado há mais de 30 dias não recebe nada. '
         f"O WhatsApp custa R$ {fmt(custo_teste, 0)} por mês (1.200 recebem; 300 ficam de controle), e o ganho extra dele ainda não foi medido.", '',
         '## Por que uma nota de corte', '',
         'O push e o e-mail custam R$ 0,01: vale mandar para todos os ativos. O WhatsApp custa R$ 0,40 e tem teto de 1.500 por mês. '
         'Se for para gastar com alguém, que seja com quem tem mais chance de sair. A nota de corte é a nota do 1.500º ativo.', '',
         '## 1. O que o modelo acerta em cada corte (teste em 31/07, só no grupo controle)', '',
         f"Grupo controle da campanha de 10/08 (quem não recebeu mensagem, como na D-060): {fmt(len(ctl), 0)} assinantes, {fmt(taxa * 100)}% desligaram a renovação em 60 dias.", '',
         '| Corte (maiores notas) | Pessoas | Nota mínima | Precisão | Recall | Lift |', '|---|---|---|---|---|---|']
    for x in curva:
        L.append(f"| {fmt(x['top'] * 100, 0)}% | {fmt(x['n'], 0)} | {fmt(x['nota_minima'] * 100)}% | {fmt(x['precisao'] * 100)}% | {fmt(x['recall'] * 100)}% | {fmt(x['lift'], 2)} |")
    L += ['', f"**Como ler:** nos 10% de maior nota, {fmt(c10['precisao'] * 100)}% desligaram (precisão), e eles somam {fmt(c10['recall'] * 100)}% de todos os que desligaram (recall). "
          'Abrir o corte pega mais gente que ia sair, mas cada contato acerta menos.', '',
          '## 2. Onde o desafio por push e e-mail funcionou (campanha de 10/08, só ativos)', '',
          '| Grupo | Saída no controle | Saída com desafio | Redução relativa (pessimista · central · otimista) |', '|---|---|---|---|']
    for k, e in efeito.items():
        L.append(f"| {k} | {fmt(e['controle'] * 100)}% | {fmt(e['desafio'] * 100)}% | {fmt(e['pessimista'] * 100, 0)}% · {fmt(e['central'] * 100, 0)}% · {fmt(e['otimista'] * 100, 0)}% |")
    L += ['', '**Esse ganho já está na régua (D-068).** Quem recebe WhatsApp também recebe o desafio por push e e-mail. '
          'O desafio funcionou mais no risco alto, o que indica que, se o WhatsApp tiver efeito, ele também será maior em quem tem nota alta: por isso o WhatsApp vai para as maiores notas.', '',
          '## 3. O WhatsApp como teste: quanto custa e quanto precisa render', '',
          '**O ganho extra do WhatsApp nunca foi medido e pode ser zero.** Por isso não somamos lucro dele. A conta abaixo mostra o custo, '
          'a perda máxima e quantas saídas ele precisa evitar, além das que o push e o e-mail já evitam, para se pagar.', '',
          '| WhatsApps (maiores notas) | Nota mínima | % mensal | Custo por mês | Saídas a evitar para se pagar | Ou seja, 1 a cada |', '|---|---|---|---|---|---|']
    for t in tabela:
        L.append(f"| {fmt(t['contatos_whatsapp'], 0)} | {fmt(t['nota_minima'] * 100)}% | {fmt(t['pct_mensal'] * 100, 0)}% | R$ {fmt(t['custo_mes'], 0)} | {fmt(t['saidas_para_pagar'])} | {fmt(t['uma_a_cada'], 0)} contatos |")
    L += ['', f"**Por que o teto de 1.500:** dos 1.500, {fmt(CONTROLE_WPP, 0)} sorteados ficam sem WhatsApp (grupo controle), então {fmt(recebem, 0)} recebem: custo de R$ {fmt(custo_teste, 0)} por mês. "
          f"O WhatsApp se paga se evitar cerca de {fmt(saidas_teste)} saídas nesses {fmt(recebem, 0)} contatos (1 a cada {fmt(m['uma_a_cada'], 0)}). "
          f"Se não evitar nenhuma, a perda é de R$ {fmt(custo_teste, 0)} por mês, {fmt(custo_teste / 40000 * 100)}% do orçamento de R$ 40 mil. "
          'Quanto maior o grupo, melhor o teste mede o efeito. Por isso usamos o teto inteiro, com grupo controle: 1.200 recebem e 300 sorteados não.', '',
          f"**O que o teste consegue ver:** com 1.200 contra 300 e saída esperada perto de {fmt(pe * 100, 0)}%, o teste só enxerga com segurança diferenças a partir de "
          f"cerca de {fmt(menor_diferenca * 100, 0)} pontos. Um efeito menor, mesmo que pague o WhatsApp, aparece como inconclusivo; por isso a regra de parada precisa ser combinada antes (plano de 10 semanas).", '',
          f"**CS (R$ 18 por atendimento):** cada atendimento precisa evitar 1 saída a cada {fmt(cs_uma_a_cada)} atendimentos para se pagar, um efeito grande e nunca medido. "
          'O CS fica como piloto com grupo controle, não como regra.', '',

          '## 4. Matriz Valor × Risco da base de 30/09', '',
          f"Risco alto = nota a partir do corte ({fmt(corte * 100)}%). Valor alto = valor preservado acima da mediana dos ativos (R$ {fmt(v_med, 2)}). "
          'Critério de valor: **presente** (margem que a retenção preserva no próximo período), não potencial.', '',
          '| Quadrante | Pessoas | % da base | Nota média | Valor médio | % mensal | Ação |', '|---|---|---|---|---|---|---|']
    for x in matriz:
        L.append(f"| **{x['quadrante']}** | {fmt(x['n'], 0)} | {fmt(x['pct_base'] * 100)}% | {fmt(x['nota_media'] * 100)}% | R$ {fmt(x['valor_medio'], 2)} | {fmt(x['pct_mensal'] * 100, 0)}% | {x['acao']} |")
    L += ['', '## Limites', '',
          '- **O ganho extra do WhatsApp não foi medido** e pode ser zero: a perda máxima é de R$ 480 por mês. O teste com grupo controle (1.200 recebem, 300 não) mede o real.',
          '- **A nota é uma probabilidade de desligar, não de ser convencido.** Quem tem nota alta pode ser justamente quem nenhuma mensagem segura; por isso o efeito é medido por faixa de risco.',
          '- **Os parados ficam de fora** porque qualquer mensagem aumentou a saída deles (D-056, D-061).']
    (RAIZ / 'saidas' / 'nota_corte.md').write_text('\n'.join(L) + '\n', encoding='utf-8')

    print(json.dumps({'nota_corte': corte, 'menor_diferenca': menor_diferenca, 'cs_uma_a_cada': cs_uma_a_cada, 'efeito': efeito}, ensure_ascii=False, default=float))
    print(pd.DataFrame(tabela).to_string(index=False)); print(pd.DataFrame(matriz).to_string(index=False)); print(pd.DataFrame(curva).to_string(index=False))


if __name__ == '__main__':
    main()
