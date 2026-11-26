# Motor de scoring preliminar — notas de implementação

- **Autor:** `data-engineer`, 2026-11-16. **Código:** `src/seib/scoring/` (CLI `seib-score`).
  **Regras:** [`SCORING_PILOT_V0.1.md`](../methodology/SCORING_PILOT_V0.1.md). **ADR:** ADR-0009.
  Auditoria independente pendente.

## Como rodar

```
uv run seib-score                      # oficial + cenários + grupo B3; grava derivações em Silver
uv run seib-score --no-silver          # simulação: não grava em Silver (saídas marcadas)
uv run seib-score --harmonized config/scoring/harmonized_inputs_v0.2.yaml   # outra tabela
uv run seib-score --config ... --b3-rules ... --export-dir ... --data-dir ...
uv run seib-data ingest --exclude "*.gap.jsonl" --exclude "lojas-renner/observations.jsonl"
```

Reexecutável: Gold/exports são substituídos atomicamente; em Silver só entram as observações
`calculated` das derivações da tabela harmonizada, de forma idempotente (UUID v5; insumo
reapresentado gera versão `recalculation`, nada é sobrescrito). Códigos de saída: 0 ok,
2 configuração/tabela inválida ou ausente, 3 armazenamento (ex.: trava de Silver).

## Saídas

`data/gold/scoring/<config_version>/*.parquet` e `exports/ciclo1/*.csv` (mesmas tabelas), mais
`exports/ciclo1/RANKING_PRELIMINAR.md` e `manifest.json` (único arquivo com carimbo de hora).
Cenários não oficiais: subpasta `scenarios/<id>/`, rótulo próprio, nunca substituem o oficial.

| Tabela | Conteúdo |
|---|---|
| `groups` | grupos de comparação, estado (`ok` / `group_without_entities`), origem dos insumos e modo de saída |
| `indicator_scores` | por grupo × exercício × indicador × entidade: valor bruto, unidade, n de pares, posto médio, posição, nota, distância ao melhor, natureza, verificação, classe de evidência, flags, exclusão |
| `pillar_scores` | pilares com cobertura ponderada, unidades faltantes/retiradas; `insufficient` sem número; B3: `G_partial` |
| `esg_performance` | pilares lado a lado, ESG (só com consolidação), cenários de sensibilidade, FMS/IMS `not_assessed` |
| `rankings` | ESG (base e sensibilidade, empate técnico), por pilar; B3: `pillar_G_partial` |
| `ddq` | R, C, A, T; K não avaliado com redistribuição sinalizada; distribuição de classes A–E |
| `risk_panel` | eventos autodeclarados (`risk_score`) e alertas críticos; estado geral `not_assessed` |
| `controversy_counts` | contagem de `events.jsonl` por entidade × tipo × evidência — NÃO comparável |
| `coverage` | contagens da Coverage Matrix por pilar |
| `exclusions` / `reference_missing` | exclusões por comparabilidade/elegibilidade; ausências do conjunto de referência |
| `outputs_status` | estado de cada saída obrigatória |

Toda tabela leva `label`, `config_version/sha256`, `roles_*`, `harmonized_*`, `engine_version`, `scenario_id`.

## Decisões de implementação

1. **Insumos só da tabela harmonizada.** `version_id` inexistente ou não vigente -> falha com a
   lista de problemas. `estimated`, `rejected` e conflito -> exclusão registrada. Aceita
   `comparison_year` como sinônimo de `fiscal_year`.
2. **Guardas de comparabilidade no motor:** perímetro `unstated`; perímetros num/den
   divergentes (em `percent_of_count` compara-se o recorte antes de `|`); exercício defasado
   (só `fiscal_year`; fotografias seguem H6.3b com flag); bases misturadas; monetário sem
   câmbio; unidade declarada que a normalização converteria de novo. No indicador: unidades
   ou bases divergentes no conjunto de referência -> indicador sem nota no exercício.
