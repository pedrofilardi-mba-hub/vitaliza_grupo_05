# Roteiro da mensagem escrita pela IA (atividade 4.3)

**Em uma frase:** a IA só escreve depois de receber um briefing com 7 campos (Aula 9). O briefing junta as três peças: a **nota** diz quem está em risco, a **régua** diz o canal e a oferta, e a **persona** diz o tom.

**Exemplo:** a Carla é novata, está no plano mensal, tem nota 31% e treinou 2 vezes nas últimas 4 semanas (antes eram 8).
- A régua manda o desafio de 6 semanas, sem desconto, por push, e-mail e WhatsApp.
- A persona "novato" pede meta curta e criar o hábito.
- A IA recebe isso e escreve (texto aprovado na 2ª rodada): *"{primeiro_nome}, que tal começar leve? Seu desafio de 6 semanas está pronto, com uma meta curta de treinos por semana. Comece hoje: escolha o primeiro treino, um de {tipo_treino_favorito} ou um vídeo guiado em casa."*
- A mensagem **nunca** diz que ela pode cancelar nem cita a nota.

**Por que importa:** sem briefing, a IA inventa oferta, promete resultado ou expõe dado sensível, e quem responde é a Vitaliza (caso Air Canada, Aula 8). Com briefing, o texto é previsível, revisável e testável.

## 1. Os 7 campos

| Campo | O que preencher | De onde vem |
|---|---|---|
| 1. Segmento | Quem é, quantos são, qual a evidência | Régua (D-068) + persona (`docs/personas.md`) |
| 2. Objetivo | **Uma** ação que a pessoa deve fazer | Oferta da régua: entrar no desafio de 6 semanas |
| 3. Canal e formato | Push, e-mail ou WhatsApp, com limite de caracteres | Régua |
| 4. Tom de voz | Tom da Vitaliza + tom da persona, com um exemplo que soa certo | Playbook (`docs/playbook_regua.md`, "Como a mensagem muda por persona") |
| 5. Dados permitidos | O que a IA pode citar | Lista fixa abaixo (seção 3) |
| 6. Nunca dizer | Promessa de resultado, pressão, saúde, culpa, risco de saída | Lista fixa abaixo (seção 4) |
| 7. Métrica e teste | 2 variantes, grupo controle e revisão humana antes do disparo | Plano de 10 semanas (D-072) |

**Formato por canal:**
- **Push:** título até 40 caracteres e texto até 90, com um botão.
- **WhatsApp:** até 330 caracteres, um link, nenhum anexo e a frase final "Para não receber mais, responda SAIR."
- **E-mail:** assunto até 50 caracteres e corpo até 120 palavras, com um botão.

## 2. Um briefing completo (para copiar)

```
1. SEGMENTO
Mensal ativo, risco alto, persona "O novato que ainda está chegando".
1.241 mensais estão entre os 1.500 de maior nota (nota a partir de 26,7%);
594 deles (47,9%) são novatos. Novatos saem 19,0% em 60 dias, a maior taxa das
personas; o sinal que mais pesa é a queda forte do treino nas últimas 4 semanas.

2. OBJETIVO
Fazer a pessoa tocar no botão e escolher o primeiro treino do desafio de
6 semanas. Uma ação só.

3. CANAL E FORMATO
WhatsApp, até 330 caracteres, um link para o desafio no app, terminando com
"Para não receber mais, responda SAIR." Sem anexo, no máximo 1 emoji.

4. TOM DE VOZ
Vitaliza: próxima, direta, encorajadora; fala "você"; frases curtas.
Persona novato: meta curta e começo fácil, sem jargão de atleta.
Soa certo: "Que tal começar leve? Seu desafio tem uma meta curta por semana."
Não cite números da meta (treinos, minutos, km): ainda não estão definidos.
Soa errado: "Sentimos sua falta! Não desista agora!"

5. DADOS PERMITIDOS (só estes)
{primeiro_nome}, {tipo_treino_favorito} (só depois de "de", por causa da
concordância), {semanas_de_casa}. Nada além disso.

6. NUNCA DIZER
Que a pessoa pode cancelar ou está "em risco"; a nota; preço ou desconto;
promessa de resultado (peso, saúde, desempenho); culpa ("você parou");
urgência falsa ("só hoje"); fingir ser uma pessoa; inventar aula, prêmio
ou recurso que não existe no app.

7. MÉTRICA E TESTE
Escreva 2 variantes com aberturas diferentes (A: começo fácil; B: o que a
pessoa ganha ao fim das 6 semanas, sem prometer resultado físico).
Métrica: desligou a renovação em 60 dias, contra os 300 sorteados sem
WhatsApp. Um revisor do CRM aprova as duas antes do disparo.
```

