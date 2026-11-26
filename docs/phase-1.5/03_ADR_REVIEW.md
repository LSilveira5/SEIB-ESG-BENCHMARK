# Revisão dos ADRs

Revisão do Architect em 2026-11-16, apoiada na revisão de engenharia
([`../architecture/PHASE0_ENGINEERING_REVIEW.md`](../architecture/PHASE0_ENGINEERING_REVIEW.md))
e na auditoria independente ([`../audits/2026-11-16-fases-0-1.md`](../audits/2026-11-16-fases-0-1.md)).
Nenhum ADR foi alterado nesta fase: as emendas abaixo são **propostas**.

## Classificação

| ADR | Estado atual | Implementado? | Classificação | O que falta |
|---|---|---|---|---|
| 0001 Repositório independente, local-first | Aceito provisoriamente | Sim | **Pronto para ratificar** | D-06 (backup) e D-07 (remoto e licença) continuam em aberto e são citadas no ADR |
| 0002 Python 3.12 e uv | Aceito provisoriamente | Sim | **Pronto para ratificar** | A justificativa (wheels para a pilha futura) é conservadora e **não foi verificada** pacote a pacote; o ADR diz isso |
| 0003 Registry em YAML + Pydantic | Aceito provisoriamente | Sim | **Ratificar com emenda** | O schema mudou depois do ADR (cinco validações novas, loader que rejeita chave duplicada) sem registro no ADR. A definição de `confirmed` ficará insuficiente na Fase 2 (ver abaixo) |
| 0004 Armazenamento em camadas | Proposto | Não | **Não ratificar ainda — emendar** | Depende de D-03 e do contrato de dados. Quatro emendas listadas abaixo |
| 0005 Dados comerciais | Aceito provisoriamente | Sim (só as proibições e o `.gitignore`) | **Ratificar com emenda** | Falta a regra de retenção/expurgo e generalizar de "FactSet" para qualquer terminal licenciado, dado o indício de que o programa pode fornecer LSEG |
| 0006 Identidade de entidades | Proposto | Não | **Não ratificar ainda — emendar** | Ligar a hierarquia de entidades ao perímetro de consolidação; depende de D-04 |
| 0007 Sistema multiagente | Aceito provisoriamente | Sim | **Ratificar com emenda** | Bloqueio efetivo do auditor (D-12); testes nativos pendentes de reinício da sessão |
| 0008 Orquestração adiada | Proposto | Não se aplica | **Pronto para ratificar** | Nenhum; revisão prevista ao fim da Fase 3a |

Nenhum ADR foi rebaixado ou substituído. "Ratificar" é ato do usuário (D-09).

## Os dois problemas críticos

Ambos estão no contrato mínimo de observação de `ARCHITECTURE.md` §4, que o ADR-0004
referencia. Nenhum dos dois chegou a ser implementado: não existe código nem dado.

| Problema | Onde | Solução proposta |
|---|---|---|
| Verificação gravada na própria linha | `ARCHITECTURE.md` §4 (grupo "Verificação") e regra "`ai_extracted` só muda de natureza após verificação" | Verificação como evento em tabela própria; natureza imutável — [`04_DATA_CONTRACT_PROPOSAL.md`](04_DATA_CONTRACT_PROPOSAL.md) §5 |
| Ausência de chave de identidade e de versionamento | `ARCHITECTURE.md` §4 (campo `supersedes`); `STORAGE_STRATEGY.md` §5 | Observação (identidade) separada de versão (conteúdo), dois eixos de tempo, motivo de versão — §3 e §4 da mesma proposta |

## Emendas propostas

### ADR-0003
1. Registrar as validações acrescentadas em 2026-11-16 (data em `repo_activity_note`;
   `verified` × `unknown` em texto livre; `approved`/`integrated` × permissão de
   armazenamento; indicadores repetidos; evidência posterior à verificação; chave YAML
   duplicada).
