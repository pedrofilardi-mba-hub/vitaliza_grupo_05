r"""Caminho A × B do Slide 3 (atividade 4.1).

A: régua barata para muitos (push e e-mail para todos os ativos). Números da régua oficial (D-061, D-067, D-068).
B: contato caro para poucos, NO LUGAR de A (WhatsApp para os 1.500 ativos de maior nota; destes, os 300 primeiros
   também recebem atendimento). O efeito desses canais nunca foi medido, então o script não estima o retorno de B:
   calcula quanto B precisaria evitar de desligamentos para empatar com A.

Lê saidas/regua_contato.json e a base de 30/09. Grava saidas/caminho_ab.md.
Uso, da raiz:  .venv\Scripts\python.exe src\caminho_ab.py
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
import regua_contato as rc  # noqa: E402

N_WHATSAPP, N_CS = rc.TETO_WPP, rc.TETO_CS


def fmt(v, casas=0):
    return f'{v:,.{casas}f}'.replace(',', 'X').replace('.', ',').replace('X', '.')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    regua = json.loads((RAIZ / 'saidas' / 'regua_contato.json').read_text(encoding='utf-8'))

    # A: os segmentos contatados da régua, só com push e e-mail (o WhatsApp da D-061 é teste e não soma retorno)
    linhas = [l for l in regua['regua_30_09'] if 'receita_base' in l]
    a_pessoas = sum(l['n_30_09'] for l in linhas)
    a_custo = sum(l['custo'] for l in linhas)
    a = {'prudente': sum(l['receita_pess'] for l in linhas) - a_custo,
         'provavel': sum(l['receita_base'] for l in linhas) - a_custo}

    # B: os ativos de maior nota em 30/09
    b = mc.base('2026-09-30').merge(pd.read_parquet(PROC / 'score_2026-09-30.parquet')[['user_id', 'score']], on='user_id')
    ativos = b[~(b.dias_desde_ultimo_treino.fillna(999) > rc.PARADO)].copy()
    ativos['valor'] = rc.valor_retido(ativos)  # já inclui a saída efetiva da D-067
    topo = ativos.nlargest(N_WHATSAPP, 'score')
    b_custo = N_WHATSAPP * rc.CUSTO['whatsapp'] + N_CS * rc.CUSTO['cs']
    valor_medio = float(topo.valor.mean())
    desligam = float(topo.score.sum())  # soma das notas = desligamentos esperados sem contato

    empate = {c: (a[c] + b_custo) / valor_medio for c in a}

    L = ['# Caminho A × B (atividade 4.1, Slide 3)', '',
         'Gerado por `src/caminho_ab.py`. Base: 30/09/2026. Valores em margem líquida, por onda de contato.', '',
         f"**O achado:** no cenário provável, B no lugar de A precisaria evitar {fmt(100 * empate['provavel'] / desligam)}% dos desligamentos "
         'esperados no seu público: não empata nem se salvar todos.', '',
         '| | A: barato para muitos | B: caro para poucos (no lugar de A) |', '|---|---|---|',
         '| Canal | push e e-mail | WhatsApp e atendimento (CS) |',
         f'| Quem | {fmt(a_pessoas)} ativos | {fmt(N_WHATSAPP)} de maior nota ({fmt(N_CS)} deles também com CS) |',
         '| Oferta | desafio, sem cupom | desafio, com conversa pessoal |',
         f'| Custo | R$ {fmt(a_custo)} | R$ {fmt(b_custo)} |',
         f"| Retorno líquido (prudente / provável) | R$ {fmt(a['prudente'])} / R$ {fmt(a['provavel'])} | não medido |",
         '| Prazo | pode começar já | precisa de teste com grupo controle antes |',
         '| Base do efeito | sorteio de 10/08 | nenhuma: os canais não foram testados |',
         '| Riscos | mensagem repetida perde força; efeito medido em uma campanha só | custo certo, retorno desconhecido; alcança poucos |',
         '| Parados há mais de 30 dias | não acordar | não acordar |', '',
         '## Quanto B precisaria render para empatar com A', '',
         f'- Dos {fmt(N_WHATSAPP)} de maior nota, o modelo espera que cerca de **{fmt(desligam)}** desliguem sem contato.',
         f'- Evitar um desligamento nesse grupo vale, em média, R$ {fmt(valor_medio, 2)} (D-067).', '',
         '| Cenário de A | Desligamentos que B precisa evitar | Parte dos que desligariam |', '|---|---|---|']
    for c, nome in [('prudente', 'prudente'), ('provavel', 'provável')]:
        L.append(f'| {nome} | {fmt(empate[c])} | {fmt(100 * empate[c] / desligam)}% |')
    pagar = b_custo / valor_medio
    L += ['', '## E se B vier por cima de A (A + B)?', '',
          f'Todos os ativos recebem o desafio por push e e-mail e os {fmt(N_WHATSAPP)} de maior nota recebem também WhatsApp e CS. '
          'Aqui B não precisa empatar com A: só precisa pagar o próprio custo.', '',
          '| | Prudente | Provável |', '|---|---|---|',
          f"| Retorno de A | R$ {fmt(a['prudente'])} | R$ {fmt(a['provavel'])} |",
          f"| Retorno de A + B se B não tiver efeito | R$ {fmt(a['prudente'] - b_custo)} | R$ {fmt(a['provavel'] - b_custo)} |", '',
          f'Para se pagar, B precisa evitar **{fmt(pagar)}** desligamentos além dos que A já evita ({fmt(100 * pagar / desligam)}% dos {fmt(desligam)}): '
          f"{fmt(N_WHATSAPP * rc.CUSTO['whatsapp'] / valor_medio)} pelo WhatsApp (R$ {fmt(N_WHATSAPP * rc.CUSTO['whatsapp'])}) e "
          f"{fmt(N_CS * rc.CUSTO['cs'] / valor_medio)} pelo CS (R$ {fmt(N_CS * rc.CUSTO['cs'])}). O CS é a parte cara. "
          'O efeito extra dos dois canais nunca foi medido. No teste da D-069, com 1.200 WhatsApps, o custo do WhatsApp é R$ 480.']
    L += ['', 'Referência: na campanha de agosto, o desafio por push e e-mail reduziu a saída em cerca de 36% '
          'nos mensais ativos e 34% nos anuais (`saidas/nota_corte.md`, D-069).', '',
          '## Proposta para o Slide 3', '',
          'Apresentar A e B como as duas opções; a recomendação (Slide 4) é seguir A e testar B numa parte pequena, '
          'com grupo controle.', '',
          '## Limites', '',
          '- A nota do modelo é usada como probabilidade. Se ela superestimar o risco, B precisa de um efeito ainda maior.',
          '- No teste de 31/07 (grupo controle), os 10% de maior nota tinham nota de cerca de 30% ou mais, mas 22,7% desligaram (`saidas/nota_corte.md`).',
          '- O retorno de A vem de um efeito medido por segmento em uma única campanha.',
          '- O custo da IA generativa para escrever as mensagens não está na tabela. Pela D-074, '
          'é de cerca de R$ 66 por mês com variantes de texto e revisão automática, sem contar as horas de revisão humana: '
          'não muda a comparação.']
    (RAIZ / 'saidas' / 'caminho_ab.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
