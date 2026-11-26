# Pendências que dependem do usuário

Fase 1.5, 2026-11-16. Ordenadas pelo que cada uma destrava. Detalhes de cada decisão em
[`02_DECISION_MATRIX.md`](02_DECISION_MATRIX.md).

## Para encerrar a Fase 1.5

| # | Pendência | O que é preciso de você | Detalhe |
|---|---|---|---|
| 1 | **Reiniciar a sessão** do Claude Code neste projeto | Fechar e abrir a sessão; depois pedir os testes nativos | [`05_MULTIAGENT_VALIDATION.md`](05_MULTIAGENT_VALIDATION.md) |
| 2 | **Autorizar o commit** dos documentos desta fase | Nada foi commitado; os arquivos de `docs/phase-1.5/` estão só na árvore de trabalho | [`01_STATE_AUDIT.md`](01_STATE_AUDIT.md) |
| 3 | **Aprovar ou recusar o lote de correções** da reauditoria (catálogo, código, regras, documentos) | Decisão por lote | [`10_POST_AUDIT_REVIEW.md`](10_POST_AUDIT_REVIEW.md) |
| 4 | **Aprovar a proposta de contrato de dados** | Autoriza a redação de três ADRs — não a implementação | [`04_DATA_CONTRACT_PROPOSAL.md`](04_DATA_CONTRACT_PROPOSAL.md) |
| 5 | **Ratificar ADRs** (D-09) | Sugestão: 0001, 0002 e 0008 agora; os demais após emendas | [`03_ADR_REVIEW.md`](03_ADR_REVIEW.md) |
| 6 | **Bloqueio do auditor** (D-12) | Escolher a alternativa; a recomendada é a de camadas | [`05_MULTIAGENT_VALIDATION.md`](05_MULTIAGENT_VALIDATION.md) |
| 7 | **Regra "commits só a pedido"** no `CLAUDE.md` | Autorizar a inclusão | [`01_STATE_AUDIT.md`](01_STATE_AUDIT.md) §2 |
| 8 | **Arquivos fora do repositório** (PDFs de normas e textos extraídos no diretório temporário; dois scripts na pasta temporária do usuário) | Decidir se apaga | [`01_STATE_AUDIT.md`](01_STATE_AUDIT.md) §5 |

## Para iniciar a Fase 2

| # | Pendência | O que é preciso de você |
|---|---|---|
| 9 | **Os 120 indicadores candidatos** (D-01) | Enviar o arquivo original, como está |
| 10 | **Estrutura do Data Dictionary e da relação de cobertura** | Aprovar ou ajustar a proposta de [`08_PHASE2_ENTRY_PLAN.md`](08_PHASE2_ENTRY_PLAN.md) |
| 11 | **Regra de confirmação** (D-13) | Confirmar a regra estrita — empresa, indicador, período, granularidade — e dizer se aceita a exceção para temas de contexto de mercado |
| 12 | **Taxonomia de temas** (D-11) | Confirmar que a revisão fica para a Fase 2 |

## Para ampliar além da Smart Fit

| # | Pendência | O que é preciso de você |
|---|---|---|
| 13 | **Universo de comparação** (D-04) | Responder às quatro perguntas de [`06_COMPARISON_UNIVERSE.md`](06_COMPARISON_UNIVERSE.md) |
| 14 | **Leitura de relatórios em PDF** (D-08) | Autorizar baixar documentos públicos e instalar extratores em ambiente isolado |
| 15 | **Conteúdo do ISE B3** (D-14) | Decidir se pede autorização à B3 ou desenha o benchmark sem ele |

## Para a Fase 3

| # | Pendência | O que é preciso de você |
|---|---|---|
| 16 | **Plataforma de dados do programa** (D-02) | Confirmar se é FactSet, LSEG ou ambas, e responder ao inventário de [`07_FACTSET_LSEG_PERMISSIONS.md`](07_FACTSET_LSEG_PERMISSIONS.md) com base nos documentos do programa |
| 17 | **PostgreSQL e PostGIS** (D-03) | Escolher a sequência e a forma de instalação |
| 18 | **Remoto e licença do repositório** (D-07) | Privado ou público; licença |
| 19 | **Backup dos dados** (D-06) | Definir a política |
| 20 | **Manifestos de dados públicos no git** (D-05) | Sim ou não |

## Pode esperar

| # | Pendência |
|---|---|
| 21 | Abordagem de valuation e horizonte histórico (D-10) — antes da Fase 5 |

## O que não depende de você

Nada, nesta fase: tudo o que era possível fazer sem decisão sua foi documentado, e o
que restou é alteração de regra, de catálogo, de código ou de histórico.
