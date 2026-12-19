# Plano de 10 semanas (atividade 4.2)

Decisão: **D-072** (proposta). Base: régua oficial (D-068), nota de corte (D-069) e base de 30/09/2026.
Vai para o **Slide 4** (marcos), com apoio nos Slides 5 (métricas) e 6 (plano B).

## Em uma frase

**De 02/11/2026 a 10/01/2027, a régua roda em duas ondas, sempre com um grupo sem contato para comparar, e com pontos de decisão nas semanas 4 e 9 cuja regra está escrita antes.** A onda 2 termina em 24/01/2027, fora das 10 semanas, porque o desafio tem 6 semanas. Ao fim das 10 semanas a Vitaliza sabe, com números dela, o que funciona e quanto rende.

**Por que um teste e não só um calendário:** o retorno de R$ 21,3 mil a R$ 57,7 mil por onda vem de efeitos estimados. O desafio foi medido uma vez, em agosto; o WhatsApp nunca foi medido. A diretoria aprova uma aposta com prazo, custo e regra de saída conhecidos.

## Quem é impactado

| Grupo | Quantos (30/09) | O que recebe |
|---|---|---|
| Ativos de maior nota (nota a partir de 26,7%) | 1.500 (1.241 mensais, 259 anuais) | Desafio por push e e-mail + WhatsApp; 300 sorteados ficam sem WhatsApp |
| Demais ativos | 10.262 | Desafio por push e e-mail |
| Sorteados sem contato (10% dos demais ativos) | cerca de 1.026 | Nada: é a régua de comparação do desafio |
| Sem treino há mais de 30 dias ("não acordar") | 741 | Nada |
| Já desligaram a renovação e ainda pagam em 02/11 | 1.766, todos anuais (1.017 treinando, 749 sem treino há mais de 30 dias) | Os 1.017: régua de recuperação (testes de resgate). Os 749: nada ("não acordar") |

**A ordem dos sorteios.** Primeiro, entre os 1.500 de maior nota, 300 sorteados ficam sem WhatsApp (recebem só push e e-mail): assim 1.200 recebem WhatsApp, como na nota de corte (D-069). Depois, entre os outros 10.262 ativos, 10% sorteados (cerca de 1.026) não recebem nada. Os 1.500 ficam fora desse segundo sorteio, para o teste do WhatsApp não perder tamanho. **Efeito no retorno:** como 10% dos demais ativos ficam sem o desafio, o retorno da onda cai até cerca de 10% em relação aos R$ 21,3 mil a R$ 57,7 mil da régua (D-068). É o preço de medir o desafio de novo.

**A lista da régua de recuperação muda até o início.** Na base de 30/09, 2.250 já tinham desligado a renovação. Desses, 484 param de pagar antes de 02/11 (os 168 mensais e 316 anuais) e saem da lista. Sobram 1.766, todos anuais: por isso a régua de recuperação não tem oferta para o mensal. A lista é atualizada na semana 0, com quem desligou a renovação depois de 30/09. Dos 1.766, 749 estão há mais de 30 dias sem treinar e ficam sem contato, pela mesma regra da régua ("não acordar", D-061): em agosto, a mensagem aumentou a saída de quem estava parado.

**Dois grupos parecidos, dois nomes.** "Não acordar" (régua, D-061) é quem está há mais de 30 dias sem treinar: 741 na base do modelo. "Parados" (segmentação, D-070) é quem não treinou nenhuma vez nos 3 meses antes do corte: 737 na base inteira. Os 483 Parados que estão na base do modelo já ficam sem contato na régua; os outros 254 já desligaram a renovação e também ficam sem contato, porque estão entre os 749 sem treino da régua de recuperação.

Quem executa: **CRM** (envios e listas), **Dados** (sorteios, retreino do modelo, medição), **Atendimento** (até 300 contatos por mês), **diretoria** (decisões das semanas 4 e 9 e do fim da onda 2).

## Semana a semana

| Semana | Datas | O que acontece | Quem |
|---|---|---|---|
| 0 | até 30/10 | Lista da recuperação atualizada (sai quem já parou de pagar, entra quem desligou depois de 30/09). Sorteios, nesta ordem: 300 dos 1.500 sem WhatsApp; 10% dos demais ativos sem contato; grupos da régua de recuperação. Listas carregadas no CRM. **Antes do primeiro envio:** validar a base legal e a necessidade de cada dado com o jurídico ou o encarregado de dados, e fixar o limite de queda do modelo (`docs/validacao_e_premissas.md`) | Dados, CRM, jurídico |
| 1 | 02/11 a 08/11 | **Onda 1 começa:** 1º push do desafio de 6 semanas e e-mail para os ativos; WhatsApp para 1.200. **Recuperação:** teste de resgate começa para os anuais que treinam (quem está sem treinar não recebe nada) | CRM, Atendimento |
| 2 | 09/11 a 15/11 | 2º push do desafio. Recuperação: segue o teste; entra quem desligou a renovação na semana | CRM |
| 3 | 16/11 a 22/11 | 3º push. Primeira leitura dos números (só acompanhamento, sem decidir) | CRM, Dados |
| 4 | 23/11 a 29/11 | **Decisão 1 (recuperação):** fica a oferta de resgate que mais fez religar a renovação, descontado o custo | Diretoria, Dados |
| 5 | 30/11 a 06/12 | **Acompanhamento do WhatsApp, sem decidir:** só 4 semanas de teste, e a métrica olha 60 dias. Para antes apenas se quem recebeu estiver saindo claramente mais (cerca de 9 pontos ou mais). Modelo retreinado com outubro e nova nota (base de 30/11). Recuperação: oferta vencedora para todos | Diretoria, Dados |
| 6 | 07/12 a 13/12 | 6º e último push da onda 1. WhatsApp de dezembro para os 1.500 de maior nota da nova base, com novo sorteio de 300 sem WhatsApp | CRM |
| 7 | 14/12 a 20/12 | **Onda 2 começa:** desafio de 6 semanas para os ativos da nova base (vai até 24/01). Mensagem escrita pela IA para metade dos contatados; a outra metade recebe o texto fixo | CRM, Dados |
| 8 | 21/12 a 27/12 | Onda 2 segue. Recuperação segue com a oferta vencedora | CRM |
| 9 | 28/12 a 03/01 | **Decisão 2 (WhatsApp):** aplica a regra de parada com o grupo de novembro, que já tem 8 semanas de acompanhamento, perto dos 60 dias da métrica. O grupo de dezembro confirma em janeiro | Diretoria, Dados |
| 10 | 04/01 a 10/01 | **Balanço:** onda 1 completa e onda 2 pela metade: retido em reais, custo total, o que fica como regra a partir de janeiro | Diretoria |
| depois | 11/01 a 24/01 | Onda 2 termina. **Decisão 3 (IA):** mensagem da IA contra texto fixo, com a onda 2 completa | Diretoria, Dados |

