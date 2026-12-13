"""Custo da IA generativa que escreve as mensagens (atividade 4.3).

Não chama nenhuma API: só faz a conta com preços de tabela e premissas
escritas abaixo. Antes de rodar em toda a base, a regra do AGENTS.md pede um
teste numa amostra, que registra o custo real por assinante.

Dois jeitos de usar a IA:
  A. Variantes: a IA escreve 2 variantes por persona x segmento x canal, uma
     vez por semana; a pessoa recebe a variante da persona dela, com o
     primeiro nome e os números dela inseridos pelo CRM.
  B. Uma mensagem por pessoa: a IA escreve cada texto, um por contato.
Saída: saidas/custo_ia.json e saidas/custo_ia.md
"""
import json
from pathlib import Path

DOLAR = 5.50          # premissa: R$ por US$ (conferir na data do Board Deck)
ORCAMENTO = 40_000    # R$ por mês de CRM (enunciado)

# Preço por milhão de tokens, US$ (tabela da Anthropic, nov/2026)
MODELOS = {
    "Claude Haiku 5.5": (0.10, 0.50),
    "Claude Sonnet 5.5": (2.00, 10.00),
    "Claude Opus 5.5": (4.00, 20.00),
}

# Tokens por texto gerado (premissa; 1 token é cerca de 3/4 de palavra)
ENTRADA = 1_800   # briefing de 7 campos + dados permitidos da pessoa
SAIDA = {"push": 80, "whatsapp": 200, "email": 450}

# Volume por mês (régua D-068 e plano de 10 semanas)
ATIVOS_CONTATADOS = 10_586   # 11.762 ativos menos os 10% sorteados sem contato
WHATSAPP = 1_200
POR_PESSOA = {"push": 4, "email": 2, "whatsapp": 2}   # push: 1 por semana (enunciado)

# Variantes: 4 personas x 3 segmentos da régua x 3 canais x 2 variantes, por semana
VARIANTES_SEMANA = 4 * 3 * 3 * 2
SEMANAS = 4.3


def custo_texto(modelo, canal):
    pe, ps = MODELOS[modelo]
    return (ENTRADA * pe + SAIDA[canal] * ps) / 1e6 * DOLAR


def main():
    volumes = {
        "push": ATIVOS_CONTATADOS * POR_PESSOA["push"],
        "email": ATIVOS_CONTATADOS * POR_PESSOA["email"],
        "whatsapp": WHATSAPP * POR_PESSOA["whatsapp"],
    }
    textos_b = sum(volumes.values())
    textos_a = round(VARIANTES_SEMANA * SEMANAS)
    linhas = []
    for m in MODELOS:
        b = sum(volumes[c] * custo_texto(m, c) for c in volumes)
        a = textos_a * sum(custo_texto(m, c) for c in SAIDA) / 3
        linhas.append({
            "modelo": m,
            "por_whatsapp": round(custo_texto(m, "whatsapp"), 4),
            "por_email": round(custo_texto(m, "email"), 4),
            "A_variantes_mes": round(a, 2),
            "B_por_pessoa_mes": round(b, 2),
            "B_pct_orcamento": round(100 * b / ORCAMENTO, 2),
        })
    out = {
        "premissas": {
            "dolar": DOLAR, "tokens_entrada": ENTRADA, "tokens_saida": SAIDA,
            "ativos_contatados": ATIVOS_CONTATADOS, "whatsapp": WHATSAPP,
            "textos_por_pessoa_mes": POR_PESSOA,
        },
        "textos_mes": {"A_variantes": textos_a, "B_por_pessoa": textos_b},
        "modelos": linhas,
    }
    Path("saidas/custo_ia.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    def r(v, casas=2):
        return f"R$ {v:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    md = [
        "# Custo da IA que escreve as mensagens (atividade 4.3)", "",
        "Gerado por `src/custo_ia.py`. Conta com preço de tabela; nenhuma API foi chamada.", "",
        f"Premissas: US$ 1 = R$ {str(DOLAR).replace('.', ',')}0; {ENTRADA} tokens de entrada por texto (briefing + dados da pessoa); "
        f"saída de {SAIDA['push']} tokens no push, {SAIDA['whatsapp']} no WhatsApp e {SAIDA['email']} no e-mail.", "",
        f"Volume por mês: {ATIVOS_CONTATADOS:,} ativos contatados × (4 push + 2 e-mails) e {WHATSAPP:,} × 2 WhatsApp "
        f"= {textos_b:,} textos se a IA escrever um por pessoa (B)".replace(",", ".") + f"; ou {textos_a} textos se escrever variantes por persona (A).", "",
        "| Modelo | Por WhatsApp | Por e-mail | A: variantes, por mês | B: um texto por pessoa, por mês | B em % do orçamento |",
        "|---|---|---|---|---|---|",
    ]
    for l in linhas:
        md.append(f"| {l['modelo']} | {r(l['por_whatsapp'], 4)} | {r(l['por_email'], 4)} | {r(l['A_variantes_mes'])} | "
                  f"{r(l['B_por_pessoa_mes'])} | {str(l['B_pct_orcamento']).replace('.', ',')}% |")
    md += ["", "Leitura:",
           "- **Com variantes (A), o custo some** em qualquer modelo: menos de R$ 25 por mês. A revisão humana fica viável, porque são cerca de 300 textos por mês, e não 66 mil.",
           "- **Um texto por pessoa (B)** vai de cerca de R$ 100 (Haiku) a R$ 4 mil (Opus) por mês, e ninguém consegue revisar 66 mil textos antes do disparo.",
           "- Proposta: A no push e no e-mail; no WhatsApp, B só se o teste da onda 2 (IA contra texto fixo) mostrar ganho.",
           "- Fora da conta: as horas da revisão humana e a integração com o CRM.", ""]
    Path("saidas/custo_ia.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
