# 01 — Diagnóstico de disponibilidade dos 120 indicadores (Ciclo 2.1)

Autor: `esg-specialist`, 2026-11-17, por delegação do `architect` (repositório no commit `cad5e49`).
Estado: **diagnóstico preliminar, não auditado**. Nada foi coletado, harmonizado ou pontuado nesta tarefa; nenhum
arquivo existente foi alterado. Escopo exclusivamente ESG.

Entregáveis:

- [`availability_matrix.csv`](availability_matrix.csv): uma linha por indicador (120), com a classe de cada uma das
  seis empresas, a classe dominante, `how_to_obtain`, `priority_score` e `priority_rank`.
- [`availability_cells_long.csv`](availability_cells_long.csv) (apoio, uma linha por indicador × empresa = 720): classe,
  ano de referência da célula, situação de verificação do valor e a evidência ou o alvo. É a fonte do texto de
  `how_to_obtain` e a lista de trabalho dos agentes de coleta.

## 1. Como a classificação foi feita

**Universo e ano.** Seis empresas do universo principal (Smart Fit = SF, Basic-Fit = BF, Planet Fitness = PF, The Gym
Group = TGG, SATS, Viva Leisure = VIVA). Célula mais recente: exercício 2025; 2024 só quando 2025 não tem valor nem nota
(9 células: SF G06; PF E10, E17, E26, E27, E38, E40, G14, G33). As quatro exploratórias estão no §9 e não entram nas contagens.

**Fontes lidas.** `config/scoring/indicator_matrix_v0.3.yaml`, `harmonized_inputs_v0.6.yaml` (via
`exports/ciclo2/indicator_matrix_long*.csv`, que trazem status `use`/`exclude`, motivo, valor, natureza, verificação,
documento e página de cada observação e as notas de cobertura), `proxy_metrics_v0.3.yaml`,
`docs/phase-2/18_C6_HARMONIZATION.md`, `data/staging/*/documents*.jsonl` (inventário dos documentos armazenados),
`data/staging/_controversies/events.jsonl`, `data/staging/_external_refs/*`, o SBTi Target Dashboard armazenado
(`163603a3…`, 2026-11-16) e o texto (`pdftotext`) de 27 documentos de 2025: SF RS25, FRE26, REL4T25, DFP25, apresentações
4T25 e institucional; BF AR25; PF ESG25 (55 p.), ESG24, 10K25 (HTML), PRX26, CRS; TGG AR25, SR25, GRI25, SASB25, SECR25,
GPG25; SATS AR25 e os relatórios trimestrais Q3/Q4 2025 da pasta FactSet (`data/restricted/factset/inbox/`); VIVA AR25,
AR26, CGS25 e os dois documentos WGEA 2026; Life Time ESG25; Leejam AR25 e ESG 2023; FFJ 有価証券報告書 第15期;
Xponential ARS 2025. As pastas locais de documentos (“Concorrentes”) foram listadas: contêm relatórios anuais e financeiros
(10-K, 10-Q, interinos) das mesmas empresas, sem relatório ESG adicional; não foram lidas.

**Regras de decisão por célula** (o texto de cada decisão está em `availability_cells_long.csv`):

| Situação na v0.6 | Classe atribuída |
|---|---|
| Linha harmonizada `use`, ou valor do próprio indicador em Silver (indicador não harmonizado) | 1. A coluna `verification` diz se o valor foi verificado (`verificado`) ou só extraído por IA |
| Valor em Silver associado a outro indicador, em conflito não resolvido, ou bloqueado por decisão de harmonização que não exige nova coleta | 2 |
| Documento armazenado contém (ou indica) o dado, não extraído | 3. “amostrado” = trecho lido nesta tarefa; “indício” = só localizado por busca textual; demais = página citada por nota de coleta anterior |
| Fonte pública externa ainda não investigada | 4 (sempre “a confirmar pelo research”) |
| Base comercial disponível no projeto | 5 (nenhuma: a pasta FactSet só tem documentos da SF e notícias/relatórios da SATS; ver §8) |
| Fórmula com insumos já existentes | 6 (fórmula e insumos no texto) |
| Só existe proxy (`PX-…`) | 7 (proxy nunca entra na nota do original) |
| Nota de cobertura `not_available`, declaração de não materialidade ou busca sem resultado, sem alternativa identificável | 8 (evidência no texto) |

Quando uma célula tem caminho para o indicador original (classes 2–6) **e** um proxy, vale a classe do caminho original.
Classe dominante do indicador = a classe mais frequente entre as seis; empate resolvido pela menor classe (a mais
acionável).

**Busca textual.** As 183 células sem observação nem nota (`not_collected` sem registro) foram testadas com expressões
regulares por indicador nos documentos de 2025 da empresa (lista acima). Ocorrência relevante → classe 3 com a página;
ocorrência irrelevante ou nenhuma → classe 8 com a menção “busca textual”. A busca é evidência de ausência fraca: não
substitui leitura (ver §10).

## 2. Contagens

### T1. Células (indicador × empresa, 120 × 6 = 720) por classe e pilar

| Pilar | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | Total |
|---|---|---|---|---|---|---|---|---|---|
| E | 61 | 3 | 14 | 17 | 0 | 17 | 9 | 119 | 240 |
| S | 65 | 3 | 18 | 26 | 0 | 6 | 6 | 116 | 240 |
| G | 99 | 0 | 39 | 6 | 0 | 3 | 1 | 92 | 240 |
| **Total** | **225** | **6** | **71** | **49** | **0** | **26** | **16** | **327** | **720** |

### T2. Indicadores por classe dominante e pilar

| Pilar | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | Total |
|---|---|---|---|---|---|---|---|---|---|
| E | 11 | 0 | 1 | 3 | 0 | 3 | 0 | 22 | 40 |
| S | 14 | 0 | 1 | 4 | 0 | 0 | 1 | 20 | 40 |
| G | 17 | 0 | 5 | 1 | 0 | 0 | 0 | 17 | 40 |
| **Total** | **42** | **0** | **7** | **8** | **0** | **3** | **1** | **59** | **120** |

### T3. Células por empresa e classe

| Empresa | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| SF | 47 | 1 | 8 | 7 | 0 | 3 | 7 | 47 |
| BF | 39 | 0 | 9 | 7 | 0 | 8 | 1 | 56 |
| PF | 50 | 2 | 6 | 8 | 0 | 6 | 3 | 45 |
| TGG | 39 | 0 | 25 | 8 | 0 | 4 | 3 | 41 |
| SATS | 36 | 3 | 14 | 8 | 0 | 3 | 2 | 54 |
| VIVA | 14 | 0 | 9 | 11 | 0 | 2 | 0 | 84 |

### T4. Células por papel no scoring e classe

| Papel (scoring_eligibility) | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| pillar_score | 49 | 3 | 1 | 3 | 0 | 1 | 12 | 39 |
| disclosure_score | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| risk_panel | 24 | 1 | 7 | 20 | 0 | 0 | 1 | 49 |
| materiality_input | 2 | 0 | 1 | 15 | 0 | 0 | 0 | 0 |
| context_only | 114 | 2 | 34 | 5 | 0 | 14 | 3 | 200 |
| not_scored | 26 | 0 | 28 | 6 | 0 | 11 | 0 | 37 |

Leitura rápida:

- **Classe 1 (225 células, 31%)** concentra-se em Governança (99) e em indicadores de contexto. Dos 225, a maioria é
  `ai_extracted` não verificada (coluna `verification`).
- **Classe 8 (327 células, 45%)** é a maior. A VIVA responde por 84 (70% das suas células): não publica relatório ESG
  e só terá clima obrigatório quando a AASB S2 a alcançar como entidade Tier 2 (AR25 p.33; AR26 p.73).
- **Classe 3 (71)**: nenhuma teve o valor extraído; 10 foram amostradas nesta tarefa, 9 são indícios de busca
  textual, as demais têm página citada por nota de coleta anterior ou por esta leitura.
- **Classes 2 e 6 juntas (32)** são o que se recupera sem nova coleta; só 4 delas estão em indicadores pontuáveis
  (SATS E16 e S02, BF E16, PF S08).
- **Classe 5 = 0**: não há base comercial com dado ESG dos pares no projeto (FactSet: só documentos; nenhuma
  exportação de dados ESG).

## 3. Por que a cobertura de E e S é baixa (com números)

A cobertura do pilar é ponderada por tema e, dentro do tema, por indicador (`aggregate.unit_weights`). Pesos:
E02 e E05 = 12,5% cada; E16 = 25%; E22 = 25%; E30, E31, E34 = 8,3% cada. S02, S06, S08 = 11,1% cada; S17, S18 = 16,7%
cada; S30 = 33,3%. Um indicador só conta se tiver ≥ 4 pares comparáveis, não estiver em empate total nem em
descritivo forçado (S08, V-2). Hoje só E02 conta: E = 12,5% para BF, PF, TGG, SATS; 0% para SF e VIVA; S = 0% para todas.

### T5. Indicadores pontuáveis (pillar_score e disclosure_score): classe por empresa

