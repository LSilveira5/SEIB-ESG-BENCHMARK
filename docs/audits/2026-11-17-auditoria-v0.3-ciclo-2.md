# Auditoria independente da v0.3 (Ciclo 2)

- **Data:** 2026-11-17 · **Agente:** `independent-auditor` (claude-opus-5-5), somente leitura.
- **Objeto:** motor de scoring, tabela harmonizada, matriz metodológica, matriz quantitativa
  e trilha de evidência da v0.3.
- **Hashes auditados (iguais no início e no fim):** `harmonized_inputs_v0.3.yaml` dadef587… ·
  `indicator_matrix_v0.3.yaml` 02d041af… · `pilot_v0.3.yaml` 6fed8771… ·
  `proxy_metrics_v0.3.yaml` ed2581cd… · `b3_fre_rules_v0.2.yaml` 67b63289… ·
  `exports/ciclo2/manifest.json` 597c83e7…. Silver: última linha antes da auditoria run
  `…ingest-ca5522`; depois dos 40 eventos de verificação, run `…verify-209ff9` (350 linhas).
- **Criados por terceiros durante a auditoria:** `src/seib/dashboard/` e
  `tests/test_dashboard.py` (previstos, fora do objeto); **não previstos:**
  `registry/sources/workplace_quality_sources.yaml` e `docs/phase-2/14_WORKPLACE_QUALITY_REFS.md`.
- **Arquivamento:** transcrito pelo `architect` a partir do handoff; achados, números e
  severidades preservados. Respostas em [`../phase-2/15_V03_AUDIT_RESPONSE.md`](../phase-2/15_V03_AUDIT_RESPONSE.md).

## Achados

