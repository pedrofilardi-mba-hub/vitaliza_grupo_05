# Registro de decisões: Vitaliza, grupo 05

Cada decisão que muda um número, um método ou o escopo entra aqui, da mais antiga para a mais recente. Uma decisão revista não é apagada: ela ganha o status "substituída por D-XXX".

Modelo geral:

```
## D-XXX: título curto
- Data: AAAA-MM-DD · Responsável: nome · Status: proposta | aceita | substituída por D-YYY
- Contexto: o que motivou a decisão
- Decisão: o que foi decidido
- Alternativas consideradas: e por que foram descartadas
- Impacto: o que muda (arquivos, números, objetivos do case afetados)
```

Decisões de qualidade de dados ("limpar é decidir": corrigir, remover ou marcar) usam o modelo da skill `qualidade-dados`. Ele acrescenta a dimensão, o problema (Q-ID do relatório em `saidas/qualidade/`) e o **efeito na contagem**:

```
## D-XXX: <arquivo> · título curto do problema
- Data: AAAA-MM-DD · Responsável: nome · Status: aceita
- Dimensão: completude | validade | consistência | unicidade | temporalidade · Problema: Q-<arq>-NN (saidas/qualidade/<arquivo>.md)
- Contexto: o problema em uma frase, com n e %
- Decisão: corrigir | remover | marcar: como, exatamente
- Motivo: por que esta opção
- Alternativas consideradas: as outras opções e por que não
- Efeito na contagem: linhas antes → depois; valores alterados; colunas novas
- Impacto: objetivos do case ou arquivos afetados
```

---

## D-001: Dados brutos fora do repositório
- Data: 2026-10-22 · Responsável: grupo · Status: aceita
- Contexto: o data room tem cerca de 200 MB, com dois zips de heatmaps e dados pessoais (e-mail, data de nascimento).
- Decisão: `dados/brutos/` entra no `.gitignore`. Cada integrante copia os arquivos do data room para essa pasta, e eles não são alterados.
- Alternativas consideradas: versionar os dados com Git LFS. Foi descartado pelo tamanho e por causa dos dados pessoais.
- Impacto: todo arquivo de `dados/processados/` precisa poder ser recriado a partir de um script em `src/`.

## D-002: Data de corte e horizonte de previsão
- Data: 2026-10-22 · Responsável: grupo · Status: aceita
- Contexto: o enunciado fixa o corte da base em 30/09/2026 e pede a probabilidade de saída nos 60 dias seguintes.
- Decisão: corte em 30/09/2026 e alvo de churn na janela de 01/10 a 29/11/2026. Nenhuma variável usa dado posterior ao corte.
- Alternativas consideradas: nenhuma, porque é premissa do case.
- Impacto: os objetivos 4 a 7. A validação do modelo usa separação no tempo.

## D-003: onboarding.csv · objetivo vazio ou disfarçado
- Data: 2026-10-29 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: completude · Problema: Q-onb-01 (saidas/qualidade/onboarding.md)
- Contexto: `objetivo_texto` tem 19.235 vazios reais (30,1%). São 5.467 nulos e 13.768 respostas que não dizem nada (`nada`, `x`, `.`, `asdf`, `kkkk`, `nao sei`, `ok`, `-`, `sla`, emoji).
- Decisão: corrigir e marcar. Na cópia processada, os disfarçados viram vazio, pela regra `vazio_disfarcado` de `src/qualidade.py`, e é criada a coluna `objetivo_informado` (sim/não). Os brutos não mudam.
- Motivo: a extração com IA (objetivo 5) deve ler só textos com conteúdo, e a marcação preserva o fato de não ter respondido.
- Alternativas consideradas: só marcar (a IA leria `asdf` como objetivo); remover as contas (−30,1% da base, perdendo as outras respostas válidas).
- Efeito na contagem: 63.929 contas → 63.929; `objetivo_texto` preenchido de 58.462 para 44.694 (13.768 valores viram vazio); 1 coluna nova.
- Impacto: objetivo 3 (segmentos pela necessidade) e objetivo 5 (extração com IA e custo por assinante).

## D-004: onboarding.csv · como_conheceu fora da base processada
- Data: 2026-10-29 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: consistência · Problema: Q-onb-02 (saidas/qualidade/onboarding.md)
- Contexto: cada resposta de `como_conheceu` corresponde 100% a um único `usuarios.canal_aquisicao`. Além disso, tem 25,2% de vazio real e 2.397 linhas com grafia variante.
- Decisão: remover a coluna da cópia processada. O canal de aquisição vem de `usuarios.canal_aquisicao`. Os brutos não mudam.
- Motivo: a informação é redundante, e a fonte alternativa está completa e limpa.
- Alternativas consideradas: corrigir e manter (duplicaria uma coluna existente); marcar os vazios (manteria a redundância).
- Efeito na contagem: 63.929 contas → 63.929; 1 coluna a menos.
- Impacto: as variáveis de aquisição dos objetivos 2, 3 e 4 usam só `canal_aquisicao`.

## D-005: onboarding.csv · nivel e dias_por_semana vazios
- Data: 2026-10-29 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: completude · Problema: Q-onb-03 (saidas/qualidade/onboarding.md)
- Contexto: `nivel` tem 4.513 vazios (7,1%) e `dias_por_semana`, 6.368 (10,0%), em 10.408 contas. Os vazios são independentes entre si e não se ligam a assinar nem a sair.
- Decisão: marcar. Na cópia processada, `nivel` ganha a categoria `nao_informado`; `dias_por_semana` fica vazio e é criada a coluna `dias_informado`. Se um modelo exigir número, a mediana entra só na modelagem, junto com a marcação. Os brutos não mudam.
- Motivo: não inventar dado e não perder 16% das contas.
- Alternativas consideradas: imputar a moda e a mediana (10.881 valores inventados); remover as contas (de 63.929 para 53.521, −16,3%).
- Efeito na contagem: 63.929 contas → 63.929; 4.513 valores de `nivel` viram `nao_informado`; 1 coluna nova.
- Impacto: objetivos 3 e 4.

## D-006: onboarding.csv · dias_por_semana como número
- Data: 2026-10-29 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: consistência · validade · Problema: Q-onb-04 (saidas/qualidade/onboarding.md)
- Contexto: `dias_por_semana` aparece em 4 formas: `3` (33.527), `3 vezes` (11.563), `3x` (11.554) e `todos` (917).
- Decisão: corrigir. Na cópia processada, o número é extraído e `todos` vira 7; a coluna passa a inteiro, de 1 a 7. Os brutos não mudam.
- Motivo: o valor certo é recuperável sem ambiguidade. "Todos" foi lido como todos os dias da semana.
- Alternativas consideradas: `todos` como vazio (perderia 917 respostas válidas); remover as linhas fora do padrão (−37,6%).
- Efeito na contagem: 63.929 contas → 63.929; 24.034 valores convertidos (23.117 com texto e 917 `todos`); 6.368 continuam vazios (D-005).
- Impacto: objetivos 3 e 4 (intenção de frequência declarada na entrada).

## D-007: onboarding.csv · objetivo normalizado para contagem
- Data: 2026-10-29 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: consistência · Problema: Q-onb-05 (saidas/qualidade/onboarding.md)
- Contexto: 17.179 textos distintos de `objetivo_texto` viram 12.257 depois de normalizar; 9.884 linhas (15,5%) diferem da grafia mais comum só por acento, emoji ou espaço trocado.
- Decisão: marcar. Na cópia processada é criada a coluna `objetivo_norm` (minúsculas, sem acento, sem emoji, sem espaços e pontuação), só para contar e agrupar. A extração com IA usa o texto original. Os brutos não mudam.
- Motivo: agrupar sem perder o texto original, que a IA interpreta bem.
- Alternativas consideradas: sobrescrever pela grafia mais comum (perde o original e os emoji).
- Efeito na contagem: 63.929 contas → 63.929; 1 coluna nova; nenhum texto alterado.
- Impacto: objetivo 3 (contagem de necessidades) e objetivo 5.

## D-008: onboarding.csv · contas sem onboarding
- Data: 2026-10-29 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: completude · Problema: Q-onb-06 (saidas/qualidade/onboarding.md)
- Contexto: 1.019 das 64.948 contas de `usuarios.csv` (1,6%) não têm linha no onboarding. Delas, 60 são `interno`, 41 têm cadastro em 2027, e só 5,9% assinaram (contra 50,3% na base).
- Decisão: marcar. Ao juntar o onboarding com outras tabelas, é criada a coluna `tem_onboarding`. As contas internas e as de 2027 ficam para a avaliação de `usuarios.csv`.
- Motivo: é um grupo diferente da base, e tirá-lo enviesaria a taxa de conversão.
- Alternativas consideradas: remover das análises (−1,6% das contas, com viés).
- Efeito na contagem: 64.948 contas → 64.948 nas tabelas integradas; 1 coluna nova.
- Impacto: integração das tabelas pelo `user_id` (objetivo 1) e análises de conversão.

## D-009: eventos_assinatura.csv · horários convertidos para Brasília
- Data: 2026-10-29 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: temporalidade · consistência · Problema: Q-eve-01 (saidas/qualidade/eventos_assinatura.md)
- Contexto: as lojas (App Store, Google Play) gravam em UTC (`...Z`) e o site em Brasília; são 186.323 horários em UTC (67,6%). Sem converter, 753 eventos caem no mês errado.
- Decisão: corrigir. Na cópia processada, os horários em UTC são convertidos para Brasília (UTC−3), e o original fica em `data_hora_original`. Os brutos não mudam.
- Motivo: depois da conversão, 100% das 17.830 expirações caem no mesmo dia de `assinaturas.data_fim`; sem converter, só 92,1%.
- Alternativas consideradas: só marcar o fuso (os 753 continuariam no mês errado nas contagens).
- Efeito na contagem: 275.565 eventos → 275.565; 186.323 horários convertidos; 21.951 mudam de dia; 753 mudam de mês; 1 coluna nova.
- Impacto: série de churn mensal (objetivos 1 e 2) e toda contagem por dia ou mês.

## D-010: eventos_assinatura.csv · fase teste ou pago
- Data: 2026-10-29 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: completude · Problema: Q-eve-02 (saidas/qualidade/eventos_assinatura.md)
- Contexto: `plano` está vazio em 72.873 eventos (26,4%). São 66.139 eventos de teste grátis e 6.734 desligamentos de renovação feitos durante o teste.
- Decisão: marcar. Na cópia processada é criada a coluna `fase`: `teste` para os eventos de teste e para os desligamentos sem plano anterior; `pago` para os demais. Os brutos não mudam.
- Motivo: desistir no teste grátis e cancelar depois de pagar são comportamentos diferentes; só o segundo é churn de assinante pagante.
- Alternativas consideradas: remover os eventos de teste (−26,4% dos eventos e todo o histórico de teste).
- Efeito na contagem: 275.565 eventos → 275.565; 1 coluna nova (72.873 eventos `teste`, 202.692 `pago`).
- Impacto: definição de churn pagante (objetivo 1) e análise de conversão do teste.

## D-011: eventos_assinatura.csv · motivo da saída vindo de assinaturas.csv
- Data: 2026-10-29 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: completude · Problema: Q-eve-03 (saidas/qualidade/eventos_assinatura.md)
- Contexto: só 6.071 das 17.830 expirações (34%) têm `detalhe`. `assinaturas.motivo_fim` tem o motivo de todas e concorda 100% onde os dois existem.
- Decisão: corrigir. Na cópia processada, o motivo de cada expiração é preenchido a partir de `assinaturas.motivo_fim`, ligando por `user_id` e dia do fim (com o fuso já convertido, D-009). O motivo serve para medir e descrever o churn, **nunca como variável de previsão** para quem está ativo. Os brutos não mudam.
- Motivo: separar a saída voluntária (renovação desligada) da involuntária (falha de pagamento, chargeback) define em quem vale agir.
- Alternativas consideradas: marcar como desconhecido (66% das saídas sem motivo).
- Efeito na contagem: 275.565 eventos → 275.565; motivo preenchido de 6.071 para 17.830 expirações (16.145 renovação desligada, 1.321 falha de pagamento, 292 chargeback, 72 reembolso).
- Impacto: objetivos 2 e 6 (por que saem e em quem agir).

## D-012: eventos_assinatura.csv · eventos atípicos marcados
- Data: 2026-10-29 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: consistência · validade · Problemas: Q-eve-04 e Q-eve-05 (saidas/qualidade/eventos_assinatura.md)
- Contexto: 611 eventos (0,2%) em ordem atípica, como o desligamento depois da expiração ou a expiração logo após uma renovação. Além disso, 1.154 cobranças fora do ciclo: 1.144 mensais fora de 25 a 35 dias e 10 anuais fora de 355 a 375.
- Decisão: marcar. Na cópia processada são criadas `sequencia_atipica` e `ciclo_atipico`. A regra de estado usa eventos-chave: saída = `assinatura_expirada`, em qualquer ordem; ativo = cobrança (`assinatura_iniciada` ou `renovacao`) sem expiração posterior. O ciclo atípico será investigado junto com `pagamentos.csv`. Os brutos não mudam.
- Motivo: são poucos casos, sem valor certo conhecido, e a regra de estado já reproduz os 14.753 ativos do enunciado com eles dentro.
- Alternativas consideradas: remover os atípicos (−1.765 eventos, inclusive expirações reais); reordenar ou inferir eventos (inventaria a sequência).
- Efeito na contagem: 275.565 eventos → 275.565; 2 colunas novas; ativos em 30/09/2026 = 14.753.
- Impacto: reconstrução da situação de cada assinante numa data (objetivo 1).

## D-013: assinaturas.csv · contas de cortesia fora das métricas
- Data: 2026-10-29 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: validade · Problema: Q-ass-01 (saidas/qualidade/assinaturas.md)
- Contexto: 60 assinaturas `cortesia`, canal `interno`, todas ativas, sem eventos e sem cobrança. São contas internas, e o dicionário só prevê os planos `mensal` e `anual`.
- Decisão: marcar. Na cópia processada é criada a coluna `pagante` (sim/não), e as 60 `cortesia` ficam como `não`, fora de toda conta de assinantes, churn e receita. Os brutos não mudam.
- Motivo: o dado está certo, só não é de pagante; marcar mantém o registro e evita inflar as métricas.
- Alternativas consideradas: remover as 60 da cópia processada (perderia o registro de quem são).
- Efeito na contagem: 32.643 assinaturas → 32.643; ativos pagantes = 14.753 (e não 14.813); 1 coluna nova.
- Impacto: toda métrica de base, churn e receita (objetivos 1, 2 e 7).

## D-014: assinaturas.csv · histórico só a partir de julho de 2024
- Data: 2026-10-29 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: completude · temporalidade · Problema: Q-ass-02 (saidas/qualidade/assinaturas.md)
- Contexto: nenhuma assinatura termina antes de 07/07/2024. As 5.200 iniciadas antes de 07/2024 são só as que sobreviveram até lá; as que saíram antes não estão em nenhum arquivo.
- Decisão: marcar. Na cópia processada é criada a coluna `inicio_antes_historico` (sim/não). Regra: **taxas de churn só a partir de 07/2024**, e análises por ano de entrada ou tempo de casa sempre com a ressalva de que os clientes antigos são sobreviventes. Os brutos não mudam.
- Motivo: não há como recuperar o que falta, e remover tiraria 1.462 assinantes ativos reais. A série de churn pedida (2025 e 2026) está inteira no período coberto.
- Alternativas consideradas: remover as 5.200 (de 32.643 para 27.443, perdendo 1.462 ativos).
- Efeito na contagem: 32.643 assinaturas → 32.643; 1 coluna nova (5.200 marcadas).
- Impacto: série de churn (objetivos 1 e 2), tempo de casa no modelo e nos segmentos (objetivos 3 e 4).