| Ind. | Pilar | Comparáveis 2025 (v0.6) | SF | BF | PF | TGG | SATS | VIVA | Máximo alcançável sem proxy |
|---|---|---|---|---|---|---|---|---|---|
| E02 | E | 4 | 7 | 1 | 1 | 1 | 1 | 8 | 4 |
| E05 | E | 3 | 7 | 1 | 1 | 7 | 1 | 8 | 3 |
| E16 | E | 1 | 4 | 6 | 7 | 1 | 2 | 8 | 4 |
| E22 | E | 0 | 7 | 8 | 7 | 8 | 8 | 8 | 0 |
| E30 | E | 1 | 8 | 8 | 8 | 1 | 8 | 8 | 1 |
| E31 | E | 1 | 8 | 8 | 8 | 1 | 8 | 8 | 1 |
| E34 | E | 1 | 7 | 8 | 1 | 8 | 8 | 8 | 1 |
| S02 | S | 2 | 1 | 1 | 8 | 8 | 2 | 8 | 3 |
| S06 | S | 2 | 4 | 1 | 8 | 1 | 7 | 4 | 4 |
| S08 | S | 5 | 1 | 1 | 2 | 1 | 1 | 1 | 6 |
| S17 | S | 1 | 7 | 7 | 1 | 7 | 8 | 8 | 1 |
| S18 | S | 0 | 8 | 8 | 8 | 8 | 8 | 8 | 0 |
| S30 | S | 0 | 3 | 8 | 8 | 8 | 8 | 8 | 1 |
| G01 | G | 6 | 1 | 1 | 1 | 1 | 1 | 1 | 6 |
| G03 | G | 6 | 1 | 1 | 1 | 1 | 1 | 1 | 6 |
| G05 | G | 4 | 8 | 1 | 7 | 1 | 1 | 1 | 4 |
| G07 | G | 6 | 1 | 1 | 1 | 1 | 1 | 1 | 6 |
| G09 | G | 6 | 1 | 1 | 1 | 1 | 1 | 1 | 6 |
| G21 | G | 5 | 1 | 1 | 1 | 1 | 1 | 8 | 5 |
| G22 | G | 5 | 1 | 1 | 1 | 1 | 1 | 8 | 5 |

Causas, nas 78 células dos 13 indicadores pontuáveis de E e S:

| Causa | E (42 células) | S (36 células) | Exemplos |
|---|---|---|---|
| Comparável hoje (classe 1) | 11 | 10 (5 em S08, descritivo forçado) | E02 ×4, E05 ×3 |
| **Não divulgado, sem fonte alternativa (classe 8)** | **21** | **17** | E22, E30, E31 (BF declara água e resíduos não materiais; SATS e VIVA não publicam); S18 nas seis; S30 em cinco |
| Dado existe, mas em outra definição ou perímetro (só proxy, classe 7) | 7 | 4 | E05 SF e TGG (% da eletricidade); E22 SF e PF (retirada); S17 SF, BF, TGG (acidentes sem horas ou base legal) |
| Recuperável sem coleta (classes 2 e 6) | 2 | 2 | SATS E16 (conflito em Silver), BF E16 (perímetro), SATS S02 (definição), PF S08 |
| Fonte externa a investigar (classe 4) | 1 | 2 | SF E16 (perímetro do inventário), SF e VIVA S06 (relatórios legais de pay gap) |
| Documento armazenado não extraído (classe 3) | 0 | 1 | SF S30 (FRE26 p.93) |

A causa dominante é **não divulgação** (38 de 78 células), seguida de **definições incompatíveis** (11, que só servem
como proxy). Coleta adicional em documentos já armazenados tem efeito quase nulo nos pilares: há uma única célula
classe 3 em indicador pontuável.

### Estimativa (rotulada) da cobertura máxima alcançável

Contas à mão, só para leitura; supõem que cada célula recuperada passe na harmonização.

| Cenário | Pilar E | Pilar S |
|---|---|---|
| A. Atual (v0.6) | BF, PF, TGG, SATS 12,5%; SF, VIVA 0% | 0% para todas |
| B. **Recuperar tudo que é classe 2, 3 e 6** | **igual a A**: E16 sobe para 3 pares (TGG, BF, SATS) = descritivo, sem nota | **igual a A**: S02 sobe para 3 (SF, BF, SATS) = descritivo; S08 continua descritivo forçado |
| C. B + classes 4 confirmadas pelo `research` | E16 com 4 pares (SF, BF, TGG, SATS): BF, TGG, SATS 37,5%; SF 25%; PF 12,5%; VIVA 0% | S06 com 4 pares (SF, BF, TGG, VIVA): 11,1% para esses quatro; PF e SATS 0% |
| D. C + duas decisões metodológicas (não são coleta): aceitar o “approximately 92%” da TGG em E05 e retirar S08 do descritivo forçado | BF, TGG, SATS 50,0% (no limiar); PF 25%; SF 25%; VIVA 0% | máximo 22,2% (SF, BF, TGG, VIVA) |

**Conclusão: com os dados e documentos que o projeto já tem, nenhum pilar E ou S passa do limiar de 50%.** Mesmo com as
fontes externas candidatas, E chega a 37,5% e S a 11,1%. O pilar S é estruturalmente bloqueado: S17, S18 e S30 pesam
66,7% e não há caminho para ≥ 4 pares em nenhum deles (horas trabalhadas, dias perdidos e NPS com método declarado não
são publicados pelos pares). O cenário D depende de aceitar um valor aproximado em E05, o que o `esg-specialist`
recusou no Ciclo 2 por ser imputação (18_C6 §4); a recomendação se mantém.

## 4. Critérios de prioridade (pesos declarados) e a conta

`priority_score` = 20·G + 30·T + 15·M + 10·D + 10·K + 5·R + 10·E (0–100), com:

| Critério | Peso | Definição operacional |
|---|---|---|
| G — ganho de cobertura | 20 | (nº de células classes 2, 3, 6 + 0,5 × nº de classes 4, 5) ÷ 6 |
| T — limiar de comparabilidade | 30 | só `pillar_score`: 1 se hoje < 4 comparáveis e comparáveis + células 2–6 ≥ 4; 0,5 se chega a exatamente 3 (descritivo); 0 nos demais |
| M — materialidade | 15 | (financeira + impacto) ÷ 6, com alta = 3, média = 2, baixa = 1 (da matriz v0.3) |
| D — disponibilidade de fonte | 10 | células 2, 3, 6 ÷ células 2–6 (fonte já em mãos versus externa) |
| K — comparabilidade | 10 | `pillar_score` 1,0; `disclosure_score` 0,8; `context_only` 0,5; `risk_panel` e `materiality_input` 0,4; `not_scored` 0,1 |
| R — confiabilidade esperada | 5 | média por célula de ganho: 2 = 0,8; 3 = 0,7; 6 = 0,6; 4 e 5 = 0,5 |
| E — esforço (invertido) | 10 | 1 − média por célula de ganho do esforço: 2 = 0,1; 6 = 0,2; 3 = 0,4; 5 = 0,6; 4 = 0,7 |

Classe 7 (proxy) e 8 não somam ganho. O peso de T (30) é o maior por instrução: favorecer o que leva um indicador
pontuável a ≥ 4 empresas comparáveis.

**Conta do 1º (E16):** ganho = SATS (2) + BF (6) + SF (4) → G = (2 + 0,5) ÷ 6 = 0,417; T = 1 (1 comparável + 3 = 4);
M = (2 + 2) ÷ 6 = 0,667; D = 2 ÷ 3 = 0,667; K = 1; R = (0,8 + 0,6 + 0,5) ÷ 3 = 0,633; E = 1 − (0,1 + 0,2 + 0,7) ÷ 3 =
0,667. Score = 20·0,417 + 30·1 + 15·0,667 + 10·0,667 + 10·1 + 5·0,633 + 10·0,667 = **74,8**.

**Conta do 3º (S06):** ganho = SF (4) + VIVA (4) → G = 1 ÷ 6 = 0,167; T = 1 (2 + 2 = 4); M = (1 + 2) ÷ 6 = 0,5; D = 0;
K = 1; R = 0,5; E = 1 − 0,7 = 0,3. Score = 3,3 + 30 + 7,5 + 0 + 10 + 2,5 + 3 = **56,3**.

## 5. Lista priorizada (top 30)

### T6. Top 30 por priority_score

