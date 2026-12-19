# Vitaliza · Resumo executivo do plano de redução de churn

Grupo 05 · MBA em IA e Dados para Negócios (Inteli) · entrega final de 18/12/2026
Base: 14.753 assinantes ativos em 30/09/2026. Números do case (versão 1); a fonte de cada um está no fim.

## O que a base revela

- A Vitaliza perde **6,6% dos assinantes por mês** (média de jan a set/2026), e **novatos e atletas são 40% da base e 54% das saídas**.
- O teste de agosto mostra que **o desafio sem cupom reduz a saída**, e que **mandar mensagem para quem parou de treinar faz sair mais**.
- Um modelo de risco acha **o dobro de quem sai** em comparação com o acaso, o que permite gastar o canal caro só nos 1.500 de maior risco.

## A decisão que pedimos à diretoria

**Começar já o Caminho A: o desafio de 6 semanas por push e e-mail, sem cupom, para os 11.762 ativos, e testar o WhatsApp só nos 1.500 de maior risco (nota a partir de 26,7%), com 1.200 recebendo e 300 sorteados sem WhatsApp para medir o efeito.** Quem está há mais de 30 dias sem treinar não recebe nada. A régua custa R$ 718 por onda e preserva de R$ 21,3 mil a R$ 57,7 mil de margem.

## 1. O problema

A Vitaliza perde **6,6% dos assinantes por mês**: 924 saídas por mês, em média, de jan a set/2026, sobre uma base média de cerca de 14 mil no início de cada mês (a base de 30/09 é de 14.753). Isso tira cerca de **R$ 27 mil por mês** de uma receita mensal líquida de R$ 410 mil, e repor quem sai custa cerca de **R$ 109 mil por mês** (R$ 118 de custo de aquisição por assinante).

## 2. Quem sai

Separamos os assinantes pelo **comportamento**, sem usar quem saiu, em quatro personas e um grupo à parte:

| Persona | % da base | Saída em 60 dias | O tom da mensagem |
|---|---|---|---|
| O novato que ainda está chegando | 20,3% | 19,0% | Criar o hábito, com uma meta curta |
| O atleta (treina muito ou longe) | 19,7% | 17,8% | A próxima meta |
| O corredor de rua no ritmo leve | 26,3% | 14,0% | O próprio ritmo, ao ar livre |
| Quem treina em casa | 28,7% | 10,5% | Uma rotina guiada, na sala |
| Parados (grupo à parte) | 5,0% | 10,7% | Nada: 34,5% deles já desligaram a renovação |

**Novatos e atletas são 40% da base e 54% das saídas.** A persona muda o tom da mensagem; quem recebe, por qual canal e com qual oferta é decidido pela régua.

## 3. Em quem agir: o modelo e a nota de corte

Um modelo (XGBoost) dá a cada assinante uma **nota de risco** de desligar a renovação nos próximos 60 dias. Testado num período que não viu e só no grupo que não recebeu mensagem, ele **acha o dobro de quem sai em comparação com o acaso**: entre os 10% de maior nota, 23 em cada 100 desligaram, contra 11 em cada 100 na base. Quem já desligou a renovação (2.250) fica fora do modelo, porque não precisamos de modelo para saber que vai sair.

A **nota de corte de 26,7%** define os 1.500 de maior risco (1.241 mensais e 259 anuais), o limite de WhatsApps por mês do enunciado.

## 4. Com qual mensagem: o que o teste de agosto mostrou

A campanha de 10/08 sorteou três mensagens e deixou um grupo sem nada. Comparando a saída de cada grupo com a desse grupo:

- **O desafio reduz a saída** no mensal e no anual, sem custo de desconto.
- **O cupom não compensa:** o desconto vai para quem ficaria de qualquer jeito, e no anual ele aumentou a saída.
- **Mensagem para quem está parado faz sair:** cerca de 30% saíram, contra 8% no grupo sem mensagem. A mensagem provavelmente lembra a pessoa de que paga por algo que não usa. Por isso, "não acordar".

## 5. Caminho A × B

| | A: barato para muitos (recomendado) | B: caro para poucos |
|---|---|---|
| Canal | Push e e-mail, com o desafio | WhatsApp e atendimento |
| Quem | 11.762 ativos | 1.500 de maior nota |
| Custo por onda | R$ 118 | R$ 6.000 |
| Retorno líquido | R$ 21,9 mil a R$ 58,3 mil | Não medido |
| Base do efeito | Sorteio de 10/08 | Nenhuma: nunca testado |

Para empatar com A no cenário provável, B teria de evitar 116% dos desligamentos esperados no seu público: impossível. Por isso o WhatsApp entra **por cima** de A, como teste barato (R$ 480 por mês, 1,2% do orçamento de CRM).

## 6. O plano de ação (10 semanas, de 02/11/2026 a 10/01/2027)

| Grupo | Pessoas | Canal | Custo por onda |
|---|---|---|---|
| Mensal ativo, risco médio ou alto | 2.712 | Push e e-mail; WhatsApp para 1.241 | R$ 523 |
| Anual ativo (nunca cupom) | 5.682 | Push e e-mail; WhatsApp para 259 | R$ 161 |
| Mensal ativo, risco baixo | 3.368 | Push e e-mail | R$ 34 |
| Sem treino há mais de 30 dias | 741 | Nenhum ("não acordar") | R$ 0 |

**Marcos:** semana 1, começa a onda 1 do desafio e o WhatsApp para 1.200; semana 5, o modelo é conferido e retreinado; **semana 9, decisão do WhatsApp**: fica se a saída de quem recebeu cair cerca de 9 pontos ou mais; semana 10, balanço em reais. Sempre há um grupo sorteado sem contato para medir o efeito. Os 1.017 que já desligaram a renovação, mas ainda treinam, entram num teste de resgate à parte.

**A mensagem escrita por IA** segue um roteiro de 7 campos (quem é a pessoa vem da persona; canal e oferta vêm da régua), com revisão automática, e custa de R$ 38 a R$ 66 por mês. A IA recebe só o roteiro, sem e-mail nem data de nascimento.

## 7. Riscos e plano B

| Risco | Plano B |
|---|---|
| Dos 10% de maior nota, 23 em cada 100 saem (11 na base), e o modelo perde força com o tempo | Precisão medida na semana 5; se cair abaixo do limite fixado na semana 0 (proposta: 17%), volta à nota anterior |
| O WhatsApp não tem efeito | Decide na semana 9; os R$ 480 por mês vão para o resgate |
| O desafio para de funcionar no mensal | Cupom de 30%, que também reduziu a saída em agosto |
| O orçamento aperta | Corta o atendimento, depois o WhatsApp; push e e-mail ficam |
| LGPD: dado de treino é sensível e a nota é decisão automática | Base legal validada com o jurídico antes do primeiro envio, dado mínimo para a IA, direito de revisão (art. 20) e saída fácil |

---

**Fontes:** `saidas/painel_dados.json` (churn e receita) · `docs/personas.md` e `saidas/personas.json` (D-070, D-073) · `saidas/modelo_churn.md` (D-059, D-060) · `saidas/nota_corte.md` (D-069) · `saidas/campanha_ago26.md` (D-056) · `saidas/caminho_ab.md` · `docs/playbook_regua.md` (D-068) · `docs/plano_10_semanas.md` (D-072) · `docs/roteiro_mensagem.md` e `saidas/custo_ia.md` (D-074). Detalhes de cada número no Board Deck (`board_deck_vitaliza.pdf`).
