# Arquitetura — SEIB Data Platform

Estado: **Fase 0**. Este documento contém o diagnóstico inicial e a arquitetura-alvo.
O que está marcado *(proposto)* depende de aprovação do usuário antes da Fase 3
(ver [`../LIMITATIONS_AND_PENDING_DECISIONS.md`](../LIMITATIONS_AND_PENDING_DECISIONS.md)).

## 1. Diagnóstico

| Aspecto | Situação encontrada em 2026-11-16 | Consequência |
|---|---|---|
| Repositório | Diretório vazio, sem git | Projeto criado do zero, independente do LMF Quant |
| Metodologia SEIB | Descrita no pedido; **nenhum arquivo fornecido** (nem os 120 indicadores) | Cobertura registrada por tema provisório; Fase 2 bloqueada até a importação |
| FactSet | Workstation via CFA Research Challenge; APIs não confirmadas | Somente importação manual controlada; nenhum conector FactSet |
| Ambiente | Windows 11, Python 3.12/3.14/3.15 instalados, `uv`, `git`; sem Docker verificado | Python 3.12 fixado (compatibilidade de wheels); PostgreSQL/PostGIS exigem decisão de instalação |
| Usuários | Um analista, uma máquina | Local-first; sem serviços sempre ligados na Fase 1 |
| Volume esperado | Dezenas de empresas, ~120 indicadores, séries anuais/trimestrais, alguns milhares de documentos, rasters climáticos sob demanda | Parquet + DuckDB bastam para a camada analítica; o gargalo é qualidade e proveniência, não escala |

Riscos principais identificados:

1. **Licenciamento de dados** — misturar dados comerciais com dados abertos em tabelas
   derivadas contamina a redistribuição. Mitigação: nível de restrição por observação,
   propagado até Gold (§5).
2. **Qualidade heterogênea** — relatórios de sustentabilidade em PDF não têm formato
   estável. Mitigação: evidência com localização e natureza do dado obrigatórias (§4).
3. **Identidade de entidades** — tickers mudam e não existem para pares não listados.
   Mitigação: identificador interno estável + tabela de identificadores externos (ADR-0006).
4. **Reapresentações** — valores históricos são corrigidos pelas companhias. Mitigação:
   modelo bitemporal; nada é sobrescrito (§4).
5. **Escopo** — tentação de construir o scoring cedo. Mitigação: fases com aprovação.

## 2. Princípios

1. **Local-first.** Tudo roda na máquina do analista; arquivos são a unidade de
   persistência; nenhum serviço de nuvem é pressuposto.
2. **Proveniência antes de conveniência.** Nenhuma observação existe sem fonte,
   documento, localização e data de coleta.
3. **Bruto imutável.** O que entra nunca é alterado; correções são novas versões.
4. **Naturezas separadas.** Reportado, calculado, estimado e extraído por IA são
   distinguíveis em todas as camadas.
5. **Modular.** Fontes entram por conectores isolados com contrato comum; a ausência
   de um conector (p. ex. APIs FactSet) não afeta os demais.
6. **Catálogo antes de coleta.** Uma fonte só é coletada depois de catalogada, com
   licença e permissões registradas.
7. **Reprodutível.** Ambiente travado (`uv.lock`), validações automatizadas, decisões em ADR.

## 3. Visão em camadas

```
                 ┌──────────────────────────────────────────────┐
                 │  Registry (Fase 1 — implementado)            │
                 │  fontes · repositórios · temas · cobertura   │
                 └──────────────────────┬───────────────────────┘
                                        │ governa o que pode ser coletado
   fontes públicas ──┐                  ▼
   documentos (PDF) ─┼─► Landing/raw ─► Bronze ─► Silver ─► Gold ─► análises
   exportações       │   (imutável,     (tabular    (normal.,   (marts;      (fora de
   comerciais ───────┘    por hash)      como veio)  bitemporal) sem scoring) escopo hoje)
        (zona restrita)
```

| Camada | Conteúdo | Formato *(proposto)* | Regra |
|---|---|---|---|
| Landing / raw | Arquivos originais: PDFs, CSVs, exportações | Arquivo original + manifesto | Imutável, endereçado por SHA-256 |
| Bronze | Conteúdo tabular como recebido + metadados de ingestão | Parquet | Somente acréscimo; sem limpeza |
| Silver | Observações tipadas, entidades resolvidas, unidades padronizadas | Parquet (+ PostgreSQL para referência) | Bitemporal; natureza e proveniência obrigatórias |
| Gold | Tabelas prontas para análise (cobertura, comparáveis, painéis) | Parquet | Derivável integralmente de Silver; herda restrição |

