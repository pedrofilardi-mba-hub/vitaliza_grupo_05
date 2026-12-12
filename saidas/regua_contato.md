# Régua de contato e ROI (objetivos 6 e 7)

Script: `src/regua_contato.py` · números: `saidas/regua_contato.json` · lista: `dados/processados/regua_2026-09-30.parquet` · decisão: D-061, que complementa a régua do Henrique (`saidas/retorno_acao.md`, D-064 e D-065).

## Resumo em 3 frases

1. **O dinheiro está em não errar o contato, não em gastar mais:** a régua manda um desafio por push e e-mail para os ativos, não dá cupom e não acorda quem está parado. Custa cerca de R$ 720 por onda e preserva de R$ 22 mil a R$ 58 mil de margem.
2. **Cupom não se paga:** no mensal de maior risco ele segura só 49 pessoas a mais que o desafio, mas dá desconto a todos os 2.100 que ficam, num custo de R$ 87 mil, duas vezes o orçamento do mês.
3. **Mexer em quem está parado custa caro:** qualquer mensagem fez a saída desse grupo subir de 7,7% para cerca de 30%. Deixar os 741 parados quietos evita cerca de 170 saídas.

## De onde vem cada número

- **Efeito da mensagem:** o sorteio de 10/08 (D-056). Para cada segmento, comparamos a saída em 60 dias de quem recebeu cada mensagem com a do grupo controle. O risco de 31/07 vem do modelo treinado só com fotos até 31/05, então é uma nota que o modelo não viu.
- **Valor de quem fica:**
  - mensal: (mensalidade líquida − R$ 4,20 de custo de servir) × 3 meses. Pela loja, isso dá R$ 29,72 × 3 = R$ 89,16.
  - anual: anuidade líquida − 12 × R$ 4,20. Pela loja, dá R$ 204,52.
  - saída efetiva (D-067): cada desligamento evitado vale 96,7% de quem fica no mensal e 83,6% no anual.
- **Custos:** e-mail R$ 0,01, WhatsApp R$ 0,40, CS R$ 18. Cupom mensal R$ 35,91; cupom anual R$ 25.
- **Dois cenários:**
  - **base:** o efeito medido;
  - **pessimista:** o limite do intervalo de 95% mais perto de zero.

## O efeito de cada mensagem no sorteio de agosto (pontos de saída a mais ou a menos que o controle)

| Segmento (31/07) | Saída no controle | Desafio | Cupom | Conteúdo |
|---|---|---|---|---|
| Mensal ativo, risco médio ou alto (30% do topo) | 22,0% | **−9,4 ±4,2** | **−11,2 ±4,1** | −4,3 ±4,5 |
| Mensal ativo, risco baixo | 9,5% | −2,2 ±2,8 | **−4,6 ±2,6** | −2,7 ±2,8 |
| Anual ativo | 8,2% | **−2,8 ±1,9** | +1,6 ±2,2 | +0,5 ±2,1 |
| Parado há mais de 30 dias | 7,7% | **+23,8 ±7,4** | **+22,0 ±6,7** | **+22,5 ±7,1** |

**Como ler, com exemplo:** de cada 100 mensais de risco alto, 22 saem sem contato. Com o desafio, saem cerca de 13. Nos parados acontece o contrário: de cada 100, 8 sairiam, mas com qualquer mensagem saem cerca de 30.

## A régua (uma linha por segmento, 30/09)

| Segmento | Assinantes | Ação | Por quê | Desligamentos evitados (base / pessimista) | Margem preservada (base / pessimista) | Custo |
|---|---|---|---|---|---|---|
| Mensal ativo, risco médio ou alto | 2.712 | Desafio por push e e-mail; os 1.500 de maior nota também por WhatsApp (teste) | Maior efeito; o desafio empata com o cupom e não custa nada | 255 / 141 | R$ 23.094 / R$ 12.776 | R$ 27 + R$ 600 |
| Anual ativo | 5.682 | Desafio por push e e-mail; **nunca cupom nem conteúdo** | Só o desafio reduz a saída no anual; o cupom aumenta | 159 / 51 | R$ 28.603 / R$ 9.194 | R$ 57 |
| Mensal ativo, risco baixo | 3.368 | Desafio por push e e-mail | Efeito pequeno e incerto, mas o contato custa R$ 0,01: no pior caso não perde | 74 / 0 | R$ 6.703 / R$ 0 | R$ 34 |
| Parado há mais de 30 dias | 741 | **Não acordar**: nenhum contato | Qualquer mensagem aumentou a saída em cerca de 23 pontos | evita ~170 saídas | preserva ~R$ 29.900 | R$ 0 |
| **Total por onda** | **12.503** | | | **488 / 192** | **R$ 58.401 / R$ 21.970** | **R$ 718** |

O lucro por onda vai de **R$ 21,3 mil a R$ 57,7 mil**, com 2% do orçamento de R$ 40 mil.

## Por que não o cupom, por que pouco WhatsApp e nenhum CS

- **Cupom no mensal de maior risco:** segura 49 pessoas a mais que o desafio, o que vale cerca de R$ 4.400. O desconto, porém, vai para todos os que ficam, inclusive quem ficaria de qualquer jeito: R$ 86.870. **Repetir agosto com cupom para todos** custaria R$ 343 mil em desconto. E ainda perderia gente no anual e nos parados.
- **WhatsApp:** não foi testado em agosto, que usou só push e e-mail. Ele se paga se somar 0,43 ponto de efeito ao desafio. A proposta é usar 1.200 mensagens e deixar 300 sorteados sem WhatsApp, para medir o efeito.
- **CS:** precisaria somar 19 pontos de efeito para pagar os R$ 18. Nada nos dados sugere isso. Fica um piloto de 100 atendimentos com grupo controle.

## Limites

- **O efeito foi medido em uma campanha só.** Uma mensagem repetida tende a funcionar menos, então o cenário pessimista é o mais prudente para o Board Deck.
- **Os segmentos vêm do modelo de 31/07.** O efeito vale para quem se parece com aquele grupo.
- **Tempo de permanência é uma premissa:** 3 meses a mais no mensal e 1 renovação no anual.
- **O custo de IA generativa para escrever as mensagens ainda não entrou.** Ele sai do mesmo orçamento e será somado no briefing de mensagem.
