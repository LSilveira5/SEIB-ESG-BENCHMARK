# Especificação do motor de scoring 0.8.0 — método v0.3 (para o `data-engineer`)

- **Autor:** `esg-specialist`, 2026-11-17, delegação do `architect` (Ciclo 3). PRELIMINAR.
- **Método:** [`docs/methodology/SCORING_METHOD_V0.3.md`](../methodology/SCORING_METHOD_V0.3.md)
  (as seções citadas como "M§" são de lá).
- **Entradas novas (já gravadas):** [`config/scoring/rubrics_v0.2.yaml`](../../config/scoring/rubrics_v0.2.yaml),
  [`config/scoring/scoring_set_v0.3.yaml`](../../config/scoring/scoring_set_v0.3.yaml),
  [`config/scoring/proxy_substitution_v0.1.yaml`](../../config/scoring/proxy_substitution_v0.1.yaml).
- **A criar pelo data-engineer:** `config/scoring/pilot_v0.8.yaml` (cópia da v0.7 + bloco
  `method_v03`), `config/scoring/rubric_passes_v0.1.yaml` (§2.4), código em `src/seib/scoring/`,
  testes. A tabela harmonizada v0.8, se necessária, é do `esg-specialist`.
- **Regra de ouro:** com `method_v03` ausente ou `enabled: false`, o motor reproduz a v0.7 **byte a
  byte** (§8).

## 1. Visão geral do fluxo

```
resolve (inalterado) -> unidades v0.3 -> por grupo-ano:
  1 estado de publicação de cada unidade (pleno | indicativo | só dado | retirado)
  2 níveis de rubrica (derivados de observações de critério em Silver)
  3 substituição por proxy (só empresa sem dado direto; não altera os outros)
  4 temas avaliados e pesos de grupo (redistribuição + teto de rubricas)
  5 por empresa e pilar: peso efetivo, coberturas, nota, nível, confiança
  6 ESG, rankings, estatísticas do grupo
  7 cenários de sensibilidade C01–C19 e estabilidade
```

O grupo `b3_adjusted` **não** usa o método v0.3 nesta versão (parâmetro
`method_v03.groups: [fitness_core]`); suas saídas continuam idênticas às da v0.7.

## 2. Parâmetros novos

### 2.1 Bloco `method_v03` em `pilot_v0.8.yaml`

Modelo pydantic novo `MethodV03(_Strict)` (extra proibido), campo opcional
`PilotConfig.method_v03: MethodV03 | None = None`. Valores abaixo são os **padrões oficiais**.

```yaml
method_v03:
  enabled: true                                   # bool; false ou bloco ausente = v0.7
  groups: [fitness_core]                          # list[str]; grupos em que o método vale
  scoring_set_file: config/scoring/scoring_set_v0.3.yaml      # str
  rubrics_file: config/scoring/rubrics_v0.2.yaml              # str
  rubric_passes_file: config/scoring/rubric_passes_v0.1.yaml  # str
  proxy_substitution_file: config/scoring/proxy_substitution_v0.1.yaml  # str
  indicator_publication:
    full_min_peers: 4                             # int >= 2
    indicative_min_peers: 3                       # int >= 2, < full_min_peers; null = sem indicativo
  weighting:
    theme_redistribution: true                    # bool (2.1a)
    unranked_units_leave_base: true               # bool: só dado e retirado com peso 0
    rubric_weight_cap: 0.50                       # float (0,1] ou null = sem teto
  proxies:
    enabled: true                                 # bool
    weight_factor: 0.50                           # float [0,1]; sobrescreve o default do arquivo
  pillar_levels:
    indicative_min_coverage: 0.25                 # float
    full_min_coverage: 0.50                       # float
    min_scored_units: 2                           # int
    full_min_evaluated_themes_group: 2            # int
    full_min_company_themes: 2                    # int; temas com dado direto ou rubrica
    full_max_indicative_plus_proxy_share: 0.50    # float; exige estritamente menor
    full_requires_non_rubric_unit: true           # bool
    full_min_structural_coverage: null            # float ou null (C15 usa 0.50)
    publish_indicative: true                      # bool (C02 usa false)
  confidence:
    high: {min_coverage: 0.75, min_structural_coverage: 0.50, min_units: 3, min_company_themes: 2,
           max_weak_share: 0.25, max_indicative_share: 0.0, require_full_level: true}
    medium: {min_coverage: 0.50, min_units: 2, max_weak_share: 0.50, max_indicative_plus_proxy_share: 0.50}
    weak_classes: [proxy, estimated, provisional, limit, penalized, imputed]
    flag_prefixes: {limit: ["LIMITE INFERIOR", "LIMITE SUPERIOR"], estimated: ["ESTIMATIVA"], provisional: ["PROVISÓRIO"]}
  esg:
    weights: {E: 0.30, S: 0.35, G: 0.35}          # independente de esg_performance.weights (v0.7)
    min_pillars: 2
    required_pillars: [G]
    full_requires_all_pillars_full: true
  stats:
    focal_entity: smartfit
    include_positioned: false
  sensitivity:
    enabled: true
    scenarios: [C01, C02, C03, C04, C05, C06, C07, C08, C09, C10, C11, C12, C13, C14, C15, C16, C17, C18, C19]
    stability_stable_max_range: 1
    stability_moderate_max_range: 2
    stability_min_ranked_share: 0.80
```