**Regra do enunciado respeitada:** no máximo um push por semana por assinante. O desafio tem 6 semanas, então cada onda manda um push semanal e nada mais por push. As ondas não se sobrepõem: a onda 1 vai das semanas 1 a 6 e a onda 2, das semanas 7 a 12.

## O que se mede

A métrica principal é **quem desligou a renovação**, a mesma coisa que o modelo prevê (D-053). Ela aparece em semanas, também no anual, que só para de pagar na renovação.

| Marco | Pergunta | Métrica | Contra quem |
|---|---|---|---|
| Semana 4 | Qual resgate traz de volta quem desligou? | % que religou a renovação antes de expirar, menos o custo da oferta, olhando à parte quem está sem treinar | Grupo da recuperação sem contato |
| Semana 9 | O WhatsApp evita saídas além do push e do e-mail? | Diferença de saída entre os 1.200 e os 300 de novembro | Os 300 sem WhatsApp |
| Semana 5 | O modelo continua acertando? | Precisão nos 10% de maior nota | Teste de agosto: 22,7% |
| Semana 9 | O desafio ainda funciona? | Diferença de saída entre contatados e o grupo sem contato | Os 10% sem contato |
| Fim da onda 2 (24/01) | A mensagem da IA é melhor que o texto fixo? | Diferença de saída entre as duas metades | Texto fixo |
| Todas | Estamos dentro do orçamento? | Custo do mês (canais, descontos e IA) | R$ 40.000 por mês |
| Todas | Algum parado foi contatado? | Contagem | Deve ser zero |

## As regras de decisão, escritas antes

| Decisão | Se... | Então |
|---|---|---|
| WhatsApp (semana 9; na semana 5, só a parada por dano) | quem recebeu saiu cerca de 9 pontos ou mais a menos | Mantém o WhatsApp |
| | saiu igual ou mais | Para; os R$ 480 por mês vão para a régua de recuperação |
| | ficou no meio | Inconclusivo: segue em janeiro e decide com novembro e dezembro juntos, que dobram os grupos |
| Recuperação (semana 4) | uma oferta trouxe mais gente de volta que o grupo sem contato, pagando o custo | Ela vira regra para todos que desligarem a renovação |
| | nenhuma oferta pagou o custo | Fica só o lembrete por push e e-mail, que quase não custa |
| Modelo (semana 5) | a precisão nos 10% de maior nota caiu abaixo do limite fixado na semana 0 (hoje 22,7%; proposta de limite: 17%) | Volta ao modelo anterior e investiga antes de usar a nova nota |
| IA (fim da onda 2) | a mensagem da IA não reduz a saída em relação ao texto fixo | Fica o texto fixo, que é mais barato |

**Por que cerca de 9 pontos:** com 1.200 contra 300, só o acaso já faz os grupos diferirem alguns pontos. Abaixo disso, não dá para separar efeito de sorte (conta em `saidas/nota_corte.md`).

**Por que decidir o WhatsApp só na semana 9:** a métrica olha 60 dias (D-053). Na semana 5, o grupo de novembro tem só 4 semanas, e um efeito pequeno ainda não apareceu. Na semana 9, já são 8 semanas.

## Plano B (Slide 6)

- **O desafio parou de funcionar no mensal:** o cupom de 30% também reduziu a saída do mensal em agosto (D-056); vira a alternativa, com custo de desconto dentro dos R$ 40 mil.
- **No anual, nunca cupom nem conteúdo:** os dois aumentaram a saída em agosto. Se o desafio falhar, o anual fica só com a régua de recuperação na renovação.
- **O modelo piorou:** usa a nota anterior até o problema ser entendido.
- **O orçamento apertou:** corta primeiro o CS (R$ 18 por atendimento), depois o WhatsApp; push e e-mail ficam.

## O que ainda não está neste plano

- **A régua de recuperação ainda não tem número de retorno:** só existe depois do teste das semanas 1 a 3.
- **O custo da mensagem com IA** vem da atividade 4.3 e entra na conta do orçamento antes da semana 7.
- **Os tetos de janeiro** são supostos iguais aos de novembro e dezembro, os únicos que o enunciado dá.
