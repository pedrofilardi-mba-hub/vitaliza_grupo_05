# Validação do modelo, premissas do retorno e reconciliação dos números

Resposta às perguntas de um revisor externo do Board Deck. Nada aqui muda um número do deck: reúne, num lugar só, o que já estava calculado em `saidas/` e no `DECISOES.md`, para o conselho conseguir reconstruir a avaliação do modelo e as contas.

## 1. Quem recebe WhatsApp: os números do teste

| O que | Quantos | De onde vem |
|---|---|---|
| Elegíveis: ativos de maior nota (nota a partir de 26,7%) | **1.500** (1.241 mensais e 259 anuais) | D-069 |
| Sorteados para **não** receber WhatsApp (controle) | **300** | D-069, D-072 |
| **Recebem** WhatsApp | **1.200** | 1.500 − 300 |
| Custo do WhatsApp no teste | R$ 480 por mês (1.200 × R$ 0,40) | D-069 |
| Custo se os 1.500 recebessem | R$ 600 por mês | usado no custo de R$ 718 da régua |

- **Como é sorteado:** na semana 0, entre os 1.500, 300 pessoas ao acaso ficam sem WhatsApp (recebem só push e e-mail). Depois, entre os demais ativos, 10% ao acaso não recebem nada. Os 1.500 não entram no segundo sorteio (`docs/plano_10_semanas.md`).
- **Os R$ 718 do slide 5** são a régua inteira com WhatsApp para os 1.500 (R$ 118 de push e e-mail + R$ 600). No teste, o custo é de cerca de R$ 598.
- **Atendimento (CS):** o Caminho B do slide 3 conta até 300 atendimentos por mês (teto do enunciado, R$ 5.400). A recomendação é um piloto de 100, com grupo controle. Não confundir esses 300 com os 300 sorteados sem WhatsApp.

## 2. O que "acerta 1 em 5" quer dizer

São duas medidas diferentes, e a que importa para decidir quem recebe contato é a segunda.

| Medida | Valor | Como ler |
|---|---|---|
| **Cobertura** (recall) | 20,1% | Dos assinantes que saem, o modelo coloca 1 em cada 5 entre os 10% de maior nota |
| **Acerto do contato** (precisão) | 22,7% | Dos 10% de maior nota, **23 em cada 100 saem**, contra **11 em cada 100** na base (lift de 2,01) |

- **Definição de churn do modelo (D-053):** o assinante desligar a renovação automática ou cancelar pelo site nos 60 dias seguintes ao corte. Não é "a assinatura terminou", porque o anual só termina na renovação.
- **População avaliada:** pagantes ativos no corte, sem saída já anunciada (D-052).
- **Em quem o modelo roda:** 12.503 assinantes. Os 2.250 que já desligaram a renovação ficam fora e seguem a regra de recuperação.

## 3. Como o modelo foi validado

| Passo | Como |
|---|---|
| Treino | 5 fotos da base, a cada 15 dias, de 31/03 a 31/05/2026: 60.448 linhas, 15,6% saíram nos 60 dias seguintes |
| Teste | Foto de 31/07/2026, **um período que o modelo não viu** |
| Teste limpo | Só o grupo controle da campanha de 10/08 (2.949 assinantes que não receberam mensagem, 334 saídas, 11,3%), para a campanha não distorcer o resultado |
| Comparação com uma regra simples | Ordenar por dias sem treinar (o "chute") |
| Vazamento de dados | Nada medido depois do corte entra no modelo; o `assinaturas.csv` (retrato de 01/10) não é usado; as variáveis de momento `afetado_reajuste` e `versao_app` ficaram de fora (D-060); idade e sexo não entram (LGPD) |

| Modelo (nos 10% de maior risco, 295 pessoas) | AUC | Saíram | Precisão | Lift |
|---|---|---|---|---|
| Chute (dias sem treinar) | 0,504 | 28 | 9,5% | 0,84 |
| Regressão logística | 0,659 | 66 | 22,4% | 1,98 |
| Random Forest | 0,672 | 70 | 23,7% | 2,10 |
| **XGBoost (escolhido)** | **0,693** | **67** | **22,7%** | **2,01** |

O XGBoost foi escolhido no empate técnico com a Random Forest (3 pessoas de diferença, dentro do ruído; intervalo de 95% de −7 a +12) pelo PR-AUC. Fonte: `saidas/modelo_churn.md`.

### Como a queda de desempenho será monitorada

- **Métrica:** a precisão nos 10% de maior nota, hoje de 22,7%, comparada com o grupo sem contato.
- **Quando:** na semana 5 do plano, com o modelo retreinado com outubro (D-072).
- **Limite:** o plano diz só "muito abaixo de 22,7%". **Falta o grupo fixar um número antes da semana 0.** Sugestão para decidir: voltar à nota anterior se a precisão cair abaixo de 17%, o ponto no meio entre a taxa da base (11,3%) e a de hoje (22,7%). É uma proposta, e não uma decisão.