Validações: `indicative_min_peers < full_min_peers`; `indicative_min_coverage <= full_min_coverage`;
pesos ESG somam 1 (tolerância 1e-6); os arquivos existem; toda unidade do `scoring_set` tem
indicador no dicionário e tema igual ao da matriz v0.3, salvo `overlap_group` novo declarado no
scoring set (E19 passa de `esg_targets` para `climate_target`).

### 2.2 `scoring_set_v0.3.yaml`

Lista de unidades (`unit_id`, `indicator_id`, `pillar`, `theme`, `kind` ∈ {`quant_rank`,
`rubric_level`, `fixed_map`}, `polarity`, `transform` opcional, `publication_override` opcional,
`proxy_substitution` opcional) e `pillar_structure` (temas da cobertura estrutural). Com o método
ligado, **substitui** `pillar_units()` da matriz para o grupo `fitness_core`. Transformações e
mapas fixos continuam lidos do pilot (`normalization.transforms`, `normalization.fixed_maps`).

### 2.3 `proxy_substitution_v0.1.yaml`

Regras R1–R8 no cabeçalho; `substitutions` com `original`, `priority`, `proxy_id`, `mode` ∈
{`positioned`, `own_ranking`}, `min_proxy_peers`, `polarity`, `weight_factor`, `nature`. O valor do
proxy vem da tabela harmonizada (linhas `PX-…`), com as mesmas regras de elegibilidade dos
demais; **exceção explícita:** linha de proxy com `status: exclude` e `absence_category:
estimated` só entra se o proxy estiver em `substitutions` com `nature: estimated` **e** a tabela
harmonizada v0.8 tiver mudado a linha para `use` com flag `ESTIMATIVA` (decisão registrada, X-05).

### 2.4 `rubric_passes_v0.1.yaml` (novo, mantido pelo `architect`)

Registro da passada uniforme (lição W-1). Sem registro, nenhum nível é atribuído.

```yaml
version: 0.1.0
passes:
  - {indicator_id: G27, fiscal_year: 2025, entities: [smartfit, basic-fit, planet-fitness, the-gym-group, sats, viva-leisure],
     sections_read: "relatório de remuneração; proxy; FRE item 8", batches: [".c11", ".c12"], completed_at: 2026-11-18}
```

Célula (indicador, empresa, ano) fora de `passes` → `absence_category: not_collected`,
`status: rubric_pass_incomplete`.

## 3. Algoritmo, passo a passo

Notação: grupo `g`, ano `y`, pilar `p`, unidade `u`, empresa `e`; `REF` = conjunto de referência.

### Passo 1 — valores e estado de cada unidade quantitativa

1. Resolver valores como hoje (`score_indicator_year`), sem mudança em elegibilidade,
   comparabilidade, unidades e bases.
2. `n` = nº de empresas de `REF` com valor elegível.
3. Estado:
   - `publication_override = force_descriptive` (S08) → `descriptive`, sem nota (regra V-2 atual).
   - `n >= full_min_peers` → **pleno**, nota por `score_relative(min_peers=indicative_min_peers)`.
   - `n == indicative_min_peers` (3) → **indicativo**, nota por posto médio com n = 3 (0/50/100 sem
     empate). `publication_state = "ranked_indicative"`.
   - senão → **só dado** (`data_only`).
   - todos empatados → **retirado** (`withdrawn_all_tied` / `dropped_all_tied`), como hoje.