2. Estabelecer que mudança de schema posterior exige adendo ao ADR — isso não foi
   seguido nesta primeira rodada.
3. Prever o modelo de indicador e a relação de cobertura no nível de
   empresa/indicador/período/granularidade ([`08_PHASE2_ENTRY_PLAN.md`](08_PHASE2_ENTRY_PLAN.md)).

### ADR-0004
1. Substituir o contrato mínimo pelo contrato de dados aprovado.
2. Declarar o arquivo DuckDB **descartável** (visões sobre Parquet), nunca fonte de verdade.
3. Segregar fisicamente dados restritos e formalizar o expurgo como única exceção ao
   "nada é apagado".
4. Trocar o gatilho vago para introduzir PostgreSQL por critério objetivo, e avaliar a
   extensão espacial do DuckDB antes de decidir pelo PostGIS.
5. Justificar cada dependência nova (DuckDB, Polars, Pandera) conforme a regra 8 do
   `CLAUDE.md`.

### ADR-0005
1. Retenção: prazo por manifesto e procedimento de expurgo de dados e derivados.
2. Aplicar a qualquer terminal licenciado (FactSet, LSEG ou outro), não a um provedor.
3. Registrar que os arquivos de trabalho de agentes fora do repositório também estão
   sujeitos à política (ver [`01_STATE_AUDIT.md`](01_STATE_AUDIT.md), arquivos externos).

### ADR-0006
1. `perimeter_id` como conceito distinto de `entity_id` (consolidado, segmento, país,
   unidade, com ou sem franquias).
2. Tratar franqueados e joint ventures não consolidados como entidades relacionadas,
   não como parte da entidade.

### ADR-0007
1. Modo de execução: Architect como sessão principal.
2. Mecanismo de bloqueio de escrita do auditor
   ([`05_MULTIAGENT_VALIDATION.md`](05_MULTIAGENT_VALIDATION.md)).
3. Regra de carga: a pasta `.claude/agents/` precisa existir quando a sessão começa.

## ADRs novos necessários

| Proposto | Assunto | Quando | Depende de |
|---|---|---|---|
| ADR-0009 | Contrato de observação (identidade, versão, verificação, normalização) | Antes da Fase 3 | Aprovação de `04_DATA_CONTRACT_PROPOSAL.md` |
| ADR-0010 | Identidade de documento e evidência | Antes da Fase 3 | ADR-0009; D-08 |
| ADR-0011 | Modelo de restrição, propagação e expurgo | Antes da Fase 3 | D-02 |
| ADR-0012 | Data Dictionary e relação de cobertura por indicador | **Antes da Fase 2** | D-01, D-13 |
| ADR-0013 | Universo de comparação e perímetros | Antes da Fase 3 | D-04 |
| ADR-0014 | Contrato de pipeline e manifesto de execução | Fase 3a | ADR-0008, ADR-0009 |

## Inconsistências entre documentos encontradas nesta revisão

| Onde | Inconsistência | Tratamento |
|---|---|---|
| `ARCHITECTURE.md` §4 × `PHASE0_ENGINEERING_REVIEW.md` | A arquitetura ainda descreve o contrato com os dois defeitos críticos | Mantido de propósito até a aprovação do contrato; a revisão de engenharia é a referência |
| `ARCHITECTURE.md`/`STORAGE_STRATEGY.md` × `DOCUMENT_STRATEGY.md` | Identificador do documento: hash × id estável | Resolvido na proposta de contrato (§6) |
| `DOCUMENT_STRATEGY.md` × regra 5 do `CLAUDE.md` | Valor verificado "passa a `reported`" | Resolvido na proposta (natureza imutável) |
| `ROADMAP.md` | Pressupõe que a Fase 2 começa pela importação; não menciona o ADR do Data Dictionary | Atualizar junto com a aprovação do plano da Fase 2 |
| `README.md` raiz | Não cita `docs/phase-1.5/` nem `docs/audits/` | Atualizar no fechamento da Fase 1.5 |
