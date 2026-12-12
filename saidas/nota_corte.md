# Nota de corte: a partir de qual risco agir (atividade 3.4)

Código: `src/nota_corte.py` · números: `saidas/nota_corte.json` · decisão: D-069.

## Em uma frase

**O WhatsApp vai para os 1.500 ativos de maior nota (nota a partir de 26,7%).** Push e e-mail com o desafio vão para todos os ativos, porque custam quase nada; quem está parado há mais de 30 dias não recebe nada.

## Por que uma nota de corte

O push e o e-mail custam R$ 0,01: vale mandar para todos os ativos. O WhatsApp custa R$ 0,40 e tem teto de 1.500 por mês. Mandar WhatsApp para quem ia ficar de qualquer jeito é dinheiro jogado fora. A nota de corte separa quem tem risco suficiente para pagar o contato.

## 1. O que o modelo acerta em cada corte (teste em 31/07, período que o modelo não viu)

Base de 11.688 assinantes, 10,8% desligaram a renovação em 60 dias.

| Corte (maiores notas) | Pessoas | Nota mínima | Precisão | Recall | Lift |
|---|---|---|---|---|---|
| 5% | 585 | 36,8% | 24,1% | 11,1% | 2,23 |
| 10% | 1.169 | 30,1% | 21,1% | 19,5% | 1,95 |
| 15% | 1.754 | 25,9% | 20,2% | 28,0% | 1,86 |
| 20% | 2.338 | 23,0% | 19,1% | 35,2% | 1,76 |
| 30% | 3.507 | 18,3% | 18,1% | 50,1% | 1,67 |
| 40% | 4.676 | 15,0% | 16,2% | 59,7% | 1,49 |
| 50% | 5.844 | 12,4% | 14,7% | 67,8% | 1,36 |
| 70% | 8.182 | 8,5% | 12,6% | 81,2% | 1,16 |
| 100% | 11.688 | 0,3% | 10,8% | 100,0% | 1,00 |

**Como ler:** nos 10% de maior nota, 21,1% desligaram (precisão), e eles somam 19,5% de todos os que desligaram (recall). Abrir o corte pega mais gente que ia sair, mas cada contato acerta menos.

## 2. Quanto o contato reduz a saída (campanha de 10/08, só ativos)

| Grupo | Saída no controle | Saída com desafio | Redução relativa (pessimista · central · otimista) |
|---|---|---|---|
| mensal | 15,0% | 9,7% | 22% · 36% · 49% |
| anual | 8,2% | 5,4% | 16% · 34% · 53% |
| risco alto (top 30%) | 20,3% | 12,0% | 27% · 41% · 55% |
| risco baixo (70% de baixo) | 7,9% | 5,7% | 10% · 27% · 45% |

O efeito do WhatsApp não foi medido (a campanha foi só push e e-mail). Usamos a redução do desafio como aproximação, e por isso o WhatsApp entra com grupo controle (Slide 5).

## 3. O corte em três cenários

Ganho de um WhatsApp = nota de risco × redução relativa × valor preservado − R$ 0,40.

**Exemplo:** um mensal com nota de 30%, valor preservado de R$ 86 e redução central de 36% rende 0,30 × 0,36 × R$ 86 − R$ 0,40 = R$ 8,78 por contato.

| WhatsApps (maiores notas) | Nota mínima | % mensal | Lucro pessimista | Lucro central | Lucro otimista |
|---|---|---|---|---|---|
| 250 | 41,6% | 90% | R$ 2.419 | R$ 4.098 | R$ 5.776 |
| 500 | 36,2% | 88% | R$ 4.399 | R$ 7.561 | R$ 10.723 |
| 750 | 32,7% | 86% | R$ 6.164 | R$ 10.687 | R$ 15.211 |
| 1.000 | 30,2% | 85% | R$ 7.787 | R$ 13.593 | R$ 19.399 |
| 1.250 | 28,3% | 84% | R$ 9.269 | R$ 16.238 | R$ 23.208 |
| 1.500 | 26,7% | 83% | R$ 10.687 | R$ 18.844 | R$ 27.001 |
| 2.000 | 24,0% | 80% | R$ 13.304 | R$ 23.719 | R$ 34.134 |
| 3.000 | 19,9% | 77% | R$ 17.834 | R$ 32.265 | R$ 46.696 |

| Critério | O que pergunta | Escolha (até o teto de 1.500) |
|---|---|---|
| **Maximin (escolhido)** | qual corte rende mais no pior cenário? | 1.500 WhatsApps |
| Laplace | qual rende mais na média dos cenários? | 1.500 WhatsApps |
| Maximax | qual rende mais no melhor cenário? | 1.500 WhatsApps |

**Os três critérios escolhem o mesmo corte: o teto.** O WhatsApp se paga a partir de uma nota muito baixa: no pior cenário, 2,0% no mensal e 1,4% no anual. Ou seja, quase todo ativo daria lucro; quem limita é a capacidade de 1.500 por mês. A nota de corte é, na prática, a nota do 1.500º ativo.

**Por que Maximin:** o efeito do WhatsApp ainda não foi medido. Escolher pelo pior cenário garante que o contato não perde dinheiro enquanto o teste com grupo controle não responde.

**CS (R$ 18 por contato):** no cenário central, 235 ativos dariam ganho positivo; no pessimista, 0. O CS fica como piloto com grupo controle, não como regra.

## 4. Matriz Valor × Risco da base de 30/09

Risco alto = nota a partir do corte (26,7%). Valor alto = valor preservado acima da mediana dos ativos (R$ 102,41). Critério de valor: **presente** (margem que a retenção preserva no próximo período), não potencial.

| Quadrante | Pessoas | % da base | Nota média | Valor médio | % mensal | Ação |
|---|---|---|---|---|---|---|
| **Priorizar** | 259 | 2,1% | 33,2% | R$ 181,61 | 0% | WhatsApp + desafio por push e e-mail |
| **Monitorar** | 1.241 | 9,9% | 35,3% | R$ 90,51 | 100% | WhatsApp + desafio por push e e-mail |
| **Proteger** | 5.423 | 43,4% | 10,1% | R$ 179,70 | 0% | desafio por push e e-mail |
| **Manter** | 4.839 | 38,7% | 14,9% | R$ 90,53 | 100% | desafio por push e e-mail |
| **Não acordar** | 741 | 5,9% | 12,4% | R$ 177,51 | 4% | nenhum contato |

## Limites

- **O efeito do WhatsApp é suposto,** igual ao do desafio por push e e-mail. O teste com grupo controle (1.200 recebem, 300 não) mede o real.
- **A nota é uma probabilidade de desligar, não de ser convencido.** Quem tem nota alta pode ser justamente quem nenhuma mensagem segura; por isso o efeito é medido por faixa de risco.
- **Os parados ficam de fora** porque qualquer mensagem aumentou a saída deles (D-056, D-061).
