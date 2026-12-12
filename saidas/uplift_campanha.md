# Efeito de cada mensagem da campanha de 10/08/2026

Gerado por `src/uplift.py`. Regra da D-038: cada grupo contra o controle, com todos os sorteados, pela saída medida nos eventos de 10/08 a 30/09 (51 dias). Efeito em pontos percentuais; **negativo é bom** (menos saída). IC95 = intervalo de confiança de 95%; se ele inclui o zero, a diferença pode ser acaso.

- **saiu**: assinatura encerrada no período.
- **anunciou_saida**: renovação desligada ou cancelamento pelo site no período, entre quem ainda não tinha anunciado a saída até 09/08.


## todos: todos

| Medida | Mensagem | n grupo / controle | Taxa grupo | Taxa controle | Efeito (pp) | IC95 (pp) |
|---|---|---|---|---|---|---|
| saiu | conteudo | 3.554 / 3.579 | 9.1% | 9.8% | -0.61 | -1.96 a +0.75 |
| saiu | desafio | 3.515 / 3.579 | 8.7% | 9.8% | -1.07 | -2.42 a +0.27 |
| saiu | cupom | 3.472 / 3.579 | 7.9% | 9.8% | -1.89 | -3.21 a -0.57 **◀** |
| anunciou_saida | conteudo | 2.959 / 2.984 | 10.3% | 10.6% | -0.28 | -1.84 a +1.27 |
| anunciou_saida | desafio | 2.926 / 2.984 | 7.7% | 10.6% | -2.87 | -4.33 a -1.40 **◀** |
| anunciou_saida | cupom | 2.898 / 2.984 | 9.4% | 10.6% | -1.17 | -2.70 a +0.36 |

## plano: anual

| Medida | Mensagem | n grupo / controle | Taxa grupo | Taxa controle | Efeito (pp) | IC95 (pp) |
|---|---|---|---|---|---|---|
| saiu | conteudo | 2.091 / 2.139 | 6.1% | 6.5% | -0.47 | -1.94 a +0.99 |
| saiu | desafio | 2.059 / 2.139 | 6.9% | 6.5% | +0.40 | -1.12 a +1.92 |
| saiu | cupom | 2.052 / 2.139 | 7.2% | 6.5% | +0.62 | -0.91 a +2.15 |
| anunciou_saida | conteudo | 1.570 / 1.592 | 10.9% | 8.1% | +2.79 | +0.75 a +4.83 **◀** |
| anunciou_saida | desafio | 1.526 / 1.592 | 7.9% | 8.1% | -0.24 | -2.14 a +1.66 |
| anunciou_saida | cupom | 1.528 / 1.592 | 12.5% | 8.1% | +4.40 | +2.26 a +6.53 **◀** |

## plano: mensal

| Medida | Mensagem | n grupo / controle | Taxa grupo | Taxa controle | Efeito (pp) | IC95 (pp) |
|---|---|---|---|---|---|---|
| saiu | conteudo | 1.463 / 1.440 | 13.5% | 14.5% | -0.98 | -3.51 a +1.55 |
| saiu | desafio | 1.456 / 1.440 | 11.1% | 14.5% | -3.39 | -5.82 a -0.95 **◀** |
| saiu | cupom | 1.420 / 1.440 | 8.9% | 14.5% | -5.64 | -7.99 a -3.30 **◀** |
| anunciou_saida | conteudo | 1.389 / 1.392 | 9.6% | 13.4% | -3.79 | -6.16 a -1.42 **◀** |
| anunciou_saida | desafio | 1.400 / 1.392 | 7.6% | 13.4% | -5.86 | -8.13 a -3.60 **◀** |
| anunciou_saida | cupom | 1.370 / 1.392 | 6.0% | 13.4% | -7.45 | -9.64 a -5.26 **◀** |

## local_pagamento: loja

| Medida | Mensagem | n grupo / controle | Taxa grupo | Taxa controle | Efeito (pp) | IC95 (pp) |
|---|---|---|---|---|---|---|
| saiu | conteudo | 2.455 / 2.516 | 9.0% | 8.9% | +0.14 | -1.45 a +1.73 |
| saiu | desafio | 2.472 / 2.516 | 8.2% | 8.9% | -0.73 | -2.28 a +0.82 |
| saiu | cupom | 2.449 / 2.516 | 7.5% | 8.9% | -1.39 | -2.92 a +0.14 |
| anunciou_saida | conteudo | 2.038 / 2.121 | 10.4% | 10.1% | +0.26 | -1.58 a +2.11 |
| anunciou_saida | desafio | 2.054 / 2.121 | 8.0% | 10.1% | -2.11 | -3.84 a -0.37 **◀** |
| anunciou_saida | cupom | 2.056 / 2.121 | 9.2% | 10.1% | -0.85 | -2.64 a +0.94 |

