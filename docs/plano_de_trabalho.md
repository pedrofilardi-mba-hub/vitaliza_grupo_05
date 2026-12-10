# Plano de trabalho até a entrega final

Grupo 05 · Case Vitaliza · entrega final em 18/12/2026.

Este arquivo diz **o que falta fazer, em que ordem e quem cuida de cada parte**. A divisão de pessoas é a proposta para a reunião do grupo; se alguém trocar de parte, troque o nome aqui.

---

## 1. Palavras que vão aparecer (e o que querem dizer)

| Palavra | O que é, em português simples | Exemplo |
|---|---|---|
| **Repositório** | A pasta do projeto no GitHub, com todo o histórico de mudanças. Cada um tem uma cópia dela no próprio computador | `github.com/pedrofilardi-mba-hub/vitaliza_grupo_05` |
| **main** | A versão oficial do projeto, a que vale para todos | O que o professor olha |
| **Branch (ramo)** | Uma cópia de rascunho da versão oficial, onde você trabalha sem mexer no que os outros usam | `frente-a-segmentacao`: o rascunho de quem cuida da segmentação |
| **Commit** | Um "salvar" com nome e uma frase explicando o que mudou. Fica registrado no seu nome | "Separa quem parou de treinar de quem desacelerou" |
| **Push** | Mandar os seus commits do computador para o GitHub | Sem push, só você vê o que fez |
| **Pull** | Baixar do GitHub o que os outros mandaram | Fazer antes de começar a trabalhar |
| **PR (pull request, pedido de revisão)** | O pedido para juntar o seu rascunho na versão oficial. Um colega lê, comenta e aprova | "Revisei: os números da tabela batem com o código. Aprovado" |
| **Merge** | Juntar o rascunho aprovado na versão oficial | Depois do merge, todos recebem a sua parte |
| **Conflito** | Quando duas pessoas mudaram a mesma linha do mesmo arquivo. O Git não sabe qual vale e pede para alguém escolher | Pare e chame quem mudou o arquivo |
| **Script** | Um arquivo de código (em `src/`) que faz uma conta do começo ao fim | `src/clusters.py` monta os grupos |
| **Base tratada** | Os dados já limpos, em `dados/processados/`. Já vêm prontos no repositório | `base_corte_2026-09-30.parquet`: um assinante por linha em 30/09 |
| **Decisão (D-xxx)** | Cada escolha de método registrada no `DECISOES.md`, com motivo e quem participou | D-054: os 5 grupos de assinantes |

**Por que trabalhar assim:** na entrega parcial, a nota caiu porque o histórico mostrava uma pessoa só trabalhando, sem revisão de colegas e sem registro de quem decidiu. Trabalhando em rascunho, com pedido de revisão e com a linha "Participantes" nas decisões, o histórico mostra o trabalho de cada um.

---

## 2. Onde estamos

**Já está pronto, e você pode usar:**

| O que | Onde está | Em uma frase |
|---|---|---|
| Dados limpos e conferidos | `dados/processados/`, `saidas/limpeza_conferencia.md` | Os 12 arquivos do case, limpos, batendo com os números do enunciado |
| Raio-x da base | `docs/painel.html` (abra no navegador) | Como é a base: idade, tempo de casa, treinos, canais |
| Segmentação (versão 1) | `saidas/clusters.md`, `docs/personas.md` | 5 grupos de assinantes e 4 personas |
| Campanha de agosto | `saidas/campanha_ago26.md` | O efeito de cada mensagem (desafio, cupom, conteúdo) contra quem não recebeu nada |
| Modelo de churn | `saidas/modelo_churn.md` | Uma nota de risco para cada assinante; nos 10% de maior risco, acha o dobro de cancelamentos de um sorteio |
| Régua de contato e retorno | no rascunho `frente-c-regua` | Em quem agir, com qual mensagem e quanto rende. Existe em duas versões (Henrique e Pedro) que precisam virar uma |
| Arrumação da entrega parcial | no rascunho `frente-0-arrumacao` | Correções que os professores pediram no painel e no README |

