"""Relatório do fluxo de mensagens (atividade 4.3): lê saidas/mensagens_ia.json
e grava saidas/mensagens_ia.md com custo real, aprovação e os textos finais."""
import json
import sys
from collections import defaultdict
from pathlib import Path

import mensagens_ia as m

ENTRADA = sys.argv[1] if len(sys.argv) > 1 else "saidas/mensagens_ia.json"
SAIDA_MD = ENTRADA.replace(".json", ".md")
d = json.loads(Path(ENTRADA).read_text(encoding="utf-8"))
res, cham, dolar = d["resultados"], d["chamadas"], d["dolar"]
NOME = {"claude-haiku-5-5": "Haiku 5.5", "claude-sonnet-5-5": "Sonnet 5.5", "claude-opus-5-5": "Opus 5.5"}
CANAL = {"push": "Push", "whatsapp": "WhatsApp", "email": "E-mail"}


def brl(usd, casas=2):
    return f"R$ {usd * dolar:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def pct(a, b):
    return f"{100 * a / b:.0f}%" if b else "—"


# Tokens reais médios por chamada, por etapa e modelo
tok = defaultdict(list)
for c in cham:
    tok[(c["etapa"], c["modelo"])].append(c)

linhas_custo = []
MODS = [x for x in m.REDATORES if any(r["modelo"] == x for r in res)]
for mod in MODS:
    red = tok[("redator", mod)]
    rees = tok[("reescrita", mod)]
    n_textos = 2 * len(red)
    custo_red = sum(c["custo_usd"] for c in red)
    custo_rees = sum(c["custo_usd"] for c in rees)
    fl = [r for r in res if r["modelo"] == mod]
    revs = sum(1 for r in fl for v in r["variantes"] for _ in [0]) + sum(1 for r in fl for v in r["variantes"] if v["reescrita"])
    linhas_custo.append({
        "modelo": mod, "textos": n_textos,
        "entrada_media": sum(c["entrada"] for c in red) / len(red),
        "saida_media": sum(c["saida"] for c in red) / len(red),
        "por_texto": custo_red / n_textos,
        "redacao": custo_red + custo_rees,
    })
rev = [c for c in cham if c["etapa"] == "revisor"]
custo_rev = sum(c["custo_usd"] for c in rev)
total = sum(c["custo_usd"] for c in cham)

# Aprovação e notas
apr = {}
for mod in MODS:
    vs = [v for r in res if r["modelo"] == mod for v in r["variantes"]]
    de_primeira = sum(1 for v in vs if v["revisao"] and v["revisao"]["aprovado"])
    final = sum(1 for v in vs if (v["revisao"] and v["revisao"]["aprovado"])
                or (v["reescrita"] and v["reescrita"]["revisao"] and v["reescrita"]["revisao"]["aprovado"]))
    notas = {n: sum(v["revisao"][n] for v in vs if v["revisao"]) / max(1, sum(1 for v in vs if v["revisao"])) for n in m.NOTAS}
    apr[mod] = (len(vs), de_primeira, final, notas)

md = ["# Mensagens geradas pela IA, com revisão (atividade 4.3)", "",
      "Gerado por `src/mensagens_ia.py` (chamadas reais à API da Anthropic) e `src/mensagens_relatorio.py`.",
      "Custo lido do `usage` de cada resposta, vezes o preço de tabela; US$ 1 = R$ " + f"{dolar:.2f}".replace(".", ",") + ".", "",
      "**Fluxo:** redator (briefing de 7 campos, 2 variantes) → checagens automáticas (limites, palavras proibidas, campos) "
      "→ revisor (Claude Opus 5.5, notas de 1 a 5 em 6 critérios) → reescrita do que foi reprovado, uma vez → nova revisão.",
      "Nenhum dado pessoal foi enviado: só os campos genéricos {primeiro_nome}, {tipo_treino_favorito}, {treinos_4_semanas} e {semanas_de_casa}.", "",
      f"**Custo total desta rodada:** {brl(total)} (US$ {total:.2f}) em {len(cham)} chamadas; "
      f"o revisor respondeu por {brl(custo_rev)} ({pct(custo_rev, total)}).", "",
      "## Qualidade: quantos textos passaram na revisão", "",
      "| Redator | Textos | Aprovados de primeira | Aprovados depois da reescrita | Segurança | Fidelidade | Prescritiva | Tom | Formato | Português |",
      "|---|---|---|---|---|---|---|---|---|---|"]
