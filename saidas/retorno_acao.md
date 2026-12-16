> **Histórico (D-068, D-075):** esta é a primeira régua. O número oficial está em `saidas/regua_contato.md` (D-068).

# Regra de contato e retorno da ação (objetivos 6 e 7)

Gerado por `src/regra_contato.py`. Base: 30/09/2026, 12.503 assinantes no modelo (D-052) + 2.250 na regra à parte. Efeito das mensagens medido na campanha de 10/08 (`saidas/uplift_campanha.md`), na medida `anunciou_saida`. Valores em receita **líquida** e **só o efeito incremental** do contato. **Não inclui o custo de IA generativa** (objetivos 5 e 8), que sai do mesmo orçamento.

## Premissas

- Valor de manter um assinante: 3 meses de margem no mensal e uma renovação inteira no anual (D-067), em receita líquida da loja ou do meio de pagamento menos R$ 4,20 por mês de custo de servir. Mensal da loja: R$ 89,14; anual da loja: R$ 204,51.
- Parte de quem anuncia a saída que de fato sai quando o período pago acaba: mensal 96,7%, anual 83,6% (D-067, `src/conversao_desligamento.py`). No anual, a renovação preservada só é cobrada meses depois.
- Cupom: custo de R$ 35,91 (mensal) ou R$ 25,00 (anual) vezes a taxa de clique do grupo cupom na campanha (mensal 16,3%, anual 16,5%), usada como limite superior do resgate. Desafio e conteúdo não têm custo direto. E-mail: R$ 0,01; push: desprezível.
- **Central**: efeito estimado de cada mensagem. **Prudente**: o limite do intervalo de 95% menos favorável, para não apostar num acaso.

## Retorno de uma rodada de contatos, comparado a não fazer nada

| Estratégia | Cenário | Contatados | Ganho líquido (R$) |
|---|---|---|---|
| Regra: melhor mensagem por pessoa | central | 9.083 | 46.799 |
| Mandar 'conteudo' para todos | central | 12.503 | -11.635 |
| Mandar 'desafio' para todos | central | 12.503 | 34.635 |
| Mandar 'cupom' para todos | central | 12.503 | -71.345 |
| Regra: melhor mensagem por pessoa | prudente | 3.918 | 13.740 |
| Mandar 'conteudo' para todos | prudente | 12.503 | -73.061 |
| Mandar 'desafio' para todos | prudente | 12.503 | -22.878 |
| Mandar 'cupom' para todos | prudente | 12.503 | -132.876 |

Ganho líquido = benefício de reter (receita líquida que deixa de se perder) menos o custo de contato e de oferta. Mensagens que aumentam a saída em algum perfil têm ganho negativo nele.

## O que a regra manda fazer (cenário central)

| Ação | Pessoas | Ganho líquido (R$) |
|---|---|---|
| conteudo | 2.189 | 3.767 |
| desafio | 6.894 | 43.032 |
| nao_contatar | 3.420 | 0 |
| regra à parte (saída já anunciada) | 2.250 | 0 |

Por plano e faixa de risco:

| Plano | Faixa | Ação mais frequente | Pessoas |
|---|---|---|---|
| anual | risco alto | desafio (100%) | 998 |
| anual | risco baixo | nao_contatar (100%) | 3.420 |
| anual | risco médio | desafio (100%) | 1.978 |
| mensal | risco alto | desafio (100%) | 3.170 |
| mensal | risco baixo | desafio (100%) | 748 |
| mensal | risco médio | conteudo (100%) | 2.189 |

## Cabe no orçamento de CRM?

- Custo da rodada (cenário central): contatos R$ 91 + ofertas R$ 0 = **R$ 91**, contra o orçamento de R$ 40.000 por mês. Esse total ainda não inclui o custo de IA nem o de WhatsApp e CS.
- Assinantes retidos pela regra (efeito esperado): cerca de **406** até o fim do período pago, entre 9.083 contatados.

## WhatsApp e atendimento (CS): o que eles precisam render

A campanha de agosto só usou push e e-mail. **Não existe medida do efeito do WhatsApp nem do CS**, então não dá para dizer quanto eles retêm. O que dá para calcular é o quanto cada um precisaria **a mais** que o push+e-mail para pagar o próprio custo, nas pessoas de maior valor:

| Canal | Teto/mês | Custo por contato | Efeito extra mínimo para empatar (pp de saída evitada) |
|---|---|---|---|
| WhatsApp | 1.500 | R$ 0,40 | cerca de 0,2 |
| CS (ligação/chat) | 300 | R$ 18,00 | cerca de 8,7 |

Leitura: o WhatsApp só precisa de um efeito extra pequeno para compensar, então vale testar. O CS exige um efeito extra grande, então só se justifica para quem tem valor alto e se um teste mostrar isso.

## Sensibilidade ao horizonte do valor de manter (cenário central)

| Meses de margem no mensal (anual fixo em 1 renovação) | Ganho líquido (R$) | Contatados |
|---|---|---|
| 1 | 26.018 | 9.083 |
| 3 | 46.799 | 9.083 |
| 6 | 77.970 | 9.083 |

## Limites e cuidados

- O efeito vem de **uma campanha, medida em 51 dias**, e de recortes (plano × faixa de risco) com 150 a 800 pessoas por grupo. Escolher o melhor de três mensagens em cada recorte tende a superestimar o ganho; por isso o cenário prudente.
- A campanha mostra que **mensagem pode aumentar a saída**: entre os anuais de risco baixo, o conteúdo e o cupom aumentaram o anúncio de saída em +4 e +7 pontos. Nesse perfil a regra manda **não contatar** com essas mensagens.
- Entre quem já tinha anunciado a saída, nenhuma mensagem reduziu a saída em agosto. A regra à parte precisa de um teste próprio antes de entrar na conta.
- O retorno é uma **estimativa** e não foi confrontado com o que aconteceu de 01/10 a 29/11 (os dados terminam em 30/09). Para isso, a próxima campanha deve guardar um grupo de controle.
