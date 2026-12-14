"""App da Vitaliza (atividade 4.5): consulta de um assinante.

Mostra, em três passos, a nota de risco (modelo), a ação (régua) e a mensagem
para a persona, e pode pedir à IA um texto novo, já revisado.
As regras vêm de src/servico.py, o mesmo código da API (api/main.py).

Rodar, da raiz do projeto:
    .venv\\Scripts\\marimo.exe run app\\app.py
O texto novo pela IA precisa de ANTHROPIC_API_KEY no ambiente ou no .env.
"""
import marimo

__generated_with = "0.26.1"
app = marimo.App(width="medium", app_title="Vitaliza · consulta de assinante")


@app.cell
def _():
    import html
    import os
    import sys
    from pathlib import Path

    import marimo as mo
    from dotenv import load_dotenv

    RAIZ = Path(__file__).resolve().parents[1]
    load_dotenv(RAIZ / ".env")  # a chave da API, se estiver no .env (fora do git)
    sys.path.insert(0, str(RAIZ / "src"))
    import servico
    return html, mo, os, servico


@app.cell
def _(mo, servico):
    with mo.status.spinner("Carregando a base de 30/09/2026..."):
        base = servico.base()

    def pct(x, casas=1):
        return f"{x * 100:.{casas}f}%".replace(".", ",")

    def milhar(n):
        return f"{n:,}".replace(",", ".")

    PERSONA_CURTA = {"novato": "novato", "atleta": "atleta", "rua_leve": "corredor de rua",
                     "casa": "treina em casa", "parados": "parado"}
    # um exemplo de cada situação, do maior risco para o menor
    _casos = [("whatsapp", p, f"Risco alto · WhatsApp · {PERSONA_CURTA[p]}") for p in ("novato", "atleta", "rua_leve", "casa")]
    _casos += [("push_email", "rua_leve", "Risco médio · push e e-mail · corredor de rua"),
               ("nao_acordar", None, "Parou de treinar · não contatar"),
               ("recuperacao", None, "Já desligou a renovação · recuperação"),
               ("sai_antes", None, "Já desligou e sai antes de 02/11 · nenhuma ação")]
    exemplos = {}
    for _cam, _per, _rot in _casos:
        _itens = servico.listar(_cam, _per, limite=1)["itens"]
        if _itens:
            exemplos[_rot] = _itens[0]["user_id"]
    return PERSONA_CURTA, base, exemplos, milhar, pct


@app.cell
def _(exemplos, mo):
    escolha = mo.ui.dropdown(options=exemplos, value=next(iter(exemplos)), label="Escolha um exemplo")
    digitado = mo.ui.text(placeholder="ex.: u_e77deaa7", label="ou digite o código do assinante")
    mo.vstack([
        mo.md("# Vitaliza · consulta de assinante\n"
              "Para cada assinante ativo em 30/09/2026: **qual o risco** de sair, **o que fazer** e **o que dizer**."),
        mo.hstack([escolha, digitado], justify="start", gap=2, wrap=True),
    ])
    return digitado, escolha


@app.cell
def _(base, digitado, escolha, mo, servico):
    uid = digitado.value.strip() or escolha.value
    mo.stop(uid not in base.index,
            mo.callout(mo.md(f"`{uid}` não está entre os 14.753 assinantes ativos de 30/09/2026."), kind="warn"))
    ficha = servico.consultar(uid)
    return ficha, uid


@app.cell
def _(PERSONA_CURTA, ficha, milhar, mo, pct, uid):
    r, f, a = ficha["risco"], ficha["perfil"], ficha["acao"]
    COR = {"alto": "success", "medio": "info", "recuperacao": "warn", "nao_contatar": "danger", "nenhuma": "neutral"}

    if r["nota"] is None:
        _risco = mo.stat(label="1 · Risco", value="sem nota", caption="já desligou a renovação", bordered=True)
        _frase_risco = "já desligou a renovação"
    else:
        _casas = 2 if pct(r["nota"]) == pct(r["nota_corte"]) else 1
        _risco = mo.stat(label="1 · Risco de sair em 60 dias", value=pct(r["nota"], _casas),
                         caption=f"{milhar(r['posicao'])}º de {milhar(r['total_com_nota'])} · WhatsApp a partir de {pct(r['nota_corte'], _casas)}",
                         bordered=True)
        _frase_risco = f"risco de {pct(r['nota'], _casas)}, o {milhar(r['posicao'])}º maior"
    _perfil = mo.stat(label="Perfil", value=PERSONA_CURTA.get(f["persona"], "sem persona").capitalize(),
                      caption=f"plano {f['plano']} · {f['semanas_de_casa']} semanas de casa", bordered=True)
    _acao = mo.stat(label="2 · O que fazer", value=a["resumo"], caption=" · ".join(a["decisoes"]), bordered=True)

    _sem = f["dias_desde_ultimo_treino"]
    detalhes = mo.accordion({
        "Dados do assinante": mo.md(
            f"- Persona: {f['persona_nome']}\n- Treino favorito: {f['tipo_treino_favorito'] or 'sem treino nos 90 dias'}\n"
            f"- Treinos nas últimas 4 semanas: {f['treinos_ultimas_4_semanas']} (nas 4 anteriores: {f['treinos_4_semanas_antes']})\n"
            f"- Dias desde o último treino: {'nunca treinou' if _sem is None else _sem}"),
    })
    mo.vstack([
        mo.md(f"## Assinante `{uid}`"),
        mo.callout(mo.md(f"### {a['resumo']}\n{PERSONA_CURTA.get(f['persona'], 'sem persona').capitalize()}, "
                         f"plano {f['plano']}, {_frase_risco}.\n\n**Por quê:** {a['motivo']}"), kind=COR[a["nivel"]]),
        mo.hstack([_risco, _perfil, _acao], widths="equal", gap=1, wrap=True),
        detalhes,
    ])
    return


