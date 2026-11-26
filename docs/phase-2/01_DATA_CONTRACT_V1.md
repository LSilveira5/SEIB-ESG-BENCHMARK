# Contrato de dados v1 (piloto)

- **Estado:** rascunho do `architect` em 2026-11-16, para revisão do `data-engineer`
  **antes** da implementação e auditoria independente ao fim do ciclo.
- **Base:** [`../phase-1.5/04_DATA_CONTRACT_PROPOSAL.md`](../phase-1.5/04_DATA_CONTRACT_PROPOSAL.md),
  cujo desenho é mantido. Este documento fixa a forma física do piloto e os pontos que a
  proposta deixava abertos. Onde os dois divergirem, vale este.
- **Autorização:** instrução do usuário de 2026-11-16 ("Aceleração do desenvolvimento"),
  que pede contrato revisado, coleta real e primeiro ranking, com Python, Polars,
  Parquet, DuckDB, Pandera e Pydantic. PostgreSQL/PostGIS ficam adiados.

## 1. Três estruturas que não se confundem

| Estrutura | O que é | Onde vive |
|---|---|---|
| **Indicator Registry** | Cadastro mestre dos 120 indicadores (E01–E40, S01–S40, G01–G40), mais métricas financeiras e de contexto (`FIN-*`, `CTX-*`) | `registry/indicators/` (versionado) |
| **Indicator Coverage Matrix** | Disponibilidade de cada indicador por empresa, período, fonte e granularidade | `data/gold/coverage_matrix.parquet`, derivada das observações e das notas de cobertura |
| **Metric Observations** | Valores efetivamente coletados, com proveniência e evidência | `data/silver/` (Parquet, somente acréscimo) |

Cobertura nunca é atributo global do indicador.

## 2. Camadas e fluxo

```
documento público ─► data/raw/<source_id>/<sha[:2]>/<sha256>.<ext>   (imutável)
                     data/manifests/documents.jsonl                  (acréscimo)
coleta           ─► data/staging/<entity_id>/observations.jsonl      (acréscimo)
                     data/staging/<entity_id>/coverage_notes.jsonl   (acréscimo)
ingestão+validação ► data/silver/observation.parquet
                     data/silver/observation_version.parquet
                     data/silver/evidence.parquet
                     data/silver/verification_event.parquet
                     data/silver/normalized_value.parquet
                     data/silver/transformation.parquet (+ transformation_input)
cálculo          ─► novas observações de natureza `calculated` (mesmas tabelas)
gold             ─► coverage_matrix, indicator_values, scores, rankings (recriáveis)
```

Ingestão, normalização, validação e scoring são módulos separados. Gold é sempre
recriável a partir de Silver + código + configuração versionada.

## 3. Identidade: `observation`

Chave natural (todos os campos): `entity_id`, `perimeter`, `indicator_id`,
`indicator_version`, `period_type`, `period_start`, `period_end`, `basis`, `nature`,
`source_id`.

- `observation_id` = UUID v5 determinístico da chave natural (namespace fixo no código).
  Reprocessar é idempotente.
- `nature` ∈ `reported` · `calculated` · `estimated` · `ai_extracted`, **imutável**.
  Valor lido de PDF/HTML por agente de IA é `ai_extracted`, mesmo que conferido depois.
  Importação determinística de dado estruturado (CSV da CVM, XBRL da SEC) é `reported`.
- `entity_id` vem de `registry/entities/`; nunca é o ticker.
- `perimeter`: vocabulário controlado inicial — `group` (consolidado),
  `country:<ISO2>`, `owned_ops`, `franchise_ops`, `segment:<nome>`, `partial:<descrição>`.
  Se o documento não declara o perímetro, usa-se `unstated` e isso vira alerta de
  comparabilidade.
- `basis`: texto curto controlado por indicador (`post_ifrs16`, `pre_ifrs16`,
  `location_based`, `market_based`, `adjusted`, `as_reported`, `na`).

## 4. Conteúdo: `observation_version` (imutável, somente acréscimo)

`version_id`, `observation_id`, `version_seq`, `value_type`
(`numeric`/`boolean`/`categorical`/`text`), `value_raw` (texto exatamente como
publicado), `value_num`, `value_bool`, `value_text`, `unit_reported`, `scale_reported`,
`currency_reported`, `published_at`, `collected_at`, `recorded_at`, `document_id`,
`extraction_method` (`manual_entry` · `structured_import` · `rule_based_parser` ·
`ocr` · `ai_extraction`), `extractor` (agente/ferramenta e versão), `transformation_id`
(para `calculated`/`estimated`), `version_reason` (`original` · `restatement` ·
`extraction_correction` · `source_correction`), `supersedes_version_id`,
`restriction_level`, `notes`.

- Versão vigente = a que não é referenciada por nenhum `supersedes_version_id`.
- Reingerir a mesma linha (mesmo conteúdo) não cria versão nova. Conteúdo diferente
  para a mesma observação **exige** `version_reason` explícito; sem ele, a ingestão
  falha e nada é gravado.
