# Reauditoria independente do motor de scoring SEIB v0.4 (Ciclo 2)

- **Data:** 2026-11-17
- **Auditor:** `independent-auditor` (somente leitura). Transcrito pelo `architect` a partir do
  relatório devolvido pelo auditor; o conteúdo dos achados não foi alterado.
- **Independência:** o auditor não produziu nenhuma parte da v0.4. O relatório da v0.3 foi
  feito por outra execução do mesmo papel, da mesma família de modelos dos coletores.

## Tarefa

Reauditoria somente leitura da v0.4. Escopo: (1) status de V-1 a V-14; (2) recálculo
independente de E02, G01, G03 e G09 (2024 e 2025) e do pilar G das academias; (3) segunda
leitura dos documentos-fonte para uma amostra; (4) comparabilidade de G01, G03, G09 e E02;
(5) diagnósticos `pivotal_units` e `low_discrimination_units` e a manutenção de
ENGINE_VERSION 0.4.0; (6) regras gerais; (7) afirmações do `16_CYCLE2_REPORT.md` e do
`RANKING_PRELIMINAR.md`.

## Objeto auditado

Hashes iguais no início e no fim da auditoria:

- `pilot_v0.4.yaml` a11feeb0…
- `harmonized_inputs_v0.4.yaml` 252de538…
- `indicator_matrix_v0.3.yaml` 02d041af…
- `proxy_metrics_v0.3.yaml` ed2581cd…
- `b3_fre_rules_v0.2.yaml` 67b63289…
- `exports/ciclo2/manifest.json` 49469036…
- Os 14 arquivos de `src/seib/scoring/*.py`, os de `src/seib/dashboard/*.py` e o `app.js` não
  mudaram durante a auditoria (sha256 antes e depois).
- Os arquivos v0.3 têm os mesmos hashes registrados na auditoria anterior.
- Silver no commit `…ingest-d20894`.

**Código e configuração não estão congelados:** todo o código e toda a configuração da v0.3
e da v0.4 estão fora de commit (`git status` mostra M/?? em `src/seib/scoring/`,
`config/scoring/*v0.3*`, `*v0.4*`, testes e docs).

## Veredito geral

**Sim com condições, só no nível de indicador; não para o pilar de Governança.**

- **Notas por indicador:** aritmética correta e reproduzível. Os valores conferem com os
  documentos em 100% da amostra.
- **E02 e G03:** utilizáveis como preliminares, com as ressalvas de perímetro e de data-base.
- **G01:** utilizável só com a sensibilidade da SATS explícita (W-2).
- **Pilar G:** não deve ser tratado como validado. Ele existe apenas porque o G09 entra. No
  G09, o único dado que diferencia as empresas é um limite inferior da Smart Fit, e a regra
  de inclusão é aplicada de forma inconsistente entre Smart Fit e Basic-Fit (W-1). Sob
  qualquer regra consistente, a tabela do pilar muda ou deixa de existir.

## Achados novos

