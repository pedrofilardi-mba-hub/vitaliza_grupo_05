# Vitaliza: grupo 05

Trabalho do grupo 05 no Módulo 2 do MBA em IA e Dados para Negócios (Inteli). O case é o da **Vitaliza**, um app de treino por assinatura que está perdendo assinantes. O objetivo é descobrir quem vai sair, em quem vale a pena agir, com qual mensagem e quanto isso rende.

> **Começando agora ou voltando ao projeto?** Abra o [docs/COMECE_AQUI.md](docs/COMECE_AQUI.md): ele tem um prompt para a sua IA baixar a versão atual e explicar a sua parte. O que falta fazer, em que ordem e quem cuida de cada parte está no [docs/plano_de_trabalho.md](docs/plano_de_trabalho.md).

O contexto completo e as regras do projeto estão no [AGENTS.md](AGENTS.md). As decisões do grupo estão no [DECISOES.md](DECISOES.md).

## Como começar (uma vez só)

> **Primeira vez com Git e Python?** Siga o guia [docs/CONFIGURAR_MAQUINA.md](docs/CONFIGURAR_MAQUINA.md). Ele traz um prompt pronto para a sua IA fazer a configuração com você, seja ela uma IA que mexe no computador (Claude Code, Codex, Cursor) ou um chat no navegador (ChatGPT, Claude, Gemini). Os passos abaixo são a versão curta, para quem prefere fazer à mão.