## 4. Premissas das contas de retorno

Retorno por onda: **R$ 21,3 mil (prudente) a R$ 57,7 mil (provável)**, em margem líquida (D-061, D-067, D-068).

| Premissa | Valor | Fonte |
|---|---|---|
| Efeito de cada mensagem | Medido no sorteio de 10/08, por segmento, contra o controle; cenário provável = efeito medido, prudente = limite do intervalo de 95% mais perto de zero | D-056, `saidas/regua_contato.md` |
| Valor de quem fica, mensal | (mensalidade líquida − R$ 4,20 de custo de servir) × **3 meses** = R$ 89,16 | D-061 |
| Valor de quem fica, anual | anuidade líquida − 12 × R$ 4,20 = R$ 204,52 (uma renovação) | D-061 |
| Desligamento evitado que vira permanência | Só conta quem sairia de fato: **96,7% no mensal e 83,6% no anual** | D-067 |
| Custos de contato | E-mail R$ 0,01, WhatsApp R$ 0,40, atendimento R$ 18; cupom mensal R$ 35,91 e anual R$ 25 | enunciado |
| Receita líquida | Sem as taxas da loja e do meio de pagamento; só o efeito incremental do contato | `AGENTS.md` |
| Grupo sem contato | O sorteio de 10% dos demais ativos reduz o retorno em até 10% (preço de medir o desafio de novo) | D-072 |

- **O CAC de R$ 118 não entra na conta de retorno.** Ele só dimensiona o problema no slide 1: repor quem sai custa 924 × R$ 118 ≈ R$ 109 mil por mês. A conta de retorno compara o valor de manter quem ficou com o custo do contato.
- **Limite principal:** o efeito do desafio vem de uma única campanha, e o do WhatsApp e do atendimento nunca foi medido.

## 5. Reconciliação das bases e períodos

| Número | O que é | Base e período |
|---|---|---|
| **6,6% por mês e 924 saídas** | Saídas por mês, em média, de jan a set/2026 | Média de 924,4 perdas ÷ 13.983 assinantes pagantes no início de cada mês. Em setembro, 5,0% |
| **14.753** | Assinantes ativos em 30/09/2026 | Foto do fim do período, por isso é maior que a base média |
| 12.503 + 2.250 = 14.753 | 12.503 no modelo (11.762 contatados + 741 sem contato) e 2.250 que já desligaram a renovação | 30/09/2026 |
| **920** | Soma dos gatilhos das quatro personas (164 + 265 + 367 + 124) | 30/09/2026, só quem treinou nos últimos 30 dias. O gatilho diz *quando* e com que *tom* falar, e não quem recebe WhatsApp |
| 737 e 741 | Parados da segmentação (zero treinos em 3 meses) e "não acordar" da régua (mais de 30 dias sem treinar) | Só 483 estão nos dois (D-070) |

## 6. Privacidade: passo antes do piloto

Dados de treino e frequência pedem cuidado (LGPD, art. 11), e a nota é uma decisão automatizada (art. 20). Antes do primeiro envio (semana 0):

1. Validar a **base legal** com o jurídico ou o encarregado de dados.
2. Confirmar a **necessidade de cada dado** que a IA recebe (hoje: primeiro nome, tipo de treino favorito e semanas de casa).
3. Conferir o **texto de descadastro** e o caminho para pedir revisão da decisão.

## 7. Trocas feitas nos slides

Já aplicadas em `entrega/18-12/board_deck_vitaliza.pdf`. As páginas do PDF são imagens com uma camada de texto, então as linhas trocadas foram refeitas em Arial, parecida com a fonte original, mas não idêntica. Se o Felipe tiver o arquivo editável, vale reaplicar as trocas lá para manter a fonte.

| Slide | Antes | Depois |
|---|---|---|
| 1 | (nada sobre o denominador) | Nota: "o 6,6% é a média de jan a set/2026 sobre a base de cada mês (cerca de 14 mil assinantes); os 14.753 são a base de 30/09/2026" |
| 4 | "os 1.500 ativos de maior risco recebem WhatsApp, e 300 sorteados ficam de controle" | "dos 1.500 ativos de maior risco, 1.200 recebem WhatsApp e 300 sorteados são o controle" (os marcos já diziam 1.200) |
| 6 | "O modelo acerta 1 em 5 e perde força com o tempo" | "Perde força; no topo, 23 em 100 saem (11 na base)" |
| 6 | "Precisão medida na semana 5; se cair, volta à nota anterior" | "Precisão na semana 5; abaixo de 17%, volta à nota anterior" (17% é proposta, a confirmar pelo grupo) |
| 6 | "reter o assinante precisa de base legal clara" | "reter o assinante exige base legal validada pelo jurídico antes do envio" |