| # | Sev. | Achado | Evidência verificável | Impacto | Correção recomendada | Responsável |
|---|---|---|---|---|---|---|
| W-1 | **Crítico** | **O pilar G só fecha por causa de um G09 que discrimina por limite inferior e por regra aplicada de forma assimétrica.** Smart Fit entra com 2 de 3: o coordenador não tem rótulo de independência e o motor o trata como não independente. Basic-Fit fica fora "por exigir subtração", embora o documento rotule nominalmente o único membro não independente. O G09 também é dominado pelo regime de listagem (EUA: Rule 10A-3), o que a própria metodologia (§4, item 6) diz que não deve pontuar | FRE v5 (c93150e3), p.236: Edward Ruiz com cargo "Outros", descrição "Coordenador do Comitê", sem rótulo; rótulos "Membro Independente do Comitê" para Claudia Soares (p.235) e Welerson Cavalieri (p.241). FRE v6 (dc861d96): mesmo padrão (p.236–237 e p.244). Flag do próprio motor em `indicator_scores.csv` (G09 smartfit 2024): "o Coordenador (Edward Ruiz) não tem o rótulo, o que não implica não independência". Basic-Fit AR2024 p.128 ("Hans Willemse is considered a non-independent member… 83,3% independent") e p.130 ("Audit & Risk Committee consists of three members: Carin Gorter (chair), Hans Willemse and Rob van der Heijden"); o mesmo no AR2025 p.126/128. Harmonizada v0.4, G09 basic-fit 2024/2025: `exclude`, "sem subtração". Proxy PF 2026 p.29: independência "under the rules of the NYSE and under Rule 10A-3". `SCORING_METHOD_V0.2.md:105-107` | Quatro cenários recalculados. **C** (Ruiz independente, 3/3): G09 com empate total, retirado, cobertura de 40%, **nenhuma empresa com nota de pilar** em 2024 e 2025. **D** (limite inferior excluído): o mesmo resultado. **B** (Basic-Fit 2/3 incluída): Basic-Fit passa a ter nota (56,7; 4ª em 2024 e 3ª em 2025), Smart Fit 3,3, Planet Fitness 80,0/76,7. A frase "Smart Fit última em independência do comitê de auditoria" (relatório §1) não se sustenta como fato | Regra única para G09 antes de publicar o pilar. Opções: (a) G09 descritivo/fora de nota até haver rótulo para todos os membros; (b) aceitar o rótulo nominal de não independente (Basic-Fit) e tratar membro sem rótulo como "não determinado", excluindo a célula. Reapresentar o pilar sob a regra escolhida. Retirar a afirmação de "última" no G09 | `architect` (decisão de alto impacto), `esg-specialist` |
| W-2 | **Alto** | **SATS G01 = 5/7 está rotulado como "contagem de rótulos publicados", mas resulta de inferência por cargo, que a regra V-3 diz excluir.** O documento declara todos os 7 independentes e, numa definição mais estrita, os 5 eleitos pelos acionistas. Os 2 representantes de empregados são contados como não independentes por papel, não por rótulo | SATS AR2024 p.22: "All members of the Board are non-executive and independent" e "all the shareholder-elected members are independent from the company's management, material business contacts and largest shareholders"; o mesmo no AR2025 p.25. Flag em `indicator_scores.csv` (G01 sats 2024): "os 2 representantes de empregados NÃO são cobertos… contados… como não independentes". Regra em `15_V03_AUDIT_RESPONSE.md` (V-3): "Só fica fora o que exigiria inferência (subtração, nomes, cargos)" | Cenário A (SATS 7/7): G01 da SATS passa de 40 para 100 e o **1º lugar do pilar muda de Planet Fitness para SATS nos dois anos**. 2024: SATS 80,8, PF 70,8, Viva 50,8. 2025: SATS 87,5, PF 67,5, Viva 44,2 | Aplicar a V-3 literalmente (7/7, ou célula excluída) ou declarar a definição estrita como regra metodológica aprovada para todas as empresas. No mínimo, publicar a sensibilidade junto ao G01 e ao pilar | `architect`, `esg-specialist` |
| W-3 | Médio | **Heterogeneidade de definição em G01 e G09 sem critério explícito, ao contrário do S08.** Os códigos de independência diferem (holandês com conselho de supervisão em dois níveis, NYSE, Reino Unido, ASX, Noruega, Novo Mercado). A heterogeneidade não está em `measurement_bases` nem em `force_descriptive`; a metodologia só manda marcar. O S08 foi forçado a descritivo por motivo análogo (V-2) | `pilot_v0.4.yaml` (`measurement_bases`, `force_descriptive: [S08]`); `SCORING_METHOD_V0.2.md:111-112`; relatório §4 ("Definições… não foram harmonizadas") | Ranking de G01 e G09 e, por consequência, o pilar G | Registrar em ADR/metodologia o critério que leva um indicador a `force_descriptive` e aplicá-lo a G01 e G09; ou manter o ranking com análise de sensibilidade publicada | `esg-specialist`; decisão do `architect`/usuário |
| W-4 | Médio | **Objeto não congelado e versão do motor que não identifica o código.** Código e configuração da v0.3/v0.4 estão fora de commit. ENGINE_VERSION 0.4.0 foi mantida depois de mudar o esquema de saída (duas colunas novas): há dois artefatos diferentes rotulados 0.4.0. O manifesto registra hashes de configuração, mas não do código | `git status`; `src/seib/scoring/__init__.py:18`; `manifest.json` sem hash de código. O protocolo (`AGENT_PROTOCOL.md`, REVIEW) exige congelar o objeto antes da auditoria | Rastreabilidade de todos os resultados (não altera notas) | Commit/tag autorizado pelo usuário; incluir `code_sha256` no manifesto ou subir para 0.4.1 | `data-engineer`; autorização do usuário |
| W-5 | Médio | **A fotografia de governança da Smart Fit para 2024 vem do FRE v5 de 24/11/2025**, cerca de 11 meses após o fim do exercício. Fica fora da janela de 6 meses da regra H6.3b e é atribuída a 2024 pelo `period_end` gravado (2024-12-31) | Flag em `indicator_scores.csv` (G09 smartfit 2024); `pilot_v0.4.yaml` (`instant_snapshot_attribution: max_months_after_fiscal_year_end: 6`) | G01 e G03 de 2024 são corroborados pelo RS 2024 (Silver: 8 membros e 3 independentes, cf96bdc7 p.67/75), sem efeito. G09 2024 não tem fonte dentro da janela | Regra explícita de exceção, com marca, ou fonte dentro da janela | `esg-specialist`, `data-engineer` |
| W-6 | Baixo | Localização de evidência incompleta; os valores estão corretos | G09 SF 2024 cita p.235, mas Ruiz está na p.236 e o rótulo de Welerson na p.241. G09 SF 2025 cita p.237, mas o rótulo de Welerson está na p.244 do FRE v6. G09 TGG 2024: o numerador cita p.38, mas o comitê está na p.44 | Trilha de evidência | Completar `page` nas evidências | `document-intelligence` |
| W-7 | Baixo | `exports/ciclo2/_v0.3/` mantém saídas retiradas sem marca: notas de G03 2024 erradas e pilar/ranking do cenário exploratório (vazamento V-5) | Diretório `_v0.3/scenarios/exploratory_min3/` com `pillar_scores.csv` e `rankings.csv`; não há README | Risco de reuso de resultado retirado | README "RETIRADO — não usar" ou mover para fora de `exports/ciclo2` | `data-engineer` |
| W-8 | Baixo | Afirmações do relatório não reproduzidas ou cosméticas | "16.353 valores vigentes": Silver tem 16.425 observações, 16.431 versões não substituídas e 15.624 valores normalizados. "26 de 80": a matriz longa dá 18 de 72 células com valor para a Smart Fit. "~480 observações e 410 notas" não verificado. Duas seções "## 9". O RANKING mostra cobertura E de "12%" para 12,5% (arredondamento) | Confiança no relatório | Corrigir ou citar a consulta que gera cada número | `architect` |
| W-9 | Baixo | Perímetro do denominador de E02 da Basic-Fit em 2025 sem marca: 1.716 "owned" inclui 56 clubes próprios da Clever Fit adquiridos em nov/2025. Não verificado se os 298.309 MWh os incluem | Basic-Fit AR2025 p.21 | E02 2025 da Basic-Fit (cerca de 1,7% do denominador). A posição não muda (181 contra 213) | Marca de perímetro | `document-intelligence` |
| W-10 | Baixo | Testes cobrem só `pivotal_units`; não há teste de `low_discrimination_units` nem de invariância das notas com as colunas novas | `tests/test_scoring_v04.py:368-384` | Regressão futura | Acrescentar os testes | `testing-qa` |

