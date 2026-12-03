# Variáveis dos mapas de calor (etapa 1 da entrega final)

Código: `src/features_mapas.py` (extração) e `src/features_mapas_saida.py` (grupos de mapa e saída) · números: `saidas/features_mapas.json` · exemplos: `saidas/figuras/mapas_grupos.png` · decisões: D-057 (regras de cor) e D-058 (grupos de mapa).

## Em uma frase

**O mapa diz algo, mas não sozinho.** Cada medida isolada quase não separa quem sai. Combinadas, e cruzadas com a persona, elas ajudam: o modelo de árvores melhora de 0,671 para 0,684 de AUC, e dentro de uma mesma persona a forma da rota muda bastante a saída. E quem não tem mapa sai o dobro.

## O que fizemos

Cada mapa (192 × 192 pixels, corridas ao ar livre dos últimos 90 dias) foi lido só pela cor dos pixels. É o nível 1 da aula 5 de tecnologia, a regra: sem custo e fácil de explicar.

- **Mapas lidos:** 12.426 de 31/07 e 13.047 de 30/09, um por assinante. Só o de 31/07 entra no modelo, porque nada posterior ao corte pode entrar.
- **Medidas tiradas de cada mapa:**

  | Medida | O que mede |
  |---|---|
  | Volume de rota | quantos pixels de rota foram desenhados |
  | % no parque | fração da rota a até 2 pixels do verde (o exemplo do slide) |
  | % na orla | fração da rota na água ou na faixa de areia |
  | % em avenida | fração da rota nas avenidas |
  | Alcance | quanto a rota se espalha pelo mapa |
  | Concentração | fração da rota na janela de 32 × 32 pixels mais cheia (voltas no mesmo lugar) |
  | Intensidade | quão forte é o traço (rota repetida muitas vezes) |
  | Trechos | quantos pedaços de rota separados (ex.: o parque e um trajeto na rua) |
  | Cobertura | fração do mapa, numa grade de 16 × 16 quadrados, que a rota toca |

- **Conferência a olho,** como a aula pede. A regra do slide teve três ajustes (D-057):
  1. **O trecho amarelo** da rota, que é o mais repetido, ficava de fora. Mil mapas só tinham esse trecho.
  2. **O contorno fixo dos lagos,** que é desenho do mapa e não corrida, entrava como rota.
  3. **A corrida na faixa de areia** não contava como orla.

## Os 5 grupos de mapa (D-058)

Base: assinantes ativos em 31/07 sem saída anunciada (11.688). Rótulo da D-053: desligou a renovação em 60 dias, taxa de 10,8%.

**Como foram feitos:** K-means com 5 grupos sobre 8 medidas de forma (todas as da tabela acima, menos o alcance), padronizadas. A posição da rota na imagem não entra: dois mapas com voltas no parque ficam no mesmo grupo, esteja o parque em cima ou embaixo. Quem não tem mapa forma um 6º grupo.

**São grupos de verdade?** Os mapas não formam "ilhas" separadas (silhueta de 0,24: os grupos se tocam nas bordas). Mas o corte é **estável**: rodando de novo com outro sorteio inicial, as mesmas pessoas caem nos mesmos grupos (ARI de 1,00). E cada grupo tem um desenho fácil de reconhecer, conferido a olho na montagem `saidas/figuras/mapas_grupos.png`.

| Grupo | % da base | Como é o mapa típico | Saída | Mensal | Anual |
|---|---|---|---|---|---|
| Explorador | 34% | muita rota (2.236 px), 2 ou mais trechos, rua e parque misturados | 9,8% | 11,2% | 8,3% |
| Rua curta | 23% | uma rota só, curta (545 px), na rua, quase sem parque | 10,2% | 11,0% | 9,3% |
| Parque | 21% | voltas em torno do lago, 79% da rota no parque | 9,5% | 11,2% | 7,8% |
| Orla | 7% | 43% da rota colada à água ou na areia | 9,7% | 11,8% | 7,6% |
| Avenida | 6% | rota curta seguindo as avenidas (24% nelas) | 11,5% | 13,1% | 9,9% |
| **Sem mapa** | 9% | não correu ao ar livre com GPS nos 90 dias | **20,5%** | 15,1% | **21,7%** |