4. `fixed_map` (G07): idem, com `score_fixed_map(min_peers=indicative_min_peers)`.

### Passo 2 — níveis de rubrica

1. Para cada rubrica `r` de `rubrics_v0.2.yaml` e cada (e, y) de `REF` com registro em
   `rubric_passes`: ler as observações vigentes de Silver com `indicator_id = r`,
   `basis` iniciado por `rubric_criterion:`, não rejeitadas e sem conflito.
2. Agrupar por slug (parte antes de `#`); avaliar `level_rules` (nível = maior N com condições
   0..N satisfeitas; nível 0 exige `level_0`). Implementar as regras como funções Python
   explícitas por rubrica (não interpretar texto do YAML em tempo de execução); o YAML é a
   especificação; teste de regressão por regra (§9).
3. Saída por célula: `rubric_level` (0–3 ou nulo), `rubric_rule_fired`, `input_version_ids`
   (todas as observações usadas), `provisional` (nível ≥ 2 com observação não `confirmed`),
   `absence_category` quando sem nível: `not_disclosed` (coverage_note `not_available` e nenhuma
   observação de critério), `not_verifiable` (só observações que não satisfazem nenhum nível nem o
   nível 0), `in_conflict` (regra `conflict`), `not_collected` (sem passada).
4. Nota = `scale.fixed_map[level]`. Estado da unidade pelo mesmo critério de pares do Passo 1
   (contam as empresas com nível). Empate total → retirado. Todas menos uma no mesmo nível → marca
   `low_discrimination`.
5. Persistência (decisão do data-engineer): recomenda-se gravar o nível como observação derivada
   em Silver (`nature = calculated`, `derivation = rubric`, `transformation_input` = versões das
   observações de critério, `rubric_version = 0.2.0`), para que a linhagem seja a mesma das demais
   derivações (`derive.py`). Alternativa aceitável: calcular em memória no motor e exportar as
   colunas de linhagem em `indicator_scores`.

### Passo 3 — substituição por proxy

Para cada unidade `u` com entradas em `proxy_substitution` e estado pleno ou indicativo **formado
só por valores diretos**:

1. Empresas candidatas: `e ∈ REF` sem valor elegível do original em (u, y).
2. Pela ordem de `priority`, o primeiro proxy com valor elegível para `e`:
   - `positioned`: nota = `interpolate(sign × v_proxy, ref_oriented, ref_scores)` da unidade
     original (mesma função das redes posicionadas). Não entra em `ref`.
   - `own_ranking`: `P` = empresas de `REF` com valor elegível do proxy; se `|P| >=
     min_proxy_peers`, ranking por posto médio entre `P` com a polaridade do proxy; nota de `e` =
     sua nota nesse ranking. Se `|P| == 3`, a célula conta como indicativa para `e`.
3. Registrar `score_source = proxy`, `proxy_id`, `proxy_mode`, `proxy_weight_factor`,
   `proxy_value`, `proxy_unit`, `support_class = proxy` (ou `estimated`), flag
   `PROXY <id> — desconto ×<fator>`.
4. Os `n_peers`, notas e posições das demais empresas **não mudam** (teste obrigatório).

### Passo 4 — temas avaliados e pesos de grupo (por pilar)

1. `R_p` = unidades do pilar com estado pleno ou indicativo; `T*_p` = temas com ao menos uma.
2. `w0_u = 1/|T*_p| × 1/|R_p ∩ t(u)|` para `u ∈ R_p`; 0 para as demais.
3. Teto: `ρ = Σ w0` das rubricas. Se `rubric_weight_cap` não nulo, `ρ > cap` e há não-rubrica em
   `R_p`: rubricas × `cap/ρ`, demais × `(1−cap)/(1−ρ)`. Se todas são rubricas: sem teto, marca
   `pillar_rubric_only`.
4. Pesos estruturais: `ws_u = 1/|T_p| × 1/|U_p ∩ t(u)|` sobre `pillar_structure[p]` e todas as
   unidades do scoring set no pilar.
5. `|T*_p| = 0` → pilar sem nota para todas (`reason: nenhum tema avaliado`).

### Passo 5 — pilar por empresa

1. Para `u ∈ R_p`: `f = 1` se nota direta ou de rubrica; `f = weight_factor` se proxy; `f = 0` se
   sem nota. `ω_u = w_u × f`.
