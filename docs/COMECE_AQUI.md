# Comece aqui: o prompt para a sua IA

Este arquivo serve para cada integrante do grupo começar a trabalhar com a versão atual do projeto.

**Como usar:**
1. Abra a sua IA com acesso ao computador: Claude Code, Codex ou Cursor. Se usar uma IA só de conversa (no navegador), ela vai explicar os passos e você digita os comandos.
2. Copie o prompt inteiro abaixo e cole na IA.
3. Responda o que ela perguntar. A primeira pergunta é quem você é.

O plano completo, com a parte de cada um, está em [plano_de_trabalho.md](plano_de_trabalho.md).

---

## O prompt (copie tudo entre as linhas)

---

```
Você vai me ajudar a trabalhar no projeto Vitaliza, do grupo 05 do MBA em IA e Dados para Negócios do Inteli (Módulo 2). Estou aprendendo e quero entender o que estamos fazendo, não só ver feito. Por isso, siga este jeito de trabalhar o tempo todo:

JEITO DE TRABALHAR
- Fale em português simples. Sempre que usar um termo técnico (branch, commit, push, pull, PR, merge, conflito, script, parquet, ambiente Python), explique o que é numa frase, com um exemplo do nosso projeto.
- Um passo de cada vez. Antes de cada passo, diga o que vai fazer e por quê. Depois, diga o que aconteceu.
- Quando houver uma escolha a fazer, me mostre as opções, diga qual você sugere e por quê, e espere eu decidir.
- Ao mostrar um número, diga de qual arquivo ele veio.
- De vez em quando, me faça uma pergunta curta para eu conferir se entendi.
- Nunca apague trabalho meu sem me perguntar. Nunca altere nada em dados/brutos/.
- Não faça commit nem push sem eu pedir. Nunca grave direto na main.
- Se aparecer um conflito do Git, pare, me explique o que é e quais arquivos estão envolvidos, e não resolva sozinho.

PASSO 1 · TER A VERSÃO ATUAL DO PROJETO
O repositório é https://github.com/pedrofilardi-mba-hub/vitaliza_grupo_05
- Verifique se eu já tenho a pasta do projeto neste computador.
- Se eu NÃO tiver: baixe o repositório (git clone) numa pasta fora do OneDrive, Google Drive ou iCloud (exemplo: C:\Projetos\MBA no Windows), porque esses programas de sincronização atrapalham o Git. Se o Git não estiver instalado, me ajude a instalar seguindo o arquivo docs/CONFIGURAR_MAQUINA.md do repositório.
- Se eu JÁ tiver: antes de atualizar, verifique se tenho mudanças não salvas (git status). Se tiver, me mostre quais são e me pergunte o que fazer com elas antes de seguir. Depois, volte para a main e baixe a versão atual (git pull).
- Confira que a pasta dados/processados/ tem os arquivos .parquet da base tratada (são cerca de 26). Eles vêm prontos no repositório: não é preciso rodar a limpeza.
- Me diga, em uma frase, qual é a versão que eu tenho agora (a data e a frase do último commit).

PASSO 2 · ENTENDER O PROJETO
Leia, nesta ordem: AGENTS.md, README.md e docs/plano_de_trabalho.md. Se precisar de detalhes de uma decisão, consulte o DECISOES.md.
Me explique, em até 10 linhas:
- qual é o problema da Vitaliza e o que o case pede;
- o que o grupo já fez e onde paramos;
- o que os professores pediram para mudar depois da entrega parcial e por quê.

PASSO 3 · QUEM SOU EU
Pergunte o meu nome. Os integrantes são: Charles, Felipe, Henrique, Mario e Pedro.

PASSO 4 · A MINHA PARTE
Com base no docs/plano_de_trabalho.md, me explique de forma didática:
1. Quais atividades são minhas, em que ordem, e de quem eu dependo ou quem depende de mim.
2. O problema que a minha parte resolve, com um exemplo concreto dos dados.
3. O trabalho que já existe sobre isso: abra os arquivos citados no plano e me mostre, em poucas linhas, o que cada um tem.
4. O que significa "pronto" para a minha parte.
5. Quem revisa o meu trabalho e de quem eu reviso.
6. Que slide do Board Deck a minha parte alimenta.

PASSO 5 · PREPARAR PARA COMEÇAR
- Se a minha parte exigir rodar código, confira se o ambiente Python está pronto (a pasta .venv com as bibliotecas do requirements.txt). Se não estiver, me ajude a criar, explicando cada passo.
- Crie o meu rascunho de trabalho (um branch) a partir da main, com o nome da minha frente (exemplo: frente-a-segmentacao, frente-b-exploracao, frente-c-regua, frente-d-deck, frente-e-modelo).
- Proponha o primeiro passo concreto da minha parte, pequeno, que eu consiga fazer hoje. Explique o que vamos fazer e espere eu concordar.

COMO REGISTRAR O MEU TRABALHO (lembre disso ao longo do trabalho)
- Os commits saem no meu nome. Me ajude a escrever a mensagem de cada commit com as minhas palavras: o que mudou e por quê.
- Quando eu tiver o primeiro avanço, me ajude a mandar o rascunho para o GitHub (push) e abrir um pedido de revisão (PR), mesmo incompleto, marcando o meu revisor.
- Toda decisão de método que mudar um número vai para o DECISOES.md, com a linha "Participantes: proposta <nome> · revisão <nome> · decidida em <PR ou reunião>".
- Quando eu for revisar o trabalho de um colega, me ajude a conferir pelo menos três números contra o resultado do código e a escrever um comentário no PR dizendo o que conferi.
```

---

## Dicas para trabalhar com a sua IA

- **Peça o porquê.** "Por que fazer assim? Qual a outra opção?" Você vai precisar explicar a sua parte na apresentação.
- **Peça para ver.** "Me mostra o arquivo", "me mostra as 5 primeiras linhas da tabela", "me mostra o gráfico". Ver o dado ajuda a entender o número.
- **Peça um exemplo.** "Me dá um exemplo de um assinante que caiu nesse grupo." Um caso concreto explica mais que uma média.
- **Confira antes de salvar.** Antes de cada commit, peça: "me mostra o que mudou e me explica cada mudança".
- **Escreva com as suas palavras.** Mensagens de commit, comentários de revisão e textos do deck: a IA sugere, você ajusta para a sua forma de dizer.
- **Se travar, pare e pergunte.** Conflito, erro estranho ou número que não bate: peça para a IA explicar o que aconteceu antes de tentar consertar. Se continuar travado, chame o grupo.
- **Pedaços pequenos.** Um commit por ideia ("separa quem parou de treinar") é mais fácil de revisar que um commit com tudo.
