# Caminho A × B (atividade 4.1, Slide 3)

Gerado por `src/caminho_ab.py`. Base: 30/09/2026. Valores em margem líquida, por onda de contato.

**O achado:** no cenário provável, B no lugar de A precisaria evitar 116% dos desligamentos esperados no seu público: não empata nem se salvar todos.

| | A: barato para muitos | B: caro para poucos (no lugar de A) |
|---|---|---|
| Canal | push e e-mail | WhatsApp e atendimento (CS) |
| Quem | 11.762 ativos | 1.500 de maior nota (300 deles também com CS) |
| Oferta | desafio, sem cupom | desafio, com conversa pessoal |
| Custo | R$ 118 | R$ 6.000 |
| Retorno líquido (prudente / provável) | R$ 21.852 / R$ 58.283 | não medido |
| Prazo | pode começar já | precisa de teste com grupo controle antes |
| Base do efeito | sorteio de 10/08 | nenhuma: os canais não foram testados |
| Riscos | mensagem repetida perde força; efeito medido em uma campanha só | custo certo, retorno desconhecido; alcança poucos |
| Parados há mais de 30 dias | não acordar | não acordar |

## Quanto B precisaria render para empatar com A

- Dos 1.500 de maior nota, o modelo espera que cerca de **523** desliguem sem contato.
- Evitar um desligamento nesse grupo vale, em média, R$ 106,24 (D-067).

| Cenário de A | Desligamentos que B precisa evitar | Parte dos que desligariam |
|---|---|---|
| prudente | 262 | 50% |
| provável | 605 | 116% |

## E se B vier por cima de A (A + B)?

Todos os ativos recebem o desafio por push e e-mail e os 1.500 de maior nota recebem também WhatsApp e CS. Aqui B não precisa empatar com A: só precisa pagar o próprio custo.

| | Prudente | Provável |
|---|---|---|
| Retorno de A | R$ 21.852 | R$ 58.283 |
| Retorno de A + B se B não tiver efeito | R$ 15.852 | R$ 52.283 |

Para se pagar, B precisa evitar **56** desligamentos além dos que A já evita (11% dos 523): 6 pelo WhatsApp (R$ 600) e 51 pelo CS (R$ 5.400). O CS é a parte cara. O efeito extra dos dois canais nunca foi medido. No teste da D-069, com 1.200 WhatsApps, o custo do WhatsApp é R$ 480.

Referência: na campanha de agosto, o desafio por push e e-mail reduziu a saída em cerca de 36% nos mensais ativos e 34% nos anuais (`saidas/nota_corte.md`, D-069).

## Proposta para o Slide 3

Apresentar A e B como as duas opções; a recomendação (Slide 4) é seguir A e testar B numa parte pequena, com grupo controle.

## Limites

- A nota do modelo é usada como probabilidade. Se ela superestimar o risco, B precisa de um efeito ainda maior.
- No teste de 31/07 (grupo controle), os 10% de maior nota tinham nota de cerca de 30% ou mais, mas 22,7% desligaram (`saidas/nota_corte.md`).
- O retorno de A vem de um efeito medido por segmento em uma única campanha.
- O custo da IA generativa para escrever as mensagens não está na tabela. Pela D-074, é de cerca de R$ 66 por mês com variantes de texto e revisão automática, sem contar as horas de revisão humana: não muda a comparação.
