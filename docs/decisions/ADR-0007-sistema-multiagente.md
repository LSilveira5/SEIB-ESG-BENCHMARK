# ADR-0007 — Sistema multiagente e roteamento de modelos

- **Estado:** Aceito provisoriamente (aguarda ratificação do usuário, D-09) · **Data:** 2026-11-16

## Contexto

O usuário pediu uma equipe de nove subagentes coordenada por um Architect, inspirada na
do LMF Quant, exclusivamente com modelos Anthropic, com roteamento centralizado e sem
identificadores inventados.

## Verificação de compatibilidade (2026-11-16)

Fonte: documentação oficial do Claude Code — <https://code.claude.com/docs/en/sub-agents>
e <https://code.claude.com/docs/en/model-config>.

| Ponto | Verificado |
|---|---|
| Valores do campo `model` de subagente | `sonnet`, `opus`, `haiku`, `fable`, um ID completo de modelo, ou `inherit` |
| `fable` em subagentes | Aceito como alias |
| Troca de modelo em execução | **Não existe.** O modelo é fixado quando o subagente inicia |
| Ordem de resolução | parâmetro `model` da invocação → `model` do frontmatter → `CLAUDE_CODE_SUBAGENT_MODEL` → modelo da conversa |
| Parâmetro por invocação | Aceita alias, não ID completo nem `inherit` |
| Aninhamento | Subagentes podem criar subagentes (até 3 níveis por padrão) |
| Restrição de ferramentas | `tools` (lista permitida) e `disallowedTools` (lista negada) |

## Decisão

- Nove agentes em `.claude/agents/`, cada um com instruções próprias; o `CLAUDE.md` é a
  constituição e não duplica essas instruções.
- Modelos por **alias** (não fixam versão). Fonte única: `config/model_routing.yaml`;
  `seib-agents sync` aplica ao frontmatter e `seib-agents check` + testes detectam
  divergência.
- **Escalonamento** é ato de quem delega: reinvocar o agente com o parâmetro `model`.
  Nenhum agente "troca de modelo sozinho".
- `independent-auditor` com `disallowedTools: Write, Edit, NotebookEdit`.
- Protocolo, delegação, escalonamento, handoff e registro de desempenho em `docs/agents/`.

## Alternativas consideradas

- IDs completos de modelo no frontmatter — rejeitada: fixaria versões que envelhecem.
- `inherit` em todos — rejeitada: perderia o roteamento por custo.
- Lista permitida (`tools`) para o auditor — rejeitada em favor da lista negada, para
  não bloquear ferramentas de leitura carregadas sob demanda.

## Limitações conhecidas

- Agentes criados durante uma sessão só são carregados após reiniciá-la.
- O auditor é somente leitura por instrução: o shell permanece disponível (D-12).
- Auditor e autores são modelos da mesma família; a independência é de papel e de
  contexto, não de modelo.
- O Architect deve rodar como sessão principal (`MODEL_ROUTING.md`).

Registradas em [`../agents/ACCEPTANCE_TEST_REPORT.md`](../agents/ACCEPTANCE_TEST_REPORT.md).
