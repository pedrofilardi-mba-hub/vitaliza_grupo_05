"""Nota de corte: a partir de qual risco agir com o contato que custa (atividade 3.4; decisão D-069).

A pergunta: o push e o e-mail custam quase nada (R$ 0,01) e vão para todos os ativos (régua da D-061). O WhatsApp
custa R$ 0,40 e tem teto de 1.500 por mês; o CS custa R$ 18. A nota de corte diz quem recebe o contato que custa.

Como a conta é feita:
1. Risco: a nota do XGBoost (D-059, D-060), treinada nas fotos de 31/03 a 31/05 e medida em 31/07, um período que o
   modelo não viu. Para cada corte (os x% de maior nota), a precisão, o recall e o lift.
2. Valor: margem que a retenção preserva (critério declarado: valor presente, não potencial). Mensal: (mensalidade
   líquida − R$ 4,20) × 3 meses; anual: (anuidade líquida − 12 × R$ 4,20) × 1 ano. Multiplicado pela saída efetiva
   da D-067 (mensal 96,7%, anual 83,6%).
3. Efeito do contato: a redução relativa da saída que o desafio causou na campanha de 10/08 (D-056), contra o
   controle, em três cenários (pessimista = limite do IC 95%, central, otimista).
4. Ganho esperado de um contato = nota × redução relativa × valor − custo. O corte é a nota em que esse ganho deixa
   de ser positivo, em cada cenário. Maximin (pessimista), Laplace (média) e Maximax (otimista) dão três cortes; o
   grupo escolhe pelo Maximin, que não perde dinheiro mesmo no pior caso.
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
    taxa, total = te.churn.mean(), int(te.churn.sum())
    curva = []
    for k in CORTES:
        s = te[te.pct > 1 - k]
        curva.append({'top': k, 'n': int(len(s)), 'nota_minima': round(float(s.score.min()), 4), 'precisao': round(float(s.churn.mean()), 4),
                      'recall': round(float(s.churn.sum() / total), 4), 'lift': round(float(s.churn.mean() / taxa), 2)})

    # 2. efeito do contato: redução relativa do desafio na campanha, entre os ativos (os parados pioram, D-056)
    te['grupo'] = te.user_id.map(pd.read_parquet(PROC / 'campanha_ago26.parquet').set_index('user_id').grupo)
    camp = te[te.grupo.isin(['controle', 'desafio']) & ~te.parado]
    efeito = {p: reducao_relativa(camp[camp.plano == p]) for p in ['mensal', 'anual']}
    efeito['risco alto (top 30%)'] = reducao_relativa(camp[camp.pct > 0.7])
    efeito['risco baixo (70% de baixo)'] = reducao_relativa(camp[camp.pct <= 0.7])

    # 3. a base de 30/09 com a nota do modelo final
    b = mc.base('2026-09-30').merge(pd.read_parquet(PROC / 'score_2026-09-30.parquet')[['user_id', 'score']], on='user_id')
    b['parado'] = b.dias_desde_ultimo_treino.fillna(999) > PARADO
    b['valor'] = valor(b)
    ativos = b[~b.parado].copy()

    # 4. nota de corte por cenário: ganho = nota × redução × valor − custo > 0  →  nota > custo / (redução × valor)
    cenarios, cortes_wpp = ['pessimista', 'central', 'otimista'], {}
    for cen in cenarios:
        red = ativos.plano.map({p: efeito[p][cen] for p in ['mensal', 'anual']})
        ativos[f'ganho_wpp_{cen}'] = ativos.score * red * ativos.valor - CUSTO['whatsapp']
        ativos[f'ganho_cs_{cen}'] = ativos.score * red * ativos.valor - CUSTO['cs']
    # escolher quem recebe WhatsApp: ordenar pela nota e contar o ganho dos N primeiros, N até o teto
    ordem = ativos.sort_values('score', ascending=False)
    tabela = []
    for n in [250, 500, 750, 1000, 1250, 1500, 2000, 3000]:
        g = ordem.head(n)
        linha = {'contatos_whatsapp': n, 'nota_minima': round(float(g.score.min()), 4), 'pct_mensal': round(float((g.plano == 'mensal').mean()), 3)}
        for cen in cenarios:
            linha[f'lucro_{cen}'] = round(float(g[f'ganho_wpp_{cen}'].sum()), 2)
        linha['laplace'] = round(np.mean([linha[f'lucro_{c}'] for c in cenarios]), 2)
        tabela.append(linha)
    dentro = [t for t in tabela if t['contatos_whatsapp'] <= TETO_WPP]
    escolha = {'maximin': max(dentro, key=lambda t: t['lucro_pessimista']),
               'laplace': max(dentro, key=lambda t: t['laplace']),
               'maximax': max(dentro, key=lambda t: t['lucro_otimista'])}
    corte = escolha['maximin']['nota_minima']
    # ponto de equilíbrio: a menor nota em que um WhatsApp se paga, por plano e cenário
    equilibrio = {p: {cen: round(CUSTO['whatsapp'] / (efeito[p][cen] * float(ativos[ativos.plano == p].valor.mean())), 4) if efeito[p][cen] > 0 else None
                      for cen in cenarios} for p in ['mensal', 'anual']}
    cs_vale = {cen: int((ativos[f'ganho_cs_{cen}'] > 0).sum()) for cen in cenarios}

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

    out = {'teste_31_07': {'n': int(len(te)), 'taxa': round(float(taxa), 4), 'curva': curva}, 'efeito_desafio': efeito,
           'valor_mediano_ativos': round(v_med, 2), 'equilibrio_whatsapp': equilibrio, 'whatsapp': tabela, 'escolha': escolha, 'nota_corte': corte,
           'cs_com_ganho_positivo': cs_vale, 'matriz_30_09': matriz, 'n_30_09': int(len(b))}
    (RAIZ / 'saidas' / 'nota_corte.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float), encoding='utf-8')

    # relatório
    m = escolha['maximin']; c10 = next(x for x in curva if x['top'] == 0.10)
    L = ['# Nota de corte: a partir de qual risco agir (atividade 3.4)', '',
         'Código: `src/nota_corte.py` · números: `saidas/nota_corte.json` · decisão: D-069.', '',
         '## Em uma frase', '',
         f"**O WhatsApp vai para os {fmt(m['contatos_whatsapp'], 0)} ativos de maior nota (nota a partir de {fmt(corte * 100)}%).** "
         'Push e e-mail com o desafio vão para todos os ativos, porque custam quase nada; quem está parado há mais de 30 dias não recebe nada.', '',
         '## Por que uma nota de corte', '',
         'O push e o e-mail custam R$ 0,01: vale mandar para todos os ativos. O WhatsApp custa R$ 0,40 e tem teto de 1.500 por mês. '
         'Mandar WhatsApp para quem ia ficar de qualquer jeito é dinheiro jogado fora. A nota de corte separa quem tem risco suficiente para pagar o contato.', '',
         '## 1. O que o modelo acerta em cada corte (teste em 31/07, período que o modelo não viu)', '',
         f"Base de {fmt(len(te), 0)} assinantes, {fmt(taxa * 100)}% desligaram a renovação em 60 dias.", '',
         '| Corte (maiores notas) | Pessoas | Nota mínima | Precisão | Recall | Lift |', '|---|---|---|---|---|---|']
    for x in curva:
        L.append(f"| {fmt(x['top'] * 100, 0)}% | {fmt(x['n'], 0)} | {fmt(x['nota_minima'] * 100)}% | {fmt(x['precisao'] * 100)}% | {fmt(x['recall'] * 100)}% | {fmt(x['lift'], 2)} |")
    L += ['', f"**Como ler:** nos 10% de maior nota, {fmt(c10['precisao'] * 100)}% desligaram (precisão), e eles somam {fmt(c10['recall'] * 100)}% de todos os que desligaram (recall). "
          'Abrir o corte pega mais gente que ia sair, mas cada contato acerta menos.', '',
          '## 2. Quanto o contato reduz a saída (campanha de 10/08, só ativos)', '',
          '| Grupo | Saída no controle | Saída com desafio | Redução relativa (pessimista · central · otimista) |', '|---|---|---|---|']
    for k, e in efeito.items():
        L.append(f"| {k} | {fmt(e['controle'] * 100)}% | {fmt(e['desafio'] * 100)}% | {fmt(e['pessimista'] * 100, 0)}% · {fmt(e['central'] * 100, 0)}% · {fmt(e['otimista'] * 100, 0)}% |")
    L += ['', 'O efeito do WhatsApp não foi medido (a campanha foi só push e e-mail). Usamos a redução do desafio como aproximação, e por isso o WhatsApp entra com grupo controle (Slide 5).', '',
          '## 3. O corte em três cenários', '',
          'Ganho de um WhatsApp = nota de risco × redução relativa × valor preservado − R$ 0,40.', '',
          f"**Exemplo:** um mensal com nota de 30%, valor preservado de R$ 86 e redução central de {fmt(efeito['mensal']['central'] * 100, 0)}% "
          f"rende 0,30 × {fmt(efeito['mensal']['central'], 2)} × R$ 86 − R$ 0,40 = R$ {fmt(0.30 * efeito['mensal']['central'] * 86 - 0.40, 2)} por contato.", '',
          '| WhatsApps (maiores notas) | Nota mínima | % mensal | Lucro pessimista | Lucro central | Lucro otimista |', '|---|---|---|---|---|---|']
    for t in tabela:
        L.append(f"| {fmt(t['contatos_whatsapp'], 0)} | {fmt(t['nota_minima'] * 100)}% | {fmt(t['pct_mensal'] * 100, 0)}% | R$ {fmt(t['lucro_pessimista'], 0)} | R$ {fmt(t['lucro_central'], 0)} | R$ {fmt(t['lucro_otimista'], 0)} |")
    L += ['', '| Critério | O que pergunta | Escolha (até o teto de 1.500) |', '|---|---|---|',
          f"| **Maximin (escolhido)** | qual corte rende mais no pior cenário? | {fmt(escolha['maximin']['contatos_whatsapp'], 0)} WhatsApps |",
          f"| Laplace | qual rende mais na média dos cenários? | {fmt(escolha['laplace']['contatos_whatsapp'], 0)} WhatsApps |",
          f"| Maximax | qual rende mais no melhor cenário? | {fmt(escolha['maximax']['contatos_whatsapp'], 0)} WhatsApps |", '',
          f"**Os três critérios escolhem o mesmo corte: o teto.** O WhatsApp se paga a partir de uma nota muito baixa: no pior cenário, "
          f"{fmt(equilibrio['mensal']['pessimista'] * 100)}% no mensal e {fmt(equilibrio['anual']['pessimista'] * 100)}% no anual. "
          'Ou seja, quase todo ativo daria lucro; quem limita é a capacidade de 1.500 por mês. A nota de corte é, na prática, a nota do 1.500º ativo.', '',
          '**Por que Maximin:** o efeito do WhatsApp ainda não foi medido. Escolher pelo pior cenário garante que o contato não perde dinheiro enquanto o teste com grupo controle não responde.', '',
          f"**CS (R$ 18 por contato):** no cenário central, {fmt(cs_vale['central'], 0)} ativos dariam ganho positivo; no pessimista, {fmt(cs_vale['pessimista'], 0)}. "
          'O CS fica como piloto com grupo controle, não como regra.', '',
          '## 4. Matriz Valor × Risco da base de 30/09', '',
          f"Risco alto = nota a partir do corte ({fmt(corte * 100)}%). Valor alto = valor preservado acima da mediana dos ativos (R$ {fmt(v_med, 2)}). "
          'Critério de valor: **presente** (margem que a retenção preserva no próximo período), não potencial.', '',
          '| Quadrante | Pessoas | % da base | Nota média | Valor médio | % mensal | Ação |', '|---|---|---|---|---|---|---|']
    for x in matriz:
        L.append(f"| **{x['quadrante']}** | {fmt(x['n'], 0)} | {fmt(x['pct_base'] * 100)}% | {fmt(x['nota_media'] * 100)}% | R$ {fmt(x['valor_medio'], 2)} | {fmt(x['pct_mensal'] * 100, 0)}% | {x['acao']} |")
    L += ['', '## Limites', '',
          '- **O efeito do WhatsApp é suposto,** igual ao do desafio por push e e-mail. O teste com grupo controle (1.200 recebem, 300 não) mede o real.',
          '- **A nota é uma probabilidade de desligar, não de ser convencido.** Quem tem nota alta pode ser justamente quem nenhuma mensagem segura; por isso o efeito é medido por faixa de risco.',
          '- **Os parados ficam de fora** porque qualquer mensagem aumentou a saída deles (D-056, D-061).']
    (RAIZ / 'saidas' / 'nota_corte.md').write_text('\n'.join(L) + '\n', encoding='utf-8')

    print(json.dumps({'nota_corte': corte, 'escolha': {k: v['contatos_whatsapp'] for k, v in escolha.items()}, 'efeito': efeito, 'cs': cs_vale}, ensure_ascii=False, default=float))
    print(pd.DataFrame(tabela).to_string(index=False)); print(pd.DataFrame(matriz).to_string(index=False)); print(pd.DataFrame(curva).to_string(index=False))


if __name__ == '__main__':
    main()