O motor de scoring ESG consumiria Gold e está **fora de escopo**.

## 4. Contratos de dados *(proposto para a Fase 3)*

Toda observação em Silver carrega, no mínimo:

| Grupo | Campos |
|---|---|
| O quê | `entity_id`, `indicator_id`, `value`, `unit`, `currency` (se monetário) |
| Quando (referência) | `period_start`, `period_end`, `fiscal_period` |
| Quando (conhecimento) | `published_at` (pela fonte), `ingested_at` (pela plataforma) |
| Natureza | `nature` ∈ {`reported`, `calculated`, `estimated`, `ai_extracted`} |
| Verificação | `verification_status`, `verified_by`, `verified_at` |
| Proveniência | `source_id` (registry), `document_id` (hash), `locator` (página/tabela/célula/trecho), `ingestion_id` |
| Versão | `supersedes` (observação substituída em reapresentação) |
| Restrição | `restriction_level` ∈ {`open`, `conditions`, `internal`, `restricted`} |

Regras:

- **Bitemporalidade:** período de referência e data de conhecimento são independentes;
  consultas "como conhecido em" devem ser possíveis.
- **Reapresentação** cria nova observação com `supersedes`; a anterior permanece.
- **`ai_extracted`** só muda de natureza após verificação registrada.
- **Valor ausente** é ausência de linha ou `value` nulo com motivo — nunca zero, nunca
  imputado em Silver.
- **Entidades:** `entity_id` interno estável; tickers, CNPJ, CIK, LEI, ISIN ficam em
  tabela de identificadores com vigência (ADR-0006).

## 5. Dados comerciais

Ver [`COMMERCIAL_DATA_POLICY.md`](COMMERCIAL_DATA_POLICY.md). Em resumo: zona
`data/restricted/` fora do git, manifesto por arquivo, `restriction_level` propagado, e
nenhuma automação da Workstation.

## 6. Componentes

| Componente | Estado | Local |
|---|---|---|
| Registry: schema, loader, filtros, CLI | **Implementado** | `src/seib/registry/` |
| Coverage matrix por tema | **Implementado (preliminar)** | `registry/coverage/` |
| Roteamento de modelos dos agentes | **Implementado** | `config/model_routing.yaml`, `src/seib/agents_config.py` |
| Importador dos 120 indicadores | Fase 2 | — |
| Manifesto de documentos / landing | Fase 3 | `src/seib/documents/` *(proposto)* |
| Conectores de fontes públicas | Fase 3 | `src/seib/connectors/` *(proposto)* |
| Bronze/Silver/Gold | Fase 3 | `src/seib/pipeline/` *(proposto)* |
| Camada geoespacial | Fase 4 | `src/seib/geo/` *(proposto)* |
| Scoring ESG | Fora de escopo | — |

## 7. Tecnologias

Estado de cada tecnologia; licença e atividade verificadas estão no Repository Registry
(`uv run seib-registry list --registry repositories`), não neste documento.

| Tecnologia | Papel | Decisão |
|---|---|---|
| Python 3.12 + uv | Linguagem e ambiente | Adotado (ADR-0002) |
| Pydantic | Schema do registry e contratos | Adotado (ADR-0003) |
| PyYAML | Leitura do registry | Adotado (ADR-0003) |
| pytest | Testes | Adotado (dev) |
| Parquet + DuckDB | Armazenamento colunar e motor analítico local | Proposto p/ Fase 3 (ADR-0004) |
| Polars | Transformações | Proposto p/ Fase 3 (ADR-0004) |
| Pandera | Validação de dataframes | Proposto p/ Fase 3 (ADR-0004) |
| PostgreSQL + PostGIS | Dados de referência, entidades, consultas espaciais | Proposto; momento de introdução pendente (ADR-0004, D-03) |
| Dagster / dbt / dlt | Orquestração, transformação SQL, ingestão | Adiado (ADR-0008) |
| Extração documental | PDFs → evidências | Em avaliação (`DOCUMENT_STRATEGY.md`) |
| Stack geoespacial | Risco físico por unidade | Em avaliação (Fase 4) |
| FactSet SDK/APIs | — | Bloqueado: acesso não confirmado (ADR-0005) |

## 8. Estrutura do repositório

```
.claude/agents/        nove subagentes
config/                roteamento de modelos
data/                  NÃO versionado (raw, bronze, silver, gold, restricted)
docs/architecture/     este documento, armazenamento, política comercial, documentos
docs/decisions/        ADRs
docs/agents/           protocolo multiagente
docs/methodology/      revisões metodológicas (sem scoring)
docs/roadmap/          plano das próximas fases
registry/              catálogo YAML versionado
src/seib/              código
tests/                 testes
```
