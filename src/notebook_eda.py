"""Monta e executa o notebook de EDA da entrega de 15/11 (notebooks/eda_segmentacao.ipynb).

O notebook não recalcula nada à mão: chama os mesmos scripts de src/ que geram o painel e os relatórios
(raio_x, clusters_cenarios, clusters, personas), para que todos os números batam. Cada gráfico vem com
um texto antes ("o que vamos ver") e depois ("o que isso diz para o negócio"). Nenhum dado pessoal é exibido.

Uso, da raiz do projeto (depois de rodar os scripts de src/ na ordem do README):
    .venv\\Scripts\\python.exe src\\notebook_eda.py
"""
from pathlib import Path

import nbformat as nbf
from nbclient import NotebookClient

RAIZ = Path(__file__).resolve().parents[1]
SAIDA = RAIZ / 'notebooks' / 'eda_segmentacao.ipynb'

md = nbf.v4.new_markdown_cell
code = nbf.v4.new_code_cell

C = [
    md("""# Vitaliza · Análise exploratória e segmentação da base
**Grupo 05 · MBA em IA e Dados para Negócios (Inteli) · Módulo 2 · entrega de 15/11/2026**

Este caderno refaz, a partir do código do projeto, a análise que sustenta o relatório de segmentação:

1. **A base**: quantos são os assinantes e como chegamos a eles (e por que são 64.829 contas, não 64.948).
2. **Raio-x**: centro, dispersão, extremos e correlações das principais variáveis.
3. **As 5 variáveis da segmentação**: um histograma de cada uma, na janela usada hoje pelos grupos (opção A), mais uma prévia do % ao ar livre em 3 meses (opção B).
4. **Perfil × perfil**: cruzamentos entre atributos dos assinantes, antes de cruzar com a saída.
5. **D-029**: o resumo mensal conta ~70% dos treinos — testamos se a diferença são os treinos de relógio.
6. **A escolha da segmentação**: os cenários de K-means comparados.
7. **Os grupos**: quem são, quanto valem e quanto costumam sair. Quem não treinou nos 3 meses antes do corte forma o grupo **Parados**, separado antes do K-means (D-070).
8. **As 4 personas**: os números de cada uma.

Os números vêm dos mesmos scripts que geram o painel (`src/`). Os dados são fictícios, gerados para o curso; nenhum dado pessoal (e-mail, data de nascimento) aparece aqui.

**Como rodar:** com o projeto atualizado e a pasta `dados/processados` montada (passo a passo no README), abra este arquivo no Jupyter e use *Run All*."""),
    code("""import sys, json, warnings
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
warnings.filterwarnings('ignore')
RAIZ = Path.cwd().parent if Path.cwd().name == 'notebooks' else Path.cwd()
sys.path.insert(0, str(RAIZ / 'src'))
PROC, SAIDAS = RAIZ / 'dados' / 'processados', RAIZ / 'saidas'
pd.set_option('display.width', 160); pd.set_option('display.max_columns', 20)
plt.rcParams.update({'figure.figsize': (9, 4.2), 'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True, 'grid.alpha': .3, 'font.size': 11})
pct = lambda v: f'{v:.1%}'.replace('.', ',')
print('Pastas do projeto encontradas:', PROC.exists() and SAIDAS.exists())"""),

    md("""## 1. A base: do cadastro ao assinante ativo

**O que vamos ver:** cada etapa do funil é uma população diferente. A segmentação usa a base de **assinantes pagantes ativos em 30/09/2026**, o corte do case."""),
    code("""import raio_x
RX = raio_x.montar()          # mesmo cálculo da aba "Raio-x" do painel
funil = pd.DataFrame(RX['funil'])
display(funil)
ax = funil.iloc[::-1].plot.barh(x='etapa', y='n', legend=False, color='#2f6fb3')
ax.set_xlabel('pessoas'); ax.set_ylabel(''); ax.set_title('Do cadastro ao assinante ativo')
for i, v in enumerate(funil.n.iloc[::-1]): ax.text(v, i, f' {v:,}'.replace(',', '.'), va='center')
plt.tight_layout(); plt.show()"""),
    md("""**Para o negócio:** das ~65 mil contas, só **14.753** pagam hoje, o número do enunciado. Cerca de 2.250 delas já desligaram a renovação; elas entram no retrato da base, mas seguem uma regra à parte no modelo de churn (D-052)."""),

    md("""## 2. Raio-x: centro, dispersão e extremos

**O que vamos ver:** os cinco números (mínimo, quartis, máximo), a média e o coeficiente de variação das principais variáveis. Quando a média fica bem acima da mediana, alguns valores muito altos puxam a média (cauda à direita)."""),
    code("""est = pd.DataFrame(RX['estatisticas']).set_index('variavel')
display(est.round(2))"""),
    md("""**Para o negócio:** "dias desde o último treino" tem mediana baixa e média alta: a maioria treina toda semana, mas uma minoria parou há meses. Por isso, nas variáveis com cauda longa, a mediana descreve melhor o assinante típico, e o K-means precisa da variável transformada (log ou teto)."""),

    md("""### Correlação entre as variáveis de uso

**O que vamos ver:** a correlação de Pearson (de −1 a +1) mostra quais variáveis andam juntas. Duas variáveis muito correlacionadas dizem quase a mesma coisa e, se entrassem juntas no K-means, contariam em dobro."""),
    code("""cor = pd.DataFrame(RX['correlacao']['matriz'], index=RX['correlacao']['nomes'], columns=RX['correlacao']['nomes'])
fig, ax = plt.subplots(figsize=(8, 6.5))
im = ax.imshow(cor.values, cmap='RdBu_r', vmin=-1, vmax=1)
ax.set_xticks(range(len(cor)), cor.columns, rotation=60, ha='right'); ax.set_yticks(range(len(cor)), cor.index)
for i in range(len(cor)):
    for j in range(len(cor)):
        ax.text(j, i, f'{cor.values[i, j]:.2f}'.replace('.', ','), ha='center', va='center', fontsize=8)
ax.grid(False); fig.colorbar(im, shrink=.7); ax.set_title('Correlação de Pearson'); plt.tight_layout(); plt.show()"""),
    md("""**Para o negócio:** treinos, minutos, semanas ativas e aberturas do app formam um bloco: "quanto a pessoa usa". Idade quase não se correlaciona com nada. Para a segmentação, escolhemos **uma** variável de cada bloco."""),

    md("""## 2.1 As 5 variáveis da segmentação (opção A)

**O que vamos ver:** a distribuição de cada uma das 5 variáveis usadas pelo K-means (D-054), calculadas pela mesma função `montar_base` da segmentação. Assim, o que o gráfico mostra é o que o algoritmo "vê".

Janelas da **opção A** (a que bate com os grupos de hoje):
- tempo de casa e seguidores: retrato em 30/09;
- treinos por semana e minutos por treino: jul–set/2026 (3 meses);
- % ao ar livre: jan–set/2026.

Um histograma mostra a "forma" da variável: quantos assinantes caem em cada faixa. A média sozinha esconde isso."""),
    code("""from clusters_cenarios import montar_base
B = montar_base()   # mesmas 5 variáveis da segmentação (opção A)
print(f'Assinantes na base: {len(B):,}'.replace(',', '.'))

# % ao ar livre em jul–set: PREVIEW (opção B). Não entra nos grupos de hoje.
# A decisão de igualar as janelas é da frente de segmentação (Mario). O deck só usa o número decidido.
at = pd.read_parquet(PROC / 'atividades.parquet', columns=['user_id', 'inicio', 'modalidade'])
at3 = at[(at.inicio >= '2026-07-01') & (at.inicio < '2026-10-01')]
tot3 = at3.groupby('user_id').size()
ar3 = at3[at3.modalidade == 'ar_livre'].groupby('user_id').size()
B = B.copy()
B['pct_ar_livre_3m_preview'] = B.user_id.map(ar3).fillna(0) / B.user_id.map(tot3)

fig, axs = plt.subplots(2, 3, figsize=(12, 7.2))
axs = axs.ravel()

def hist_num(ax, s, bins, titulo, xlabel, fmt=lambda v: f'{v:.0f}'):
    v = s.dropna()
    ax.hist(v, bins=bins, color='#2f6fb3', edgecolor='white')
    med = v.median()
    ax.axvline(med, color='#c0392b', ls='--', lw=1.5)
    ax.set_title(titulo, fontsize=11)
    ax.set_xlabel(xlabel)
    ax.set_ylabel('assinantes')
    ax.text(0.98, 0.92, f'mediana {fmt(med)}\\nsem dado: {s.isna().sum():,}'.replace(',', '.'),
            transform=ax.transAxes, ha='right', va='top', fontsize=9,
            bbox=dict(boxstyle='round', facecolor='white', alpha=.85, edgecolor='#ccc'))

hist_num(axs[0], B.tempo_casa_meses, [0, 1, 2, 3, 6, 9, 12, 18, 24, 36, 80],
         'Tempo de casa', 'meses', lambda v: f'{v:.1f}'.replace('.', ','))
hist_num(axs[1], B.treinos_semana, [0, .5, 1, 1.5, 2, 3, 4, 6, 8, 14],
         'Treinos por semana (jul–set)', 'treinos / semana', lambda v: f'{v:.2f}'.replace('.', ','))
hist_num(axs[2], B.min_por_treino, [0, 20, 30, 40, 50, 60, 80, 120, 200],
         'Minutos por treino (jul–set)', 'minutos', lambda v: f'{v:.0f}')
hist_num(axs[3], B.pct_ar_livre_2026 * 100, [0, 10, 20, 40, 60, 80, 90, 100],
         '% ao ar livre (jan–set) · opção A', '% dos treinos', lambda v: f'{v:.0f}%')
hist_num(axs[4], B.seguidores.clip(upper=8), np.arange(-0.5, 9, 1),
         'Seguidores na rede', 'seguidores (8+ no último)', lambda v: f'{v:.0f}')
axs[5].axis('off')
axs[5].text(0.05, 0.7, 'Fonte: montar_base()\\n(opção A = janelas da D-054).\\n\\nA linha vermelha pontilhada\\né a mediana.',
            fontsize=11, va='top', family='monospace')
fig.suptitle('As 5 variáveis da segmentação · opção A (bate com os grupos de hoje)', fontsize=13, y=1.01)
plt.tight_layout(); plt.show()

resumo = pd.DataFrame({
    'variável': ['Tempo de casa', 'Treinos / semana', 'Minutos / treino', '% ao ar livre (A)', 'Seguidores'],
    'janela': ['até 30/09', 'jul–set', 'jul–set', 'jan–set', '30/09'],
    'mediana': [B.tempo_casa_meses.median(), B.treinos_semana.median(), B.min_por_treino.median(),
                B.pct_ar_livre_2026.median(), B.seguidores.median()],
    'quartil 1': [B.tempo_casa_meses.quantile(.25), B.treinos_semana.quantile(.25), B.min_por_treino.quantile(.25),
                  B.pct_ar_livre_2026.quantile(.25), B.seguidores.quantile(.25)],
    'sem dado': [B.tempo_casa_meses.isna().sum(), B.treinos_semana.isna().sum(), B.min_por_treino.isna().sum(),
                 B.pct_ar_livre_2026.isna().sum(), B.seguidores.isna().sum()],
})
display(resumo.round(2))"""),
    md("""**Para o negócio:** a mediana sozinha não conta a história. O **% ao ar livre** tem mediana de 75%, mas o 1º quartil fica em 16%: cerca de 1 em cada 4 assinantes treina quase só em casa. Os **737 sem minutos por treino** são quem não treinou em jul–set; a segmentação de hoje preenche esses buracos com a mediana (43 minutos), e é isso que os professores pediram para corrigir. Os **seguidores** se concentram em 0, 1 e 2: a maioria quase não tem rede no app."""),

    md("""### Prévia: e se o % ao ar livre também usasse 3 meses? (opção B)

**O que vamos ver:** o mesmo assinante, com o % ao ar livre em **jan–set (opção A)** e em **jul–set (opção B)**. A decisão **D-071** manteve a opção A: o % ao ar livre da segmentação continua em jan–set. A opção B fica aqui como a alternativa que foi medida e não entrou nos grupos nem no Board Deck.

Atenção: em 3 meses, quem não treinou sobe de 176 para 737 "sem dado". São os mesmos assinantes "parados" que a correção da segmentação precisa tratar à parte."""),
    code("""a = B.pct_ar_livre_2026
b = B.pct_ar_livre_3m_preview
dif = (b - a).abs()

fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
axs[0].hist(a.dropna() * 100, bins=[0, 10, 20, 40, 60, 80, 90, 100], color='#2f6fb3', alpha=.75,
            edgecolor='white', label='A · jan–set (grupos de hoje)')
axs[0].hist(b.dropna() * 100, bins=[0, 10, 20, 40, 60, 80, 90, 100], color='#e67e22', alpha=.55,
            edgecolor='white', label='B · jul–set (PREVIEW)')
axs[0].axvline(a.median() * 100, color='#2f6fb3', ls='--', lw=1.5)
axs[0].axvline(b.median() * 100, color='#e67e22', ls='--', lw=1.5)
axs[0].set_xlabel('% dos treinos ao ar livre'); axs[0].set_ylabel('assinantes')
axs[0].set_title('% ao ar livre: opção A × prévia B'); axs[0].legend(fontsize=9)

axs[1].hist((dif.dropna() * 100), bins=[0, 5, 10, 20, 30, 50, 100], color='#7f8c8d', edgecolor='white')
axs[1].set_xlabel('|B − A| em pontos percentuais'); axs[1].set_ylabel('assinantes')
axs[1].set_title('Quanto cada assinante muda ao trocar a janela')
plt.tight_layout(); plt.show()

comp = pd.DataFrame({
    'versão': ['A · jan–set (oficial hoje)', 'B · jul–set (PREVIEW)'],
    'mediana': [a.median(), b.median()],
    'quartil 1': [a.quantile(.25), b.quantile(.25)],
    'sem dado': [a.isna().sum(), b.isna().sum()],
    '% abaixo de 16%': [(a < .16).mean(), (b < .16).mean()],
})
print(f'Assinantes que mudam mais de 20 p.p.: {(dif > .2).sum():,}'.replace(',', '.'))
print('Status da opção B: alternativa medida e não adotada (D-071 manteve a opção A).')
display(comp.round(3))"""),
    md("""**Para o negócio (e para a decisão do Mario):** a forma geral quase não muda (mediana 75% → 72%; 1º quartil 16% → 17%). O que muda de verdade é o buraco: **sem dado sobe de 176 para 737**, e **565 assinantes** trocam mais de 20 pontos percentuais. A prévia B deixa claro que "igualar as janelas" e "tratar quem parou de treinar" são a mesma conversa. A **D-071** ficou com a **opção A**: o número do deck continua sendo o de jan–set."""),

    md("""## 2.2 Perfil × perfil (antes de cruzar com a saída)

**O que vamos ver:** os professores pediram para cruzar o perfil dos assinantes **entre si**, não só com quem cancela. Dois cruzamentos:
1. **plano × modalidade de treino** (rua, vídeo ou sem treino em 2026);
2. **canal de aquisição × ritmo de uso** (treinos por semana em jul–set).

Cada linha soma 100%: mostra a composição dentro de cada plano ou canal."""),
    code("""# Modalidade dominante em 2026 (mais treinos: ar livre ou vídeo). Sem treino = sem linha em atividades.
at_mod = pd.read_parquet(PROC / 'atividades.parquet', columns=['user_id', 'inicio', 'modalidade'])
at_mod = at_mod[at_mod.inicio >= '2026-01-01']
dom = at_mod.groupby(['user_id', 'modalidade']).size().unstack(fill_value=0)
dom['modalidade'] = np.where(dom.get('ar_livre', 0) >= dom.get('video', 0), 'rua (ar livre)', 'vídeo (casa)')
BB = B.copy()
BB = BB.merge(dom[['modalidade']], left_on='user_id', right_index=True, how='left')
BB['modalidade'] = BB['modalidade'].fillna('sem treino em 2026')
BB['uso_semana'] = pd.cut(BB.treinos_semana, [-0.01, 1, 2, 3, 100],
                          labels=['menos de 1×', '1 a 2×', '2 a 3×', 'mais de 3×'])

fig, axs = plt.subplots(1, 2, figsize=(12, 4.4))
# 1) plano × modalidade
ct1 = pd.crosstab(BB.plano, BB.modalidade, normalize='index').reindex(columns=['rua (ar livre)', 'vídeo (casa)', 'sem treino em 2026'])
ct1.plot.bar(stacked=True, ax=axs[0], color=['#2f6fb3', '#e67e22', '#95a5a6'], rot=0)
axs[0].yaxis.set_major_formatter(lambda v, _: f'{v:.0%}')
axs[0].set_title('Plano × modalidade de treino'); axs[0].set_xlabel(''); axs[0].legend(fontsize=8, loc='lower right')
# 2) canal × uso
ordem_canal = BB.canal_aquisicao.value_counts().index.tolist()
ct2 = pd.crosstab(BB.canal_aquisicao, BB.uso_semana, normalize='index').reindex(ordem_canal)
ct2.plot.barh(stacked=True, ax=axs[1], color=['#c0392b', '#e67e22', '#f1c40f', '#27ae60'])
axs[1].xaxis.set_major_formatter(lambda v, _: f'{v:.0%}')
axs[1].set_title('Canal de aquisição × treinos/semana (jul–set)'); axs[1].set_ylabel('')
axs[1].legend(fontsize=8, loc='lower right', title='ritmo')
plt.tight_layout(); plt.show()
display(ct1.map(pct))
display(ct2.map(pct))
print('Base: 14.753 assinantes ativos em 30/09. Modalidade = a que teve mais treinos em 2026.')"""),
    md("""**Para o negócio:** mensais e anuais treinam de forma parecida — os dois grupos são maioria de rua —, mas o mensal tem um pouco mais de vídeo (casa). Nos canais, a mistura de ritmo de uso é parecida: nenhum canal entrega só "intensos" ou só "parados". Ou seja, **canal não define o hábito**; o que muda o hábito aparece depois, no comportamento de treino (as 5 variáveis da seção 2.1)."""),

    md("""## 2.3 Por que a base tem 64.829 contas (e não 64.948)?

**O que vamos ver:** o enunciado fala em cerca de 64.948 contas. Na cópia processada ficaram **64.829**. A diferença são **119 contas** removidas pela **D-021**: cadastro com data depois do corte (01/10/2026), sem evento, assinatura ou onboarding — contas "do futuro", impossíveis na linha do tempo do case."""),
    code("""usu = pd.read_parquet(PROC / 'usuarios.parquet')
n = len(usu)
print(f'Contas na cópia processada (usuarios.parquet): {n:,}'.replace(',', '.'))
print('Referência do enunciado / data room: 64.948')
print(f'Diferença: {64948 - n} contas')
print('Motivo (D-021): removidas 119 contas com data_cadastro depois do corte (out/2026 a abr/2027),')
print('sem nenhum evento, assinatura ou onboarding. Os arquivos brutos não mudam.')
assert n == 64829, n
funil = pd.DataFrame([
    {'etapa': 'Contas no data room (enunciado)', 'n': 64948},
    {'etapa': '− contas com cadastro após o corte (D-021)', 'n': -119},
    {'etapa': '= Contas na base processada', 'n': 64829},
    {'etapa': '… das quais pagantes ativos em 30/09', 'n': 14753},
])
display(funil)"""),
    md("""**Para o negócio:** os **14.753** assinantes do case não mudam. A diferença 64.948 → 64.829 é só limpeza de cadastros inválidos depois do corte. Quem apresentar o funil deve usar **64.829** como total de contas processadas e citar a D-021."""),

    md("""## 2.4 D-029: a diferença de ~70% são treinos de relógio?

**O que vamos ver:** em 2026, o resumo mensal (`uso_mensal`) conta cerca de **70%** dos treinos do detalhe (`atividades`). Hipótese do plano: essa diferença são os treinos gravados pelo **relógio** (Garmin e Apple Health), e o resumo conta só o **app**.

Teste: em cada mês de 2026, comparamos o total do resumo com (a) todos os treinos do detalhe e (b) só os treinos com origem `app`."""),
    code("""uso = pd.read_parquet(PROC / 'uso_mensal.parquet')
at_o = pd.read_parquet(PROC / 'atividades.parquet', columns=['user_id', 'inicio', 'origem'])
at_o['mes'] = at_o.inicio.dt.strftime('%Y-%m')
meses = [f'2026-{m:02d}' for m in range(1, 10)]
linhas = []
for mes in meses:
    u = uso[(uso.mes == mes) & (uso.assinante_no_mes)]
    a = at_o[(at_o.mes == mes) & at_o.user_id.isin(u.user_id)]
    resumo, detalhe = int(u.atividades.sum()), len(a)
    app = int((a.origem == 'app').sum())
    relogio = int(a.origem.isin(['garmin', 'apple_health']).sum())
    linhas.append({'mês': mes, 'resumo': resumo, 'detalhe': detalhe, 'só app': app, 'relógio': relogio,
                   'resumo ÷ detalhe': resumo / detalhe, 'resumo ÷ app': resumo / app, 'app ÷ detalhe': app / detalhe})
T = pd.DataFrame(linhas)
display(T.style.format({'resumo ÷ detalhe': '{:.1%}', 'resumo ÷ app': '{:.1%}', 'app ÷ detalhe': '{:.1%}',
                        'resumo': '{:,.0f}', 'detalhe': '{:,.0f}', 'só app': '{:,.0f}', 'relógio': '{:,.0f}'}))

fig, ax = plt.subplots(figsize=(9, 4))
x = np.arange(len(T))
ax.bar(x - .2, T['resumo ÷ detalhe'], .4, label='resumo ÷ detalhe (~70%)', color='#9aa5b1')
ax.bar(x + .2, T['resumo ÷ app'], .4, label='resumo ÷ só app (~99,6%)', color='#2f6fb3')
ax.axhline(1.0, color='k', ls='--', lw=1)
ax.set_xticks(x, [m[5:] for m in T['mês']])
ax.set_ylabel('razão'); ax.set_xlabel('mês de 2026')
ax.set_title('D-029: o resumo bate com o app, não com o total (app + relógio)')
ax.legend(fontsize=9); ax.set_ylim(0, 1.15); plt.tight_layout(); plt.show()
print('Média resumo÷detalhe: {:.1%} · média resumo÷app: {:.1%}'.format(T['resumo ÷ detalhe'].mean(), T['resumo ÷ app'].mean()))
print('Conclusão: sim — a diferença de ~30% são treinos de relógio (Garmin + Apple Health).')
print('Regra que já vale (D-029): em 2026, treinos/minutos/dias vêm do detalhe; o resumo vale para 2025 e para sessoes_app.')"""),
    md("""**Para o negócio:** o BI da empresa (resumo mensal) parece enxergar só o app. Quem treina no relógio sem abrir o app "some" do resumo. Por isso, **frequência e volume de treino em 2026 devem sair do detalhe** (`atividades`), como a D-029 já manda. O teste acima fecha a pergunta pendente do plano: a diferença de ~70% **é** o relógio."""),

    md("""## 3. A escolha da segmentação (D-054)

**O que vamos ver:** rodamos o K-means na base ativa de 30/09 com todas as combinações de 3 a 6 variáveis (42) e de 3 a 7 grupos: 210 rodadas. Cada rodada tem três notas:
- **silhueta**: quão separados estão os grupos (0 = misturados, 1 = bem separados);
- **menor grupo**: precisa ter pelo menos 5% da base;
- **estabilidade**: concordância com outra semente e com um modelo treinado em metade da base (mínimo de 0,80).

A base é **normalizada** antes de cada rodada (teto no percentil 99, log no tempo de casa, mediana nos faltantes e `StandardScaler`). Nenhuma informação de saída entra no cálculo."""),
    code("""cen = pd.read_csv(SAIDAS / 'clusters_cenarios.csv')     # gerado por src/clusters_cenarios.py
print(f"{cen.variaveis.nunique()} combinações · {len(cen)} rodadas · {cen.aceito.sum()} aceitas")
display(cen.sort_values('silhueta', ascending=False).drop_duplicates('n_vars')[['n_vars', 'variaveis', 'k', 'silhueta', 'menor_grupo', 'estavel']])
P = json.loads((SAIDAS / 'clusters_perfis.json').read_text(encoding='utf-8'))
fig, ax = plt.subplots()
for c in P['cenarios']:
    s = pd.DataFrame(c['silhueta_por_k'])
    nome = 'Cenário escolhido' if c['cenario'] == 'C' else 'Cenário ' + c['cenario']
    ax.plot(s.k, s.silhueta, marker='o', lw=3 if c['cenario'] == 'C' else 1.5, label=f"{nome} · {c['n_vars']} variáveis")
ax.set_xlabel('número de grupos'); ax.set_ylabel('silhueta'); ax.set_ylim(0); ax.legend(); ax.set_title('Silhueta dos 4 cenários levados ao grupo')
plt.tight_layout(); plt.show()"""),
    md("""**Para o negócio:** a silhueta cai quando entram mais variáveis, e o plano (0 ou 1) infla a silhueta dos cenários que o usam, porque divide a base em "mensal × anual", algo que já sabíamos. O grupo escolheu o **cenário escolhido** (5 variáveis de comportamento, sem o plano, 5 grupos): é o único que isola os novatos, é estável (0,95) e gera grupos que cabem numa frase. Processo completo em `saidas/clusters_cenarios.md` e na D-054."""),

    md("""## 4. Os grupos: 5 do K-means e os Parados

Antes do K-means, quem não treinou nenhuma vez nos 3 meses antes do corte (737 assinantes) vira o grupo **Parados**, por regra (D-070): sem treino não existe "minutos por treino". Os outros 14.016 formam os 5 grupos do K-means.

**O que vamos ver:** o "DNA" de cada grupo do K-means, ou seja, o centro do grupo nas 5 variáveis do cálculo, na escala padronizada (0 = média da base). Os Parados não aparecem neste gráfico porque não passaram pelo K-means."""),
    code("""S = json.loads((SAIDAS / 'clusters_final.json').read_text(encoding='utf-8'))   # gerado por src/clusters.py
G = pd.DataFrame(S['grupos']).set_index('nome')
GK = G[G.centro_z.notna()]   # os Parados (D-070) não passam pelo K-means
z = pd.DataFrame(GK.centro_z.tolist(), index=GK.index).rename(columns=S['nomes_vars'])
fig, ax = plt.subplots(figsize=(8, 3.6))
im = ax.imshow(z.values, cmap='RdYlGn', vmin=-2, vmax=2, aspect='auto')
ax.set_xticks(range(z.shape[1]), z.columns, rotation=20, ha='right'); ax.set_yticks(range(len(z)), z.index)
for i in range(z.shape[0]):
    for j in range(z.shape[1]):
        ax.text(j, i, f'{z.values[i, j]:+.2f}'.replace('.', ','), ha='center', va='center')
ax.grid(False); ax.set_title('Centro de cada grupo (0 = média da base)'); plt.tight_layout(); plt.show()
med = pd.DataFrame(G.mediana.tolist(), index=G.index)
med.insert(0, '% base', G.pct.map(pct)); med['% mensal'] = [pct(p['mensal']) for p in G.plano]
display(med)"""),
    md("""**Para o negócio:** cada grupo é marcado por uma ou duas variáveis. Os **novatos** se definem pelo pouco tempo de casa e pela falta de seguidores; o **treino em casa**, pelo % ao ar livre baixo; os **intensos**, pela frequência; os **longões**, pela duração do treino. A **rua no ritmo leve** é o "centro" da base: veterana, de rua, com frequência abaixo da média.

### O que ficou fora do cálculo muda entre os grupos?

**O que vamos ver:** plano, objetivo do cadastro e canal de aquisição **não** entraram no K-means. Se eles variam de forma coerente entre os grupos, é sinal de que os grupos são reais."""),
    code("""comp = pd.DataFrame({
    '% mensal': [p['mensal'] for p in G.plano],
    'objetivo: bem-estar': [o['bem_estar'] for o in G.objetivo],
    'objetivo: prova ou desempenho': [o['prova_com_prazo'] + o['desempenho'] for o in G.objetivo],
    'veio por influenciador': [c['influenciador'] for c in G.canal_aquisicao],
    'nível avançado': [n['avancado'] for n in G.nivel],
}, index=G.index)
ax = comp.plot.bar(figsize=(10, 4.2), rot=0); ax.yaxis.set_major_formatter(lambda v, _: f'{v:.0%}')
ax.set_title('Composição de cada grupo (variáveis fora do cálculo)'); ax.legend(ncol=3, fontsize=9); plt.tight_layout(); plt.show()"""),
    md("""**Para o negócio:** os novatos são mais mensais e o dobro dos outros veio por influenciador; o treino em casa concentra o objetivo de bem-estar; intensos e longões são os mais avançados e os mais focados em prova. Idade, sexo e relógio, por outro lado, são iguais em todos os grupos: a mensagem deve mudar por **comportamento**, não por perfil demográfico.

### Tamanho, valor e saída

**O que vamos ver:** a saída em 60 dias de cada grupo. Em 30/09 ainda não sabemos quem vai sair, então aplicamos **a mesma régua de 30/09** às variáveis montadas em **31/05/2026** e medimos quem desligou a renovação ou cancelou pelo site nos 60 dias seguintes (D-053), sem quem já tinha anunciado a saída (D-052). A saída **não** entrou na formação dos grupos; ela só os descreve."""),
    code("""H = pd.DataFrame(G.historico.tolist(), index=G.index)
base = S['historico']['taxa_base']
peso = pd.DataFrame({'% da base': G.pct, '% da receita mensal': [v['mrr_pct'] for v in G.valor], '% das saídas': H.pct_dos_desligamentos})
fig, axs = plt.subplots(1, 2, figsize=(12, 4.2))
peso.plot.bar(ax=axs[0], rot=15, color=['#9aa5b1', '#2f6fb3', '#c0392b']); axs[0].yaxis.set_major_formatter(lambda v, _: f'{v:.0%}'); axs[0].set_title('Quanto cada grupo pesa')
err = np.array([[t - lo for t, (lo, hi) in zip(H.taxa, H.ic95)], [hi - t for t, (lo, hi) in zip(H.taxa, H.ic95)]])
axs[1].bar(H.index, H.taxa, yerr=err, capsize=4, color=['#c0392b' if t > base else '#27ae60' for t in H.taxa])
axs[1].axhline(base, ls='--', color='k'); axs[1].text(4.4, base, f' média {pct(base)}', va='bottom', ha='right')
axs[1].yaxis.set_major_formatter(lambda v, _: f'{v:.0%}'); axs[1].set_title('Saída em 60 dias (31/05), com IC de 95%'); axs[1].tick_params(axis='x', rotation=15)
plt.tight_layout(); plt.show()
display(pd.DataFrame({'saída': H.taxa.map(pct), 'mensal': H.mensal_taxa.map(pct), 'anual': H.anual_taxa.map(pct), '% das saídas': H.pct_dos_desligamentos.map(pct), 'n (31/05)': H.n}))"""),
    md("""**Para o negócio:** a saída vai de **10,5%** (treino em casa) a **19,0%** (novatos), e os intervalos de confiança dos extremos não se tocam: a diferença é real. Os novatos são 20% da base e 28% das saídas. A surpresa são os **intensos** (18,6%): treinar muito não garante ficar. Os **Parados** parecem fiéis (10,7%), mas a conta não mostra que 34,5% deles (254) já tinham desligado a renovação em 30/09, e quem já desligou fica fora das contas de saída (D-052).

### O que pesa na saída dentro de cada grupo

**O que vamos ver:** dentro de cada grupo, a saída de quem tinha um sinal × a de quem não tinha (31/05). Cruzamento aponta suspeitos, não prova causa."""),
    code("""linhas = [{'grupo': n, 'sinal': d['sinal'], '% do grupo': pct(d['pct_grupo']), 'com o sinal': pct(d['taxa_com']), 'sem o sinal': pct(d['taxa_sem']),
           'diferença (p.p.)': round((d['taxa_com'] - d['taxa_sem']) * 100, 1)} for n, g in G.iterrows() for d in g.drivers[:3]]
display(pd.DataFrame(linhas).set_index(['grupo', 'sinal']))"""),
    md("""**Para o negócio:** a **queda forte no treino** é o alarme dos veteranos (rua no ritmo leve e intensos); no treino em casa, o sinal é **parar 14 dias ou mais**; nos longões, **não ter nenhum seguidor**. O chamado técnico pesava muito em maio, mas quase sumiu em setembro.

### A segmentação é confiável?"""),
    code("""q = S['qualidade']
print(f"Silhueta média: {q['silhueta']:.2f} · concordância com outra semente: {q['ari_semente']:.2f} · com metade da base: {q['ari_metade']:.2f}")
display(pd.DataFrame({'% base em 30/09': G.pct.map(pct), '% base em 31/05 (mesma régua)': H.pct_base_31_05.map(pct), 'silhueta': G.silhueta}))"""),
    md("""**Para o negócio:** os grupos se repetem (95% a 99%) quando mudamos o sorteio inicial ou usamos só metade da base, e têm tamanhos parecidos em duas datas diferentes. A silhueta de 0,24 indica grupos que se tocam nas bordas, o que é comum em dados de clientes.

## 5. As 4 personas (D-055)

**O que vamos ver:** os 5 grupos do K-means viram 4 personas ("O atleta" junta intensos e longões, D-055); os Parados ficam como grupo à parte, porque a régua não fala com eles (D-073). Para cada uma, a saída, o peso e quantas pessoas estão **hoje** com o sinal de alerta da persona (sem quem já anunciou a saída)."""),
    code("""PE = json.loads((SAIDAS / 'personas.json').read_text(encoding='utf-8'))   # gerado por src/personas.py
tab = pd.DataFrame([{'persona': p['persona'], 'grupos': ' + '.join(p['grupos']), '% base': pct(p['pct']), 'saída 60d': pct(p['saida']),
                     '% das saídas': pct(p['pct_das_saidas']), '% receita mensal': pct(p['mrr_pct']), 'com gatilho hoje': p['gatilho']['n'],
                     'gatilho': p['gatilho']['regra']} for p in PE['personas']]).set_index('persona')
display(tab)
ax = tab['com gatilho hoje'].plot.barh(color='#2f6fb3'); ax.axvline(1500, ls='--', color='k')
ax.set_title(f"Pessoas com o gatilho hoje: {tab['com gatilho hoje'].sum():,} (teto de WhatsApp: 1.500/mês)".replace(',', '.')); ax.set_ylabel('')
plt.tight_layout(); plt.show()"""),
    md("""**Para o negócio:** somados, os gatilhos de hoje ficam dentro do teto de 1.500 WhatsApps por mês; o resto da base recebe só push e e-mail. A prioridade preliminar é **agir já** no novato e no atleta, **monitorar** o corredor de rua no ritmo leve e **proteger** quem treina em casa. Os cartões completos estão em `docs/personas.md`.

## Limites

- A saída é a de 31/05 medida com a régua de 30/09: uma pessoa pode ter mudado de grupo entre as datas.
- Cruzamentos apontam suspeitos, não provam causa; o único experimento sorteado da base é a campanha de agosto.
- Receita mensal estimada pelo preço de tabela e pela taxa de cada canal (cupons não descontados).
- O resumo mensal de uso e o detalhe de treinos discordam em 2026 (D-029); usamos o detalhe dos treinos.
- Textos (objetivo, posts) foram lidos por palavras-chave; a leitura com IA generativa vem no objetivo 5.
- A **opção B** do % ao ar livre (jul–set) foi medida e não entrou: a **D-071** manteve a **opção A** (jan–set) nos grupos e no Board Deck.
- A D-029 fica fechada neste notebook: o resumo mensal de 2026 bate com os treinos do **app** (~99,6%); a diferença para o detalhe são Garmin + Apple Health."""),
]

nb = nbf.v4.new_notebook(cells=C, metadata={'kernelspec': {'name': 'python3', 'display_name': 'Python 3', 'language': 'python'}, 'language_info': {'name': 'python'}})
SAIDA.parent.mkdir(exist_ok=True)
NotebookClient(nb, timeout=900, kernel_name='python3', resources={'metadata': {'path': str(SAIDA.parent)}}).execute()
nbf.write(nb, SAIDA)
print('gravado', SAIDA.relative_to(RAIZ))
