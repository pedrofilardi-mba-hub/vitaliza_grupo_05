# Board Deck · entrega final de 18/12/2026

Atividades 3.5, 5.1 e 5.2 · dono: Felipe · revisor: Pedro (e cada colega conferiu o slide da sua parte). Números conferidos contra as fontes na atividade 5.3 (Henrique).

- **Deck:** `board_deck_vitaliza.pdf` (6 slides).
- **Resumo executivo:** `resumo_executivo.md` (2 páginas, atividade 5.2).
- **Validação do modelo, premissas do retorno e reconciliação dos números:** `docs/validacao_e_premissas.md`, com o texto sugerido para ajustar os slides 1, 4 e 6.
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

## Contas feitas para o deck

Conferidas na atividade 5.3, com a fonte de cada uma:

- **924 saídas por mês:** média de jan a set/2026 em `saidas/painel_dados.json` (`churn_mensal`); a taxa do período é 6,6%, a do case.
- **R$ 27 mil por mês de receita perdida:** 6,6% × R$ 409.925 de receita mensal líquida estimada (`segmento.mrr_total`). Com o faturamento líquido de setembro (R$ 436 mil), a conta daria cerca de R$ 29 mil; usamos a estimativa por preço de tabela.
- **R$ 109 mil por mês para repor quem sai:** 924 × R$ 118 de CAC (enunciado do case).

## Conferência dos números (atividade 5.3)

- **Feita por:** Henrique, contra os arquivos de origem, e Pedro, no PR nº 16. Foram achados e corrigidos 4 pontos (decisão do WhatsApp na semana 9, custo da IA de R$ 38 a R$ 66 por mês, título do slide 5 e 1.017 pessoas no teste de resgate) e aceitas 2 sugestões (34,5% dos Parados já desligaram a renovação; os R$ 600 de diferença entre os retornos são o WhatsApp).
- **Saída dos Intensos:** 17,9% no notebook (grupo antigo, antes dos Parados) e 18,6% em `saidas/clusters.md` (depois da D-070). Vale 18,6%, como diz a D-070. O deck usa o atleta (Intensos e Longões), a 17,8%.
- **Decisões:** D-070, D-071 e D-073 estão como "aceita" no `DECISOES.md`.

## Limites

- O efeito do desafio vem de uma campanha só (10/08); o do WhatsApp e do atendimento nunca foi medido.
- O modelo acerta cerca de 1 em cada 5 de quem sai e precisa ser medido todo mês.
- Os valores em reais dependem da máquina em que o modelo roda; valem os registrados em `saidas/regua_contato.json` (D-068).
