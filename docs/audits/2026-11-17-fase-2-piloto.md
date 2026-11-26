# Auditoria independente — piloto da Fase 2 (ciclo 1)

- **Data:** 2026-11-17 (UTC) · **Agente:** `independent-auditor` (claude-opus-5-5), somente leitura.
- **Objeto:** árvore de trabalho sem commit de congelamento (o usuário não autorizou
  commits). A árvore mudou durante a auditoria (configuração de scoring, tabela
  harmonizada v0.2, exports), o que o auditor declara.
- **Arquivamento:** transcrito pelo `architect` a partir do handoff do auditor. O conteúdo
  dos achados, números, hashes e severidades foi preservado; só a formatação foi ajustada.
  Nenhum achado foi omitido, atenuado ou corrigido aqui.
- **Resposta aos achados:** [`../phase-2/06_AUDIT_RESPONSE.md`](../phase-2/06_AUDIT_RESPONSE.md).

## Contexto e hashes

`git status --short` (igual no início e no fim): modificados `CLAUDE.md`,
`docs/decisions/README.md`, `pyproject.toml`, `src/seib/registry/cli.py`,
`src/seib/registry/loader.py`, `tests/test_agents_and_repo.py`, `uv.lock`; não rastreados
`config/calculations.yaml`, `config/scoring/`, ADR-0009, `SCORING_PILOT_V0.1.md`,
`docs/methodology/original/`, `docs/phase-2/`, `registry/entities/`,
`registry/indicators/{dictionary,metrics,original}/`, 13 arquivos novos em
`registry/sources/`, `src/seib/pipeline/`, `src/seib/registry/catalog.py`,
`src/seib/scoring/`, 4 testes novos.

sha256 no início (≈00:20 UTC):

| Arquivo | sha256 |
|---|---|
| `b3_fre_rules_v0.1.yaml` | 73160111843127be987ec84a5d155126bf205c6e819022c1df55d4fa6520a86f |
| `harmonized_inputs_v0.1.yaml` | c3810b9e97909b9d12458c5eb89e1d4246d2bac0461b95cad76409ffaf2b0564 |
| `indicator_roles_v0.1.yaml` | 038fb7f468c5043a72c2ff6c772ff31190c4899d7406f640cdbcb57f1ada6e83 |
| `pilot_v0.1.yaml` | 4f1a989ba2f0322fe16d120b54ce6c346e61bc88393b4314bb00f815d82ef3fe |
| `calculations.yaml` | fff64e8a264ba0ebc3aa3066691b93c569cc98dbe30ea2caf49458b414ad6549 |

`data/silver/_commits.jsonl`: 10 linhas; última `20261117T001308297440Z-ingest-c8ad4f`
(sha256 da linha e5f3ab0251a40bd7eda3ff93dc3956979d5db7eb0f2558c5f9ef5f43c8f0aa43).

No fim (≈01:18 UTC): `pilot_v0.1.yaml` = 376b394a95bbbc9177ced945a46d1f10b41e45170bcbb04c9d0fc295d0d249d4
(alterado durante a auditoria); arquivo novo `harmonized_inputs_v0.2.yaml` =
aa1e51576434fee14a7bca9f30d99d5541d114e9ec4c134fad9dda39ec3f6b2d; demais inalterados.
`_commits.jsonl`: 268 linhas (257 commits `verify` do auditor e 1 `score-derive` alheio às
01:06Z). `exports/ciclo1/` foi regenerado por terceiros às 01:07:23Z com a tabela 0.2.0: a
Parte C usa essa versão; a Parte A seguiu a v0.1, como pedido.

## Parte A — segunda extração

**Método.** Ficha cega por versão (documento, página, seção, indicador, período,
perímetro; sem valor nem trecho). Leitura da página no arquivo bruto: texto via pypdfium2
e, para gráficos, imagens e tabelas complexas, renderização em PNG; para CSV, zip e JSON,
leitura da linha, do fato ou da tag. Comparação com o valor registrado só depois.

**Amostra: 257 versões.**

1. 184 — todas as versões citadas em linhas `use` da harmonizada v0.1 para as 6 entidades
   de referência (160 `ai_extracted`, 24 `reported`).
2. 52 `ai_extracted` — 3 por entidade de academia (14 entidades) e 1 por companhia B3
   indicada (10); sorteio `seib-data sample --seed 20261116`, excluindo o conjunto 1.
3. 15 `reported` estruturadas — CVM DFP 5, CVM FRE 3, SEC companyfacts 6, ESEF 1; sorteio
   `--seed 77`.
4. 6 insumos extras da v0.2 (S08 da Planet Fitness; G03 da Smart Fit, FRE 2025 v18).

