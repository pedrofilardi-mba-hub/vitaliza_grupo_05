"""Tabela do app (atividade 4.5): uma linha por assinante pagante ativo em 30/09/2026.

Junta, para cada assinante, as três peças do sistema:
  - a nota de risco do modelo (D-059/D-060, score_2026-09-30.parquet);
  - a ação da régua (D-061/D-068), a nota de corte do WhatsApp (D-069) e a
    régua de recuperação de quem já desligou a renovação (D-052/D-072);
  - a persona (D-055/D-073), que dá o tom da mensagem (D-074).

Grava dados/processados/app_2026-09-30.parquet, que o app lê.
Não usa e-mail, data de nascimento nem nome: a base não tem nome, e o
{primeiro_nome} é inserido pelo CRM no disparo.
"""
import json
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
PROC = RAIZ / "dados" / "processados"
CORTE = pd.Timestamp("2026-09-30")

GRUPO_PERSONA = {"Novatos": "novato", "Intensos": "atleta", "Longões": "atleta",
                 "Rua no ritmo leve": "rua_leve", "Treino em casa": "casa", "Parados": "parados"}
NOME_TIPO = {"corrida": "corrida", "caminhada": "caminhada", "forca": "força", "funcional": "funcional",
             "yoga": "yoga", "hiit": "HIIT", "pedal": "pedal"}


def nota_corte():
    return json.loads((RAIZ / "saidas" / "nota_corte.json").read_text(encoding="utf-8"))["nota_corte"]


def tipo_favorito():
    """Tipo de treino mais frequente nos 90 dias até o corte (sem treinos inválidos)."""
    a = pd.read_parquet(PROC / "atividades.parquet", columns=["user_id", "inicio", "tipo", "duracao_invalida"])
    a = a[(a.inicio <= CORTE + pd.Timedelta(days=1)) & (a.inicio > CORTE - pd.Timedelta(days=90)) & ~a.duracao_invalida]
    return a.groupby("user_id").tipo.agg(lambda s: s.value_counts().index[0]).map(NOME_TIPO)


def montar():
    b = pd.read_parquet(PROC / "base_corte_2026-09-30.parquet",
                        columns=["user_id", "plano", "tempo_casa_meses", "saida_anunciada", "dias_ate_renovacao",
                                 "treinos_4s", "treinos_4s_anteriores", "queda_forte", "dias_desde_ultimo_treino"])
    s = pd.read_parquet(PROC / "score_2026-09-30.parquet")[["user_id", "score", "posicao"]]
    r = pd.read_parquet(PROC / "regua_2026-09-30.parquet")
    c = pd.read_parquet(PROC / "clusters_2026-09-30.parquet")[["user_id", "nome_grupo"]]
    d = (b.merge(s, on="user_id", how="left").merge(r, on="user_id", how="left")
          .merge(c, on="user_id", how="left"))
    d["tipo_treino_favorito"] = d.user_id.map(tipo_favorito())
    d["persona"] = d.nome_grupo.map(GRUPO_PERSONA)
    d["semanas_de_casa"] = (d.tempo_casa_meses * 30.4 / 7).round().astype("Int64")
    corte = nota_corte()

    def caminho(x):
        if x.saida_anunciada:  # regra à parte (D-052), régua de recuperação (D-072)
            if x.dias_ate_renovacao <= 32:  # para de pagar antes do início, em 02/11
                return "sai_antes"
            if pd.isna(x.dias_desde_ultimo_treino) or x.dias_desde_ultimo_treino > 30:
                return "recuperacao_nao_acordar"
            return "recuperacao"
        if x.acao == "não acordar: nenhum contato":
            return "nao_acordar"
        return "whatsapp" if x.score >= corte else "push_email"

    d["caminho"] = d.apply(caminho, axis=1)
    return d


ARQUIVO = PROC / "app_2026-09-30.parquet"


def carregar():
    """Lê a tabela pronta; se não existir, monta e grava (cerca de 10 segundos)."""
    if ARQUIVO.exists():
        return pd.read_parquet(ARQUIVO)
    d = montar()
    d.to_parquet(ARQUIVO, index=False)
    return d


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    d = montar()
    d.to_parquet(ARQUIVO, index=False)
    print(len(d), d.caminho.value_counts().to_dict())
    print(d[d.caminho == "whatsapp"].plano.value_counts().to_dict())
    print(d.persona.value_counts(dropna=False).to_dict())
    print(d.tipo_treino_favorito.isna().sum(), "sem tipo favorito")
