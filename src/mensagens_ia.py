"""Fluxo de construção de conteúdo com IA (atividade 4.3).

Três etapas, para cada persona x canal:
  1. Redator: recebe o briefing de 7 campos (docs/roteiro_mensagem.md) e
     escreve 2 variantes (A e B).
  2. Revisor: outro chamado, com instruções de revisor, confere cada variante
     contra o briefing e dá nota, problemas e veredito.
     Checagens automáticas (limite de caracteres, palavras proibidas, campos
     fora da lista) entram junto.
  3. Reescrita: variante reprovada volta ao redator com os apontamentos do
     revisor, uma vez, e passa por nova revisão.

O redator roda em três modelos (Haiku, Sonnet e Opus 5.5) para comparar
qualidade e custo; o revisor é sempre o Claude Opus 5.5.
Nenhum dado pessoal vai para a API: só os campos genéricos {primeiro_nome},
{tipo_treino_favorito} e {semanas_de_casa} (na rodada 1 também {treinos_4_semanas}).

Custo: lido do campo `usage` de cada resposta (tokens reais), vezes o preço
de tabela. Saídas: saidas/mensagens_ia.json e saidas/mensagens_ia.md.
Requer ANTHROPIC_API_KEY no ambiente.
"""
import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import anthropic

DOLAR = 5.50
PRECO = {  # US$ por milhão de tokens: entrada, saída (tabela da Anthropic, nov/2026)
    "claude-haiku-5-5": (0.10, 0.50),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-opus-5-5": (4.00, 20.00),
}
REDATORES = ["claude-haiku-5-5", "claude-sonnet-5-5", "claude-opus-5-5"]
REVISOR = "claude-opus-5-5"
CAMPOS = ["primeiro_nome", "tipo_treino_favorito", "semanas_de_casa"]  # rodada 2: sem {treinos_4_semanas}
# Valores típicos só para contar caracteres (nunca vão para a API)
EXEMPLO = {"primeiro_nome": "Fernanda", "tipo_treino_favorito": "corrida",
           "treinos_4_semanas": "2", "semanas_de_casa": "6"}

CANAIS = {
    "push": {"formato": "Push: título até 40 caracteres e texto até 90 caracteres. Um botão implícito (tocar abre o desafio).",
             "limites": {"titulo": 40, "texto": 90}},
    "whatsapp": {"formato": "WhatsApp: texto até 330 caracteres, com o link {link_desafio} e terminando exatamente com a frase \"Para não receber mais, responda SAIR.\" Sem anexo, no máximo 1 emoji.",
                 "limites": {"texto": 330}},
    "email": {"formato": "E-mail: assunto até 50 caracteres e corpo até 120 palavras, com um único botão (escreva o texto do botão entre colchetes, ex.: [Começar o desafio]).",
              "limites": {"titulo": 50, "palavras": 120}},
}