**Resultado de valor.** Os 257 valores registrados conferem com a leitura do auditor em
número, unidade, escala, moeda, período e página. Houve um único erro de leitura, do
próprio auditor (bloco de 2025 atribuído a 2024 na p.60 do 10-K da Xponential), corrigido
antes do fechamento; o valor registrado (2.446) está certo.

**Resultado de atribuição.** 255 `confirmed`, 2 `rejected` — as duas rejeições são por
indicador errado, não por número errado. Eventos gravados com `seib-data verify`, método
`second_extraction`, verificador `independent-auditor/claude-opus-5-5`, tipo `agent`.

| Recorte | n | confirmados | % |
|---|---|---|---|
| ai_extracted | 209 | 207 | 99,0 |
| reported (estruturado) | 48 | 48 | 100 |
| tabela | 75 | 74 | 98,7 |
| texto | 68 | 68 | 100 |
| gráfico | 9 | 9 | 100 |
| imagem / tabela-imagem | 4 | 4 | 100 |
| estruturado | 48 | 48 | 100 |
| conjunto 2 misto (tabela/texto/gráfico) | 53 | 52 | 98,1 |
| numérico | 198 | 197 | 99,5 |
| booleano / categórico / texto | 59 | 58 | 98,3 |

Por entidade: 100% em todas, exceto the-gym-group (54/55) e xponential-fitness (4/5).
Tamanhos: smartfit 55, basic-fit 35, sats 36, planet-fitness 24, viva 9; demais entre 1 e 3.

**Rejeitados, com o valor lido pelo auditor.**

1. `f6efaa38-ac56-5402-96e2-bba0a62af4f2` (the-gym-group, S15, 2025, `partial:customers`):
   lido 0,04 fatalidades de **clientes** por milhão de visitas (SASB p.1); o registrado
   confere, mas S15 mede fatalidades relacionadas ao trabalho. O valor correto de S15 é 0
   fatalidades de empregados (GRI index p.12), já registrado em `ba048c1b`.
2. `69de6231-0c01-5370-98c8-62441e9e108e` (xponential-fitness, G20, 2024): lido no Item 9A
   que os controles não eram efetivos em 31/12/2024, por fraquezas materiais; o trecho
   confere, mas G20 mede republicações contábeis, e fraqueza de controles internos não é
   republicação.

Inconclusivos: nenhum.

**Ressalvas registradas em `confirmed`.**

- The Gym Group, AR2025 p.17 (S08 2024/2025: 34,2% e 38,5%): a camada de texto do PDF
  contém valores ocultos diferentes (31,4 / 30,9 / 12,5); só a renderização mostra o valor
  publicado. Extração por texto erraria aqui.
- SATS S08 = 70% em 2024 e 2025: a linha "women among leaders" é idêntica a "women,
  total" em todos os países — provável erro da fonte. O valor sofre o teto de 50 e empata
  em 1º lugar.
- Japão (Curves e FFJ), S06: o número publicado é razão salarial mulheres/homens (73,3 e
  82,9), não o gap. A harmonizada já os exclui.
- Viva S01 "over 1,700" gravado como 1700 (limite inferior). Bluefit G17 registra só o
  ativo consolidado (1.566). The Gym Group G05 omite Murphy 0/8.

**Avaliação.** Os `ai_extracted` são fiéis ao documento: 209 de 209 valores conferem na
amostra (intervalo de 95% aproximado: ≥98,6% de fidelidade numérica). Isso basta para um
ranking **preliminar**. O risco não está na transcrição; está em: atribuição de indicador
(2 casos); definições heterogêneas entre pares (S08, G01); atribuição de exercício (B-1 e
C-2).

## Parte B — contrato e pipeline

