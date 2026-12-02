# Campanha de 10/08/2026: o que cada mensagem fez com a saída

Código: `src/campanha.py` · números: `saidas/campanha_ago26.json` · regra: D-038 (método) e D-056 (resultado).

## Em uma frase

**No plano mensal, as três mensagens seguram gente; no anual, o cupom e o conteúdo fazem mais gente desligar a renovação.**
- **No mensal:** o cupom e o desafio reduzem o desligamento em 6 a 7 pontos percentuais.
- **No anual:** o cupom (1 mês grátis) e o conteúdo **aumentam** o desligamento em 3 a 4 pontos. Lembrar o anual de que ele paga parece acordá-lo para sair: são os "não perturbe" da aula 5.

## Como medimos

- **O que é a campanha:** em 10/08, os 14.120 assinantes pagantes foram **sorteados** em 4 grupos. Três receberam uma mensagem por push e e-mail (desafio, cupom ou conteúdo) e um não recebeu nada (controle).
  - **Por que o sorteio importa:** os grupos têm o mesmo perfil (por exemplo, 40% a 41% de mensais em todos). Então a diferença de saída entre um grupo e o controle é **efeito da mensagem**.
- **Quem entra:** todos os sorteados, como foram sorteados, tenham aberto a mensagem ou não (intenção de tratar). Comparar só quem abriu misturaria o efeito da mensagem com o perfil de quem abre.
- **Janela:** de 10/08 a 30/09 (51 dias).
- **Duas medidas de resultado:**
  - **anunciou a saída:** desligou a renovação ou cancelou pelo site, sem religar até 30/09. É a medida principal, a mesma do modelo de churn (D-053). Conta só quem ainda não tinha anunciado antes do envio.
  - **saiu:** a assinatura terminou na janela. Para o anual quase não cabe em 51 dias.
- **Persona:** a régua da segmentação (D-054) aplicada ao que se sabia em **31/07**, antes do envio. Assim, a campanha não mexe em quem é de qual persona. Ficaram 342 sorteados sem persona, por falta de dados em 31/07.
- **Efeito:** grupo menos controle, em pontos percentuais (pp), com intervalo de confiança de 95%. Um efeito negativo quer dizer **menos** saída.

## Total

| Mensagem | Anunciou a saída | Efeito × controle | Saiu | Efeito × controle |
|---|---|---|---|---|
| Controle | 10,6% | — | 9,8% | — |
| Desafio | 7,7% | **−2,9 pp** [−4,4; −1,4] | 8,7% | −1,1 pp [−2,4; +0,3] |
| Cupom | 9,4% | −1,2 pp [−2,7; +0,4] | 7,8% | **−1,9 pp** [−3,2; −0,6] |
| Conteúdo | 10,3% | −0,3 pp [−1,9; +1,2] | 9,1% | −0,6 pp [−2,0; +0,8] |

**Atenção à mensagem** (só descreve; não mede retenção): cerca de 31% abriram o push, 18% abriram o e-mail e 14% a 16% clicaram, sem diferença relevante entre as três mensagens.

## Por plano: onde está a virada

| Plano | Mensagem | Anunciou | Efeito × controle | Saiu | Efeito × controle |
|---|---|---|---|---|---|
| **Mensal** | Controle | 13,4% | — | 14,5% | — |
| | Desafio | 7,5% | **−5,9 pp** [−8,2; −3,7] | 11,1% | **−3,4 pp** [−5,8; −1,0] |
| | Cupom (30% por 3 meses) | 6,0% | **−7,5 pp** [−9,6; −5,3] | 8,8% | **−5,7 pp** [−8,1; −3,4] |
| | Conteúdo | 9,5% | **−3,9 pp** [−6,3; −1,5] | 13,5% | −1,0 pp [−3,5; +1,6] |
| **Anual** | Controle | 8,1% | — | 6,6% | — |
| | Desafio | 7,9% | −0,2 pp [−2,1; +1,7] | 7,0% | +0,4 pp |
| | Cupom (1 mês grátis) | 12,5% | **+4,4 pp** [+2,3; +6,5] | 7,2% | +0,6 pp |
| | Conteúdo | 10,9% | **+2,8 pp** [+0,8; +4,8] | 6,1% | −0,5 pp |

No anual, o efeito só aparece em "anunciou". Quem desligou a renovação só vai sair de fato na data de renovar, depois de 30/09.

## Por persona e plano (anunciou a saída, efeito × controle em pp)

| Persona | Plano | Controle | Desafio | Cupom | Conteúdo |
|---|---|---|---|---|---|
| O novato | mensal | 15,5% | −5,2 | −5,9 | −2,7 |
| O novato | anual | 13,8% | **−9,0** | +1,7 | −3,8 |
| O atleta | mensal | 15,1% | −7,7 | −8,7 | −6,5 |
| O atleta | anual | 7,6% | −3,2 | +4,5 | +4,9 |
| O corredor de rua | mensal | 11,6% | −3,8 | −7,0 | −5,7 |
| O corredor de rua | anual | 8,5% | **+4,6** | **+7,8** | **+6,4** |
| Quem treina em casa | mensal | 11,1% | −5,2 | −6,6 | −1,8 |
| Quem treina em casa | anual | 5,4% | +0,9 | +2,1 | +1,0 |

Cada célula tem de 230 a 500 pessoas no controle, por isso esses números são **indicativos**: servem para gerar hipóteses, não como prova isolada. O padrão, porém, é o mesmo nas quatro personas.

## O que isso muda no plano

1. **Mensal:** contatar vale a pena em todas as personas. O cupom tem o maior efeito, mas tem custo (R$ 35,91 por pessoa). O desafio chega perto (−5,9 pp contra −7,5 pp) e não custa nada. A escolha entre os dois é uma conta de retorno (etapa 10).
2. **Anual:** **não mandar cupom nem conteúdo em massa.** O anual parado, sobretudo o corredor de rua, é o "não perturbe": o lembrete o empurra a desligar.
   - A exceção é o **desafio para o novato anual**, com −9,0 pp, a maior redução da tabela.
3. **Primeira regra de contato** para a etapa 8, a validar com o modelo e o retorno:

   | Plano | Persona | Ação |
   |---|---|---|
   | Mensal | todas | desafio ou cupom |
   | Anual | novato | desafio |
   | Anual | demais | não contatar em massa; só ações humanas e pontuais perto da renovação |

4. **Para o retorno em reais (etapa 10):** o efeito usado é o desta tabela. Por exemplo, a cada 100 mensais que recebem o cupom, cerca de 7 deixam de desligar a renovação. Ninguém "fica 100%".

## Limites

- **A janela é curta (51 dias).** Para o anual, mede o anúncio da saída, não a saída. Não sabemos se quem desligou religaria depois de 30/09.
- **Três mensagens × vários recortes:** quanto mais comparações, maior a chance de uma diferença aparecer por sorte. Os resultados por persona e plano são indicativos. Os do total e por plano são os mais firmes.
- **A campanha mediu um envio só,** por push e e-mail. O efeito de WhatsApp ou de um atendimento do CS não foi testado.
- **Conferência:** sem os 48 que estavam em teste no envio (D-036), os resultados ficam praticamente iguais (ver o JSON).