**O que os professores pediram para mudar** (avaliação da parcial, nota 7,0):

1. Mostrar todas as variáveis da segmentação, e cruzar o perfil dos assinantes entre si, não só com a saída.
2. Quem não treinou nos últimos três meses recebeu uma "duração típica de treino" (43 minutos), como se treinasse. Com isso, o grupo "Rua no ritmo leve" juntou quem parou de vez e quem só diminuiu o ritmo.
3. Apresentar cada grupo primeiro por quem ele é (como treina, de onde veio, o que quer), e só depois pela saída.
4. Dividir o trabalho entre os cinco, com revisão entre colegas e registro de quem decidiu.

**O que a entrega final pede:** um Board Deck de 6 slides (como a diretoria da Vitaliza apresentaria ao conselho), o modelo de churn funcionando num app simples, e a documentação. Só com os números do case original (14.753 assinantes, churn de 6,6% ao mês em 2026).

| Slide | Pergunta que responde |
|---|---|
| 1 · Diagnóstico | O que está acontecendo com a Vitaliza? |
| 2 · Quem cancela | Quem são os assinantes e quem sai mais (personas) |
| 3 · Caminho A × B | Quais as duas opções de ação, e o que cada uma ganha e arrisca |
| 4 · Recomendação | Qual caminho, a partir de qual nota de risco agir, e os marcos de 10 semanas |
| 5 · Plano de ação | Em quem agir, com qual mensagem e oferta, quanto custa e quanto rende |
| 6 · Riscos | O que pode dar errado, o plano B e os cuidados com dados pessoais (LGPD) |

---

## 3. As atividades, em ordem

Cada atividade tem um dono (quem faz) e um revisor (quem confere antes de entrar na versão oficial). As atividades do mesmo passo podem acontecer ao mesmo tempo.

**Caminho crítico** é a sequência de atividades das quais o Board Deck depende: se uma delas atrasa, a entrega atrasa. São elas: 3.1, 3.3, 3.4, 4.1, 4.2, 4.4, 5.1 e 5.3.

### Passo 1 · Todos se conectam

| # | Atividade | Dono |
|---|---|---|
| 1.1 | Baixar a versão atual do projeto e conferir que a base tratada veio junto | todos |
| 1.2 | Ler este plano e o README; entender a sua parte | todos |
| 1.3 | Criar o seu rascunho (branch) e fazer um primeiro commit, para testar que tudo funciona | todos |

### Passo 2 · Revisar o que já está pronto

| # | Atividade | Dono | Revisor |
|---|---|---|---|
| 2.1 | Revisar a arrumação da entrega parcial (rascunho `frente-0-arrumacao`) | Pedro | Felipe |
| 2.2 | Revisar a régua do Pedro, que complementa a do Henrique (rascunho `frente-c-regua`) | Pedro | Henrique |

### Passo 3 · Cada um na sua parte (ao mesmo tempo)

| # | Atividade | Dono | Revisor |
|---|---|---|---|
| 3.1 | Corrigir a segmentação | Mario | Henrique |
| 3.2 | Levar a exploração da base para o notebook | Charles | Mario |
| 3.3 | Juntar as duas réguas numa só e fazer a conta de retorno | Henrique | Pedro |
| 3.4 | Nota de corte: a partir de qual risco agir | Pedro | Henrique |
| 3.5 | Estrutura do Board Deck, objetivo do projeto e riscos | Felipe | Pedro |

### Passo 4 · Juntar as partes

| # | Atividade | Dono | Revisor |
|---|---|---|---|
| 4.1 | Caminho A × B, com os números da régua | Henrique | Felipe |
| 4.2 | Plano de 10 semanas com marcos e métricas | Pedro | Henrique |
| 4.3 | Roteiro da mensagem escrita pela IA e o custo dela (depende de 4.4) | Pedro | Mario |
| 4.4 | Personas atualizadas para o Slide 2, com o que cada uma quer (base para o tom da mensagem) | Mario | Felipe |
| 4.5 | App: escolhe um assinante e mostra o risco, a ação e a mensagem (depende de 4.3) | Pedro | Charles |

