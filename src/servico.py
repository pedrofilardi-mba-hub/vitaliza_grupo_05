"""Serviço da Vitaliza: as regras que o app e a API usam, num lugar só.

Para cada assinante pagante ativo em 30/09/2026, responde:
  - o risco: a nota do modelo de churn (D-059/D-060) e a posição no ranking;
  - a ação: o caminho da régua (D-061/D-068/D-069/D-072);
  - a mensagem: a variante aprovada para a persona e o canal (D-073/D-074),
    ou uma versão nova escrita e revisada pela IA (custa cerca de R$ 0,40).

Tudo sai em dicionários simples (JSON), para o app mostrar e a API devolver
iguais. Nada aqui usa e-mail, data de nascimento ou nome: a base não tem nome,
e o {primeiro_nome} é inserido pelo CRM no disparo.
"""
import json
import re
import zlib
from functools import lru_cache

import pandas as pd

import app_dados

DATA_BASE = "2026-09-30"
PERSONAS = {"novato": "O novato que ainda está chegando", "atleta": "O atleta",
            "rua_leve": "O corredor de rua no ritmo leve", "casa": "Quem treina em casa",
            "parados": "Parados (grupo à parte, sem mensagem)"}
CANAIS_NOME = {"whatsapp": "WhatsApp", "push": "Push", "email": "E-mail"}

# um caminho por assinante: o que fazer, por quê e por quais canais
CAMINHOS = {
    "whatsapp": {
        "titulo": "Desafio de 6 semanas por WhatsApp, push e e-mail",
        "resumo": "Mandar WhatsApp",
        "motivo": "Está entre os 1.500 de maior risco. Entra no sorteio do teste: 4 em cada 5 recebem o WhatsApp, "
                  "1 fica de controle. Sem cupom.",
        "decisoes": ["D-069", "D-072"], "canais": ["whatsapp", "push", "email"], "nivel": "alto"},
    "push_email": {
        "titulo": "Desafio de 6 semanas por push e e-mail",
        "resumo": "Mandar push e e-mail",
        "motivo": "Abaixo da nota de corte do WhatsApp: recebe o canal barato, como todos os ativos. Sem cupom. "
                  "1 em cada 10 é sorteado para não receber nada, para medir o efeito.",
        "decisoes": ["D-061", "D-068", "D-072"], "canais": ["push", "email"], "nivel": "medio"},
    "nao_acordar": {
        "titulo": "Não acordar: nenhum contato",
        "resumo": "Não contatar",
        "motivo": "Está há mais de 30 dias sem treinar. Em agosto, a mensagem fez esse grupo sair mais: "
                  "30,4% com mensagem contra 7,7% sem.",
        "decisoes": ["D-061"], "canais": [], "nivel": "nao_contatar"},
    "recuperacao": {
        "titulo": "Régua de recuperação",
        "resumo": "Testes de resgate",
        "motivo": "Já desligou a renovação e ainda paga em 02/11. Entra nos testes de resgate das semanas 1 a 3; "
                  "a oferta vencedora segue.",
        "decisoes": ["D-052", "D-072"], "canais": [], "nivel": "recuperacao"},
    "recuperacao_nao_acordar": {
        "titulo": "Régua de recuperação, sem contato",
        "resumo": "Não contatar",
        "motivo": "Já desligou a renovação e está há mais de 30 dias sem treinar: mesma regra do \"não acordar\".",
        "decisoes": ["D-061", "D-072"], "canais": [], "nivel": "nao_contatar"},
    "sai_antes": {
        "titulo": "Nenhuma ação",
        "resumo": "Nenhuma ação",
        "motivo": "Já desligou a renovação e para de pagar antes do início do plano, em 02/11.",
        "decisoes": ["D-072"], "canais": [], "nivel": "nenhuma"},
}


class NaoEncontrado(KeyError):
    """O user_id não está entre os pagantes ativos de 30/09/2026."""


class SemMensagem(ValueError):
    """O caminho ou a persona do assinante não recebe mensagem nesse canal."""


@lru_cache(maxsize=1)
def base():
    return app_dados.carregar().set_index("user_id")