| Rank | Ind. | Papel | Score | Comp. 2025 | Classes SF/BF/PF/TGG/SATS/VIVA | G | T | M | D | K | R | E |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | E16 | pillar_score | 74.8 | 1 | 4/6/7/1/2/8 | 0.417 | 1.0 | 0.667 | 0.667 | 1.0 | 0.633 | 0.667 |
| 2 | S02 | pillar_score | 63.8 | 2 | 1/1/8/8/2/8 | 0.167 | 0.5 | 0.833 | 1.0 | 1.0 | 0.8 | 0.9 |
| 3 | S06 | pillar_score | 56.3 | 2 | 4/1/8/1/7/4 | 0.167 | 1.0 | 0.5 | 0.0 | 1.0 | 0.5 | 0.3 |
| 4 | E10 | not_scored | 48.7 | 0 | 6/6/6/6/6/8 | 0.833 | 0.0 | 0.667 | 1.0 | 0.1 | 0.6 | 0.8 |
| 5 | E03 | context_only | 48.5 | 0 | 8/6/8/6/6/8 | 0.5 | 0.0 | 0.833 | 1.0 | 0.5 | 0.6 | 0.8 |
| 6 | G20 | risk_panel | 46.8 | 1 | 3/1/3/3/3/8 | 0.667 | 0.0 | 0.667 | 1.0 | 0.4 | 0.7 | 0.6 |
| 7 | S27 | context_only | 46.1 | 0 | 3/6/8/3/1/6 | 0.667 | 0.0 | 0.5 | 1.0 | 0.5 | 0.65 | 0.7 |
| 8 | E15 | context_only | 46.0 | 0 | 6/1/6/6/1/8 | 0.5 | 0.0 | 0.667 | 1.0 | 0.5 | 0.6 | 0.8 |
| 9 | G28 | not_scored | 45.5 | 0 | 3/3/3/3/3/3 | 1.0 | 0.0 | 0.333 | 1.0 | 0.1 | 0.7 | 0.6 |
| 10 | S30 | pillar_score | 45.3 | 0 | 3/8/8/8/8/8 | 0.167 | 0.0 | 0.833 | 1.0 | 1.0 | 0.7 | 0.6 |
| 11 | S08 | pillar_score | 43.8 | 5 | 1/1/2/1/1/1 | 0.167 | 0.0 | 0.5 | 1.0 | 1.0 | 0.8 | 0.9 |
| 12 | S26 | context_only | 43.6 | 0 | 1/3/6/6/1/3 | 0.667 | 0.0 | 0.333 | 1.0 | 0.5 | 0.65 | 0.7 |
| 13 | G31 | not_scored | 43.0 | 0 | 3/3/1/1/3/8 | 0.5 | 0.0 | 0.833 | 1.0 | 0.1 | 0.7 | 0.6 |
| 14 | G17 | context_only | 42.0 | 0 | 1/1/1/3/3/3 | 0.5 | 0.0 | 0.5 | 1.0 | 0.5 | 0.7 | 0.6 |
| 15 | S23 | context_only | 42.0 | 0 | 1/1/1/3/3/3 | 0.5 | 0.0 | 0.5 | 1.0 | 0.5 | 0.7 | 0.6 |
| 16 | E12 | context_only | 41.3 | 0 | 1/1/1/1/2/8 | 0.167 | 0.0 | 0.667 | 1.0 | 0.5 | 0.8 | 0.9 |
| 17 | G38 | not_scored | 41.3 | 0 | 3/3/3/3/1/8 | 0.667 | 0.0 | 0.5 | 1.0 | 0.1 | 0.7 | 0.6 |
| 18 | S19 | context_only | 41.2 | 0 | 8/8/1/3/3/8 | 0.333 | 0.0 | 0.667 | 1.0 | 0.5 | 0.7 | 0.6 |
| 19 | S05 | not_scored | 41.0 | 0 | 8/6/3/3/8/8 | 0.5 | 0.0 | 0.667 | 1.0 | 0.1 | 0.667 | 0.667 |
| 20 | E37 | context_only | 40.4 | 0 | 1/8/2/7/3/8 | 0.333 | 0.0 | 0.5 | 1.0 | 0.5 | 0.75 | 0.75 |
| 21 | S03 | context_only | 40.3 | 0 | 8/8/8/8/8/3 | 0.167 | 0.0 | 0.833 | 1.0 | 0.5 | 0.7 | 0.6 |
| 22 | G02 | not_scored | 39.6 | 0 | 1/6/1/3/3/6 | 0.667 | 0.0 | 0.333 | 1.0 | 0.1 | 0.65 | 0.7 |
| 23 | G36 | context_only | 39.5 | 0 | 8/3/8/3/3/8 | 0.5 | 0.0 | 0.333 | 1.0 | 0.5 | 0.7 | 0.6 |
| 24 | E35 | not_scored | 38.8 | 0 | 1/1/3/3/3/3 | 0.667 | 0.0 | 0.333 | 1.0 | 0.1 | 0.7 | 0.6 |
| 25 | E17 | not_scored | 38.7 | 0 | 8/1/6/1/6/8 | 0.333 | 0.0 | 0.667 | 1.0 | 0.1 | 0.6 | 0.8 |
| 26 | E06 | context_only | 37.8 | 0 | 7/8/8/3/8/8 | 0.167 | 0.0 | 0.667 | 1.0 | 0.5 | 0.7 | 0.6 |
| 27 | G06 | context_only | 36.9 | 0 | 8/6/8/1/8/3 | 0.333 | 0.0 | 0.333 | 1.0 | 0.5 | 0.65 | 0.7 |
| 28 | E24 | context_only | 36.8 | 0 | 8/8/6/8/8/8 | 0.167 | 0.0 | 0.5 | 1.0 | 0.5 | 0.6 | 0.8 |
| 29 | E20 | context_only | 36.2 | 0 | 8/3/8/3/8/8 | 0.333 | 0.0 | 0.333 | 1.0 | 0.5 | 0.7 | 0.6 |
| 30 | E36 | context_only | 36.2 | 0 | 8/8/3/3/8/8 | 0.333 | 0.0 | 0.333 | 1.0 | 0.5 | 0.7 | 0.6 |

Separação pedida:

- **Aumenta a cobertura comparável de um pilar (pontuável, pode chegar a ≥ 4):** E16 (1º) e S06 (3º). São os únicos.
  E16 precisa de três coisas ao mesmo tempo (SATS: resolver o conflito em Silver; BF: decisão de perímetro; SF: perímetro
  do inventário por fonte externa). S06 precisa das duas fontes externas (SF e VIVA).
- **Pontuável, mas não chega a 4:** S02 (2º, máximo 3), S30 (10º, máximo 1), S08 (11º, já tem 5, bloqueado por V-2).
  Coletar melhora o dado, não a nota.
- **Só enriquece contexto:** todos os demais do top 30 (E10, E03, G20, S27, E15, G28, S26, G31, G17, S23, E12, G38, S19,
  S05, E37, S03, G02, G36, E35, E17, E06, G06, E24, E20, E36).

### T7. Alvos por empresa dos 30 indicadores prioritários (classes 2–7)

**1. E16 — Emissões por aluno** (pillar_score; materialidade fin=medium;imp=medium)
- SF [classe 4]: perímetro do inventário só "Dados do Brasil" (RS25 p.37, nota 1); candidato: Registro Público de Emissões (Programa GHG Protocol Brasil/FGV) com limites organizacionais; a confirmar pelo research
- BF [classe 6]: (6.851+23.216 tCO2e, AR25 p.44) ÷ 4,82 mi memberships Basic-Fit (AR25 p.9); denominador exclui 39 Clever Fit sob controle desde 10/11/2025 (~0,3% das emissões estimado, não verificado): exige decisão de tolerância de perímetro do architect
- PF [classe 7]: PX-E16-PERCLUB: (6.665+34.062) ÷ clubes próprios (ESG25 p.47; CTX-CLUBS-OWNED); membros dos próprios não publicados
- SATS [classe 2]: (139+3.287) ÷ 755.000 = 4,54 kg/aluno; bloqueado pelo conflito de Escopo 2 em Silver (ver E12)
- já coletado: TGG; sem fonte identificável: VIVA

**2. S02 — Taxa de turnover** (pillar_score; materialidade fin=high;imp=medium)
- SATS [classe 2]: 23,33% em Silver (AR25 p.62, Note S1.1); fora por definição não declarada e efeito pontual de qualidade de dado: SATS reporta sob ESRS (S1-6 define saídas ÷ média de empregados) — decisão do architect sobre presumir a definição ESRS
- já coletado: SF, BF; sem fonte identificável: PF, TGG, VIVA

**3. S06 — Gender pay gap bruto e ajustado** (pillar_score; materialidade fin=low;imp=medium)
- SF [classe 4]: RS25 p.51 só razões por categoria; candidato: Relatório de Transparência Salarial (Lei 14.611/2023, MTE, semestral, por CNPJ com 100+ empregados), razão agregada mulheres/homens no Brasil; a confirmar pelo research
- SATS [classe 7]: PX-S06-FMRATIO: razão salarial mulheres/homens por tipo de contrato (AR25 p.61); gap não ajustado marcado NM no índice ESRS (AR25 p.73)
- VIVA [classe 4]: WGEA publica o gender pay gap por empregador (média e mediana da remuneração total; ciclo anual) — não está entre os documentos WGEA armazenados; a confirmar pelo research
- já coletado: BF, TGG; sem fonte identificável: PF

**4. E10 — Variação anual do consumo energético** (not_scored; materialidade fin=medium;imp=medium)
- SF [classe 6]: E01 2025 992.376 GJ ÷ E01 2024 806.433 GJ (RS25 p.41; RS24) − 1; perímetro mudou (993→1.206 unidades): não same-store
- BF [classe 6]: 298.309 ÷ 259.404 MWh − 1 (AR25 p.41); perímetro mudou (Clever Fit 2025)
- PF [classe 6]: E01 clubes próprios 479.764.473 ÷ 429.914.548 kBtu − 1 (ESG25 p.46; ESG24); nº de clubes mudou
- TGG [classe 6]: 53.798.928 ÷ 52.553.498 kWh − 1 (AR25 p.20; AR24)
- SATS [classe 6]: 94.749 ÷ 101.356 MWh − 1 (AR25 p.54; AR24)
- já coletado: —; sem fonte identificável: VIVA

**5. E03 — Consumo por aluno** (context_only; materialidade fin=high;imp=medium)
- BF [classe 6]: E01 298.309 MWh (AR25 p.41) ÷ média de memberships Basic-Fit (4,25→4,82 mi, AR25 p.9); marca: E01 inclui 39 Clever Fit desde 10/11/2025
- TGG [classe 6]: E01 53.798.928 kWh (AR25 p.20) ÷ média de membros 891k→923k (AR25 p.13); perímetro grupo, só próprias
- SATS [classe 6]: E01 94.749 MWh (AR25 p.54) ÷ média de membros 733k→755k (AR25 p.8/AR24); perímetro grupo
- já coletado: —; sem fonte identificável: SF, PF, VIVA

**6. G20 — Republicações contábeis** (risk_panel; materialidade fin=high;imp=low)
- SF [classe 3]: FRE26 item 2.3 (p.95) não lido; DFPs 2021-2022 versão 2 (comparativos reapresentados)
- PF [classe 3]: 10K25 capa: caixas de "error corrections/restatements" (verificar marcação); ESG25 p.55 nota 32 reapresenta dados ESG
- TGG [classe 3]: AR25 p.2/p.13: FCF de 2024 reapresentado (APM, não demonstração contábil): verificar
- SATS [classe 3]: AR25 p.100: "Comparative figures have not been restated" (amostrado)
- já coletado: BF; sem fonte identificável: VIVA

**7. S27 — Preço médio por aluno** (context_only; materialidade fin=low;imp=medium)
- SF [classe 3]: REL4T25: tíquete médio por região (seção não extraída); RS25 p.34 cita +12%
- BF [classe 6]: receita de memberships ÷ média de memberships (AR25 Business and financial review, p.21)
- TGG [classe 3]: AR25 p.12: ARPMM (receita média por membro por mês), +4% (amostrado)
- VIVA [classe 6]: receita de memberships ÷ média de membros próprios (AR25 p.14); marca: rede mista próprias/franquias
- já coletado: SATS; sem fonte identificável: PF