| # | Sev. | Achado | Correção recomendada | Responsável |
|---|---|---|---|---|
| V-1 | Importante | **Smart Fit G03 2024 excluída pelo motor por artefato de rótulo de unidade** (`inputs.py:394`): a linha harmonizada é `use`, mas os denominadores `b36e5985` e `ba2da3f1` estão em "conselheiras" e "conselheiros"; o motor rejeita com `unidades_divergentes_entre_denominadores` e a célula vira "not_comparable". Efeitos: G03 2024 ranqueia 5 pares em vez de 6; notas erradas de 4 empresas (Basic-Fit 50 em vez de 60; The Gym Group 0 em vez de 20; SATS 75 em vez de 80; Viva 25 em vez de 40); cobertura de G da Smart Fit em 2024 cai de 20% para 0%; a frase "mulheres no conselho: última nos dois anos" não se sustenta nas saídas de 2024. Mesmo mecanismo silencioso: 20 linhas `use` de catálogo de risco somem por `perimetro_excluido: unstated` | Padronizar a unidade em Silver por nova versão; o motor deve emitir aviso bloqueante sempre que derrubar uma linha `use` | `data-engineer`, `esg-specialist` |
| V-2 | Importante | **S08 continua sem um nível único de alta gestão** (R-7 não corrigido em substância). Conferido nos documentos, 2025: Basic-Fit 15 de 39 (38%) — o próprio relatório diz que "top management" exclui o Leadership Team e é a mesma definição de "middle management"; SATS Group Management 60% (n≈10); Viva CEO e diretos 20% (n≈5); The Gym Group definição ampliada em 2025 ("Head of"), 38,5%; Smart Fit "Diretoria" 5 de 26 (19,23%), em 2024 só Brasil. Com n = 5, uma pessoa vale 20 p.p. | S08 para descritivo ou só dados até existir contagem de nível homogêneo | `esg-specialist`; decisão do `architect` |
| V-3 | Importante | **Regra "contagem de rótulos não vira insumo" aplicada de forma inconsistente no G01.** Viva está em `exclude` com "not_disclosed", mas os insumos de Smart Fit ("contagem de linhas 'Independente (Efetivo)'") e Planet Fitness ("count of names listed"), e o G09 da Smart Fit, também são contagens do extrator. A Viva publica rótulos para 4 conselheiros (3 independentes); incluída, teria 75% e o G01 2025 teria 5 pares. "not_disclosed" é falso | Regra única: aceitar contagens de rótulos para todas ou excluir todas | `architect`, `esg-specialist` |
| V-4 | Importante | **Categorias de ausência inverídicas.** (a) "not_applicable" por declaração da empresa em 6 células (Basic-Fit E22, E30, E31 de 2025; SATS S17 de 2024 e 2025; SATS S18 de 2025), contra a metodologia §2; no S17 da SATS a nota só diz "Not published". (b) Viva 2023, S08 e G03 "not_disclosed", mas a nota diz que o CG Statement de FY2023 não foi obtido: é "not_collected" (o S08 2023 pode ganhar o 4º par). (c) G03 Smart Fit 2024 "not_comparable" por artefato (V-1). Amostra de 30 células de ausência: 25 corretas, 3 erradas, 2 discutíveis | "Declarado não material" vira marca dentro de "not_disclosed"; "not_disclosed" exige documento-fonte lido | `esg-specialist`, `data-engineer` |
| V-5 | Importante | **Cenário exploratório publica nota e ranking de pilar sem o rótulo "inconclusivo"** (`scenarios/exploratory_min3/pillar_scores.csv`, `rankings.csv`): 2025 G — Planet Fitness 73,89, The Gym Group 46,11, Smart Fit 0,0; 2024 E — Basic-Fit 75, SATS 70,8 | Não gerar pilares e rankings no cenário, ou marcar `exploratory_inconclusive` | `data-engineer` |
| V-6 | Importante | **DDQ com componentes comuns, mas sem comparabilidade real** (R-8): R = 100 para todos; só C discrimina, e C mede a profundidade da coleta do SEIB (na B3, Smart Fit C 52,5 e DDQ 78,4; demais C 12,5 e DDQ 60,2); T da Smart Fit "não avaliado" em 2025 embora haja datas | Não comparar DDQ entre entidades com profundidade de coleta desigual; coletar datas | `esg-specialist`, `data-engineer` |
| V-7 | Importante | **Alertas críticos falsos no painel de risco:** Smart Fit G19 2025 ("não foram identificadas deficiências significativas" dispara alerta); Basic-Fit G20 2025 ("immaterial misstatement in accrued audit costs" vira alerta crítico) | G19 olha só a categoria da opinião; G20 exige materialidade | `data-engineer`, `esg-specialist` |
| V-8 | Importante | **Saídas da B3 ainda rotuladas como "fiscal_year"** em `pillar_scores.csv`, `rankings.csv`, `esg_performance.csv` (R-1, residual); Markdown, JSON e matriz longa estão corretos | Acrescentar `year_basis` e `period_label` | `data-engineer` |
| V-9 | Importante | **B3: tamanho do conselho em G01 (7.3) e G03 (7.1D) diverge dentro da mesma versão do FRE** em 16 de 49 companhias (ano-ref 2024) e 18 de 50 (2025); ex.: Smart Fit 9 contra 8; Hotéis Othon 6 contra 3 | Reconciliar e marcar ou excluir divergentes | `data-engineer` |
| V-10 | Menor | Conselho da Smart Fit em 2025: 8 (FRE v6 de 12/01/2026) ou 9 (RS 2025 p.66 e p.54). A diferença é Edgard Gomes Corona, que no FRE v6 consta só como Diretor-Presidente. A marca "inclui o presidente, que deixou a presidência" está errada. Alternativas: 33,3% e 11,1%; a posição não muda | Registrar o conflito e corrigir a marca | `document-intelligence` |
| V-11 | Menor | Decisão do R-6 para a Planet Fitness (linha "Corporate clubs") não implementada: a linha não foi ingerida. E02 2024 seria 472,8 em vez de 478,1; a posição não muda | Coletar | `document-intelligence` |
| V-12 | Menor | Troca S16 → S17 implementada antes da aprovação do usuário; não alterou resultado | Decisão do usuário | `architect` |
| V-13 | Menor | Textos defasados ou contraditórios: matriz (E02) e metodologia §4.7 aceitam denominador "fim de período"; S08 na matriz não reflete o R-7; §6 e §11 dizem G09 "0 com 3 pares"; resíduo "derivações gravadas em Silver"; `groups.csv` lista 2026 | — | `esg-specialist`, `data-engineer` |
| V-14 | Menor | Exibições que confundem: `distance_to_median` para valores excluídos de redes posicionadas; posição de posicionadas colide com a do universo principal; E08 2025 da Smart Fit (estimativa da empresa) sem marca "estimated"; trecho de evidência do G01 2025 da TGG não contém o número | — | `data-engineer`, `document-intelligence` |

## Vereditos R-1 a R-15