@lru_cache(maxsize=1)
def nota_corte():
    return float(app_dados.nota_corte())


@lru_cache(maxsize=1)
def _rodada2():
    arq = app_dados.RAIZ / "saidas" / "mensagens_ia_r2.json"
    return json.loads(arq.read_text(encoding="utf-8"))["resultados"]


def _int(x):
    return None if pd.isna(x) else int(x)


def _linha(user_id):
    b = base()
    if user_id not in b.index:
        raise NaoEncontrado(user_id)
    return b.loc[user_id]


def total_com_nota():
    return int(base().score.notna().sum())


def risco(p):
    if pd.isna(p.score):
        return {"nota": None, "posicao": None, "total_com_nota": total_com_nota(), "nota_corte": nota_corte(),
                "acima_do_corte": None,
                "explicacao": "Sem nota: já desligou a renovação, segue uma regra à parte (D-052)."}
    return {"nota": round(float(p.score), 4), "posicao": int(p.posicao), "total_com_nota": total_com_nota(),
            "nota_corte": round(nota_corte(), 4), "acima_do_corte": bool(p.score >= nota_corte()),
            "explicacao": "Chance de desligar a renovação nos 60 dias seguintes (modelo de churn, D-059)."}


def perfil(p):
    return {"persona": p.persona if isinstance(p.persona, str) else None,
            "persona_nome": PERSONAS.get(p.persona, "sem persona"),
            "plano": p.plano, "semanas_de_casa": _int(p.semanas_de_casa),
            "tipo_treino_favorito": p.tipo_treino_favorito if isinstance(p.tipo_treino_favorito, str) else None,
            "treinos_ultimas_4_semanas": _int(p.treinos_4s),
            "treinos_4_semanas_antes": _int(p.treinos_4s_anteriores),
            "dias_desde_ultimo_treino": _int(p.dias_desde_ultimo_treino)}


def canais_de(p):
    """Canais em que o assinante recebe a mensagem do desafio (vazio: sem mensagem)."""
    if p.persona not in ("novato", "atleta", "rua_leve", "casa"):
        return []
    return CAMINHOS[p.caminho]["canais"]


def acao(p):
    c = CAMINHOS[p.caminho]
    return {"caminho": p.caminho, "titulo": c["titulo"], "resumo": c["resumo"], "motivo": c["motivo"],
            "decisoes": c["decisoes"], "nivel": c["nivel"], "canais": canais_de(p)}


def preencher(texto, p):
    """Troca os campos do texto pelos valores do assinante; o nome fica para o CRM."""
    treino = p.tipo_treino_favorito if isinstance(p.tipo_treino_favorito, str) else "treino"
    valores = {"primeiro_nome": "[nome]", "tipo_treino_favorito": treino,
               "semanas_de_casa": str(_int(p.semanas_de_casa) or ""), "link_desafio": "vitaliza.app/desafio"}
    return re.sub(r"\{(\w+)\}", lambda m: valores.get(m.group(1), m.group(0)), texto or "")


def _aprovadas(persona, canal):
    out = []
    for r in _rodada2():
        if r["persona"] != persona or r["canal"] != canal:
            continue
        for v in r["variantes"]:
            final = v["reescrita"] or v
            if (final.get("revisao") or {}).get("aprovado"):
                out.append(final["variante"])
    return out


def _checar_canal(p, canal):
    canais = canais_de(p)
    if canal is None:
        canal = canais[0] if canais else None
    if canal not in canais:
        raise SemMensagem(f"o caminho '{p.caminho}' e a persona '{p.persona}' não recebem mensagem em '{canal}'"
                          if canal else f"o caminho '{p.caminho}' não recebe mensagem")
    return canal


