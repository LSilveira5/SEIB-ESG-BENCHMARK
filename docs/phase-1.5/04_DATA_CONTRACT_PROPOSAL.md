# Proposta revisada do contrato de dados

**Estado: proposta para aprovação. Nada foi implementado.** Não há tabelas, migrações
nem código de pipeline no repositório; aprovar este documento autoriza apenas a redação
dos ADRs correspondentes (§9), não a implementação da Fase 3.

Substitui, se aprovada, o contrato mínimo de `docs/architecture/ARCHITECTURE.md` §4.

## 1. Os dois problemas críticos e a solução

| Problema (revisão de engenharia) | Causa | Solução proposta |
|---|---|---|
| Verificação gravada na própria linha da observação | `verification_status`, `verified_by`, `verified_at` eram colunas; verificar exigia alterar a linha, contrariando o "somente acréscimo" | A verificação passa a ser um **evento** em tabela própria, que referencia uma versão. A linha verificada nunca muda. O "estado de verificação" é uma visão derivada dos eventos (§5) |
| Ausência de chave de identidade e de versionamento | Não havia identificador da observação; `supersedes` não definia a versão vigente nem distinguia reapresentação de correção | Separação entre **observação** (identidade estável) e **versão da observação** (conteúdo imutável), com dois eixos de tempo e motivo de versão explícito (§3, §4) |

Princípio geral: **nenhuma linha é atualizada ou apagada**. Tudo o que "muda" é uma
linha nova que referencia a anterior. A única exceção é o expurgo de dado restrito por
obrigação de licença (§8), que é registrado.

## 2. Visão geral

```
document ──┐
           ├─< evidence >── observation_version >── observation
extraction_run ──┘                │      │
                                  │      └─< verification_event
transformation ─< transformation_input   (histórico independente)
       │
       └──> normalized_value  /  observation_version (natureza calculated/estimated)
```

| Entidade | Papel | Mutabilidade |
|---|---|---|
| `observation` | Identidade estável de um fato | Criada uma vez |
| `observation_version` | Conteúdo: valor **como reportado**, tempos, origem | Imutável; somente acréscimo |
| `normalized_value` | Valor normalizado derivado de uma versão | Imutável; recriável |
| `evidence` | Localização do valor no documento (1:N por versão) | Imutável |
| `document` | Documento original, endereçado por hash | Imutável |
| `extraction_run` | Como o valor foi obtido | Imutável |
| `verification_event` | Histórico de verificações | Somente acréscimo |
| `transformation` + `transformation_input` | Proveniência de normalizações e cálculos | Imutável |
| `conflict` | Divergência detectada entre versões ou fontes | Somente acréscimo |

## 3. Identidade: `observation`

Uma observação é **um fato sobre uma entidade, segundo uma fonte, numa natureza**.

| Campo | Conteúdo |
|---|---|
| `observation_id` | Identificador opaco e estável |
| `entity_id` | Entidade (ADR-0006), nunca ticker |
| `perimeter_id` | Perímetro: consolidado, segmento, país, unidade; inclusão de franquias |
| `indicator_id` + `indicator_version` | Indicador do Data Dictionary e a versão da sua definição |
| `period_type` | `instant`, `quarter`, `fiscal_year`, `ltm`, … |
| `period_start`, `period_end` | Período de referência |
| `basis` | Base de mensuração (p. ex. pós-IFRS 16, Escopo 2 por localização) |
| `nature` | `reported` · `calculated` · `estimated` · `ai_extracted` — **imutável** |
| `source_id` | Fonte no Source Registry |

Chave natural: todos os campos acima exceto `observation_id`. Consequências:

- O mesmo fato vindo de duas fontes são **duas observações**; reconciliá-las é tarefa de
  Gold, e a divergência vai para `conflict`.
- Valor reportado e valor estimado do mesmo fato são observações distintas: as
  naturezas nunca se fundem.
- **Recomendação:** `observation_id` derivado deterministicamente da chave natural
  (UUID v5), o que torna o reprocessamento idempotente. Alternativa: identificador
  aleatório com índice único sobre a chave natural — mais simples, mas a idempotência
  passa a depender de consulta prévia.

## 4. Conteúdo e histórico: `observation_version`