3. **Mapa fixo:** dá a NOTA para booleano/categórico (G07, G22, G21); para quantitativo (G05
   `full_attendance`) converte em VALOR, que é relativizado. O mínimo de pares vale também
   para mapas fixos; empate total não retira mapa fixo.
4. **Empate total** retira o indicador do conjunto de unidades do exercício (não reduz a
   cobertura); **pares insuficientes** contam como unidade sem nota.
5. **`positioned_only`** por interpolação; abaixo do mínimo -> 0, acima do máximo -> 100.
6. **Listas de eventos** (`risk_score` com vários `version_id`): sem soma nem nota.
7. **DDQ T:** G21 `not_published` -> 0; `published` -> dias até `published_at`; sem dado -> não avaliado.
8. **Grupo B3:** insumos por regra única do FRE estruturado (`config/scoring/b3_fre_rules_v0.1.yaml`),
   aplicada às 48 + Smart Fit; derivações da B3 não são gravadas em Silver; saída = notas por
   indicador + "Governança (conselho) — parcial" (G01, G03), sem ESG Performance.
9. **Classe de evidência:** emissor nulo em `structured_dataset` (lote CVM compartilhado) -> C.
10. **Ingestão:** `--exclude GLOB`; perímetro `global` = `group` (aviso); métrica derivada
    publicada com basis `adjusted` aceita e marcada.

## Ciclo de correção (2026-11-17)

11. **Bases de medição.** Só `comparability.measurement_bases` bloqueiam a comparação; os
    demais textos de `basis` (`count`, `pct`, `component:*`, categorias) são neutros. Numa
    linha com insumos de bases de medição diferentes, a linha é inválida (exclusão
    `linha_invalida_bases_de_medicao_divergentes` + aviso). Coluna `measurement_basis` em
    `indicator_scores`.
12. **B3 por ano de referência do FRE.** Exercício = ano-ref − 1, lido da flag do importador
    (`FRE ano-ref Y versão N`) ou do arquivo no `table_ref`; a versão mais recente do mesmo
    ano-ref prevalece. Sem metadado legível: regra da data-base, com aviso na linha. O campo
    `year_attribution.pick` de `b3_fre_rules_v0.1.yaml` ainda descreve a regra antiga
    (o arquivo não foi editado neste ciclo).
13. **Tabela harmonizada pela configuração** (`harmonized_inputs_file`); `--harmonized`
    sobrepõe. **`--no-silver`** sem `--export-dir`/`--data-dir` grava em `.../dry-run/`.
14. **RESUMO** de uma página no topo do `RANKING_PRELIMINAR.md`: exercício mais recente com
    indicador pontuado, indicadores e pares, pilares e cobertura, consolidação, Smart Fit por
    indicador com valor bruto, e o que falta para cada pilar fechar.

## Correções pós-auditoria (2026-11-17; `pilot_v0.2.yaml` é o padrão)

15. **C-1.** Empate total retira o indicador do exercício também em mapas fixos
    (`dropped_all_tied`); relativos seguem `withdrawn_all_tied`. Nos dois casos o indicador
    fica exibido com valor bruto, não dá nota nem cobertura, e **o peso continua na base** do
    pilar (substitui a decisão 4: não pode fechar um pilar).
16. **B-1.** B3: G01/G03/G07 (FRE seção 7) vão para o exercício Y pela data de entrega da versão
    (flag `recebida em`): vale a mais recente entregue na janela (30/jun de Y, 31/12/Y + 6 meses];
    versões posteriores não valem para Y; a janela tem limite inferior de um ano (versões mais
    antigas retratam exercício anterior). Sem data de entrega -> sem valor, com aviso. S08 (seção
    10) segue ano-ref − 1. Regra lida de `comparison_groups.b3_adjusted.board_snapshot_rule`.