## Status de V-1 a V-14

| # | Status | Evidência |
|---|---|---|
| V-1 | **Corrigido, com ressalva** | G03 SF 2024 = 1/(1+7) = 12,5 ranqueado. Notas 2024 conferem com o esperado: Basic-Fit 60, The Gym Group 20, SATS 80, Viva 40. `unit_family`/`DroppedUseRowsError` em `inputs.py:40-100` e `engine.py:416`. Ressalva: linhas `use` do catálogo de risco continuam descartadas como aviso e não como erro (8 linhas em `dropped_rows.csv`). `COUNT_UNIT_FAMILY` junta "diretores" e "conselheiros" sem checar o órgão |
| V-2 | Corrigido | S08 `descriptive_forced_non_homogeneous_definitions`, sem nota, nos dois grupos |
| V-3 | **Parcialmente corrigido** | Viva entra (3/4; AR2024/2025 p.12). Mas SATS G01 é inferência por cargo rotulada como contagem de rótulos (W-2), e o G09 é assimétrico entre SF e BF (W-1) |
| V-4 | Corrigido nos casos citados | Nenhuma célula `not_applicable` na harmonizada. BF E22/E30/E31 2025, SATS S17/S18 2025: `not_disclosed` + "declarado não material". Viva 2023 S08/G03: `not_collected`. Amostra de 30 células não refeita |
| V-5 | Corrigido, com resíduo | O cenário só tem `indicator_scores` (56 linhas, todas `exploratory_inconclusive`) e `groups`. Resíduo em W-7 |
| V-6 | Corrigido (T ainda limitado) | `ddq_score` nulo em 57 de 57 linhas; não há DDQ na B3. `published_at` nulo para BF e Viva |
| V-7 | Corrigido | SF G19 2025 e BF G20 2025 com `critical_alert=false` e `legacy_alert_v03=true` |
| V-8 | Corrigido | `year_basis` = `fre_reference_year` e `period_label` na B3 |
| V-9 | Parcialmente corrigido | Só marcação: 42 entidade-ano com `tamanho_do_conselho_divergente_entre_secoes`. Reconciliação pendente |
| V-10 | Corrigido | Flag "CONFLITO DOCUMENTADO (V-10)" no G01 SF 2025; 3/8 conferido no FRE v6 |
| V-11 | **Não corrigido** | Flag "V-11 NÃO IMPLEMENTADO" no E02 PF 2024. Corrigido seria 472,8 (2024) e 494,2 (2025) contra 478,1 e 499,7; a posição não muda |
| V-12 | Corrigido como processo | "PENDENTE DE APROVAÇÃO DO USUÁRIO" em todas as saídas; decisão pendente |
| V-13 | Parcialmente corrigido | `groups.csv` sem 2026. Defasados: `SCORING_METHOD_V0.2.md:108` e matriz E02, §6 (S08 ranqueável, G 40%), §11 (G09 "sem contagens") |
| V-14 | Corrigido | E08 SF 2025 `estimated`; evidência do G01 TGG 2025 contém a base do 50%; `distance_to_median` nunca aparece com exclusão; coluna `positioned_rank_equivalent` existe |

