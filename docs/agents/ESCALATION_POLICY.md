# Política de escalonamento e controle de custo

## Princípios

1. Não usar modelos caros para tarefas mecânicas.
2. Não usar modelos baratos para decisões metodológicas complexas.
3. Não enviar todo o histórico do projeto a cada agente.
4. Enviar apenas contexto, documentos e decisões relevantes — por referência a
   arquivos, não por cópia.
5. Não repetir pesquisas que já tenham evidências suficientes (consultar o registry e
   `docs/` primeiro).
6. Não criar subagentes redundantes.
7. Não executar em paralelo especialistas que compartilham arquivos.
8. `haiku` para triagem em grande volume.
9. `sonnet` como executor padrão de tarefas delimitadas.
10. `opus` para problemas técnicos e analíticos complexos.
11. `fable` reservado ao que justifica o custo adicional (classe T4).

Corolário: **delegar tem custo fixo** (o subagente reconstrói contexto). Tarefa que o
coordenador resolve em poucas chamadas não é delegada.

## Quando escalonar

- Duas tentativas fundamentadas falharam.
- Há contradição relevante entre fontes.
- Existe risco de corrupção ou perda de dados.
- A tarefa ultrapassa o domínio do especialista.
- Não é possível comprovar os critérios de aceitação.
- Há alteração de contratos ou decisões estruturais.
- A conclusão envolve premissas metodológicas relevantes ainda não validadas.

"Tentativa fundamentada" é uma abordagem distinta com hipótese declarada — repetir o
mesmo comando não conta.

## Para quem

| Situação | Destino |
|---|---|
| Limite de capacidade do modelo | Mesmo agente, modelo de escalonamento (`MODEL_ROUTING.md`) |
| Fora do domínio | `architect`, que redireciona pela `DELEGATION_MATRIX.md` |
| Conflito entre especialistas | `architect`; se metodológico e não resolvido, usuário |
| Risco a dados, contrato ou ADR aceito | `architect` → `independent-auditor` → usuário |
| Escopo, objetivos, custos, licença de dados | Usuário |

O mecanismo é sempre o mesmo: o agente **devolve** o handoff; quem delegou reinvoca. Um
subagente não muda o próprio modelo.

## Registro obrigatório de escalonamento

No handoff (fim de `Risks`) e em `MODEL_PERFORMANCE_LOG.md`:

```markdown
### Escalonamento
- Agente original:
- Modelo utilizado:
- Tarefa:
- Tentativas anteriores:
- Motivo do escalonamento:
- Modelo superior acionado:
- Resultado final:
```

## Métricas

Registrar, **quando a interface disponibilizar**: modelo utilizado, agente responsável,
tokens de entrada e saída, duração, tentativas, escalonamentos, resultado e necessidade
de retrabalho.

- Modelo, agente, tentativas, escalonamentos, resultado e retrabalho são sempre
  conhecidos por quem delega e devem ser registrados.
- Tokens e duração só são registrados se a plataforma os informar ao fim da execução
  do subagente. Caso contrário, o campo fica `n/d`.
- **É proibido estimar ou inventar** tokens, custo ou tempo.

## Limites de proteção

- No máximo um escalonamento de modelo por tarefa; se o modelo superior também falhar,
  a questão vai ao usuário com o histórico das tentativas.
- Uso de `fable` exige a justificativa T4 registrada no log.
- Paralelismo: no máximo um agente por arquivo; o `architect` confere a lista de
  arquivos de cada delegação antes de disparar.
