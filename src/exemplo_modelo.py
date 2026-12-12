r"""Exemplo para aprender: o modelo de churn do grupo, passo a passo, com explicação na tela.

É uma versão comentada de src/modelo_churn.py (decisões D-059 e D-060). Usa a mesma base, as mesmas
regras e os mesmos modelos, mas mostra cada passo e o que ele quer dizer. Não grava nada: só imprime.
Leva de 1 a 3 minutos.

Uso, da raiz do projeto:
    Windows:      .venv\Scripts\python.exe src\exemplo_modelo.py
    Mac ou Linux: .venv/bin/python src/exemplo_modelo.py
"""
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings('ignore')
sys.path.insert(0, str(Path(__file__).resolve().parent))
import modelo_churn as mc  # noqa: E402

try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass


def titulo(n, texto):
    print('\n' + '=' * 78 + f'\nPASSO {n} · {texto}\n' + '=' * 78)


def br(x, casas=1):
    return f'{x:,.{casas}f}'.replace(',', 'X').replace('.', ',').replace('X', '.')


def main():
    t0 = time.time()

    titulo(1, 'A pergunta')
    print('Quem vai DESLIGAR A RENOVAÇÃO (ou cancelar pelo site) nos próximos 60 dias? (D-053)\n'
          'Quem já desligou fica de fora: isso já sabemos, não precisa de modelo (D-052).\n'
          'Exemplo: se a Ana desligou a renovação em 15/09, ela não entra na lista de 30/09;\n'
          'o modelo tenta achar quem AINDA NÃO desligou, mas vai desligar.')

    titulo(2, 'As "fotos" da base')
    print('Uma foto é a base num dia: uma linha por assinante, com o que se sabia ATÉ aquele dia\n'
          '(plano, tempo de casa, treinos, posts, chamados...). Nada do futuro entra na foto.')
    des = mc.desligamentos()
    fotos = {c: mc.base(c, des) for c in mc.CORTES_TREINO}
    for c, b in fotos.items():
        print(f'  foto de {c}: {br(len(b), 0)} assinantes · {br(100 * b.churn.mean())}% desligaram nos 60 dias seguintes')
    tr = pd.concat(fotos.values(), ignore_index=True)
    te = mc.base('2026-07-31', des)
    print(f'\nTREINO: as 5 fotos juntas = {br(len(tr), 0)} linhas. É o "livro de exercícios resolvidos": o modelo vê\n'
          f'as respostas (quem saiu) e aprende o padrão.')
    print(f'TESTE: a foto de 31/07 = {br(len(te), 0)} assinantes, um período que o modelo NUNCA viu.\n'
          'É a "prova": medimos se o padrão aprendido vale para o futuro.')

    titulo(3, 'O teste limpo: só quem não recebeu mensagem em agosto')
    camp = pd.read_parquet(mc.PROC / 'campanha_ago26.parquet').set_index('user_id').grupo
    ctrl = te.user_id.map(camp).eq('controle').values
    yc = te.churn.values[ctrl]
    print('Em 10/08 a Vitaliza mandou mensagens para 3/4 da base. A mensagem MUDOU quem saiu\n'
          '(exemplo: quem estava parado e recebeu mensagem saiu muito mais). Para medir o modelo\n'
          'sem essa interferência, a prova usa só o grupo controle, que não recebeu nada.')
    print(f'  grupo controle: {br(int(ctrl.sum()), 0)} assinantes, {int(yc.sum())} desligaram ({br(100 * yc.mean())}%).')

    titulo(4, 'Transformar a base em números')
    Xtr, Xte = mc.matriz(tr, te)
    print(f'O modelo só entende números. Cada categoria vira uma coluna 0/1 (exemplo: plano_mensal = 1).\n'
          f'Ficaram {Xtr.shape[1]} colunas. Saíram:\n'
          '  · idade e sexo (LGPD: não são critério de decisão);\n'
          '  · "afetado pelo reajuste" e "versão do app": explicavam um momento que não se repetiu (D-060).')

    titulo(5, 'Treinar e comparar 4 jeitos de ordenar os assinantes')
    print('  · CHUTE: ordenar por dias sem treinar. É a régua de quem não tem modelo.\n'
          '  · REGRESSÃO LOGÍSTICA: soma pesos (ex.: mensal +, tempo de casa −). Simples e fácil de explicar.\n'
          '  · RANDOM FOREST: 500 árvores de perguntas ("é mensal? treinou nas últimas 2 semanas?"), cada uma\n'
          '    vendo um pedaço dos dados; a nota é a média dos votos.\n'
          '  · XGBOOST: árvores em sequência, cada nova corrigindo os erros das anteriores.\n')
    notas = {'Chute (dias sem treinar)': te.dias_desde_ultimo_treino.fillna(999).values}
    for nome, m in mc.modelos().items():
        print(f'  treinando {nome}...', flush=True)
        m.fit(Xtr, tr.churn)
        notas[nome] = m.predict_proba(Xte)[:, 1]
        if nome == 'XGBoost':
            xgb = m

    titulo(6, 'A prova: quem acertou mais?')
    print('Duas medidas:\n'
          '  · AUC: sorteie uma pessoa que saiu e uma que ficou. AUC é a chance de o modelo dar nota maior\n'
          '    para quem saiu. 0,50 = moeda; 1,00 = perfeito.\n'
          '  · TOP 10%: se contatarmos os 10% de nota mais alta (≈ o WhatsApp do mês), quantos desses\n'
          '    iam mesmo sair? "Lift" = quantas vezes melhor que contatar ao acaso.\n')
    print(f'  {"Jeito de ordenar":28s} {"AUC":>6s} {"Top 10%: pegos":>16s} {"Precisão":>9s} {"Lift":>5s}')
    res = {}
    for nome, s in notas.items():
        r = mc.medir(yc, s[ctrl]); res[nome] = r; t = r['top10']
        print(f'  {nome:28s} {br(r["auc"], 3):>6s} {str(t["pegos"]) + " de " + str(t["contatos"]):>16s} '
              f'{br(100 * t["precisao"])+"%":>9s} {br(t["lift"], 2):>5s}')
    print('\nLeitura: o chute é quase uma moeda. Os três modelos acham cerca do DOBRO de quem sai do que\n'
          'o acaso. No topo, a diferença entre eles (66 a 70 pessoas) cabe no ruído do teste; o XGBoost\n'
          'foi escolhido porque ganha no AUC e no PR-AUC (outra medida que olha o topo da lista).')

    titulo(7, 'A matriz de confusão do XGBoost (contatando os 10% do topo)')
    mz = res['XGBoost']['matriz']
    print(f'                         saiu de verdade   ficou de verdade\n'
          f'  marcado como risco     {mz["vp"]:>6d} (útil)     {mz["fp"]:>6d} (desperdício)\n'
          f'  não marcado            {mz["fn"]:>6d} (escapou)  {mz["vn"]:>6d}')
    print(f'\nDe cada 100 contatos, uns {round(100 * res["XGBoost"]["top10"]["precisao"])} vão para quem ia sair; ao acaso, seriam '
          f'{round(100 * yc.mean())}.\nMas escapa muita gente: {mz["fn"]} de {mz["vp"] + mz["fn"]} que desligaram ficaram fora dos 10% contatados.\n'
          'Contatar só o topo é uma escolha de orçamento: pegamos os casos mais prováveis, não todos.')

    titulo(8, 'O que mais pesa na nota do XGBoost')
    imp = pd.Series(xgb.feature_importances_, index=Xtr.columns).sort_values(ascending=False).head(8)
    for k, v in imp.items():
        print(f'  {k:40s} {br(100 * v / imp.sum())}% do peso entre as 8 primeiras')
    print('\nIsto diz o que o modelo usa, não o que CAUSA a saída. Exemplo: plano mensal pesa muito porque\n'
          'no mensal quem decide sair sai logo; no anual, só na renovação.')

    titulo(9, 'E depois?')
    print('A nota sozinha não decide nada. O modelo final (src/modelo_churn.py) treina de novo com a foto\n'
          'de 31/07 incluída e dá a nota de 30/09 para os 12.503 assinantes. A régua de contato junta essa\n'
          'nota com o efeito de cada mensagem medido em agosto (D-056) e com os custos do enunciado.\n'
          'Detalhes: docs/do_dado_ao_modelo.md, saidas/modelo_churn.md, DECISOES D-059 e D-060.')
    print(f'\nTempo total: {br(time.time() - t0, 0)} segundos.')


if __name__ == '__main__':
    main()