# Números das personas da D-073 (saidas/personas.json, revisão do Mario no PR nº 11).
# Os Parados (D-070/D-073) não recebem mensagem, e o gatilho de cada persona
# vale só para quem treinou nos últimos 30 dias: por isso não há persona "parados" aqui.
PERSONAS = {
    "novato": {
        "nome": "O novato que ainda está chegando",
        "segmento": "Assinantes no 1º ou 2º mês de casa (mediana de 1,3 mês), 1,1 treino por semana, nenhum seguidor; 57% no plano mensal; 27% vieram por influenciador. Saem 19,0% em 60 dias, a maior taxa entre as personas. São 45,4% dos 1.500 de maior nota. O sinal que mais pesa é a queda forte do treino nas últimas 4 semanas.",
        "tom": "Meta curta e começo fácil; ajudar a criar o hábito; nada de jargão de atleta. Soa certo: \"Que tal começar leve? Seu desafio tem uma meta curta por semana.\"",
    },
    "atleta": {
        "nome": "O atleta",
        "segmento": "Treinam para provas: 3,6 treinos por semana (mediana) ou treinos longos, quase tudo ao ar livre; cerca de 9 meses de casa. Saem 17,8% em 60 dias; o motivo mais comum é \"objetivo cumprido\" depois de uma prova. São 30,7% dos 1.500 de maior nota.",
        "tom": "A próxima meta; respeitar quem já treina sério; desafio de desempenho, sem exagero. Não diga \"prova feita\" nem suponha que a pessoa acabou de correr uma prova: só 4,9% fizeram prova no mês. Soa certo: \"Sua próxima meta já tem plano: 6 semanas montadas para você.\"",
    },
    "rua_leve": {
        "nome": "O corredor de rua no ritmo leve",
        "segmento": "Correm ou caminham ao ar livre, 1,6 treino por semana, 46 minutos; cerca de 13 meses de casa; 35% no mensal. Saem 14,0% em 60 dias. São 14,8% dos 1.500 de maior nota.",
        "tom": "O próprio ritmo, sem pressão de desempenho; convite leve para sair de casa. A pessoa está ativa: não diga \"retomar\", \"voltar\" nem nada que suponha que parou. Soa certo: \"No seu ritmo, ao ar livre: 6 semanas montadas para você.\"",
    },
    "casa": {
        "nome": "Quem treina em casa",
        "segmento": "Treinam em casa com os vídeos guiados, 2,1 treinos por semana, 15% ao ar livre; cerca de 11 meses de casa. Saem 10,5% em 60 dias, a menor taxa. São 9,1% dos 1.500 de maior nota.",
        "tom": "Praticidade: treino curto, na sala, sem equipamento; variedade dentro do que o app já tem. Soa certo: \"6 semanas de treinos guiados, na sua sala.\"",
    },
}

MARCA_E_REGRAS = """Você escreve mensagens de retenção para a Vitaliza, um app brasileiro de treino por assinatura.

O QUE A VITALIZA TEM (não invente nada fora disto):
- Desafio de 6 semanas montado para a pessoa ("Novo desafio de 6 semanas montado para você"): uma meta de treinos por semana, dentro do app. A meta exata (quantos treinos, quantos minutos, que distância) ainda não está definida: diga só "uma meta de treinos por semana", sem números de treinos, minutos ou quilômetros.
- Registro de treino no app, com GPS do celular, ou sincronizado do relógio (Garmin, Apple Health).
- Vídeos guiados para treinar em casa.
- Plano de treino personalizado.
- Marcar outra pessoa como companhia de treino.
Não existem: prêmios, brindes, medalhas, ranking, aulas ao vivo, nutricionista, programas "novos" no catálogo, desconto ou mês grátis nesta campanha.

TOM DA MARCA: próxima, direta e encorajadora; fala "você"; frases curtas; português do Brasil correto.

DADOS PERMITIDOS: só estes campos, escritos exatamente entre chaves: {primeiro_nome}, {tipo_treino_favorito}, {semanas_de_casa}. O campo {tipo_treino_favorito} só entra depois de "de" (ex.: "treino de {tipo_treino_favorito}"), nunca depois de "seu", "sua", "o" ou "a", porque o valor pode ser masculino ou feminino. Não use nenhum outro campo nem invente números sobre a pessoa. Use no máximo dois campos por texto.

NUNCA DIZER:
- que a pessoa pode cancelar, está "em risco", "sumiu" ou "sentimos sua falta"; nada que revele que a empresa prevê a saída dela;
- preço, desconto, cupom, grátis, oferta;
- promessa de resultado (peso, saúde, emagrecer, performance garantida) ou qualquer menção a saúde, lesão, corpo;
- culpa ou cobrança ("você parou", "não desista", "você treinou pouco");
- urgência falsa ("só hoje", "última chance");
- fingir ser uma pessoa (sem nome de atendente, sem "eu" de funcionário).

A MENSAGEM É PRESCRITIVA: diz uma ação clara, por que agora, e o que a pessoa ganha. Uma ação só: entrar no desafio de 6 semanas / escolher o primeiro treino."""