2. `c = Σ ω`; `c* = Σ ws_u × f`; `s = Σ ω × nota / c`.
3. `n_units` = nº de unidades com `f > 0`; `themes_all` = temas dessas unidades;
   `themes_own` = temas com unidade de `f = 1`.
4. `ι` = Σ ω das unidades indicativas (inclui proxy `own_ranking` com 3) ÷ c; `π` = Σ ω de proxy ÷ c;
   classes de suporte (M§7) e `φ` = Σ ω das classes fracas ÷ c; parcelas por classe.
5. Nível (M§4.2), na ordem:
   - `|T*_p| = 0` ou `n_units < min_scored_units` ou `c < indicative_min_coverage` → `sem_nota`;
   - plena se `c >= full_min_coverage` e `|T*_p| >= full_min_evaluated_themes_group` e
     `|themes_own| >= full_min_company_themes` e `ι + π < full_max_indicative_plus_proxy_share` e
     (não `full_requires_non_rubric_unit` ou há unidade não-rubrica com `f > 0`) e não
     `pillar_rubric_only` e (`full_min_structural_coverage` nulo ou `c* >=` valor);
   - senão `indicativa`; se `publish_indicative = false`, indicativa vira `sem_nota`.
6. Confiança (M§7) com os parâmetros de `confidence`; nula se sem nota.
7. Comparação com tolerância: `x + 1e-12 >= limiar`.

### Passo 6 — ESG, rankings, estatísticas

1. `P_e` = pilares com nível plena ou indicativa. ESG se `|P_e| >= 2` e `G ∈ P_e`.
2. `ESG = Σ_{p∈P_e} W_p / Σ_{q∈P_e} W_q × s_p`. Nível: plena se os três presentes e plenos;
   senão indicativa. Marca de renormalização quando `|P_e| < 3`.
3. Confiança ESG: pior entre os pilares usados (alto < médio < baixo); um degrau abaixo se
   `|P_e| < 3`; teto "médio" se ESG indicativa.
4. Rankings (`esg_performance`, `pillar_E`, `pillar_S`, `pillar_G`): todas com nota, posição como
   `_positions` (só `REF` desloca posição), mais `position_full_only` entre as plenas.
   `technical_tie_with` como na v0.7, usando só os cenários de peso C07–C09.
5. `group_stats` por (g, y, medida ∈ {E, S, G, ESG}, base ∈ {all, full_only}).

### Passo 7 — sensibilidade e estabilidade

Cada cenário é uma cópia profunda da configuração com **uma** alteração (M§9); roda os passos 1–6
inteiros; grava em `sensitivity_v03` (não em `rankings`). C05 e C06 operam depois do Passo 3 e
antes do Passo 4, só em unidades de `R_p`, só para empresas de `REF`; células alteradas recebem
`support_class = penalized | imputed` (contam como fracas). Em C05, "menor nota entre os pares com
dado" inclui notas de proxy? **Não**: só notas diretas e de rubrica. Em C06, a mediana usa as
mesmas notas; a célula com proxy não é imputada.

`ranking_stability` (M§9): por empresa e por grupo; tau-b de Kendall implementado sem dependência
nova (fórmula com pares concordantes/discordantes e correção de empates; n ≤ 6).

## 4. Saídas

### 4.1 Colunas novas (só com o método ligado; com ele desligado, nenhuma coluna nova)

**`indicator_scores`**

| Coluna | Tipo | Conteúdo |
|---|---|---|
| `unit_kind` | str | quant_rank / rubric_level / fixed_map |
| `publication_level` | str | full / indicative / data_only / withdrawn / descriptive |
| `theme_evaluated` | bool | tema da unidade avaliado no grupo-ano |
| `unit_weight_v03` | float | `w_u` (após teto); 0 fora de `R_p` |
| `effective_weight` | float | `ω_{u,e}` |
| `score_source` | str | direct / rubric / proxy / null |
| `support_class` | str | direct / calculated / rubric / limit / provisional / estimated / proxy |
| `proxy_id`, `proxy_mode`, `proxy_value`, `proxy_unit` | str/float | só com proxy |
| `proxy_weight_factor` | float | só com proxy |
| `rubric_level` | int | 0–3 |
| `rubric_rule_fired` | str | ex.: `G39.level_2` |
| `rubric_version` | str | 0.2.0 |
| `low_discrimination` | bool | marca de rubrica/mapa |

`publication_state` ganha o valor `ranked_indicative`. `unit_weight` (v0.7) é mantida.