## 3. Dados que a IA pode e não pode receber

| Pode (o próprio assinante vê no app) | Não pode |
|---|---|
| Primeiro nome | E-mail e data de nascimento (regra do projeto) |
| Tipo de treino favorito (corrida, casa, bike) | **Nota de risco** e qualquer dado do modelo |
| ~~Treinos nas últimas 4 semanas~~ (tirado na 2ª rodada: expunha a queda do treino) | Peso, frequência cardíaca, lesão, objetivo "saúde" (dado sensível, LGPD art. 11) |
| Semanas de casa | Preço pago, canal de cobrança, chamados abertos |
| Persona (só para o tom; nunca citada no texto) | Dado de parceiro ou de outro contexto (Strava, redes) |

**Minimização:** a IA recebe só o briefing e esses campos. A conta do custo (seção 6) assume isso.

## 4. Nunca dizer: por quê

| Regra | Motivo |
|---|---|
| Não revelar que a pessoa pode sair | Inferir o que o cliente não contou assusta (Aula 8, "inferir o não declarado") |
| Sem desconto no texto | A régua manda o desafio sem desconto; um cupom inventado pela IA vira obrigação da empresa |
| Sem promessa de resultado ou de saúde | Alucinação e responsabilidade: a Vitaliza responde pelo que a IA diz |
| Sem culpa nem pressão | Em agosto, a mensagem **aumentou** a saída de quem estava parado (de 7,7% para 30,4%, D-059). O tom errado pode acordar quem estava quieto |
| Não fingir ser humano | Transparência (LGPD e Aula 9): o assinante sabe que é a Vitaliza falando |

E quem está há mais de 30 dias sem treinar ("não acordar") **não recebe** nada: o briefing nem é gerado para esse grupo.

## 5. Exemplos por persona (aprovados na 2ª rodada)

A régua é a mesma (desafio de 6 semanas, sem desconto); muda só o tom. Os textos abaixo foram escritos pelo Claude Opus 5.5 com este briefing e aprovados pelo revisor. A lista completa, com as notas, está em `saidas/mensagens_ia_r2.md`. Na leitura humana, trocamos "você vai ter uma rotina de treino" por "treinar pode já caber no seu dia" no WhatsApp de quem treina em casa, porque a frase original prometia resultado (sugestão do Henrique no PR nº 11).

| Persona | Push (título · texto) | WhatsApp (sem a frase final de descadastro) |
|---|---|---|
| O novato que ainda está chegando | **{primeiro_nome}, que tal começar leve?** · Seu desafio de 6 semanas tem uma meta curta por semana. Escolha o primeiro treino. | "Daqui a 6 semanas, treinar pode já fazer parte da sua rotina, {primeiro_nome}. Seu desafio de 6 semanas está pronto, com uma meta de treinos por semana para criar o hábito no seu ritmo. Comece hoje escolhendo o primeiro treino." |
| O atleta | **Sua próxima meta já tem plano** · {primeiro_nome}, comece simples: entre no desafio de 6 semanas e escolha o 1º treino. | "6 semanas, uma meta de treinos por semana e um plano feito para você, {primeiro_nome}. No fim, você terá um ciclo completo de treinos registrado no app, com GPS ou relógio. Comece esta semana: entre no desafio e escolha o primeiro treino." |
| O corredor de rua no ritmo leve | **{primeiro_nome}, bora pra rua?** · No seu ritmo, ao ar livre: 6 semanas montadas para você. Escolha o primeiro treino. | "{primeiro_nome}, no seu ritmo, ao ar livre: um desafio de 6 semanas já está montado para você, com uma meta de treinos por semana. O primeiro passo é simples: entre e escolha seu primeiro treino de {tipo_treino_favorito}. O GPS do celular registra tudo. 🏃" |
| Quem treina em casa | **Daqui a 6 semanas, uma rotina sua** · {primeiro_nome}, 6 semanas de treinos guiados na sua sala. Escolha o primeiro agora. | "Daqui a 6 semanas, treinar pode já caber no seu dia, {primeiro_nome}. Novo desafio montado para você: uma meta de treinos por semana, com vídeos guiados, na sua sala. Entre e escolha o primeiro treino." |

