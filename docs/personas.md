# Personas da Vitaliza

Quatro personas e um grupo à parte, a partir da segmentação escolhida (D-054) com a correção dos Parados (D-070). "O atleta" junta Intensos e Longões (D-055). Os **Parados** não viram persona: a régua não fala com eles ("não acordar"), então eles aparecem como **grupo à parte** (D-073, aceita).

Cada cartão começa por **quem é** a pessoa (como treina, de onde veio, o que quer) e só depois mostra a saída. A persona muda o **tom** da mensagem; quem recebe, por qual canal e com qual oferta é decidido pela régua (`docs/playbook_regua.md`, D-068 e D-069). Os exemplos de mensagem vêm dos textos aprovados no roteiro da IA (`docs/roteiro_mensagem.md`, D-074) e seguem a lista "nunca dizer": sem números da meta (ainda não definidos), sem recurso que o app não tem, sem promessa de resultado e sem insinuar que a pessoa parou.

**De onde vêm os números:**
- `src/personas.py` → `saidas/personas.json`.
- **Perfil, valor e gatilho:** base ativa de 30/09/2026 (14.753 assinantes).
- **Objetivo:** entre quem informou o objetivo no cadastro (cerca de 70% em todas as personas).
- **Saída:** a régua de 30/09 aplicada à base de 31/05/2026. Mede quem desligou a renovação ou cancelou pelo site nos 60 dias seguintes (D-053), sem quem já tinha anunciado a saída (D-052). A média da base é **14,8%**.
- **Sinais:** medidos em **duas datas**, 31/03 e 31/05. Um sinal só vira gatilho se aumentar a saída nas duas.
- **Gatilho:** quantas pessoas estão com o sinal **hoje** (30/09) e ainda não anunciaram a saída.

## Resumo

| | Quem é, em uma frase | % base | Saída em 60 dias | % das saídas | % da receita mensal | Com o gatilho hoje |
|---|---|---|---|---|---|---|
| **O novato que ainda está chegando** | Chegou há pouco, muitas vezes por influenciador, e ainda não tem rotina nem rede | 20,3% | **19,0%** | 28% | 22% | 164 (e 2.018 no 1º ou 2º mês) |
| **O atleta** | Treina muito ou longe, quase tudo na rua, com uma meta de prova | 19,7% | **17,8%** | 26% | 20% | 265 |
| **O corredor de rua no ritmo leve** | Veterano anual que corre pouco, mas ainda corre | 26,3% | 14,0% | 23% | 25% | 367 |
| **Quem treina em casa** | Treina em vídeo, com regularidade, buscando saúde e bem-estar | 28,7% | 10,5% (a menor) | 20% | 29% | 124 |
| *Parados (grupo à parte)* | *Anual antigo que não treina há meses* | *5,0%* | *10,7%* | *3%* | *4%* | *483 sem contato* |

As quatro personas e o grupo à parte cobrem 100% da base. Os gatilhos das personas somam **920 pessoas hoje**: o gatilho diz quando e com que tom falar com cada persona. Quem recebe WhatsApp não é decidido pelo gatilho, e sim pela nota de risco: os **1.500 de maior nota** (D-069). Todo gatilho vale só para quem treinou nos últimos 30 dias, a mesma linha da régua: quem passou disso está no "não acordar" (veja o quadro dos Parados). Os **2.250** que já desligaram a renovação seguem a regra à parte (D-052).

---

## 1. O novato que ainda está chegando

> "Assinei porque vi o perfil de uma influenciadora. Ainda estou descobrindo o app e não conheço ninguém por aqui."

**Quem é.**
- **Como treina:** mediana de 1,1 treino por semana, 43 minutos por treino, 72% ao ar livre.
- **De onde veio:** **27% vieram por influenciador**, contra 13% a 16% nas outras personas. Mediana de **1,3 mês de casa** e **nenhum seguidor**.
- **O que quer:** estética 23%, saúde 22%, companhia 16%.
- **Contrato:** 57% no plano mensal; 70% pagam pela loja do celular.
- **Tamanho:** 3.002 assinantes (20,3% da base), 22% da receita mensal.

**Conflito.** Ainda não criou rotina nem rede no app. Quem está no mensal decide de novo a cada mês. Quem veio por influenciador chega com uma expectativa que o app precisa cumprir rápido.

