"""HISTÓRICO: não roda mais e não alimenta o deck (D-068, D-075).
Hoje, o ranking de risco vem de src/modelo_churn.py, que grava dados/processados/score_2026-09-30.parquet (D-060).
Este arquivo é da primeira régua (D-064 e D-065, 01/12/2026) e usa uma versão do modelo de churn
que não está no repositório (modelo_churn.base_do_corte, LightGBM). Fica guardado como registro.

Ranking de risco em 30/09/2026 com o gabarito da D-053 e a separação da D-052.

Uso, da raiz do projeto (depois de src/limpeza.py): python src/ranking_risco.py
Gera saidas/ranking_risco_2026-09-30.csv (só user_id e risco; sem e-mail nem nascimento).

- Quem já anunciou a saída (D-052) não entra no modelo: vai para a regra à parte, marcado em `grupo`.
- Quem ainda não anunciou recebe `risco_desligar_60d`: probabilidade de desligar a renovação ou cancelar
  pelo site entre 01/10 e 29/11/2026 (D-053). Modelo: LightGBM, o de melhor resultado em saidas/metricas_churn.md.
- Treino nos cortes 28/02, 31/03, 30/04 e 31/05, os mesmos do cenário principal de src/modelo_churn.py.
  Todas as janelas de 60 dias fecham antes da campanha de 10/08, então o efeito da campanha não entra no alvo.
"""
import sys
from pathlib import Path

import pandas as pd

import dimensoes as dm
import modelo_churn as mc

RAIZ = Path(__file__).resolve().parent.parent
CORTE = "2026-09-30"
CORTES_TREINO = ["2026-02-28", "2026-03-31", "2026-04-30", "2026-05-31"]
ORCAMENTO_WHATSAPP = 1500  # contatos de WhatsApp por mês (enunciado, seção 03)


if __name__ == "__main__":
    sys.exit("Este arquivo é histórico (D-068, D-075) e não roda mais. "
             "Hoje, o ranking de risco vem de src/modelo_churn.py, que grava dados/processados/score_2026-09-30.parquet (D-060).")
    sys.stdout.reconfigure(encoding="utf-8")
    d = dm.Dados()
    treino = pd.concat([mc.base_do_corte(d, c) for c in CORTES_TREINO], ignore_index=True)
    x_tr = mc.matriz(treino)
    modelo = mc.modelos()["LightGBM (boosting)"].fit(x_tr, treino["desligou_60d"].values)

    atual = dm.montar(d, CORTE)
    cortesia = set(d.ass.loc[d.ass["plano_atual"] == "cortesia", "user_id"]) if hasattr(d, "ass") else set()
    atual = atual[~atual["user_id"].isin(cortesia)].copy()
    modelo_df = atual[~atual["saida_anunciada"]].copy()
    regra_df = atual[atual["saida_anunciada"]].copy()

    modelo_df["risco_desligar_60d"] = modelo.predict_proba(mc.matriz(modelo_df, x_tr.columns))[:, 1].round(4)
    modelo_df = modelo_df.sort_values("risco_desligar_60d", ascending=False).reset_index(drop=True)
    modelo_df["posicao"] = modelo_df.index + 1
    modelo_df["grupo"] = "modelo"
    modelo_df.loc[modelo_df["posicao"] <= ORCAMENTO_WHATSAPP, "grupo"] = "modelo_top_1500"
    regra_df["grupo"] = "regra_a_parte"

    colunas = ["user_id", "grupo", "posicao", "risco_desligar_60d", "plano", "canal_cobranca"]
    saida = pd.concat([modelo_df, regra_df], ignore_index=True)[colunas]
    destino = RAIZ / "saidas" / f"ranking_risco_{CORTE}.csv"
    saida.to_csv(destino, index=False)
    print(f"{len(modelo_df)} no modelo + {len(regra_df)} na regra à parte -> {destino.relative_to(RAIZ)}")
    print(f"risco médio no modelo {modelo_df['risco_desligar_60d'].mean():.1%}; "
          f"desligamentos esperados nos {ORCAMENTO_WHATSAPP} primeiros: {modelo_df['risco_desligar_60d'].head(ORCAMENTO_WHATSAPP).sum():.0f}")