def mensagem(user_id, canal=None):
    """Variante aprovada na rodada 2 (D-074). A variante A ou B é sorteada pelo user_id:
    sempre a mesma para a mesma pessoa."""
    p = _linha(user_id)
    canal = _checar_canal(p, canal)
    vs = _aprovadas(p.persona, canal)
    if not vs:
        return {"canal": canal, "origem": "texto_fixo_crm", "variante": None, "titulo": None, "texto": None,
                "observacao": "Nenhuma variante aprovada para esta persona neste canal: o CRM usa o texto fixo."}
    v = vs[zlib.crc32(user_id.encode()) % len(vs)]
    return {"canal": canal, "origem": "aprovada_rodada_2", "variante": v["rotulo"],
            "titulo": preencher(v.get("titulo"), p) or None, "texto": preencher(v["texto"], p),
            "angulo": v.get("ideia"),
            "observacao": "O [nome] é inserido pelo CRM no disparo: a base não tem nome."}


def consultar(user_id):
    """Ficha completa de um assinante: risco, perfil, ação e mensagem."""
    p = _linha(user_id)
    canais = canais_de(p)
    return {"user_id": user_id, "data_base": DATA_BASE, "risco": risco(p), "perfil": perfil(p), "acao": acao(p),
            "mensagem": mensagem(user_id, canais[0]) if canais else None}


def listar(caminho=None, persona=None, limite=50, pagina=1):
    """Assinantes em ordem de risco (maior primeiro), com filtro opcional."""
    b = base()
    if caminho:
        b = b[b.caminho == caminho]
    if persona:
        b = b[b.persona == persona]
    b = b.sort_values("score", ascending=False, na_position="last")
    ini = (pagina - 1) * limite
    itens = [{"user_id": uid, "nota": None if pd.isna(r.score) else round(float(r.score), 4),
              "posicao": _int(r.posicao), "persona": r.persona if isinstance(r.persona, str) else None,
              "plano": r.plano, "caminho": r.caminho}
             for uid, r in b.iloc[ini:ini + limite].iterrows()]
    return {"total": int(len(b)), "pagina": pagina, "limite": limite, "itens": itens}


def resumo():
    b = base()
    return {"data_base": DATA_BASE, "assinantes": int(len(b)), "nota_corte": round(nota_corte(), 4),
            "por_caminho": {k: int(v) for k, v in b.caminho.value_counts().items()},
            "por_persona": {(k if isinstance(k, str) else "sem_persona"): int(v)
                            for k, v in b.persona.value_counts(dropna=False).items()}}


def gerar_mensagem(user_id, canal=None):
    """Pede à IA 2 variantes novas e as passa pelo revisor (D-074). Custa cerca de R$ 0,40
    e leva cerca de 1 minuto. Precisa de ANTHROPIC_API_KEY. A IA recebe só a persona, o canal
    e os nomes dos campos; nunca a nota, o e-mail, a idade ou dado de saúde."""
    p = _linha(user_id)
    canal = _checar_canal(p, canal)
    import mensagens_ia as ia  # importação demorada: só quando alguém pede uma versão nova
    antes = len(ia.CHAMADAS)
    brief = ia.briefing(p.persona, canal)
    nova = ia.chamar("redator", "claude-opus-5-5", ia.MARCA_E_REGRAS,
                     brief + "\n\nEscreva as 2 variantes. Em 'ideia', diga em uma frase o ângulo de cada uma. "
                     "No push e no e-mail, 'titulo' é o título ou assunto; no WhatsApp, deixe 'titulo' vazio.",
                     ia.SCHEMA_REDATOR, "low")["variantes"]
    rev, cont = ia.revisar(p.persona, canal, nova)
    custo = sum(c["custo_usd"] for c in ia.CHAMADAS[antes:]) * ia.DOLAR
    variantes = []
    for v in nova:
        r, c = rev.get(v["rotulo"], {}), cont[v["rotulo"]]
        variantes.append({"variante": v["rotulo"], "aprovada": bool(r.get("aprovado")),
                          "titulo": preencher(v.get("titulo"), p) or None, "texto": preencher(v["texto"], p),
                          "angulo": v.get("ideia"), "notas": {k: r.get(k) for k in ia.NOTAS},
                          "problemas": r.get("problemas", []), "alertas_automaticos": c["alertas"]})
    return {"user_id": user_id, "canal": canal, "custo_reais": round(custo, 2), "variantes": variantes,
            "observacao": "Texto reprovado não vai ao cliente; o aprovado ainda passa pela pessoa do CRM antes do disparo."}