### Passo 5 · Fechar

| # | Atividade | Dono | Revisor |
|---|---|---|---|
| 5.1 | Montar os 6 slides com os números finais | Felipe | todos |
| 5.2 | Executivo de 1 a 3 páginas | Felipe | Pedro |
| 5.3 | Conferir cada número do deck contra a fonte | Henrique | Felipe |
| 5.4 | Ensaio da apresentação | todos | — |

---

## 4. A parte de cada um, explicada

### Mario · Segmentação (atividades 3.1 e 4.4)

**O problema, com um exemplo.** Imagine duas pessoas: a Ana não abre o app há 3 meses; o Bruno treina 1 vez por semana. Para a Ana, não existe "minutos por treino", porque ela não treinou. O código preencheu esse buraco com a duração típica de todo mundo (43 minutos). Resultado: no cálculo, a Ana parece alguém que treina pouco, igual ao Bruno, e os dois caíram no mesmo grupo ("Rua no ritmo leve"). Mas eles precisam de coisas diferentes: a Ana parou, o Bruno só diminuiu.

**O que fazer:**
1. Tratar à parte quem não treinou no período (por exemplo, um grupo próprio "parados", formado antes do K-means), e rodar a segmentação de novo.
2. Usar a mesma janela de tempo para a frequência de treino e o % ao ar livre (hoje uma usa julho a setembro e a outra, janeiro a setembro).
3. Mostrar o gráfico do "cotovelo" ao lado da silhueta, para justificar o número de grupos.
4. Comparar os grupos antes e depois da mudança: quem mudou de grupo?
5. Descrever cada grupo primeiro por quem é (como treina, de onde veio, o que quer), e a saída depois.
6. Comparar o objetivo "bem-estar" sempre na mesma base (o relatório comparou 24% de uma base com 6% a 8% de outra).
7. Antes de usar um sinal de saída como gatilho, conferir se ele aparece em duas datas (31/05 e 30/09).

**Onde está o trabalho anterior:** `src/clusters_cenarios.py` (compara cenários), `src/clusters.py` (os 5 grupos), `src/personas.py` e `docs/personas.md` (as personas), `saidas/clusters.md` (o relatório). Decisões D-054 e D-055.

**Pronto quando:** os grupos novos estão em `saidas/clusters.md`, a decisão nova está no `DECISOES.md` com a linha "Participantes", e o Henrique revisou.

**Se atrasar:** o Slide 2 usa as personas da versão 1 (`docs/personas.md`) e cita a correção como limite. Por isso vale começar pelos itens 1 e 5, que mais mudam o slide.

### Charles · Exploração no notebook (atividade 3.2)

**Por que importa:** corrige um ponto que os professores cobraram (a exploração incompleta) e entra no notebook, a peça técnica da entrega.

**O problema, com um exemplo.** A segmentação usa 5 variáveis (tempo de casa, treinos por semana, minutos por treino, % ao ar livre e seguidores), mas o notebook só mostra o gráfico de algumas. O % ao ar livre, por exemplo, tem mediana de 75%, mas 1 em cada 4 assinantes fica abaixo de 16%: a base se divide entre quem treina na rua e quem treina em casa. Sem o gráfico, quem lê não vê de onde vêm os grupos.

**O que fazer:**
1. Um gráfico de cada uma das 5 variáveis, na mesma janela de tempo usada pela segmentação, com uma frase dizendo o que a forma mostra.
2. Cruzar o perfil com o perfil, em %, antes de cruzar com a saída. Exemplos: plano × modalidade de treino; canal de aquisição × uso do app.
3. Fechar a D-029: o resumo mensal de uso conta cerca de 70% dos treinos do detalhe. Testar se a diferença são os treinos de relógio (os treinos do app são 70,3% do total).
4. Explicar por que a base tem 64.829 contas, e não as 64.948 do enunciado.
5. Revisar o app do Pedro (atividade 4.5): abrir, escolher um assinante e conferir se a nota bate com o arquivo `dados/processados/score_2026-09-30.parquet`.