## D-015: assinaturas.csv · colunas de retrato nunca usadas para prever
- Data: 2026-10-29 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: temporalidade · Problema: Q-ass-03 (saidas/qualidade/assinaturas.md)
- Contexto: `status_atual`, `renovacao_automatica`, `data_fim` e `motivo_fim` descrevem o dia 01/10/2026; o sistema sobrescreve o valor a cada mudança.
- Decisão: marcar. Na cópia processada, as quatro colunas ganham o prefixo `retrato_0110_`. Regra: **nunca usar como variável de previsão**; a situação em datas passadas vem de `eventos_assinatura.csv` (D-012). Os brutos não mudam.
- Motivo: evitar vazamento. Usar essas colunas daria ao modelo a resposta, e na prática a empresa não teria a informação a tempo de agir.
- Alternativas consideradas: remover as colunas (perderia o motivo da saída, usado no D-011).
- Efeito na contagem: 32.643 assinaturas → 32.643; 4 colunas renomeadas.
- Impacto: objetivo 4 (modelo de churn) e qualquer análise do passado.

## D-016: assinaturas.csv · assinatura antes do cadastro
- Data: 2026-10-29 · Responsável: Pedro Filardi · Status: substituída por D-023 (o motivo abaixo estava errado: as 42 são contas internas de cortesia)
- Dimensão: validade · consistência · Problema: Q-ass-04 (saidas/qualidade/assinaturas.md)
- Contexto: 42 assinaturas ativas começam antes de `usuarios.data_cadastro` (de 8 a 612 dias antes). O início bate com os eventos; o erro está no cadastro.
- Decisão: marcar. Na cópia processada é criada a coluna `cadastro_inconsistente` (sim/não). A correção da data de cadastro será decidida na avaliação de `usuarios.csv`. Os brutos não mudam.
- Motivo: a data de início é confirmada pelos eventos, e o problema pertence a outro arquivo.
- Alternativas consideradas: remover as 42 (perderia assinantes ativos reais); corrigir já o cadastro (é decisão do `usuarios.csv`).
- Efeito na contagem: 32.643 assinaturas → 32.643; 1 coluna nova (42 marcadas).
- Impacto: cálculos de tempo entre cadastro e assinatura; pendência para a avaliação de `usuarios.csv`.

## D-017: usuarios.csv · cidade padronizada
- Data: 2026-10-29 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: consistência · Problema: Q-usu-01 (saidas/qualidade/usuarios.md)
- Contexto: `cidade` tem 36 grafias para 13 cidades (`Sampa`, `SP`, `S. Paulo`, `SAO PAULO`, `BH`, `Floripa`, `BSB`…); 13.601 contas (20,9%) fora da grafia padrão.
- Decisão: corrigir. Na cópia processada, as 36 grafias são mapeadas para os 13 nomes oficiais, com uma tabela de-para registrada no código. Os brutos não mudam.
- Motivo: as grafias são inequívocas, e a `uf` (limpa, uma por cidade) confirma cada mapeamento.
- Alternativas consideradas: manter como está (contagens por cidade partidas).
- Efeito na contagem: 64.948 contas → 64.948; 13.601 cidades reescritas (SP 8.371, RJ 2.245, BH 1.340, Brasília 896, Florianópolis 749).
- Impacto: análises e segmentos por localização (objetivos 2 e 3).

## D-018: usuarios.csv · sexo padronizado e só para controle
- Data: 2026-10-29 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: consistência · completude · Problema: Q-usu-02 (saidas/qualidade/usuarios.md)
- Contexto: `sexo` tem 6 grafias (`F`, `Fem`, `feminino`, `M`, `Masc`, `masculino`) e 3.142 vazios (4,8%).
- Decisão: corrigir. Na cópia processada, os valores viram `F` e `M`, e os vazios viram `nao_informado`. Regra: sexo só para descrever e controlar análises, **nunca como critério de oferta ou contato**. Os brutos não mudam.
- Motivo: as grafias são inequívocas. Pela LGPD (art. 6º, IX, não discriminação) e pelas Aulas 2 e 3, gênero não deve guiar decisões, e não teve poder preditivo (AUC 0,50).
- Alternativas consideradas: remover a coluna (perderia a variável de controle).
- Efeito na contagem: 64.948 contas → 64.948; 24.830 valores reescritos; 3.142 vazios viram `nao_informado` (F 32.507, M 29.299).
- Impacto: objetivos 3 (segmentos) e 6 (regra de contato, que não pode usar sexo).

## D-019: usuarios.csv · sistema padronizado
- Data: 2026-10-29 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: consistência · Problema: Q-usu-03 (saidas/qualidade/usuarios.md)
- Contexto: `sistema` tem 5 grafias para 2 sistemas; 16.067 contas (24,7%) fora da grafia padrão.
- Decisão: corrigir. Na cópia processada, os valores viram `android` e `ios`. Os brutos não mudam.
- Motivo: as grafias são inequívocas.
- Alternativas consideradas: manter as grafias (contagens partidas).
- Efeito na contagem: 64.948 contas → 64.948; 16.067 valores reescritos (android 35.151, ios 29.797).
- Impacto: análises por canal de pagamento e por loja (objetivos 2 e 6).

## D-020: usuarios.csv · datas de nascimento falsas viram vazio
- Data: 2026-10-29 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: validade · completude · Problema: Q-usu-04 (saidas/qualidade/usuarios.md)
- Contexto: 412 nascimentos em 01/01/1900, 194 numa mesma data de 2031 (datas de preenchimento padrão) e 3.301 vazios; 1 conta com 13 a 17 anos.
- Decisão: corrigir. Na cópia processada, as 606 datas falsas viram vazio, e é criada a coluna `idade_informada` (sim/não). Regras: idade só como variável de controle, **nunca como critério de oferta ou contato**; a conta menor de 18 anos é marcada e fica fora de qualquer campanha. Os brutos não mudam.
- Motivo: as datas falsas distorcem médias e segmentos. Pela LGPD e pela Aula 3, idade não deve decidir ofertas, e menores pedem cuidado extra.
- Alternativas consideradas: remover as contas sem nascimento válido (−3.907, −6,0%); manter e marcar como suspeita (médias distorcidas).
- Efeito na contagem: 64.948 contas → 64.948; nascimento preenchido de 61.647 para 61.041; 1 coluna nova; 1 conta marcada como menor.
- Impacto: objetivos 3 e 4 (idade como controle) e 6 (exclusão do menor das campanhas).

## D-021: usuarios.csv · contas criadas depois do corte removidas
- Data: 2026-10-29 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: temporalidade · validade · Problema: Q-usu-05 (saidas/qualidade/usuarios.md)
- Contexto: 119 contas com `data_cadastro` entre 10/2026 e 04/2027, depois da exportação (01/10/2026). Nenhuma tem evento, assinatura ou onboarding.
- Decisão: remover. As 119 ficam fora da cópia processada. Os brutos não mudam.
- Motivo: as datas são impossíveis, as contas não carregam nenhuma outra informação, e a D-002 proíbe dado posterior ao corte.
- Alternativas consideradas: marcar com `cadastro_pos_corte` (deixaria contas "do futuro" nos totais).
- Efeito na contagem: 64.948 contas → 64.829.
- Impacto: total de contas e taxa de conversão de cadastro em assinatura (objetivo 1).

## D-022: usuarios.csv · código de pessoa para contas duplicadas
- Data: 2026-10-29 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: unicidade · Problema: Q-usu-06 (saidas/qualidade/usuarios.md)
- Contexto: 959 pares de contas (1.918) com o mesmo e-mail, variando só maiúsculas e minúsculas, com a mesma UF e a mesma data de nascimento; em nenhum par as duas contas pagaram.
- Decisão: marcar. Na cópia processada é criada `pessoa_id`, um código derivado do e-mail em minúsculas que não revela o e-mail. Contagens "por conta" usam `user_id`; "por pessoa" usam `pessoa_id`. Os brutos não mudam.
- Motivo: nenhum dado se perde, e a ligação com os outros arquivos pelo `user_id` continua intacta.
- Alternativas consideradas: fundir as contas (reescreveria o `user_id` em todos os arquivos, com risco de erro em cascata); remover a conta sem assinatura de cada par (−959 contas e o histórico de uso delas).
- Efeito na contagem: 64.948 contas → 64.948 (64.829 depois da D-021); pessoas distintas = 63.989 antes da D-021; 1 coluna nova.
- Impacto: conversão e segmentos por pessoa (objetivos 1 e 3).

## D-023: correção da D-016 · as 42 assinaturas são contas internas
- Data: 2026-10-29 · Responsável: Pedro Filardi · Status: aceita · Substitui: D-016
- Dimensão: validade · Problema: Q-usu-07 (saidas/qualidade/usuarios.md) e Q-ass-04 (saidas/qualidade/assinaturas.md)
- Contexto: a D-016 afirmou que as 42 assinaturas com início antes do cadastro eram de assinantes ativos e que o erro estava no cadastro, porque o início "batia com os eventos". A avaliação de `usuarios.csv` mostrou que as 42 são todas `cortesia` / `interno`, sem nenhum evento; o motivo da D-016 era falso.
- Decisão: nenhuma data é alterada e a coluna `cadastro_inconsistente` não é criada. O caso pertence às contas internas, que já estão fora de todas as métricas pela D-013.
- Motivo: corrigir o registro sem apagar a decisão anterior.
- Alternativas consideradas: manter a D-016 (deixaria um motivo falso no registro).
- Efeito na contagem: 0 contas; 0 colunas (a coluna prevista na D-016 deixa de existir).
- Impacto: nenhum número de negócio muda.
## D-024: pagamentos.csv · cobranças repetidas removidas
- Data: 2026-11-03 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: unicidade · Problema: Q-pag-01 (saidas/qualidade/pagamentos.md)
- Contexto: 1.941 cobranças aprovadas repetidas (mesma conta, mesmo instante, mesmo valor), em 1.807 contas e em todos os meios de pagamento.
- Decisão: remover. Na cópia processada fica só a primeira de cada repetição. Os brutos não mudam.
- Motivo: são cópias de registro, não cobranças reais. Sem elas, as aprovadas batem 1 a 1 com os eventos de cobrança (159.989), o faturamento de setembro/2026 reproduz a Aula 2 (R$ 492.572), e quem aparece "cobrado em dobro" não reclamou mais no suporte (0,5% nos dois grupos).
- Alternativas consideradas: marcar com `cobranca_repetida` (toda soma precisaria lembrar do filtro).
- Efeito na contagem: 165.548 linhas → 163.607; aprovadas de 161.930 para 159.989; setembro/2026 de R$ 499.402 para R$ 492.572.
- Impacto: toda conta de receita e retorno (objetivo 7).

## D-025: pagamentos.csv · valores em texto convertidos para número
- Data: 2026-11-03 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: consistência · Problema: Q-pag-02 (saidas/qualidade/pagamentos.md)
- Contexto: 19.750 valores gravados como texto (`R$ 34,90`), todos do site (cartão 13.044, Pix 6.706), em 2024 e 2025.
- Decisão: corrigir. Na cópia processada, o `R$` é retirado, a vírgula vira ponto e o valor é guardado como número. Os brutos não mudam.
- Motivo: o valor certo é inequívoco, e sem converter essas linhas ficam fora das somas.
- Alternativas consideradas: remover as linhas (−11,9% das cobranças e toda a receita do site em 2024 e 2025).
- Efeito na contagem: 163.607 linhas → 163.607; 19.750 valores convertidos.
- Impacto: receita (objetivos 1 e 7).

## D-026: pagamentos.csv · horários convertidos para Brasília
- Data: 2026-11-03 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: temporalidade · Problema: Q-pag-03 (saidas/qualidade/pagamentos.md)
- Contexto: App Store e Google Play gravam em UTC (112.126 linhas); cartão e Pix em Brasília (53.422).
- Decisão: corrigir, com a mesma regra da D-009. Na cópia processada, os horários em UTC são convertidos para Brasília (UTC−3), e o original fica em `data_hora_original`. Os brutos não mudam.
- Motivo: com a conversão, as cobranças batem com os eventos no mesmo dia em 100% dos casos, e setembro/2026 reproduz a Aula 2 (R$ 499.402 antes de tirar as repetidas).
- Alternativas consideradas: só marcar o fuso (cobranças continuariam no mês errado).
- Efeito na contagem: 163.607 linhas → 163.607; 112.126 horários convertidos (menos os das repetidas removidas); 1 coluna nova.
- Impacto: receita mensal (objetivos 1 e 7).

## D-027: pagamentos.csv · retentativa real no lugar de "tentativa"
- Data: 2026-11-03 · Responsável: Pedro Filardi · Status: substituída por D-051 (a decisão vale; o número de retentativas reais estava errado: são 1.881, não 54)
- Dimensão: validade · Problema: Q-pag-04 (saidas/qualidade/pagamentos.md)
- Contexto: das 4.866 cobranças com `tentativa = 2`, só 54 vêm depois de uma recusa. As outras são a mensalidade normal do mês seguinte (3.888) ou a primeira cobrança da conta (924).
- Decisão: corrigir. Na cópia processada é criada `retentativa_real` (sim quando a cobrança vem depois de uma recusa da mesma conta), e a coluna `tentativa` original fica de fora. Os brutos não mudam.
- Motivo: a coluna original não significa o que o dicionário diz, e usá-la superestimaria a recuperação de cartões recusados (4.866 contra 54).
- Alternativas consideradas: remover a coluna sem substituta; manter com aviso no nome (ainda poderia ser usada por engano).
- Efeito na contagem: 163.607 linhas → 163.607; 54 marcadas como retentativa real; 1 coluna nova e 1 coluna a menos.
- Impacto: análise de churn involuntário (objetivos 2 e 6).
## D-028: uso_mensal.csv · base mensal padronizada por assinante ativo
- Data: 2026-11-03 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: temporalidade · completude · Problema: Q-uso-01 (saidas/qualidade/uso_mensal.md)
- Contexto: em 2025 o resumo só traz quem treinou no mês (0 linhas zeradas). Em 2026 traz todo mundo, com zero para quem não treinou e inclusive contas não assinantes (41.536 das 56.565 linhas de set/2026). A média de minutos "cai" de 265 para 118 na virada só por causa do registro.
- Decisão: corrigir. Na cópia processada é montada uma base com uma linha por assinante ativo em cada mês (situação pelos eventos, D-012). Quem não tem linha no mês recebe zero. As linhas de não assinantes ficam marcadas com `assinante_no_mes = não`. Os brutos não mudam.
- Motivo: só a base completa mostra "assinante que não treinou" do mesmo jeito nos dois anos, um sinal central para prever saída e para explicar a subida do churn em 2026.
- Alternativas consideradas: remover os zeros de 2026 (−303.735 linhas e perda do sinal de inatividade); só marcar o ano da regra (comparações entre anos continuariam erradas).
- Efeito na contagem: nenhuma linha do original é perdida; a base de assinantes passa a ter, por mês, o tamanho da base ativa (de cerca de 8,5 mil em jan/2025 a cerca de 15,4 mil em set/2026); 2025 ganha cerca de 2.400 linhas zeradas por mês; 1 coluna nova.
- Impacto: objetivos 2 (por que o churn subiu) e 4 (variáveis de uso no modelo).

## D-029: uso_mensal.csv × atividades.parquet · regra de fonte para o uso
- Data: 2026-11-03 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: consistência · Problema: Q-uso-02 (saidas/qualidade/uso_mensal.md)
- Contexto: em 2026, o resumo mensal conta de 69% a 70% dos treinos do detalhe (`atividades.parquet`); bate em só 60% dos pares pessoa-mês, e os minutos quase nunca coincidem. Nenhuma de 4 explicações testadas reproduz a diferença.
- Decisão: marcar, com regra de uso. Para 2026, treinos, minutos e dias ativos vêm do `atividades.parquet`, depois da avaliação de qualidade dele. O `uso_mensal.csv` vale para 2025 e para `sessoes_app`, que só existe nele. Nunca comparar números de fontes diferentes como se fossem a mesma medida. Na cópia processada é criada a coluna `fonte` (`resumo` ou `detalhe`). Os brutos não mudam.
- Motivo: o dicionário indica o detalhe como fonte de 2026, e ele é verificável treino a treino; o resumo é a única fonte de 2025 e das sessões no app.
- Alternativas consideradas: recalcular já o resumo de 2026 pelo detalhe (depende da avaliação de `atividades.parquet`); descartar o resumo de 2026 (perderia `sessoes_app`).
- Efeito na contagem: 591.662 linhas → 591.662; 1 coluna nova.
- Impacto: objetivos 2, 3 e 4. Pendência: perguntar ao professor se a diferença entre as fontes é proposital no case.
## D-030: atividades.parquet · horário do Garmin convertido para Brasília
- Data: 2026-11-03 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: temporalidade · Problema: Q-atv-01 (saidas/qualidade/atividades.md)
- Contexto: os 207.954 treinos do Garmin estão em UTC. Eles têm o pico às 9h, contra 6h no app e no Apple Health, e 34 deles caem em "01/10/2026".
- Decisão: corrigir. Na cópia processada, 3 horas são subtraídas do início dos treinos do Garmin, e o original fica em `inicio_original`. Os brutos não mudam.
- Motivo: é a mesma regra das D-009 e D-026, confirmada pelo padrão de horário, e é pré-condição para encontrar as duplicatas (D-031).
- Alternativas consideradas: remover os 34 de outubro (os outros 207.920 continuariam com o horário errado); só marcar o fuso.
- Efeito na contagem: 1.254.475 treinos → 1.254.475; 207.954 horários ajustados; os 34 de "outubro" passam para 30/09.
- Impacto: dias e meses de treino (objetivos 2 a 4) e detecção de duplicatas.

