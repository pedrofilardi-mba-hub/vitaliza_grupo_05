# Modelo de churn (objetivo 4)

Código: `src/modelo_churn.py` · números: `saidas/modelo_churn.json` · nota de cada assinante: `dados/processados/score_2026-09-30.parquet` · decisões: D-059 (modelo) e D-060 (refino).

## Em três frases (para a diretoria)

1. **O modelo acha o dobro de cancelamentos que um sorteio:** se a Vitaliza mandar WhatsApp para os 10% de maior risco, 1 em cada 4,4 contatos vai para quem ia mesmo sair. No sorteio, seria 1 em cada 9.
2. **Mandar mensagem para quem parou de treinar há mais de um mês faz a pessoa sair:** a saída foi de 8% sem mensagem para 30% com mensagem. Essas pessoas ficam fora de qualquer campanha.
3. **O modelo é um ponto de partida, não uma bola de cristal:** acerta cerca de 1 em cada 5 que vão sair e perde força com o tempo, então precisa ser medido todo mês contra um grupo controle.

## O que foi feito

| Passo | Como |
|---|---|
| Pergunta | Quem vai desligar a renovação ou cancelar pelo site nos próximos 60 dias (D-053)? |
| Quem entra | Assinantes pagantes ativos na data, sem saída já anunciada (D-052) |
| Treino | 5 fotos da base, a cada 15 dias, de 31/03 a 31/05/2026: 60.448 linhas (14.381 assinantes), 15,6% saíram nos 60 dias seguintes. Antes de 31/03 não dá: os treinos detalhados começam em 01/01/2026 e as variáveis olham 90 dias. |
| Teste | Foto de 31/07/2026: 11.688 assinantes, 10,8% saíram até 29/09. **Um período que o modelo não viu.** |
| Teste limpo | Só o grupo controle da campanha de 10/08: 2.949 assinantes que não receberam mensagem, 334 saídas (11,3%) |
| Variáveis | As de uso, contrato, cobrança, onboarding, rede e suporte da base de corte. Idade e sexo não entram (LGPD). As variáveis de momento (`afetado_reajuste` e `versao_app`) também não (D-060). |
| Modelos | Regressão logística, Random Forest e XGBoost, contra um "chute" (ordenar por dias sem treinar) |

**Por que testar no grupo controle:** entre 31/07 e 29/09 houve a campanha de 10/08, que mudou quem saiu. Exemplo: um modelo que apontasse quem ia receber mensagem e sair por causa dela pareceria ótimo, sem prever nada sobre a vida normal. O controle não recebeu nada e mostra o acerto verdadeiro.

## Resultado no teste limpo (grupo controle)

| Modelo | AUC | PR-AUC | Nos 10% de maior risco (295), quantos saíram | Precisão | Recall | Lift |
|---|---|---|---|---|---|---|
| Chute (dias sem treinar) | 0,504 | 0,113 | 28 | 9,5% | 8,4% | 0,84 |
| Regressão logística | 0,659 | 0,190 | 66 | 22,4% | 19,8% | 1,98 |
| Random Forest | 0,672 | 0,221 | 70 | 23,7% | 21,0% | 2,10 |
| **XGBoost (escolhido)** | **0,693** | **0,237** | **67** | **22,7%** | **20,1%** | **2,01** |

**Por que o XGBoost, se a Random Forest pegou 3 a mais no topo:** com 295 contatos e 334 saídas, uma diferença de 3 pessoas é ruído. Pela reamostragem, o intervalo de 95% da diferença vai de −7 a +12; até a logística empata. No empate, decide o PR-AUC, que também olha o topo da lista, e nele o XGBoost ganha com folga (0,237 contra 0,221).

**Matriz de confusão do XGBoost, cortando nos 10% de maior risco (controle):**

| | Saiu | Ficou |
|---|---|---|
| **Marcado como risco** | 67 (contato útil) | 228 (contato desperdiçado) |
| **Não marcado** | 267 (escapou) | 2.387 |

**Por que cortar nos 10%:** é o tamanho que o WhatsApp comporta (1.500 por mês, cerca de 10% da base). O corte é uma decisão de negócio, não um número mágico como 0,5. Subir o corte economiza contatos e perde mais gente que vai sair; baixar faz o contrário. O valor final do corte vem da conta de ROI (Slide 5).

**Como ler, com exemplo:** de cada 100 assinantes que o modelo coloca no topo, 23 vão sair. Num sorteio, seriam 11. O modelo dobra o acerto do contato caro.

## O que mais pesa no risco

Plano (anual sai menos), sistema (iOS ou Android), quem é assinante antigo (antes do histórico), queda forte de treinos, tempo de casa, dias sem treinar, % de treinos em vídeo, posts, dias até a renovação e canal de aquisição. É uma importância global, do modelo como um todo; para explicar a nota de um cliente específico seria preciso o SHAP, que não está instalado.

## Dois achados que mudam o plano

### 1. A mensagem acorda quem está parado ("não acordar")

| Dias sem treinar em 31/07 | Saída sem mensagem (controle) | Saída com mensagem | Diferença |
|---|---|---|---|
| Até 7 dias | 11,1% (2.355) | 7,9% (6.981) | **−3,2 pp** (a mensagem ajuda) |
| 8 a 30 dias | 15,1% (372) | 15,0% (1.049) | 0 |
| Mais de 30 dias | 7,7% (222) | 30,4% (655) | **+22,7 pp** (a mensagem empurra para fora) |

