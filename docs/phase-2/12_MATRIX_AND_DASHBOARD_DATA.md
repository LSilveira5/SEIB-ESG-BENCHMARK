# Matriz quantitativa do Ciclo 2 e `dashboard_data.json`

- **Autor:** `data-engineer`, 2026-11-17. **Código:** [`src/seib/scoring/matrix.py`](../../src/seib/scoring/matrix.py)
  (gerado por `uv run seib-score` com uma configuração que tenha `publication`, ex.: `pilot_v0.3.yaml`;
  `--no-matrix` desliga). **Escopo:** exclusivamente ESG; preliminar, não validado; uso interno
  (ver [`09_PERMISSIONS_LOG.md`](09_PERMISSIONS_LOG.md)).
- **Regra de leitura:** nada aqui é recalculado nem imputado. A matriz organiza o resultado do motor
  (tabela harmonizada resolvida, valores vigentes de Silver, Coverage Matrix e notas) e expõe a
  proveniência de cada número. Ausência nunca vira zero.

## 1. Onde ficam os arquivos

| Destino | Conteúdo |
|---|---|
| `data/gold/matrix/<versão da configuração>/*.parquet` | todas as tabelas abaixo (Gold, recriável) |
| `exports/ciclo2/*.csv` | as mesmas tabelas em CSV (UTF-8) |
| `exports/ciclo2/SEIB_matriz_quantitativa_ciclo2.xlsx` | um único Excel, uma aba por tabela (nome sem o prefixo `indicator_`), tabela com autofiltro, primeira linha congelada; textos cortados em 32.000 caracteres (limite do Excel) |
| `exports/ciclo2/dashboard_data.json` | tudo o que uma interface precisa (§3) |
| `exports/ciclo2/RANKING_PRELIMINAR.md` | relatório do motor com o RESUMO do Ciclo 2 |

`exports/` é ignorado pelo git (`.gitignore`); o teste `test_exports_dir_is_ignored_by_git` confere
que nenhum arquivo exportado é rastreado.

## 2. Tabelas

### 2.1 `indicator_matrix_long` (entregável principal)

Uma linha por **indicador** (os 120 da matriz v0.3 + os proxies `PX-…`) × **entidade** (universo
principal + referência complementar, de `publication`) × **exercício** (os cinco até
`last_closed_fiscal_year`, hoje 2021–2025). As demais redes posicionadas estão em
`indicator_matrix_long_complementary` (mesmas colunas) e o grupo B3 em `indicator_matrix_long_b3`.

Regra de montagem de cada célula:

1. **Há linha na tabela harmonizada** -> uma linha, `is_harmonized = true`, com valor derivado,
   insumos e estado de publicação.
2. **Não há linha harmonizada, mas há observação vigente em Silver** -> uma linha por observação
   (por perímetro/base), `is_harmonized = false`, valor como publicado; não entra em nota.
3. **Nada** -> uma linha de ausência, com a categoria derivada (§2.6).