## D-031: atividades.parquet · treinos em dobro (app e relógio)
- Data: 2026-11-03 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: unicidade · Problema: Q-atv-02 (saidas/qualidade/atividades.md)
- Contexto: 9.383 treinos chegaram duas vezes, pelo app e pelo relógio (4.184 Apple Health e 5.199 Garmin). Regra da Aula 2: mesma conta, mesmo tipo, mesma duração, início a até 5 minutos (fuso já corrigido, D-030), uma origem `app` e outra `garmin` ou `apple_health`.
- Decisão: remover. Na cópia processada sai a cópia de origem `app`, e fica a do relógio. Os brutos não mudam.
- Motivo: o relógio tem os mesmos dados e mais a frequência cardíaca; manter as duas inflaria treinos e minutos de quem tem relógio.
- Alternativas consideradas: marcar `treino_duplicado` (toda contagem precisaria lembrar do filtro).
- Efeito na contagem: 1.254.475 treinos → 1.245.092.
- Impacto: variáveis de frequência e volume de treino (objetivos 3 e 4).

## D-032: atividades.parquet · tipos de treino em português
- Data: 2026-11-03 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: consistência · Problema: Q-atv-03 (saidas/qualidade/atividades.md)
- Contexto: 11 nomes para 7 tipos; 376.930 treinos (30%), todos registrados pelo app, com nome em inglês (`run`, `walk`, `strength`, `ride`).
- Decisão: corrigir. Na cópia processada, `run` vira corrida, `walk` vira caminhada, `strength` vira força e `ride` vira pedal. É criada a coluna `modalidade` (ar livre: corrida, caminhada e pedal; vídeo: força, funcional, hiit e yoga). Os brutos não mudam.
- Motivo: o mapeamento é inequívoco, e a proporção em inglês é igual em todas as versões do app.
- Alternativas consideradas: manter os 11 nomes (contagens por tipo partidas).
- Efeito na contagem: 1.245.092 treinos → 1.245.092; 376.930 tipos reescritos (menos os das duplicatas removidas); 1 coluna nova.
- Impacto: segmentos por tipo de treino (objetivo 3).

## D-033: atividades.parquet · distância recalculada pelo ritmo
- Data: 2026-11-03 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: validade · Problema: Q-atv-04 (saidas/qualidade/atividades.md)
- Contexto: 951 treinos acima de 200 km (máximo de 10.013 km), cerca de 100 vezes a distância real; ritmo e duração estão coerentes.
- Decisão: corrigir. Na cópia processada, a distância desses treinos passa a ser duração ÷ ritmo, e a original fica em `distancia_original`. Os brutos não mudam.
- Motivo: nas linhas normais, ritmo = duração ÷ distância em 99,6% dos casos, e a distância recalculada fica no padrão de cada tipo (corrida 6,67 km, típico 6,51).
- Alternativas consideradas: remover os treinos (−951 reais); deixar a distância vazia (perderia um valor recuperável).
- Efeito na contagem: 1.245.092 treinos → 1.245.092; 951 distâncias reescritas.
- Impacto: variáveis de distância e mapas de rota (objetivos 3 a 5).

## D-034: atividades.parquet · duração zero recalculada ou marcada
- Data: 2026-11-03 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: validade · Problema: Q-atv-05 (saidas/qualidade/atividades.md)
- Contexto: 3.649 treinos com 0 minuto. Desses, 1.972 têm distância e ritmo; 1.677 não têm.
- Decisão: corrigir e marcar. Na cópia processada, a duração dos 1.972 passa a ser ritmo × distância. Os 1.677 restantes ficam com duração vazia e a marca `duracao_invalida`: contam como treino, mas não entram na soma de minutos. Os brutos não mudam.
- Motivo: recuperar o que é recuperável sem inventar o resto.
- Alternativas consideradas: remover os 3.649 (perderia treinos reais); só marcar (perderia 1.972 durações recuperáveis).
- Efeito na contagem: 1.245.092 treinos → 1.245.092; 1.972 durações recalculadas; 1.677 marcadas.
- Impacto: minutos de treino (objetivos 3 e 4).

## D-035: atividades.parquet · distância de GPS falho descartada
- Data: 2026-11-03 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: validade · Problema: Q-atv-06 (saidas/qualidade/atividades.md)
- Contexto: 14.779 treinos com `gps_ok = falso`, todos ao ar livre; 7.455 deles têm uma distância gravada, cortada (mediana de 0,6 km) e sem ritmo.
- Decisão: marcar. Na cópia processada é criada `gps_falhou` nos 14.779; a distância dos 7.455 vira vazia, e o treino e a duração continuam valendo. Os brutos não mudam.
- Motivo: o treino aconteceu, só a distância não é confiável e não dá para recalcular, porque não há ritmo.
- Alternativas consideradas: remover os treinos (−14.779 reais).
- Efeito na contagem: 1.245.092 treinos → 1.245.092; 7.455 distâncias apagadas na cópia; 1 coluna nova.
- Impacto: médias de distância (objetivos 3 e 5).
## D-036: campanha_ago26.csv · sorteados ainda em teste grátis mantidos
- Data: 2026-11-03 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: validade · Problema: Q-cam-01 (saidas/qualidade/campanha_ago26.md)
- Contexto: 48 sorteados (0,3%) estavam no teste grátis às 10h de 10/08 e fizeram a 1ª cobrança naquele mesmo dia; 1 pagante ativo não foi sorteado; nenhuma conta interna foi sorteada.
- Decisão: marcar. Na cópia processada é criada `em_teste_no_envio`, e todos os 14.120 continuam na análise principal como foram sorteados. A análise é repetida sem os 48 só como conferência. Os brutos não mudam.
- Motivo: num experimento, analisar todos como foram sorteados evita viés; a mensagem pode ter influenciado a decisão de pagar, que aconteceu depois do sorteio.
- Alternativas consideradas: remover os 48 (de 14.120 para 14.072, com risco de viés).
- Efeito na contagem: 14.120 sorteados → 14.120; 1 coluna nova (48 marcados).
- Impacto: medição do efeito das mensagens (objetivos 6 e 7).

## D-037: campanha_ago26.csv · sim/não convertido para booleano
- Data: 2026-11-03 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: consistência · Problema: Q-cam-02 (saidas/qualidade/campanha_ago26.md)
- Contexto: `abriu_push`, `abriu_email` e `clicou` estão gravados como texto (`True`/`False`).
- Decisão: corrigir. Na cópia processada, as três colunas viram booleanos. Os brutos não mudam.
- Motivo: sem converter, somas e taxas de abertura e clique não funcionam.
- Alternativas consideradas: nenhuma viável.
- Efeito na contagem: 14.120 → 14.120; 3 colunas convertidas.
- Impacto: descrição do engajamento com as mensagens (objetivo 6).

## D-038: campanha_ago26.csv · regra para medir o efeito da campanha
- Data: 2026-11-03 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: validade (uso do dado) · Problema: Q-cam-03 (saidas/qualidade/campanha_ago26.md)
- Contexto: o arquivo mede atenção (abriu, clicou), não retenção. A janela observável vai de 10/08 ao corte, 30/09 (51 dias), e 59% dos sorteados são anuais, que só podem sair na renovação.
- Decisão: regra de análise.
  - O efeito de cada mensagem é a diferença entre o grupo e o controle, **com todos os sorteados** (intenção de tratar), e não só com quem abriu.
  - O resultado se mede pelos eventos (D-012), de 10/08 a 30/09, em duas medidas: (a) **saiu**: assinatura expirada no período; (b) **anunciou saída**: renovação desligada no período e não religada até 30/09.
  - Os resultados saem separados para mensal e anual.
  - Abertura e clique só descrevem a atenção à mensagem.
- Motivo: comparar só quem abriu mistura o efeito da mensagem com o perfil de quem abre; para os anuais, a saída efetiva quase não cabe em 51 dias.
- Alternativas consideradas: medir pelo clique ou pela abertura (não mede retenção); medir só a saída efetiva (ignora os anuais).
- Efeito na contagem: 0 linhas; regra registrada.
- Impacto: objetivo 6 (uplift por mensagem e segmento) e objetivo 7 (retorno em reais).
## D-039: amizades.csv · relações depois do corte removidas
- Data: 2026-11-03 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: temporalidade · Problema: Q-amz-01 (saidas/qualidade/amizades.md)
- Contexto: 273 relações (0,2%) com `desde` entre 01/10 e 09/10/2026, depois do corte (30/09) e até depois da exportação (01/10).
- Decisão: remover. As 273 ficam fora da cópia processada. Os brutos não mudam.
- Motivo: a D-002 proíbe informação posterior ao corte, e é a mesma regra da D-021.
- Alternativas consideradas: marcar com `apos_corte` (risco de alguém esquecer o filtro).
- Efeito na contagem: 113.480 relações → 113.207.
- Impacto: variáveis de rede social (objetivos 3 e 4).
## D-040: tickets_suporte.csv · categoria pelo texto do cliente
- Data: 2026-11-03 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: consistência · Problema: Q-tk-01 (saidas/qualidade/tickets_suporte.md)
- Contexto: em 33,8% dos chamados com texto repetido (1.383 de 4.090), a categoria do atendente difere da mais comum dada ao mesmo texto.
- Decisão: marcar. Na cópia processada, a categoria original fica, e é criada `categoria_texto`, derivada do texto do cliente: por enquanto, a categoria mais comum para o mesmo texto normalizado; no objetivo 5, a classificação pela IA, conferida contra uma amostra rotulada à mão. Regra: análises por tema usam `categoria_texto`. Os brutos não mudam.
- Motivo: o texto do cliente é a fonte mais estável; a escolha do atendente varia para o mesmo problema.
- Alternativas consideradas: sobrescrever a categoria (perderia a original); remover a coluna.
- Efeito na contagem: 4.422 chamados → 4.422; 1 coluna nova.
- Impacto: temas de chamado como hipótese de churn (objetivo 2) e extração com IA (objetivo 5).

## D-041: tickets_suporte.csv · situação do chamado em 30/09
- Data: 2026-11-03 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: temporalidade · Problema: Q-tk-02 (saidas/qualidade/tickets_suporte.md)
- Contexto: 41 chamados abertos em setembro/2026 foram resolvidos entre 01/10 e 07/10, depois do corte.
- Decisão: corrigir. Na cópia processada é criada `status_no_corte`: os 41 ficam `aberto`, e a data de resolução não entra nas variáveis. Os originais ficam preservados. Os brutos não mudam.
- Motivo: em 30/09 os chamados estavam abertos; usar "resolvido" seria informação posterior ao corte (D-002).
- Alternativas consideradas: remover os 41 (perderia o fato de a pessoa ter aberto chamado); só marcar (o status continuaria "vendo o futuro").
- Efeito na contagem: 4.422 chamados → 4.422; 41 situações ajustadas no corte; 1 coluna nova.
- Impacto: variáveis de suporte no modelo (objetivo 4).

## D-042: tickets_suporte.csv · texto normalizado para contagem
- Data: 2026-11-03 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: consistência · Problema: Q-tk-03 (saidas/qualidade/tickets_suporte.md)
- Contexto: 303 textos distintos viram 195 depois de normalizar; 529 chamados (12,0%) diferem da grafia mais comum só por acento ou letra trocada.
- Decisão: marcar. Na cópia processada é criada `texto_norm`, só para contar e agrupar; a IA lê o texto original. Mesma regra da D-007. Os brutos não mudam.
- Motivo: agrupar sem perder o texto original.
- Alternativas consideradas: sobrescrever pela grafia mais comum (perde o original).
- Efeito na contagem: 4.422 chamados → 4.422; 1 coluna nova.
- Impacto: contagens por tema (objetivos 2 e 5).
## D-043: feed_posts.csv · posts depois do corte removidos
- Data: 2026-11-03 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: temporalidade · Problema: Q-fp-01 (saidas/qualidade/feed_posts.md)
- Contexto: 122 posts (0,1%) entre 01/10 e 07/10/2026, depois do corte.
- Decisão: remover. Os 122 ficam fora da cópia processada. Os brutos não mudam.
- Motivo: a D-002 proíbe informação posterior ao corte; é a mesma regra das D-021 e D-039.
- Alternativas consideradas: marcar com `apos_corte` (risco de esquecer o filtro).
- Efeito na contagem: 119.309 posts → 119.187.
- Impacto: variáveis de texto e de engajamento social (objetivos 4 e 5).

## D-044: feed_posts.csv · posts antes do horário de cadastro marcados
- Data: 2026-11-03 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: validade · consistência · Problema: Q-fp-02 (saidas/qualidade/feed_posts.md)
- Contexto: 692 posts (0,6%, de 688 contas) aparecem de minutos a 16,6 horas antes do horário de criação da conta, sempre no mesmo dia; não há um intervalo fixo, então não é fuso.
- Decisão: marcar. Na cópia processada é criada `post_antes_cadastro`. Regra: nas variáveis do primeiro dia, a data de post é usada só no nível do dia, não da hora. Os brutos não mudam.
- Motivo: o dia está certo, e só a hora é imprecisa; remover apagaria posts do primeiro dia, o momento mais importante para o churn.
- Alternativas consideradas: corrigir o horário (inventaria um valor); remover os 692 (perderia posts reais).
- Efeito na contagem: 119.187 posts → 119.187; 1 coluna nova (692 marcados).
- Impacto: variáveis de primeiro dia e de primeiras semanas (objetivos 3 e 4).

## D-045: feed_posts.csv · texto normalizado para contagem
- Data: 2026-11-03 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: consistência · Problema: Q-fp-03 (saidas/qualidade/feed_posts.md)
- Contexto: 31.620 textos distintos viram 11.637 depois de normalizar; 51.146 posts (42,9%) diferem da grafia mais comum só por emoji, acento ou espaço.
- Decisão: marcar. Na cópia processada é criada `texto_norm`, só para contar e agrupar; a IA lê o texto original, com emoji. Mesma regra das D-007 e D-042. Os brutos não mudam.
- Motivo: agrupar sem perder o texto original nem o tom dado pelos emoji.
- Alternativas consideradas: sobrescrever pela grafia mais comum (perde o original).
- Efeito na contagem: 119.187 posts → 119.187; 1 coluna nova.
- Impacto: contagens por texto e extração com IA (objetivo 5).
## D-046: pesquisa_saida.csv · motivo revisado pelo comentário
- Data: 2026-11-03 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: consistência · validade · Problema: Q-ps-01 (saidas/qualidade/pesquisa_saida.md)
- Contexto: o motivo marcado muitas vezes contradiz o comentário. Dos 264 `preco`, 76 escrevem que cumpriram o objetivo e 22 falam de problema técnico; dos 223 `outro`, 109 falam de objetivo cumprido. Cerca de 194 respostas descrevem "objetivo cumprido", motivo que não existe na lista.
- Decisão: marcar. Na cópia processada, o motivo original fica, e é criado `motivo_revisado`, que inclui a categoria nova `objetivo_cumprido` e é preenchido pelo comentário quando ele existe: agora com regras de palavras-chave; no objetivo 5, com a IA, conferida contra uma amostra rotulada à mão. Sem comentário, vale o motivo marcado. Os brutos não mudam.
- Motivo: o texto da pessoa é mais rico e mais fiel que a opção clicada, e a razão mais citada nos comentários não estava disponível na lista.
- Alternativas consideradas: sobrescrever o motivo (perderia o original); remover as respostas incoerentes (perderia as mais informativas).
- Efeito na contagem: 643 respostas → 643; 1 coluna nova.
- Impacto: por que as pessoas saem (objetivo 2) e qual oferta faz sentido (objetivo 6).