## Recomputação independente

Feita a partir de valores relidos nos documentos, com implementação própria de posto médio.
Tudo bate até o arredondamento.

| Resultado | Esperado (relatório/saída) | Recalculado | Bate? |
|---|---|---|---|
| E02 2024 (BF/TGG/SATS/PF), MWh/academia | 174,3 / 219,9 / 369,9 / 478,1 | 174,27 / 219,89 / 369,91 / 478,14 | Sim |
| E02 2025 | 181,3 / 213,1 / 347,7 / 499,7 | 181,29 / 213,07 / 347,70 / 499,68 | Sim |
| G01 2024 (BF, PF, Viva, SATS, TGG, SF), % | 83,3; 75; 75; 71,4; 42,9; 37,5 | iguais (notas 100; 70; 70; 40; 20; 0) | Sim |
| G01 2025 | 83,3; 80; 75; 71,4; 50; 37,5 | iguais (100; 80; 60; 40; 20; 0) | Sim |
| G03 2024 (PF, SATS, BF, Viva, TGG, SF), % | 50; 42,9; 33,3; 25; 14,3; 12,5 | iguais (100; 80; 60; 40; 20; 0) | Sim |
| G03 2025 (SATS, PF, BF, TGG, Viva, SF) | 42,9; 40; 33,3; 25; 25; 12,5 | iguais (100; 80; 60; 30; 30; 0) | Sim |
| G09 2024 e 2025 | PF, SATS, TGG, Viva 100; SF 66,7; BF sem valor | iguais (62,5 ×4; 0) | Sim |
| Pilar G 2024 | PF 77,5; SATS 60,8; Viva 57,5; TGG 34,2; SF 0; BF sem nota | 77,5; 60,83; 57,5; 34,17; 0; BF insuficiente (40%) | Sim |
| Pilar G 2025 | PF 74,2; SATS 67,5; Viva 50,8; TGG 37,5; SF 0; BF sem nota | 74,17; 67,5; 50,83; 37,5; 0; BF insuficiente (40%) | Sim |

Reprodução do motor em pasta temporária (`--data-dir`, `--export-dir`, `--no-silver`):
`pillar_scores`, `indicator_scores`, `rankings`, `esg_performance`, `ddq`, `risk_panel`,
`dropped_rows`, `indicator_matrix_long`, `derivations`, `derivation_inputs`,
`evidence_index`, `coverage_matrix_six` e `absence_summary` **byte a byte idênticos** a
`exports/ciclo2`. O `RANKING_PRELIMINAR.md` difere só em `generated_at`.

## Fidelidade ao documento

**Não foi às cegas:** o auditor viu os valores da harmonizada antes de abrir os PDFs. É
releitura confirmatória, não segunda extração cega.

