"""App da Vitaliza (atividade 4.5): escolhe um assinante e mostra, juntas,
a nota de risco (modelo), a ação (régua) e a mensagem escrita para a persona.

Rodar, da raiz do projeto:
    .venv\\Scripts\\marimo.exe run app\\app.py
A mensagem nova pela IA precisa de ANTHROPIC_API_KEY no ambiente ou no .env;
sem a chave, o app mostra a variante já aprovada na rodada 2 (D-074).
A primeira geração demora mais: carregar a biblioteca da Anthropic leva
cerca de 30 segundos nesta máquina.
"""
import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium", app_title="Vitaliza · risco, ação e mensagem")


@app.cell
def _():
    import json
    import os
    import re
    import sys
    import zlib
    from pathlib import Path

    import marimo as mo

    from dotenv import load_dotenv

    RAIZ = Path(__file__).resolve().parents[1]
    load_dotenv(RAIZ / ".env")  # a chave da API, se estiver no .env (fora do git)
    sys.path.insert(0, str(RAIZ / "src"))
    import app_dados
    return RAIZ, app_dados, json, mo, os, re, zlib


@app.cell
def _(RAIZ, app_dados, json, mo):
    with mo.status.spinner("Carregando a base de 30/09/2026..."):
        base = app_dados.carregar().set_index("user_id")
    corte = app_dados.nota_corte()
    rodada2 = json.loads((RAIZ / "saidas" / "mensagens_ia_r2.json").read_text(encoding="utf-8"))["resultados"]

    def aprovadas(persona, canal):
        """Variantes aprovadas na rodada 2 (a reescrita, quando houve)."""
        out = []
        for r in rodada2:
            if r["persona"] != persona or r["canal"] != canal:
                continue
            for v in r["variantes"]:
                final = v["reescrita"] or v
                if (final.get("revisao") or {}).get("aprovado"):
                    out.append(final["variante"])
        return out
    return aprovadas, base, corte


@app.cell
def _(base):
    # um exemplo por caminho e persona, para a lista
    rotulo_caminho = {"whatsapp": "WhatsApp + push e e-mail", "push_email": "push e e-mail",
                      "nao_acordar": "não acordar", "recuperacao": "régua de recuperação",
                      "recuperacao_nao_acordar": "recuperação, sem contato", "sai_antes": "sai antes de 02/11"}
    nome_persona = {"novato": "Novato", "atleta": "Atleta", "rua_leve": "Rua no ritmo leve",
                    "casa": "Treino em casa", "parados": "Parados"}
    ex = (base.reset_index().sort_values("score", ascending=False)
          .groupby(["caminho", "persona"], dropna=False).head(1))
    exemplos = {f"{nome_persona.get(r.persona, 'sem persona')} · {rotulo_caminho[r.caminho]} ({r.user_id})": r.user_id
                for r in ex.itertuples()}
    exemplos = dict(sorted(exemplos.items()))
    return exemplos, nome_persona


@app.cell
def _(exemplos, mo):
    escolha = mo.ui.dropdown(options=exemplos, value=next(iter(exemplos)), label="Exemplo")
    digitado = mo.ui.text(placeholder="ou digite um user_id, ex.: u_e77deaa7", label="Assinante", full_width=True)
    mo.vstack([
        mo.md("# Vitaliza · quem vai sair, o que fazer e o que dizer\n"
              "Base de 30/09/2026. Escolha um assinante: o app junta a **nota de risco** do modelo, a **ação** da régua "
              "e a **mensagem** escrita pela IA para a persona dele."),
        mo.hstack([escolha, digitado], widths=[1, 1]),
    ])
    return digitado, escolha


@app.cell
def _(base, digitado, escolha, mo):
    uid = digitado.value.strip() or escolha.value
    mo.stop(uid not in base.index, mo.callout(mo.md(f"`{uid}` não está entre os 14.753 pagantes ativos de 30/09."), kind="warn"))
    p = base.loc[uid]
    return p, uid