**`pillar_scores`**

| Coluna | Tipo | Conteúdo |
|---|---|---|
| `level` | str | plena / indicativa / sem_nota |
| `level_reason` | str | condição que decidiu o nível |
| `evaluated_coverage` | float | `c` |
| `structural_coverage` | float | `c*` |
| `evaluated_themes`, `not_evaluated_themes` | str | listas separadas por vírgula |
| `n_themes_scored`, `n_themes_own` | int | |
| `indicative_share`, `proxy_share`, `weak_share` | float | `ι`, `π`, `φ` |
| `share_direct`, `share_calculated`, `share_rubric`, `share_limit`, `share_provisional`, `share_estimated`, `share_proxy`, `share_ai_unverified` | float | parcelas de `ω` |
| `min_peers_used` | int | menor nº de pares entre as unidades com nota |
| `rubric_cap_applied`, `pillar_rubric_only` | bool | |
| `unit_weights_json` | str | `{"E02": 0.25, …}` |
| `confidence`, `confidence_reason` | str | |

`state` continua `scored` (plena ou indicativa) / `insufficient` (sem nota); `weighted_coverage`
recebe `c` com o método ligado.

**`esg_performance`**: `esg_level`, `esg_confidence`, `pillars_used`, `renormalized`,
`E_level`, `S_level`, `G_level`, `E_confidence`, `S_confidence`, `G_confidence`, `weights_used`
(já existe). `esg_state`: `consolidated` (três pilares) / `consolidated_flagged` (renormalizado) /
`not_consolidated`.

**`rankings`**: `level`, `confidence`, `position_full_only`, `n_ranked_full`.

### 4.2 Tabelas novas

- `group_stats`: `group_id, fiscal_year, measure, base, n, n_full, n_indicative, mean, median,
  best, best_entity, worst, worst_entity, focal_entity, focal_score, focal_level, focal_position,
  focal_minus_mean, focal_minus_median`.
- `theme_profile` (pontos fortes e fracos): `group_id, fiscal_year, entity_id, pillar, theme,
  theme_score` (média ponderada das unidades da empresa no tema), `peer_median_theme`,
  `difference`, `n_units`.
- `sensitivity_v03`: `scenario_id, scenario_label, fiscal_year, entity_id, measure, level, score,
  position, coverage, confidence`.
- `ranking_stability`: por empresa `fiscal_year, entity_id, official_position, min_position,
  max_position, range, n_scenarios_ranked, n_scenarios_total, modal_position,
  n_same_as_official, stability_class`; por grupo (linhas `entity_id = "__group__"`):
  `top3_same_order, top3_same_set, kendall_tau_median, n_scenarios_eligible`.

Todas com as colunas de proveniência atuais (`label`, `config_version`, `config_sha256`,
`engine_version`, `scenario_id`, …) e o rótulo "PRELIMINAR — método v0.3, não auditado".

## 5. Exemplo numérico completo (teste de aceitação)

Dados **sintéticos** (fixture de teste; não são empresas reais). Grupo com seis empresas de
referência A–F, um pilar `P` com quatro temas.

| Unidade | Tema | Tipo | Direção | Valores |
|---|---|---|---|---|
| Q1 | T1 | quant | maior | A 10, B 20, C 30, D 40, E 50, F 60 |
| Q2 | T1 | quant | menor | A 5, B 7, C 9 (D `not_disclosed`; E e F `not_collected`) |
| R1 | T2 | rubrica | maior | níveis A 3, B 1, C 1, D 0 (E `not_disclosed`; F `not_collected`) |
| R2 | T2 | rubrica | maior | níveis A 2, B 2, C 2, D 2 |
| Q3 | T3 | quant | maior | A 1, B 2 |
| Q4 | T4 | quant | menor | A 100, B 200, C 300, D 400 (E sem valor direto; F `not_collected`) |
| PX-Q4 | (proxy de Q4, `positioned`, mesma unidade) | | menor | E 250 |

**Passo 1–2 (estados e notas)**

- Q1: 6 pares → pleno. Notas: A 0; B 20; C 40; D 60; E 80; F 100.
- Q2: 3 pares → **indicativo**. Orientado (menor é melhor): A 100; B 50; C 0.
- R1: 4 níveis → pleno. Mapa fixo: A 100; B 33,3; C 33,3; D 0.
- R2: todos no nível 2 → **retirado** (peso fora da base; exibido).
- Q3: 2 pares → só dado → **tema T3 não avaliado**.
- Q4: 4 pares → pleno. A 100; B 66,6667; C 33,3333; D 0.