## D-047: pesquisa_saida.csv · motivos não são generalizados para a base
- Data: 2026-11-03 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: validade (uso do dado) · Problema: Q-ps-02 (saidas/qualidade/pesquisa_saida.md)
- Contexto: só quem cancela pelo site vê a pesquisa (100% cartão ou Pix); quem paga pela loja (cerca de 70% da base) nunca responde; entre os cancelamentos pelo site, responderam de 49% a 57% por mês.
- Decisão: regra de uso. Os motivos descrevem só quem cancela pelo site e responde, e nunca são extrapolados como "motivo de saída da base". Todo número vem com o tamanho do grupo e a ressalva. Para quem paga pela loja, o motivo é inferido de uso, chamados e posts.
- Motivo: generalizar seria viés de seleção, como o enunciado alerta.
- Alternativas consideradas: nenhuma correção é possível para quem não respondeu.
- Efeito na contagem: 0 linhas; regra registrada.
- Impacto: objetivos 2 e 6.

## D-048: pesquisa_saida.csv · última resposta de quem respondeu duas vezes
- Data: 2026-11-03 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: unicidade · Problema: Q-ps-03 (saidas/qualidade/pesquisa_saida.md)
- Contexto: 2 contas responderam duas vezes, em datas diferentes (643 respostas de 641 pessoas).
- Decisão: marcar. Na cópia processada é criada `ultima_resposta` (sim ou não). Contagens "por pessoa" usam só a última; contagens "por resposta" usam todas. Os brutos não mudam.
- Motivo: as duas respostas são reais, e nenhuma se perde.
- Alternativas consideradas: manter só a mais recente (perderia a primeira).
- Efeito na contagem: 643 respostas → 643; 641 pessoas; 1 coluna nova.
- Impacto: contagens de motivo por pessoa.

## D-049: pesquisa_saida.csv · comentário normalizado para contagem
- Data: 2026-11-03 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: consistência · Problema: Q-ps-04 (saidas/qualidade/pesquisa_saida.md)
- Contexto: 142 comentários distintos viram 107 depois de normalizar; 52 (8,1%) diferem só por acento ou letra trocada.
- Decisão: marcar. Na cópia processada é criada `texto_norm`, só para contar; a IA lê o original. Mesma regra das D-007, D-042 e D-045. Os brutos não mudam.
- Motivo: agrupar sem perder o texto original.
- Alternativas consideradas: sobrescrever pela grafia mais comum.
- Efeito na contagem: 643 respostas → 643; 1 coluna nova.
- Impacto: contagens por comentário (objetivo 5).
## D-050: dados/processados fora do repositório
- Data: 2026-11-03 · Responsável: Pedro Filardi · Status: substituída por D-066 (a base tratada passa a ir para o repositório)
- Dimensão: — (organização do projeto)
- Contexto: a cópia limpa tem cerca de 50 MB (o maior arquivo, atividades, tem 22 MB) e é recriada por `src/limpeza.py` e `src/base_integrada.py`. Os dados são fictícios, então não há questão de privacidade.
- Decisão: `dados/processados/` entra no `.gitignore`, como os brutos (D-001). Cada integrante recria a cópia rodando os scripts. As conferências agregadas (`saidas/limpeza_conferencia.md`, `saidas/base_integrada.md`) vão para o repositório.
- Motivo: cada nova rodada da limpeza acrescentaria cerca de 50 MB ao histórico do repositório; os scripts garantem que todos chegam à mesma cópia.
- Alternativas consideradas: versionar a cópia limpa (mais simples para quem não roda Python, mas o repositório cresce a cada rodada).
- Efeito na contagem: 0 linhas; só muda o que vai para o GitHub.
- Impacto: colegas precisam rodar os dois scripts depois de configurar a máquina.

## D-051: correção da D-027 · são 1.881 retentativas reais
- Data: 2026-11-03 · Responsável: Pedro Filardi · Status: aceita · Substitui: D-027
- Dimensão: validade · Problema: Q-pag-04 (saidas/qualidade/pagamentos.md)
- Contexto: a D-027 registrou que só 54 cobranças eram tentativas depois de uma recusa, contando as linhas com `tentativa = 2` que vinham logo após uma recusa. Ao aplicar a limpeza, apareceu o erro: das 3.250 recusas, 1.881 são seguidas de uma cobrança aprovada (mediana de 4 dias; 90% em até 12 dias; nenhuma entre 25 e 35 dias, ou seja, não é a mensalidade seguinte), e a maioria delas vem marcada `tentativa = 1`. A coluna `tentativa` erra para os dois lados.
- Decisão: a mesma da D-027 (criar `retentativa_real` pelo comportamento e não usar `tentativa`), com a regra: cobrança aprovada imediatamente depois de uma recusa da mesma conta.
- Motivo: registrar o número certo sem apagar a decisão anterior.
- Alternativas consideradas: manter a D-027 (deixaria um número falso no registro).
- Efeito na contagem: 163.607 linhas → 163.607; 1.881 marcadas como retentativa real (e não 54).
- Impacto: churn involuntário (objetivos 2 e 6): 58% das recusas são recuperadas pela nova tentativa.
## D-052: quem já desligou a renovação vai para uma regra à parte, fora do modelo
- Data: 2026-11-03 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: — (desenho do modelo, objetivos 4 e 6)
- Contexto: no gabarito de 31/05/2026, 99,3% dos mensais que já tinham desligado a renovação (ou cancelado pelo site) saíram nos 60 dias seguintes; entre os anuais nessa situação, 20,8%, porque muitos só renovam depois da janela. Esse grupo é cerca de 15% da base (2.137 em 31/05; 2.250 em 30/09). Ver saidas/dimensoes_leitura.md.
- Decisão: assinantes com `saida_anunciada` no corte saem do treino e da pontuação do modelo de churn e recebem uma **regra à parte**: a ação é tentar reverter a decisão antes do fim do período pago (para quem paga pela loja, no intervalo entre os dois avisos da loja). O modelo prevê só quem ainda não anunciou a saída.
- Motivo: para esse grupo, a resposta já é quase certa; incluí-lo faria o modelo "acertar o óbvio" e esconderia quem ainda pode ser convencido.
- Alternativas consideradas: manter no modelo com `saida_anunciada` como variável (inflaria a métrica e desperdiçaria a capacidade de contato com quem já decidiu).
- Efeito na contagem: em 30/09/2026, 14.753 assinantes ativos → 12.503 no modelo + 2.250 na regra à parte.
- Impacto: objetivos 4 (quem entra no modelo), 6 (regra de contato) e 7 (retorno da ação).
- Confirmação: confirmada pelo grupo em 2026-11-07. Os detalhes do modelo de churn serão trabalhados na etapa do modelo (objetivo 4).
## D-053: gabarito do modelo passa a ser "vai desligar a renovação nos próximos 60 dias"
- Data: 2026-11-03 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: — (desenho do modelo, objetivo 4)
- Contexto: com o gabarito "a assinatura terminou nos 60 dias", quase nenhum anual aparece (1,2% em 31/05; 1,6% em 31/07), porque o anual só sai na renovação. Mas 11,5% (31/05) e 10,3% (31/07) dos anuais **desligam a renovação** nesse período, meses antes de sair. Antes de desligar, os treinos caem nas 4 semanas anteriores (de cerca de 2,4 para 1,0 por semana), o que dá uma janela para agir. Ver saidas/motivos_leitura.md.
- Decisão: o modelo de churn prevê, para cada assinante pagante **ainda sem saída anunciada** no corte (D-052), se ele vai **desligar a renovação automática ou cancelar pelo site** nos 60 dias seguintes (evento `renovacao_automatica_desligada` ou `cancelamento_web` na fase paga). O treino usa cortes históricos (31/05 principal, 31/07 conferência). A saída efetiva continua sendo medida para o retorno em reais (objetivo 7).
- Motivo: avisar antes da decisão, quando ainda dá para convencer, e incluir os anuais longe da renovação.
- Alternativas consideradas: manter "a assinatura terminou nos 60 dias" (ignora os anuais e avisa tarde).
- Efeito na contagem: no corte de 31/05, 11.965 assinantes sem saída anunciada, dos quais 14,8% desligaram em 60 dias (contra 8,5% que saíram).
- Impacto: objetivo 4 (o que o modelo prevê), objetivo 6 (quando e quem contatar) e objetivo 7 (o retorno considera quem desligaria e foi revertido).
- Confirmação: confirmada pelo grupo em 2026-11-07. Os detalhes do modelo de churn serão trabalhados na etapa do modelo (objetivo 4).
## D-054: segmentação da base com K-means · cenário escolhido (5 variáveis de comportamento, sem o plano, 5 grupos)
- Data: 2026-11-07 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: — (segmentação, objetivo 3)
- Contexto: o objetivo 3 pede conhecer os assinantes em grupos que qualquer área entenda, formados sem usar quem saiu. Escolhemos as variáveis por variedade, qualidade do dado e não repetição, nunca pelo quanto separam a saída, para ter uma visão geral da base e não faixas de risco. Seis candidatas: plano, tempo de casa, treinos por semana (3 meses), minutos por treino (nova), % de treinos ao ar livre e seguidores. Ficaram fora do cálculo: idade, sexo e relógio (não diferenciam ninguém e são sensíveis), objetivo e nível (30% sem objetivo; não melhoraram a separação) e os sinais de saída (vão para o modelo). A base foi normalizada (teto no percentil 99, log no tempo de casa, mediana nos faltantes, StandardScaler).
- Processo: rodamos o K-means na base ativa de 30/09/2026 (14.753) em todas as 42 combinações de 3 a 6 variáveis, com 3 a 7 grupos (210 rodadas). Medimos a silhueta, o tamanho do menor grupo (mínimo de 5%) e a estabilidade (ARI de no mínimo 0,80 contra outra semente e contra um modelo treinado em metade da base). Levamos 4 cenários ao grupo: A (plano, minutos por treino, % ao ar livre; 5 grupos; silhueta 0,67), B (A + treinos por semana; 6 grupos; 0,44), C (tempo de casa, treinos por semana, minutos por treino, % ao ar livre e seguidores, sem o plano; 5 grupos; 0,24) e D (as 6; 6 grupos; 0,24). Ver saidas/clusters_cenarios.md e saidas/clusters_cenarios.csv.
- Decisão: usar o cenário C, que passa a se chamar **cenário escolhido**. Os 5 grupos são: Novatos (20%), Treino em casa (30%), Rua no ritmo leve (28%), Intensos (16%) e Longões (6%). Cada assinante ganha o seu grupo em `dados/processados/clusters_2026-09-30.parquet` (só user_id, grupo e nome_grupo), pelo código `src/clusters.py`. Os grupos são nomeados pelo perfil, não pelo número.
- Motivo: os grupos nascem só do comportamento e cada um cabe numa frase. É o único cenário que isola os novatos. Plano e objetivo ficaram fora do cálculo e mesmo assim mudam de forma coerente entre os grupos. É estável (ARI 0,95 a 0,99).
- Alternativas consideradas: A, descartado (4 dos 5 grupos são só "plano × lugar de treino"); B, alternativa (mostra os anuais pouco ativos e os intensos, mas não os novatos, e 4 grupos repetem o plano); D, descartado (o plano volta a dominar, os intensos somem e não aparece nenhum grupo novo). Silhueta baixa (0,24) aceita: ela cai naturalmente com mais variáveis, e o plano, por ser 0 ou 1, infla a silhueta dos cenários que o usam.
- Descrição com a saída: o guia da entrega de 15/11 pede personas com os fatores que levam à saída e uma prioridade ("agir já × monitorar"). Por isso, depois de formados, os grupos são descritos também pela saída histórica: a régua de 30/09 é aplicada às mesmas 5 variáveis montadas em 31/05/2026, com o gabarito da D-053 e sem quem já tinha anunciado a saída (D-052). Isso substitui a sugestão anterior do painel de não mostrar a saída nesta etapa. A saída não entra na formação dos grupos.
- Efeito na contagem: 14.753 assinantes → 5 grupos (Novatos 3.002 · Treino em casa 4.392 · Rua no ritmo leve 4.165 · Intensos 2.359 · Longões 835). Saída em 60 dias no corte de 31/05 (base de 14,8%): Novatos 19,0%, Intensos 17,9%, Longões 15,5%, Rua no ritmo leve 13,6%, Treino em casa 10,5%.
- Em aberto: juntar Intensos e Longões numa persona só ("O atleta") para ficar em 3 a 4 personas.
- Impacto: objetivo 3 (segmentos e personas, entrega de 15/11); objetivos 6 e 8 (mensagem e oferta por segmento).
## D-055: quatro personas a partir dos cinco grupos (Intensos + Longões = "O atleta")
- Data: 2026-11-07 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: — (personas, objetivo 3)
- Contexto: a entrega de 15/11 pede 3 a 4 personas com os fatores que levam à saída e uma prioridade. A segmentação escolhida (D-054) tem 5 grupos. Intensos (3,9 treinos por semana) e Longões (84 minutos por treino) são os mais avançados e os mais focados em prova, saem parecido (17,9% e 15,5% no corte de 31/05) e pedem a mesma mensagem (próxima meta). Os Longões têm só 5,7% da base.
- Decisão: 4 personas — O novato que ainda está chegando (Novatos), O atleta (Intensos + Longões), O corredor de rua no ritmo leve (Rua no ritmo leve) e Quem treina em casa (Treino em casa) —, com prioridade preliminar "agir já" para o novato e o atleta, "monitorar com gatilho" para o corredor de rua e "proteger" para quem treina em casa. Os 5 grupos continuam separados na base; a junção é só na persona, e o cartão do atleta mostra os números de cada grupo. Cartões em docs/personas.md; números em src/personas.py e saidas/personas.json.
- Motivo: fica dentro de 3 a 4 personas, cada persona pede uma ação diferente, e nenhuma fica abaixo de 20% da base.
- Alternativas consideradas: manter 5 personas (passa do pedido e uma teria 5,7% da base); juntar Treino em casa e Rua no ritmo leve (perderia a diferença de lugar de treino, de saída e de gatilho).
- Efeito na contagem: 14.753 assinantes → 4 personas (3.002 / 3.194 / 4.165 / 4.392). Gatilhos de hoje (30/09, sem saída anunciada): 182 + 308 + 365 + 194 = 1.049 pessoas, dentro do teto de 1.500 WhatsApps por mês; os 2.250 com saída anunciada seguem a D-052.
- Impacto: objetivo 3 (entrega de 15/11) e objetivos 6 a 8 (mensagem, oferta e canal por persona).
## D-056: efeito da campanha de 10/08 · mensal responde, anual pode piorar
- Data: 2026-12-01 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: — (efeito das mensagens, objetivo 6)
- Contexto: a campanha sorteou os 14.120 pagantes de 10/08 em desafio, cupom, conteúdo e controle (D-036, D-038). Medimos de 10/08 a 30/09, com todos os sorteados (intenção de tratar). A medida principal é "anunciou a saída": desligou a renovação ou cancelou pelo site, sem religar até 30/09, entre quem ainda não tinha anunciado (mesma lógica da D-053). A medida secundária é "saiu" (assinatura expirada). A persona de cada sorteado vem da régua da D-054 aplicada ao que se sabia em 31/07, antes do envio. Os grupos são equilibrados: 40% a 41% de mensais e 17% com saída já anunciada em cada um.
- Decisão: usar estes efeitos (grupo menos controle, IC de 95%) como o efeito de cada mensagem na regra de contato e no retorno em reais.
  - Total, anunciou: desafio −2,9 pp [−4,4; −1,4]; cupom −1,2 pp; conteúdo −0,3 pp (controle 10,6%).
  - Mensal, anunciou: desafio −5,9 pp; cupom −7,5 pp; conteúdo −3,9 pp (controle 13,4%).
  - Anual, anunciou: desafio −0,2 pp; cupom +4,4 pp [+2,3; +6,5]; conteúdo +2,8 pp [+0,8; +4,8] (controle 8,1%).
  - Os efeitos por persona e plano são indicativos (230 a 500 pessoas por célula no controle); detalhe em saidas/campanha_ago26.md.