@app.cell
def _(corte, mo, nome_persona, p, uid):
    import pandas as pd

    def pct(x, casas=1):
        return f"{x * 100:.{casas}f}%".replace(".", ",")

    if pd.isna(p.score):
        risco = mo.md(f"### Risco\n**Sem nota.** Já desligou a renovação: fica fora do modelo, numa regra à parte (D-052).")
    else:
        acima = "acima" if p.score >= corte else "abaixo"
        posicao = f"{int(p.posicao):,}".replace(",", ".")
        casas = 2 if pct(p.score) == pct(corte) else 1  # perto do corte, mostra a diferença
        risco = mo.md(f"### Risco\n# {pct(p.score, casas)}\nchance de desligar a renovação em 60 dias. "
                      f"Posição {posicao} de 12.503; {acima} da nota de corte de {pct(corte, casas)} (D-069).")
    ACAO = {
        "whatsapp": ("Desafio de 6 semanas por push e e-mail, mais WhatsApp", "Está entre os 1.500 de maior nota. Entra no sorteio do teste: 4 em cada 5 recebem o WhatsApp, 1 fica de controle (D-069, D-072). Sem cupom.", "success"),
        "push_email": ("Desafio de 6 semanas por push e e-mail", "Ativo abaixo da nota de corte: o canal barato, para todos (D-061, D-068). Sem cupom. 1 em cada 10 ativos é sorteado para não receber nada, para medir o efeito (D-072).", "info"),
        "nao_acordar": ("Não acordar: nenhum contato", "Está há mais de 30 dias sem treinar. Em agosto, a mensagem fez esse grupo sair mais: 30,4% com mensagem contra 7,7% sem (D-061).", "danger"),
        "recuperacao": ("Régua de recuperação", "Já desligou a renovação e ainda paga em 02/11. Entra nos testes de resgate das semanas 1 a 3; a oferta vencedora segue (D-072).", "warn"),
        "recuperacao_nao_acordar": ("Régua de recuperação, mas sem contato", "Já desligou a renovação e está há mais de 30 dias sem treinar: mesma regra do \"não acordar\" (D-072).", "danger"),
        "sai_antes": ("Nenhuma ação", "Já desligou a renovação e para de pagar antes do início, em 02/11 (D-072).", "neutral"),
    }
    titulo, porque, tipo = ACAO[p.caminho]
    acao = mo.callout(mo.md(f"### Ação\n**{titulo}**\n\n{porque}"), kind=tipo)
    persona_txt = nome_persona.get(p.persona, "sem persona")
    treino = p.tipo_treino_favorito if isinstance(p.tipo_treino_favorito, str) else "sem treino nos 90 dias"
    dados = mo.md(f"### Quem é\n**{persona_txt}** · plano {p.plano}\n\n"
                  f"- {int(p.semanas_de_casa)} semanas de casa\n- treino favorito: {treino}\n"
                  f"- treinos nas últimas 4 semanas: {int(p.treinos_4s)} (antes: {int(p.treinos_4s_anteriores)})\n"
                  f"- dias desde o último treino: {'nunca treinou' if pd.isna(p.dias_desde_ultimo_treino) else int(p.dias_desde_ultimo_treino)}")
    mo.vstack([mo.md(f"## Assinante `{uid}`"), mo.hstack([risco, dados, acao], widths=[1, 1, 1.3], align="start")])
    return pct, treino


@app.cell
def _(mo, p):
    canais = {"whatsapp": ["whatsapp", "push", "email"], "push_email": ["push", "email"]}.get(p.caminho, [])
    mo.stop(not canais or p.persona not in ("novato", "atleta", "rua_leve", "casa"),
            mo.md("## Mensagem\nNenhuma mensagem da IA para este assinante: o caminho dele não tem o desafio."))
    canal = mo.ui.radio(options={"WhatsApp": "whatsapp", "Push": "push", "E-mail": "email"} if "whatsapp" in canais
                        else {"Push": "push", "E-mail": "email"}, value="WhatsApp" if "whatsapp" in canais else "Push",
                        label="Canal", inline=True)
    gerar = mo.ui.run_button(label="Escrever uma versão nova com a IA (cerca de R$ 0,40)", kind="success")
    return canal, gerar


