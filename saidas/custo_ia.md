# Custo da IA que escreve as mensagens (atividade 4.3)

Gerado por `src/custo_ia.py`. Conta com preço de tabela; nenhuma API foi chamada.

Premissas: US$ 1 = R$ 5,50; 1800 tokens de entrada por texto (briefing + dados da pessoa); saída de 80 tokens no push, 200 no WhatsApp e 450 no e-mail.

Volume por mês: 10.586 ativos contatados × (4 push + 2 e-mails) e 1.200 × 2 WhatsApp = 65.916 textos se a IA escrever um por pessoa (B); ou 310 textos se escrever variantes por persona (A).

| Modelo | Por WhatsApp | Por e-mail | A: variantes, por mês | B: um texto por pessoa, por mês | B em % do orçamento |
|---|---|---|---|---|---|
| Claude Haiku 5.5 | R$ 0,0015 | R$ 0,0022 | R$ 0,51 | R$ 102,09 | 0,26% |
| Claude Sonnet 5.5 | R$ 0,0308 | R$ 0,0445 | R$ 10,29 | R$ 2.041,86 | 5,1% |
| Claude Opus 5.5 | R$ 0,0616 | R$ 0,0891 | R$ 20,57 | R$ 4.083,71 | 10,21% |

Leitura:
- **Com variantes (A), o custo some** em qualquer modelo: menos de R$ 25 por mês. A revisão humana fica viável, porque são cerca de 300 textos por mês, e não 66 mil.
- **Um texto por pessoa (B)** vai de cerca de R$ 100 (Haiku) a R$ 4 mil (Opus) por mês, e ninguém consegue revisar 66 mil textos antes do disparo.
- Proposta: A no push e no e-mail; no WhatsApp, B só se o teste da onda 2 (IA contra texto fixo) mostrar ganho.
- Fora da conta: as horas da revisão humana e a integração com o CRM.
