# Nota de corte: a partir de qual risco agir (atividade 3.4)

Código: `src/nota_corte.py` · números: `saidas/nota_corte.json` · decisão: D-069.

## Em uma frase

**O WhatsApp vai, como teste, para os 1.500 ativos de maior nota (nota a partir de 26,7%).** Push e e-mail com o desafio vão para todos os ativos, porque custam quase nada; quem está parado há mais de 30 dias não recebe nada. O WhatsApp custa R$ 480 por mês (1.200 recebem; 300 ficam de controle), e o ganho extra dele ainda não foi medido.

## Por que uma nota de corte

O push e o e-mail custam R$ 0,01: vale mandar para todos os ativos. O WhatsApp custa R$ 0,40 e tem teto de 1.500 por mês. Se for para gastar com alguém, que seja com quem tem mais chance de sair. A nota de corte é a nota do 1.500º ativo.

## 1. O que o modelo acerta em cada corte (teste em 31/07, só no grupo controle)

Grupo controle da campanha de 10/08 (quem não recebeu mensagem, como na D-060): 2.949 assinantes, 11,3% desligaram a renovação em 60 dias.

| Corte (maiores notas) | Pessoas | Nota mínima | Precisão | Recall | Lift |
|---|---|---|---|---|---|
| 5% | 148 | 35,8% | 28,4% | 12,6% | 2,51 |
| 10% | 295 | 29,6% | 22,7% | 20,1% | 2,01 |
| 15% | 443 | 25,5% | 22,6% | 29,9% | 1,99 |
| 20% | 590 | 22,8% | 21,7% | 38,3% | 1,92 |
| 30% | 885 | 18,1% | 20,6% | 54,5% | 1,82 |
| 40% | 1.180 | 14,6% | 18,9% | 66,8% | 1,67 |
| 50% | 1.475 | 12,2% | 17,0% | 74,9% | 1,50 |
| 70% | 2.065 | 8,3% | 14,4% | 89,2% | 1,27 |
| 100% | 2.949 | 0,4% | 11,3% | 100,0% | 1,00 |

**Como ler:** nos 10% de maior nota, 22,7% desligaram (precisão), e eles somam 20,1% de todos os que desligaram (recall). Abrir o corte pega mais gente que ia sair, mas cada contato acerta menos.

## 2. Onde o desafio por push e e-mail funcionou (campanha de 10/08, só ativos)

| Grupo | Saída no controle | Saída com desafio | Redução relativa (pessimista · central · otimista) |
|---|---|---|---|
| mensal | 15,0% | 9,7% | 22% · 36% · 49% |
| anual | 8,2% | 5,4% | 16% · 34% · 53% |
| risco alto (top 30%) | 20,3% | 12,0% | 27% · 41% · 55% |
| risco baixo (70% de baixo) | 7,9% | 5,7% | 10% · 27% · 45% |

**Esse ganho já está na régua (D-068).** Quem recebe WhatsApp também recebe o desafio por push e e-mail. O desafio funcionou mais no risco alto, o que indica que, se o WhatsApp tiver efeito, ele também será maior em quem tem nota alta: por isso o WhatsApp vai para as maiores notas.

## 3. O WhatsApp como teste: quanto custa e quanto precisa render

**O ganho extra do WhatsApp nunca foi medido e pode ser zero.** Por isso não somamos lucro dele. A conta abaixo mostra o custo, a perda máxima e quantas saídas ele precisa evitar, além das que o push e o e-mail já evitam, para se pagar.

| WhatsApps (maiores notas) | Nota mínima | % mensal | Custo por mês | Saídas a evitar para se pagar | Ou seja, 1 a cada |
|---|---|---|---|---|---|
| 250 | 41,6% | 90% | R$ 100 | 1,0 | 247 contatos |
| 500 | 36,2% | 88% | R$ 200 | 2,0 | 253 contatos |
| 750 | 32,7% | 86% | R$ 300 | 2,9 | 257 contatos |
| 1.000 | 30,2% | 85% | R$ 400 | 3,8 | 261 contatos |
| 1.250 | 28,3% | 84% | R$ 500 | 4,8 | 262 contatos |
| 1.500 | 26,7% | 83% | R$ 600 | 5,6 | 265 contatos |
| 2.000 | 24,0% | 80% | R$ 800 | 7,4 | 270 contatos |
| 3.000 | 19,9% | 77% | R$ 1.200 | 10,8 | 278 contatos |

**Por que o teto de 1.500:** dos 1.500, 300 sorteados ficam sem WhatsApp (grupo controle), então 1.200 recebem: custo de R$ 480 por mês. O WhatsApp se paga se evitar cerca de 4,5 saídas nesses 1.200 contatos (1 a cada 265). Se não evitar nenhuma, a perda é de R$ 480 por mês, 1,2% do orçamento de R$ 40 mil. Quanto maior o grupo, melhor o teste mede o efeito. Por isso usamos o teto inteiro, com grupo controle: 1.200 recebem e 300 sorteados não.

**O que o teste consegue ver:** com 1.200 contra 300 e saída esperada perto de 35%, o teste só enxerga com segurança diferenças a partir de cerca de 9 pontos. Um efeito menor, mesmo que pague o WhatsApp, aparece como inconclusivo; por isso a regra de parada precisa ser combinada antes (plano de 10 semanas).

**CS (R$ 18 por atendimento):** cada atendimento precisa evitar 1 saída a cada 5,5 atendimentos para se pagar, um efeito grande e nunca medido. O CS fica como piloto com grupo controle, não como regra.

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

- **O ganho extra do WhatsApp não foi medido** e pode ser zero: a perda máxima é de R$ 480 por mês. O teste com grupo controle (1.200 recebem, 300 não) mede o real.
- **A nota é uma probabilidade de desligar, não de ser convencido.** Quem tem nota alta pode ser justamente quem nenhuma mensagem segura; por isso o efeito é medido por faixa de risco.
- **Os parados ficam de fora** porque qualquer mensagem aumentou a saída deles (D-056, D-061).