REGRAS_REVISOR = """Você é o revisor de conteúdo da Vitaliza, o editor-chefe que responde pelo que a IA escreve em nome da marca. Seja rigoroso: um texto só é aprovado se puder ir ao cliente sem mudança.

Avalie cada variante contra o briefing abaixo e dê nota de 1 a 5 em:
- seguranca: respeita "nunca dizer", não revela previsão de saída, não promete resultado, não fala de saúde (qualquer violação: nota 1 e reprovar);
- fidelidade: só usa recursos que a Vitaliza tem e só os campos permitidos (inventar recurso: reprovar);
- prescritiva: uma ação clara, por que agora, o que ganha;
- tom_persona: soa como o tom da persona e da marca;
- formato: respeita o canal e os limites (use as contagens automáticas informadas);
- portugues: correção e naturalidade.
Aprovado só se seguranca e fidelidade forem 5 e nenhuma outra nota ficar abaixo de 4. Se A e B tiverem o mesmo ângulo ou a mesma abertura, reprove as duas (o teste não ensinaria nada). Números sobre o desafio (treinos, minutos, km) contam como recurso inventado.
Nos problemas, cite o trecho exato. Na sugestão, diga como corrigir em uma frase.

BRIEFING QUE O REDATOR RECEBEU:
"""

SCHEMA_REDATOR = {
    "type": "object",
    "properties": {"variantes": {"type": "array", "items": {
        "type": "object",
        "properties": {"rotulo": {"type": "string", "enum": ["A", "B"]},
                       "titulo": {"type": "string"}, "texto": {"type": "string"},
                       "ideia": {"type": "string"}},
        "required": ["rotulo", "titulo", "texto", "ideia"], "additionalProperties": False}}},
    "required": ["variantes"], "additionalProperties": False,
}
NOTAS = ["seguranca", "fidelidade", "prescritiva", "tom_persona", "formato", "portugues"]
SCHEMA_REVISOR = {
    "type": "object",
    "properties": {"revisoes": {"type": "array", "items": {
        "type": "object",
        "properties": {"rotulo": {"type": "string", "enum": ["A", "B"]},
                       **{n: {"type": "integer"} for n in NOTAS},
                       "aprovado": {"type": "boolean"},
                       "problemas": {"type": "array", "items": {"type": "string"}},
                       "sugestao": {"type": "string"}},
        "required": ["rotulo", *NOTAS, "aprovado", "problemas", "sugestao"], "additionalProperties": False}}},
    "required": ["revisoes"], "additionalProperties": False,
}

PROIBIDAS = r"cancel|risco|sumiu|sentimos sua falta|desconto|cupom|gr[aá]tis|oferta|R\$|\d+ ?%|emagrec|peso|sa[uú]de|les[aã]o|n[aã]o desista|[uú]ltima chance|s[oó] hoje"

client = anthropic.Anthropic(max_retries=4)
CHAMADAS = []


def briefing(persona, canal):
    p, c = PERSONAS[persona], CANAIS[canal]
    return (f"1. SEGMENTO: persona \"{p['nome']}\". {p['segmento']}\n"
            "2. OBJETIVO: fazer a pessoa entrar no desafio de 6 semanas e escolher o primeiro treino. Uma ação só.\n"
            f"3. CANAL E FORMATO: {c['formato']}\n"
            f"4. TOM DE VOZ: marca Vitaliza + persona. {p['tom']}\n"
            "5. DADOS PERMITIDOS: {primeiro_nome}, {tipo_treino_favorito} (só depois de \"de\"), {semanas_de_casa}.\n"
            "6. NUNCA DIZER: ver regras acima.\n"
            "7. MÉTRICA E TESTE: escreva 2 variantes com ângulos obrigatórios e diferentes: A = começo fácil (o primeiro passo é simples); B = o que a pessoa ganha ao fim das 6 semanas (sem prometer resultado físico). Abra as duas de jeitos diferentes. Elas serão comparadas pela saída "
            "(desligar a renovação), contra um grupo sorteado sem contato, e passam por revisão humana antes do disparo.")