## local_pagamento: site

| Medida | Mensagem | n grupo / controle | Taxa grupo | Taxa controle | Efeito (pp) | IC95 (pp) |
|---|---|---|---|---|---|---|
| saiu | conteudo | 1.099 / 1.063 | 9.4% | 11.8% | -2.39 | -4.98 a +0.21 |
| saiu | desafio | 1.043 / 1.063 | 9.9% | 11.8% | -1.88 | -4.53 a +0.77 |
| saiu | cupom | 1.023 / 1.063 | 8.7% | 11.8% | -3.06 | -5.65 a -0.46 **◀** |
| anunciou_saida | conteudo | 921 / 863 | 10.2% | 11.8% | -1.61 | -4.52 a +1.30 |
| anunciou_saida | desafio | 872 / 863 | 7.1% | 11.8% | -4.71 | -7.46 a -1.96 **◀** |
| anunciou_saida | cupom | 842 / 863 | 9.9% | 11.8% | -1.96 | -4.91 a +0.99 |

## faixa_risco: assinou depois de 31/07

| Medida | Mensagem | n grupo / controle | Taxa grupo | Taxa controle | Efeito (pp) | IC95 (pp) |
|---|---|---|---|---|---|---|
| saiu | conteudo | 92 / 82 | 4.3% | 11.0% | -6.63 | -14.57 a +1.32 |
| saiu | desafio | 77 / 82 | 3.9% | 11.0% | -7.08 | -15.11 a +0.95 |
| saiu | cupom | 91 / 82 | 3.3% | 11.0% | -7.68 | -15.38 a +0.02 |
| anunciou_saida | conteudo | 91 / 82 | 9.9% | 13.4% | -3.52 | -13.12 a +6.07 |
| anunciou_saida | desafio | 77 / 82 | 5.2% | 13.4% | -8.22 | -17.11 a +0.67 |
| anunciou_saida | cupom | 91 / 82 | 4.4% | 13.4% | -9.02 | -17.51 a -0.52 **◀** |

## faixa_risco: já anunciou a saída em 31/07

| Medida | Mensagem | n grupo / controle | Taxa grupo | Taxa controle | Efeito (pp) | IC95 (pp) |
|---|---|---|---|---|---|---|
| saiu | conteudo | 536 / 548 | 27.2% | 23.5% | +3.70 | -1.48 a +8.88 |
| saiu | desafio | 533 / 548 | 26.5% | 23.5% | +2.91 | -2.25 a +8.08 |
| saiu | cupom | 527 / 548 | 27.1% | 23.5% | +3.59 | -1.60 a +8.79 |

## faixa_risco: risco alto

| Medida | Mensagem | n grupo / controle | Taxa grupo | Taxa controle | Efeito (pp) | IC95 (pp) |
|---|---|---|---|---|---|---|
| saiu | conteudo | 990 / 964 | 12.4% | 15.1% | -2.72 | -5.78 a +0.34 |
| saiu | desafio | 967 / 964 | 10.2% | 15.1% | -4.91 | -7.87 a -1.95 **◀** |
| saiu | cupom | 957 / 964 | 9.1% | 15.1% | -6.05 | -8.96 a -3.15 **◀** |
| anunciou_saida | conteudo | 946 / 934 | 15.1% | 18.1% | -2.98 | -6.34 a +0.38 |
| anunciou_saida | desafio | 928 / 934 | 11.5% | 18.1% | -6.56 | -9.78 a -3.35 **◀** |
| anunciou_saida | cupom | 923 / 934 | 11.5% | 18.1% | -6.61 | -9.82 a -3.40 **◀** |

## faixa_risco: risco baixo

| Medida | Mensagem | n grupo / controle | Taxa grupo | Taxa controle | Efeito (pp) | IC95 (pp) |
|---|---|---|---|---|---|---|
| saiu | conteudo | 978 / 1.000 | 1.1% | 1.8% | -0.68 | -1.73 a +0.38 |
| saiu | desafio | 929 / 1.000 | 1.3% | 1.8% | -0.51 | -1.61 a +0.59 |
| saiu | cupom | 971 / 1.000 | 0.7% | 1.8% | -1.08 | -2.06 a -0.10 **◀** |
| anunciou_saida | conteudo | 974 / 991 | 8.0% | 5.2% | +2.76 | +0.56 a +4.96 **◀** |
| anunciou_saida | desafio | 922 / 991 | 5.6% | 5.2% | +0.39 | -1.64 a +2.43 |
| anunciou_saida | cupom | 965 / 991 | 9.8% | 5.2% | +4.60 | +2.26 a +6.93 **◀** |