**Evidência.**
- **Saída:** **19,0%** em 60 dias, a maior das personas, e **28% de todas as saídas**.
- **Por plano:** mensal 22,0%; anual 14,7%.
- **Sinal confirmado nas duas datas:** quando o treino **cai forte** nas últimas 4 semanas, a saída sobe para 24,1% (contra 18,6% sem a queda) em 31/05, e para 24,5% (contra 19,4%) em 31/03.
- **Um alarme que não funciona aqui:** ficar 14 dias sem treinar **não** se confirma. Em março aumentava a saída (30,1% contra 19,3%), em maio não (18,2% contra 19,0%). Para o novato, o alarme é a queda do treino, e não a pausa.

**Gatilho.** Treino caiu forte nas últimas 4 semanas, entre quem treinou nos últimos 30 dias: **164 pessoas hoje** (106 mensais, 58 anuais). Além disso, os **2.018** no 1º ou 2º mês são o público da trilha de boas-vindas.

**Tom da mensagem.** Começo fácil, com uma meta curta, sem jargão de atleta. Exemplo aprovado (push, `docs/roteiro_mensagem.md`): *"{primeiro_nome}, que tal começar leve? Seu desafio de 6 semanas tem uma meta curta por semana. Escolha o primeiro treino."*

**Ação de produto (sem custo de contato).** Trilha de boas-vindas com plano de treino personalizado e sugestão de quem seguir. Hipótese a testar: o novato que segue pelo menos uma pessoa no 1º mês sai menos.

**Limite.**
- Não sabemos o que o influenciador prometeu.
- O chamado técnico pesava em maio (36,0% de saída com chamado, contra 18,2%), mas não tinha gente suficiente para medir em março e quase sumiu em setembro (14 pessoas). Saiu do gatilho; vale confirmar com a empresa se o app foi corrigido.

---

## 2. O atleta (Intensos + Longões)

> "Treino para provas. Quando termino uma, preciso da próxima meta, senão perco o motivo."

**Quem é.**
- **Como treina:** dois jeitos. Os **Intensos** (2.088) treinam 4 vezes por semana; os **Longões** (813) fazem treinos de 84 minutos. Quase tudo ao ar livre (80%).
- **De onde veio:** cerca de 9 meses de casa; 24% se declaram avançados, a maior fatia entre as personas.
- **O que quer:** saúde 22% e **desempenho 21%**, o dobro das outras personas.
- **Prova recente:** **5,0%** postaram uma prova concluída em setembro, contra 1,3% dos novatos.
- **Contrato:** 45% no plano mensal.
- **Tamanho:** 2.901 assinantes (19,7% da base), 20% da receita mensal.

**Conflito.** Treina para uma meta, e quando a meta é cumprida o motivo para pagar some. O post de prova concluída é **7,9 vezes** mais comum entre quem desliga a renovação (`saidas/motivos_desligamento.md`). Quem treina muito também sente mais qualquer falha do app (GPS, relógio).

**Evidência.**
- **Saída:** **17,8%** em 60 dias (Intensos 18,6%, Longões 14,9%), 26% das saídas. Treinar muito **não** segura a pessoa.
- **Por plano:** mensal 21,1%; anual 14,9%.
- **Sinal confirmado nas duas datas:** com **queda forte** do treino, 24,0% (contra 17,3%) em 31/05 e 29,9% (contra 18,0%) em 31/03.

**Gatilho.** Treino caiu forte ou post de prova concluída nos últimos 30 dias, entre quem treinou nos últimos 30 dias: **265 pessoas hoje** (125 mensais, 140 anuais).

**Tom da mensagem.** A próxima meta, sem prometer desempenho. Exemplo aprovado (push, `docs/roteiro_mensagem.md`): *"Sua próxima meta já tem plano. {primeiro_nome}, comece simples: entre no desafio de 6 semanas e escolha o 1º treino."* Falar da prova ("Correu a prova?") só para quem está no gatilho de prova concluída: para os outros 95% dos atletas, a frase seria falsa.

**Ação de produto.** Oferecer a próxima prova logo depois da anterior. Hipótese a testar: a próxima meta na semana seguinte à prova reduz o desligamento, comparando com quem recebe 30 dias depois.

**Limite.**
- Junta quem treina muito e quem treina longe; o cartão mostra os dois.
- A leitura de "prova concluída" é por palavras-chave.
- "Nenhum seguidor" aumenta a saída nas duas datas, mas pouco (19,2% contra 17,4% em 31/05).

---

## 3. O corredor de rua no ritmo leve

> "Corro há mais de um ano, mas ultimamente saio menos. O plano anual se renova sozinho."