| # | Veredito | Evidência resumida |
|---|---|---|
| R-1 | Corrigido com ressalva | Rótulo por ano-ref no MD, JSON e matriz longa; recálculo independente de G01, G03 e pilar parcial (294 linhas, 0 divergências); Smart Fit ano-ref 2025: G01 4/9 = 44,4 (nota 54,17), G03 1/8 = 12,5 (31,25), parcial 42,71. Ressalvas V-8 e V-9 |
| R-2 | Corrigido | 2026 em `in_progress`; resíduo cosmético em V-13 |
| R-3 | Corrigido | 0% nos quatro casos |
| R-4 | Corrigido com ressalva | V-10 |
| R-5 | Corrigido | E05 descritivo (Basic-Fit, Planet Fitness, SATS); Smart Fit e TGG fora; proxy à parte |
| R-6 | Corrigido com ressalva | Contas refeitas (2024; 2025): Basic-Fit 259404/1488,5 = 174,27; 298309/1645,5 = 181,29. Planet Fitness 127.424/266,5 = 478,14; 142.160/284,5 = 499,68. TGG 52.553,5/239 = 219,89; 53.798,9/252,5 = 213,07. SATS 101356/274 = 369,91; 94749/272,5 = 347,70. Ressalva V-11 |
| R-7 | Não corrigido em substância | V-2 |
| R-8 | Corrigido formalmente, não em substância | V-6 |
| R-9 | Corrigido | Alertas novos em V-7 |
| R-10 | Corrigido com ressalva | 3600 células, 2899 sem valor, todas com categoria; erros em V-4 |
| R-11 | Corrigido | — |
| R-12 | Corrigido com ressalva | V-12; mudança de terceiro em `registry/` |
| R-13 | Corrigido | — |
| R-14 | Corrigido com ressalva | V-13 |
| R-15 | Corrigido | Marca "fotografia defasada" no S08 e G03 da Viva |

## Verificações

- **Regras de publicação:** nenhuma nota ou posição fora do estado `ranked` em
  `indicator_scores`, nas matrizes longas, em `in_progress` nem no JSON; nenhum pilar com
  nota no oficial. Único vazamento: V-5.
- **Notas ranqueadas** (G03 2023; E02, G03, S08 de 2024; E02, G01, G03, S08 de 2025):
  48 células recalculadas, todas iguais, exceto o G03 2024 (V-1).
- **Cobertura ponderada de 2025:** E 12,5% (Basic-Fit, Planet Fitness, TGG, SATS), 0
  (Smart Fit, Viva); S 11,1% para todas, exceto Planet Fitness (0); G 40% (Smart Fit,
  Basic-Fit, Planet Fitness, TGG), 20% (SATS, Viva).
- **Matriz metodológica:** 120 IDs e textos idênticos ao CSV; 18 `pillar_score`, todos de
  desempenho; proxies fora de nota e de cobertura; amostra de 20: 17 se sustentam, 3 com
  ressalva (E02, S08, G01).
- **Trilha de evidência:** 40 de 40 valores encontrados na página citada; derivados
  conferem; 15 células de ausência: 12 corretas, 3 com problema.
- **Segunda extração:** 40 de 40 confirmados (limite inferior de 95% ≈ 92,8%). Só
  parcialmente cega: em cerca de 34 dos 40 o valor derivado já tinha aparecido nas saídas.
- **Testes:** `pytest` verde (1 xfailed); `seib-registry validate` OK; `seib-data validate`
  OK; `seib-score --no-silver` executado duas vezes com saídas idênticas entre si e aos
  exports oficiais.

## Respostas diretas do auditor

- **(a) Notas por indicador, uso interno.** E02 2024/2025: sim, como preliminar, com
  ressalvas de perímetro (Planet Fitness só próprias e com escritórios; SATS só energia
  comprada; Basic-Fit com carros, escritórios e 27–32% estimado), sem ajuste de clima;
  Smart Fit não comparável; ordem robusta. G01 2025: só com ressalva, resolvendo V-3 antes;
  a Smart Fit fica em último em qualquer cenário. G03: 2023 e 2025 utilizáveis com
  ressalva; **2024 não**, até corrigir V-1. S08: **não** como nota; só descritivo.
- **(b) Mecanismo de pilar e consolidação.** A aritmética está validada. Para uso, ainda
  não: V-5; consolidação nunca exercitada com dados; pesos não aprovados; G com um único
  tema; S08 e G03 contando duas vezes a representação feminina; defeitos a montante.
- **(c) Matriz quantitativa e trilha de evidência.** Para consultar valores, sim.
  Ressalvas: categorias de ausência não plenamente confiáveis (V-4); linhas não
  harmonizadas misturam recortes; ler sempre as flags; B3 identificada por ano-ref.

## Limitações e não auditado

Leitura no texto extraído, sem renderizar; auditor da mesma família de modelos dos
coletores; nenhuma URL externa aberta. Não auditado: licenças; dados de controvérsias
(exceto alertas); insumos das redes posicionadas além da conta; qualidade dos testes;
`src/seib/dashboard/`; consolidação ESG com dados reais.