**Onde está o trabalho anterior:** `notebooks/eda_segmentacao.ipynb` (o notebook), `src/notebook_eda.py` (o script que monta o notebook), `src/raio_x.py` (os gráficos do raio-x), `saidas/qualidade/uso_mensal.md` (a investigação da D-029).

**Pronto quando:** o notebook abre e mostra os gráficos, cada um com o texto antes e depois, e o Mario revisou.

### Henrique · Régua de contato e retorno (atividades 2.2, 3.3, 4.1 e 5.3)

**O problema, com um exemplo.** Existem duas réguas que chegam às mesmas conclusões (desafio sem cupom; WhatsApp e atendimento só com teste), mas com contas diferentes. A sua usa 3 meses de margem para o anual (R$ 51); a do Pedro usa uma renovação (R$ 204). A do Pedro tem a regra "não acordar quem está parado", porque, em agosto, quem estava parado há mais de 30 dias e recebeu mensagem saiu mais (de 8% para 30%). O Slide 5 precisa de uma régua só.

**O que fazer:**
1. Revisar o rascunho `frente-c-regua`, que já contém o seu trabalho e o complemento do Pedro, e decidir com ele qual premissa de valor usar.
2. Montar o "playbook": uma tabela com uma linha por segmento (quem, gatilho, canal, oferta, custo, como medir com um grupo que não recebe nada) e uma coluna "como a mensagem muda por persona". Exemplo: o desafio é o mesmo, mas para a novata ele fala em criar o hábito e para o atleta, na próxima prova.
3. Fazer a conta de retorno em dois cenários (provável e prudente), com cada premissa dizendo de onde veio.
4. Comparar dois caminhos para o Slide 3 (exemplo: A, régua barata para muitos, por push e e-mail; B, contato caro para poucos, por WhatsApp e atendimento), em prazo, risco e retorno.
5. Fechar o seu pedido de revisão antigo (rascunho `regra-contato-retorno`), porque o trabalho já está no novo.
6. No fim (atividade 5.3), conferir cada número do deck contra o arquivo de onde ele veio.

**Onde está o trabalho anterior:** `saidas/retorno_acao.md` e `src/regra_contato.py` (o seu), `saidas/regua_contato.md` e `src/regua_contato.py` (o do Pedro), decisões D-061 a D-065.

**Pronto quando:** uma régua só, com a decisão no `DECISOES.md`, e o Pedro revisou.

### Felipe · Board Deck e executivo (atividades 3.5, 5.1 e 5.2)

**O problema, com um exemplo.** Na parcial, o relatório tinha 7 páginas e começava pela saída ("agir já sobre o novato e o atleta"), quando deveria começar por quem são os assinantes. Na final, o deck precisa terminar numa decisão clara para a diretoria. Exemplo: "Priorizar o mensal ativo de risco alto, com desafio por push e e-mail, a partir da nota 0,27, com retorno de R$ 23 mil a R$ 64 mil por rodada".

**O que fazer:**
1. Montar o esqueleto dos 6 slides com o título de cada um já dizendo o achado, e marcar de qual atividade vem cada número.
2. Reescrever o objetivo do projeto no README e no `AGENTS.md`: primeiro entender quem são os assinantes, depois quem sai e o que fazer.
3. Escrever o Slide 6: riscos, plano B e as 6 checagens de LGPD.
4. Quando as outras partes chegarem, preencher os slides com os números finais.
5. Escrever o executivo de 1 a 3 páginas: abre pelo que a base revela, deixa o método para a documentação técnica.

**Onde está o trabalho anterior:** `entrega/15-11/` (o relatório e o mini deck da parcial), `docs/painel.html` (todos os achados), `saidas/` (os relatórios de cada parte).

**Pronto quando:** os 6 slides têm números com fonte, só do case original, e cada colega revisou o slide da sua parte.

### Pedro · Modelo, nota de corte, mensagem e app (atividades 2.1, 2.2, 3.4, 4.2, 4.3 e 4.5)