Você precisa ter instalados o [Git](https://git-scm.com/downloads) e o [Python 3.12](https://www.python.org/downloads/).

**1. Baixe o repositório** para o seu computador:

```
git clone https://github.com/pedrofilardi-mba-hub/vitaliza_grupo_05.git
cd vitaliza_grupo_05
```

**2. Copie os arquivos do case (só se for refazer a limpeza ou ler os mapas de calor).** Eles não ficam no GitHub porque são o material original do curso. Para trabalhar com a base tratada, pule para o passo 3.

- **Os dados** vão para `dados/brutos/`. **Tire o número do fim do nome**: `usuarios_9730.csv` vira `usuarios.csv`, `atividades_9938.parquet` vira `atividades.parquet`, e assim por diante. O código do grupo usa os nomes sem número.
- **Os mapas de calor** vão para `dados/brutos/heatmap/`. Descompacte os dois zips ali: devem surgir as pastas `2026-07-31/` (12.431 imagens) e `2026-09-30/` (13.047 imagens).
- **Os PDFs** (enunciado e dicionário de dados) vão para `docs/case/`.

**3. Crie o ambiente Python e instale as bibliotecas.** O ambiente é uma pasta `.venv` com as bibliotecas do projeto, separada do resto do computador.

Windows:
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Mac ou Linux:
```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**4. A base tratada já vem pronta** em `dados/processados/` (D-066): as tabelas limpas, a base integrada e as fotos da base usadas pelo modelo. Não é preciso rodar nada para começar.

Só se uma decisão de limpeza mudar, recrie a base com os scripts abaixo e confira em `saidas/limpeza_conferencia.md` se os números batem. A base nova entra no repositório por PR, com revisão de um colega.

```
python src/limpeza.py
python src/base_integrada.py
```

**5. Abra os notebooks:**
```
jupyter lab
```

Nas próximas vezes, basta ativar o ambiente (a segunda linha do passo 3) e rodar `jupyter lab`.

## No dia a dia

- **Ninguém grava direto na `main`.** Cada frente de trabalho tem o seu branch (por exemplo, `frente-a-segmentacao`).
- **Antes de começar:** atualize a `main` (`git pull`) e crie ou atualize o seu branch a partir dela.
- **Para subir o seu trabalho:** grave no seu branch (`git add`, `git commit`, `git push`) e abra um PR no GitHub. Abra cedo, mesmo incompleto, como rascunho.
- **Revisão:** cada PR é revisado por outro integrante, que confere os números contra a saída do código e comenta no PR. Ninguém junta o próprio PR.
- **Decisões:** cada decisão nova no `DECISOES.md` traz a linha `Participantes:` (quem propôs, quem revisou e onde foi decidido: PR ou reunião).
- **Trabalhe nos seus próprios arquivos.** Duas pessoas editando o mesmo notebook geram conflitos difíceis de resolver.
- **Chaves de API** (para a IA generativa) vão num arquivo `.env` na raiz do projeto. Ele nunca sobe para o GitHub.

## O app e a API (atividade 4.5)

Os dois mostram o mesmo resultado para cada assinante ativo em 30/09/2026: **o risco de sair, o que fazer e o que dizer**. As regras ficam num lugar só, `src/servico.py`, e o app e a API usam esse mesmo arquivo.

**O app** é para pessoas. Você escolhe um assinante e vê o risco, a ação e o texto, do jeito que a pessoa receberia. Para abrir, com o ambiente ativado:

```
marimo run app\app.py
```

Sem chave de API, o app mostra o texto já aprovado pelo revisor. Com a chave no `.env` (`ANTHROPIC_API_KEY=...`), o botão verde pede à IA um texto novo, por cerca de R$ 0,40.

**A API** é para outros sistemas, como o CRM e o disparador. Ela não está publicada; roda na sua máquina:

```
uvicorn api.main:app --port 8000
```

Ela exige uma chave de acesso: copie `.env.exemplo` para `.env` e preencha `VITALIZA_API_CHAVE`. A documentação interativa abre em http://localhost:8000/docs; clique em **Authorize** e cole a chave. O guia completo, com exemplos, erros, segurança e o caminho para publicar, está em `docs/api.md`. Os testes rodam com `python -m pytest tests`.

## Índice: o que existe e para que serve

Cada assunto tem um lugar só; os outros documentos apontam para ele.

| Documento | Para que serve |
|---|---|
| [AGENTS.md](AGENTS.md) | Regras do projeto e dos dados, para pessoas e para as IAs do grupo |
| [DECISOES.md](DECISOES.md) | Todas as decisões de método, com contexto, motivo, efeito na contagem e participantes |
| [docs/painel.html](docs/painel.html) | Painel de análise: raio-x da base, segmentação, personas, churn, campanha, modelo e régua. Gerado por `src/painel_dados.py` a partir de `docs/painel_modelo.html` (edite o modelo, nunca o `painel.html`) |
| [notebooks/eda_segmentacao.ipynb](notebooks/eda_segmentacao.ipynb) | Notebook de exploração e segmentação, gerado por `src/notebook_eda.py` |
| [docs/personas.md](docs/personas.md) | As 4 personas e o grupo à parte dos Parados |
| [docs/COMECE_AQUI.md](docs/COMECE_AQUI.md) · [docs/plano_de_trabalho.md](docs/plano_de_trabalho.md) | Como começar no projeto com a sua IA, e a divisão do trabalho por pessoa |
| [docs/do_dado_ao_modelo.md](docs/do_dado_ao_modelo.md) | O passo a passo da segmentação ao modelo de churn, explicado com exemplos (`src/exemplo_modelo.py` roda o modelo com explicação na tela) |
| [docs/CONFIGURAR_MAQUINA.md](docs/CONFIGURAR_MAQUINA.md) | Como preparar o computador para rodar o projeto |
| [entrega/18-12/](entrega/18-12/) | A entrega final: o Board Deck e o resumo executivo |
| [entrega/15-11/](entrega/15-11/) | O que foi entregue na parcial (relatório e mini deck). A versão do repositório entregue está marcada como `entrega-parcial-2026-11-07` |
| `saidas/qualidade/` | Avaliação de qualidade de cada um dos 12 arquivos do data room |
| [saidas/limpeza_conferencia.md](saidas/limpeza_conferencia.md) | Conferência dos números da limpeza contra o enunciado |
| [saidas/base_integrada.md](saidas/base_integrada.md) | A base integrada no corte de 30/09/2026 |
| [saidas/dimensoes_leitura.md](saidas/dimensoes_leitura.md) · [saidas/motivos_leitura.md](saidas/motivos_leitura.md) | O que separa quem sai e por que as pessoas desligam a renovação |
| [saidas/clusters_cenarios.md](saidas/clusters_cenarios.md) · [saidas/clusters.md](saidas/clusters.md) | Os cenários de K-means testados, os 5 grupos escolhidos e os Parados (D-070) |
| [saidas/campanha_ago26.md](saidas/campanha_ago26.md) | O efeito de cada mensagem da campanha de 10/08 contra o grupo controle |
| [saidas/features_mapas.md](saidas/features_mapas.md) | As medidas e os grupos dos mapas de calor |
| [saidas/modelo_churn.md](saidas/modelo_churn.md) | O modelo de churn: teste no tempo, no grupo controle, e a nota de 30/09 |
| [saidas/nota_corte.md](saidas/nota_corte.md) | A nota de corte: em quem agir e quem recebe WhatsApp (D-069) |
| [saidas/caminho_ab.md](saidas/caminho_ab.md) | O caminho A × B: régua barata para muitos contra contato caro para poucos |
| [docs/playbook_regua.md](docs/playbook_regua.md) | A régua de contato: uma linha por segmento, com canal, oferta, custo e como medir (D-068) |
| [docs/plano_10_semanas.md](docs/plano_10_semanas.md) | O plano de 10 semanas, com os pontos de decisão escritos antes (D-072) |
| [docs/roteiro_mensagem.md](docs/roteiro_mensagem.md) · [saidas/custo_ia.md](saidas/custo_ia.md) | O roteiro da mensagem escrita pela IA e o custo dela (D-074) |
| [docs/validacao_e_premissas.md](docs/validacao_e_premissas.md) | Como o modelo foi validado, as premissas das contas de retorno e a reconciliação das bases (WhatsApp, 6,6%, 920) |
| [docs/api.md](docs/api.md) | O guia da API, com exemplos, erros e segurança |

## Pastas

| Pasta | O que vai nela |
|---|---|
| `dados/brutos/` | Dados do case, como vieram. Não alterar e não sobe para o GitHub |
| `dados/processados/` | Dados limpos, gerados pelos scripts |
| `src/` | Código reutilizável (funções de limpeza, modelos) |
| `notebooks/` | Análises |
| `saidas/` | Gráficos, tabelas e resultados finais |
| `docs/` | Documentação e material de entrega |