- Motivo: é o único experimento sorteado da base, e só ele mede causa. O efeito positivo no anual indica clientes do tipo "não perturbe": o lembrete leva o anual parado a desligar a renovação.
- Alternativas consideradas: medir por abertura ou clique (não mede retenção, D-038); medir só "saiu" (ignora o anual, que só sai na renovação); usar a persona de 30/09 (poderia ter sido mudada pela própria campanha).
- Efeito na contagem: 14.120 sorteados, 11.761 sem saída anunciada antes do envio; 342 sem persona em 31/07. Sem os 48 que estavam em teste no envio (D-036), os efeitos ficam iguais até a primeira casa decimal.
- Impacto: objetivo 6 (no mensal, desafio ou cupom; no anual, não mandar cupom nem conteúdo em massa, e desafio só no novato) e objetivo 7 (o retorno usa estes efeitos, nunca 100%).
## D-057: variáveis dos mapas de calor · regras de cor e o sinal "sem mapa"
- Data: 2026-12-01 · Responsável: Pedro Filardi · Status: substituída em parte por D-058 (as regras de cor valem; a conclusão de que a forma da rota não paga o esforço estava errada)
- Dimensão: — (variáveis do modelo, objetivos 4 e 5)
- Contexto: os mapas de calor (12.426 em 31/07 e 13.047 em 30/09, 192 × 192 px, corridas ao ar livre dos últimos 90 dias) nunca tinham sido usados. A aula 5 de tecnologia propõe tirar variáveis por regra de cor, conferindo os mapas a olho.
- Decisão: criar, por regra de cor (src/features_mapas.py), 7 variáveis por mapa: volume de rota, % no parque, % na orla, % em avenida, alcance, concentração e intensidade. A conferência a olho levou a três ajustes na regra do slide:
  1. incluir o amarelo forte do trecho mais repetido (r > 240, g ≥ 200, b < 160);
  2. excluir o contorno fixo dos lagos, cor (214, 150, 120);
  3. contar a faixa de areia, cor (240, 228, 196), como orla.
  Só o mapa de 31/07 entra no modelo. A variável que segue para o modelo é `sem_mapa` (não tem mapa em 31/07). As variáveis de forma e os 4 tipos de rota (K-means com k = 4: rua e avenidas, pouca rota, voltas no parque, beira-rio) ficam para descrever as personas e orientar o tom da mensagem.
- Motivo: na base de 31/07 sem saída anunciada (11.688; rótulo da D-053, 10,8%), as variáveis de forma quase não separam quem sai (AUC de 0,500 a 0,521; tipos de rota com saída de 9,3% a 10,7%). Já "não tem mapa" separa: 20,6% contra 9,9% (anual 21,7% contra 8,5%). Ela é parecida com o sinal de treino (65% dos sem mapa não treinaram em 4 semanas), mas ainda acrescenta (AUC de 0,626 para 0,639 numa logística com uso e plano).
- Alternativas consideradas: a regra do slide sem ajustes (perdia mil mapas cuja rota era só amarela e contava o contorno dos lagos como corrida); embeddings de imagem (CLIP), não feitos por exigirem baixar um modelo de imagem; levar todas as 7 variáveis ao modelo (só acrescentariam ruído).
- Efeito na contagem: 25.473 mapas → dados/processados/features_mapas.parquet (uma linha por user_id e data); mapas de 31/07 com rota: de 11.360 para 12.420 depois dos ajustes; 10.667 da base do modelo têm mapa e 1.021 não têm.
- Impacto: objetivo 4 (`sem_mapa` entra no modelo de churn) e objetivo 5 (valor das imagens: a forma da rota não paga o esforço; a presença do mapa, sim). Relatório em saidas/features_mapas.md.

## D-058: grupos de mapa e as medidas de forma vão para o modelo
- Data: 2026-12-02 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: — (variáveis do modelo, objetivos 4 e 5)
- Contexto: a D-057 concluiu, olhando cada medida sozinha (AUC de 0,50 a 0,52), que a forma da rota não dizia quem sai. O grupo questionou, e a análise foi aprofundada: medidas combinadas, cruzamento com persona e plano, e agrupamento só pela forma.
- Decisão: (1) somar duas medidas por mapa em src/features_mapas.py: `n_trechos` (pedaços de rota separados) e `cobertura` (fração da grade 16 × 16 que a rota toca); (2) criar 5 grupos de mapa por K-means (k = 5, sobre 8 medidas de forma padronizadas, sem a posição da rota), com nome pelo perfil: Explorador, Rua curta, Parque, Orla e Avenida, mais o grupo Sem mapa; (3) levar ao modelo de churn `sem_mapa`, as 9 medidas e o grupo de mapa.
- Motivo: na base de 31/07 sem saída anunciada (11.688; rótulo da D-053, 10,8%):
  1. o LightGBM com uso e contrato vai de AUC 0,671 para 0,684 com o mapa (+0,014; IC 95% de +0,009 a +0,018; positivo em 18 de 20 rodadas pareadas);
  2. dentro da persona, o grupo muda a saída: corredor de rua no Parque 7,0% contra 14,5% em Rua curta; atleta Explorador 9,2% contra 14,4% em Rua curta;
  3. o parque tem efeito em U: 6,1% de saída com 70% a 90% da rota no parque e 12,2% acima de 90%, o que uma medida isolada não capta;
  4. os grupos são estáveis (ARI 1,00 com outro sorteio inicial), embora se toquem nas bordas (silhueta 0,24).
- Alternativas consideradas: os 6 grupos escolhidos a olho (instáveis, ARI 0,56 com k = 6); agrupar pela posição da rota numa grade 16 × 16 (juntava mapas pelo lugar, não pela forma); k = 4 (junta Orla e Avenida, que saem diferente); só `sem_mapa` (perde o ganho acima).
- Efeito na contagem: 25.473 mapas reprocessados; base do modelo 11.688 = Explorador 4.029 + Rua curta 2.729 + Parque 2.426 + Orla 804 + Avenida 676 + Sem mapa 1.024 (três mapas sem nenhum pixel de rota passaram para Sem mapa). Grupos em dados/processados/grupo_rota_2026-07-31.parquet.
- Impacto: objetivo 4 (mais variáveis no modelo de churn), objetivo 5 (valor das imagens: pequeno, consistente e sem custo) e mensagem (o grupo dá o tom; Rua curta é alerta para atleta e corredor de rua). Relatório em saidas/features_mapas.md.

## D-059: modelo de churn · XGBoost, testado no tempo e no grupo controle
- Data: 2026-12-09 · Responsável: Pedro Filardi · Status: refinada por D-060 (o teste, a regra "não acordar" e a nota "sem contato" valem; o treino passa a usar 5 fotos, sem variáveis de momento e sem o mapa)
- Dimensão: — (objetivo 4, previsão de churn)
- Contexto: faltava o modelo que dá a cada assinante uma nota de risco de desligar a renovação ou cancelar pelo site em 60 dias (rótulo da D-053; quem já anunciou a saída fica fora, D-052). O grupo aprovou as três escolhas: treinar em 31/05 e testar em 31/07; comparar regressão logística, Random Forest e XGBoost; escolher pela captura nos 10% de maior risco, com o AUC ao lado (src/modelo_churn.py).
- Decisão:
  1. O vencedor é o XGBoost (300 árvores rasas, profundidade 4, taxa 0,05). Idade e sexo não entram (LGPD).
  2. A avaliação oficial é no grupo controle da campanha de 10/08 (2.949 assinantes de 31/07, 334 desligamentos), que não recebeu mensagem.
  3. O modelo final é treinado em 31/07 com as medidas do mapa (D-058) e a marca "recebeu mensagem". A nota de 30/09 é dada como se ninguém tivesse recebido, ou seja, o risco sem contato.
  4. Quem está sem treinar há mais de 30 dias é "não acordar" na régua de contato (ver Motivo 3).
- Motivo:
  1. No controle, o XGBoost tem AUC 0,668 e PR-AUC 0,214. Nos 10% de maior risco (295 pessoas), 66 desligaram: precisão de 22,4%, recall de 19,8%, lift de 1,98 contra 11,3% da base. Isso bate a Random Forest (62; AUC 0,654), a logística (59; AUC 0,644) e o "chute" por dias sem treinar (28; AUC 0,504).
  2. O modelo perde força de uma janela para a outra: AUC de 0,85 no treino e 0,67 no teste. A janela de 01/06 a 30/07 teve um choque que não se repetiu: saída de 17,5% entre os afetados pelo reajuste (8,8% depois) e de 17,9% no Android (11,0% depois). Validado dentro de 31/07, o AUC sobe para 0,68.
  3. A campanha acordou quem estava parado. Entre os sem treinar há mais de 30 dias, a saída foi de 7,7% no controle (222) e de 30,4% em quem recebeu mensagem (655): +22,7 pp (IC 95% de cerca de ±5 pp). Entre os ativos (até 7 dias), a mensagem reduziu a saída de 11,1% para 7,9%. Por isso, no teste com todos, o "chute" por inatividade parecia bom (AUC 0,611): ele pegava quem a mensagem fez sair.
  4. Marcar quem recebeu mensagem e pontuar como "sem contato" deu AUC de 0,664 no controle (validação cruzada em 31/07), contra 0,629 sem a marca e 0,658 treinando só no controle. O mapa acrescenta +0,008 de AUC (positivo em 7 de 10 rodadas).
- Alternativas consideradas: sorteio 70/30 numa data só, como na aula (não testa no futuro); avaliar no teste inteiro (a campanha distorce: o chute parece melhor que os modelos); escolher pela AUC só (não mede o topo da lista, onde o CRM age); Random Forest (perde para o XGBoost em todas as métricas no controle).
- Efeito na contagem: treino 11.965 (31/05, 14,8% de saída); teste 11.688 (31/07, 10,8%), dos quais 2.949 no controle (11,3%). Nota para 12.503 assinantes de 30/09 em dados/processados/score_2026-09-30.parquet. Os 10% de maior risco são 1.250 (nota de 0,219 ou mais; 71% mensal contra 49% da base), dos quais 155 estão sem treinar há mais de 30 dias e saem da lista de contato.
- Impacto: objetivo 4 (modelo e nota prontos); objetivo 7 (régua de contato: o corte e o "não acordar" vêm daqui); Board Deck (Slide 4, ponto de corte; Slide 6, risco de acordar quem está parado e de o modelo envelhecer). Relatório em saidas/modelo_churn.md.

## D-060: refino do modelo de churn · mais fotos de treino e sem variáveis de momento
- Data: 2026-12-09 · Responsável: Pedro Filardi · Status: aceita
- Dimensão: — (objetivo 4, previsão de churn)
- Contexto: o modelo da D-059 envelhecia (AUC de 0,85 no treino e 0,67 no teste) porque aprendia com uma foto só (31/05), cuja janela teve o choque do reajuste. O grupo pediu para testar três refinos no mesmo teste limpo (31/07, grupo controle, 2.949 assinantes e 334 saídas).
- Decisão:
  1. Treinar em 5 fotos da base, a cada 15 dias, de 31/03 a 31/05/2026 (60.448 linhas, 14.381 assinantes). Antes de 31/03 não dá: os treinos detalhados começam em 01/01/2026 e as variáveis olham 90 dias para trás. As fotos extras saem de src/dimensoes.py (função montar).
  2. Tirar as variáveis de momento: `afetado_reajuste`, que explicou o choque de jun e jul e não se repetiu, e `versao_app`, que muda com cada versão.
  3. Manter um modelo só, sem separar mensal e anual.
  4. Regra de empate: diferença no top 10% dentro do ruído (o IC 95% por reamostragem inclui zero) é empate, e desempata o PR-AUC. Os três modelos empataram no top 10% (logística 66, Random Forest 70, XGBoost 67), e o XGBoost segue escolhido pelo maior PR-AUC.
  5. O modelo final é treinado nas 5 fotos mais 31/07, com a marca "recebeu mensagem" e sem o mapa. O mapa só existe a partir de 31/07 e acrescentava +0,008, menos que o ganho de ter mais história.
- Motivo, medido no mesmo teste limpo:

  | Versão | AUC | PR-AUC | Saídas nos 10% de maior risco (295) |
  |---|---|---|---|
  | D-059 (só 31/05) | 0,668 | 0,214 | 66 |
  | 5 fotos | 0,682 | 0,228 | 64 |
  | **5 fotos, sem variáveis de momento (escolhida)** | **0,693** | **0,237** | **67** |
  | 5 fotos, sem momento, um modelo por plano | 0,682 | 0,218 | 70 |
  | Árvores mais rasas | 0,689 | 0,227 | 66 |

  O ganho de AUC da versão escolhida é de +0,026 (IC 95% de +0,009 a +0,043, melhor em 99,9% das reamostragens): é o único refino cujo intervalo não inclui zero. O modelo por plano pegou 3 a mais no topo, mas isso está dentro do ruído (cerca de ±10) e o AUC caiu. A distância entre treino e teste caiu de 0,85 × 0,67 para 0,78 × 0,69: o modelo decora menos o passado.
- Alternativas consideradas: fotos antes de 31/03 (variáveis de 90 dias incompletas); modelo por plano (ganho no topo dentro do ruído, AUC menor); ajuste de árvores (ganho menor que o de tirar as variáveis de momento); manter o mapa no modelo final (só existe em 31/07; ganho de +0,008, positivo em 7 de 10 rodadas).
- Efeito na contagem: 4 fotos novas em dados/processados (base_corte_2026-03-31, -04-15, -04-30 e -05-15). Nota nova para os 12.503 assinantes de 30/09: os 10% de maior risco são 1.250 (nota de 0,291 ou mais; 78% mensal), dos quais 125 estão parados há mais de 30 dias e saem da lista de contato. Os 1.500 primeiros sem os parados têm nota de 0,267 ou mais (83% mensal).
- Impacto: objetivo 4 (modelo mais estável no tempo); D-058 (o grupo de mapa segue para descrever e para o tom da mensagem, mas sai do modelo); Board Deck (Slide 6: retreinar com fotos frequentes é a defesa contra o envelhecimento).

## D-061: régua de contato e ROI · desafio para os ativos, sem cupom, sem acordar os parados
- Data: 2026-12-09 · Responsável: Pedro Filardi · Status: proposta (a conciliar com D-064 e D-065 na revisão do PR)
- Participantes: proposta de Pedro Filardi, preparada com o Claude; revisão: Henrique Barbosa (pendente)
- Dimensão: — (objetivos 6 e 7, decisão e retorno)
- Contexto: o modelo (D-060) diz quem tem mais risco. O sorteio de 10/08 (D-056) diz quem a mensagem segura. A régua junta os dois com os custos e os tetos da seção 03 do enunciado. Complementa a régua do Henrique (D-064 e D-065, de 01/12), que chega às mesmas conclusões principais (desafio sem cupom; WhatsApp e CS só com teste). O que esta decisão acrescenta: não acordar quem está parado há mais de 30 dias e o valor do anual por um ano de renovação. As duas precisam virar uma só no Slide 5, e a escolha entre elas fica para a revisão do PR.
- Decisão:
  1. Segmentos: plano × atividade (parado há mais de 30 dias) × faixa de risco. As faixas são os 10% do topo, os 20% seguintes e os 70% restantes. Mensal de risco médio e alto ficam juntos, porque o efeito é parecido e o controle de cada um é pequeno.
  2. Desafio por push e e-mail para todos os ativos: mensal de risco médio ou alto, mensal de risco baixo e anual.
  3. Não acordar os parados há mais de 30 dias (741 em 30/09).
  4. Sem cupom.
  5. WhatsApp para os 1.500 mensais de maior nota, com 300 sorteados como controle.
  6. CS só em piloto de 100 atendimentos, também com controle.
- Valor de quem fica (premissa):
  - mensal: (mensalidade líquida − R$ 4,20) × 3 meses;
  - anual: anuidade líquida − 12 × R$ 4,20.
  - Cenário base: efeito medido. Cenário pessimista: limite do IC 95% mais perto de zero.