**8. E15 — Intensidade de carbono por receita** (context_only; materialidade fin=medium;imp=medium)
- SF [classe 6]: (E11+E12 Brasil, RS25 p.37) ÷ receita líquida do segmento Brasil (REL4T25/DFP25); marca: Escopo 2 sem método declarado
- PF [classe 6]: (E11+E12 próprias, ESG25 p.47) ÷ receita do segmento Corporate-owned clubs (10K25, nota de segmentos); não usar receita consolidada
- TGG [classe 6]: (1.554+8.040 tCO2e, AR25 p.20) ÷ receita £244,9 mi (AR25 p.55)
- já coletado: BF, SATS; sem fonte identificável: VIVA

**9. G28 — Divulgação de riscos ESG** (not_scored; materialidade fin=low;imp=low)
- SF [classe 3]: RS25 pp.76-77 categorias de riscos; FRE26 4.1 pp.126-163 (qualitativo)
- BF [classe 3]: AR25 pp.28-37: DMA e gestão de riscos (qualitativo)
- PF [classe 3]: ESG25 pp.24-25: riscos ambientais (qualitativo)
- TGG [classe 3]: AR25 pp.21-23: TCFD e riscos (qualitativo)
- SATS [classe 3]: AR25 pp.34-35: riscos de sustentabilidade (qualitativo)
- VIVA [classe 3]: AR25 pp.15-16: riscos listados sem ambientais/sociais; clima só como AASB S2 (p.33)
- já coletado: —; sem fonte identificável: —

**10. S30 — Satisfação e NPS** (pillar_score; materialidade fin=high;imp=medium)
- SF [classe 3]: NPS 73 (RS25 p.26; FRE26 p.29); FRE26 p.93 descreve pesquisa eletrônica diária com metodologia NPS — falta amostra; contradição: FRE26 dá 70 em dez/2024 × RS25 72
- já coletado: —; sem fonte identificável: BF, PF, TGG, SATS, VIVA

**11. S08 — Participação feminina na liderança** (pillar_score; materialidade fin=low;imp=medium)
- PF [classe 2]: 4 executive officers (PRX26) com gênero deduzido de tratamento: fora por V-2/R-7; ESG25 p.43 traz % mulheres em manager+ (recorte amplo) — decisão de nível de liderança
- já coletado: SF, BF, TGG, SATS, VIVA; sem fonte identificável: —

**12. S26 — Crescimento da base de alunos** (context_only; materialidade fin=low;imp=low)
- BF [classe 3]: AR25 p.9: "4.82 million memberships, a 13% increase" (amostrado)
- PF [classe 6]: S25 20,8 mi ÷ 19,7 mi − 1 (10K25; ESG24), sistema
- TGG [classe 6]: S25 923k ÷ 891k − 1 (AR25 p.13)
- VIVA [classe 3]: AR25 pp.9-10: "Memberships increased to a record 620,902" (crescimento citado; amostrado)
- já coletado: SF, SATS; sem fonte identificável: —

**13. G31 — Controles de privacidade** (not_scored; materialidade fin=high;imp=medium)
- SF [classe 3]: RS25 p.79; FRE26 5.3 (qualitativo; pontuação metodológica)
- BF [classe 3]: AR25 pp.65, 70, 101: DPO, NOREA PCF, ISO 27001 (qualitativo)
- SATS [classe 3]: AR25 pp.18, 56: GDPR e política de privacidade (qualitativo)
- já coletado: PF, TGG; sem fonte identificável: VIVA

**14. G17 — Transações com partes relacionadas** (context_only; materialidade fin=medium;imp=low)
- TGG [classe 3]: AR25 nota 28 (p.69) transações com partes relacionadas
- SATS [classe 3]: AR25 nota 24 (pp.77-79)
- VIVA [classe 3]: AR25 p.41 e p.24: imóveis de partes relacionadas arrendados
- já coletado: SF, BF, PF; sem fonte identificável: —

**15. S23 — Cobertura do canal de denúncias** (context_only; materialidade fin=low;imp=medium)
- TGG [classe 3]: AR25 pp.32, 37: arranjos de whistleblowing revisados pelo Comitê de Auditoria (qualitativo)
- SATS [classe 3]: AR25 pp.62, 65-66: processo de whistleblowing descrito; 228 reclamações por canais (registrado em S22); cobertura % não publicada
- VIVA [classe 3]: CGS25 pp.2, 9: Whistleblower Policy (qualitativo)
- já coletado: SF, BF, PF; sem fonte identificável: —

**16. E12 — Emissões Scope 2, location-based** (context_only; materialidade fin=medium;imp=medium)
- SATS [classe 2]: conflito 3.287 (tabela E1-6, p.53) × 3.274 (narrativa) em Silver; decisão 1 do architect = 3.287; falta registrar a resolução (data-engineer)
- já coletado: SF, BF, PF, TGG; sem fonte identificável: VIVA

**17. G38 — Gestão de riscos climáticos** (not_scored; materialidade fin=medium;imp=low)
- SF [classe 3]: FRE26 7.1(f) pp.219-220; 1.9 p.54 (não adota TCFD); qualitativo
- BF [classe 3]: AR25 pp.38-41, 128: análise de cenários e reunião especial do ARC (qualitativo)
- PF [classe 3]: CRS e ESG25 p.26 (qualitativo; avaliação de 2023)
- TGG [classe 3]: AR25 pp.21-22, 38-41: relatório TCFD (qualitativo)
- já coletado: SATS; sem fonte identificável: VIVA

**18. S19 — Cobertura de treinamento em segurança** (context_only; materialidade fin=medium;imp=medium)
- TGG [classe 3]: GRI25 p.11 (GRI 403-5) treinamento de SST (amostrado; % não confirmado)
- SATS [classe 3]: AR25 p.18: treinamento de primeiros socorros para equipes (qualitativo)
- já coletado: PF; sem fonte identificável: SF, BF, VIVA

**19. S05 — Remuneração média** (not_scored; materialidade fin=medium;imp=medium)
- BF [classe 6]: AR25 p.61: CEO pay ratio publicado → remuneração mediana = remuneração do CEO (relatório de remuneração) ÷ razão; mediana, não média
- PF [classe 3]: PRX26 p.62: remuneração anual total do empregado mediano (CEO pay ratio 422:1) — mediana, não média
- TGG [classe 3]: AR25 p.45: tabela de CEO pay ratio com remuneração do empregado no 25º, 50º e 75º percentis — mediana, não média
- já coletado: —; sem fonte identificável: SF, SATS, VIVA

**20. E37 — Cobertura ambiental de fornecedores** (context_only; materialidade fin=low;imp=medium)
- PF [classe 2]: observação em Silver é % do gasto em materiais com atributo ambiental (ESG25 p.49), não cobertura de avaliação de fornecedores: reclassificar como contexto
- TGG [classe 7]: PX-E37-SBTSPEND: 27,0% do gasto com fornecedores com SBT (AR25 p.17)
- SATS [classe 3]: AR25 pp.50 e 69: avaliação de fornecedores citada qualitativamente (indício)
- já coletado: SF; sem fonte identificável: BF, VIVA

**21. S03 — Turnover voluntário** (context_only; materialidade fin=high;imp=medium)
- VIVA [classe 3]: WGEA Employee Data Tables 2026, Tabela 3 Q5 "voluntarily resigned" por gênero/categoria ÷ 2.256 empregados (p.1); período WGEA 2025-26 a confirmar (provável abr/2025–mar/2026)
- já coletado: —; sem fonte identificável: SF, BF, PF, TGG, SATS

**22. G02 — Diversidade do conselho** (not_scored; materialidade fin=low;imp=low)
- BF [classe 6]: tabela de composição do Conselho de Supervisão (gênero, ano de nascimento, nacionalidade; AR25 pp.107-108) → índice de diversidade (fórmula a definir)
- TGG [classe 3]: AR25 p.29: origem étnica do conselho e do comitê executivo (Listing Rules UK)
- SATS [classe 3]: AR25 p.25: composição do conselho; política de diversidade p.56
- VIVA [classe 6]: CGS25 p.5: % por gênero; outras dimensões não quantificadas
- já coletado: SF, PF; sem fonte identificável: —

**23. G36 — Due diligence** (context_only; materialidade fin=low;imp=low)
- BF [classe 3]: AR25 pp.70-72: declaração de due diligence (ESRS 2 GOV-4) referenciada; métrica não localizada
- TGG [classe 3]: GRI25 p.17: due diligence de processadores de dados (indício)
- SATS [classe 3]: AR25 pp.33-34: ciclo de due diligence (ESRS; qualitativo)
- já coletado: —; sem fonte identificável: SF, PF, VIVA

**24. E35 — Vida útil média dos equipamentos** (not_scored; materialidade fin=low;imp=low)
- PF [classe 3]: 10K25 nota de imobilizado (vida útil de equipamentos), não extraída
- TGG [classe 3]: AR25 notas contábeis: vida útil do imobilizado (equipamentos), não extraída
- SATS [classe 3]: AR25 notas: vida útil contábil do imobilizado (pp.50-54 sem dado ambiental)
- VIVA [classe 3]: AR25 pp.31-32 política de depreciação, não extraída
- já coletado: SF, BF; sem fonte identificável: —

**25. E17 — Variação anual das emissões** (not_scored; materialidade fin=medium;imp=medium)
- PF [classe 6]: (E11+E12 2025) ÷ (E11+E12 2024) − 1, clubes próprios (ESG25 p.47; ESG24)
- SATS [classe 6]: (139+3.287) ÷ (140+3.781) − 1 (AR25 p.53; AR24)
- já coletado: BF, TGG; sem fonte identificável: SF, VIVA

**26. E06 — Percentual de unidades abastecidas por energia renovável** (context_only; materialidade fin=medium;imp=medium)
- SF [classe 7]: PX-E06-UNITCOUNT: 370 unidades BR mercado livre/GD + 6 CO solar (RS25 p.39); % exigiria provar atributo renovável e denominador por país (REL4T25)
- TGG [classe 3]: SECR25 p.6: sites com controle da energia comprada "powered by 100% renewable electricity"; nº de sites com controle não extraído (amostrado)
- já coletado: —; sem fonte identificável: BF, PF, SATS, VIVA