17. **B-2.** O motor não escreve em Silver. Derivações em Gold (`derivations`,
    `derivation_inputs` com `version_id` dos insumos). As derivações gravadas antes (extractor
    `seib.scoring.derive@0.1.0`, commits de kind `score_derivation`) continuam em Silver e são
    ignoradas por `values.all_versions` (e, portanto, pela Coverage Matrix e pelo cálculo).
18. **B-3/B-4 (pipeline).** Versão `conflicting_value` não substitui a outra; as duas ficam
    vigentes, em conflito. O conflito se resolve quando uma versão tem última verificação
    `confirmed` e as demais `rejected`. Vigente = não substituída e de publicação mais recente
    entre as não substituídas (empate -> todas); reapresentação de documento mais antigo entra
    em Silver como versão histórica.
19. **B-8.** `verify` não duplica evento igual ao último do mesmo verificador/método; `validate`
    grava quarentena e relatório em `dry-run/`.
20. **C-4/C-5.** `outputs_status` por grupo com `n_scores`; pilar parcial da B3 em colunas
    `G_partial_*`; RESUMO lista retirados por empate. Derivado herda o pior estado de
    verificação; insumo `rejected` torna a linha inválida (exclusão + aviso).

## Ciclo 2 — motor v0.3 (2026-11-17; `pilot_v0.3.yaml` é o padrão)

Resposta à reauditoria ([`11_REAUDIT_RESPONSE.md`](11_REAUDIT_RESPONSE.md)). `seib-score` grava em
`exports/ciclo2/` por padrão; `--config config/scoring/pilot_v0.2.yaml --export-dir exports/ciclo1`
reproduz a v0.2 (papéis de `indicator_roles_v0.1.yaml`). O motor continua sem escrever em Silver.

21. **Papéis pela matriz.** Com `indicator_matrix_file`, os papéis vêm de `indicator_matrix_v0.3.yaml`
    (`scoring_eligibility` -> uso: `pillar_score`, `risk_panel` -> risco, `disclosure_score`; os demais
    -> contexto; `comparison_type` -> polaridade; `normalization.form` -> tipo de valor;
    `normalization.transform` (`cap_50`, `abs`) -> transformação, com sobreposição explícita da
    configuração; `overlap_group`, `preferred_in_group`, `theme`, `class`). Sem a chave, vale `roles_file`.
22. **Publicação** (`publication`): por indicador × exercício × grupo, `ranked` (>= 4 pares e nota),
    `descriptive` (exatamente 3: valores, mediana e distância à mediana; sem nota, sem posição, sem
    cobertura de pilar), `data_only` (< 3 ou indicador sem nota por unidade/base/empate). No cenário
    `exploratory_min3` as notas obtidas abaixo do mínimo saem como `exploratory_inconclusive`.
23. **R-2.** Anos posteriores a `last_closed_fiscal_year` saem de pilares, ESG, rankings e DDQ e vão
    para `in_progress_indicator_values` (sem nota nem posição, rotulados "FOTOGRAFIA EM CURSO").
24. **R-10.** Coluna `absence_category` em toda linha sem valor utilizável (regras em
    [`absence.py`](../../src/seib/scoring/absence.py)); a tabela >= 0.3 é obrigada a declarar a
    categoria quando `status != use`; a v0.2 é aceita sem ela.
25. **Proxies.** Linhas com `proxy_of` (ID `PX-<original>-…` validado contra `proxy_metrics_file`)
    são resolvidas com o papel do original só para a conta; nunca entram em `indicator_scores`, nota
    ou cobertura; aparecem na matriz com `is_proxy = true` e `publication_state = proxy_not_scored`.
26. **R-6 (denominador médio).** Numa `ratio`, um denominador instantâneo exatamente um ano antes de
    outro denominador do exercício é aceito como contagem de abertura, com a marca "denominador médio".
27. **R-15.** Fotografia `instant` do próprio ano com data-base antes de 31/12 recebe a marca
    "fotografia defasada" (denominadores de razão ficam fora; a defasagem do exercício já está no
    numerador).