for mod, (n, p1, fin, nt) in apr.items():
    md.append(f"| {NOME[mod]} | {n} | {p1} ({pct(p1, n)}) | {fin} ({pct(fin, n)}) | "
              + " | ".join(f"{nt[k]:.1f}".replace(".", ",") for k in m.NOTAS) + " |")
md += ["", "## Custo real por texto e por mês", "",
       "| Redator | Tokens de entrada por chamada | Tokens de saída por chamada (2 textos) | Custo por texto | Redação desta rodada (24 textos + reescritas) |",
       "|---|---|---|---|---|"]
for l in linhas_custo:
    n = lambda x: f"{x:,.0f}".replace(",", ".")
    md.append(f"| {NOME[l['modelo']]} | {n(l['entrada_media'])} | {n(l['saida_media'])} | {brl(l['por_texto'], 4)} | {brl(l['redacao'])} |")
md += ["", f"Revisão com Claude Opus 5.5: {len(rev)} chamadas, {brl(custo_rev / len(rev), 3)} por chamada (2 variantes).", ""]

# Projeção mensal com os tokens reais
proj = ["| Redator | A: variantes por persona (cerca de 310 textos + revisão) | B: um texto por pessoa (65.916 textos, sem revisão) |", "|---|---|---|"]
for l in linhas_custo:
    a = 310 * l["por_texto"] + 155 * custo_rev / len(rev)
    b = 65_916 * l["por_texto"]
    proj.append(f"| {NOME[l['modelo']]} | {brl(a)} | {brl(b)} |")
md += ["### Projeção para um mês, com os tokens medidos", "", *proj, "",
       "Volume do mês: o mesmo de `saidas/custo_ia.md` (10.586 ativos × 4 push e 2 e-mails; 1.200 × 2 WhatsApp).", ""]

# Textos finais por modelo
for mod in MODS:
    md += [f"## Textos do {NOME[mod]}", "", "| Persona | Canal | Var. | Título / assunto | Texto final | Revisão |", "|---|---|---|---|---|---|"]
    for r in sorted((r for r in res if r["modelo"] == mod), key=lambda r: (list(m.PERSONAS).index(r["persona"]), list(m.CANAIS).index(r["canal"]))):
        for v in r["variantes"]:
            final = v["reescrita"] or v
            vv, rv = final["variante"], final["revisao"] or {}
            status = ("aprovado" if rv.get("aprovado") else "reprovado") + (" após reescrita" if v["reescrita"] else " de primeira")
            texto = vv["texto"].replace("\n", " ").replace("|", "/")
            md.append(f"| {m.PERSONAS[r['persona']]['nome']} | {CANAL[r['canal']]} | {vv['rotulo']} | {vv['titulo']} | {texto} | {status} |")
    md.append("")

# Problemas que o revisor mais apontou (primeira revisão)
md += ["## O que o revisor reprovou na primeira passada", ""]
for mod in MODS:
    md.append(f"**{NOME[mod]}**")
    for r in res:
        if r["modelo"] != mod:
            continue
        for v in r["variantes"]:
            rv = v["revisao"]
            if rv and not rv["aprovado"]:
                md.append(f"- {m.PERSONAS[r['persona']]['nome']}, {CANAL[r['canal']]} {rv['rotulo']}: " + " / ".join(rv["problemas"][:2]))
    md.append("")

Path(SAIDA_MD).write_text("\n".join(md), encoding="utf-8")
print("\n".join(md[:40]))