**Passo 3 (proxy):** E não tem Q4 direto; PX-Q4 posicionado: 250 está entre B (200 → 66,6667) e
C (300 → 33,3333): `t = 0,5` → **50,0000**. Peso × 0,5. As notas de A–D em Q4 não mudam.

**Passo 4 (pesos):** temas avaliados T1, T2, T4 (3). `w`: Q1 = Q2 = 1/6; R1 = 1/3; Q4 = 1/3.
`ρ` = 1/3 ≤ 0,50 → sem teto. Estruturais (4 temas; T2 com R1 e R2): Q1 = Q2 = R1 = R2 = 0,125;
Q3 = Q4 = 0,25.

**Passo 5 (empresas)**

| Empresa | Unidades (nota × ω) | c | c* | Nota | ι | π | Temas próprios | Nível | Confiança |
|---|---|---|---|---|---|---|---|---|---|
| A | Q1 0, Q2 100, R1 100, Q4 100 | 1,0000 | 0,6250 | **83,3333** | 0,1667 | 0 | 3 | plena | médio (ι > 0) |
| B | Q1 20, Q2 50, R1 33,3, Q4 66,6667 | 1,0000 | 0,6250 | **44,9889** | 0,1667 | 0 | 3 | plena | médio |
| C | Q1 40, Q2 0, R1 33,3, Q4 33,3333 | 1,0000 | 0,6250 | **28,8778** | 0,1667 | 0 | 3 | plena | médio |
| D | Q1 60, R1 0, Q4 0 | 0,8333 | 0,5000 | **12,0000** | 0 | 0 | 3 | plena | **alto** |
| E | Q1 80 (ω 1/6), Q4 proxy 50 (ω 1/6) | 0,3333 | 0,2500 | **65,0000** | 0 | 0,5000 | 1 | **indicativa** | baixo (c < 0,50) |
| F | Q1 100 | 0,1667 | 0,1250 | — | | | 1 | **sem nota** (1 unidade; c < 0,25) | — |

Contas: A = (0 + 100)/6 + 100/3 + 100/3 = 83,3333. B = 20/6 + 50/6 + 33,3/3 + 66,6667/3 = 4049/90.
C = 40/6 + 0 + 33,3/3 + 33,3333/3 = 2599/90. D = (60/6)/(5/6) = 12. E = (80/6 + 50/6)/(1/3) = 65.

**Passo 6 (ranking do pilar e estatísticas):** A 1ª (83,33, plena); E 2ª (65,00, indicativa);
B 3ª; C 4ª; D 5ª; F sem posição. `position_full_only`: A 1, B 2, C 3, D 4. Estatísticas (base
all, n = 5): média 46,8400; mediana 44,9889; melhor A 83,3333; pior D 12,0000. Com `focal_entity
= C`: C − média = −17,9622; C − mediana = −16,1111.

**ESG (casos de teste com notas de pilar dadas):**

1. E 83,3333 (plena, alto), S 50,0 (indicativa, baixo), G 70,0 (plena, médio) →
   0,30 × 83,3333 + 0,35 × 50 + 0,35 × 70 = **67,0000**, indicativa, confiança **baixo**.
2. E 60,0 (plena, médio), S sem nota, G 40,0 (indicativa, médio) → pesos 0,461538 / 0,538462 →
   **49,2308**, indicativa, renormalizado, confiança **baixo** (médio rebaixado um degrau).
3. Só G com nota → sem ESG. 4. E e S com nota, G sem nota → sem ESG (G obrigatório).

**Teto de rubricas (caso de teste):** pilar com G01, G03, G05, G09 (tema Conselho), G24 e G27
(Transparência), G39 (Ciber.), G13 (Compliance), todos ranqueados: `w0` = 1/16 para cada um dos
quatro de Conselho, 1/8 para G24 e G27, 1/4 para G39 e G13; `ρ = 3/4` > 0,50 → rubricas × 2/3,
demais × 2: **G01 = G03 = G05 = G09 = 1/8; G24 = G27 = 1/12; G39 = G13 = 1/6** (soma 1).

**Cenários (casos de teste):**

