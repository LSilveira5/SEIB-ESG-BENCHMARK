# Plano de entrada na Fase 2

**A Fase 2 não foi iniciada.** Este documento prepara a entrada e depende de aprovação.

## Condições de entrada

| # | Condição | Estado |
|---|---|---|
| 1 | Os **120 indicadores candidatos** do SEIB fornecidos pelo usuário, no arquivo original | **Pendente (D-01)** — nenhum arquivo da metodologia existe no repositório |
| 2 | Aprovação da estrutura do Data Dictionary e da relação de cobertura (abaixo) | Pendente |
| 3 | Definição da regra de `confirmed` (D-13) | Pendente; a regra pedida nesta fase está incorporada abaixo |
| 4 | Decisão sobre a revisão da taxonomia (D-11) | Pendente |
| 5 | Sessão reiniciada e delegação nativa validada | Pendente |

Os 28 temas provisórios **não substituem** os indicadores. Eles continuam existindo
apenas como agrupamento; a matriz atual por tema é preservada como histórico da Fase 1
e não é convertida em matriz de indicadores por inferência.

## Estrutura do Data Dictionary (proposta, não implementada)

Um indicador por registro. Os campos vêm de
[`../methodology/FRAMEWORK_REVIEW.md`](../methodology/FRAMEWORK_REVIEW.md) §d.1, com a
separação abaixo entre o que **vem do arquivo do usuário** e o que é **acrescentado na
análise**. Campo que o arquivo original não trouxer fica vazio com
`definition_status: missing` — nunca é preenchido por suposição.

| Grupo | Campos | Origem |
|---|---|---|
| Identidade | `indicator_id`, `original_ref` (linha/código no arquivo do usuário), `name` | Arquivo do usuário |
| Definição | `definition`, `unit`, `normalization`, `period_type`, `polarity`, `boundary` | Arquivo do usuário; se ausente, vazio |
| Estado da definição | `definition_status` ∈ {`as_provided`, `incomplete`, `missing`, `clarified_by_user`} | Importação |
| Classificação | `pillar`, `theme_ref`, `indicator_kind` (processo/produto/resultado) | Análise do `esg-specialist`, marcada como tal |
| Natureza esperada | `data_nature` (reportado/calculado/estimado), `derived_from` | Análise |
| Materialidade | `materiality_perspective`, `sector_materiality_evidence` (documento e seção, ou `hypothesis`) | Análise; sem pesos |
| Frameworks | `source_frameworks`, `framework_equivalence`, `measurement_standard` | Arquivo do usuário, completado com citação |
| Tratamento | `missing_data_policy`, `controversy_link`, `applicability` | Análise |
| Governança | `status` (candidato/aceito/rejeitado), `version`, `changed_at`, `change_reason` | Importação e revisões |

Regras de importação:

1. O arquivo original é preservado sem alteração, com hash, em `registry/indicators/original/`.
2. A importação é uma transcrição; toda adaptação vai para um registro de diferenças.
3. Lacunas de definição são **listadas e devolvidas ao usuário**, não resolvidas pelos agentes.
4. Um indicador equivalente em vários frameworks é um indicador, não vários.
5. Nenhum peso, nota ou agregação é criado.

## Relação de cobertura por indicador (proposta, não implementada)

A relação da Fase 1 liga tema × fonte. A da Fase 2 precisa de quatro dimensões a mais,
porque a regra de confirmação pedida é:

> Uma relação só é `confirmed` quando há evidência de que a fonte disponibiliza
> efetivamente o dado necessário para a **empresa**, o **indicador**, o **período** e a
> **granularidade** especificados.

| Campo | Conteúdo |
|---|---|
| `indicator_id` | Indicador do Data Dictionary |
| `source_id` | Fonte do Source Registry |
| `entity_scope` | Empresa (ou conjunto) a que a relação se refere |
| `period_scope` | Período ou intervalo verificado |
| `granularity` | Consolidado, país, segmento, unidade; frequência |
| `coverage` | `confirmed` · `potential` · `indirect` · `not_available` · `under_investigation` |
| `evidence` | Documento, localização e data — obrigatória para `confirmed` **e** para `not_available` |
| `rationale`, `limitations` | Como na Fase 1 |
| `verified_by`, `last_verified` | Quem conferiu e quando |

Critérios por classe:

| Classe | Critério |
|---|---|
| `confirmed` | O dado foi **visto** na fonte para aquela empresa, indicador, período e granularidade; a evidência aponta para o local exato |
| `potential` | A fonte publica esse tipo de dado, mas ele não foi visto para o escopo |
| `indirect` | A fonte dá um insumo que exige cálculo ou estimativa; o método é descrito |
| `not_available` | Foi verificado que a fonte não traz o dado para o escopo |
| `under_investigation` | Ainda não avaliado |

Consequências assumidas: a maioria das relações nascerá `potential` ou
`under_investigation`; confirmar exige abrir a fonte, o que para documentos em PDF
depende de D-08. Uma relação confirmada para um período não se estende a outro.

Esta estrutura **altera o schema do registry** e por isso não foi implementada: é o
objeto do ADR-0012 proposto.

## Sequência de trabalho, após aprovação

| Etapa | Responsável | Entrega | Critério de aceitação |
|---|---|---|---|
| 2.0 ADR-0012: Data Dictionary e relação de cobertura | `architect`, `data-engineer`, `esg-specialist` | ADR + modelos + testes | Revisão do auditor |
| 2.1 Receber e preservar o arquivo original | `architect` | Arquivo com hash | Original intacto |
| 2.2 Transcrever os 120 indicadores | `esg-specialist` | `indicators.yaml` + registro de diferenças | 120 registros; nenhuma definição inventada |
| 2.3 Relatório de lacunas de definição | `esg-specialist` | Lista devolvida ao usuário | Cada campo vazio justificado |
| 2.4 Classificação e materialidade | `esg-specialist`, `financial-analyst` | Campos de análise preenchidos e marcados | Sem pesos; hipóteses rotuladas |
| 2.5 Matriz indicador × fonte × empresa × período | `research` e especialistas do domínio | `coverage/` no novo formato | Nenhum `confirmed` sem evidência localizada |
| 2.6 Relatório de lacunas de fonte | `research` | Indicadores sem fonte confirmada, por prioridade | 100% dos indicadores classificados |
| 2.7 Testes e auditoria | `testing-qa`, `independent-auditor` | Relatório de fase | Objeto congelado antes da auditoria |

## O que a Fase 2 não inclui

Coleta de dados em volume, conectores, extração de documentos, armazenamento
Bronze/Silver/Gold, pesos e scoring.

## Riscos conhecidos

- Se os 120 indicadores vierem sem definição operacional, a etapa 2.3 pode devolver uma
  lista longa; isso é o resultado correto, não uma falha.
- A matriz por indicador × empresa × período cresce rápido; convém começar pela Smart
  Fit e ampliar aos pares depois de D-04.
- A pendência herdada da Fase 1 (pares fonte–tema declarados sem relação na matriz)
  deixa de fazer sentido no novo formato e deve ser encerrada na etapa 2.5.