| Grupo | Campos |
|---|---|
| Identidade | `version_id`, `observation_id`, `version_seq` |
| Valor como reportado | `value_type` (`numeric`/`boolean`/`categorical`/`text`), `value_raw` (texto exatamente como publicado), `value_num`/`value_bool`/`value_text`, `unit_reported`, `scale_reported` (unidade, mil, milhão), `currency_reported` |
| Ausência | `missing_reason` (`not_disclosed`, `not_applicable`, `illegible`, `restricted`, …) quando não há valor — nunca zero, nunca imputado |
| Tempo da fonte | `published_at` — quando a fonte tornou o valor público |
| Tempo da coleta | `collected_at` — quando o documento foi obtido |
| Tempo do sistema | `recorded_at` — quando esta linha foi gravada |
| Origem | `document_id`, `extraction_run_id`, `transformation_id` (se calculado/estimado) |
| Versão | `version_reason`, `supersedes_version_id` (único: uma versão tem no máximo um sucessor) |
| Restrição | `restriction_level` (§8) |

`version_reason` distingue os dois tipos de mudança que a proposta anterior misturava:

| Motivo | Quem mudou | Eixo afetado |
|---|---|---|
| `original` | — | — |
| `restatement` | A fonte reapresentou o valor | Tempo da fonte (`published_at`) |
| `extraction_correction` | Nós corrigimos um erro de extração | Tempo do sistema (`recorded_at`) |
| `source_correction` | A fonte publicou errata | Tempo da fonte |

**Versão vigente:** a que não é referenciada por nenhum `supersedes_version_id`.

**Consultas "como conhecido em":** dois parâmetros independentes — o que a fonte havia
publicado até a data *D₁* (`published_at ≤ D₁`) e o que a plataforma sabia até *D₂*
(`recorded_at ≤ D₂`). O valor originalmente reportado é sempre recuperável: é a versão
`original` da observação.

## 5. Verificação independente: `verification_event`

| Campo | Conteúdo |
|---|---|
| `verification_id` | Identificador |
| `version_id` | Versão verificada (não a observação: verifica-se um conteúdo específico) |
| `outcome` | `confirmed` · `rejected` · `corrected` · `inconclusive` |
| `method` | `human_vs_document` · `cross_source` · `automated_rule` · `second_extraction` |
| `verifier`, `verifier_type` | Responsável; `human` ou `agent` |
| `verified_at` | Data e hora |
| `evidence_checked` | Evidências conferidas |
| `resulting_version_id` | Quando `corrected`: a nova versão criada |
| `notes` | Observações |

Regras:

- Eventos se acumulam; nenhum é alterado. O estado de uma versão é uma **visão**: o
  evento mais recente por versão.
- Verificar **não muda a natureza**. Um valor `ai_extracted` confirmado por pessoa
  continua `ai_extracted`, agora com verificação `confirmed`. Isso corrige também a
  ambiguidade de `DOCUMENT_STRATEGY.md`, que tratava a verificação como mudança de
  natureza.
- Verificação por agente e por pessoa são distinguíveis; o critério de entrada em Gold
  pode exigir uma, outra ou ambas (decisão metodológica da Fase 3).
- Uma verificação `rejected` sem correção deixa a versão vigente marcada como rejeitada
  — ela não some.

## 6. Evidência, documento e método de extração

**`evidence`** (uma versão pode ter várias; um valor calculado herda as dos insumos):
`evidence_id`, `version_id`, `document_id`, `page`, `section`, `table_ref`,
`row_ref`/`col_ref`, `bbox`, `text_excerpt`, `role` (`primary`/`supporting`).

**`document`**: `document_id` (identificador interno estável), `sha256` (único),
`source_id`, `origin` (URL ou mecanismo de exportação), `collected_at`, `collected_by`,
`issuer_entity_id`, `doc_type`, `reference_period`, `language`, `page_count`,
`supersedes_document_id`, `restriction_level`, `retention_until`.

Isso resolve a divergência entre `ARCHITECTURE.md` (hash como identificador) e
`DOCUMENT_STRATEGY.md` (identificador estável + hash): adota-se o segundo, e o
"manifesto" de `STORAGE_STRATEGY.md` passa a ser a forma serializada de `document`.

**`extraction_run`**: `extraction_run_id`, `method` (`manual_entry` ·
`structured_import` · `rule_based_parser` · `ocr` · `ai_extraction`), `tool`,
`tool_version`, `model_id` (se IA), `parameters_hash`, `operator`, `code_version`
(commit), `started_at`.