| Coluna | Significado |
|---|---|
| `indicator_id`, `is_proxy`, `proxy_of` | indicador; proxy e indicador original |
| `entity_id`, `universe_role` | entidade; `universo principal` · `referência complementar` · `análise complementar` · grupo B3 |
| `fiscal_year`, `year_basis`, `period_label`, `year_status` | ano; `fiscal_year` (exercício) ou `fre_reference_year` (B3: ano-ref do FRE, nunca chamado de exercício); rótulo; `closed` / `in_progress` |
| `pillar`, `theme`, `indicator_class`, `scoring_eligibility`, `comparison_type`, `normalization_form`, `target_unit` | metadados da matriz v0.3 (`class`, `scoring_eligibility`, `comparison_type`, `normalization.form`, `normalization.target_unit`) |
| `is_harmonized`, `harmonized_status` | origem da linha; `use` / `exclude` / `missing` da tabela harmonizada |
| `value_raw`, `unit_reported`, `scale_reported`, `currency_reported` | valor original de cada insumo (`valor [unidade]`, separados por ` \| `) |
| `value_normalized`, `value_category`, `unit_normalized` | valor normalizado ou derivado (só com `use`, ou o valor publicado nas linhas não harmonizadas); categoria (mapas fixos, texto, booleano) |
| `nature`, `input_natures`, `verification_status`, `evidence_class` | natureza (`reported`, `ai_extracted`, `calculated`, `estimated`); naturezas dos insumos; pior verificação dos insumos; classe A–E |
| `perimeter`, `basis`, `measurement_basis`, `period_end` | perímetro, base, base de medição (só as que bloqueiam comparação), data-base |
| `comparability_flags` | marcas de comparabilidade (defasagem, denominador médio, estimativa da empresa etc.) |
| `source_id`, `document_id`, `document_title`, `page`, `section_or_table`, `evidence_excerpt` | evidência primária de cada insumo (separados por ` ; `) |
| `version_ids` | `version_id` de Silver dos insumos (separados por vírgula) |
| `derivation`, `derivation_formula`, `derivation_inputs`, `derived_id` | tipo de derivação, fórmula em texto, JSON `{version_id: {value_normalized, unit, role}}`, id da derivação em Gold (`derivations`) |
| `coverage_status` | estado da Coverage Matrix: `confirmed` · `indirect` · `potential` · `not_available` · `under_investigation` (nulo em proxies) |
| `absence_category`, `absence_note` | categoria de ausência (§2.6), nula quando há valor; nota |
| `publication_state` | `ranked` · `descriptive` · `data_only` (indicadores pontuáveis); `not_scored` (contexto, risco, DDQ, materialidade); `proxy_not_scored`; `in_progress_not_published` (B3, ano posterior ao último encerrado) |
| `n_peers`, `position`, `score`, `peer_median`, `distance_to_median`, `indicator_status`, `exclusion_reason` | pares comparáveis do universo principal; posição e nota (só `ranked`); mediana e distância (só `descriptive`); estado interno do indicador; motivo da exclusão |
| `config_version`, `config_sha256`, `roles_version`, `harmonized_version`, `harmonized_sha256`, `engine_version` | proveniência da execução |

### 2.2 `indicator_matrix_wide_<exercício>`

Indicadores nas linhas; uma coluna por empresa do universo principal com o **valor harmonizado**
(número com até 6 algarismos significativos, ou a categoria do mapa fixo) ou, se não houver, a
**categoria de ausência**; `não harmonizado (valor publicado)` quando só existe observação fora da
tabela harmonizada; colunas `unit`, `n_peers`, `publication_state`, `scoring_eligibility`.

### 2.3 `coverage_matrix_six`

Cobertura **independente do desempenho**: indicador × seis empresas × exercício, com os cinco
estados e a evidência (fonte, documento, título, localização, natureza, verificação, justificativa,
lacuna). Célula sem linha na Coverage Matrix = `under_investigation` com `status_basis = default`.

### 2.4 `evidence_index`

Uma linha por `version_id` citado nas três tabelas longas: entidade, indicador, ano, vigência,
documento (id, título, tipo, URL de origem), página, seção, tabela, trecho, evidência localizada,
método de extração, coletor, datas (publicação do documento e da versão, coleta, gravação), motivo
da versão, natureza, último evento de verificação (resultado, método, verificador, data) e número
de eventos.

### 2.5 `absence_summary`, `publication_summary`

Contagem de células do universo principal por exercício e categoria de ausência (uma célula =
indicador × entidade × exercício; proxies fora); lista de indicadores por exercício e estado de
publicação.

### 2.6 Categorias de ausência (R-10)

`not_disclosed` · `not_applicable` · `not_collected` · `not_comparable` · `not_verifiable` ·
`estimated` · `in_conflict`. Precedência ([`absence.py`](../../src/seib/scoring/absence.py)): a
categoria da tabela harmonizada; senão o motivo da exclusão (estimativa, conflito, verificação
rejeitada, comparabilidade); senão conflito em Silver; senão a nota de cobertura (`not_available` ->
`not_disclosed`; `indirect`/`potential`/nada -> `not_collected`; `confirmed` sem linha harmonizada ->
`not_comparable`). Linhas não harmonizadas com valor publicado não recebem categoria, salvo conflito
(`in_conflict`), verificação rejeitada (`not_verifiable`) ou natureza `estimated`.