- Dado ausente **não gera observação**: gera nota de cobertura (§7). Nunca zero.

## 5. Evidência, documento, verificação, transformação

- **`evidence`** (≥1 por versão não calculada): `evidence_id`, `version_id`,
  `document_id`, `page`, `section`, `table_ref`, `text_excerpt` (curto), `role`.
  Para dado estruturado, `page` é nulo e `table_ref` traz arquivo/linha/tag.
- **`document`** (manifesto): `document_id` (= sha256 do arquivo), `source_id`,
  `origin_url`, `title`, `doc_type`, `issuer_entity_id`, `reference_period`, `language`,
  `published_at`, `collected_at`, `collected_by`, `local_path`, `bytes`,
  `restriction_level`. Simplificação do piloto: o identificador é o próprio hash.
- **`verification_event`** (acréscimo, independente da versão): `verification_id`,
  `version_id`, `outcome` (`confirmed` · `rejected` · `corrected` · `inconclusive`),
  `method` (`human_vs_document` · `cross_source` · `automated_rule` ·
  `second_extraction`), `verifier`, `verifier_type` (`human`/`agent`), `verified_at`,
  `resulting_version_id`, `notes`. O estado de verificação é uma visão: último evento
  por versão; sem evento = `unverified`. Verificar não muda a natureza.
- **`transformation`** + **`transformation_input`**: `transformation_id`, `kind`
  (`unit_conversion` · `currency_conversion` · `scale` · `calculation` · `estimation`),
  `method`, `parameters` (JSON), `code_version`, `transform_version`, `run_at`; insumos
  exatos por `input_version_id`.
- **`normalized_value`**: `version_id`, `transformation_id`, `value_normalized`,
  `unit_normalized`, `currency_normalized`, `recorded_at`. Mudar o método de
  normalização não cria versão da observação.

No piloto **não há conversão cambial**: valores monetários ficam na moeda de
apresentação; a normalização trata apenas escala e unidade. Comparações entre empresas
usam razões adimensionais ou intensidades físicas.

## 6. Regras de integridade (falham a ingestão)

1. `entity_id`, `indicator_id` e `source_id` existem nos registries.
2. `document_id` existe no manifesto e o arquivo em `data/raw/` confere com o hash.
3. `period_start ≤ period_end`; `published_at ≤ collected_at ≤ recorded_at` quando
   presentes; nada no futuro.
4. `value_type = numeric` exige `value_num` e `unit_reported`; valor monetário exige
   `currency_reported`.
5. Versão de natureza `reported`/`ai_extracted` exige ao menos uma evidência com
   localização (página, ou tabela/tag para dado estruturado).
6. Natureza `calculated`/`estimated` exige `transformation_id` com insumos.
7. `nature = reported` é incompatível com `extraction_method = ai_extraction`, e
   vice-versa `ai_extracted` exige `ai_extraction`.
8. Nenhuma linha de Silver é atualizada ou apagada; escrita é por acréscimo, e a
   gravação é atômica (arquivo temporário + renomeação).
9. Fonte com `storage_permission: prohibited` não entra. FactSet e LSEG permanecem
   bloqueados.

## 7. Notas de cobertura e Coverage Matrix

`coverage_notes.jsonl` registra o que foi **procurado**: `entity_id`, `indicator_id`,
`period_end` (ou intervalo), `source_id`, `document_id`, `status` (`potential` ·
`indirect` · `not_available` · `under_investigation`), `granularity_available`,
`evidence_location`, `rationale`, `gap`, `collected_at`, `collector`.

A matriz (uma linha por indicador × empresa × exercício) é derivada assim:

| Status | Regra |
|---|---|
| `confirmed` | Existe observação vigente, não rejeitada, com evidência localizada, para aquela empresa, indicador, período e granularidade. **Só assim.** |
| `indirect` | Existe insumo que permite cálculo/estimativa (observação `calculated`, ou nota `indirect`) |
| `potential` | Nota: a fonte publica esse tipo de dado, mas não foi visto para o escopo |
| `not_available` | Nota com evidência de que o documento foi lido e não traz o dado |
| `under_investigation` | Padrão: nada foi verificado |

Colunas adicionais: fonte, documento, evidência, granularidade disponível, classe de
confiabilidade (A–E da metodologia §8, atribuída por regra documentada), método de
extração, restrição de uso, lacuna.

## 8. Forma física

- Parquet escrito com Polars; schemas validados com Pandera na entrada de Silver;
  modelos de linha de staging em Pydantic; consultas e Gold com DuckDB sobre Parquet.
- Um arquivo por tabela enquanto o volume for pequeno; particionamento fica para
  quando houver necessidade medida.
- `data/` segue não versionado. **Risco aberto (D-05/D-06):** as fichas de coleta em
  `data/staging/` são trabalho manual não recriável e hoje não têm backup.

## 9. Fora deste contrato

Conversão cambial, catálogo formal de perímetros, modelo de `conflict` entre fontes,
expurgo de dado restrito (não há dado restrito no piloto), critério de verificação
exigido para Gold definitivo.
