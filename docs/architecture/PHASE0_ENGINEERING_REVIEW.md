# Revisão de engenharia da Fase 0/1

Revisão somente leitura do `data-engineer` (modelo `opus`) em 2026-11-16, consolidada
pelo Architect. Os achados sobre a arquitetura **não foram aplicados**: ela continua
uma proposta, e estes pontos são pré-requisito da Fase 3. Os achados sobre o código do
registry têm o estado indicado.

## Contrato de observação Silver (`ARCHITECTURE.md` §4)

| Sev. | Achado |
|---|---|
| Crítico | Verificação como colunas da própria linha (`verification_status`, `verified_by`, `verified_at`) contradiz o "somente acréscimo". A verificação deve ser um evento em tabela própria, com `nature` imutável. |
| Crítico | Não há `observation_id` nem chave natural definida; `supersedes` não diz como obter a versão vigente nem garante sucessor único. "Como conhecido em D" mistura dois eixos: reapresentação pela empresa (tempo da fonte) e correção de erro de extração (tempo do sistema). |
| Importante | `locator` é campo único; a estratégia documental exige localizador estruturado e um valor calculado tem N evidências — pede tabela de evidências 1:N. |
| Importante | Faltam dimensões e linhagem: `derived_from`/método, escala e moeda funcional × de apresentação, tipo de período (trimestre/ano/LTM), perímetro de consolidação/segmento/país, norma contábil e base IFRS 16, versão da definição do KPI. |
| Importante | Valor ausente sem campo de motivo; tipo de `value` indefinido (indicadores de governança são texto, categoria ou booleano). |
| Importante | `restriction_level` sem mapeamento a partir das permissões do registry nem regra de propagação. |
| Menor | `verification_status` da observação tem o mesmo nome e outro significado do enum do registry. |

## Armazenamento

| Sev. | Achado |
|---|---|
| Importante | Retenção de dados restritos implica expurgo; o particionamento proposto mistura restrito e aberto nos mesmos arquivos. Segregar fisicamente por restrição/fonte e formalizar a exceção ao "nada é apagado". |
| Importante | `data/seib.duckdb` deve ser declarado descartável (visões sobre Parquet), nunca fonte de verdade: um único processo escritor, com bloqueio exclusivo no Windows. |
| Menor | Somente-acréscimo gera muitos arquivos pequenos (precisa de compactação documentada); caminho com espaço e partições longas merecem teste no Windows. |
| — | Sequência 3a → 3b → 4 considerada adequada; o gatilho para introduzir PostgreSQL deve ser um critério objetivo. DuckDB espacial como alternativa ao PostGIS não foi avaliado. |

## Compatibilidade com os documentos financeiro e documental

| Sev. | Achado |
|---|---|
| Importante | Identidade do documento divergente: `ARCHITECTURE.md`/`STORAGE_STRATEGY.md` usam o hash como `document_id`; `DOCUMENT_STRATEGY.md` usa id estável com hash em campo separado. Manifesto e `document_record` são duas definições sobrepostas. |
| Importante | `DOCUMENT_STRATEGY.md` trata valor verificado como mudança de natureza; origem do dado e estado de verificação devem ser separados. |
| Importante | Sem lugar no modelo para conflitos entre evidências, motivo de revisão, e versão/metodologia de ratings. Nomes de eventos divergem (`collected_at`, `ingested_at`, `exported_at`). |

## Código do registry

| Sev. | Achado | Estado |
|---|---|---|
| Importante | Chaves YAML duplicadas eram aceitas em silêncio (vale o último valor) | Corrigido |
| Importante | Nenhuma validação cruzava permissão de armazenamento com `integration_status` | Corrigido |
| Menor | `evidence.accessed` posterior a `last_verified` aceito; `related_indicators` duplicados aceitos | Corrigido |
| Menor | `coverage --gaps` ignorava os demais filtros em silêncio | Corrigido |
| Menor | Exportação omite `evidence`, `limitations` e `notes` | Aberto |
| Menor | Diretório padrão do registry só funciona em checkout/instalação editável (`SEIB_REGISTRY_DIR` contorna) | Aberto, documentado |

## ADRs necessários antes da Fase 3

1. **Contrato de observação Silver** — chave, dois eixos temporais, versão, natureza
   imutável + tabela de verificação, tabela de evidências, tipos de valor, motivo de
   ausência, dimensões. *Crítico.*
2. **Identidade de documento e evidência** — unificar manifesto e `document_record`.
3. **Modelo de restrição** — enum, mapeamento, propagação, segregação física, expurgo.
4. **Aceite do ADR-0004** com D-03 resolvida e justificativa das novas dependências.
5. **Aceite do ADR-0006**, ligando hierarquia de entidades ao perímetro de consolidação.
6. **Contrato de pipeline e manifesto de execução** (consequência do ADR-0008).