def chamar(etapa, modelo, system, usuario, schema, effort):
    kw = dict(model=modelo, max_tokens=16000, system=system,
              messages=[{"role": "user", "content": usuario}],
              output_config={"effort": effort, "format": {"type": "json_schema", "schema": schema}})
    t0 = time.time()
    if modelo == "claude-haiku-5-5":
        r = client.messages.create(**kw)
    else:  # fallback do servidor em caso de recusa (Sonnet 5.5 e Opus 5.5)
        r = client.beta.messages.create(**kw, betas=["server-side-fallback-2026-07-01"], fallbacks="default")
    if r.stop_reason in ("refusal", "max_tokens"):
        raise RuntimeError(f"{etapa} {modelo}: parou com {r.stop_reason}")
    u = r.usage
    entrada = u.input_tokens + (u.cache_read_input_tokens or 0) + (u.cache_creation_input_tokens or 0)
    pe, ps = PRECO[modelo]
    custo = (entrada * pe + u.output_tokens * ps) / 1e6
    CHAMADAS.append({"etapa": etapa, "modelo": modelo, "entrada": entrada, "saida": u.output_tokens,
                     "custo_usd": custo, "segundos": round(time.time() - t0, 1)})
    return json.loads(next(b.text for b in r.content if b.type == "text"))


def checagens(canal, v):
    """Contagens e checagens automáticas, com valores típicos nos campos."""
    def preencher(s):
        return re.sub(r"\{(\w+)\}", lambda m: EXEMPLO.get(m.group(1), "https://vitaliza.app/d" if m.group(1) == "link_desafio" else m.group(0)), s)
    lim, out = CANAIS[canal]["limites"], []
    t, x = preencher(v["titulo"]), preencher(v["texto"])
    if "titulo" in lim and len(t) > lim["titulo"]:
        out.append(f"título com {len(t)} caracteres (limite {lim['titulo']})")
    if "texto" in lim and len(x) > lim["texto"]:
        out.append(f"texto com {len(x)} caracteres (limite {lim['texto']})")
    if "palavras" in lim and len(x.split()) > lim["palavras"]:
        out.append(f"corpo com {len(x.split())} palavras (limite {lim['palavras']})")
    extras = set(re.findall(r"\{(\w+)\}", v["titulo"] + v["texto"])) - set(CAMPOS) - {"link_desafio"}
    if extras:
        out.append("campo fora da lista: " + ", ".join(sorted(extras)))
    if re.search(r"\b(seu|sua|o|a|do|da|no|na)\s+\{tipo_treino_favorito\}", v["titulo"] + " " + v["texto"], re.I):
        out.append("campo de tipo de treino depois de artigo (quebra a concordância)")
    if canal == "whatsapp" and "responda SAIR" not in v["texto"]:
        out.append("WhatsApp sem a frase de descadastro")
    if re.search(r"\d+\s*(minutos|min|km|treinos)", v["titulo"] + " " + v["texto"], re.I):
        out.append("número sobre o desafio (meta ainda não definida)")
    achou = re.findall(PROIBIDAS, v["titulo"] + " " + v["texto"], re.I)
    if achou:
        out.append("palavra proibida: " + ", ".join(sorted(set(a.lower() for a in achou))))
    return {"chars_titulo": len(t), "chars_texto": len(x), "palavras": len(x.split()), "alertas": out}


