# SEIB Data Platform — constituição do projeto

Infraestrutura de dados local-first para a metodologia SEIB (avaliação ESG quantitativa
da Smart Fit, extensível a outras empresas e setores). Projeto independente do LMF Quant.

**Fase atual:** 2 (piloto de dados reais), aberta por instrução do usuário em 2026-11-16
([ADR-0009](docs/decisions/ADR-0009-piloto-dados-reais-e-scoring-preliminar.md)): coleta
real, Indicator Registry dos 120 indicadores, Coverage Matrix e **motor de scoring
preliminar**, restrito a `src/seib/scoring/` e a parâmetros versionados em
`config/scoring/`. Todo resultado de scoring é rotulado como preliminar. As pendências da
Fase 1.5 seguem registradas e não bloqueiam o piloto.

## Comandos

- `uv sync` — instala o ambiente (Python 3.12).
- `uv run pytest` — suíte de testes.
- `uv run seib-registry validate` — valida schema e integridade do registry.
- `uv run seib-registry list|show|stats|coverage|export` — consulta o catálogo.
- `uv run seib-data ingest|validate|calc|coverage|values|status|export` — pipeline do piloto.
- `uv run seib-agents check|sync` — confere/aplica o roteamento de modelos.

## Mapa

- `registry/` — catálogo YAML versionado; regras em `registry/README.md`.
- `src/seib/registry/` — schema (`models.py`), carga, filtros, CLI.
- `docs/architecture/` — arquitetura, armazenamento, diagnóstico.
- `docs/decisions/` — ADRs. **Consulte antes de propor mudança estrutural.**
- `docs/agents/` — protocolo, roteamento, delegação, escalonamento, handoff.
- `config/model_routing.yaml` — fonte única do roteamento de modelos.
- `data/` — nunca versionado (exceto READMEs).

## Regras do projeto

1. **Dados comerciais e credenciais nunca são versionados.** FactSet: somente
   importação manual de arquivos exportados por mecanismo autorizado, com origem e
   restrições registradas. Proibido automatizar ou raspar a Workstation. Não presumir
   acesso a APIs FactSet.
2. **Não inventar.** Nenhuma API, conector, identificador de modelo, licença, cobertura
   ou métrica sem evidência verificável. Desconhecido se registra como `unknown`.
3. **Código aberto ≠ dados abertos.** São campos distintos no registry.
4. **Proveniência obrigatória.** Toda observação preserva fonte, documento, localização
   e data de coleta. Dados brutos e documentos originais nunca são descartados nem
   sobrescritos silenciosamente.
5. **Naturezas de dado não se misturam:** reportado, calculado, estimado e extraído por
   IA são marcados e armazenados separadamente. Extração por IA não é dado verificado.
6. **Entidades não são identificadas apenas por ticker.**
7. **Cobertura `potential` não é `confirmed`.** Ausência de divulgação não é desempenho ruim.
8. **Dependências exigem justificativa** registrada em ADR ou no `pyproject.toml`.
9. **Incremental e testado.** Cada componente entra com testes; testes existentes não
   são removidos para a implementação passar.
10. **Decisões são documentadas** em `docs/decisions/`. Mudança de escopo, de objetivos
    ou de ADR aceito exige aprovação do usuário.

## Sistema multiagente

Leitura obrigatória antes de qualquer tarefa relevante:
[`docs/agents/AGENT_PROTOCOL.md`](docs/agents/AGENT_PROTOCOL.md).

- **Fluxo:** INSPECT → PLAN → IMPLEMENT → TEST → REVIEW → REPORT.
- **Coordenação:** o `architect` é o único coordenador global. Ele avalia primeiro se a
  tarefa exige especialista; tarefas simples são feitas diretamente.
- **Especialistas** (instruções em `.claude/agents/<nome>.md`):
  `data-engineer` (armazenamento, pipelines, schemas) · `research` (fontes, licenças,
  registries) · `esg-specialist` (frameworks, indicadores, materialidade) ·
  `financial-analyst` (transmissão financeira, valuation) · `document-intelligence`
  (extração documental com evidência) · `geospatial-climate` (dados espaciais e risco
  físico) · `testing-qa` (testes e validação) · `independent-auditor` (revisão
  independente, somente leitura).
- **Quem faz o quê e quem é consultado:** [`docs/agents/DELEGATION_MATRIX.md`](docs/agents/DELEGATION_MATRIX.md).
- **Modelos:** definidos em `config/model_routing.yaml`; regras em
  [`docs/agents/MODEL_ROUTING.md`](docs/agents/MODEL_ROUTING.md). Um subagente não troca
  de modelo em execução; o escalonamento é feito por quem delega.
- **Escalonamento e custo:** [`docs/agents/ESCALATION_POLICY.md`](docs/agents/ESCALATION_POLICY.md).
- **Handoff:** todo agente encerra com o formato de
  [`docs/agents/HANDOFF_TEMPLATE.md`](docs/agents/HANDOFF_TEMPLATE.md).
- **Auditoria independente:** obrigatória ao fim de cada fase e em alterações críticas
  (schema, contratos, metodologia, licenças). O auditor recebe arquivos e evidências, não
  resumos, e nunca audita trabalho próprio.
- **Contexto:** delegue apenas o contexto necessário, apontando arquivos e ADRs em vez de
  repassar histórico. Resultados relevantes são consolidados em `docs/`, não na conversa.
- **Proteção de domínio:** um agente só altera arquivos do seu domínio. Dois agentes não
  alteram o mesmo arquivo em paralelo. Conflitos voltam ao `architect`.
- **Desempenho:** registre execuções relevantes em
  [`docs/agents/MODEL_PERFORMANCE_LOG.md`](docs/agents/MODEL_PERFORMANCE_LOG.md), sem
  inventar métricas que a plataforma não forneceu.
