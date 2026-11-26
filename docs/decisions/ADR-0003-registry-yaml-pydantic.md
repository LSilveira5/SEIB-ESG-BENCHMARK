# ADR-0003 — Registry em YAML versionado validado por Pydantic

- **Estado:** Aceito provisoriamente (aguarda ratificação do usuário, D-09) · **Data:** 2026-11-16

## Contexto

A Fase 1 pede um catálogo pesquisável de fontes e repositórios, com ~20 atributos por
item, filtros, e separação entre código aberto e dados abertos. O catálogo é pequeno
(dezenas a poucas centenas de itens), editado por pessoas e agentes, e cada alteração
precisa ser revisável e auditável.

## Decisão

- O catálogo vive em arquivos **YAML** em `registry/`, versionados no git.
- O schema é código: modelos **Pydantic** em `src/seib/registry/models.py`, com campos
  extras proibidos e validações cruzadas.
- Dois registries (`sources/`, `repositories/`) com o mesmo modelo e `entry_type`
  restrito por diretório; `indicators/` e `coverage/` completam a matriz.
- Abertura do código (`code_openness`, `code_license`) e dos dados (`data_openness`,
  `data_license`) são campos independentes.
- Toda entrada exige evidência com URL e data; `unknown` é valor válido e preferível a
  uma suposição; `verification_status` torna explícito o grau de verificação.
- Consulta por CLI (`seib-registry`) com filtros em memória; exportação CSV/Markdown.
- Um arquivo por domínio, com um agente responsável, para permitir trabalho paralelo.

## Alternativas consideradas

- Banco (SQLite/DuckDB/PostgreSQL) como fonte de verdade — rejeitada agora: perde o
  diff legível e a revisão por arquivo; o catálogo pode ser carregado em DuckDB na
  Fase 3 como visão derivada.
- Planilha — rejeitada: sem validação nem histórico confiável.
- JSON — rejeitado: pior para edição manual e comentários.

## Consequências

- Mudança de schema é mudança de contrato: passa pelo `data-engineer` e pela suíte de
  testes.
- A taxonomia de temas é provisória; a troca por indicadores (Fase 2) altera
  `related_indicators` e `coverage` sem alterar o modelo das entradas.
- O filtro em memória não escala a milhares de itens — irrelevante no horizonte previsto.
