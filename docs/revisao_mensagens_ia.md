# Revisão dos textos gerados pela IA (atividade 4.3)

Textos e notas completos: `saidas/mensagens_ia.md` (gerado por `src/mensagens_ia.py` e `src/mensagens_relatorio.py`). Esta página é a leitura crítica da rodada de 12/12/2026: a do revisor automático e, por cima, a minha.

## Conclusão

1. **O fluxo funciona e é barato.** Foram 72 textos (24 por modelo) e 142 chamadas reais, por **R$ 20,83**. O revisor reprovou de primeira entre 54% e 71% dos textos e apontou problemas reais, como recurso inventado, promessa de resultado e erro de concordância.
2. **O modelo do redator quase não muda o custo, mas muda a qualidade.** Quem custa é o revisor (83% da conta). Com variantes, o mês sai entre R$ 38 (Haiku) e R$ 54 (Opus). O Opus foi o único com 100% aprovado depois da reescrita. **Proposta: Opus como redator.**
3. **O revisor automático não basta.** Na minha leitura, achei problemas em textos que ele aprovou, e ele foi inconsistente: reprovou um problema num texto e aprovou o mesmo problema em outro. Isso confirma a regra da Aula 8: uma pessoa aprova antes do disparo.
4. **A maior parte dos erros vinha do briefing, e não da IA.** Com os 5 ajustes (seção 4), a 2ª rodada zerou os problemas de segurança. O que sobrou depende de duas definições do CRM: a data de início do desafio e a meta por persona.

## 2ª rodada (com os 5 ajustes, só o Opus como redator)

**Resultado: os 7 problemas da minha leitura sumiram, e a segurança subiu para 5,0 em todos os textos.** Rodada: 24 textos, 40 chamadas, R$ 8,69 (`saidas/mensagens_ia_r2.md`).

| | 1ª rodada (Opus) | 2ª rodada (Opus) |
|---|---|---|
| Campo de treinos que expõe a queda | 2 textos | 0 (campo retirado) |
| "Prova feita?" para quem não fez prova | 5 textos | 0 |
| Números inventados do desafio | vários | 0 (a checagem automática reprova) |
| WhatsApp com "responda SAIR" | 0 de 8 | 8 de 8 |
| Variantes A e B com a mesma abertura | comum | nenhuma |
| Nota média de segurança | 4,8 | **5,0** |
| Aprovados de primeira | 46% | 50% |
| Aprovados depois da reescrita | 100% | **71% (17 de 24)** |
| Custo por mês (variantes + revisão) | R$ 54 | R$ 66 |

**Por que a aprovação final caiu:** o revisor ficou mais exigente, com as novas regras de ângulo, de números e de recurso inventado. Os 7 reprovados não têm problema de segurança; são de qualidade:
- **4 e-mails** com "por que agora" fraco ou regra do desafio inventada ("escolhendo hoje, sua semana já começa contando"). O texto longo dá mais espaço para inventar.
- **2 pushes B** com ganho vago ("um ciclo rumo à sua próxima meta").
- **1 WhatsApp** com "um número de treinos por semana", que sugere uma meta já definida.

**Minha leitura dos 17 aprovados:** podem ir para a revisão humana. Ressalvas leves: "No fim, você terá um ciclo completo de treinos registrado" (atleta) é um ganho fraco, e "bora pra rua?" é informal, mas cabe no tom da persona.

**O que ainda falta, e é decisão de negócio, não da IA:**
1. **Um motivo real para "agora".** A campanha não tem prazo, e o briefing proíbe urgência falsa, por isso a IA inventa motivo. Solução: o desafio começa numa data fixa (a segunda-feira da onda 1, 02/11), e o briefing passa isso como fato: "o desafio começa na segunda".
2. **A meta do desafio por persona** (quantos treinos por semana), definida pelo CRM.
3. **E-mail com modelo fixo:** se a 3ª rodada não resolver os e-mails, o CRM escreve um modelo fixo e a IA fica só com push e WhatsApp.

## 1. Números da 1ª rodada

| Redator | Aprovados de primeira | Aprovados depois da reescrita | Custo por texto | Mês com variantes (310 textos + revisão) | Mês com um texto por pessoa (sem revisão) |
|---|---|---|---|---|---|
| Haiku 5.5 | 29% | 71% | R$ 0,0014 | R$ 38 | R$ 90 |
| Sonnet 5.5 | 38% | 88% | R$ 0,0218 | R$ 44 | R$ 1.435 |
| Opus 5.5 | 46% | **100%** | R$ 0,0527 | R$ 54 | R$ 3.475 |

- **Revisão:** R$ 0,24 por chamada (o Opus revisando 2 variantes).
- **Comparação com a estimativa** (`saidas/custo_ia.md`, antes de rodar): os tokens de entrada bateram (1.730 medidos, contra 1.800 estimados). Os de saída vieram maiores no Haiku e no Opus, porque o modelo "pensa" antes de escrever, e esse pensamento é cobrado como saída.
- **O que o custo não inclui:** as horas da revisão humana e a integração com o CRM.