## 3. `dashboard_data.json` (schema 1.1.0; 1.0.0 até a v0.3)

JSON único, UTF-8, compacto. Datas em ISO 8601 (texto). Campos ausentes = `null`. Chaves de topo:

| Chave | Tipo | Conteúdo |
|---|---|---|
| `schema_version` | texto | `1.0.0`; muda a cada alteração incompatível |
| `generated_at` | texto | carimbo UTC da geração (único campo não determinístico) |
| `label`, `scope` | texto | rótulo preliminar; escopo (ESG, não validado, uso interno) |
| `provenance` | objeto | `config_version/sha256`, `roles_version/sha256`, `roles_source`, `harmonized_version/sha256`, `engine_version`, `matrix_version/sha256`, `proxies_version/sha256` |
| `rules` | objeto | `ranking_min_peers`, `descriptive_peers`, `pillar_min_weighted_coverage`, `last_closed_fiscal_year`, `absence_categories`, `years` |
| `entities` | lista | `{entity_id, display_name, universe_role, peer_group, country_hq, fiscal_year_end}` (universo principal + referência complementar) |
| `indicators` | lista | `{indicator_id, name, pillar, theme, class, scoring_eligibility, comparison_type, normalization_form, transform, target_unit, overlap_group, preferred_in_group, dictionary_unit, definition, proxies[]}` |
| `proxies` | lista | `{proxy_id, original_indicator, definition, why_not_original, unit}` |
| `cells` | lista | linhas de `indicator_matrix_long` (§2.1) das entidades de `entities`, **sem** as colunas de proveniência (estão em `provenance`) |
| `indicator_scores` | lista | notas do grupo de academias (exercícios encerrados): `{indicator_id, entity_id, membership, fiscal_year, value_num, category, unit, transformed_value, publication_state, n_peers, position, score, peer_median, distance_to_median, indicator_status, status, absence_category, flags}` |
| `pillars` | lista | `{entity_id, membership, fiscal_year, pillar, state, score, weighted_coverage, n_units_total, n_units_scored, scored_units, missing_units, withdrawn_units, reason}`; `score` nulo abaixo do limiar |
| `ddq` | lista | `{entity_id, membership, fiscal_year, ddq_state, ddq_score, ddq_common_components, ddq_comparable, R_traceability, C_coverage, A_assurance, T_timeliness, K_state, timeliness_days, n_observations_R, coverage_priority_by_pillar, weights_used, evidence_class_distribution, flags}`; `ddq_state = not_comparable` -> sem nota agregada nem ranking |
| `controversies` | objeto | `comparability` (aviso: não comparável entre empresas), `events[]` de `data/staging/_controversies/events.jsonl` (`event_id, entity_id, legal_entity_or_unit, country, occurred_on, published_on, event_type, related_indicators, summary_pt, evidence_status, legal_status, severity_facts, scope, resolution_status, financial_exposure, company_response, sources[{url, publisher, published_on, title}]`), `warnings[]` |
| `series` | objeto | `series[indicator_id][entity_id] = [{fiscal_year, value, category, unit, is_harmonized, absence_category, publication_state, score, position}]`, 2021–2025, uma entrada por célula (a harmonizada quando houver) |
| `absence_summary` | lista | `{fiscal_year, absence_category, n_cells}` (`— (com valor)` = célula com valor) |
| `b3` | objeto | `label` (`b3_board_label`), `note`, `cells[]` (linhas de `indicator_matrix_long_b3`), `indicator_scores[]` (`indicator_id, entity_id, fiscal_year, year_basis, period_label, value_num, unit, publication_state, n_peers, position, score, status, flags`) — **nunca** misturar com as academias |
| `in_progress` | lista | linhas de `in_progress_indicator_values` (anos posteriores ao último exercício encerrado), sem nota nem posição |