28. **B3 v0.2** ([`b3_fre_rules_v0.2.yaml`](../../config/scoring/b3_fre_rules_v0.2.yaml); semântica no
    docstring de `b3_rules.py`, ativada por `version >= 0.2.0` porque o YAML não tem chaves novas):
    G01/G03/G07 pela última versão de cada ano-ref, `year_basis = fre_reference_year`, rótulo
    `b3_board_label` em `period_label` ("FRE ano-ref Y …"), sem "exercício"; `board_snapshot_rule` é
    ignorada com aviso; S08 por ano-ref − 1. R-3: composição completa e nenhuma pessoa no numerador
    = 0% (`numerator_absent_is_zero`). R-13: "Sem resposta" fora do denominador de toda regra de
    gênero (G03 e S08), marca acima de 20%. G01: numerador = códigos com "Independente" (24, 25, 27);
    20 (presidente do CA) e 21/22/31/33/34 no denominador como não independentes (o FRE tem o código
    24 para presidente independente); suplentes (23, 28, 36) e os genéricos 29/39 fora do
    denominador, com marca e contagem.
29. **R-8 (DDQ).** Com `disclosure_data_quality_v03`: rastreabilidade sem o fator de verificação do
    SEIB; nota só com os componentes disponíveis para todo o conjunto de referência do grupo no
    exercício (`ddq_common_components`); menos de dois -> `ddq_state = not_comparable`, sem nota
    agregada. T usa a data de publicação de G21 ou, na falta, a de uma observação de asseguração
    (G22/G23).
30. **Matriz quantitativa e `dashboard_data.json`:** [`12_MATRIX_AND_DASHBOARD_DATA.md`](12_MATRIX_AND_DASHBOARD_DATA.md).
31. **Pipeline (R-11).** As 4 versões históricas do B-4 entraram em Silver no run `…0d6f6e`; a
    invariante de `check_silver_integrity` passou a seguir a regra de vigência das notas 18 (versão
    mais antiga não substituída = histórica; empate só aceito dentro de um conflito registrado).
32. **v0.4 (auditoria da v0.3; `publication_v04` em `pilot_v0.4.yaml`; motor `0.4.0`).**
    V-1: unidades de contagem de pessoas ("conselheiras", "conselheiros", "members", "membros",
    "people"…) formam uma família (`inputs.COUNT_UNIT_FAMILY`, no código; a identidade do órgão vem
    da checagem de perímetro); com `dropped_use_row_is_error`, qualquer linha `use` descartada na
    resolução ou na nota faz a execução FALHAR (`DroppedUseRowsError`, lista completa, nada gravado),
    exceto o catálogo de risco (aviso + `dropped_rows`), que aceita perímetro `unstated` com marca.
    V-2: `force_descriptive` -> estado `descriptive` com mediana, distância, definição e n
    (`descriptive_note`). V-5: cenários só com notas por indicador `exploratory_inconclusive`.
    V-6: DDQ só componentes (`components_only_not_compared`), sem DDQ na B3; T também pela data do
    documento-fonte em Silver. V-7: G19 só com categoria de opinião modificada (ressalva, adversa,
    abstenção, incerteza relevante sobre continuidade); G20 só com republicação declarada material;
    `legacy_alert_v03` lista o que deixou de alertar. V-8: `year_basis`/`period_label` em pilares,
    ESG e rankings. V-9: `tamanho_do_conselho_divergente_entre_secoes` (denominador de G01 × de G03,
    mesma versão do FRE) em G01, G03 e no parcial, sem exclusão. V-12: `pending_user_approval` em
    toda saída. V-13/V-14: "derivações em Gold"; anos > último exercício encerrado fora de
    `groups.fiscal_years`; sem `distance_to_median` para excluídos; `positioned_rank_equivalent`;
    estimativa da própria empresa (padrões explícitos em `inputs.COMPANY_ESTIMATE_PATTERNS`) vira
    natureza `estimated`. Com `--no-silver`, o Gold vai para `data/gold/*/dry-run/` mesmo com
    `--export-dir`.

