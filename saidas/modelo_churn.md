# Modelo de churn (objetivo 4)

Código: `src/modelo_churn.py` · números: `saidas/modelo_churn.json` · nota de cada assinante: `dados/processados/score_2026-09-30.parquet` · decisão: D-059.

## Em três frases (para a diretoria)

1. **O modelo acha o dobro de cancelamentos que um sorteio:** se a Vitaliza mandar WhatsApp para os 10% de maior risco, 1 em cada 4,5 contatos vai para quem ia mesmo sair. No sorteio, seria 1 em cada 9.
2. **Mandar mensagem para quem parou de treinar há mais de um mês faz a pessoa sair:** a saída foi de 8% sem mensagem para 30% com mensagem. Essas pessoas ficam fora de qualquer campanha.
3. **O modelo é um ponto de partida, não uma bola de cristal:** acerta cerca de 1 em cada 5 que vão sair e perde força com o tempo, então precisa ser medido todo mês contra um grupo controle.

## O que foi feito

| Passo | Como |
|---|---|
| Pergunta | Quem vai desligar a renovação ou cancelar pelo site nos próximos 60 dias (D-053)? |
| Quem entra | Assinantes pagantes ativos na data, sem saída já anunciada (D-052) |
| Treino | Foto de 31/05/2026: 11.965 assinantes, 14,8% saíram até 30/07 |
| Teste | Foto de 31/07/2026: 11.688 assinantes, 10,8% saíram até 29/09. **Um período que o modelo não viu.** |
| Teste limpo | Só o grupo controle da campanha de 10/08: 2.949 assinantes que não receberam mensagem, 334 saídas (11,3%) |
| Variáveis | As de uso, contrato, cobrança, onboarding, rede e suporte da base de corte. Idade e sexo não entram (LGPD). |
| Modelos | Regressão logística, Random Forest e XGBoost, contra um "chute" (ordenar por dias sem treinar) |

**Por que testar no grupo controle:** entre 31/07 e 29/09 houve a campanha de 10/08, que mudou quem saiu. Exemplo: um modelo que apontasse quem ia receber mensagem e sair por causa dela pareceria ótimo, sem prever nada sobre a vida normal. O controle não recebeu nada e mostra o acerto verdadeiro.

## Resultado no teste limpo (grupo controle)

| Modelo | AUC | PR-AUC | Nos 10% de maior risco (295), quantos saíram | Precisão | Recall | Lift |
|---|---|---|---|---|---|---|
| Chute (dias sem treinar) | 0,504 | 0,113 | 28 | 9,5% | 8,4% | 0,84 |
| Regressão logística | 0,644 | 0,183 | 59 | 20,0% | 17,7% | 1,77 |
| Random Forest | 0,654 | 0,195 | 62 | 21,0% | 18,6% | 1,86 |
| **XGBoost** | **0,668** | **0,214** | **66** | **22,4%** | **19,8%** | **1,98** |

**Matriz de confusão do XGBoost, cortando nos 10% de maior risco (controle):**

| | Saiu | Ficou |
|---|---|---|
| **Marcado como risco** | 66 (contato útil) | 229 (contato desperdiçado) |
| **Não marcado** | 268 (escapou) | 2.386 |

**Por que cortar nos 10%:** é o tamanho que o WhatsApp comporta (1.500 por mês, cerca de 10% da base). O corte é uma decisão de negócio, não um número mágico como 0,5. Subir o corte economiza contatos e perde mais gente que vai sair; baixar faz o contrário. O valor final do corte vem da conta de ROI (Slide 5).

**Como ler, com exemplo:** de cada 100 assinantes que o modelo coloca no topo, 22 vão sair. Num sorteio, seriam 11. O modelo dobra o acerto do contato caro.

## O que mais pesa no risco

Plano (anual sai menos), tempo de casa, quem é assinante antigo (antes do histórico), sistema e loja de cobrança, falhas de GPS, chamado técnico, queda forte de treinos, dias sem treinar, posts e % de treinos em vídeo. É uma importância global, do modelo como um todo; para explicar a nota de um cliente específico seria preciso o SHAP, que não está instalado.