No total, os 5 grupos com mapa saem parecido (de 9,5% a 11,5%). A diferença aparece **dentro de cada persona**:

| Saída por persona (n) | Explorador | Rua curta | Parque | Orla | Avenida | Sem mapa |
|---|---|---|---|---|---|---|
| O atleta | **9,2%** (1.567) | 14,4% (195) | 11,5% (641) | 14,8% (101) | 20,4% (44) | 17,9% (78) |
| O corredor de rua | 8,7% (1.483) | **14,5%** (124) | **7,0%** (968) | 7,2% (69) | 13,8% (29) | **26,8%** (481) |
| O novato | 13,9% (721) | 14,9% (536) | 12,9% (542) | 15,5% (181) | 15,9% (145) | 12,4% (193) |
| Quem treina em casa | 7,8% (258) | 8,1% (1.874) | 6,6% (275) | 6,6% (453) | 9,2% (458) | 15,8% (272) |

**Como ler, com exemplo:** dois corredores de rua, com a mesma persona. O que dá voltas no parque desliga a renovação em 7,0% dos casos; o que faz só uma rota curta na rua, em 14,5%, o dobro. No atleta, o explorador (muita rota, vários trechos) sai 9,2%; o que corre pouco e só na rua, 14,4%. **A rota curta é o sinal de alerta para quem corre.** No novato e em quem treina em casa, o mapa quase não muda nada. Os grupos pequenos (Avenida e Orla entre atletas e corredores, com menos de 110 pessoas) são indicativos.

## O parque em faixas

Saída por fração da rota no parque, entre os 10.664 que têm mapa:

| Até 10% | 10% a 30% | 30% a 50% | 50% a 70% | 70% a 90% | 90% a 100% |
|---|---|---|---|---|---|
| 10,5% | 10,6% | 10,1% | 8,3% | **6,1%** | 12,2% |

Correr boa parte no parque protege (6,1% na faixa de 70% a 90%), mas **só no parque** volta a subir (12,2%). Um padrão em U como esse uma medida isolada não pega (AUC de 0,52), e um modelo de árvores pega. Por isso as medidas sozinhas pareciam não dizer nada.

## Quanto o mapa acrescenta ao modelo

LightGBM com as variáveis de uso e de contrato, com e sem o mapa (as 9 medidas, os grupos e `sem_mapa`), nas mesmas dobras, 4 × 5 vezes:

| Modelo | AUC |
|---|---|
| Uso e contrato | 0,671 |
| Uso e contrato + mapa | **0,684** |
| Ganho | +0,014 (IC 95% de +0,009 a +0,018), positivo em 18 de 20 rodadas |

É um ganho pequeno, mas consistente e sem custo: as regras de cor já estão prontas.

## O que vai para o modelo e para a mensagem

- **Para o modelo de churn:** `sem_mapa`, as 9 medidas e o grupo de mapa (`dados/processados/grupo_rota_2026-07-31.parquet`).
- **Para a mensagem:** o grupo dá o tom ("seu circuito no parque", "que tal explorar uma rota nova?"). Para o corredor de rua ou o atleta em **Rua curta**, o convite é alongar a rota.

## Limites

- **Os mapas mostram só corrida ao ar livre com GPS.** Quem treina em vídeo ou na esteira não aparece.
- **As regras de cor dependem da paleta fixa dos mapas.** Se a paleta mudar, as regras precisam ser revistas.
- **Os grupos se tocam nas bordas.** Um mapa entre "Rua curta" e "Avenida" pode cair em qualquer um dos dois; por isso o modelo recebe também as medidas, não só o grupo.
- **Muitos cruzamentos.** Os números por persona e grupo são indicativos; o ganho no modelo é o resultado mais firme.
- **A mudança entre os mapas de 31/07 e de 30/09** (a rota encolheu?) só serve para descrever a base de hoje. Ela não entra no modelo, que olha a partir de 31/07.
- **O nível 3 da aula** (embeddings de imagem, CLIP) não foi feito. Ele exigiria baixar um modelo de imagem.