Regras para quem construir a interface:

1. Nota e posição só existem com `publication_state = ranked`. `descriptive` mostra valores lado a
   lado e `distance_to_median`, sem ordenar como ranking. `data_only` mostra valores e limitações.
2. Toda célula sem valor mostra `absence_category`; nunca desenhar zero.
3. Proxies (`is_proxy = true`) só no bloco de proxies, ao lado do original.
4. B3: rotular G01/G03/G07 com `period_label` ("FRE ano-ref Y …"), nunca "exercício Y".
5. DDQ e controvérsias não são desempenho e não entram em nenhuma nota.

## 4. Mudanças da v0.4 (auditoria da v0.3; schema 1.1.0, só aditivo)

Configuração [`pilot_v0.4.yaml`](../../config/scoring/pilot_v0.4.yaml), bloco `publication_v04`
(decisões em [`15_V03_AUDIT_RESPONSE.md`](15_V03_AUDIT_RESPONSE.md)). Toda chave da 1.0.0 continua com
o mesmo nome e significado; um leitor da 1.0.0 continua funcionando.

| Chave nova | Conteúdo |
|---|---|
| `pending_user_approval` (raiz e `provenance`) | texto "PENDENTE DE APROVAÇÃO DO USUÁRIO: …" (V-12); também é coluna de toda tabela do motor e da matriz |
| `rules.force_descriptive` | indicadores em comparação descritiva forçada (V-2; hoje `S08`): `publication_state = descriptive` mesmo com >= 4 pares, `indicator_status = descriptive_forced_non_homogeneous_definitions`, sem nota/posição, fora da cobertura do pilar |
| `rules.ddq_aggregate_comparison` | `false` -> `ddq[].ddq_score` nulo e `ddq_state = components_only_not_compared` (V-6) |
| `indicator_scores[].descriptive_note` | definição como publicada e n (denominador) de cada empresa no estado descritivo |
| `indicator_scores[].positioned_rank_equivalent` | posição equivalente da rede posicionada (V-14); `position` fica só para o universo principal |
| `v04` | resumo: `force_descriptive`, flags de cenário e DDQ, `pending_user_approval`, `company_estimate_cells` (células marcadas como estimativa da própria empresa, V-14), `board_size_divergences` |
| `b3.pillars` | pilar parcial da B3 com `year_basis`, `period_label` e `flags` (V-8, V-9) |
| `b3.board_size_divergences` | `[{entity_id, fiscal_year, flag}]`: `tamanho_do_conselho_divergente_entre_secoes` (7.3 × 7.1D, mesma versão do FRE), marcado e não excluído |

Tabelas novas ou alteradas nos exports: `dropped_rows.csv` (V-1: linhas `use` descartadas; só as do
catálogo de risco chegam aqui, porque qualquer outra faz a execução falhar antes de gravar);
`risk_panel.csv` ganha `legacy_alert_v03` (casos que deixaram de alertar, V-7); `pillar_scores.csv`,
`esg_performance.csv` e `rankings.csv` ganham `year_basis` e `period_label` (V-8) e, na B3,
`flags`/`board_size_flag` (V-9); `rankings.csv` e `indicator_scores.csv` ganham
`positioned_rank_equivalent`; os cenários (`scenarios/<id>/`) passam a ter só `indicator_scores.csv`
(estado `exploratory_inconclusive`) e `groups.csv` (V-5).

## 5. Construir o dashboard local

O executável `seib-dashboard` (entry point do `uv`) é bloqueado pelo Controle de Aplicativo do
Windows nesta máquina. O comando que funciona, equivalente, é:

```
uv run python -m seib.dashboard.build --data exports/ciclo2/dashboard_data.json
```

(saída padrão: `exports/ciclo2/dashboard/`; abrir `index.html` com duplo clique). O mesmo vale para
qualquer pasta de exportação: `--data <pasta>/dashboard_data.json [--out <pasta>]`.