A natureza `ai_extracted` decorre de `method = ai_extraction`; as demais formas de
leitura de um valor publicado geram `reported`.

## 7. Normalização e proveniência das transformações

O valor reportado e o normalizado ficam em lugares diferentes, de propósito.

**`normalized_value`**: `version_id`, `transformation_id`, `value_normalized`,
`unit_normalized`, `currency_normalized`, `recorded_at`.

**`transformation`**: `transformation_id`, `kind` (`unit_conversion` ·
`currency_conversion` · `scale` · `aggregation` · `calculation` · `estimation`),
`method` (descrição e referência), `parameters` (p. ex. taxa de câmbio, sua fonte e
data), `code_version`, `run_at`, `run_by`.

**`transformation_input`**: `transformation_id`, `input_version_id` — os insumos exatos.

- Mudar o método de normalização **não cria versão nova** da observação: gera outro
  `normalized_value` com outro `transformation_id`. O reportado permanece intocado.
- Observações `calculated` e `estimated` são observações comuns cuja versão aponta para
  uma `transformation`; seus insumos são rastreáveis até versões e documentos.
- Alternativa considerada: colunas `value_normalized` na própria versão. Rejeitada
  porque uma mudança de método obrigaria a criar versões de um fato que não mudou.

## 8. Restrição de uso

- `restriction_level` ∈ {`open`, `conditions`, `internal`, `restricted`}, derivado das
  permissões do Source Registry e do manifesto do documento; vale o mais restritivo.
- Derivados herdam o nível mais restritivo dos insumos (via `transformation_input`).
- **Segregação física:** dados `restricted` ficam em raiz própria, nunca nos mesmos
  arquivos que dados abertos, para que um expurgo exigido por licença não obrigue a
  reescrever o restante.
- **Expurgo** é a única exceção ao "nada é apagado": remove o conteúdo, mantém um
  registro de que a linha existiu, quando e por que foi expurgada.

## 9. Correspondência com os requisitos pedidos

| Requisito | Onde está |
|---|---|
| Identidade estável da observação | `observation.observation_id` + chave natural (§3) |
| Histórico de versões | `observation_version` com `version_seq`, `version_reason`, `supersedes_version_id` (§4) |
| Valor originalmente reportado | `value_raw`, `unit_reported`, `scale_reported`, `currency_reported`; versão `original` sempre preservada (§4) |
| Valor normalizado | `normalized_value` (§7) |
| Unidade e período | `unit_reported`/`unit_normalized`; `period_type`, `period_start`, `period_end` (§3, §4, §7) |
| Data de publicação e coleta | `published_at`, `collected_at`, e ainda `recorded_at` (§4) |
| Fonte e evidência | `source_id`, `document`, `evidence` (§3, §6) |
| Método de extração | `extraction_run` (§6) |
| Histórico de verificações independente | `verification_event` (§5) |
| Responsável e data da verificação | `verifier`, `verifier_type`, `verified_at` (§5) |
| Proveniência das transformações | `transformation`, `transformation_input` (§7) |

## 10. O que esta proposta ainda não resolve

- Tipos físicos, particionamento e formato de arquivo (dependem do ADR-0004 e de D-03).
- Catálogo de `perimeter_id` e de `basis` (depende de D-04 e do Data Dictionary).
- Critério de verificação exigido para entrar em Gold (decisão metodológica).
- Modelo de `conflict` em detalhe.
- Volume: uma tabela de eventos por versão é barata no volume previsto (hipótese, não
  medida).

## 11. Plano, se aprovada

Nenhum destes passos é executado sem a sua aprovação.

1. Redigir três ADRs: **contrato de observação** (este documento), **identidade de
   documento e evidência**, **modelo de restrição e expurgo**.
2. Revisão do `data-engineer`, do `document-intelligence` (evidência) e do
   `financial-analyst` (dimensões contábeis); auditoria independente.
3. Atualizar `ARCHITECTURE.md` §4, `STORAGE_STRATEGY.md` e `DOCUMENT_STRATEGY.md` para
   apontarem para os ADRs.
4. Só então, na Fase 3 e com aprovação própria, implementar modelos e testes — sem
   migração, pois não existe dado nem schema anterior a migrar.