## 2. O que o revisor automático pegou (e acertou)

| Problema | Exemplo | Por que importa |
|---|---|---|
| Recurso inventado | "Convide alguém para ser sua companhia" (o app só deixa **marcar** companhia) | A empresa responde pelo que promete |
| Promessa de resultado | "o treino fica mais fácil a cada semana"; "em seis semanas, você vê o seu ritmo tomando forma" | Proibido no briefing; risco de alucinação |
| Concordância quebrada pelo campo | "Seu {tipo_treino_favorito} está esperando" vira "Seu corrida" | Erro visível para milhares de pessoas |
| Tom de "sentimos sua falta" | "está esperando" | Insinua que a pessoa se afastou |
| Comparação sem base | "um ritmo que poucos mantêm" | Sugere um ranking que não existe |
| Limite estourado | push com 129 caracteres (limite 90) | A checagem automática reprova sozinha |

## 3. O que eu achei em textos **aprovados**

| # | Problema | Onde | Gravidade |
|---|---|---|---|
| 1 | **O campo {treinos_4_semanas} expõe a queda.** "Foram {treinos_4_semanas} treinos nas últimas 4 semanas. Esse ritmo merece um novo alvo" vira "Foram 1 treinos... Esse ritmo merece um novo alvo" para quem desacelerou, que é justamente o público do gatilho. O revisor reprovou isso no e-mail do atleta e aprovou no WhatsApp do mesmo atleta | Opus, atleta, WhatsApp B (aprovado) | **Alta:** revela monitoramento ("inferir o não declarado") e pode soar como cobrança |
| 2 | **"Prova feita?" vai para quem não fez prova.** Só 4,9% dos atletas postaram prova concluída em setembro. O tom da persona virou a abertura de quase todos os textos do atleta | Opus, atleta, push A e B, WhatsApp A, e-mails A e B | **Alta:** é falso para 95% do público. Só serve no gatilho "post de prova concluída" |
| 3 | **Detalhes do desafio inventados.** "3 treinos de 20 minutos", "saída leve de 25 minutos", "30 minutos, sem equipamento": o case só diz "desafio de 6 semanas montado para você". Os números vieram dos exemplos de tom que **nós** pusemos no briefing | Vários, nos 3 modelos | **Média:** se o desafio real for diferente, a mensagem promete o que o app não entrega |
| 4 | **Variantes A e B quase iguais.** No atleta, as duas abrem com "Prova feita?"; no novato, as duas dizem "seu desafio está pronto" | Push e WhatsApp | **Média:** o teste A contra B não ensina nada se as duas dizem a mesma coisa |
| 5 | **WhatsApp sem saída fácil.** Nenhum WhatsApp traz "responda SAIR". A checagem de LGPD (Slide 6) pede descadastro fácil | Todos os WhatsApps | **Média:** é obrigação, e faltou no briefing |
| 6 | **"Retomar o ritmo" para quem está ativo.** A persona da rua treinou nos últimos 30 dias; "retomar" supõe que parou | Opus, rua leve, push e WhatsApp | **Baixa:** soa leve, mas insinua o que a empresa vê |
| 7 | **Viés do revisor.** O Opus revisou os textos do próprio Opus e aprovou 100%. Ele pode ser mais brando com o próprio estilo | Rodada inteira | **Método:** a revisão humana é a trava final |

## 4. Ajustes no briefing para a próxima rodada

1. **Tirar {treinos_4_semanas} dos dados permitidos.** O número ajuda pouco e arrisca muito. Ficam {primeiro_nome}, {tipo_treino_favorito} e {semanas_de_casa}.
2. **"Prova feita?" só no gatilho de prova concluída.** Para o resto dos atletas, o tom é "a próxima meta".
3. **O CRM define o desafio de cada persona** (meta semanal, duração do treino), e o briefing passa isso como fato. Até lá, a IA fala só em "meta de treinos por semana", sem números.
4. **Variantes com ângulos obrigatórios e diferentes:** A = começo fácil; B = o que a pessoa ganha ao fim das 6 semanas. O revisor reprova as duas se forem parecidas.
5. **WhatsApp termina com "Para não receber mais, responda SAIR."** e o limite passa a 330 caracteres. O campo de tipo de treino só entra depois de "de" ("treino de {tipo_treino_favorito}"), para não quebrar a concordância.

## 5. Proposta para o Slide 5

- **Fluxo:** briefing de 7 campos → Opus escreve 2 variantes → checagens automáticas → Opus revisa → reescrita → **pessoa do CRM aprova**.
- **Custo:** cerca de R$ 54 por mês com variantes, menos de 0,2% dos R$ 40 mil. A IA não é o custo que importa; a revisão humana é.
- **Prova de que funciona:** de 72 textos, o revisor barrou 45 na primeira passada, e a revisão humana ainda achou 7 problemas. Sem as duas travas, esses textos teriam ido ao cliente.