**Quem é.**
- **Como treina:** 1,6 treino por semana, 46 minutos por treino, 80% ao ar livre. **Todos treinaram nos últimos 3 meses**: quem parou de vez agora está nos Parados (D-070).
- **De onde veio:** veterano, com 12,9 meses de casa e 2 seguidores.
- **O que quer:** saúde 27%, **companhia 19%**, estética 15%.
- **Contrato:** a persona mais anual (65%). A maior receita acumulada por pessoa entre as personas (mediana de R$ 463).
- **Tamanho:** 3.880 assinantes (26,3% da base), 25% da receita mensal.

**Conflito.**
- É veterano, mas está em ritmo baixo: 21% estão há 14 dias ou mais sem treinar.
- Como é anual, pode diminuir o ritmo e continuar pagando sem sentir. A decisão só chega na renovação.
- **907 (23%) já desligaram a renovação.**

**Evidência.**
- **Saída:** 14,0% em 60 dias, abaixo da média. Mas, por ser grande, a persona responde por **23% das saídas**.
- **Por plano:** mensal 17,9%; anual 11,1%.
- **Sinais confirmados nas duas datas:**
  - **queda forte** do treino: 23,5% (contra 12,6%) em 31/05 e 17,1% (contra 13,7%) em 31/03;
  - **14 dias ou mais sem treinar:** 18,3% (contra 13,7%) e 19,2% (contra 13,6%).

**Gatilho.** Treino caiu forte nas últimas 4 semanas, entre quem treinou nos últimos 30 dias: **367 pessoas hoje** (166 mensais, 201 anuais).

**Tom da mensagem.** No seu ritmo, ao ar livre. Sem "voltar" nem "retomar": todos no gatilho treinaram nos últimos 30 dias, e a palavra insinua o que a empresa vê. Exemplo aprovado (push, `docs/roteiro_mensagem.md`): *"{primeiro_nome}, bora pra rua? No seu ritmo, ao ar livre: 6 semanas montadas para você. Escolha o primeiro treino."*

**Ação de produto.** Grupos de corrida e desafios coletivos, que dão companhia e ritmo. É uma ideia para a empresa, e não para a mensagem: hoje o app só deixa marcar companhia (`docs/revisao_mensagens_ia.md`).

**Limite.**
- Com a correção, a persona perdeu os 548 parados e recebeu 280 pessoas que antes eram Intensos: treinam cerca de 3 vezes por semana e estavam na fronteira entre os dois grupos. No saldo, foi de 4.165 para 3.880 (D-070).
- O chamado técnico pesava em maio, mas não se confirma em março; saiu do gatilho.

---

## 4. Quem treina em casa

> "Treino na sala, com os vídeos, umas duas vezes por semana. É o meu momento."

**Quem é.**
- **Como treina:** 2,1 treinos por semana, 42 minutos por treino, **só 15% ao ar livre** (o resto em vídeo), 2 seguidores.
- **De onde veio:** 11,4 meses de casa.
- **O que quer:** saúde 26%, **bem-estar 25%**, companhia 20%. O bem-estar pesa 2 a 3 vezes mais que nas outras personas: 25% contra 8% a 10% entre quem informou o objetivo (17% contra 6% a 7% sobre todos).
- **Contrato:** 45% no plano mensal.
- **Tamanho:** 4.233 assinantes (28,7% da base), a **maior fatia da receita mensal (29%)**.

**Conflito.** A rotina é regular, mas depende de conteúdo novo. Quando a pessoa para por duas semanas, o hábito se rompe.

**Evidência.**
- **Saída:** **10,5%**, a menor das personas, e 20% das saídas.
- **Por plano:** mensal 13,7%; anual 7,4%.
- **Sinal confirmado nas duas datas:** ficar **14 dias ou mais sem treinar** dobra a saída: 21,4% (contra 9,9%) em 31/05 e 26,9% (contra 13,7%) em 31/03.
- **Já decidiram:** 528 já desligaram a renovação (12,5%).

**Gatilho.** De 14 a 30 dias sem treinar: **124 pessoas hoje** (63 mensais, 61 anuais). Quem passou dos 30 dias (69 pessoas) fica no "não acordar" da régua. O sinal medido em 31/03 e 31/05 foi "14 dias ou mais"; a faixa de 14 a 30 dias ainda não foi medida à parte.

**Tom da mensagem.** Uma rotina guiada, na sala, com cuidado de bem-estar. Sem anunciar "programa novo", que pode não existir. Exemplo aprovado (push, `docs/roteiro_mensagem.md`): *"Daqui a 6 semanas, uma rotina sua. {primeiro_nome}, 6 semanas de treinos guiados na sua sala. Escolha o primeiro agora."*

