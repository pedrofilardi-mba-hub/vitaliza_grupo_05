"""Por que o AUC do exemplo da Aula 8 (0,883) é maior que o nosso (0,693)?

Roda o mesmo XGBoost mudando uma diferença de cada vez em relação ao exemplo do professor:
(a) medir no teste inteiro em vez de só no grupo controle; (b) sortear treino e teste na mesma
data (31/07) em vez de testar no futuro; (c) manter quem já tinha anunciado a saída (D-052), com o
sinal "já anunciou" visível ao modelo e contado como saída. Resultado em saidas/modelo_churn.md.
Não grava nada. Uso: .venv/Scripts/python.exe src/comparar_auc_aula.py
"""
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split

warnings.filterwarnings('ignore')
sys.path.insert(0, str(Path(__file__).resolve().parent))
import modelo_churn as mc  # noqa: E402

sys.stdout.reconfigure(encoding='utf-8')
des=mc.desligamentos()
def b(d, tirar):
    x=pd.read_parquet(mc.PROC/f'base_corte_{d}.parquet'); T=pd.Timestamp(d+' 23:59:59')
    x['churn']=(x.user_id.isin(des[(des>T)&(des<=T+pd.Timedelta(days=60))].index)|x.saida_anunciada).astype(int)
    return x[~x.saida_anunciada].reset_index(drop=True) if tirar else x.reset_index(drop=True)
camp=pd.read_parquet(mc.PROC/'campanha_ago26.parquet').set_index('user_id').grupo
def roda(tirar, futuro, so_ctrl, rotulo):
    tr=pd.concat([b(c,tirar) for c in mc.CORTES_TREINO],ignore_index=True); te=b('2026-07-31',tirar)
    if not futuro:
        tr,te=train_test_split(te,test_size=0.3,random_state=0,stratify=te.churn); tr=tr.reset_index(drop=True); te=te.reset_index(drop=True)
    Xtr,Xte=mc.matriz(tr,te)
    if not tirar:  # deixa o sinal "já anunciou" visível como no exemplo
        Xtr['ja_anunciou']=tr.saida_anunciada.astype(float).values; Xte['ja_anunciou']=te.saida_anunciada.astype(float).values
    m=mc.modelos()['XGBoost']; m.fit(Xtr,tr.churn); s=m.predict_proba(Xte)[:,1]
    msk=te.user_id.map(camp).eq('controle').values if so_ctrl else np.ones(len(te),bool)
    print(f'{rotulo:62s} AUC {roc_auc_score(te.churn.values[msk],s[msk]):.3f}  (n={msk.sum()}, taxa {te.churn.values[msk].mean():.1%})',flush=True)
roda(True,True,True,'1. Nosso (sem anunciados, teste no futuro, só controle)')
roda(True,True,False,'2. + medir no teste inteiro')
roda(True,False,False,'3. + sortear treino e teste na mesma data')
roda(False,True,True,'4. Nosso, mas COM quem já anunciou a saída')
roda(False,False,False,'5. Jeito do professor (com anunciados, sorteio, teste inteiro)')