**O problema, com um exemplo.** O modelo já dá uma nota de risco para cada assinante, mas a diretoria precisa de uma regra: "a partir de qual nota agimos?". Se o corte for baixo, gastamos contato com quem ficaria de qualquer jeito; se for alto, deixamos escapar quem ia sair.

**O que fazer:**
1. Escolher a nota de corte com a matriz Valor × Risco (Priorizar, Proteger, Monitorar, Manter e "não acordar") e justificar o critério.
2. Plano de 10 semanas com marcos e métricas.
3. Roteiro para a IA escrever a mensagem (7 campos), com exemplos e o custo da IA dentro do orçamento de R$ 40 mil por mês. O campo "quem é a pessoa" vem da persona; a oferta e o canal vêm da régua.
4. App simples: escolhe um assinante e mostra, juntas, as três coisas: a nota de risco (modelo), a ação (régua) e a mensagem escrita para a persona dele.
5. Uma linha por variável do modelo na documentação.

**Onde está o trabalho anterior:** `src/modelo_churn.py`, `saidas/modelo_churn.md`, `dados/processados/score_2026-09-30.parquet` (a nota de cada assinante), decisões D-059 e D-060.

---

## 5. Como as partes se ligam

Os professores tiram nota de um plano que não liga a nota de risco, a ação e a mensagem, e de quem trata persona como se fosse segmento. Cada parte responde uma pergunta diferente:

| Parte | Pergunta | Exemplo |
|---|---|---|
| Nota de risco (modelo) | Quem tem mais chance de sair? | O Bruno tem 31% de risco |
| Régua (campanha de agosto) | Vale contatar? Por qual canal, com qual oferta? | Mensal ativo de risco alto: desafio por push e e-mail, sem cupom |
| Persona (segmentação) | Quem é a pessoa e o que diz algo a ela? | O Bruno é "o atleta": treina para provas e some depois que corre a meia |

Juntas, elas viram uma mensagem só. Para dois mensais de risco alto que a régua manda desafiar:

- **Carla, a novata:** "Seu desafio de 6 semanas para criar o hábito: 3 treinos curtos por semana."
- **Bruno, o atleta:** "Correu a meia? Sua próxima meta está pronta: um plano de 10 semanas para baixar o seu tempo."

**Pendência com a segmentação:** as personas vão mudar quando a segmentação for corrigida (atividade 3.1): quem parou de treinar ganha um grupo próprio e a "Rua no ritmo leve" se divide. Por isso, três partes dependem das personas novas (atividade 4.4):

- a coluna "como a mensagem muda por persona" no playbook do Henrique (3.3);
- o campo "quem é a pessoa" no roteiro da mensagem (4.3);
- a mensagem que o app mostra (4.5).

Até as personas novas chegarem, essas três partes usam as personas atuais (`docs/personas.md`) e trocam depois. O que não muda com a correção: a nota de risco, a régua (quem recebe, canal e oferta) e a conta de retorno.

**Segmento** é o grupo em que a régua age (plano, atividade, faixa de risco). **Persona** descreve um tipo de pessoa e muda o tom da mensagem, não quem recebe. As personas também apontam ações de produto que seguram gente sem custo de contato (trilha de boas-vindas para o novato, programa novo em vídeo para quem treina em casa, próxima meta para o atleta).

## 6. Regras que valem para todos

1. **Ninguém grava direto na versão oficial (`main`).** Cada um trabalha no seu rascunho (branch).
2. **Abra o pedido de revisão (PR) cedo**, mesmo incompleto, para o trabalho aparecer ao longo dos dias.
3. **Revisão de verdade:** quem revisa confere pelo menos três números contra o resultado do código e escreve o que conferiu.
4. **Cada decisão nova no `DECISOES.md` tem a linha** `Participantes: proposta <nome> · revisão <nome> · decidida em <PR ou reunião>`.
5. **Pode usar IA à vontade.** Quem assina responde pelo que entregou: leia, entenda e saiba explicar.
6. **Nunca altere `dados/brutos/`.** E-mail e data de nascimento não vão para a IA nem para `saidas/`.
7. **Só os números do case original** (14.753 assinantes, churn de 6,6% ao mês em 2026, CAC de R$ 118).