- Motivo:
  - O desafio reduziu a saída no mensal de maior risco (−9,4 pontos, ±4,2) e no anual (−2,8, ±1,9).
  - O cupom aumentou a saída no anual (+1,6). No mensal, segurou só 49 pessoas a mais que o desafio, a um custo de R$ 86.870 em desconto.
  - Nos parados, qualquer mensagem aumentou a saída em cerca de 23 pontos.
  - Resultado por onda: R$ 718 de custo, 192 a 488 assinantes a mais e lucro de R$ 23.491 a R$ 64.311.
  - Repetir agosto (cupom para todos) custaria R$ 343 mil de desconto, mais de 8 vezes o orçamento.
- Alternativas consideradas:
  - Cupom no mensal de maior risco: o desconto vai a quem ficaria de qualquer jeito.
  - Conteúdo: efeito menor que o do desafio em todos os segmentos.
  - Deixar o mensal de risco baixo sem contato: o custo é de R$ 0,01 e o efeito estimado é negativo, então no pior caso não perde.
  - CS para o topo: precisaria de 19 pontos de efeito para se pagar.
- Efeito na contagem: lista em dados/processados/regua_2026-09-30.parquet (user_id, segmento, acao) para os 12.503 assinantes de 30/09.
- Impacto: Slide 5 (régua e ROI), Slide 4 (onde agir) e Slide 6 (o efeito medido numa campanha só; WhatsApp e CS precisam de teste). O custo de IA generativa da mensagem ainda será somado.

> As decisões D-062 a D-065 foram registradas pelo Henrique Barbosa em 01/12/2026 como D-057 a D-060, no ramo `regra-contato-retorno`. Ganharam números novos ao entrar na versão principal, porque esses números já tinham sido usados para outras decisões.

## D-062: Alvo churn_60d (saída da assinatura) a partir de eventos_assinatura.csv
- Data: 2026-11-24 · Responsável: grupo · Status: proposta (a conciliar com D-052 e D-053, que definem o alvo do modelo como "desligar a renovação")
- Contexto: o alvo do modelo é a saída nos 60 dias seguintes ao corte. O `assinaturas.csv` é um retrato de 01/10/2026 e não serve para reconstruir o passado (AGENTS.md). Os dados acabam em 30/09/2026, então o alvo de 01/10 a 29/11 ainda não existe e o modelo precisa treinar em cortes anteriores.
- Decisão:
  - **Assinante ativo** em uma data é quem tem, até o fim do dia, `assinatura_iniciada` ou `renovacao` como último evento entre início, renovação e fim (`assinatura_expirada`, `chargeback`, `reembolso`). Horários convertidos para Brasília.
  - **Avisos de renovação** (`renovacao_automatica_desligada` e `renovacao_automatica_religada`), `cancelamento_web` e `trial_*` não definem se a assinatura está viva. Os avisos das lojas chegam fora de ordem (há "desligada" depois da expiração) e, no teste, vêm sem plano. O desligamento vira só um indicador, `renovacao_desligada`.
  - **churn_60d = 1** se a assinatura termina (`assinatura_expirada`, `chargeback` ou `reembolso`) nos 60 dias após o corte.
  - **Cortes de treino:** 31/03, 31/05 e 31/07/2026. O de 31/07 é o último cujos 60 dias fecham antes de 30/09 (até 29/09), e coincide com a data da primeira pasta de heatmaps. O corte de 30/09/2026 é só pontuado.
- Alternativas consideradas: usar `status_atual` e `data_fim` de `assinaturas.csv`, descartado por ser retrato de 01/10 e vazar informação posterior ao corte. Contar só `assinatura_expirada` como perda, que é a métrica da empresa, foi descartado porque chargeback e reembolso (4 casos de jun a set/2026) também encerram a assinatura.
- Impacto: `src/alvo_churn.py` e `dados/processados/alvo_churn_*.parquet`. Conferência com o enunciado: 14.237 ativos em 31/03/2026 e 14.319 em 31/08/2026 (exatos) e 14.752 em 30/09/2026 (enunciado: 14.753). Perdas de jun a set/2026: 3.389, igual ao enunciado. Antes de 07/2025 a base fica subcontada (7.176 em 31/12/2024 contra 8.540), porque os eventos começam em 01/07/2024 e assinaturas anuais antigas não têm evento na janela. Não usar cortes anteriores a 07/2025 sem corrigir isso. A campanha de 10/08 cai dentro da janela do corte de 31/07, e quem recebeu mensagem tem churn diferente. Esse corte precisa tratar o grupo da campanha.

## D-063: ranking de risco de 30/09 com o alvo da D-053 (LightGBM, treino 28/02 a 31/05)
- Data: 2026-12-01 · Responsável: grupo · Status: proposta
- Dimensão: — (modelo, objetivos 4 e 6)
- Contexto: o CRM precisa de uma lista ordenada de quem contatar em 30/09, com teto de 1.500 WhatsApps por mês. Uma primeira versão do ranking usou o alvo `churn_60d` da D-062 (fim da assinatura) e incluía quem já anunciou a saída. Ela chegou a 59% de precisão nos 1.500 primeiros, mas isso era inflado: 785 dessas 1.500 posições eram quem já tinha desligado a renovação, o óbvio que a D-052 tira do modelo. A D-062 está marcada para conciliação com a D-052 e a D-053.
- Decisão:
  - O ranking usa o alvo da D-053 (desligar a renovação ou cancelar pelo site em 60 dias) e só pontua quem não anunciou a saída (D-052).
  - Os 2.250 que já anunciaram a saída aparecem no arquivo como `regra_a_parte`, sem risco calculado.
  - Modelo: LightGBM, o de melhor resultado em `saidas/metricas_churn.md`. Treino nos cortes de 28/02, 31/03, 30/04 e 31/05, os mesmos do cenário principal de `src/modelo_churn.py`. As janelas de 60 dias fecham antes da campanha de 10/08, então a campanha não contamina o alvo.
  - O arquivo traz só `user_id`, grupo, posição, risco, plano e canal. Sem e-mail nem data de nascimento (AGENTS.md).
  - A frase de precisão para a apresentação usa as métricas fora da amostra: 31,5% nos 1.500 primeiros contra 15,7% ao acaso (teste 31/05), e 23,1% contra 11,7% (conferência 31/07).
- Motivo: manter o ranking coerente com a D-052 e a D-053, para não "acertar o óbvio" e para que o teto de WhatsApp vá a quem ainda pode ser convencido.
- Alternativas consideradas: manter o alvo `churn_60d` da D-062. Foi descartado porque inflava a precisão e gastava o teto de contato com quem já decidiu sair. Treinar também no corte de 31/07 foi descartado porque a campanha de 10/08 cai na janela dele.
- Efeito na contagem: 14.753 assinantes ativos em 30/09 → 12.503 no modelo (1.500 em `modelo_top_1500` e 11.003 em `modelo`) + 2.250 em `regra_a_parte`. Desligamentos esperados pelo modelo nos 1.500 primeiros: cerca de 549.
- Limites: o ranking não foi validado contra o que aconteceu de 01/10 a 29/11, porque os dados terminam em 30/09. O ROC-AUC fica entre 0,62 e 0,68 e a precisão varia por corte.
- Impacto: `src/ranking_risco.py` e `saidas/ranking_risco_2026-09-30.csv`; objetivo 4 (lista ordenada por risco) e objetivo 6 (quem contatar dentro do teto do CRM).

## D-064: regra de contato por plano e faixa de risco, com a mensagem de maior ganho líquido
- Data: 2026-12-01 · Responsável: grupo · Status: substituída pela D-068 (histórico; scripts marcados na D-075)
- Dimensão: — (decisão, objetivo 6)
- Contexto: a campanha de 10/08 é o único sorteio da base. Medido como manda a D-038 (cada grupo contra o controle, todos os sorteados, eventos de 10/08 a 30/09), o efeito depende de quem recebe. Entre os mensais, as três mensagens reduzem o anúncio de saída (cupom −7,5 pp, desafio −5,9 pp, conteúdo −3,8 pp). Entre os anuais de risco baixo, conteúdo e cupom **aumentam** o anúncio de saída (+4,1 pp e +6,7 pp). Entre quem já tinha anunciado a saída em 31/07, nenhuma mensagem reduziu a saída. Ver `saidas/uplift_campanha.md`. Os efeitos por plano coincidem com os da D-056 (`saidas/campanha_ago26.md`); aqui a diferença é o recorte por faixa de risco do modelo, no lugar da persona.
- Decisão:
  - O efeito de cada mensagem é estimado por plano × faixa de risco (terços do risco de `src/ranking_risco.py`), na medida `anunciou_saida`, e cada pessoa recebe a mensagem de maior ganho líquido (D-065), ou nenhuma se todas forem negativas.
  - Canal: push + e-mail, os únicos medidos na campanha. WhatsApp e CS **não entram na regra** até um teste medir o efeito deles; o `saidas/retorno_acao.md` mostra quanto cada um precisa render a mais para empatar (cerca de 0,4 pp no WhatsApp e 17,2 pp no CS).
  - Quem já anunciou a saída (2.250, D-052) fica na regra à parte, sem mensagem de campanha e fora da conta de retorno, até haver um teste próprio.
  - Dois cenários: **central** (efeito estimado) e **prudente** (limite do intervalo de 95% menos favorável).
- Motivo: a mesma mensagem ajuda um perfil e prejudica outro; mandar tudo para todos perde dinheiro (o cupom para todos dá −R$ 24.945 no cenário central).
- Alternativas consideradas: mandar a mesma mensagem a todos (desafio para todos fica perto da regra no cenário central, mas perde para ela no prudente: R$ 9.004 contra R$ 14.068, e manda mensagem a quem ela prejudica); estimar o efeito por persona (as personas são de 30/09 e a campanha é de 10/08, falta reconstruir os grupos em 10/08).
- Efeito na contagem: 12.503 no modelo → 6.894 desafio, 2.189 conteúdo, 3.420 não contatar (todos os anuais de risco baixo); 2.250 na regra à parte. No cenário prudente, 3.918 contatados.
- Impacto: `src/uplift.py`, `src/regra_contato.py`, `saidas/uplift_campanha.*`, `saidas/regra_contato_2026-09-30.csv`; objetivo 8 (a mensagem a escrever é a escolhida para cada pessoa).

## D-065: premissas do retorno em reais da regra de contato
- Atualização: a conversão em saída e o valor do anual foram substituídos pela D-067 (12/12/2026). Os valores abaixo são os anteriores.
- Data: 2026-12-01 · Responsável: grupo · Status: substituída pela D-068 (histórico; scripts marcados na D-075)
- Dimensão: — (retorno, objetivo 7)
- Contexto: o objetivo 7 pede o ganho da regra contra não fazer nada, só com o efeito incremental, em receita líquida, e dentro do orçamento de CRM de R$ 40.000 por mês.
- Decisão:
  - **Valor de manter um assinante:** 3 meses de margem, ou seja, receita líquida (preço descontado da taxa da loja ou do meio de pagamento) menos R$ 4,20 de custo de servir. Mensal da loja: R$ 89,14; anual da loja: R$ 51,13. Sensibilidade: 1 mês dá R$ 10.872 e 6 meses dão R$ 65.689 de ganho da regra no cenário central.
  - **Da mensagem à receita:** ganho = redução do anúncio de saída (medida da campanha) × chance de a saída se concretizar em 60 dias (99% no mensal e 20,8% no anual, D-052) × valor de manter.
  - **Custos:** e-mail R$ 0,01; push desprezível; cupom = R$ 35,91 (mensal) ou R$ 25,00 (anual) × taxa de clique do grupo cupom na campanha (16,3% e 16,5%), usada como limite superior do resgate.
  - **Fora da conta:** custo de IA generativa (objetivos 5 e 8) e custo de WhatsApp e CS, até serem medidos.
- Motivo: horizonte curto e efeitos medidos em 51 dias evitam inflar o retorno; o valor de 3 meses fica abaixo do custo de reposição de cerca de 3,5 mensalidades do enunciado.
- Alternativas consideradas: valor de 12 meses (otimista demais para um efeito medido em 51 dias); medir pela saída efetiva (`saiu`), que quase não aparece nos anuais em 51 dias.
- Efeito na contagem: ganho líquido da regra de **R$ 32.799 (central)** e **R$ 14.068 (prudente)**, com cerca de 359 assinantes retidos em 60 dias, para um custo de contato de R$ 91 (sem oferta). A rodada cabe com folga nos R$ 40.000 mensais, antes do custo de IA.
- Limites: uma só campanha, recortes de 150 a 800 pessoas por grupo, escolha da melhor entre três mensagens por recorte (tende a superestimar), sem validação contra 01/10 a 29/11.
- Impacto: `saidas/retorno_acao.md`; objetivo 7.

## D-066: a base tratada vai para o repositório
- Data: 2026-12-10 · Responsável: Pedro Filardi · Status: aceita
- Participantes: proposta e decisão de Pedro Filardi, sem PR, para que o grupo tenha os dados antes da reunião de 10/12; a confirmar com o grupo na reunião
- Dimensão: — (organização do projeto)
- Contexto: pela D-050, cada integrante precisava instalar o Python e rodar `src/limpeza.py` e `src/base_integrada.py` antes de abrir qualquer dado. Isso atrasa quem vai trabalhar em uma frente nova até 18/12. Faltando poucos dias, a base quase não muda mais, então o custo que motivou a D-050 (cerca de 50 MB a mais no histórico a cada rodada da limpeza) fica pequeno.
- Decisão:
  1. `dados/processados/` passa a ir para o repositório: 26 arquivos, cerca de 58 MB; o maior, `atividades.parquet`, tem 22 MB (o limite do GitHub é 100 MB por arquivo).
  2. Entram as tabelas limpas, a base integrada, as fotos da base usadas pelo modelo (31/03, 15/04, 30/04, 15/05, 31/05, 31/07 e 30/09), os grupos, as medidas dos mapas e a nota de risco de 30/09.
  3. Os dados de `usuarios.parquet` vão inteiros: são todos artificiais, gerados para o curso. Continua valendo a regra do `AGENTS.md`: e-mail e data de nascimento não vão para APIs de IA nem para `saidas/`.
  4. Fica fora só `regua_2026-09-30.parquet`, que vem de um ramo ainda em revisão.
  5. A base no repositório só muda por PR, quando uma decisão de limpeza ou de variável mudar, com um colega conferindo os números antes do merge.
- Motivo: quem baixa o repositório já tem os dados prontos, sem configurar Python para começar.
- Alternativas consideradas: manter a D-050 (cada um recria a base: lento para quem nunca rodou os scripts); compartilhar um zip pelo Google Drive (fica fora do controle de versão e pode desencontrar do código); Git LFS (exige instalação extra em cada máquina).
- Efeito na contagem: 0 linhas; só muda o que vai para o GitHub. Os brutos continuam fora (D-001).
- Impacto: README (passo 4 vira opcional); o repositório cresce cerca de 58 MB.

## D-067: quanto vale um desligamento evitado · usar a saída efetiva no fim do período pago
- Data: 2026-12-12 · Responsável: Henrique Barbosa · Status: aceita
- Participantes: proposta Henrique Barbosa, preparada com o Claude · revisão e aprovação Pedro Filardi · decidida em: 2026-12-12 (Henrique e Pedro)
- Dimensão: — (retorno, objetivo 7)
- Contexto: as duas réguas medem o efeito da mensagem no desligamento da renovação (D-053) e convertem isso em dinheiro de jeitos diferentes. A D-065 multiplica pela chance de sair em 60 dias (99% no mensal e 20,8% no anual, D-052). A D-061 conta o valor inteiro de cada desligamento evitado. No anual, a maior parte das saídas acontece depois dos 60 dias, só na data de renovar.
- Decisão:
  1. Converter cada desligamento evitado em saída efetiva no fim do período pago: **83,6% no anual e 96,7% no mensal**.
  2. Usar a mesma conversão na régua única, junto com o valor de quem fica da D-061 (mensal: 3 meses; anual: 1 renovação).
  3. Manter o cenário prudente.