**Ação de produto.** Programas novos em vídeo com frequência. É a persona a **proteger**: a menor saída e a maior receita.

**Limite.**
- O % de vídeo não diz se a pessoa prefere treinar em casa ou se não tem onde treinar.
- O objetivo falta para cerca de 30% da base.

---

## Grupo à parte: os Parados

**Quem são.** Os **737** assinantes (5,0% da base) que **não treinaram nenhuma vez** nos 3 meses antes de 30/09 (D-070).
- **99,6% anuais**, com a maior antiguidade da base (mediana de 15,7 meses de casa) e mediana de **134 dias sem treinar**.
- O objetivo é parecido com o das outras personas (estética 22%, saúde 20%): o que os define é o comportamento, não o perfil.
- Respondem por 4% da receita mensal e têm a maior receita acumulada por pessoa (mediana de R$ 510).

**Por que não são uma persona.** A persona serve para dar o tom da mensagem, e a régua não manda mensagem para quem está parado. Em agosto, quem estava parado havia mais de 30 dias e recebeu mensagem saiu muito mais (de 7,7% para 30,4%, D-059): lembrar que paga por algo que não usa precipita a saída.

**Os números.**
- **254 (34,5%) já desligaram a renovação**: seguem a regra de reversão (D-052).
- **Os outros 483 seguem pagando em silêncio.** Em 31/05, quem estava parado e ainda não tinha desligado saiu **menos** que a média nos 60 dias seguintes: 10,7%, contra 14,8% da base. É o retrato do "não perturbe".

**A ação.** **Não acordar**: nenhum contato. Acompanhar a saída deles contra a de agosto.

**Dois "parados" diferentes: não confundir.**

| Nome | Regra | Quem decide | Quantos (30/09) |
|---|---|---|---|
| **Parados** (segmentação) | Zero treinos nos 3 meses antes do corte | A persona: tirar do K-means (D-070) | 737, contando os 254 que já desligaram |
| **Não acordar** (régua) | Mais de 30 dias sem treinar, entre quem ainda não desligou | O contato: ninguém recebe mensagem (`docs/playbook_regua.md`) | 741 |

- **483 pessoas estão nos dois**: os Parados que ainda não desligaram a renovação.
- **254 estão só nos Parados**: já desligaram, então a régua os coloca no grupo "já desligou" (D-052), e não no "não acordar".
- **258 estão só no "não acordar"**: estão numa pausa de 1 a 3 meses (mediana de 51 dias sem treinar), mas treinaram em jul-set e por isso continuam na sua persona. São 101 da Rua no ritmo leve, 69 do Treino em casa, 60 Longões e 28 Novatos.

**Os gatilhos seguem a régua.** Sem esse cuidado, 92 pessoas estariam no gatilho de uma persona e, ao mesmo tempo, no "não acordar" da régua: 69 do Treino em casa e 23 das outras três personas. Por isso todo gatilho vale só para quem treinou nos últimos 30 dias, e o total ficou em 920 (D-073).

---

## Prioridade preliminar

| Ordem | Persona | Por quê |
|---|---|---|
| 1 | O novato | A maior saída (19,0%) e 28% das saídas; ainda dá tempo de criar o hábito |
| 2 | O atleta | Saída alta (17,8%) apesar de treinar muito; o motivo (meta cumprida) é previsível |
| 3 | O corredor de rua no ritmo leve | Saída menor, mas 23% das saídas e 907 já desligaram |
| 4 | Quem treina em casa | A menor saída e a maior receita: proteger, sem gastar contato caro |
| — | *Parados* | *Não acordar; quem já desligou segue a regra de reversão* |

**Esta prioridade é preliminar.** Quem recebe contato, por qual canal e com qual oferta vem da régua: o risco de cada pessoa (modelo de churn), o efeito de cada mensagem na campanha de agosto e o custo dos canais (`docs/playbook_regua.md`). As personas dizem **como falar**; a régua diz **com quem**.

## Limites gerais

- **A saída vem de 31/05**, com a régua de hoje: uma pessoa pode ter mudado de grupo entre as datas.
- **Cruzamentos apontam suspeitos, não provam causa.** O efeito de cada ação só se mede com teste sorteado.
- **Idade, sexo e relógio não mudam entre as personas.** As citações acima são ilustrativas, e não falas reais.
- **Um sinal "confirmado" nas duas datas** só quer dizer que ele aumenta a saída nas duas; o tamanho da diferença também importa.
