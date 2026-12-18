"""HISTÓRICO: não roda mais e não alimenta o deck (D-068, D-075).
Hoje, o efeito da campanha vem de src/campanha.py (D-056).
Este arquivo é da primeira régua (D-064 e D-065, 01/12/2026) e usa uma versão do modelo de churn
que não está no repositório (modelo_churn.base_do_corte, LightGBM). Fica guardado como registro.

Efeito (uplift) de cada mensagem da campanha de 10/08/2026 sobre a saída (objetivo 6, D-038).

Uso, da raiz do projeto (depois de src/limpeza.py): python src/uplift.py
Gera saidas/uplift_campanha.csv e saidas/uplift_campanha.md.

Regra da D-038: compara cada grupo com o controle, com todos os sorteados (intenção de tratar), pela saída
medida nos eventos de 10/08 (10h) a 30/09, e não pela abertura nem pelo clique. Duas medidas:
  - saiu: assinatura encerrada no período (assinatura_expirada, chargeback ou reembolso);
  - anunciou_saida: renovação desligada (ou cancelamento pelo site) no período e não religada até 30/09,
    só entre quem ainda não tinha anunciado a saída até 09/08.
Efeito = taxa do grupo menos taxa do controle, em pontos percentuais; negativo é bom (menos saída).
O risco de cada pessoa é o de 31/07 (antes da campanha), com o modelo de src/modelo_churn.py treinado até 31/05.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import dimensoes as dm
import modelo_churn as mc

RAIZ = Path(__file__).resolve().parent.parent
INICIO = pd.Timestamp("2026-08-10 10:00:00")
FIM = pd.Timestamp("2026-09-30 23:59:59")
GRUPOS = ["conteudo", "desafio", "cupom"]
EVENTOS_SAIDA = ["assinatura_expirada", "chargeback", "reembolso"]
CORTES_TREINO_RISCO = ["2026-02-28", "2026-03-31", "2026-04-30", "2026-05-31"]
LOJA = ["app_store", "google_play"]


def resultados(d):
    """Uma linha por sorteado, com plano, canal, risco pré-campanha e as duas saídas."""
    c = d.camp.copy()
    b = dm.montar(d, "2026-08-09")
    a = d.ass.set_index("user_id")
    c["plano"] = c.user_id.map(b.set_index("user_id").plano).fillna(c.user_id.map(a.plano_atual))
    c["canal_cobranca"] = c.user_id.map(a.canal_cobranca)
    c["local_pagamento"] = np.where(c.canal_cobranca.isin(LOJA), "loja", "site")
    c["anunciada_antes"] = c.user_id.map(b.set_index("user_id").saida_anunciada).fillna(False).astype(bool)

    ev = d.ev[(d.ev.data_hora >= INICIO) & (d.ev.data_hora <= FIM)]
    c["saiu"] = c.user_id.isin(set(ev[ev.evento.isin(EVENTOS_SAIDA)].user_id)).astype(int)
    aviso = ev[ev.evento.isin(["renovacao_automatica_desligada", "renovacao_automatica_religada", "cancelamento_web"])]
    ultimo = aviso.sort_values("data_hora").groupby("user_id").evento.last()
    c["anunciou_saida"] = c.user_id.map(ultimo).isin(["renovacao_automatica_desligada", "cancelamento_web"]).astype(int)
    c.loc[c.anunciada_antes, "anunciou_saida"] = np.nan  # a medida só vale para quem ainda não tinha anunciado
    return c


def risco_pre_campanha(d, c):
    """Risco de desligar em 60 dias em 31/07 (modelo treinado até 31/05, janelas fechadas antes de 31/07)."""
    treino = pd.concat([mc.base_do_corte(d, k) for k in CORTES_TREINO_RISCO], ignore_index=True)
    x_tr = mc.matriz(treino)
    modelo = mc.modelos()["LightGBM (boosting)"].fit(x_tr, treino["desligou_60d"].values)
    tudo = dm.montar(d, "2026-07-31")
    anunciou = set(tudo.loc[tudo.saida_anunciada, "user_id"])
    b = tudo[~tudo.saida_anunciada].copy()
    b["risco"] = modelo.predict_proba(mc.matriz(b, x_tr.columns))[:, 1]
    r = c.user_id.map(b.set_index("user_id").risco)
    faixa = pd.qcut(r.rank(method="first"), 3, labels=["risco baixo", "risco médio", "risco alto"]).astype("object")
    faixa = faixa.where(r.notna(), np.where(c.user_id.isin(anunciou), "já anunciou a saída em 31/07", "assinou depois de 31/07"))
    return r, faixa


def efeito(df, medida):
    """Taxa de cada grupo, efeito contra o controle (pp) e intervalo de 95%."""
    x = df.dropna(subset=[medida])
    ctrl = x[x.grupo == "controle"][medida]
    linhas = []
    for g in GRUPOS:
        t = x[x.grupo == g][medida]
        if len(t) < 30 or len(ctrl) < 30:
            continue
        dif = t.mean() - ctrl.mean()
        ep = np.sqrt(t.mean() * (1 - t.mean()) / len(t) + ctrl.mean() * (1 - ctrl.mean()) / len(ctrl))
        linhas.append({"mensagem": g, "n_grupo": len(t), "n_controle": len(ctrl), "taxa_grupo": t.mean(),
                       "taxa_controle": ctrl.mean(), "efeito_pp": 100 * dif,
                       "ic95_baixo_pp": 100 * (dif - 1.96 * ep), "ic95_alto_pp": 100 * (dif + 1.96 * ep)})
    return linhas


def tabela(c):
    cortes = [("todos", c.assign(todos="todos"), "todos")]
    c = c.assign(plano_e_risco=c.plano.astype(str) + " | " + c.faixa_risco.astype(str))
    for col in ["plano", "local_pagamento", "faixa_risco", "plano_e_risco"]:
        cortes.append((col, c, col))
    saida = []
    for nome, df, col in cortes:
        for valor, sub in df.groupby(col):
            for medida in ["saiu", "anunciou_saida"]:
                for linha in efeito(sub, medida):
                    saida.append({"recorte": nome, "valor": valor, "medida": medida, **linha})
    return pd.DataFrame(saida)


def texto(t):
    L = ["# Efeito de cada mensagem da campanha de 10/08/2026\n",
         "Gerado por `src/uplift.py`. Regra da D-038: cada grupo contra o controle, com todos os sorteados, pela saída medida nos eventos "
         "de 10/08 a 30/09 (51 dias). Efeito em pontos percentuais; **negativo é bom** (menos saída). IC95 = intervalo de confiança de 95%; "
         "se ele inclui o zero, a diferença pode ser acaso.\n",
         "- **saiu**: assinatura encerrada no período.\n- **anunciou_saida**: renovação desligada ou cancelamento pelo site no período, "
         "entre quem ainda não tinha anunciado a saída até 09/08.\n"]
    for (recorte, valor), g in t.groupby(["recorte", "valor"], sort=False):
        L.append(f"\n## {recorte}: {valor}\n")
        L.append("| Medida | Mensagem | n grupo / controle | Taxa grupo | Taxa controle | Efeito (pp) | IC95 (pp) |")
        L.append("|---|---|---|---|---|---|---|")
        for _, r in g.iterrows():
            marca = "" if r.ic95_baixo_pp <= 0 <= r.ic95_alto_pp else " **◀**"
            L.append(f"| {r.medida} | {r.mensagem} | {r.n_grupo:,} / {r.n_controle:,} | {r.taxa_grupo:.1%} | {r.taxa_controle:.1%} | "
                     f"{r.efeito_pp:+.2f} | {r.ic95_baixo_pp:+.2f} a {r.ic95_alto_pp:+.2f}{marca} |".replace(",", "."))
    L.append("\n`◀` marca as diferenças em que o intervalo de 95% não inclui o zero.")
    return "\n".join(L)


if __name__ == "__main__":
    sys.exit("Este arquivo é histórico (D-068, D-075) e não roda mais. "
             "Hoje, o efeito da campanha vem de src/campanha.py (D-056).")
    sys.stdout.reconfigure(encoding="utf-8")
    d = dm.Dados()
    c = resultados(d)
    c["risco_pre"], c["faixa_risco"] = risco_pre_campanha(d, c)
    c["todos"] = "todos"
    t = tabela(c)
    t.to_csv(RAIZ / "saidas" / "uplift_campanha.csv", index=False)
    c.drop(columns=["todos"]).to_parquet(RAIZ / "dados" / "processados" / "campanha_resultados.parquet", index=False)
    md = texto(t)
    (RAIZ / "saidas" / "uplift_campanha.md").write_text(md + "\n", encoding="utf-8")
    print(md)