**27. G06 — Mandato médio dos conselheiros** (context_only; materialidade fin=low;imp=low)
- BF [classe 6]: anos de entrada dos 6 membros (AR25 p.125) → mandato médio = média(2025 − ano)
- VIVA [classe 3]: AR25 pp.12-13 perfis dos conselheiros (datas de nomeação, não extraídas)
- já coletado: TGG; sem fonte identificável: SF, PF, SATS

**28. E24 — Consumo por visita** (context_only; materialidade fin=low;imp=medium)
- PF [classe 6]: E21 próprias 148.932 mil galões (ESG25 p.48, inclui CSC) ÷ check-ins dos clubes próprios (CTX-VISITS); captação, não consumo
- já coletado: —; sem fonte identificável: SF, BF, TGG, SATS, VIVA

**29. E20 — Investimentos em descarbonização** (context_only; materialidade fin=low;imp=low)
- BF [classe 3]: AR25 nota 2.3: investimentos em solar/bombas de calor citados; valor não localizado (leitura incompleta)
- TGG [classe 3]: AR25 p.21 "investment in energy efficiency" (indício por busca textual; valor não confirmado)
- já coletado: —; sem fonte identificável: SF, PF, SATS, VIVA

**30. E36 — Cobertura de gestão de resíduos** (context_only; materialidade fin=low;imp=low)
- PF [classe 3]: ESG25 p.30 "Corporate club waste management practices" (qualitativo; cobertura % não confirmada)
- TGG [classe 3]: AR25 p.20 / SR25 p.5 linha "Waste Management" (amostrado; é emissão de Escopo 3, não cobertura): verificar
- já coletado: —; sem fonte identificável: SF, BF, SATS, VIVA

### 5.1 Os 15 alvos de coleta de maior prioridade (célula a célula)

Ordem: primeiro as células de indicadores pontuáveis (por rank), depois as de contexto com valor numérico (por rank);
indicadores só qualitativos (G28, G31, G38) ficam fora desta lista. “Agente” é sugestão para o `architect`.

| # | Ind. (rank) | Empresa | Classe | Alvo exato | Agente |
|---|---|---|---|---|---|
| 1 | E16/E12 (1) | SATS | 2 | AR25 p.53, tabela ESRS E1-6: registrar em Silver a resolução do conflito de Escopo 2 (3.287 confirmado; 3.274 rejeitado), decisão 1 do architect | data-engineer |
| 2 | E16 (1) | BF | 6 | (6.851 + 23.216) ÷ 4,82 mi (AR25 p.44 e p.9) = 6,24 kg CO2e/membership; decidir a tolerância ao perímetro (39 Clever Fit fora do denominador) | architect, depois data-engineer |
| 3 | E16 (1) | SF | 4 | Registro Público de Emissões (Programa Brasileiro GHG Protocol/FGV): limites organizacionais e unidades do inventário 2025 (RS25 p.37 só diz “Dados do Brasil”) | research |
| 4 | S02 (2) | SATS | 2 | AR25 p.62, Note S1.1: decidir se a definição ESRS S1-6 (saídas ÷ média de empregados) pode ser presumida; com isso S02 fica com 3 pares (descritivo) | architect |
| 5 | S06 (3) | SF | 4 | Relatório de Transparência Salarial e de Critérios Remuneratórios (Lei 14.611/2023), publicações de 2025/2026 dos CNPJs da SF | research |
| 6 | S06 (3) | VIVA | 4 | WGEA, gender pay gap do empregador (Viva Leisure People Pty Ltd), ciclo mais recente | research |
| 7 | S30 (10) | SF | 3 | FRE26 p.93 (método NPS: pesquisa eletrônica diária) + procurar amostra; resolver 70 (FRE26 p.29) × 72 (RS25 p.26) para dez/2024. Não leva S30 a 4 pares | document-intelligence |
| 8 | E10 (4) | TGG, SATS, BF, PF, SF | 6 | 5 células: fórmulas do §6 com E01 já em Silver | data-engineer |
| 9 | E03 (5) | TGG, SATS, BF | 6 | 3 células: fórmulas do §6 com E01 e S25 já em Silver | data-engineer |
| 10 | G20 (6) | SF | 3 | FRE26 item 2.3 (p.95): natureza das reapresentações | document-intelligence |
| 11 | G20 (6) | PF | 3 | 10K25, capa: caixas de “error corrections/restatements” | document-intelligence |
| 12 | S27 (7) | TGG | 3 | AR25 p.12: valor do ARPMM | document-intelligence |
| 13 | S27 (7) | SF | 3 | REL4T25: tíquete médio por região | document-intelligence |
| 14 | E15 (8) | TGG | 6 | 9.594 tCO2e ÷ £244,9 mi (AR25 p.20 e p.55) = 39,2 tCO2e/£ mi | data-engineer |
| 15 | S26 (12) | BF | 3 | AR25 p.9: “4.82 million memberships, a 13% increase” (amostrado) | document-intelligence |

## 6. Indicadores derivados possíveis (classe 6)

Teste de viabilidade com os valores já em Silver (contas à mão, não gravadas; nenhuma vai para nota sem harmonização).

| Ind. | Empresa | Fórmula | Numerador | Denominador | Perímetro | Teste |
|---|---|---|---|---|---|---|
| E16 | BF | (E11 + E12 loc.) ÷ alunos | 6.851 + 23.216 tCO2e (AR25 p.44) | 4,82 mi memberships Basic-Fit (AR25 p.9) | grupo; denominador sem os 39 Clever Fit sob controle desde 10/11/2025 | 6,24 kg/membership. **Viável sob decisão** |
| E10 | SF | E01ₜ ÷ E01ₜ₋₁ − 1 | 992.376 GJ (RS25 p.41) | 806.433 GJ (RS24) | unidades com fatura: 993 → 1.206 | +23,1%; não same-store |
| E10 | BF | idem | 298.309 MWh | 259.404 MWh (AR25 p.41) | grupo; Clever Fit em 2025 | +15,0%; perímetro mudou |
| E10 | PF | idem | 479.764.473 kBtu | 429.914.548 kBtu (ESG25 p.46) | clubes próprios sem CSC | +11,6%; nº de clubes mudou |
| E10 | TGG | idem | 53.798.928 kWh | 52.553.498 kWh (AR25 p.20) | grupo | +2,4% |
| E10 | SATS | idem | 94.749 MWh | 101.356 MWh (AR25 p.54) | grupo | −6,5% |
| E03 | TGG | E01 ÷ média de membros | 53.798.928 kWh | (891k + 923k) ÷ 2 (AR25 p.13) | grupo, só próprias | 59,3 kWh/membro |
| E03 | SATS | idem | 94.749 MWh | (733k + 755k) ÷ 2 | grupo | 127,4 kWh/membro |
| E03 | BF | idem | 298.309 MWh | (4,25 + 4,82 mi) ÷ 2 | E01 inclui Clever Fit; denominador não | 65,8 kWh/membership, com marca |
| E15 | TGG | (E11 + E12 loc.) ÷ receita | 9.594 tCO2e | £244,9 mi (AR25 p.55) | grupo | 39,2 tCO2e/£ mi |
| E15 | PF | idem | 40.727 tCO2e (clubes próprios) | receita do segmento de clubes próprios (10K25) | próprias | não testado (receita de segmento não extraída) |
| E15 | SF | idem | E11 + E12 Brasil (RS25 p.37) | receita do segmento Brasil (REL4T25) | Brasil | não testado; Escopo 2 sem método |
| E17 | PF | emissõesₜ ÷ emissõesₜ₋₁ − 1 | 6.665 + 34.062 | 4.827 + 32.585 (ESG24) | clubes próprios | +8,9% |
| E17 | SATS | idem | 139 + 3.287 | 140 + 3.781 (AR24) | grupo | −12,6% (depende do conflito de Escopo 2) |
| E32 | PF | aterro ÷ total | 11.485 tons | 14.523 tons (ESG25 p.49) | próprias | 79,1%; massa contratada, não pesada |
| E24 | PF | E21 × 1.000 ÷ visitas | 148.932 mil galões | check-ins dos clubes próprios (CTX-VISITS) | próprias (E21 inclui CSC) | não testado (CTX-VISITS não consultado) |
| E09 | SF | unidades monitoradas ÷ unidades | Chile 19, Colômbia 109 (RS25 p.40) | unidades próprias por país (REL4T25) | parcial | não testado |
| S26 | PF | S25ₜ ÷ S25ₜ₋₁ − 1 | 20,8 mi | 19,7 mi (“approximately”) | sistema | +5,6% |
| S26 | TGG | idem | 923k | 891k | grupo | +3,6% |
| S27 | BF, VIVA | receita de memberships ÷ média de membros | AR25 | AR25 | BF próprias; VIVA rede mista | não testado |
| S05 | BF | remuneração do CEO ÷ CEO pay ratio | AR25 relatório de remuneração | AR25 p.61 | grupo | não testado; dá mediana, não média |
| G06 | BF | média (2025 − ano de entrada) | 2016, 2016, 2017, 2023, 2023, 2025 (AR25 p.125) | 6 membros | Conselho de Supervisão | 5,0 anos |
| G02, S09 | BF, VIVA | índice composto | composição por gênero, idade, nacionalidade | — | conselho / alta gestão | não testado: a fórmula do índice não está definida no dicionário |

### T8. Todas as células classe 6

