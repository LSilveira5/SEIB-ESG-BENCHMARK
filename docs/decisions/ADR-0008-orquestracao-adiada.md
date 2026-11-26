# ADR-0008 — Orquestração (Dagster/dbt/dlt) adiada

- **Estado:** Proposto · **Data:** 2026-11-16

## Contexto

Dagster, dbt-core e dlt estão na lista de investigação. Na Fase 1 não há pipeline; na
Fase 3a haverá poucos, executados sob demanda por um analista.

## Decisão proposta

Não adotar orquestrador, dbt nem dlt até que exista um conjunto de pipelines cuja
coordenação manual seja um problema demonstrado. Na Fase 3a os pipelines são funções
Python idempotentes acionadas por CLI, com manifesto de execução. As três ferramentas
permanecem catalogadas no Repository Registry para reavaliação ao fim da Fase 3a.

## Critérios para reavaliar

- Mais de ~10 pipelines com dependências entre si, ou necessidade de agendamento.
- Transformações SQL em volume que justifique dbt (com adaptador DuckDB/PostgreSQL).
- Várias fontes com API/paginação/carga incremental que justifiquem dlt.

## Alternativas consideradas

- Adotar Dagster desde a Fase 3 — rejeitada por ora: custo de aprendizado e de
  dependências sem benefício no volume atual.
- Scripts soltos — rejeitada: sem idempotência nem registro de execução.

## Consequências

O contrato dos pipelines (entrada, saída, manifesto) deve ser desenhado para que a
migração a um orquestrador seja mecânica.
