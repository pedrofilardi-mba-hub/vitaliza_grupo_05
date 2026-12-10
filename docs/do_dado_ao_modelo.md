# Do dado ao modelo: o coração do trabalho, passo a passo

Este guia explica, em linguagem simples, como o grupo saiu dos arquivos do case e chegou aos grupos de assinantes (segmentação) e à nota de risco de cada um (modelo de churn). Cada passo diz **o que fizemos**, **por quê** e **um exemplo**. As decisões citadas (D-xxx) estão no [DECISOES.md](../DECISOES.md).

Para ver o modelo rodando na sua máquina, com explicação na tela: `src/exemplo_modelo.py` (leva de 1 a 3 minutos).

---

## Visão geral em 6 passos

| Passo | Pergunta | Resultado |
|---|---|---|
| 1 · Limpar | Os dados estão certos? | 12 arquivos limpos, batendo com o enunciado |
| 2 · Tirar a foto | Como estava cada assinante num dia? | Uma linha por assinante, com o que se sabia até aquele dia |
| 3 · Segmentar | Quem são os assinantes? | 5 grupos de comportamento e 4 personas |
| 4 · Definir o alvo | O que exatamente vamos prever? | "Vai desligar a renovação nos próximos 60 dias?" |
| 5 · Treinar e testar | Qual modelo acerta mais, num período que não viu? | XGBoost: acha o dobro de quem sai em comparação com o acaso |
| 6 · Usar a nota | Em quem agir? | A régua de contato, que junta a nota com o teste de agosto |

---

## Passo 1 · Limpar os dados

**O que fizemos:** conferimos os 12 arquivos em cinco aspectos (está completo? os valores fazem sentido? bate entre arquivos? tem repetição? as datas estão certas?) e registramos cada correção como uma decisão.

**Exemplo:** o preço aparecia como `34.90` num lugar e `R$ 34,90` em outro; o treino aparecia como `corrida` e como `run`. Havia também 9.383 treinos registrados duas vezes, pelo app e pelo relógio, o que faria quem usa relógio parecer treinar mais.

**Por que importa:** um erro aqui contamina tudo o que vem depois. Por isso a limpeza confere os números contra o enunciado (`saidas/limpeza_conferencia.md`).

---

## Passo 2 · Tirar a "foto" da base

**O que fizemos:** montamos a base num dia de corte. Cada linha é um assinante, e cada coluna é algo que se sabia **até aquele dia**: plano, tempo de casa, treinos nas últimas semanas, posts, chamados de suporte.

**Exemplo de uma linha:** "mensal, 4 meses de casa, 6 treinos nas últimas 4 semanas, 12 dias sem treinar, 1 chamado técnico, entrou por influenciador".

**Por que importa:** o modelo não pode "espiar o futuro". Se a foto de 31/05 usasse algo de junho, o modelo pareceria ótimo no papel e falharia na vida real. Fazemos fotos em vários dias (31/03, 15/04, 30/04, 15/05, 31/05, 31/07 e 30/09), sempre com a mesma regra.

---

## Passo 3 · Segmentar: quem são os assinantes

**A ideia, com uma analogia:** imagine arrumar um guarda-roupa juntando as peças parecidas, sem que ninguém diga as categorias. O K-means faz isso com os assinantes: junta quem se comporta de forma parecida. **Ele não sabe quem saiu**: os grupos nascem só do comportamento.

**As variáveis escolhidas (5):** tempo de casa, treinos por semana, minutos por treino, % de treinos ao ar livre e seguidores. Escolhemos por variedade (cada uma conta algo diferente) e qualidade do dado, nunca por "separar quem sai".

**Ficaram de fora, e por quê:**
- **Idade, sexo e relógio:** quase iguais em todos os grupos, e sensíveis (LGPD).
- **Objetivo e nível:** 30% não responderam ao cadastro.
- **O plano (mensal ou anual):** por ser só 0 ou 1, ele "mandava" na separação. Os grupos viravam apenas "mensal" e "anual", o que já sabíamos.

**Ajustar a escala, com exemplo:** sem ajuste, 10 minutos a mais num treino pesariam mais que a diferença entre 1 e 72 meses de casa. Por isso cortamos os extremos, usamos logaritmo no tempo de casa e deixamos todas as variáveis na mesma escala (média 0, desvio 1).