## faixa_risco: risco médio

| Medida | Mensagem | n grupo / controle | Taxa grupo | Taxa controle | Efeito (pp) | IC95 (pp) |
|---|---|---|---|---|---|---|
| saiu | conteudo | 958 / 985 | 4.3% | 4.8% | -0.49 | -2.34 a +1.36 |
| saiu | desafio | 1.009 / 985 | 5.0% | 4.8% | +0.18 | -1.70 a +2.07 |
| saiu | cupom | 926 / 985 | 3.6% | 4.8% | -1.21 | -3.00 a +0.58 |
| anunciou_saida | conteudo | 938 / 972 | 7.9% | 8.6% | -0.75 | -3.22 a +1.72 |
| anunciou_saida | desafio | 987 / 972 | 6.3% | 8.6% | -2.36 | -4.69 a -0.03 **◀** |
| anunciou_saida | cupom | 913 / 972 | 7.3% | 8.6% | -1.30 | -3.75 a +1.14 |

## plano_e_risco: anual | assinou depois de 31/07

| Medida | Mensagem | n grupo / controle | Taxa grupo | Taxa controle | Efeito (pp) | IC95 (pp) |
|---|---|---|---|---|---|---|
| saiu | conteudo | 36 / 31 | 0.0% | 0.0% | +0.00 | +0.00 a +0.00 |
| saiu | cupom | 34 / 31 | 0.0% | 0.0% | +0.00 | +0.00 a +0.00 |
| anunciou_saida | conteudo | 35 / 31 | 2.9% | 3.2% | -0.37 | -8.68 a +7.95 |
| anunciou_saida | cupom | 34 / 31 | 8.8% | 3.2% | +5.60 | -5.79 a +16.98 |

## plano_e_risco: anual | já anunciou a saída em 31/07

| Medida | Mensagem | n grupo / controle | Taxa grupo | Taxa controle | Efeito (pp) | IC95 (pp) |
|---|---|---|---|---|---|---|
| saiu | conteudo | 497 / 530 | 21.9% | 21.1% | +0.80 | -4.23 a +5.83 |
| saiu | desafio | 512 / 530 | 23.6% | 21.1% | +2.50 | -2.56 a +7.56 |
| saiu | cupom | 503 / 530 | 24.1% | 21.1% | +2.92 | -2.18 a +8.03 |

## plano_e_risco: anual | risco alto

| Medida | Mensagem | n grupo / controle | Taxa grupo | Taxa controle | Efeito (pp) | IC95 (pp) |
|---|---|---|---|---|---|---|
| saiu | conteudo | 262 / 267 | 3.4% | 4.9% | -1.43 | -4.83 a +1.96 |
| saiu | desafio | 267 / 267 | 3.4% | 4.9% | -1.50 | -4.87 a +1.87 |
| saiu | cupom | 279 / 267 | 5.0% | 4.9% | +0.15 | -3.49 a +3.79 |
| anunciou_saida | conteudo | 250 / 260 | 21.6% | 18.1% | +3.52 | -3.40 a +10.44 |
| anunciou_saida | desafio | 251 / 260 | 15.1% | 18.1% | -2.94 | -9.38 a +3.51 |
| anunciou_saida | cupom | 268 / 260 | 20.5% | 18.1% | +2.45 | -4.28 a +9.17 |

## plano_e_risco: anual | risco baixo

| Medida | Mensagem | n grupo / controle | Taxa grupo | Taxa controle | Efeito (pp) | IC95 (pp) |
|---|---|---|---|---|---|---|
| saiu | conteudo | 814 / 828 | 0.6% | 1.2% | -0.59 | -1.51 a +0.32 |
| saiu | desafio | 765 / 828 | 0.7% | 1.2% | -0.55 | -1.49 a +0.38 |
| saiu | cupom | 811 / 828 | 0.5% | 1.2% | -0.71 | -1.60 a +0.17 |
| anunciou_saida | conteudo | 810 / 819 | 8.8% | 4.6% | +4.13 | +1.70 a +6.55 **◀** |
| anunciou_saida | desafio | 760 / 819 | 6.6% | 4.6% | +1.94 | -0.34 a +4.22 |
| anunciou_saida | cupom | 806 / 819 | 11.3% | 4.6% | +6.65 | +4.03 a +9.27 **◀** |

## plano_e_risco: anual | risco médio