@app.cell
def _(aprovadas, canal, mo, p, re, treino, uid, zlib):
    def preencher(s):
        valores = {"primeiro_nome": "[nome]",
                   "tipo_treino_favorito": treino if treino != "sem treino nos 90 dias" else "treino",
                   "semanas_de_casa": str(int(p.semanas_de_casa)), "link_desafio": "vitaliza.app/desafio"}
        return re.sub(r"\{(\w+)\}", lambda m: valores.get(m.group(1), m.group(0)), s)

    def cartao(v, canal_):
        t = f"**{preencher(v['titulo'])}**\n\n" if v.get("titulo") else ""
        return mo.md(t + preencher(v["texto"]).replace("\n", "\n\n"))

    vs = aprovadas(p.persona, canal.value)
    # a variante (A ou B) é sorteada pelo user_id: sempre a mesma para a mesma pessoa
    v = vs[zlib.crc32(uid.encode()) % len(vs)] if vs else None
    aprovada = (mo.vstack([mo.md(f"**Variante {v['rotulo']}, aprovada pelo revisor na rodada 2** (D-074)"), cartao(v, canal.value),
                           mo.md(f"<small>Ângulo: {v['ideia']}</small>")])
                if v else mo.md("Nenhuma variante aprovada para esta persona neste canal na rodada 2: o CRM escreve o texto fixo."))
    return aprovada, cartao


@app.cell
def _(aprovada, canal, gerar, mo, os):
    sem_chave = not os.environ.get("ANTHROPIC_API_KEY")
    mo.vstack([
        mo.md("## Mensagem"),
        canal,
        mo.callout(aprovada, kind="neutral"),
        mo.md("<small>O [nome] é inserido pelo CRM no disparo: a base não tem nome.</small>"),
        mo.md("A IA recebe só a persona, o canal e os campos `{primeiro_nome}`, `{tipo_treino_favorito}` e `{semanas_de_casa}`; "
              "os valores entram aqui, no app. Nunca vão para a IA a nota, o e-mail, a idade ou dado de saúde."),
        mo.md("_Para gerar uma versão nova, defina ANTHROPIC_API_KEY no ambiente e reabra o app._") if sem_chave else gerar,
    ])
    return (sem_chave,)


@app.cell
def _(canal, cartao, gerar, mo, p, sem_chave):
    mo.stop(sem_chave or not gerar.value)
    with mo.status.spinner("Carregando a biblioteca da Anthropic..."):
        import mensagens_ia as ia  # importação demorada: só quando a pessoa pede uma versão nova
    antes = len(ia.CHAMADAS)
    with mo.status.spinner("Redator escrevendo e revisor conferindo (cerca de 1 minuto)..."):
        brief = ia.briefing(p.persona, canal.value)
        nova = ia.chamar("redator", "claude-opus-5-5", ia.MARCA_E_REGRAS,
                         brief + "\n\nEscreva as 2 variantes. Em 'ideia', diga em uma frase o ângulo de cada uma. "
                         "No push e no e-mail, 'titulo' é o título ou assunto; no WhatsApp, deixe 'titulo' vazio.",
                         ia.SCHEMA_REDATOR, "low")["variantes"]
        rev, cont = ia.revisar(p.persona, canal.value, nova)
    custo = sum(c["custo_usd"] for c in ia.CHAMADAS[antes:]) * ia.DOLAR
    blocos = []
    for _v in nova:
        _r, _c = rev.get(_v["rotulo"], {}), cont[_v["rotulo"]]
        _notas = " · ".join(f"{k} {_r.get(k, '–')}" for k in ia.NOTAS)
        _alertas = "; ".join(_c["alertas"]) or "nenhum"
        _problemas = "".join(f"\n- {x}" for x in _r.get("problemas", []))
        blocos.append(mo.callout(mo.vstack([
            mo.md(f"**Variante {_v['rotulo']}** · {'aprovada' if _r.get('aprovado') else 'reprovada'} pelo revisor"),
            cartao(_v, canal.value),
            mo.md(f"<small>Notas: {_notas}<br>Checagens automáticas: {_alertas}{_problemas}</small>")]),
            kind="success" if _r.get("aprovado") else "danger"))
    mo.vstack([mo.md(f"### Versão nova pela IA · custo desta geração: R$ {custo:.2f}".replace(".", ",")),
               mo.md("_O [nome] é inserido pelo CRM no disparo: a base não tem nome._"),
               mo.md("Redator Claude Opus 5.5 + checagens automáticas + revisor Claude Opus 5.5. Texto reprovado não vai ao cliente; "
                     "aprovado ainda passa pela pessoa do CRM antes do disparo."),
               *blocos])
    return


if __name__ == "__main__":
    app.run()
