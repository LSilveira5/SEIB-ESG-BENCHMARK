# Roteamento de modelos

O sistema usa exclusivamente modelos Anthropic. A configuração efetiva está em
[`config/model_routing.yaml`](../../config/model_routing.yaml) — **fonte única**. Este
documento explica as regras; se divergir do YAML, o YAML vale.

## Compatibilidade verificada (2026-11-16)

Documentação oficial do Claude Code
([sub-agents](https://code.claude.com/docs/en/sub-agents),
[model-config](https://code.claude.com/docs/en/model-config)):

- O campo `model` de um subagente aceita `sonnet`, `opus`, `haiku`, `fable`, um ID
  completo de modelo, ou `inherit`. **`fable` é aceito em subagentes.**
- Aliases seguem o modelo mais recente da família no provedor em uso; não fixam versão.
  Usamos apenas aliases.
- O modelo de um subagente é fixado quando ele inicia. **Não há troca de modelo em
  execução.**
- Ordem de resolução: (1) parâmetro `model` da invocação pela ferramenta Agent — aceita
  alias; (2) `model` do frontmatter; (3) variável `CLAUDE_CODE_SUBAGENT_MODEL`;
  (4) modelo da conversa que delega.
- Disponibilidade real depende da conta/provedor: um alias pode ser bloqueado por
  política (`availableModels`), caso em que o Claude Code substitui por um modelo
  permitido. Isso não é detectável pelos testes do repositório.

## Hierarquia

| Modelo | Uso |
|---|---|
| `fable` | Raciocínio excepcional, decisões metodológicas e problemas de alto impacto |
| `opus` | Engenharia complexa, arquitetura, análise financeira e auditoria |
| `sonnet` | Execução cotidiana, pesquisa e desenvolvimento delimitado |
| `haiku` | Classificação, triagem e processamento repetitivo |

## Modelos por agente

| Agente | Padrão | Escalonamento | Auxiliar |
|---|---|---|---|
| `architect` | opus | fable | — |
| `data-engineer` | opus | fable | — |
| `research` | sonnet | opus | — |
| `esg-specialist` | opus | fable | — |
| `financial-analyst` | opus | fable | — |
| `document-intelligence` | sonnet | opus | haiku (triagem em escala) |
| `geospatial-climate` | sonnet | opus | — |
| `testing-qa` | sonnet | opus | — |
| `independent-auditor` | opus | fable | — |

## Classes de dificuldade

| Classe | Descrição | Modelo |
|---|---|---|
| T1 | Tarefas simples, repetitivas e verificáveis | haiku |
| T2 | Tarefas técnicas delimitadas | sonnet |
| T3 | Tarefas complexas ou multidisciplinares | opus |
| T4 | Decisões metodológicas, arquiteturais ou estratégicas de alto impacto | fable, se disponível; senão opus + revisão adicional do `independent-auditor` |

Quem delega classifica a tarefa. Se a classe pede modelo diferente do padrão do agente
(para cima **ou para baixo**), passa-se o parâmetro `model` na invocação. Exemplo: o
`document-intelligence` (padrão sonnet) classificando 300 documentos é T1 → invocar com
`model: haiku`.

## Modo de execução do Architect

O `architect` deve rodar como **sessão principal** (`claude --agent architect`, ou a
conversa principal seguindo `architect.md`), não como subagente: assim os especialistas
ficam no primeiro nível de delegação e o limite de aninhamento não é consumido. Nesse
modo o modelo do coordenador é o da sessão; o `model: opus` do frontmatter só vale
quando o Architect é invocado como subagente.

## Como escalonar

1. O agente devolve o handoff pedindo escalonamento, com as tentativas feitas.
2. Quem delegou reinvoca o **mesmo** agente com `model` igual ao de escalonamento,
   entregando as tentativas anteriores.
3. O escalonamento é registrado conforme [`ESCALATION_POLICY.md`](ESCALATION_POLICY.md)
   e em [`MODEL_PERFORMANCE_LOG.md`](MODEL_PERFORMANCE_LOG.md).

Critérios de escalonamento: `ESCALATION_POLICY.md`.

## Como alterar o roteamento

1. Edite `config/model_routing.yaml`.
2. Execute `uv run seib-agents sync` (reescreve `model:` em `.claude/agents/*.md`).
3. Execute `uv run pytest` — os testes exigem alias aceito e consistência.
4. Atualize as tabelas deste documento.

Reinicie a sessão do Claude Code para que alterações em `.claude/agents/` sejam carregadas.

## O que este sistema não faz

- Não seleciona modelo dinamicamente dentro de um agente.
- Não garante que `fable` esteja habilitado na conta — se não estiver, T4 usa `opus`
  com revisão adicional.
- Não mede custo: ver a seção de métricas em `ESCALATION_POLICY.md`.