- Motivo (`src/conversao_desligamento.py`): ciclos pagos com desligamento ou cancelamento pelo site, cuja data de renovar passou há pelo menos 30 dias.
  - Anual: 3.880 ciclos, 83,6% saíram, mas só 19,7% em até 60 dias. Mediana de 208 dias entre desligar e a data de renovar. Por trimestre, de 81,8% a 85,1% (3º tri de 2025 ao 3º tri de 2026).
  - Mensal: 11.673 ciclos, 96,7% saíram.
- Alternativas consideradas: conversão em 60 dias (D-065), que ignora as saídas anuais posteriores; 100% (D-061), que ignora quem religa ou renova.
- Efeito na contagem: nenhuma linha muda. Evitar um desligamento anual (loja) passa a valer cerca de R$ 171 (83,6% × R$ 204,52). Aproximação sobre os totais da D-061, sem rodar de novo o script: lucro por onda de cerca de R$ 21 mil a R$ 58 mil, contra R$ 23,5 mil a R$ 64,3 mil. A D-064 e a D-065 precisam ser recalculadas.
- Limites: a taxa vale para todos os que desligaram; não se sabe se quem a mensagem convence se comporta igual. A campanha mediu 51 a 60 dias, e a pessoa pode desligar mais tarde, antes de renovar. A renovação preservada só é cobrada meses depois.
- Aplicação (2026-12-12): src/regua_contato.py (D-061) rodado de novo com a conversão: lucro por onda de R$ 21.252 a R$ 57.683 (antes R$ 23,5 mil a R$ 64,3 mil). src/regra_contato.py (D-064, D-065) já usa 83,6% e 96,7%, mas não roda até src/uplift.py ser adaptado ao modelo_churn atual (a função base_do_corte mudou de nome); os números da D-064 e da D-065 ficam para a régua única.
- Régua do Henrique recalculada em seguida, com o `campanha_resultados.parquet` de 01/12 já existente (sem rodar `src/uplift.py`) e com o anual valendo uma renovação (`saidas/retorno_acao.md`): ganho líquido por rodada de R$ 46.799 no central e R$ 13.740 no prudente (antes, R$ 32.799 e R$ 14.068), com cerca de 406 retidos até o fim do período pago. Quem recebe cada mensagem no central não mudou. No prudente, mandar desafio para todos passa de R$ 9.004 para −R$ 22.878.
- Impacto: D-061, D-064, D-065; `src/regua_contato.py`, `src/regra_contato.py`; Slide 5.

## D-068: número oficial da régua · D-061 com a saída efetiva da D-067
- Data: 2026-12-12 · Responsável: Henrique Barbosa · Status: aceita
- Participantes: proposta e decisão Henrique Barbosa, preparada com o Claude · revisão e confirmação Pedro Filardi (12/12; números conferidos: o mesmo R$ 21.252 a R$ 57.683 rodando em outra máquina com o xgboost 3.4.1) · decidida em: 2026-12-12 (Henrique e Pedro)
- Dimensão: — (decisão e retorno, objetivos 6 e 7)
- Contexto: havia duas réguas com retornos diferentes (D-061: R$ 21,3 mil a R$ 57,7 mil; D-064 e D-065 recalculadas: R$ 13,7 mil a R$ 46,8 mil). O Slide 5 precisa de uma só.
- Decisão: a régua única parte da D-061, com a conversão da D-067. Retorno por onda de R$ 21.252 (prudente) a R$ 57.683 (provável), custo de R$ 718. O playbook está em docs/playbook_regua.md. As D-064 e D-065 ficam como histórico e não alimentam o deck.
- Motivo: a D-061 separa os parados há mais de 30 dias ("não acordar"), grupo em que qualquer mensagem aumentou a saída em cerca de 23 pontos.
- Alternativas consideradas: a régua das D-064 e D-065 (não separa os parados).
- Efeito na contagem: 12.503 no modelo = 11.762 contatados + 741 parados sem contato; 2.250 na regra à parte.
- Limites: o número depende da máquina. Rodando de novo src/regua_contato.py em outro computador, o retorno foi de R$ 19,0 mil a R$ 57,3 mil; vale o saidas/regua_contato.json registrado no repositório. O controle do desafio por push e e-mail ainda precisa ser definido.
- Impacto: Slide 5; docs/playbook_regua.md; saidas/regua_contato.md (valores atualizados).

## D-069: nota de corte · WhatsApp, como teste, para os 1.500 ativos de maior nota (nota a partir de 26,7%)
- Data: 2026-12-12 · Responsável: Pedro Filardi · Status: aceita (aprovada pelo Henrique no PR nº 4, atividade 3.4)
- Participantes: proposta Pedro Filardi, preparada com o Claude · revisão Henrique Barbosa (pediu três ajustes e duas correções no PR nº 4, feitos; aprovou) · decidida em: 2026-12-12
- Dimensão: — (regra de decisão, objetivo 7)
- Contexto: push e e-mail custam R$ 0,01 e vão para todos os ativos com o desafio (D-061). O WhatsApp custa R$ 0,40 e tem teto de 1.500 por mês; o CS custa R$ 18 e tem teto de 300. Faltava dizer quem recebe o contato que custa.
- Decisão proposta:
  1. **WhatsApp, como teste, para os 1.500 ativos de maior nota** do modelo (D-059, D-060), o que dá nota a partir de 26,7% na base de 30/09. Sempre junto com o desafio por push e e-mail e com grupo controle (1.200 recebem, 300 não).
  2. **Não somamos lucro do WhatsApp.** Quem recebe WhatsApp já recebe o desafio por push e e-mail, e esse ganho já está na régua (D-068). O ganho extra do WhatsApp nunca foi medido e pode ser zero.
  3. **Parados há mais de 30 dias: nenhum contato** (zona "não acordar", D-056 e D-061).
  4. **CS: só piloto com grupo controle**, não regra: cada atendimento precisaria evitar 1 saída a cada 5,5 atendimentos para pagar os R$ 18, um efeito grande e nunca medido.
  5. Matriz Valor × Risco de 30/09, com risco alto = nota a partir do corte e valor alto = valor preservado acima da mediana dos ativos (R$ 102,41; critério de valor presente, com a saída efetiva da D-067): Priorizar 259 (anuais de nota alta), Monitorar 1.241 (mensais de nota alta), Proteger 5.423, Manter 4.839, Não acordar 741.
- Motivo (`src/nota_corte.py`, `saidas/nota_corte.md`):
  1. **O custo é pequeno e a perda é limitada:** dos 1.500, 300 ficam de controle; 1.200 recebem, a R$ 480 por mês, 1,2% do orçamento. O WhatsApp se paga se evitar cerca de 4,5 saídas nesses 1.200 contatos (1 a cada 265).
  2. **Maiores notas primeiro:** o desafio funcionou mais no risco alto (redução de 40,9%) que no baixo (27,4%). Se o WhatsApp tiver efeito, ele tende a ser maior em quem tem nota alta.
  3. **Usar o teto inteiro melhora o teste:** quanto maior o grupo, melhor ele mede. Mesmo assim, com 1.200 contra 300, o teste só enxerga com segurança diferenças a partir de cerca de 9 pontos de saída; um efeito menor aparece como inconclusivo (regra de parada no plano de 10 semanas).
  4. No teste em 31/07, só no grupo controle (como na D-060), os 10% de maior nota têm precisão de 22,7%, recall de 20,1% e lift de 2,01; os 15%, perto do corte, precisão de 22,6% e recall de 29,9%.
- Alternativas consideradas: somar o efeito inteiro do desafio como lucro do WhatsApp (descartado na revisão: conta o mesmo ganho duas vezes); corte por percentil fixo (top 10% ou 30%), sem ligação com custo e teste; ordenar pelo valor em vez da nota (a matriz já separa valor e risco); passar do teto (fora da capacidade do canal).
- Efeito na contagem: nenhuma linha muda. Base de 30/09: 12.503 assinantes, 11.762 ativos, 1.500 com WhatsApp.
- Limites: o ganho extra do WhatsApp é desconhecido até o teste medir; a nota mede a chance de desligar, não a de ser convencido.
- Impacto: régua única (3.3, D-061), plano de 10 semanas (4.2), app (4.5), Slides 4 e 5.

## D-070: quem não treinou nos 3 meses vira o grupo "Parados", antes do K-means
- Data: 2026-12-12 · Responsável: Mario · Status: aceita (aprovada pelo Henrique no PR nº 6)
- Participantes: proposta Mario · revisão Henrique · decidida em PR nº 6, 12/12/2026
- Definição de parado combinada entre Mario e Henrique em 2026-12-12: zero treinos nos 3 meses antes do corte.
- Dimensão: — (segmentação, objetivo 3; correção pedida na avaliação da entrega parcial)
- Contexto: na D-054, quem não treinou nenhuma vez de julho a setembro (737 assinantes, 5,0% da base de 30/09) não tinha "minutos por treino", e o código punha nesse buraco a mediana de todos (43 minutos). Para quem não treinou em 2026 (176 dos 737), o "% ao ar livre" também recebia a mediana (75%). O K-means via essas pessoas como "treina pouco, 43 minutos, na rua": 548 dos 737 caíram na "Rua no ritmo leve", 152 no "Treino em casa" e 37 nos "Novatos". Os professores apontaram que a "Rua no ritmo leve" juntava quem parou de vez e quem só desacelerou.
- Decisão: quem tem zero treinos nos 3 meses antes do corte vira o grupo **Parados**, por regra, antes do K-means. O K-means roda nos outros 14.016, com as mesmas 5 variáveis, a mesma preparação e 5 grupos (`src/clusters.py`, função `eh_parado`). Na saída histórica, parado em 31/05 é quem não treinou de março a maio.
- Motivo: sem os parados, nenhum buraco precisa ser preenchido. Os mesmos 5 grupos reaparecem, com a mesma silhueta (0,24) e mais estáveis (0,97, antes 0,95), e a "Rua no ritmo leve" passa a descrever só quem treina (1,6 treino por semana, antes 1,4). Os Parados têm um perfil próprio: 99,6% anuais, 15,7 meses de casa, 34,5% já desligaram a renovação e, entre os que ainda não desligaram, saída de 10,7% em 60 dias (31/05), abaixo da média de 14,8%. É o retrato do "não perturbe", coerente com a regra "não acordar" da régua (D-059).
- Alternativas consideradas: manter a mediana nos buracos (mistura parados e ativos); preencher "minutos por treino" com 0 (não testado; o K-means provavelmente juntaria os parados a quem faz treinos curtos); definir parado como "mais de 30 dias sem treinar", a regra "não acordar" da régua (pega mais gente e inclui mensais; descartada na conversa com o Henrique em 2026-12-12: 30 dias sem treinar pode ser uma pausa passageira, como uma lesão, enquanto zero treinos em 3 meses mostra com mais probabilidade que a pessoa parou de vez); deixar o K-means achar os parados com 6 grupos (silhueta 0,228, pior que com 5, e passa das 3 a 4 personas).
- Efeito na contagem: 14.753 assinantes → 737 Parados + 14.016 no K-means. Grupos: Novatos 3.002 (=) · Treino em casa 4.233 (antes 4.392) · Rua no ritmo leve 3.880 (antes 4.165) · Intensos 2.088 (antes 2.359) · Longões 813 (antes 835) · Parados 737. Entre quem treinou, 408 (2,9%) mudaram de grupo, dos quais 280 Intensos viraram Rua no ritmo leve: sem os zeros, o centro da Rua subiu e a fronteira com os Intensos passou de cerca de 2,5 para cerca de 2,75 treinos por semana; quem mudou treina 2,85 vezes por semana (mediana) e estava colado na fronteira. Saída em 60 dias (31/05): Novatos 19,0% · Treino em casa 10,5% · Rua no ritmo leve 14,0% (antes 13,6%) · Intensos 18,6% (antes 17,9%) · Longões 14,9% (antes 15,5%) · Parados 10,7%. Cotovelo (inércia de 3 a 7 grupos) e silhueta lado a lado em `saidas/clusters.md`: o cotovelo não é nítido e as silhuetas de 4 e 5 grupos empatam (0,242 e 0,240); fica 5 pela estabilidade e pelo sentido de negócio.
- Impacto: D-054 (o cenário continua; muda quem entra no K-means); D-055 e `docs/personas.md` (atividade 4.4: a persona da "Rua no ritmo leve" muda e os Parados pedem um cartão próprio); `src/personas.py` e `src/campanha.py` refazem a segmentação sozinhos e precisam da mesma regra; `docs/painel.html` lê `saidas/clusters_final.json`.
## D-071: o % ao ar livre da segmentação continua em jan-set, e não em jul-set
- Data: 2026-12-12 · Responsável: Mario · Status: aceita (aprovada pelo Henrique no PR nº 6)
- Participantes: proposta Mario · revisão Henrique · decidida em PR nº 6, 12/12/2026
- Dimensão: — (segmentação, objetivo 3; item 2 da parte do Mario no plano de trabalho)
- Contexto: na segmentação (D-054, com a D-070), os treinos por semana e os minutos por treino usam jul-set/2026, mas o % ao ar livre usa jan-set/2026. O plano de trabalho propôs igualar as janelas, e o Charles deixou no notebook uma prévia do % ao ar livre em jul-set (opção B), com a decisão para a frente de segmentação. Testamos as duas janelas em `src/clusters_janela_ar_livre.py`, com os Parados já separados e o resto igual.
- Decisão: manter o % ao ar livre em jan-set (31/05: jan-mai). As outras variáveis continuam como estão.
- Motivo: o % ao ar livre mede um hábito (onde a pessoa costuma treinar) e precisa de treinos suficientes para ser medido; a frequência mede um momento, por isso fica em 3 meses. Em jul-set, entre os 14.016 que treinaram, 583 têm um treino só no detalhe de atividades (o percentual só pode dar 0% ou 100%) e 1.355 têm até 3; em jan-set, são 79 e 316. A mediana é de 25 treinos por pessoa em jul-set, contra 58 em jan-set. No teste, 75 pessoas da "Rua no ritmo leve", com 0,1 treino por semana, iam para o "Treino em casa" porque o único treino de jul-set foi em casa (78% ao ar livre em jan-set, 0% em jul-set). E 137 pessoas do "Treino em casa", com 4,2 treinos por semana e 16% ao ar livre, iam para os "Intensos", que formam a persona "O atleta", de quem treina na rua para provas.
- Alternativas consideradas: jul-set para todos (opção B: silhueta 0,236 contra 0,240, estabilidade 0,98 contra 0,97, saída por grupo quase igual, mas o percentual fica instável para quem treina pouco); jul-set com reserva em jan-set para quem tem até 3 treinos (mais uma regra a explicar, com um limite escolhido por nós).
- Efeito na contagem: 0; a segmentação não muda. Com a opção B, 558 assinantes (3,8% da base) mudariam de grupo. As duas medidas têm correlação de 0,96, e a diferença mediana por pessoa é de 2,7 pontos percentuais.
- Impacto: `saidas/clusters.md` (cita as janelas); notebook do Charles (a prévia de jul-set pode sair ou ficar marcada como alternativa descartada); responde à pergunta "por que as janelas são diferentes?" na revisão.

