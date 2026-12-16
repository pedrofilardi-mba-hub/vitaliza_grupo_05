"""HISTÓRICO: não roda mais e não alimenta o deck (D-068, D-075).
Hoje, a régua e o retorno vêm de src/regua_contato.py (D-061, régua única da D-068).
Este arquivo é da primeira régua (D-064 e D-065, 01/12/2026) e depende de src/uplift.py e src/ranking_risco.py,
que usam uma versão do modelo de churn que não está no repositório. Fica guardado como registro.

Regra de contato (objetivo 6) e retorno em reais (objetivo 7) para a base de 30/09/2026.

Uso, da raiz do projeto, depois de src/uplift.py e src/ranking_risco.py: python src/regra_contato.py
Gera saidas/regra_contato_2026-09-30.csv e saidas/retorno_acao.md.

Como funciona (decisões D-064 e D-065):
- O efeito de cada mensagem vem da campanha de 10/08, por plano e faixa de risco (saidas/uplift_campanha.csv),
  na medida `anunciou_saida` (renovação desligada ou cancelamento pelo site; é o alvo da D-053).
- Benefício de contatar = redução da chance de anunciar a saída × chance de a saída se concretizar × valor de manter o assinante.
  Se o efeito medido é de aumento (mensagem que "perturba"), o benefício é negativo e a pessoa não é contatada com ela.
- Cada pessoa recebe a mensagem de maior ganho líquido, ou nenhuma se nenhuma for positiva.
- Dois cenários: **central** (efeito estimado) e **prudente** (limite do intervalo de 95% menos favorável).
- Quem já anunciou a saída (D-052) fica fora: a campanha não mostra efeito sobre esse grupo.
- Todos os valores usam receita líquida (taxa da loja ou do meio de pagamento descontada) e o custo de servir de R$ 4,20 por mês.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
LIQ = {"app_store": 0.85, "google_play": 0.85, "web_cartao": 0.965, "web_pix": 0.9901}  # enunciado, seção 03
PRECO = {"mensal": 39.90, "anual": 299.90 / 12}  # receita bruta por mês (anual: anuidade dividida em 12)
CUSTO_SERVIR_MES = 4.20
MESES_VALOR = 3  # meses de margem de quem fica no mensal (D-065); sensibilidade abaixo
MESES_VALOR_ANUAL = 12  # no anual, quem fica paga uma renovação inteira (D-067)
CONVERSAO = {"mensal": 0.967, "anual": 0.836}  # parte de quem anuncia a saída que sai no fim do período pago (D-067)
CUSTO_OFERTA = {"mensal": 35.91, "anual": 25.00}  # cupom: 30% por 3 meses no mensal; 1 mês grátis no anual
CUSTO_EMAIL = 0.01  # push é desprezível (enunciado, seção 03)
CUSTO_WHATSAPP, TETO_WHATSAPP = 0.40, 1500
CUSTO_CS, TETO_CS = 18.00, 300
ORCAMENTO_MES = 40000
MENSAGENS = ["conteudo", "desafio", "cupom"]


def n0(x):
    """Número inteiro no formato brasileiro (ponto de milhar)."""
    return f"{x:,.0f}".replace(",", ".")


def n1(x, casas=1):
    """Número com vírgula decimal."""
    return f"{x:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def valor_de_manter(r, meses=MESES_VALOR):
    """Margem líquida de quem fica: `meses` meses no mensal e uma renovação (12 meses) no anual, sem taxa e sem custo de servir."""
    liquida = r["plano"].map(PRECO) * r["canal_cobranca"].map(LIQ)
    horizonte = np.where(r["plano"] == "anual", MESES_VALOR_ANUAL, meses)
    return horizonte * (liquida - CUSTO_SERVIR_MES)


def efeitos(uplift, clique):
    """Efeito (pp) por plano, faixa de risco e mensagem, no cenário central e no prudente."""
    u = uplift[(uplift.recorte == "plano_e_risco") & (uplift.medida == "anunciou_saida")].copy()
    u[["plano", "faixa"]] = u["valor"].str.split(" \\| ", expand=True)
    u = u[u.faixa.isin(["risco baixo", "risco médio", "risco alto"])]
    u["central_pp"] = u["efeito_pp"]
    u["prudente_pp"] = u["ic95_alto_pp"]  # o lado menos favorável do intervalo: pior caso plausível
    return u.set_index(["plano", "faixa", "mensagem"])[["central_pp", "prudente_pp"]], clique


def ganhos(base, ef, clique, cenario, meses=MESES_VALOR):
    """Ganho líquido esperado (R$) de cada mensagem para cada pessoa, no cenário escolhido."""
    v = valor_de_manter(base, meses)
    conv = base["plano"].map(CONVERSAO)
    saida = {}
    for m in MENSAGENS:
        pp = pd.Series([ef["central_pp"].get((p, f, m), np.nan) if cenario == "central" else ef["prudente_pp"].get((p, f, m), np.nan)
                        for p, f in zip(base["plano"], base["faixa"])], index=base.index)
        beneficio = -pp / 100 * conv * v
        custo = CUSTO_EMAIL + (base["plano"].map(CUSTO_OFERTA) * base["plano"].map(clique) if m == "cupom" else 0)
        saida[m] = (beneficio - custo).where(pp.notna())
    return pd.DataFrame(saida)


def resumo(base, g, escolha, rotulo):
    """Contatos, custos e ganho de uma estratégia. `escolha`: mensagem de cada pessoa (ou 'nenhuma')."""
    linhas = base.index[escolha != "nenhuma"]
    net = pd.Series([g.at[i, escolha[i]] for i in linhas], index=linhas) if len(linhas) else pd.Series(dtype=float)
    return {"estrategia": rotulo, "contatados": int(len(linhas)), "ganho_liquido_rs": float(net.sum())}


if __name__ == "__main__":
    sys.exit("Este arquivo é histórico (D-068, D-075) e não roda mais. "
             "Hoje, a régua e o retorno vêm de src/regua_contato.py (D-061, régua única da D-068).")
    sys.stdout.reconfigure(encoding="utf-8")
    uplift = pd.read_csv(RAIZ / "saidas" / "uplift_campanha.csv")
    camp = pd.read_parquet(RAIZ / "dados" / "processados" / "campanha_resultados.parquet")
    clique = camp[camp.grupo == "cupom"].groupby("plano").clicou.mean()  # proxy do resgate da oferta (limite superior do custo)
    ef, clique = efeitos(uplift, clique)

    rk = pd.read_csv(RAIZ / "saidas" / "ranking_risco_2026-09-30.csv")
    rk[["plano", "canal_cobranca", "grupo"]] = rk[["plano", "canal_cobranca", "grupo"]].astype(object)
    clique.index = clique.index.astype(object)
    modelo = rk[rk.grupo != "regra_a_parte"].copy()
    modelo["faixa"] = pd.qcut(modelo.risco_desligar_60d.rank(method="first"), 3, labels=["risco baixo", "risco médio", "risco alto"]).astype(str)
    modelo = modelo.reset_index(drop=True)

    res, escolhas = [], {}
    for cen in ["central", "prudente"]:
        g = ganhos(modelo, ef, clique, cen)
        melhor = g.max(axis=1)
        escolha = pd.Series(np.where(melhor > 0, g.idxmax(axis=1), "nenhuma"), index=modelo.index)
        escolhas[cen] = (g, escolha)
        res.append({**resumo(modelo, g, escolha, f"Regra: melhor mensagem por pessoa ({cen})"), "cenario": cen})
        for m in MENSAGENS:
            res.append({**resumo(modelo, g, pd.Series(m, index=modelo.index), f"Mandar '{m}' para todos ({cen})"), "cenario": cen})
    tabela = pd.DataFrame(res)

    g_c, esc_c = escolhas["central"]
    g_p, esc_p = escolhas["prudente"]
    cupons = (esc_c == "cupom")
    custo_cupom = float((modelo.loc[cupons, "plano"].map(CUSTO_OFERTA) * modelo.loc[cupons, "plano"].map(clique)).sum())
    custo_contato = CUSTO_EMAIL * int((esc_c != "nenhuma").sum())
    retidos = float(sum(-ef["central_pp"].get((p, f, m), 0) / 100 * CONVERSAO[p]
                        for p, f, m in zip(modelo.plano, modelo.faixa, esc_c) if m != "nenhuma"))

    # WhatsApp e atendimento: a campanha não testou esses canais, então só dá para dizer o que eles precisam render
    v = valor_de_manter(modelo)
    conv = modelo.plano.map(CONVERSAO)
    pot = (v * conv)  # R$ por ponto de probabilidade de saída evitada (1,0 = 100%)
    topo = modelo.assign(pot=pot, esc=esc_c).query("esc != 'nenhuma'").sort_values("pot", ascending=False)
    equil_wa = CUSTO_WHATSAPP / topo.pot.head(TETO_WHATSAPP) * 100
    equil_cs = CUSTO_CS / topo.pot.head(TETO_CS) * 100

    # sensibilidade ao horizonte do valor
    sens = []
    for meses in [1, 3, 6]:
        g = ganhos(modelo, ef, clique, "central", meses)
        e = pd.Series(np.where(g.max(axis=1) > 0, g.idxmax(axis=1), "nenhuma"), index=modelo.index)
        sens.append((meses, resumo(modelo, g, e, "")["ganho_liquido_rs"], int((e != "nenhuma").sum())))

    # saída
    saida = modelo[["user_id", "plano", "canal_cobranca", "faixa", "risco_desligar_60d"]].copy()
    saida["acao"] = esc_c.replace("nenhuma", "nao_contatar").values
    saida["canal_contato"] = np.where(esc_c == "nenhuma", "", "push+email")
    saida["ganho_central_rs"] = [g_c.at[i, m] if m != "nenhuma" else 0.0 for i, m in esc_c.items()]
    saida["acao_prudente"] = esc_p.replace("nenhuma", "nao_contatar").values
    saida["ganho_prudente_rs"] = [g_p.at[i, m] if m != "nenhuma" else 0.0 for i, m in esc_p.items()]
    anun = rk[rk.grupo == "regra_a_parte"][["user_id", "plano", "canal_cobranca"]].assign(acao="regra_a_parte", canal_contato="",
                                                                                        ganho_central_rs=0.0, acao_prudente="regra_a_parte", ganho_prudente_rs=0.0)
    final = pd.concat([saida.drop(columns=["faixa", "risco_desligar_60d"]).assign(faixa_risco=saida.faixa, risco=saida.risco_desligar_60d),
                       anun], ignore_index=True)
    final.round(4).to_csv(RAIZ / "saidas" / "regra_contato_2026-09-30.csv", index=False)

    n = len(modelo)
    L = ["# Regra de contato e retorno da ação (objetivos 6 e 7)\n",
         "Gerado por `src/regra_contato.py`. Base: 30/09/2026, 12.503 assinantes no modelo (D-052) + 2.250 na regra à parte. "
         "Efeito das mensagens medido na campanha de 10/08 (`saidas/uplift_campanha.md`), na medida `anunciou_saida`. "
         "Valores em receita **líquida** e **só o efeito incremental** do contato. **Não inclui o custo de IA generativa** (objetivos 5 e 8), "
         "que sai do mesmo orçamento.\n",
         "## Premissas\n",
         f"- Valor de manter um assinante: {MESES_VALOR} meses de margem no mensal e uma renovação inteira no anual (D-067), em receita líquida da loja ou do meio de pagamento menos R$ 4,20 por mês de custo de servir. Mensal da loja: R$ {n1(MESES_VALOR*(39.90*0.85-4.2),2)}; anual da loja: R$ {n1(MESES_VALOR_ANUAL*(299.90/12*0.85-4.2),2)}.",
         f"- Parte de quem anuncia a saída que de fato sai quando o período pago acaba: mensal {n1(100*CONVERSAO['mensal'])}%, anual {n1(100*CONVERSAO['anual'])}% (D-067, `src/conversao_desligamento.py`). No anual, a renovação preservada só é cobrada meses depois.",
         f"- Cupom: custo de R$ {n1(CUSTO_OFERTA['mensal'],2)} (mensal) ou R$ {n1(CUSTO_OFERTA['anual'],2)} (anual) vezes a taxa de clique do grupo cupom na campanha "
         f"(mensal {n1(100*clique['mensal'])}%, anual {n1(100*clique['anual'])}%), usada como limite superior do resgate. Desafio e conteúdo não têm custo direto. E-mail: R$ 0,01; push: desprezível.",
         "- **Central**: efeito estimado de cada mensagem. **Prudente**: o limite do intervalo de 95% menos favorável, para não apostar num acaso.\n",
         "## Retorno de uma rodada de contatos, comparado a não fazer nada\n",
         "| Estratégia | Cenário | Contatados | Ganho líquido (R$) |", "|---|---|---|---|"]
    for _, r in tabela.iterrows():
        L.append(f"| {r.estrategia.split(' (')[0]} | {r.cenario} | {r.contatados:,} | {r.ganho_liquido_rs:,.0f} |".replace(",", "."))
    L += ["", "Ganho líquido = benefício de reter (receita líquida que deixa de se perder) menos o custo de contato e de oferta. "
          "Mensagens que aumentam a saída em algum perfil têm ganho negativo nele.\n",
          "## O que a regra manda fazer (cenário central)\n", "| Ação | Pessoas | Ganho líquido (R$) |", "|---|---|---|"]
    for a, sub in saida.groupby("acao"):
        L.append(f"| {a} | {len(sub):,} | {sub.ganho_central_rs.sum():,.0f} |".replace(",", "."))
    L.append(f"| regra à parte (saída já anunciada) | {n0(len(anun))} | 0 |")
    L += ["", "Por plano e faixa de risco:\n", "| Plano | Faixa | Ação mais frequente | Pessoas |", "|---|---|---|---|"]
    for (p, f), sub in saida.groupby(["plano", "faixa"]):
        vc = sub.acao.value_counts()
        L.append(f"| {p} | {f} | {vc.index[0]} ({vc.iloc[0] / len(sub):.0%}) | {len(sub):,} |".replace(",", "."))
    L += ["", "## Cabe no orçamento de CRM?\n",
          f"- Custo da rodada (cenário central): contatos R$ {n0(custo_contato)} + ofertas R$ {n0(custo_cupom)} = **R$ {n0(custo_contato + custo_cupom)}**, "
          f"contra o orçamento de R$ {n0(ORCAMENTO_MES)} por mês. Esse total ainda não inclui o custo de IA nem o de WhatsApp e CS.",
          f"- Assinantes retidos pela regra (efeito esperado): cerca de **{n0(retidos)}** até o fim do período pago, entre {n0(int((esc_c != 'nenhuma').sum()))} contatados.",
          "", "## WhatsApp e atendimento (CS): o que eles precisam render\n",
          "A campanha de agosto só usou push e e-mail. **Não existe medida do efeito do WhatsApp nem do CS**, então não dá para dizer quanto eles retêm. "
          "O que dá para calcular é o quanto cada um precisaria **a mais** que o push+e-mail para pagar o próprio custo, nas pessoas de maior valor:\n",
          "| Canal | Teto/mês | Custo por contato | Efeito extra mínimo para empatar (pp de saída evitada) |", "|---|---|---|---|",
          f"| WhatsApp | {n0(TETO_WHATSAPP)} | R$ {n1(CUSTO_WHATSAPP,2)} | cerca de {n1(equil_wa.median())} |",
          f"| CS (ligação/chat) | {TETO_CS} | R$ {n1(CUSTO_CS,2)} | cerca de {n1(equil_cs.median())} |",
          "", "Leitura: o WhatsApp só precisa de um efeito extra pequeno para compensar, então vale testar. O CS exige um efeito extra grande, "
          "então só se justifica para quem tem valor alto e se um teste mostrar isso.\n",
          "## Sensibilidade ao horizonte do valor de manter (cenário central)\n", "| Meses de margem no mensal (anual fixo em 1 renovação) | Ganho líquido (R$) | Contatados |", "|---|---|---|"]
    for meses, ganho, nc in sens:
        L.append(f"| {meses} | {ganho:,.0f} | {nc:,} |".replace(",", "."))
    L += ["", "## Limites e cuidados\n",
          "- O efeito vem de **uma campanha, medida em 51 dias**, e de recortes (plano × faixa de risco) com 150 a 800 pessoas por grupo. "
          "Escolher o melhor de três mensagens em cada recorte tende a superestimar o ganho; por isso o cenário prudente.",
          "- A campanha mostra que **mensagem pode aumentar a saída**: entre os anuais de risco baixo, o conteúdo e o cupom aumentaram o anúncio de saída em +4 e +7 pontos. "
          "Nesse perfil a regra manda **não contatar** com essas mensagens.",
          "- Entre quem já tinha anunciado a saída, nenhuma mensagem reduziu a saída em agosto. A regra à parte precisa de um teste próprio antes de entrar na conta.",
          "- O retorno é uma **estimativa** e não foi confrontado com o que aconteceu de 01/10 a 29/11 (os dados terminam em 30/09). "
          "Para isso, a próxima campanha deve guardar um grupo de controle."]
    (RAIZ / "saidas" / "retorno_acao.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
