# Board Deck · entrega final de 18/12/2026

Atividades 3.5 e 5.1 · dono: Felipe · revisor: Pedro (e cada colega confere o slide da sua parte).

- **Arquivo:** `board_deck_vitaliza.pdf` (6 slides e um apêndice de trabalho que sai da versão entregue).
- **Versão editável:** https://claude.ai/artifact/UNNnmPDoQaCqaa8tFraNiY

## De onde vem cada slide

| Slide | Pergunta | Fonte dos números |
|---|---|---|
| 1 · Diagnóstico | O que está acontecendo com a Vitaliza? | `saidas/painel_dados.json` (churn de 2026, receita mensal), `notebooks/eda_segmentacao.ipynb` (seção 2.2), enunciado (CAC) |
| 2 · Quem cancela | Quem são os assinantes e quem sai mais | `docs/personas.md`, `saidas/personas.json`, `saidas/clusters.md` (D-070, D-073) |
| 3 · Caminho A × B | As duas opções, o que cada uma ganha e arrisca | `saidas/caminho_ab.md` (atividade 4.1), `saidas/regua_contato.json` (D-067, D-068) |
| 4 · Recomendação | Qual caminho, a partir de qual nota, e os marcos | `saidas/nota_corte.md` (D-069), `docs/plano_10_semanas.md` (D-072) |
| 5 · Plano de ação | Em quem agir, com qual mensagem, quanto custa e quanto rende | `docs/playbook_regua.md` (D-068, D-069), `saidas/custo_ia.md`, `docs/plano_10_semanas.md` |
| 6 · Riscos | O que pode dar errado, o plano B e a LGPD | `docs/plano_10_semanas.md` (plano B), `saidas/modelo_churn.md`, `docs/painel.html` (LGPD) |

## Contas feitas para o deck (precisam de revisão)

- **924 saídas por mês:** média de jan a set/2026 em `saidas/painel_dados.json` (`churn_mensal`); a taxa do período é 6,6%, a do case.
- **R$ 27 mil por mês de receita perdida:** 6,6% × R$ 409.925 de receita mensal líquida estimada (`segmento.mrr_total`).
- **R$ 109 mil por mês para repor quem sai:** 924 × R$ 118 de CAC.

## Pendências antes da entrega

- D-070 e D-071 seguem como "proposta" no `DECISOES.md`, mas já estão na main (Mario).
- `docs/personas.md`, linha 3, ainda diz "D-073, proposta" (Mario).
- Saída dos Intensos: 17,9% no notebook e 18,6% em `saidas/clusters.md` (Charles).
- Conferir cada número do deck contra a fonte (atividade 5.3, Henrique).