## D-072: plano de 10 semanas · teste em ondas, com regra de parada combinada antes
- Data: 2026-12-12 · Responsável: Pedro Filardi · Status: aceita (aprovada pelo Henrique no PR nº 8, depois dos 4 ajustes)
- Participantes: proposta Pedro Filardi (respostas às 7 perguntas do plano), preparada com o Claude · revisão Henrique Barbosa (pediu 4 ajustes no PR nº 8, todos aceitos, e aprovou) · decidida em: PR nº 8, 12/12/2026
- Dimensão: — (plano de ação, Slide 4)
- Contexto: a régua (D-068) e a nota de corte (D-069) dizem quem contatar e com o quê, mas o retorno de R$ 21,3 mil a R$ 57,7 mil por onda vem de efeitos estimados: o WhatsApp nunca foi medido e o desafio só foi medido em agosto. O Slide 4 pede os marcos de 10 semanas. Faltava dizer quando cada coisa acontece, como medir e o que faz parar.
- Decisão proposta:
  1. **Datas:** semana 1 em 02/11/2026, fim em 10/01/2027. A onda 2 do desafio (6 semanas) começa na semana 7 e termina em 24/01/2027, fora das 10 semanas. Os tetos e as premissas do enunciado valem para novembro e dezembro.
  2. **Régua de recuperação para quem já desligou a renovação** (a regra à parte da D-052, até aqui sem ação). Dos 2.250 de 30/09, 484 param de pagar antes de 02/11 (168 mensais e 316 anuais); sobram 1.766, todos anuais, e a lista é atualizada na semana 0. Os 749 deles que estão há mais de 30 dias sem treinar ficam sem contato ("não acordar", D-061). Para os 1.017 que treinam, semanas 1 a 3, teste sorteado: lembrete do que a pessoa perde (push e e-mail), pausa de 60 dias, 1 mês grátis, CS para os de maior valor (dentro dos 300 por mês) e um grupo sem contato. Semana 4: fica a oferta que mais fez religar a renovação, descontado o custo. Semanas 5 a 10: a oferta vencedora vai para todos que desligarem a renovação dali em diante.
  3. **Grupo sem contato no desafio e ordem dos sorteios:** primeiro, 300 dos 1.500 de maior nota ficam sem WhatsApp (1.200 recebem, como na D-069); depois, 10% dos outros 10.262 ativos (cerca de 1.026) não recebem nada, para medir o desafio de novo. O retorno da onda cai até cerca de 10% por causa desse grupo.
  4. **Métrica:** quem desligou a renovação (o mesmo que o modelo prevê, D-053), e não quem parou de pagar. Aparece em semanas, também no anual. Na régua de recuperação, a métrica é quem religou a renovação antes de expirar.
  5. **Regra de parada do WhatsApp, combinada antes**, na semana 9, com o grupo de novembro (8 semanas de acompanhamento, perto dos 60 dias da métrica): saída menor em cerca de 9 pontos ou mais, mantém; diferença zero ou contra o WhatsApp, para, e os R$ 480 por mês vão para a régua de recuperação; entre 0 e 9 pontos, inconclusivo: decide em janeiro com novembro e dezembro juntos. Na semana 5 só se acompanha; o WhatsApp para antes apenas se quem recebeu estiver saindo cerca de 9 pontos a mais.
  6. **Segundo mês:** retreinar o modelo com outubro (D-060), repontuar e dar o WhatsApp de dezembro aos novos de maior nota.
  7. **Mensagem com IA (4.3):** a primeira onda usa os textos do playbook; a IA entra na segunda onda, comparada com o texto fixo ao fim dela (24/01), com o custo dentro dos R$ 40 mil por mês.
- Motivo: com 1.200 que recebem e 300 que não recebem, só o acaso já faz os grupos diferirem alguns pontos; pela nossa conta, só uma diferença de cerca de 9 pontos ou mais é claramente efeito (saída esperada perto de 35% nos 1.500 de maior nota, `saidas/nota_corte.json`). Combinar a regra antes evita ler o resultado do jeito que se prefere. O teste em ondas transforma a recomendação numa aposta com prazo, custo e saída conhecidos.
- Alternativas consideradas: calendário de envios sem ponto de decisão (não diz quando parar); rodar a régua inteira sem grupo sem contato (não prova o retorno); começar em outubro com a nota de 30/09 (fora do período das premissas do enunciado).
- Restrição respeitada: no máximo um push por semana por assinante (enunciado), o que combina com o desafio de 6 semanas.
- Efeito na contagem: nenhuma linha muda. Base de 30/09: 11.762 ativos na régua (cerca de 1.026 no grupo sem contato), 741 parados sem contato; régua de recuperação: 2.250 → 1.766 anuais em 02/11 (1.017 no teste de resgate, 749 sem contato).
- Limites: o limiar de cerca de 9 pontos é aproximado (a nota do modelo tende a superestimar a saída; com saída real de 25%, cai para cerca de 8); os tetos de janeiro são supostos iguais aos de dezembro.
- Impacto: Slide 4 (marcos), Slide 5 (playbook e métricas), Slide 6 (riscos e plano B), D-052 (a regra à parte ganha ação), playbook da régua. Plano semana a semana: `docs/plano_10_semanas.md`.

## D-073: personas com os Parados como grupo à parte, e gatilhos só com sinais confirmados em duas datas
- Data: 2026-12-12 · Responsável: Mario · Status: aceita (aprovada pelo Pedro no PR nº 9)
- Participantes: proposta Mario · revisão Pedro (no lugar do Felipe, para fechar antes de 18/12; números conferidos rodando src/personas.py e src/clusters.py) · decidida em PR nº 9, 13/12/2026
- Dimensão: — (personas, atividade 4.4; depende da D-070)
- Contexto: com a D-070, os 737 assinantes sem nenhum treino em jul-set saíram do K-means e viraram o grupo "Parados". O `src/personas.py` ainda refazia a segmentação antiga e parou com erro. Faltava decidir onde os Parados entram nas personas e conferir se os gatilhos de cada persona se repetem em mais de uma data (item 7 da atividade).
- Decisão:
  1. Manter as 4 personas (Novato, Treino em casa, Rua no ritmo leve e O atleta, D-055). Os Parados entram como **grupo à parte**, e não como persona: a ação para eles é "não acordar", e quem já desligou a renovação segue a regra à parte (D-052).
  2. Medir cada sinal em duas datas, 31/03 e 31/05 (régua de 30/09 aplicada às duas, gabarito D-053, sem quem já tinha anunciado a saída). Um sinal só vira gatilho se aumentar a saída nas duas.
  3. Tirar o chamado técnico dos gatilhos do Novato, da Rua no ritmo leve e do Atleta.
  4. Comparar o objetivo "bem-estar" sempre na mesma base: entre quem informou o objetivo e, à parte, sobre todos.
  5. Todo gatilho vale só para quem treinou nos últimos 30 dias, a mesma linha do "não acordar" da régua (`PARADO = 30` em `src/regua_contato.py`). No Treino em casa, o gatilho vira "de 14 a 30 dias sem treinar".
- Motivo:
  - **Parados:** a persona serve para dar o tom da mensagem, e a régua não manda mensagem para quem está parado. Em agosto, a mensagem fez a saída de quem estava parado havia mais de 30 dias subir de 7,7% para 30,4% (D-059).
  - **Chamado técnico:** só teve gente suficiente para medir (40 pessoas ou mais com o sinal) em 31/05, então não se confirma em duas datas. Em 30/09, quase sumiu: 14 novatos, 8 da Rua e 4 atletas.
  - **"Treino caiu forte" e "plano mensal"** aumentam a saída nas duas datas em todas as personas. "14+ dias sem treinar" se confirma no Treino em casa e na Rua, mas não no Novato (30,1% contra 19,3% em 31/03; 18,2% contra 19,0% em 31/05).
  - **Bem-estar:** o cartão antigo comparava 24% entre quem informou com 6% a 8% sobre todos, misturando bases. Na mesma base: 25% contra 8% a 10% entre quem informou, e 17% contra 6% a 7% sobre todos.
- Alternativas consideradas: (A) uma quinta persona "Parados": descartada, porque não há mensagem para ela; (C) devolver os Parados às personas de origem: descartada, porque contradiz a D-070; manter o chamado técnico nos gatilhos: descartada, pelo motivo acima.
- Efeito na contagem: os gatilhos de hoje (30/09) somam 920 pessoas, contra 1.049 na versão antiga (segmentação sem os Parados e com o chamado técnico): Novato 164, Treino em casa 124, Rua no ritmo leve 367, Atleta 265. Sem o chamado técnico, o total caiu 25 (de 1.037 para 1.012); com o limite de 30 dias, caiu mais 92 (69 do Treino em casa e 23 das outras personas, que a régua não contataria). Cabe no teto de 1.500 WhatsApps por mês. Os 483 Parados que ainda não desligaram ficam sem contato.
- Limite: o sinal do Treino em casa foi medido em 31/03 e 31/05 como "14 dias ou mais", e não na faixa de 14 a 30 dias. "Confirmado nas duas datas" só quer dizer que o sinal aumenta a saída nas duas, e não o quanto. "Nenhum seguidor" no Treino em casa, por exemplo, dá 10,6% contra 10,5% em 31/05.
- Impacto:
  - `src/clusters.py` ganhou `segmentar()`, `grupos_em()` e `base_em()`, sem mudar nenhum resultado;
  - `src/personas.py` usa essas funções;
  - `saidas/personas.json` e `docs/personas.md` foram refeitos;
  - `docs/playbook_regua.md` (Henrique) pode apontar para as personas novas;
  - `src/campanha.py` ainda refaz a segmentação antiga, e trocar para `segmentar()` muda os números da D-056 (responsável: Pedro ou Henrique).

## D-074: a IA escreve variantes por persona a partir de um briefing de 7 campos, e não um texto por pessoa
- Data: 2026-12-12 · Responsável: Pedro · Status: aceita (aprovada pelo Henrique no PR nº 11, depois de 2 acertos)
- Participantes: proposta Pedro · revisão Henrique Barbosa (pediu 2 acertos e a troca de uma frase que prometia resultado; aprovou) e Mario (números das personas atualizados para a D-073) · decidida em PR nº 11, 13/12/2026
- Dimensão: — (mensagem, atividade 4.3; Slide 5)
- Contexto: o enunciado pede que a IA generativa escreva a mensagem seguindo um briefing de negócio, com o custo dentro dos R$ 40 mil de CRM. A Aula 9 define o briefing em 7 campos (segmento, objetivo, canal e formato, tom, dados permitidos, nunca dizer, métrica e teste).
- Decisão: (1) toda mensagem sai de um briefing de 7 campos (`docs/roteiro_mensagem.md`); (2) no push e no e-mail, a IA escreve 2 variantes por persona, segmento e canal, uma vez por semana (cerca de 310 textos por mês), e o CRM insere o primeiro nome, o tipo de treino favorito e as semanas de casa; (3) no WhatsApp, um texto por pessoa só se o teste da onda 2 (IA contra texto fixo, D-072) mostrar ganho; (4) a IA recebe só primeiro nome, tipo de treino favorito e semanas de casa (os treinos das últimas 4 semanas saíram na 2ª rodada, porque expunham a queda); nunca a nota, e-mail, data de nascimento ou dado de saúde; (5) um revisor do CRM aprova cada variante antes do disparo.
- Motivo: com variantes, o custo medido da IA, já com a revisão automática, fica entre R$ 38 e R$ 66 por mês conforme o modelo do redator (R$ 66 com Opus, menos de 0,2% dos R$ 40 mil), e a revisão humana cabe (300 textos, contra 66 mil). Um texto por pessoa custaria de R$ 102 (Claude Haiku 5.5) a R$ 4.084 (Claude Opus 5.5) por mês e não teria como ser revisado (`src/custo_ia.py`, preço de tabela, US$ 1 = R$ 5,50). Não revelar a nota segue a Aula 8 ("inferir o não declarado"), e o tom sem culpa segue a D-059 (em agosto, a mensagem aumentou a saída de quem estava parado).
- Teste real (12/12/2026, `src/mensagens_ia.py`): redator em 3 modelos e revisor Claude Opus 5.5, 72 textos, R$ 20,83. Aprovados depois de uma reescrita: Haiku 71%, Sonnet 88%, Opus 100%. Mês com variantes e revisão automática: R$ 38 a R$ 54; o revisor é 83% do custo. Proposta: Opus como redator. A leitura humana achou problemas em textos aprovados (campo de treinos que expõe a queda, "Prova feita?" para quem não fez prova), o que confirma a revisão humana e leva a 5 ajustes no briefing (`docs/revisao_mensagens_ia.md`).
- 2ª rodada (12/12/2026, briefing com os 5 ajustes, redator Opus): 24 textos, R$ 8,69; segurança 5,0 em todos, nenhum dos problemas da 1ª rodada, 17 de 24 aprovados (os 7 reprovados são de qualidade, sobretudo e-mails sem um motivo real para "agora"). Mês com variantes e revisão: R$ 66. Pendências do CRM: data de início do desafio e meta por persona.
- Alternativas consideradas: um texto por pessoa em todos os canais (caro e sem revisão possível); texto fixo, sem IA (é o grupo de comparação da onda 2); a IA escolher a oferta (descartado: a oferta vem da régua, e a IA só escreve).
- Efeito na contagem: 0; não muda quem recebe, só o texto.
- Impacto: Slide 5 (briefing completo e custo); Slide 6 (checagens de LGPD); app da atividade 4.5 (mostra a variante da persona); orçamento (custo da IA quase nulo, revisão humana fora da conta).

## D-075: os scripts da primeira régua (uplift.py, ranking_risco.py, regra_contato.py) ficam como histórico e param com aviso
- Data: 2026-12-16 · Responsável: Pedro Filardi · Status: aceita (aprovada pelo Henrique no PR nº 15)
- Participantes: proposta Pedro Filardi, preparada com o Claude, a partir de um aviso que chegou ao Pedro antes da entrega · revisão Henrique Barbosa (autor dos scripts; rodou os três scripts e conferiu o texto) · decidida em PR nº 15, 18/12/2026
- Dimensão: — (reprodutibilidade do repositório)
- Contexto: `src/uplift.py` e `src/ranking_risco.py` chamam `modelo_churn.base_do_corte`, que nunca entrou no repositório, e usam um LightGBM e um formato de `matriz` que não existem mais no `src/modelo_churn.py` (o modelo escolhido é o XGBoost, D-060). `src/regra_contato.py` depende das saídas dos dois. Quem roda qualquer um deles vê um erro.
- Decisão: os três ficam no repositório como registro da primeira régua (D-064 e D-065), com um aviso no topo e uma parada logo no início, que diz qual arquivo os substituiu: `src/campanha.py` (efeito da campanha, D-056), `src/modelo_churn.py` (nota de risco, D-060) e `src/regua_contato.py` (régua e retorno, D-061 e D-068). As D-064 e D-065 passam a "substituída pela D-068", como a D-068 já dizia.
- Motivo: a D-068 já tinha decidido que a primeira régua é histórico e não alimenta o deck. Recriar a função faria os scripts gerarem números diferentes dos decididos.
- Alternativas consideradas: (A) recriar `base_do_corte` e adaptar os scripts ao modelo atual: descartada, porque produziria uma segunda régua com outros números; (B) apagar os scripts: descartada, porque o registro de quem fez o quê conta na avaliação.
- Efeito na contagem: 0. Nenhum número do deck, do painel, do app ou da API usa esses scripts.
- Impacto: `src/uplift.py`, `src/ranking_risco.py`, `src/regra_contato.py`; os arquivos já gerados em `saidas/` (uplift_campanha, ranking_risco, regra_contato, retorno_acao) ficam como registro.

## D-076: o modelo volta à nota anterior se a precisão nos 10% de maior nota cair abaixo de 17%
- Data: 2026-12-19 · Responsável: Henrique Barbosa · Status: aceita (confirmada pelo Henrique; Pedro e Felipe ao revisar o PR)
- Participantes: proposta do Claude (documento `docs/validacao_e_premissas.md`, a partir de um apontamento do peer review do deck) · confirmação Henrique Barbosa · decidida em PR
- Dimensão: — (monitoramento do modelo)
- Contexto: o plano de 10 semanas (D-072) dizia que o modelo volta à nota anterior se a precisão nos 10% de maior nota "caiu muito abaixo de 22,7%", sem número. Sem limite, a regra não tinha como ser aplicada na semana 5.
- Decisão: limite de **17%**. Na semana 5, com o modelo retreinado com outubro, se a precisão nos 10% de maior nota ficar abaixo de 17%, volta-se à nota anterior e investiga-se.
- Motivo: 17% fica a meio caminho entre a taxa da base (11,3%, o que se acertaria sem modelo) e a precisão de hoje (22,7%). Abaixo disso, o topo da lista já perdeu mais da metade do ganho sobre a base.
- Alternativas consideradas: (A) manter "muito abaixo de 22,7%": descartada, porque não dá para decidir com um número vago; (B) limite igual à taxa da base (11,3%): descartada, porque só dispararia depois de o modelo já ter deixado de ser útil.
- Efeito na contagem: 0. Nenhum número do deck muda; só fixa o gatilho de uma regra do plano.
- Impacto: `docs/plano_10_semanas.md` (plano B, semana 5); `entrega/18-12/resumo_executivo.md`; slide 6 do deck; `docs/validacao_e_premissas.md`.