**Como escolhemos:** rodamos 210 combinações (de 3 a 6 variáveis, de 3 a 7 grupos) e medimos três coisas:
- **Silhueta:** o quanto cada assinante está mais perto do próprio grupo do que do vizinho (de −1 a 1).
- **Tamanho do menor grupo:** nenhum grupo pode ter menos de 5% da base.
- **Estabilidade:** rodando de novo, com outra semente ou com metade da base, os grupos se repetem?

Levamos 4 cenários ao grupo e escolhemos o que isola os novatos e cabe numa frase por grupo (D-054).

**Os 5 grupos (30/09/2026, 14.753 assinantes):**

| Grupo | % da base | Como é | Saída em 60 dias (medida em 31/05) |
|---|---|---|---|
| Novatos | 20% | 1 mês de casa, treina 1 vez por semana | 19,0% |
| Treino em casa | 30% | Só 15% dos treinos ao ar livre: treina em casa, com vídeos | 10,5% |
| Rua no ritmo leve | 28% | Rua, 1,4 treino por semana, mais tempo de casa | 13,6% |
| Intensos | 16% | Quase 4 treinos por semana | 17,9% |
| Longões | 6% | Treinos de 84 minutos | 15,5% |

Intensos e Longões viraram uma persona só, "o atleta" (D-055). Ficaram 4 personas.

**A saída entra só depois:** os grupos foram formados sem ela. Só depois medimos quanto cada grupo saiu, para descrever e priorizar.

**O que está em revisão (avaliação da parcial):** quem não treinou nos três meses recebeu a duração típica de treino (43 minutos), como se treinasse. Por isso a "Rua no ritmo leve" juntou quem parou de vez e quem só desacelerou. A correção está no [plano de trabalho](plano_de_trabalho.md).

---

## Passo 4 · Definir o que vamos prever

**A pergunta:** "este assinante vai **desligar a renovação** (ou cancelar pelo site) nos próximos 60 dias?" (D-053).

**Por que "desligar" e não "sair":** quem paga pela loja (70% da base) cancela nas configurações do celular. A Vitaliza recebe primeiro o aviso "renovação desligada" e só depois, no fim do período pago, o aviso "expirou". O desligamento é o primeiro sinal, e é quando ainda dá para agir.

**Quem fica fora (D-052):** quem **já** desligou a renovação. Exemplo: a Ana desligou em 15/09. Em 30/09, não precisamos de modelo para saber que ela vai sair. Ela segue uma regra à parte. Se ficasse no modelo, ele "acertaria o óbvio" e pareceria melhor do que é.

---

## Passo 5 · Treinar e testar

### Como testar de forma honesta

**Treino:** as 5 fotos de 31/03 a 31/05 (60.448 linhas). Para cada uma, já sabemos quem desligou nos 60 dias seguintes. É o "livro de exercícios resolvidos".

**Teste:** a foto de 31/07, um período que o modelo nunca viu. É a "prova".

**Só o grupo controle:** em 10/08 a Vitaliza mandou mensagens para 3/4 da base, e a mensagem mudou quem saiu. Por isso a prova usa só quem não recebeu nada (2.949 assinantes, 334 desligaram, 11,3%).

**Por que não sortear 70% para treino e 30% para teste**, como no exemplo da aula: a Vitaliza vai usar o modelo para prever o futuro. O teste precisa imitar isso, usando o passado para prever um período depois.

### Os quatro jeitos de ordenar comparados

| Jeito | Como funciona | Analogia |
|---|---|---|
| Chute | Ordena por dias sem treinar | A régua de quem não tem modelo |
| Regressão logística | Soma pesos: mensal soma risco, tempo de casa diminui | Uma receita com ingredientes e quantidades |
| Random Forest | 500 árvores de perguntas ("é mensal? treinou nas últimas 2 semanas?"); a nota é a média dos votos | Um júri de 500 pessoas, cada uma olhando um pedaço |
| XGBoost | Árvores em sequência, cada uma corrigindo os erros das anteriores | Um aluno que refaz só os exercícios que errou |

### As duas medidas

- **AUC:** sorteie uma pessoa que saiu e uma que ficou. AUC é a chance de o modelo dar nota maior para quem saiu. 0,50 é uma moeda; 1,00 é perfeito.
- **Top 10%:** contatando os 10% de nota mais alta (cerca do teto de 1.500 WhatsApps por mês), quantos iam mesmo sair? O **lift** diz quantas vezes isso é melhor que contatar ao acaso.