- E03 / basic-fit: E01 298.309 MWh (AR25 p.41) ÷ média de memberships Basic-Fit (4,25→4,82 mi, AR25 p.9); marca: E01 inclui 39 Clever Fit desde 10/11/2025
- E03 / sats: E01 94.749 MWh (AR25 p.54) ÷ média de membros 733k→755k (AR25 p.8/AR24); perímetro grupo
- E03 / the-gym-group: E01 53.798.928 kWh (AR25 p.20) ÷ média de membros 891k→923k (AR25 p.13); perímetro grupo, só próprias
- E09 / smartfit: contagens por país (RS25 p.40: Chile 19, Colômbia 109) ÷ unidades próprias por país (REL4T25); perímetro parcial
- E10 / basic-fit: 298.309 ÷ 259.404 MWh − 1 (AR25 p.41); perímetro mudou (Clever Fit 2025)
- E10 / planet-fitness: E01 clubes próprios 479.764.473 ÷ 429.914.548 kBtu − 1 (ESG25 p.46; ESG24); nº de clubes mudou
- E10 / sats: 94.749 ÷ 101.356 MWh − 1 (AR25 p.54; AR24)
- E10 / smartfit: E01 2025 992.376 GJ ÷ E01 2024 806.433 GJ (RS25 p.41; RS24) − 1; perímetro mudou (993→1.206 unidades): não same-store
- E10 / the-gym-group: 53.798.928 ÷ 52.553.498 kWh − 1 (AR25 p.20; AR24)
- E15 / planet-fitness: (E11+E12 próprias, ESG25 p.47) ÷ receita do segmento Corporate-owned clubs (10K25, nota de segmentos); não usar receita consolidada
- E15 / smartfit: (E11+E12 Brasil, RS25 p.37) ÷ receita líquida do segmento Brasil (REL4T25/DFP25); marca: Escopo 2 sem método declarado
- E15 / the-gym-group: (1.554+8.040 tCO2e, AR25 p.20) ÷ receita £244,9 mi (AR25 p.55)
- E16 / basic-fit: (6.851+23.216 tCO2e, AR25 p.44) ÷ 4,82 mi memberships Basic-Fit (AR25 p.9); denominador exclui 39 Clever Fit sob controle desde 10/11/2025 (~0,3% das emissões estimado, não verificado): exige decisão de tolerância de perímetro do architect
- E17 / planet-fitness: (E11+E12 2025) ÷ (E11+E12 2024) − 1, clubes próprios (ESG25 p.47; ESG24)
- E17 / sats: (139+3.287) ÷ (140+3.781) − 1 (AR25 p.53; AR24)
- E24 / planet-fitness: E21 próprias 148.932 mil galões (ESG25 p.48, inclui CSC) ÷ check-ins dos clubes próprios (CTX-VISITS); captação, não consumo
- E32 / planet-fitness: 11.485 ÷ 14.523 tons = 79,1% (ESG25 p.49); herda a limitação de massa contratada
- G02 / basic-fit: tabela de composição do Conselho de Supervisão (gênero, ano de nascimento, nacionalidade; AR25 pp.107-108) → índice de diversidade (fórmula a definir)
- G02 / viva-leisure: CGS25 p.5: % por gênero; outras dimensões não quantificadas
- G06 / basic-fit: anos de entrada dos 6 membros (AR25 p.125) → mandato médio = média(2025 − ano)
- S05 / basic-fit: AR25 p.61: CEO pay ratio publicado → remuneração mediana = remuneração do CEO (relatório de remuneração) ÷ razão; mediana, não média
- S09 / basic-fit: AR25 pp.58-59, 108: gênero da alta gestão e distribuição etária publicados → índice composto (fórmula a definir)
- S26 / planet-fitness: S25 20,8 mi ÷ 19,7 mi − 1 (10K25; ESG24), sistema
- S26 / the-gym-group: S25 923k ÷ 891k − 1 (AR25 p.13)
- S27 / basic-fit: receita de memberships ÷ média de memberships (AR25 Business and financial review, p.21)
- S27 / viva-leisure: receita de memberships ÷ média de membros próprios (AR25 p.14); marca: rede mista próprias/franquias

Classe 2 (dado existe, falta associação ou decisão):

### T9. Todas as células classe 2

- E12 / sats: conflito 3.287 (tabela E1-6, p.53) × 3.274 (narrativa) em Silver; decisão 1 do architect = 3.287; falta registrar a resolução (data-engineer)
- E16 / sats: (139+3.287) ÷ 755.000 = 4,54 kg/aluno; bloqueado pelo conflito de Escopo 2 em Silver (ver E12)
- E37 / planet-fitness: observação em Silver é % do gasto em materiais com atributo ambiental (ESG25 p.49), não cobertura de avaliação de fornecedores: reclassificar como contexto
- S02 / sats: 23,33% em Silver (AR25 p.62, Note S1.1); fora por definição não declarada e efeito pontual de qualidade de dado: SATS reporta sob ESRS (S1-6 define saídas ÷ média de empregados) — decisão do architect sobre presumir a definição ESRS
- S08 / planet-fitness: 4 executive officers (PRX26) com gênero deduzido de tratamento: fora por V-2/R-7; ESG25 p.43 traz % mulheres em manager+ (recorte amplo) — decisão de nível de liderança
- S21 / smartfit: 26 ocorrências e 13 processos (RS25 p.73) com perímetros divergentes; evento smartfit-2025-003 (TJSP, discriminação) em _controversies ainda não associado à célula

## 7. Proxies candidatos (classe 7), sempre fora da nota do original

Os proxies abaixo já estão em `config/scoring/proxy_metrics_v0.3.yaml`, salvo o PX-E02-ELECPERCLUB (proposta nova).
Nenhum entra na nota ou na cobertura do indicador original nem do pilar; só aparecem lado a lado, sem posto.

### 7.1 PX-E02-ELECPERCLUB (novo, proposta)

- **Indicador original:** E02, consumo de energia por academia.
- **Definição operacional:** eletricidade consumida por academia em operação, no mesmo perímetro do numerador.
- **Fórmula:** eletricidade (MWh) ÷ média das academias do perímetro (início + fim ÷ 2; quando só houver a contagem do
  perímetro medido, usar essa contagem com marca).
- **Numerador e denominador:** E01 com `basis: electricity_only` ou `electricity_kwh`; `CTX-CLUBS-*` do mesmo rótulo de
  perímetro.
- **Fonte:** SF RS25 p.41 (275.660.071 kWh; 1.206 unidades com fatura); TGG AR25 p.20 (44.542.501 kWh) e p.13 (245 →
  260 academias); BF AR25 p.41, SATS AR25 p.54 e PF ESG25 p.46 (desagregação por vetor a extrair, classe 3).
- **Período:** exercício fiscal 2025 (todos terminam em 31/12, exceto VIVA, sem dado).
- **Perímetro:** unidades próprias com consumo medido; franquias fora.
- **Limitações:** ignora combustíveis e calor distrital, que pesam no norte da Europa (TGG gás 8,3 GWh; SATS calor
  distrital); favorece climas quentes sem aquecimento a gás; não ajusta tamanho, horário nem clima; SF mede só unidades
  com fatura e exclui o Peru.
- **Relação conceitual:** componente do numerador de E02 (a eletricidade é a maior parte da energia em todos os pares).
- **Justificativa:** é o único caminho para pôr a SF ao lado dos pares em energia sem imputar combustíveis que a empresa
  declara não controlar.
- **Comparabilidade entre empresas:** baixa a média; viável hoje para SF (228,6 MWh/unidade) e TGG (176,4 MWh/academia);
  BF, SATS e PF dependem de extrair a eletricidade por vetor.
- **Alternativa considerada e recusada:** estimar combustíveis da SF por fator setorial (imputação).

### 7.2 Proxies existentes aplicáveis às células classe 7

| Proxy | Original | Definição (resumo) | Empresa: valor e fonte | Por que não é o original / limitação | Comparabilidade |
|---|---|---|---|---|---|
| PX-E05-ELEC | E05 | % renovável da eletricidade | SF 30,11% (RS25 p.41); TGG ~92% (SASB25 p.1) | denominador não é a energia total; TGG publica valor aproximado | baixa: presença de gás muda a relação |
| PX-E06-UNITCOUNT | E06 | nº de unidades com suprimento renovável | SF 370 BR, 6 CO (RS25 p.39) | sem denominador; mercado livre ≠ renovável comprovado | nenhuma (absoluto) |
| PX-E16-PERCLUB | E16 | (E11 + E12 loc.) por academia | PF (6.665 + 34.062) ÷ clubes próprios (ESG25 p.47) | denominador é academia, não aluno | média, mesmo perímetro exigido |
| PX-E22-WDLPERCLUB | E22 | retirada de água por academia | SF 777 ML ÷ 478 (RS25 p.42); PF 148.932 mil galões ÷ 292 (ESG25 p.48) | retirada ≠ consumo; unidade do galão não declarada (PF) | baixa |
| PX-E34-REVLOGMASS | E34 | massa à logística reversa | SF 8,34 t + 0,83 t (RS25 p.38) | sem total descartado | nenhuma (absoluto) |
| PX-E37-SBTSPEND | E37 | % do gasto com fornecedores com SBT | TGG 27,0% (AR25 p.17) | atributo do fornecedor, não avaliação | nenhuma (1 empresa) |
| PX-S04-SICKLEAVE | S04 | licença médica | SATS 5,3% (AR25 p.61) | parte da ausência; base não declarada | nenhuma (1 empresa) |
| PX-S06-FMRATIO | S06 | razão M/H por categoria ou contrato | SATS 92% fixo, 107% horista (AR25 p.61) | razões não se agregam sem pesos | baixa |
| PX-S17-REPORT1M | S17 | acidentes de comunicação obrigatória por milhão de h | SF 1,83 (RS25 p.57) | critério legal por país | baixa |
| PX-S17-ALLACC1M | S17 | todos os acidentes por milhão de h | BF 48,47 (AR25 p.62) | inclui primeiros socorros | baixa |
| PX-S17-PER1000EMP | S17 | casos registráveis por 1.000 empregados | TGG 0 (SASB25; GRI25 pp.12-13) | sem horas | baixa |
| PX-S35-CFATCOUNT | S35 | nº de fatalidades de clientes | SF 0 (RS25 p.26) | contagem, não taxa por visitas; ver alerta no §8 | nenhuma |
| PX-G05-FLOOR75 | G05 | piso de 75% de presença com comitês | PF (PRX26 p.28) | piso, não taxa | nenhuma |