## Dois achados que mudam o plano

### 1. A mensagem acorda quem está parado ("não acordar")

| Dias sem treinar em 31/07 | Saída sem mensagem (controle) | Saída com mensagem | Diferença |
|---|---|---|---|
| Até 7 dias | 11,1% (2.355) | 7,9% (6.981) | **−3,2 pp** (a mensagem ajuda) |
| 8 a 30 dias | 15,1% (372) | 15,0% (1.049) | 0 |
| Mais de 30 dias | 7,7% (222) | 30,4% (655) | **+22,7 pp** (a mensagem empurra para fora) |

É o "sleeping dog" da aula, medido num sorteio. Quem está parado há mais de um mês e não pensa na assinatura, ao receber a mensagem, lembra que paga e cancela. **Regra:** quem está sem treinar há mais de 30 dias não recebe campanha de retenção. Em 30/09 são 741 assinantes; 155 deles estavam entre os 10% de maior risco e saem da lista.

### 2. O modelo envelhece

O modelo acerta muito no treino (AUC 0,85) e bem menos no teste (0,67). A janela de junho e julho teve um choque que não se repetiu:

| | Saída de jun a jul | Saída de ago a set |
|---|---|---|
| Afetados pelo reajuste | 17,5% | 8,8% |
| Android | 17,9% | 11,0% |
| Mensal | 18,5% | 11,4% |

O modelo aprendeu um padrão daquele momento, e parte dele não valeu depois. **Consequência prática:** retreinar todo mês e medir sempre contra um grupo controle. Vai para o Slide 6 (riscos).

## A nota de 30/09 (o que vai para o CRM e para o app)

- O modelo final é treinado em 31/07, a foto mais recente com resposta, e inclui as medidas do mapa (D-058), que somam +0,008 de AUC.
- Ele aprende quem recebeu mensagem em agosto e dá a nota **como se ninguém tivesse recebido**: é o risco sem contato. No controle, esse jeito acerta mais (AUC 0,664) do que ignorar a campanha (0,629).
- **12.503 assinantes pontuados.** Os 10% de maior risco são 1.250 (nota de 0,219 ou mais), 71% no plano mensal (contra 49% na base).
- Tirando os parados há mais de 30 dias, os 1.500 primeiros da lista têm nota de 0,195 ou mais, 78% no mensal.

## Comparação com o exemplo da Aula 8

O exemplo do professor chegou a AUC de 0,866 (Random Forest) e 0,883 (XGBoost). A diferença tem três motivos:

- **Ele manteve quem já tinha anunciado a saída.** Exemplo: quem desligou a renovação em julho é facílimo de "prever". Nós tiramos essas pessoas (D-052), porque não adianta mandar mensagem para quem já decidiu.
- **Ele sorteou treino e teste na mesma data.** Nós testamos no futuro, o que é mais difícil e mais próximo do uso real.
- **Ele mediu no teste inteiro.** Nós medimos no grupo controle, sem o efeito da campanha.

Nosso número é menor, mas é o que vale para decidir em quem agir.

## Limites

- **Acerto modesto:** AUC de 0,67. O modelo ordena melhor que o acaso, mas erra muito no indivíduo: 3 em cada 4 contatos do topo vão para quem ficaria.
- **Teste limpo pequeno:** 2.949 assinantes e 334 saídas; a diferença entre XGBoost e Random Forest (66 contra 62) está dentro do ruído. O XGBoost ganha em todas as métricas, mas por pouco.
- **Risco não é persuasão:** o modelo diz quem vai sair, não quem a mensagem segura. O filtro "não acordar" e o efeito da campanha por plano (D-056) completam a régua.
- **Envelhecimento:** retreinar todo mês e acompanhar contra um grupo controle.
- **Sem explicação por cliente:** a importância é global. Para dizer à pessoa por que ela recebeu a mensagem, faltaria o SHAP.