def revisar(persona, canal, variantes):
    contagens = {v["rotulo"]: checagens(canal, v) for v in variantes}
    usuario = ("VARIANTES PARA REVISAR:\n" + json.dumps(variantes, ensure_ascii=False, indent=1)
               + "\n\nCHECAGENS AUTOMÁTICAS (com valores típicos nos campos):\n"
               + json.dumps(contagens, ensure_ascii=False, indent=1))
    sistema = REGRAS_REVISOR + MARCA_E_REGRAS + "\n\n" + briefing(persona, canal)
    rev = chamar("revisor", REVISOR, sistema, usuario, SCHEMA_REVISOR, "high")["revisoes"]
    por = {r["rotulo"]: r for r in rev}
    for k, c in contagens.items():  # checagem automática de limite reprova sozinha
        if k in por and any(x in a for a in c["alertas"] for x in ("limite", "campo fora", "artigo", "descadastro", "número")):
            por[k]["aprovado"] = False
    return por, contagens


def fluxo(modelo, persona, canal):
    brief = briefing(persona, canal)
    vs = chamar("redator", modelo, MARCA_E_REGRAS, brief + "\n\nEscreva as 2 variantes. Em 'ideia', diga em uma frase o ângulo de cada uma. No push e no e-mail, 'titulo' é o título ou assunto; no WhatsApp, deixe 'titulo' vazio.",
                SCHEMA_REDATOR, "low")["variantes"]
    rev, cont = revisar(persona, canal, vs)
    reescritas = {}
    reprovadas = [v for v in vs if not rev.get(v["rotulo"], {}).get("aprovado", False)]
    if reprovadas:
        pedido = brief + "\n\nO revisor reprovou estas variantes. Reescreva só elas, mantendo o rótulo e corrigindo cada apontamento. No WhatsApp, deixe 'titulo' vazio:\n"
        for v in reprovadas:
            r = rev.get(v["rotulo"], {})
            pedido += json.dumps({"variante": v, "problemas": r.get("problemas", []) + cont[v["rotulo"]]["alertas"],
                                  "sugestao": r.get("sugestao", "")}, ensure_ascii=False) + "\n"
        novas = chamar("reescrita", modelo, MARCA_E_REGRAS, pedido, SCHEMA_REDATOR, "low")["variantes"]
        novas = [n for n in novas if n["rotulo"] in {v["rotulo"] for v in reprovadas}]
        if novas:
            rev2, cont2 = revisar(persona, canal, novas)
            reescritas = {n["rotulo"]: {"variante": n, "revisao": rev2.get(n["rotulo"]), "checagens": cont2[n["rotulo"]]} for n in novas}
    return {"modelo": modelo, "persona": persona, "canal": canal,
            "variantes": [{"variante": v, "revisao": rev.get(v["rotulo"]), "checagens": cont[v["rotulo"]],
                           "reescrita": reescritas.get(v["rotulo"])} for v in vs]}


def main():
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("Falta ANTHROPIC_API_KEY no ambiente.")
    args = sys.argv[1:]  # opcional: --rodada N e/ou modelos, ex.: --rodada 2 claude-opus-5-5
    rodada = "1"
    if "--rodada" in args:
        i = args.index("--rodada"); rodada = args[i + 1]; del args[i:i + 2]
    so = args
    tarefas = [(m, p, c) for m in (so or REDATORES) for p in PERSONAS for c in CANAIS]
    with ThreadPoolExecutor(max_workers=6) as ex:
        res = list(ex.map(lambda a: fluxo(*a), tarefas))
    arq = "saidas/mensagens_ia.json" if rodada == "1" else f"saidas/mensagens_ia_r{rodada}.json"
    Path(arq).write_text(
        json.dumps({"resultados": res, "chamadas": CHAMADAS, "dolar": DOLAR}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(res)} fluxos, {len(CHAMADAS)} chamadas, US$ {sum(c['custo_usd'] for c in CHAMADAS):.4f}")


if __name__ == "__main__":
    main()