Para todos: período 2025, perímetro como publicado, justificativa e relação conceitual em `proxy_metrics_v0.3.yaml`.

## 8. O que não pode ser obtido, e achados que exigem decisão

Indicadores pontuáveis, células sem fonte identificável (evidência):

### T11. Células classe 8 dos indicadores pontuáveis (evidência)

- E02 / viva-leisure: sem energia publicada (AR25/AR26); AR25 p.33 e AR26 p.73: Viva "avalia" AASB S2 (entidade Tier 2), sem dado; primeira divulgação obrigatória futura
- E05 / viva-leisure: sem energia (AR25/AR26); AR25 p.33 e AR26 p.73: Viva "avalia" AASB S2 (entidade Tier 2), sem dado; primeira divulgação obrigatória futura
- E16 / viva-leisure: AR25 p.33 e AR26 p.73: Viva "avalia" AASB S2 (entidade Tier 2), sem dado; primeira divulgação obrigatória futura
- E22 / basic-fit: água avaliada como não material na DMA (AR25 p.35; índice ESRS p.76)
- E22 / sats: nota not_available: ?  ausente
- E22 / the-gym-group: nota not_available: ?  ausente
- E22 / viva-leisure: nota not_available: ?  ausente
- E30 / basic-fit: nota not_available: ?  ausente
- E30 / planet-fitness: publicado 14.523 "tons" (ESG25 p.49), massa contratada para coleta e unidade ambígua; notas 11-12 (p.55) não esclarecem; só a empresa pode resolver
- E30 / sats: nota not_available: ?  ausente
- E30 / smartfit: nota not_available: ?  ausente
- E30 / viva-leisure: nota not_available: ?  ausente
- E31 / basic-fit: nota not_available: ?  ausente
- E31 / planet-fitness: mesma limitação de E30 (massas contratadas, não pesadas, ESG25 p.49)
- E31 / sats: nota not_available: ?  ausente
- E31 / smartfit: nota not_available: ?  ausente
- E31 / viva-leisure: nota not_available: ?  ausente
- E34 / basic-fit: AR25 p.46: só peso de equipamento adquirido (2,90 t/clube) e "smart refurbishment" sem meta nem %
- E34 / sats: AR25 p.52: vida útil estendida por reparos, sem %
- E34 / the-gym-group: busca em AR25/SR25/GRI25 sem % de reúso (só capex de reposição, AR25 p.73)
- E34 / viva-leisure: nota not_available: ?  ausente
- G05 / smartfit: nota not_available: ?  ausente
- G21 / viva-leisure: nota not_available: ?  ausente
- G22 / viva-leisure: nota not_available: ?  ausente
- S02 / planet-fitness: ESG25 (lido por inteiro) e 10K25 Item 1 Human Capital sem taxa de turnover
- S02 / the-gym-group: GRI25 p.8 (GRI 401-1) só contratações (954); AR25/SR25 sem desligamentos
- S02 / viva-leisure: AR25 sem turnover; WGEA traz só pedidos de demissão (ver S03)
- S06 / planet-fitness: ESG25 p.19: só declaração de ausência de gap estatisticamente significativo; sem obrigação legal de publicação nos EUA
- S17 / sats: índice ESRS AR25 p.73: S1-14 NM; nenhum acidente publicado
- S17 / viva-leisure: nota not_available: ?  ausente
- S18 / basic-fit: nota not_available: ?  ausente
- S18 / planet-fitness: nota not_available: ?  ausente
- S18 / sats: índice ESRS AR25 p.73: dias perdidos NM
- S18 / smartfit: nota not_available: ?  ausente
- S18 / the-gym-group: nota not_available: ?  ausente
- S18 / viva-leisure: nota not_available: ?  ausente
- S30 / basic-fit: AR25: busca "NPS/net promoter" sem ocorrência
- S30 / planet-fitness: ESG25 p.9: só "NPS três vezes acima da média" (Espanha), sem valor; Listen360 sem nota publicada
- S30 / sats: AR25: só eNPS de empregados (p.32); relatórios trimestrais Q3/Q4 2025 (FactSet) sem NPS de clientes
- S30 / the-gym-group: AR25 p.2: 94% de notas 4-5 não é NPS; busca "NPS/net promoter" sem ocorrência
- S30 / viva-leisure: nota not_available: ?  ausente

Indicadores sem fonte identificável em nenhuma das seis empresas:

### T12. Indicadores com classe 8 em todas as seis empresas

- E23 Consumo por aluno (context_only)
- E28 Cobertura de planos de gestão hídrica (context_only)
- S11 Investimento em treinamento (context_only)
- S16 LTIFR (context_only)
- S18 Dias perdidos por acidentes (pillar_score)
- S29 Taxa de resolução de reclamações (context_only)
- S38 Fornecedores submetidos a critérios sociais (context_only)
- S39 Reclamações comunitárias (risk_panel)
- G15 Tempo de resolução de denúncias (context_only)
- G18 Casos de fraude (risk_panel)
- G25 Cumprimento de metas vencidas (not_scored)
- G34 Não conformidades em franquias (risk_panel)
- G40 Auditoria interna ESG (context_only)

Fontes externas candidatas (classe 4), todas a confirmar pelo `research`:

### T10. Todas as células classe 4

- E16 / smartfit: perímetro do inventário só "Dados do Brasil" (RS25 p.37, nota 1); candidato: Registro Público de Emissões (Programa GHG Protocol Brasil/FGV) com limites organizacionais; a confirmar pelo research
- E27 / basic-fit: água não material na DMA (AR25 p.35), mas estresse hídrico aparece na análise de cenários (p.41); geoespacial: endereços das unidades (sites das empresas) × WRI Aqueduct 4.0 / ThinkHazard / Copernicus; a confirmar pelo research e geospatial-climate
- E27 / planet-fitness: CRS e ESG24 sem % de unidades; geoespacial: endereços das unidades (sites das empresas) × WRI Aqueduct 4.0 / ThinkHazard / Copernicus; a confirmar pelo research e geospatial-climate
- E27 / sats: AR25 p.49 cita escassez hídrica qualitativamente; geoespacial: endereços das unidades (sites das empresas) × WRI Aqueduct 4.0 / ThinkHazard / Copernicus; a confirmar pelo research e geospatial-climate
- E27 / the-gym-group: AR25 pp.20-22 qualitativo; geoespacial: endereços das unidades (sites das empresas) × WRI Aqueduct 4.0 / ThinkHazard / Copernicus; a confirmar pelo research e geospatial-climate
- E27 / viva-leisure: geoespacial: endereços das unidades (sites das empresas) × WRI Aqueduct 4.0 / ThinkHazard / Copernicus; a confirmar pelo research e geospatial-climate
- E38 / basic-fit: AR25 p.41: perigos físicos por horizonte, sem % de clubes; geoespacial: endereços das unidades (sites das empresas) × WRI Aqueduct 4.0 / ThinkHazard / Copernicus; a confirmar pelo research e geospatial-climate
- E38 / planet-fitness: CRS pp.4-6: impactos modelados em US$, sem % de clubes; geoespacial: endereços das unidades (sites das empresas) × WRI Aqueduct 4.0 / ThinkHazard / Copernicus; a confirmar pelo research e geospatial-climate
- E38 / sats: AR25 pp.49-51 qualitativo; geoespacial: endereços das unidades (sites das empresas) × WRI Aqueduct 4.0 / ThinkHazard / Copernicus; a confirmar pelo research e geospatial-climate
- E38 / smartfit: RS25 e FRE26 sem % de unidades expostas; geoespacial: endereços das unidades (sites das empresas) × WRI Aqueduct 4.0 / ThinkHazard / Copernicus; a confirmar pelo research e geospatial-climate
- E38 / viva-leisure: geoespacial: endereços das unidades (sites das empresas) × WRI Aqueduct 4.0 / ThinkHazard / Copernicus; a confirmar pelo research e geospatial-climate
- E39 / basic-fit: registros públicos de fiscalização ambiental (autoridades ambientais NL/BE/FR/ES); a confirmar pelo research; expectativa baixa
- E39 / planet-fitness: registros públicos de fiscalização ambiental (EPA ECHO); a confirmar pelo research; expectativa baixa
- E39 / sats: registros públicos de fiscalização ambiental (Miljødirektoratet); a confirmar pelo research; expectativa baixa
- E39 / smartfit: registros públicos de fiscalização ambiental (IBAMA autos de infração dados abertos, CETESB; evento de 2021 já em _controversies); a confirmar pelo research; expectativa baixa
- E39 / the-gym-group: registros públicos de fiscalização ambiental (Environment Agency public register); a confirmar pelo research; expectativa baixa
- E39 / viva-leisure: registros públicos de fiscalização ambiental (EPAs estaduais AU); a confirmar pelo research; expectativa baixa
- G12 / viva-leisure: ASIC/ACCC (registros de enforcement); a confirmar pelo research
- G30 / basic-fit: Autoriteit Persoonsgegevens; a confirmar pelo research
- G30 / planet-fitness: procuradorias estaduais / FTC; a confirmar pelo research
- G30 / sats: Datatilsynet; a confirmar pelo research
- G30 / the-gym-group: ICO; a confirmar pelo research
- G30 / viva-leisure: OAIC; a confirmar pelo research
- S06 / smartfit: RS25 p.51 só razões por categoria; candidato: Relatório de Transparência Salarial (Lei 14.611/2023, MTE, semestral, por CNPJ com 100+ empregados), razão agregada mulheres/homens no Brasil; a confirmar pelo research
- S06 / viva-leisure: WGEA publica o gender pay gap por empregador (média e mediana da remuneração total; ciclo anual) — não está entre os documentos WGEA armazenados; a confirmar pelo research
- S20 / sats: declaração da Åpenhetsloven (Lei de Transparência norueguesa) citada em AR25 p.56; a confirmar pelo research
- S20 / the-gym-group: Modern Slavery Act Statement da TGG (site; UK MSA) — auditorias em fornecedores; a confirmar pelo research
- S20 / viva-leisure: Modern Slavery Statement (registro público do Modern Slavery Act australiano); política citada em CGS25 p.2; a confirmar pelo research
- S21 / planet-fitness: EEOC litigation / decisões judiciais; a confirmar pelo research
- S21 / the-gym-group: UK Employment Tribunal decisions (gov.uk); a confirmar pelo research
- S22 / planet-fitness: NLRB case search / EEOC; a confirmar pelo research
- S22 / viva-leisure: Fair Work Commission (decisões publicadas); a confirmar pelo research
- S28 / planet-fitness: Better Business Bureau / procuradorias estaduais; a confirmar pelo research
- S28 / smartfit: consumidor.gov.br (dados abertos por empresa) e Procons; eventos de 2025 (Procon-GO) em _controversies; a confirmar pelo research
- S32 / basic-fit: mensalidade do plano de entrada (sites/relatórios) ÷ renda local (Eurostat); a confirmar pelo research
- S32 / planet-fitness: mensalidade do plano de entrada (sites/relatórios) ÷ renda local (US Census ACS); a confirmar pelo research
- S32 / sats: mensalidade do plano de entrada (sites/relatórios) ÷ renda local (SSB/SCB/Statistics Finland/DST); a confirmar pelo research
- S32 / smartfit: mensalidade do plano de entrada (sites/relatórios) ÷ renda local (IBGE PNAD Contínua); a confirmar pelo research
- S32 / the-gym-group: mensalidade do plano de entrada (sites/relatórios) ÷ renda local (ONS); a confirmar pelo research
- S32 / viva-leisure: mensalidade do plano de entrada (sites/relatórios) ÷ renda local (ABS); a confirmar pelo research
- S33 / basic-fit: endereços dos clubes × renda regional Eurostat/INSEE/CBS; a confirmar pelo research
- S33 / sats: endereços × renda municipal SSB/SCB; a confirmar pelo research
- S33 / smartfit: REL4T25 p.8 distribui por porte de cidade, não por renda; geoespacial: endereços das unidades (sites das empresas) × renda por setor censitário IBGE; a confirmar pelo research e geospatial-climate
- S33 / the-gym-group: endereços × Index of Multiple Deprivation (ONS); a confirmar pelo research
- S33 / viva-leisure: endereços × ABS SEIFA; a confirmar pelo research
- S36 / basic-fit: Autoriteit Persoonsgegevens (decisões); evento basic-fit-2026-001 é de 2026; a confirmar pelo research
- S36 / sats: Datatilsynet (decisão de 2023 já em _controversies; 2025 a verificar); a confirmar pelo research
- S36 / the-gym-group: ICO enforcement / data security incident trends; a confirmar pelo research
- S36 / viva-leisure: OAIC (notifiable data breaches; decisões); a confirmar pelo research

