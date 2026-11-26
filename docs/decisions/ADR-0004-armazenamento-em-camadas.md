# ADR-0004 — Armazenamento em camadas: Parquet, DuckDB, PostgreSQL/PostGIS

- **Estado:** Proposto (aguarda aprovação do usuário antes da Fase 3) · **Data:** 2026-11-16

## Contexto

O pedido define para a Fase 3: PostgreSQL, PostGIS, DuckDB, Parquet, Python, Polars,
Pandera, Pydantic, com camadas Bronze/Silver/Gold e preservação de bruto, histórico,
temporalidade e proveniência. O ambiente é uma máquina Windows de um analista.

## Decisão proposta

- **Landing/raw** imutável, endereçado por SHA-256, com manifesto por arquivo.
- **Bronze/Silver/Gold em Parquet**, consultados com **DuckDB**; transformações em
  **Polars**; validação de dataframes com **Pandera**; contratos em **Pydantic**.
- **PostgreSQL** para dados de referência com integridade relacional; **PostGIS** para
  unidades e junções espaciais.
- **Introdução por etapas** (3a: Parquet+DuckDB; 3b: PostgreSQL; 4: PostGIS).
- Silver é bitemporal e somente-acréscimo; contrato mínimo em `ARCHITECTURE.md` §4.
- `data/` nunca é versionado.

Detalhes em [`../architecture/STORAGE_STRATEGY.md`](../architecture/STORAGE_STRATEGY.md).

## Alternativas consideradas

- PostgreSQL/PostGIS desde o início da Fase 3 — fiel à lista original; custo
  operacional antes de haver dado. **É a alternativa que o usuário pode preferir.**
- Somente DuckDB (inclusive espacial) — menos peças; abre mão de integridade
  relacional e de um SIG maduro. Não avaliado em profundidade.
- Somente PostgreSQL — dispensa Parquet; pior para análise colunar e para portabilidade.

## Pendências

- D-03: sequência de introdução do PostgreSQL/PostGIS e forma de instalação (nativa ou
  contêiner).
- D-05: se manifestos de ingestão de dados **públicos** devem ser versionados.
- Revisão do `data-engineer` e do `independent-auditor` antes da aceitação.
