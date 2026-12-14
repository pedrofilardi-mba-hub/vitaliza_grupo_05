# Playbook da régua de contato (atividade 3.3)

Régua única: **D-061**, com a conversão da **D-067**, adotada como número oficial pela **D-068**. Base de 30/09/2026.
Fonte dos números: `saidas/regua_contato.json` (`src/regua_contato.py`).

**Retorno por onda:** R$ 21,3 mil (prudente) a R$ 57,7 mil (provável), com custo de R$ 718 se os 1.500 receberem WhatsApp. No teste da D-069, em que 300 ficam de controle, o custo é de cerca de R$ 598.

## Uma linha por segmento

| Quem | Assinantes | Gatilho | Canal | Oferta | Custo por onda | Margem preservada (prudente / provável) | Como medir |
|---|---|---|---|---|---|---|---|
| Mensal ativo, risco médio ou alto | 2.712 | Nota nos 30% de maior risco e treinou nos últimos 30 dias | Push e e-mail; os de nota a partir de 26,7% também por WhatsApp (1.241 pessoas) | Desafio de 6 semanas, sem desconto | R$ 523 (R$ 27 + R$ 496) | R$ 12.776 / R$ 23.094 | WhatsApp: 1.200 recebem e 300 sorteados ficam sem |
| Anual ativo | 5.682 | Treinou nos últimos 30 dias | Push e e-mail; os de nota a partir de 26,7% também por WhatsApp (259 pessoas) | Desafio; nunca cupom nem conteúdo | R$ 161 (R$ 57 + R$ 104) | R$ 9.194 / R$ 28.603 | Grupo sorteado sem contato* |
| Mensal ativo, risco baixo | 3.368 | Treinou nos últimos 30 dias, fora dos 30% de maior risco | Push e e-mail | Desafio, sem desconto | R$ 34 | R$ 0 / R$ 6.703 | Grupo sorteado sem contato* |
| Sem treino há mais de 30 dias ("não acordar") | 741 | Mais de 30 dias sem treinar | Nenhum | Nenhuma: **não acordar** | R$ 0 | Fora do total (evita cerca de 170 saídas) | Acompanhar a saída deles contra a de agosto |
| Já desligou a renovação | 2.250 | Renovação desligada ou cancelamento pelo site | Push e e-mail; CS para os de maior valor | Teste de resgate (D-072): lembrete, pausa de 60 dias ou 1 mês grátis; só para quem treina. Em 02/11 sobram 1.766 anuais (1.017 no teste, 749 sem contato) | Fora da conta | Fora da conta | Grupo sorteado sem contato; métrica: religou a renovação antes de expirar |

**Quem recebe WhatsApp (D-069, nota de corte):** os 1.500 ativos de maior nota de risco, mensais ou anuais (nota a partir de 26,7% na base de 30/09): 1.241 mensais e 259 anuais. Custo de R$ 480 por mês: dos 1.500, 300 sorteados ficam sem WhatsApp para medir o efeito (R$ 600 se todos recebessem). Os anuais entram porque o desafio também reduz a saída deles (34% na campanha) e manter um anual vale o dobro (cerca de R$ 171 contra R$ 86). Para o anual, a mensagem é sempre o desafio: cupom e conteúdo aumentaram a saída em agosto.

\* **Proposta, ainda a decidir:** a D-061 só prevê controle no WhatsApp e no piloto de atendimento. Para medir o desafio de novo, falta sortear uma parte (por exemplo, 10%) que não recebe nada.

**Não confundir com os "Parados" da segmentação (D-070):** lá são os 737 sem nenhum treino em 3 meses; os 483 deles que estão na base do modelo estão todos dentro dos 741 acima.

Atendimento (CS): só um piloto de 100, com grupo controle. Precisaria somar cerca de 20 pontos de efeito para pagar os R$ 18 por contato.

Na tabela, o custo do mensal (R$ 496) e do anual (R$ 104) em WhatsApp é o de todos receberem (R$ 600). No teste, o total de WhatsApp é R$ 480; a divisão entre mensal e anual depende do sorteio.

## Como a mensagem muda por persona

O segmento decide quem recebe e qual oferta. A persona muda só o tom. São as quatro personas da segmentação corrigida (`docs/personas.md`, D-073). Os "Parados" não são persona e não recebem mensagem.

Os exemplos são pushes aprovados no teste da mensagem com IA (atividade 4.3, D-074; `docs/roteiro_mensagem.md`), no formato título · texto.

| Persona | Tom do desafio | Exemplo |
|---|---|---|
| O novato que ainda está chegando | Criar o hábito, meta curta | "{primeiro_nome}, que tal começar leve?" · "Seu desafio de 6 semanas tem uma meta curta por semana. Escolha o primeiro treino." |
| O atleta | A próxima meta, sem supor que acabou de correr uma prova | "Sua próxima meta já tem plano" · "{primeiro_nome}, comece simples: entre no desafio de 6 semanas e escolha o 1º treino." |
| O corredor de rua no ritmo leve | O próprio ritmo, ao ar livre, sem sugerir que parou | "{primeiro_nome}, bora pra rua?" · "No seu ritmo, ao ar livre: 6 semanas montadas para você. Escolha o primeiro treino." |
| Quem treina em casa | Praticidade: treino guiado, na sala | "Daqui a 6 semanas, uma rotina sua" · "{primeiro_nome}, 6 semanas de treinos guiados na sua sala. Escolha o primeiro agora." |

A mensagem não cita número de treinos ou minutos (a meta ainda não foi definida), desconto nem recurso que o app não tem.

## Limites

- O efeito vem de uma campanha só (10/08). Mensagem repetida tende a funcionar menos.
- O custo da IA generativa não está na tabela: cerca de R$ 66 por mês com variantes de texto e revisão automática (D-074), sem contar as horas de revisão humana.
- A renovação anual preservada só é cobrada meses depois.
- Os segmentos dependem do modelo: rodando em outra máquina, os valores mudam um pouco (D-068).