| # | Sev. | Achado | Local | Correção sugerida | Responsável |
|---|---|---|---|---|---|
| B-1 | **Crítico** | Ano errado na composição de conselho da B3. A regra "ano de referência do FRE − 1" vale para empregados (seção 10), mas é aplicada também à composição de administradores (seção 7), que retrata a data da versão. O FRE 2026 v8, entregue em 22/09/2026 (posterior à AGO de abril de 2026), vira "exercício 2025". Pelo FRE 2026 v8 a Smart Fit tem 4 independentes em 9; o RS 2025 (p.66) mostra 3 em 9 em 31/12/2025; a própria harmonizada v0.2 recusa esse FRE para G01. Recalculando com 33,3%, o G01 da B3 cairia de 50,0 para ≈21,7 e a posição em "Governança — parcial" 2025 iria de 36 para ≈42 de 47. O erro afeta as 48 companhias | `src/seib/scoring/b3_rules.py:124-131`; `config/scoring/b3_fre_rules_v0.1.yaml` | Para G01/G03/G07 do FRE, usar o ano da data-base com H6.3b, ou excluir versões entregues mais de 6 meses após o exercício | `data-engineer`, com decisão do `architect` |
| B-2 | Importante | Derivações do scoring gravadas em Silver. A chave da derivação não inclui a derivação nem o denominador; rodar a v0.1 e depois a v0.2 cria versões `recalculation` que se alternam como vigentes (27 versões para 25 observações às 01:06Z). Silver passa a depender da configuração do scoring, o que contraria "Gold recriável de Silver + config" | `src/seib/scoring/derive.py:62-71, 126-141` | Manter derivações harmonizadas em Gold, ou incluir a versão da tabela na chave | `data-engineer` |
| B-3 | Importante | Conflito no mesmo documento grava a versão divergente com `supersedes` = a primeira, que passa a constar como substituída. A documentação diz que o conflito "se resolve com verificação", mas `values.py:132-209` exclui `in_conflict` sempre; nenhuma verificação reabilita a versão | `ingest.py:261-285` | Conflito sem `supersedes` e regra explícita de resolução | `data-engineer` |
| B-4 | Importante | Reapresentação vinda de documento mais antigo vai para a quarentena, não para Silver (4 linhas hoje). O histórico de reapresentação fica fora de Silver, contrariando a regra 4 do `CLAUDE.md` | `ingest.py:266-272` | — | `data-engineer` |
| B-5 | Importante | Contrato v1 desatualizado: diz "FactSet bloqueado" e "não há dado restrito no piloto", mas Silver tem 1.598 versões `restricted` vindas do lote FactSet. Os documentos do lote entram com `source_id` da companhia ou do regulador, herdando a licença dessas fontes; o canal real fica só em `origin_url user-provided:`. O ADR-0005 exige "manifesto de origem e restrições" em `data/restricted/`: não há nenhum. Nenhum conteúdo de terceiro (transcrições, notícias) entrou em Silver (0 versões) | `01_DATA_CONTRACT_V1.md` §6.9 e §9 | — | `architect` e `research` |
| B-6 | Importante | Muitas fontes novas têm `storage_permission: unknown` e os documentos estão armazenados (sats-ir, viva, leejam, basic-fit-investors, selfit-site, bodytech-site e todas as B3). Depende de ratificação pendente do usuário. The Gym Group: os termos proíbem reprodução e restringem a uso pessoal não comercial | `registry/sources/` novos | — | `research`, com decisão do usuário |
| B-7 | Menor | Teste de guarda fraco: só verifica nomes de arquivo com "scor" fora de `src/seib/scoring`; não impede importação cruzada nem que o scoring grave em Silver | `tests/test_agents_and_repo.py` | — | `testing-qa` |
| B-8 | Menor | Verificação não idempotente (`verification_id` inclui `verified_at`; cada `verify` gera um commit e uma parte Parquet: 257 partes). `seib-data validate`, anunciado como simulação, grava arquivos em `data/quarantine` e `data/reports` | pipeline | — | `data-engineer` |

**Verificado sem problema.** UUID v5 determinístico e reingestão idempotente (simulação
gerou 0 linhas novas); somente acréscimo, com recusa de chave repetida; evidência
localizada em toda versão não calculada da amostra; separação de naturezas na chave;
`restriction_level` (0 documentos em `restricted/` sem nível `restricted`; 0 versões com
documento restrito e nível menor); Coverage Matrix (`confirmed` exige vigente, não
rejeitada, reported/ai_extracted e evidência localizada — ressalva: qualquer perímetro
conta, inclusive `partial:`); dado ausente rejeitado como `valor_ausente` (19 linhas),
nunca zero, sem `fill_null(0)` em caminho de valor (a exceção de `b3_rules.py:167` só
calcula a proporção de "Sem resposta" para um flag); git: só `data/README.md` rastreado,
`exports/`, `data/**` e `**/restricted/**` ignorados.

## Parte C — scoring e exportações

**Conferência à mão.**

- S08 2025, `fitness_core`, com teto de 50: Viva 20; Basic-Fit 38; TGG 38,5; Smart Fit
  43,54 (516/1185); PF 51→50; SATS 70→50. Postos médios 1, 2, 3, 4, 5,5, 5,5 (n = 6);
  notas 0, 20, 40, 60, 90, 90. Confere com `indicator_scores.csv`; Smart Fit na posição 3.
- G07 2025, `fitness_core`: Smart Fit, Basic-Fit, TGG e SATS, todos `separated`, nota
  100; PF e Viva ausentes, sem nota (correto).
- B3, "Governança (conselho) — parcial", 2025: Smart Fit = (G01 50,0 + G03 21,28)/2 =
  35,6, posição 36 de 47. Recalculados os 47 G01 e os 48 G03 por posto médio: 0 divergências.

