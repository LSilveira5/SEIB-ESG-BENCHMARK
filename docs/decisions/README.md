# Registro de decisões (ADRs)

Um arquivo por decisão. Estados: **Aceito** (ratificado pelo usuário), **Aceito
provisoriamente** (em vigor, aguarda ratificação — D-09), **Proposto** (aguarda aprovação
do usuário), **Substituído**. Um ADR aceito só muda por novo ADR aprovado pelo usuário.

Os ADRs "Aceito provisoriamente" abaixo foram implementados na primeira execução porque eram
pré-requisito da Fase 0/1 ou restrição explícita do pedido; todos estão sujeitos a
ratificação do usuário.

| ADR | Título | Estado |
|---|---|---|
| [0001](ADR-0001-repositorio-independente-local-first.md) | Repositório independente e local-first | Aceito provisoriamente |
| [0002](ADR-0002-python-uv.md) | Python 3.12 e uv | Aceito provisoriamente |
| [0003](ADR-0003-registry-yaml-pydantic.md) | Registry em YAML versionado validado por Pydantic | Aceito provisoriamente |
| [0004](ADR-0004-armazenamento-em-camadas.md) | Armazenamento em camadas: Parquet, DuckDB, PostgreSQL/PostGIS | Proposto |
| [0005](ADR-0005-dados-comerciais.md) | Dados comerciais: importação manual controlada | Aceito provisoriamente |
| [0006](ADR-0006-identidade-de-entidades.md) | Identidade de entidades independente de ticker | Proposto |
| [0007](ADR-0007-sistema-multiagente.md) | Sistema multiagente e roteamento de modelos | Aceito provisoriamente |
| [0008](ADR-0008-orquestracao-adiada.md) | Orquestração (Dagster/dbt/dlt) adiada | Proposto |
| [0009](ADR-0009-piloto-dados-reais-e-scoring-preliminar.md) | Piloto de dados reais e scoring preliminar | Aceito |
| [0010](ADR-0010-analise-contrafactual-de-alavancas.md) | Análise contrafactual de alavancas de governança | Aceito |
| [0011](ADR-0011-estrutura-acionaria-na-governanca.md) | Estrutura acionária e direitos de voto na Governança | Rejeitado (só contexto) |