É o "sleeping dog" da aula, medido num sorteio. Quem está parado há mais de um mês e não pensa na assinatura, ao receber a mensagem, lembra que paga e cancela. **Regra:** quem está sem treinar há mais de 30 dias não recebe campanha de retenção. Em 30/09 são 741 assinantes; 125 deles estavam entre os 10% de maior risco e saem da lista.

### 2. O modelo envelhece, e o refino ataca isso (D-060)

A primeira versão aprendia só com a foto de 31/05 e acertava muito no treino (AUC 0,85) e bem menos no teste (0,67). A janela de junho e julho teve um choque que não se repetiu:

| | Saída de jun a jul | Saída de ago a set |
|---|---|---|
| Afetados pelo reajuste | 17,5% | 8,8% |
| Android | 17,9% | 11,0% |
| Mensal | 18,5% | 11,4% |

Testamos três refinos no mesmo teste limpo:

| Versão | AUC | PR-AUC | Saídas no top 10% |
|---|---|---|---|
| D-059 (só 31/05) | 0,668 | 0,214 | 66 |
| 5 fotos | 0,682 | 0,228 | 64 |
| **5 fotos, sem variáveis de momento (escolhida)** | **0,693** | **0,237** | **67** |
| 5 fotos, sem momento, um modelo por plano | 0,682 | 0,218 | 70 |
| Árvores mais rasas | 0,689 | 0,227 | 66 |

- **Mais fotos** fazem um choque isolado pesar menos. **Tirar as variáveis de momento** impede o modelo de decorar o reajuste.
- O ganho é de **+0,026 de AUC** (IC 95% de +0,009 a +0,043): o único refino que não é ruído. A distância entre treino e teste caiu de 0,85 × 0,67 para 0,78 × 0,69.
- **Separar mensal e anual não ajudou:** pegou 3 a mais no topo, dentro do ruído, e o AUC caiu.
- **Consequência prática:** retreinar todo mês com fotos frequentes e medir sempre contra um grupo controle. Vai para o Slide 6 (riscos).

## A nota de 30/09 (o que vai para o CRM e para o app)

- O modelo final é treinado nas 5 fotos mais a de 31/07, a mais recente com resposta (72.136 linhas).
- Ele aprende quem recebeu mensagem em agosto e dá a nota **como se ninguém tivesse recebido**: é o risco sem contato. No controle, esse jeito acerta mais (AUC 0,664) do que ignorar a campanha (0,629).
- **O mapa saiu do modelo (D-060):** as medidas só existem a partir de 31/07 e somavam +0,008, menos que o ganho de ter mais história. O grupo de mapa segue para descrever o cliente e escolher o tom da mensagem.
- **12.503 assinantes pontuados.** Os 10% de maior risco são 1.250 (nota de 0,291 ou mais), 78% no plano mensal (contra 49% na base).
- Tirando os parados há mais de 30 dias, os 1.500 primeiros da lista têm nota de 0,267 ou mais, 83% no mensal.

## Comparação com o exemplo da Aula 8

O exemplo do professor chegou a AUC de 0,866 (Random Forest) e 0,883 (XGBoost). Para saber de onde vem a diferença, rodamos o nosso XGBoost mudando uma coisa de cada vez (`src/comparar_auc_aula.py`):

| Como medimos | AUC | Assinantes no teste | Taxa de saída |
|---|---|---|---|
| Nosso jeito: sem quem já anunciou, teste no futuro (31/07), só o grupo controle | **0,693** | 2.949 | 11,3% |
| Nosso, medindo no teste inteiro | 0,632 | 11.688 | 10,8% |
| Nosso, sorteando treino e teste em 31/07 (70/30) | 0,664 | 3.507 | 10,8% |
| **Nosso, mas mantendo quem já anunciou a saída** | **0,883** | 3.497 | 25,2% |
| Tudo do jeito do exemplo (com quem anunciou, sorteio, teste inteiro) | 0,878 | 4.210 | 25,7% |

**A diferença vem quase toda de um motivo: manter quem já anunciou a saída.** Exemplo: a Ana desligou a renovação em julho. Na foto de 31/07, o modelo vê "renovação desligada", dá nota máxima e "acerta". Esses casos viram um quarto da base (a taxa de saída sobe de 11% para 25%) e empurram o AUC para 0,88. Nós tiramos essas pessoas (D-052), porque não adianta mandar mensagem para quem já decidiu: elas seguem uma regra à parte.

As outras duas diferenças não aumentam o AUC. Sortear o teste na mesma data dá 0,664, e medir no teste inteiro dá 0,632, porque a campanha de agosto mudou quem saiu. Elas deixam o nosso teste mais próximo do uso real, mas não explicam o número maior do exemplo.

Com quem já anunciou, o nosso modelo chega a 0,88, igual ao da aula. Sem essas pessoas, 0,69 é o número que vale para decidir em quem agir.

## Limites

- **Acerto modesto:** AUC de 0,69. O modelo ordena melhor que o acaso, mas erra muito no indivíduo: 3 em cada 4 contatos do topo vão para quem ficaria.
- **Teste limpo pequeno:** 2.949 assinantes e 334 saídas; no top 10%, os três modelos empatam dentro do ruído; o XGBoost ganha no AUC e no PR-AUC.
- **Risco não é persuasão:** o modelo diz quem vai sair, não quem a mensagem segura. O filtro "não acordar" e o efeito da campanha por plano (D-056) completam a régua.
- **Envelhecimento:** mesmo com 5 fotos, o treino só cobre abril a julho de 2026. Retreinar todo mês e acompanhar contra um grupo controle.
- **Sem explicação por cliente:** a importância é global. Para dizer à pessoa por que ela recebeu a mensagem, faltaria o SHAP.
