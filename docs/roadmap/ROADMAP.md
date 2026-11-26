# Plano técnico das próximas fases

Cada fase começa com um plano apresentado ao usuário e termina com testes, auditoria
independente e relatório. Nenhuma fase começa sem aprovação. O motor de scoring ESG
não está em nenhuma fase deste plano.

## Fase 0 — Diagnóstico e arquitetura · **entregue, aguarda aprovação**

Repositório, arquitetura, ADRs, estratégia de armazenamento, sistema multiagente.
Pendente: aprovação dos ADRs propostos (0004, 0006, 0008) e das decisões D-01 a D-08.

## Fase 1 — Source & Repository Registry · **entregue (versão inicial)**

Schema, validação, CLI com filtros, registries iniciais, coverage matrix por tema.

Continuidade (não bloqueia a Fase 2):
- Fechar entradas `partially_verified` e campos `unknown`.
- Rotina de reverificação (`last_verified` com mais de 6 meses).

## Fase 2 — Indicator Coverage Matrix

**Pré-requisito:** o usuário fornecer os 120 indicadores candidatos (D-01).

| Etapa | Responsável | Entrega |
|---|---|---|
| 2.1 Definir o schema do indicador (Data Dictionary) | `esg-specialist` + `data-engineer` | Modelo Pydantic + ADR |
| 2.2 Importar os 120 indicadores, sem alterar o conteúdo original | `esg-specialist` | `registry/indicators/indicators.yaml` + arquivo original preservado |
| 2.3 Associar cada indicador a um tema; revisar a taxonomia | `esg-specialist` | Taxonomia definitiva |
| 2.4 Matriz indicador × fonte com evidência e limitações | `research` (+ especialistas do domínio) | `registry/coverage/` no nível de indicador |
| 2.5 Materialidade financeira × de impacto por indicador | `esg-specialist` + `financial-analyst` | Campos no dicionário; sem pesos |
| 2.6 Relatório de lacunas: indicadores sem fonte confirmada | `research` | Relatório + prioridades de fonte |
| 2.7 Testes e auditoria | `testing-qa`, `independent-auditor` | Relatório de fase |

Critérios de aceitação: 120 indicadores carregados e validados; 100% com pelo menos
uma relação de cobertura classificada (inclusive `not_available`); nenhuma `confirmed`
sem evidência; lacunas explicitadas.

## Fase 3 — Data Infrastructure

**Pré-requisitos:** ADR-0004 e ADR-0006 aprovados; D-02 (termos FactSet), D-03
(PostgreSQL/PostGIS), D-04 (universo de comparação) respondidas.

- **3a — Fundação:** landing/raw com hash e manifesto; contratos Silver (Pydantic +
  Pandera); Bronze/Silver/Gold em Parquet com DuckDB; modelo de entidades; primeiro
  conector de fonte pública de alta prioridade e licença aberta; importador manual de
  exportações comerciais com manifesto obrigatório.
- **3b — Referência relacional:** PostgreSQL para entidades, identificadores, catálogo
  de documentos e verificação.
- **3c — Documentos:** teste de viabilidade de extração (plano em
  `DOCUMENT_STRATEGY.md`), extração com evidência localizada, fluxo de verificação
  humana.

Critérios de aceitação: reprocessamento idempotente; reapresentação preservada;
consulta "como conhecido em"; nenhuma observação sem proveniência; naturezas de dado
nunca misturadas; dado restrito nunca fora de `data/restricted/` nem do escopo de
restrição.

## Fase 4 — Geoespacial e clima

Georreferenciamento das unidades (fonte e termos a definir), PostGIS, camadas de perigo
climático e hídrico, exposição por unidade com resolução e natureza do dado registradas.

## Fase 5 — Benchmark e qualidade dos dados

Coleta do universo de comparação (B3 e internacional), ratings institucionais conforme
licença, indicadores de completude e qualidade por empresa e por indicador.

## Depois

Integração ESG–valuation e scoring: **somente** após aprovação explícita, com
metodologia revisada pelo `esg-specialist`, pelo `financial-analyst` e pelo
`independent-auditor`.