Cada exemplo segue a mensagem **prescritiva** da Aula 8: diz o que fazer, por que agora e o que a pessoa ganha. Nenhum fala de cancelamento, preço ou saúde.

**Onde está o volume:** entre os 1.500 de maior nota, 45,4% são novatos, 30,7% atletas (Intensos e Longões), 14,8% da Rua no ritmo leve e 9,1% do Treino em casa. A variante do novato é a que mais vai circular e a primeira a revisar.

## 6. Custo da IA dentro dos R$ 40 mil

Conta em `src/custo_ia.py` → `saidas/custo_ia.md`. Nenhuma API foi chamada: é preço de tabela com premissas escritas (US$ 1 = R$ 5,50; cerca de 1.800 tokens de entrada por texto).

| Jeito de usar | Textos por mês | Claude Haiku 5.5 | Claude Sonnet 5.5 | Claude Opus 5.5 |
|---|---|---|---|---|
| **A. Variantes** por persona, segmento e canal (o CRM insere nome e números) | cerca de 310 | R$ 0,51 | R$ 10,29 | R$ 20,57 |
| **B. Um texto por pessoa** (push, e-mail e WhatsApp) | 65.916 | R$ 102 | R$ 2.042 | R$ 4.084 |
| B só no WhatsApp | 2.400 | cerca de R$ 4 | cerca de R$ 74 | cerca de R$ 148 |

**Proposta:**
- **A no push e no e-mail.** O custo quase some, e cerca de 300 textos por mês cabem numa revisão humana. Ninguém revisa 66 mil.
- **No WhatsApp, B só se o teste da onda 2 mostrar ganho** (IA contra texto fixo, D-072). Mesmo no modelo mais caro, B no WhatsApp custa menos de um terço do próprio envio (R$ 480).
- **O custo que pesa é o da revisão humana e da integração com o CRM**, que não estão na conta.

**Custo real (rodada de 12/12/2026, `saidas/mensagens_ia.md`):** 72 textos, 142 chamadas, R$ 20,83. Com os tokens medidos, o mês com variantes e revisão automática sai entre R$ 38 (redator Haiku) e R$ 54 (redator Opus). Quem custa é o revisor (83%). Leitura crítica e ajustes deste briefing: `docs/revisao_mensagens_ia.md`.

## 7. Quem responde e como testar

- **Editor-chefe:** quem assina o briefing (gestão de CRM) responde pelo que a IA escrever.
- **Antes de cada onda:**
  1. o CRM preenche o briefing;
  2. a IA gera 2 variantes por persona e canal;
  3. um revisor confere com a lista "nunca dizer";
  4. teste numa amostra pequena antes de disparar para todos.
- **Medição:** pela saída (desligou a renovação), nunca por abertura ou clique.
  - **WhatsApp:** os 300 sorteados sem WhatsApp são o controle.
  - **IA contra texto fixo:** na onda 2, metade recebe o texto da IA e metade o texto fixo do playbook (D-072).

## 8. Checagens de LGPD antes do disparo (vai para o Slide 6)

| Checagem (Aula 9) | Como fica |
|---|---|
| Finalidade e base legal | Comunicação sobre o próprio serviço contratado; validar a base legal com o jurídico |
| Dado de saúde é sensível | A IA não recebe peso, frequência cardíaca, lesão nem objetivo de saúde |
| Minimização | Só os 3 campos da seção 3 |
| Decisão automatizada | A nota decide quem recebe, mas não decide preço nem desconto. O assinante pode pedir revisão (art. 20) |
| Transparência e saída | Link de descadastro em todo e-mail e WhatsApp; a mensagem não finge ser uma pessoa |
| Justiça da oferta | Ninguém ganha desconto por ameaçar sair: a oferta é a mesma para todos do segmento |

## 9. O que falta

- **Teste numa amostra real:** rodar o briefing numa amostra de 20 assinantes, sem dados pessoais, e anotar o custo real por texto. Hoje não há chave de API no projeto.
- **Jurídico:** confirmar a base legal e o texto de descadastro.
- **Personas:** se o PR das personas (D-073) mudar algum tom, troca a linha correspondente da seção 5.
- **App (4.5):** vai mostrar, para um assinante, a nota, a ação da régua e a variante da persona dele.