| # | Sev. | Achado | Responsável |
|---|---|---|---|
| C-1 | **Crítico** | O pilar G da `fitness_core` só passa no limiar graças ao G07 empatado. Em 2025, Smart Fit, Basic-Fit e TGG atingem cobertura de 60% só porque o pilar inclui G07, em que os 4 com nota empatam em 100. Sem G07 a cobertura seria 40% (2/5) e o pilar ficaria "insuficiente". A configuração tem `drop_if_all_tied: true` e a metodologia (H1.4) manda retirar indicador sem discriminação; a isenção de mapa fixo existe só no código e na nota 04 §3. G07 também infla o nível: a Smart Fit tem 33,3 = (0 + 0 + 100)/3. O único ranking de pilar da `fitness_core` não se sustenta pelas regras declaradas (`engine.py`; `normalization.py:117-134`) | `architect` (decisão) e `esg-specialist` |
| C-2 | Importante | Mesma entidade e ano com valores diferentes por grupo. Smart Fit 2025, G01: 33,3% na `fitness_core` (RS) e 44,4% na B3 (FRE 2026). G03: 12,5% na `fitness_core` usa o FRE 2025 v18, de 25/05/2026, posterior à troca de fevereiro de 2026, que a mesma tabela recusou para G01; na B3 é 11,1% | `esg-specialist` e `data-engineer` |
| C-3 | Importante | `pilot_v0.1.yaml` foi alterado (agora aponta para a v0.2) mantendo `version: "0.1.0"`: dois sha256 sob o mesmo rótulo, contrariando o cabeçalho do próprio arquivo. O conjunto de exports mudou durante a auditoria | `architect` |
| C-4 | Importante | Afirmações dos exports sem sustentação: `outputs_status.csv` diz que Environmental e Social foram "computed", mas nenhum pilar E ou S tem nota; `esg_performance.csv` põe o pilar parcial da B3 em `G_state`/`G_score`, sem rótulo de parcial; o RESUMO lista "G07 (4 pares)" sem dizer que todos empatam | `data-engineer` |
| C-5 | Menor | Derivados `calculated` saem `unverified` mesmo com insumos `confirmed`. Os 257 eventos só aparecerão no próximo `seib-score`; as 2 rejeições vão excluir esses insumos, ambos em linhas de catálogo não pontuadas | `data-engineer` |

**Regras invioláveis.** Ausente ≠ zero: OK. Mínimo de pares: OK para quantitativos; para
mapas fixos, ver C-1. Pilar insuficiente sem número: OK. Sem consolidação ESG: 0 notas
ESG. DDQ separado: `ddq_multiplies_performance` presente. Rótulo preliminar: presente em
todas as tabelas. Cenário exploratório: só em `scenarios/`. FMS/IMS: `not_assessed`.

## Escritas do auditor

- 257 eventos de verificação em Silver via `seib-data verify` (255 `confirmed`, 2
  `rejected`), em 257 commits.
- Escrita involuntária: `seib-data validate`, anunciado como dry-run, gravou
  `data/quarantine/ingest_20261117T011805958815Z-ingest-63cc31.jsonl` e
  `data/reports/ingest_20261117T011805958815Z-ingest-63cc31.json`.
- Nenhuma ficha, código, configuração ou documento alterado.

## Testes

- `uv run pytest -q -rxX`: 236 passed, 1 xfailed
  (`test_every_declared_related_indicator_has_a_coverage_link`, pendência declarada). As 3
  falhas citadas na delegação não se reproduziram no momento da auditoria (hipótese não
  verificada do auditor: registry corrigido em paralelo).
- `uv run seib-registry validate`: OK (120 fontes, 27 repositórios, 120 indicadores, 38
  métricas, 62 entidades).
- `uv run seib-data validate`: 0 linhas novas (idempotente), 59 rejeitadas, invariantes de
  Silver OK.

## Limitações declaradas

- Mesma família de modelos dos coletores: erros podem ser correlacionados.
- Leitura por ferramentas (texto pypdfium2 e PNG renderizado). A ficha "cega" mostrava
  `basis` e o nome da seção, o que dá pistas. A camada de texto de PDF pode divergir do
  exibido (caso TGG).
- **Não auditado:** 91 dos 97 insumos novos da v0.2; notas de cobertura e
  `not_available`; cálculos de `config/calculations.yaml` e E02 2025 à mão; DDQ, painel de
  risco, `controversy_counts` e `_controversies`; licenças nas URLs (nenhuma URL externa
  aberta); qualidade de conteúdo dos testes.
- Árvore não congelada: outros agentes escreveram em config e Silver durante a auditoria.

## Questões abertas do auditor

1. Regra de exercício para composição de conselho vinda do FRE (B-1).
2. Mapa fixo totalmente empatado conta para cobertura e nota? (C-1)
3. Política para dados do lote FactSet: `source_id`, manifesto e atualização do contrato (B-5).
4. Ratificação do armazenamento de fontes com permissão `unknown` (B-6).
5. Derivações do scoring em Silver ou em Gold (B-2).