- C05 (penalização): D/Q2 (`not_disclosed`) recebe 0 → D: c = 1, nota **10,0000**, plena.
  E/R1 (`not_disclosed`) recebe 0 → E: c = 0,6667, nota **32,5000**; E/Q2 (`not_collected`) não é
  penalizado. F (tudo `not_collected`) continua sem nota.
- C06 (imputação pela mediana): medianas Q2 = 50, R1 = 33,3, Q4 = 50. D: **18,3333** (c = 1);
  E: Q2 50 e R1 33,3 imputados, Q4 continua proxy → c = 0,8333, nota **49,3200**; F: Q2, R1, Q4
  imputados → c = 1,0, nota **52,7667**.
- C03 (sem proxies): E fica só com Q1 → sem nota.
- C04 (sem rubricas): temas T1 e T4 → `w` Q1 = Q2 = 1/4, Q4 = 1/2.

Tolerância dos testes: 1e-4 nas notas, exato em níveis, estados e contagens.

## 6. Exemplo com dados reais (verificação de regressão, não aceitação)

Com as entradas atuais (harmonizada v0.7, sem passadas de rubrica registradas), o motor 0.8 com o
método ligado deve produzir em `fitness_core` 2025 (simulação do especialista, M§10):
E plena SATS 68,75, BF 64,58, SF 47,92, TGG 43,75; E indicativa PF 0,00 (proxy PX-E16-PERCLUB,
c = 0,75); Viva sem E; S sem nota para todas; G indicativa SATS 75,83, PF 70,00, BF 62,50, Viva
51,67, TGG 30,00, SF 3,33; ESG indicativa SATS 72,56, BF 63,46, PF 37,69, TGG 36,35, SF 23,91.
Divergência indica erro no motor ou na simulação; investigar antes de publicar.

## 7. O que o motor não pode fazer

- Converter ausência em zero fora dos cenários C05/C06.
- Usar proxy quando há valor direto, ou deixar proxy alterar nota de outra empresa.
- Atribuir nível de rubrica sem passada registrada ou sem observação de critério.
- Pôr exploratórias em pilar, ESG, ranking ou estatística.
- Gravar cenário em `rankings`, `pillar_scores` ou `esg_performance` oficiais.
- Ler nível de rubrica de qualquer arquivo editado à mão.

## 8. Compatibilidade com a v0.7

1. `method_v03` ausente: caminho de código atual, sem nenhuma coluna ou tabela nova.
2. **Teste obrigatório:** rodar o motor 0.8.0 com `pilot_v0.7.yaml` (inalterado) sobre uma cópia da
   Silver do Ciclo 2.1 num diretório temporário; comparar cada arquivo de saída com
   `exports/ciclo2/` byte a byte, depois de substituir na saída nova o valor da coluna
   `engine_version` (`0.8.0` → `0.7.0`) e de ignorar campos de data/hora do `manifest.json`. Mesmo
   conjunto de arquivos, mesmas colunas, mesma ordem de linhas.
3. Segundo teste: `pilot_v0.8.yaml` com `method_v03.enabled: false` → igual ao item 2, exceto as
   colunas de proveniência da configuração (`label`, `config_version`, `config_sha256`).
4. Nunca rodar `seib-score` nos diretórios padrão durante o desenvolvimento.

## 9. Testes exigidos (mínimo)

1. Exemplo da §5 inteiro (fixture sintética), nível a nível.
2. Proxy não muda notas/posições de terceiros; proxy ignorado quando há valor direto; proxy não
   cria unidade (original com 2 pares).
3. Retirado por empate sai da base e o tema deixa de ser avaliado se era o único.
4. Teto de rubricas (caso da §5); pilar só de rubricas → indicativa e marca.
5. Regras de nível de cada uma das 7 rubricas, com um caso por nível e um caso de conflito
   (E19), de `#suppliers` não contar (S23) e de `legal_floor:` excluir meta (G24).
6. Rubrica sem passada → `not_collected`; nível ≥ 2 sem segunda leitura → `PROVISÓRIO`.
7. Classes de suporte por prefixo exato (`ESTIMATIVA`, `LIMITE INFERIOR`, `LIMITE SUPERIOR`,
   `PROVISÓRIO`) — "estimativa parcial da empresa" em minúsculas **não** é estimativa.
8. Compatibilidade da §8 (itens 2 e 3).
9. Cada cenário C01–C19 altera só o que declara (teste de diferença de configuração).
10. Kendall tau-b com empates contra valores calculados à mão.
11. B3 inalterado com o método ligado.