@app.cell
def _(ficha, mo, servico):
    _canais = ficha["acao"]["canais"]
    mo.stop(not _canais, mo.md("## 3 · O que dizer\nNenhuma mensagem para este assinante: a ação dele não tem envio."))
    canal = mo.ui.radio(options={servico.CANAIS_NOME[c]: c for c in _canais}, value=servico.CANAIS_NOME[_canais[0]],
                        label="Canal", inline=True)
    gerar = mo.ui.run_button(label="Pedir um texto novo à IA (cerca de R$ 0,40)", kind="success")
    return canal, gerar


@app.cell
def _(html):
    FUNDO = {"whatsapp": "#dcf8c6", "push": "#eef2f7", "email": "#ffffff"}

    def balao(canal, titulo, texto, selo=None, cor_selo="#1f8c5a", fundo=None):
        """O texto como a pessoa veria: balão de WhatsApp, notificação de push ou e-mail."""
        t = f"<div style='font-weight:600;margin-bottom:4px'>{html.escape(titulo)}</div>" if titulo else ""
        s = (f"<div style='font-size:12px;font-weight:600;color:{cor_selo};margin-bottom:6px'>{html.escape(selo)}</div>"
             if selo else "")
        corpo = html.escape(texto or "").replace("\n", "<br>")
        return (f"<div style='max-width:420px;background:{fundo or FUNDO[canal]};border:1px solid #d5dbe3;border-radius:14px;"
                f"padding:12px 14px;line-height:1.45;color:#1b1f24;box-shadow:0 1px 2px rgba(0,0,0,.06)'>{s}{t}{corpo}</div>")
    return (balao,)


@app.cell
def _(balao, canal, gerar, mo, os, servico, uid):
    m = servico.mensagem(uid, canal.value)
    if m["texto"]:
        _msg = mo.Html(balao(canal.value, m["titulo"], m["texto"], f"Texto aprovado · variante {m['variante']}"))
    else:
        _msg = mo.md(f"_{m['observacao']}_")
    _sem_chave = not os.environ.get("ANTHROPIC_API_KEY")
    mo.vstack([
        mo.md("## 3 · O que dizer"),
        canal,
        _msg,
        mo.md("<small>[nome] é preenchido pelo CRM no envio. A IA nunca recebe a nota, o e-mail, a idade ou dado de saúde.</small>"),
        mo.md("_Para pedir um texto novo, defina ANTHROPIC_API_KEY e reabra o app._") if _sem_chave else gerar,
    ])
    return


@app.cell
def _(balao, canal, gerar, mo, servico, uid):
    mo.stop(not gerar.value)
    with mo.status.spinner("A IA está escrevendo e o revisor está conferindo (cerca de 1 minuto)..."):
        nova = servico.gerar_mensagem(uid, canal.value)
    _baloes, _notas = [], {}
    for _v in nova["variantes"]:
        _ok = _v["aprovada"]
        _baloes.append(mo.Html(balao(canal.value, _v["titulo"], _v["texto"],
                                     f"{'✔ Aprovado' if _ok else '✖ Reprovado'} pelo revisor · variante {_v['variante']}",
                                     "#1f8c5a" if _ok else "#c0392b", None if _ok else "#fdecea")))
        _probs = "".join(f"\n- {x}" for x in _v["problemas"] + _v["alertas_automaticos"]) or "\n- nenhum"
        _notas[f"Variante {_v['variante']}: notas do revisor"] = mo.md(
            " · ".join(f"{k} {n}" for k, n in _v["notas"].items()) + f"\n\nPontos levantados:{_probs}")
    mo.vstack([
        mo.md(f"### Textos novos · custo: R$ {nova['custo_reais']:.2f}".replace(".", ",")),
        mo.hstack(_baloes, gap=1, wrap=True, align="start"),
        mo.md("<small>Texto reprovado não vai ao cliente; o aprovado ainda passa pela pessoa do CRM antes do envio.</small>"),
        mo.accordion(_notas),
    ])
    return


@app.cell
def _(mo):
    mo.md(r"""
    ---
    <small>Outros sistemas (CRM, disparador) consultam o mesmo resultado pela API: veja `docs/api.md`.</small>
    """)
    return


if __name__ == "__main__":
    app.run()