Cerca de 72 valores de insumo relidos no texto extraído e em HTML. **72 de 72 conferem em
valor**; página correta na maioria, com as exceções de W-6.

- G09 (24 valores): as 6 empresas × 2024/2025.
- G01 (22): SF (FRE v5 p.208/217/230/233; v6 p.212/219/232), SATS, Viva, BF, PF, TGG.
- G03 (12): SF, SATS, Viva, BF, PF 2024, TGG 2024/2025.
- E02 (14): numeradores e denominadores de BF, PF, SATS, TGG.
- Informação nova, não incorporada pela harmonizada: rótulo nominal do não independente no
  comitê da Basic-Fit (W-1); declaração de independência total da SATS (W-2); clubes Clever
  Fit no denominador de 2025 (W-9).

## Comparabilidade

- **E02:** ranqueável com ressalva de perímetro. A ordem é robusta à correção V-11.
- **G03:** ranqueável com ressalva de data-base.
- **G01:** a regra atual não o força a descritivo, mas a escolha da SATS muda o líder do
  pilar (W-2/W-3).
- **G09: deveria ser descritivo ou ficar fora de nota pelas regras do próprio projeto:**
  comitê da SATS de 2 pessoas com rótulo coletivo; valor da Smart Fit é limite inferior;
  Basic-Fit excluída de forma assimétrica; indicador dominado por regime regulatório
  (metodologia §4.6).

## Acréscimo de sensibilidade

- Cálculo correto: a nota é calculada antes de `pivotal_units` e não depende dele;
  `low_disc` é só rótulo de saída.
- Notas inalteradas: a reprodução bateu byte a byte. A igualdade das colunas antigas antes e
  depois do acréscimo não é verificável pelo auditor sem cópia pré-acréscimo.
- Valores corretos para as 5 empresas com nota em 2024 e 2025.
- Texto da ressalva fiel, mas incompleto: não diz que o único valor que diferencia no G09 é
  um limite inferior, nem que, removido ou elevado, o pilar desaparece.
- ENGINE_VERSION 0.4.0: semanticamente defensável; insuficiente na governança (W-4).

## Regras gerais

Verificado e sem problema: nenhum ausente vira zero; nenhuma imputação; o 0 da Smart Fit é
posto, não ausência; proxies fora de nota; linha `use` descartada gera erro, exceto no
catálogo de risco; cenário sem pilar e sem ranking; DDQ sem agregado; B3 com rótulo de
ano-ref e grupo próprio; "preliminar, não validado" em todas as saídas; nenhum arquivo de
`config/scoring` já commitado foi editado no lugar; alteração em
`fin_ctx_metrics_v1.yaml` é aditiva.

## Afirmações dos relatórios

- **Conferem:** coberturas de 12,5% (E) e 0% (S); G 60%; contagens de 2025
  (222/268/202/21/3/2/2 = 720); "337 conferidos, 2 no indicador errado".
- **Não reproduzidas:** ver W-8.
- **Não sustentadas:** "Smart Fit última em independência do comitê" e o pilar G como
  resultado (W-1).

## Testes executados pelo auditor

- `uv run pytest`: 296 testes, 1 xfail, código de saída 0.
- `uv run seib-registry validate`: OK (120 indicadores, 62 entidades).
- `seib-score` em pasta temporária: saídas idênticas às oficiais.
- `seib-dashboard`: não executado.

## Não verificado

- Mapeamento da fatia "Female 40%" do gráfico da Planet Fitness 2025.
- Se os 298.309 MWh da Basic-Fit incluem a Clever Fit.
- Regras da CVM/Novo Mercado sobre independência do coordenador do comitê de auditoria.
- Igualdade das colunas antigas antes e depois do acréscimo.
- Dashboard renderizado (só o template).
- Grupo B3 (não recalculado).
- Nova amostra de células de ausência.
- Licenças, controvérsias e integridade da Silver além das contagens.
- "~480 observações e 410 notas".

Limitações: segunda leitura não cega; leitura só no texto extraído.

## Questões em aberto

1. Regra única para G09: descritivo/fora de nota, ou inclusão da Basic-Fit com tratamento de
   "membro sem rótulo". Decide se o pilar G existe.
2. Definição de independência em G01: a declaração da empresa (SATS 7/7) ou a definição
   estrita para todas.
3. Critério explícito para `force_descriptive` (G01/G09 contra S08).
4. Autorização do usuário para commit/tag do objeto e para subir a versão ou incluir o hash
   de código no manifesto.