### O resultado (teste limpo, D-060)

| Jeito | AUC | Dos 295 do topo, quantos saíram | Lift |
|---|---|---|---|
| Chute | 0,504 | 28 | 0,84 |
| Regressão logística | 0,659 | 66 | 1,98 |
| Random Forest | 0,672 | 70 | 2,10 |
| **XGBoost (escolhido)** | **0,693** | **67** | **2,01** |

### Por que o XGBoost

Os três modelos acham **cerca do dobro** de quem sai em comparação com o acaso. No topo, a diferença entre eles (66 a 70 pessoas) cabe no ruído: refazendo a conta com sorteios do teste, ela muda de lado. No empate, decide a medida que também olha o topo da lista (PR-AUC), e nela o XGBoost ganha com folga (0,237 contra 0,221).

### O refino: o modelo "envelhecia"

A primeira versão aprendia só com a foto de 31/05. Ela acertava muito no treino (0,85) e bem menos no teste (0,67). Junho e julho tiveram um choque que não se repetiu: o reajuste do plano mensal.

**Exemplo:** entre os afetados pelo reajuste, 17,5% saíram em junho e julho, mas só 8,8% em agosto e setembro. O modelo tinha "decorado" esse momento.

Duas mudanças resolveram (D-060):
- **5 fotos em vez de 1:** um choque isolado pesa menos;
- **sem as variáveis de momento** (afetado pelo reajuste e versão do app).

O AUC subiu de 0,668 para 0,693. Refazendo a conta mil vezes com sorteios do teste, a versão nova ganhou em 99,9% delas.

### Por que o nosso AUC é menor que o da aula (0,88)

O exemplo da aula deixa no modelo quem já desligou a renovação. Medimos o efeito disso rodando o nosso XGBoost com e sem essas pessoas (`src/comparar_auc_aula.py`):

| Como medimos | AUC |
|---|---|
| O nosso jeito (sem quem já anunciou a saída) | 0,693 |
| O nosso, sorteando treino e teste na mesma data | 0,664 |
| **O nosso, mantendo quem já anunciou a saída** | **0,883** |

**Só esse motivo leva o nosso modelo ao mesmo número da aula.** Exemplo: a Ana desligou a renovação em julho. O modelo vê "renovação desligada", dá nota máxima e "acerta", mas esse acerto não ajuda: não precisávamos de modelo para saber que ela vai sair. Testar no futuro e só no grupo controle não baixa o número; deixa o teste mais próximo do uso real.

**Frase para a apresentação:** "Com quem já anunciou a saída, o nosso modelo chega a 0,88, igual ao da aula. Tiramos essas pessoas porque o modelo precisa achar quem ainda não decidiu. Para isso, o número honesto é 0,69."

---

## Passo 6 · Da nota à ação

A nota sozinha não decide nada. Três partes se juntam:

| Parte | Pergunta |
|---|---|
| Nota de risco (este modelo) | Quem tem mais chance de sair? |
| Régua (teste de agosto) | Vale contatar? Por qual canal, com qual oferta? |
| Persona (segmentação) | Quem é a pessoa e o que diz algo a ela? |

**O achado que mais mudou a régua:** em agosto, quem estava parado havia mais de 30 dias e recebeu mensagem saiu **muito mais** (de 7,7% para cerca de 30%). A mensagem lembrou a pessoa de que paga por algo que não usa. Por isso esses assinantes ficam fora do contato ("não acordar"), mesmo com nota alta.

---

## Limites que precisamos saber dizer

- **Contatando os 10% do topo, o modelo alcança 1 em cada 5 de quem vai sair** (67 de 334 no teste). Os outros 4 ficam fora da lista: contatar só o topo é uma escolha de orçamento, não uma cobertura completa.
- **Correlação não é causa.** O plano mensal pesa muito na nota porque, no mensal, quem decide sair sai logo. Mudar alguém de plano não é garantia de que fique.
- **O histórico detalhado de treinos só começa em 01/01/2026**, então a primeira foto completa é de 31/03.
- **O modelo precisa ser retreinado todo mês** e medido sempre contra um grupo que não recebe contato.
