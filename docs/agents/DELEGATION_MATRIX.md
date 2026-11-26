# Matriz de delegação

## Regras

- O `architect` é o único responsável pela coordenação global.
- Cada tarefa tem **um** agente responsável principal (R). Outros podem ser consultados
  (C) para revisar ou fornecer evidências.
- Dois agentes não modificam simultaneamente o mesmo módulo ou arquivo.
- Alterações de schema são coordenadas com o `data-engineer`.
- Alterações metodológicas envolvem `esg-specialist` e `financial-analyst` quando
  pertinentes.
- O `independent-auditor` não audita o próprio trabalho e não altera arquivos.
- Conflitos de domínio voltam ao `architect`.
- Decisões que alterem o escopo ou os objetivos do projeto dependem do usuário.
- O `architect` avalia primeiro se a tarefa precisa de especialista; tarefas simples
  não são delegadas.

## Domínios de escrita

| Caminho | Responsável |
|---|---|
| `CLAUDE.md`, `README.md`, `docs/decisions/`, `docs/roadmap/`, `docs/agents/`, `config/`, `.claude/agents/` | `architect` |
| `src/seib/` (código), `docs/architecture/ARCHITECTURE.md`, `STORAGE_STRATEGY.md`, `COMMERCIAL_DATA_POLICY.md`, `data/` (layout) | `data-engineer` |
| `registry/sources/`, `registry/repositories/`, `registry/coverage/` | `research` (um arquivo pode ser atribuído a outro especialista do domínio) |
| `registry/sources/esg_frameworks.yaml`, `registry/indicators/`, `docs/methodology/` (ESG) | `esg-specialist` |
| `docs/methodology/` (financeiro) | `financial-analyst` |
| `registry/repositories/document_processing.yaml`, `docs/architecture/DOCUMENT_STRATEGY.md`, `src/seib/documents/` | `document-intelligence` |
| `registry/*/geospatial_climate.yaml`, `src/seib/geo/` | `geospatial-climate` |
| `tests/` | `testing-qa` |
| (nenhum) | `independent-auditor` |

Na Fase 0/1 o `architect` escreveu o código inicial e os documentos de arquitetura;
a revisão coube ao `data-engineer`. A partir da Fase 2 vale a tabela acima.

**Exceção de consolidação.** O `architect` pode fazer correções mecânicas em arquivos
de outro domínio ao consolidar (sintaxe, referência cruzada, reclassificação
conservadora determinada por auditoria), desde que registre a alteração em
`MODEL_PERFORMANCE_LOG.md` ou no relatório de auditoria. Mudança de conteúdo substantiva
volta ao dono do arquivo.

## Matriz por tipo de tarefa

R = responsável · C = consultado · A = auditoria obrigatória ao final · — = não envolvido

| Tipo de tarefa | architect | data-eng | research | esg | financial | doc-intel | geo-climate | testing-qa | auditor |
|---|---|---|---|---|---|---|---|---|---|
| Decompor pedido / planejar fase | R | C | — | C | C | — | — | — | — |
| Decisão arquitetural (ADR) | R | C | — | — | — | — | — | — | A |
| Alteração de schema ou contrato de dados | C | R | — | C | — | — | — | C | A |
| Catalogar fonte de dados / API | — | — | R | C | C | — | C | — | — |
| Catalogar repositório / biblioteca | — | C | R | — | — | C | C | — | — |
| Verificar licença / termos de uso | C | — | R | — | — | — | — | — | A |
| Provedor comercial (FactSet etc.) | C | — | R | — | C | — | — | — | A |
| Frameworks ESG / Data Dictionary | — | — | C | R | C | — | — | — | — |
| Importar e estruturar os 120 indicadores | C | C | — | R | C | — | — | C | A |
| Materialidade (dupla) | C | — | — | R | R¹ | — | — | — | A |
| Coverage Matrix (indicador × fonte) | — | — | R | C | C | C | C | C | A |
| Transmissão financeira / valuation | — | — | C | C | R | — | — | — | A |
| Necessidades de dados financeiros | — | C | C | — | R | — | — | — | — |
| Avaliar ferramenta de extração de PDF | — | C | C | — | — | R | — | — | — |
| Extrair dados de documento | — | C | — | C | C | R | — | C | — |
| Georreferenciar unidades | — | C | C | — | — | — | R | C | — |
| Risco físico climático / hídrico | — | — | C | C | C | — | R | — | A |
| Conector / pipeline de ingestão | C | R | C² | — | — | C | C | C | A |
| Modelagem Bronze/Silver/Gold | C | R | — | C | C | — | — | C | A |
| Entity resolution | — | R | C | — | C | — | — | C | — |
| Escrever / executar testes | — | C | — | — | — | — | — | R | — |
| Validar critérios de aceitação | C | — | — | — | — | — | — | R | — |
| Revisão de fim de fase | C | — | — | — | — | — | — | C | R |
| Mudança de escopo ou objetivo | C → usuário | — | — | — | — | — | — | — | — |

¹ Materialidade financeira é do `financial-analyst`; materialidade de impacto é do
`esg-specialist`. Divergência não resolvida vai ao `architect` e, persistindo, ao usuário.

² Antes de qualquer conector, o `research` confirma no registry as permissões de
armazenamento e os termos de uso da fonte.

## Paralelismo

Podem rodar em paralelo: tarefas com responsáveis diferentes **e** listas de arquivos
disjuntas **e** sem dependência de resultado entre si. Tudo o mais é sequencial.

Ordem típica de uma fase: especialistas (paralelo, arquivos disjuntos) → consolidação
pelo `architect` → `testing-qa` → `independent-auditor` → correções pelos responsáveis →
relatório ao usuário.