| Medida | Mensagem | n grupo / controle | Taxa grupo | Taxa controle | Efeito (pp) | IC95 (pp) |
|---|---|---|---|---|---|---|
| saiu | conteudo | 482 / 483 | 0.8% | 1.0% | -0.21 | -1.42 a +1.01 |
| saiu | desafio | 488 / 483 | 1.6% | 1.0% | +0.60 | -0.84 a +2.05 |
| saiu | cupom | 425 / 483 | 1.9% | 1.0% | +0.85 | -0.73 a +2.42 |
| anunciou_saida | conteudo | 467 / 477 | 9.4% | 9.0% | +0.41 | -3.28 a +4.10 |
| anunciou_saida | desafio | 477 / 477 | 6.1% | 9.0% | -2.94 | -6.28 a +0.41 |
| anunciou_saida | cupom | 414 / 477 | 9.9% | 9.0% | +0.89 | -2.97 a +4.75 |

## plano_e_risco: mensal | assinou depois de 31/07

| Medida | Mensagem | n grupo / controle | Taxa grupo | Taxa controle | Efeito (pp) | IC95 (pp) |
|---|---|---|---|---|---|---|
| saiu | conteudo | 56 / 51 | 7.1% | 17.6% | -10.50 | -22.95 a +1.94 |
| saiu | desafio | 50 / 51 | 6.0% | 17.6% | -11.65 | -24.01 a +0.71 |
| saiu | cupom | 57 / 51 | 5.3% | 17.6% | -12.38 | -24.35 a -0.42 **◀** |
| anunciou_saida | conteudo | 56 / 51 | 14.3% | 19.6% | -5.32 | -19.56 a +8.92 |
| anunciou_saida | desafio | 50 / 51 | 4.0% | 19.6% | -15.61 | -27.78 a -3.43 **◀** |
| anunciou_saida | cupom | 57 / 51 | 1.8% | 19.6% | -17.85 | -29.27 a -6.44 **◀** |

## plano_e_risco: mensal | risco alto

| Medida | Mensagem | n grupo / controle | Taxa grupo | Taxa controle | Efeito (pp) | IC95 (pp) |
|---|---|---|---|---|---|---|
| saiu | conteudo | 728 / 697 | 15.7% | 19.1% | -3.42 | -7.36 a +0.51 |
| saiu | desafio | 700 / 697 | 12.9% | 19.1% | -6.22 | -10.05 a -2.40 **◀** |
| saiu | cupom | 678 / 697 | 10.8% | 19.1% | -8.31 | -12.05 a -4.58 **◀** |
| anunciou_saida | conteudo | 696 / 674 | 12.8% | 18.1% | -5.31 | -9.14 a -1.49 **◀** |
| anunciou_saida | desafio | 677 / 674 | 10.2% | 18.1% | -7.91 | -11.60 a -4.22 **◀** |
| anunciou_saida | cupom | 655 / 674 | 7.8% | 18.1% | -10.31 | -13.87 a -6.76 **◀** |

## plano_e_risco: mensal | risco baixo

| Medida | Mensagem | n grupo / controle | Taxa grupo | Taxa controle | Efeito (pp) | IC95 (pp) |
|---|---|---|---|---|---|---|
| saiu | conteudo | 164 / 172 | 3.7% | 4.7% | -0.99 | -5.25 a +3.27 |
| saiu | desafio | 164 / 172 | 4.3% | 4.7% | -0.38 | -4.80 a +4.03 |
| saiu | cupom | 160 / 172 | 1.9% | 4.7% | -2.78 | -6.56 a +1.01 |
| anunciou_saida | conteudo | 164 / 172 | 4.3% | 8.1% | -3.87 | -9.00 a +1.25 |
| anunciou_saida | desafio | 162 / 172 | 1.2% | 8.1% | -6.90 | -11.33 a -2.48 **◀** |
| anunciou_saida | cupom | 159 / 172 | 2.5% | 8.1% | -5.62 | -10.38 a -0.87 **◀** |

## plano_e_risco: mensal | risco médio

| Medida | Mensagem | n grupo / controle | Taxa grupo | Taxa controle | Efeito (pp) | IC95 (pp) |
|---|---|---|---|---|---|---|
| saiu | conteudo | 476 / 502 | 7.8% | 8.4% | -0.59 | -4.01 a +2.82 |
| saiu | desafio | 521 / 502 | 8.1% | 8.4% | -0.31 | -3.67 a +3.06 |
| saiu | cupom | 501 / 502 | 5.0% | 8.4% | -3.38 | -6.46 a -0.29 **◀** |
| anunciou_saida | conteudo | 471 / 495 | 6.4% | 8.3% | -1.91 | -5.19 a +1.37 |
| anunciou_saida | desafio | 510 / 495 | 6.5% | 8.3% | -1.81 | -5.05 a +1.42 |
| anunciou_saida | cupom | 499 / 495 | 5.2% | 8.3% | -3.07 | -6.19 a +0.04 |

`◀` marca as diferenças em que o intervalo de 95% não inclui o zero.