Achados que não são de coleta e precisam de decisão:

1. **SF S35 (painel de risco).** A linha `use` da v0.6 é a contagem de fatalidades de clientes (0, RS25 p.26,
   operações próprias), que é o proxy PX-S35-CFATCOUNT, não a taxa de incidentes por visitas. Além disso,
   `_controversies` registra mortes de clientes em unidades da SF em 2025 (smartfit-2025-004, Cidade do México,
   investigação; smartfit-2025-005, Fortaleza, alegação). Não afirmo contradição (podem ser mal súbito, fora do
   conceito do SASB SV-LF-250a.1), mas a consistência precisa ser revista antes de qualquer leitura.
2. **PF S35.** O valor usado é 0,000445 “per million customers” (ESG25 p.45): o denominador são clientes, não visitas.
3. **SF S30.** NPS de dez/2024: 70 no FRE26 (p.29) e 72 no RS25 (p.26).
4. **PF E37.** A observação gravada como E37 é % do gasto em materiais com atributo ambiental, não cobertura de
   avaliação de fornecedores.
5. **SBTi:** o dashboard armazenado lista “SATS Ltd.” (empresa de Singapura, homônima), não a SATS ASA. A BF consta como
   “Commitment to Set Targets”; a TGG com metas validadas (2030 e net-zero 2045). SF, PF e VIVA não constam.
6. **Classe 5 inexistente.** A pasta FactSet tem 13 documentos da SF e 281 da SATS (comunicados, relatórios
   trimestrais); nenhuma exportação de dados ESG. Uma exportação de métricas ESG (se o usuário tiver acesso
   autorizado) seria a única forma de ter classe 5; não presumo que exista.

## 9. Empresas exploratórias (fora de ranking)

O que já existe (valores de 2024–2025 na matriz long complementar e na long principal, Life Time):

| Ind. pontuável | Life Time | Xponential | Leejam | Fast Fitness Japan |
|---|---|---|---|---|
| E02 | 3.820.195 GJ (ESG25 p.46), `exclude`: perímetro não declarado | não publicado (10-K) | `potential`: ESG 2023 tem energia; nada em 2025 | só tCO2 médio por loja (yuho p.22) |
| E05 | 1,35% (ESG25 p.46), `exclude` | não publicado | idem | não publicado |
| E16 | 122.957 + 156.132 tCO2e ÷ 822.380 memberships, `exclude` (perímetros diferentes) | não publicado | idem | média por loja S1+S2 35,4 t (proxy PX-E16-PERCLUB possível) |
| E22, E30, E31, E34 | E31 51% (2024), `exclude` (desvio, perímetro sem clubes) | não publicado | idem | não publicado |
| S02 | só variações relativas | não publicado | não publicado | não coletado |
| S06 | não coletado | não publicado | não publicado | razão M/H 81,0% / 73,3% (yuho p.13), `exclude` (razão; exercício termina em março) |
| S08 | 53% / 44% “liderança”, `exclude` (sem recorte de alta gestão) | não coletado | não coletado | 7,1% dos gestores, `exclude` (defasagem de 9 meses) |
| S17 / S18 | TRIR 2,48 / 4,1 sem base de horas; 4.446 dias absolutos, `exclude` | não publicado | ESG 2023 (segurança) | não publicado |
| S30 | NPS não publicado em valor absoluto | não publicado | não coletado | não coletado |
| G01 | DEF 14A 2026 não obtido (HTTP 403) | não coletado | não coletado | 7 “outside directors”, `exclude` (outside ≠ independente) |
| G03 | não coletado (proxy não obtido) | não coletado | não coletado | 22,2%, `exclude` (data-base em março) |
| G05 | não coletado | não coletado | “todos em todas as reuniões”, `exclude` (sem contagem) | não coletado |
| G07 | `use`: CEO = chairman (combined) | `use` | `use` | `exclude` (ambíguo) |
| G09 | não coletado | não coletado | não coletado | 5 de 5 outside, `exclude` |
| S35 / S15 (risco) | 0,37 lesões/100 mil swipes; 0 fatalidades | — | — | — |

Avaliação preliminar de comparabilidade (o que seria preciso avaliar antes de qualquer uso; caracterizações de modelo
de negócio abaixo vêm dos documentos armazenados e não foram verificadas além deles):

- **Life Time.** Clubes nos EUA e no Canadá (perímetro das emissões, ESG25 p.26: 98,8% EUA); relatório ESG voluntário com tabela SASB e sem
  asseguração (G22, nota de cobertura). Avaliar: perímetro declarado das métricas ambientais (hoje `unstated`),
  diferença de formato e porte dos clubes (não verificada; a empresa publica intensidade por pé quadrado, ESG25 p.26), base de horas do TRIR, recorte de alta
  gestão, e obter o DEF 14A 2026 para governança.
- **Xponential Fitness.** Franqueadora de estúdios boutique; 10-K informa cerca de 340 empregados corporativos e
  ~704 mil membros no sistema (ARS 2025 p.16, p.8). Sem relatório ESG. Avaliar se métricas operacionais (energia,
  segurança) são aplicáveis a uma franqueadora quase sem unidades próprias; provavelmente só governança e risco.
- **Leejam Sports.** Arábia Saudita (modelo de operação não verificado nesta tarefa); ESG Report 2023 (inaugural) armazenado com energia, emissões,
  água, força de trabalho e segurança de membros (só FY2023, não extraído = classe 3 para 2023); nenhum relatório ESG
  de 2024/2025 armazenado (candidato classe 4: página de RI armazenada lista os relatórios publicados). Avaliar:
  continuidade da divulgação, clima (refrigeração) e perímetro.
- **Fast Fitness Japan.** Exercício termina em 31/03 (defasagem de 9 meses, excluída pela H6.3); S25 publica membros por tipo de loja
  (83,6 / 13,8 / 97,4 万人; qual é própria e qual é franquia não foi verificado); 有価証券報告書 com seção de sustentabilidade/TCFD que publica só tCO2 por
  loja e a razão salarial M/H exigida pela lei japonesa. Avaliar: regra de defasagem de exercício, conversão razão → gap
  (decisão já pendente com o architect), outside × independente.

Nenhuma delas é proposta para ranking.

## 10. Limitações deste diagnóstico

- A busca textual detecta palavras, não dados; “sem ocorrência” é evidência fraca de ausência (183 células).
- Classe 3 não teve valor extraído; 10 foram amostradas. As demais podem não conter o dado no formato do indicador.
- Classe 4 lista candidatos; nenhuma fonte externa foi acessada nesta tarefa (a investigação está com o `research`).
- Valores de classe 1 não foram reconferidos contra os PDFs, salvo os trechos amostrados.
- As contas dos §3, §4 e §6 são à mão, para leitura; não foram gravadas nem rodadas no motor.
- Pesos e critérios de prioridade são proposta do `esg-specialist`, não validada.
