# Segmentação escolhida (D-054, com a correção da D-070)

Cenário escolhido: K-means com **5 variáveis de comportamento, sem o plano**, e **5 grupos**, na base ativa de 30/09/2026 (14.753 assinantes). Processo de escolha: `saidas/clusters_cenarios.md`. Código: `src/clusters.py`.

**Parados (D-070, proposta):** antes do K-means, quem não treinou nenhuma vez nos 3 meses antes do corte (737 assinantes) vira o grupo **Parados**, por regra. Sem treino não existe "minutos por treino", e a versão anterior punha a mediana de todos nesse buraco (43 minutos), o que levava os parados para a "Rua no ritmo leve". O K-means roda nos outros 14.016.

Os grupos foram formados **sem nenhuma informação de saída**. A saída histórica abaixo só descreve os grupos: a régua de 30/09 foi aplicada às mesmas variáveis montadas em 31/05/2026, e medimos quem desligou a renovação ou cancelou pelo site nos 60 dias seguintes (D-053), sem quem já tinha anunciado (D-052). Taxa da base: 14,8%.

Qualidade (nos 14.016 do K-means): silhueta 0,24, estabilidade 0,97 (outra semente e metade da base).

Janelas das variáveis: tempo de casa e seguidores no retrato de 30/09; treinos por semana e minutos por treino em jul–set/2026; % ao ar livre em jan–set/2026. O % ao ar livre usa a janela maior porque mede um hábito e precisa de treinos suficientes: em jul–set, 583 dos que treinaram têm um treino só (D-071; teste em `src/clusters_janela_ar_livre.py`).

Cotovelo e silhueta, de 3 a 7 grupos (inércia: o espalhamento dentro dos grupos; quanto menor, mais juntos):

| Grupos | Inércia | Queda | Silhueta |
|---|---|---|---|
| 3 | 46.280 | — | 0,221 |
| 4 | 38.926 | -7.354 | 0,242 |
| 5 | 34.381 | -4.545 | 0,240 |
| 6 | 30.608 | -3.773 | 0,228 |
| 7 | 27.769 | -2.839 | 0,234 |

O cotovelo não é nítido: a maior queda é de 3 para 4 grupos. Com silhuetas parecidas, ficamos com 5 pela estabilidade e pelo sentido de negócio (D-054).

| Grupo | % base | Meses de casa | Treinos/sem | Min/treino | % ar livre | Seguidores | % mensal | % receita mensal | Saída 60d (31/05) | % das saídas |
|---|---|---|---|---|---|---|---|---|---|---|
| Novatos | 20,3% | 1.3 | 1.08 | 43.2 | 72,0% | 0 | 57,3% | 21,8% | 19,0% | 28,1% |
| Treino em casa | 28,7% | 11.4 | 2.08 | 41.5 | 15,0% | 2 | 44,8% | 29,0% | 10,5% | 19,7% |
| Rua no ritmo leve | 26,3% | 12.9 | 1.62 | 45.6 | 80,0% | 2 | 35,0% | 25,4% | 14,0% | 23,2% |
| Intensos | 14,1% | 8.6 | 4.0 | 45.1 | 79,0% | 1 | 49,5% | 14,6% | 18,6% | 21,4% |
| Longões | 5,5% | 9.8 | 1.38 | 84.5 | 82,0% | 1 | 32,3% | 5,3% | 14,9% | 4,5% |
| Parados | 5,0% | 15.7 | 0.0 | — | 79,0% | 2 | 0,4% | 4,0% | 10,7% | 3,0% |

## O que mais pesa na saída, dentro de cada grupo (31/05)

**Novatos** · saída 19,0%
- Chamado técnico (90 dias): 36,0% com o sinal × 18,2% sem (111 pessoas com o sinal)
- Plano mensal: 22,0% com o sinal × 14,7% sem (1543 pessoas com o sinal)
- Treino caiu forte (4 semanas): 24,1% com o sinal × 18,6% sem (191 pessoas com o sinal)

**Treino em casa** · saída 10,5%
- 14+ dias sem treinar: 21,4% com o sinal × 9,9% sem (168 pessoas com o sinal)
- Plano mensal: 13,7% com o sinal × 7,4% sem (1641 pessoas com o sinal)
- Pagava o preço antigo (reajuste): 13,8% com o sinal × 7,8% sem (1519 pessoas com o sinal)

**Rua no ritmo leve** · saída 14,0%
- Treino caiu forte (4 semanas): 23,4% com o sinal × 12,6% sem (388 pessoas com o sinal)
- Plano mensal: 17,9% com o sinal × 11,1% sem (1281 pessoas com o sinal)
- Chamado técnico (90 dias): 20,1% com o sinal × 13,6% sem (214 pessoas com o sinal)

**Intensos** · saída 18,6%
- Treino caiu forte (4 semanas): 27,5% com o sinal × 17,9% sem (153 pessoas com o sinal)
- Chamado técnico (90 dias): 25,9% com o sinal × 17,6% sem (236 pessoas com o sinal)
- Plano mensal: 22,2% com o sinal × 15,1% sem (1006 pessoas com o sinal)

**Longões** · saída 14,9%
- Chamado técnico (90 dias): 25,0% com o sinal × 14,1% sem (40 pessoas com o sinal)
- Nenhum seguidor: 23,2% com o sinal × 12,4% sem (125 pessoas com o sinal)
- Anual que renova nos 60 dias: 19,1% com o sinal × 14,5% sem (42 pessoas com o sinal)

**Parados** · saída 10,7%
- Entrou com cupom: 15,9% com o sinal × 10,2% sem (44 pessoas com o sinal)
- Nenhum seguidor: 12,2% com o sinal × 10,4% sem (74 pessoas com o sinal)
- Anual que renova nos 60 dias: 10,8% com o sinal × 10,6% sem (74 pessoas com o sinal)

## Limites

- Cruzamentos apontam suspeitos, não provam causa.
- A saída histórica usa a régua de 30/09 em 31/05: os grupos são os mesmos, mas cada pessoa pode ter mudado de grupo entre as datas.
- Receita mensal estimada pelo preço de tabela e pela taxa do canal (enunciado, seção 03); cupons não descontados.
- Idade, sexo e relógio não mudam entre os grupos: as personas se diferenciam pelo comportamento, não pelo perfil demográfico.
