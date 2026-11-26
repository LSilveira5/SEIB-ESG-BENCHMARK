# Handoff — formato obrigatório

Todo agente encerra sua execução com exatamente estas nove seções, nesta ordem.
Nenhuma seção pode ser omitida.

```markdown
## Task
O que foi solicitado.

## Context
Estado relevante do projeto.

## Findings
O que foi descoberto durante a inspeção.

## Changes
O que foi alterado.

## Files Modified
Arquivos modificados.

## Tests
Testes executados e comandos exatos.

## Risks
Riscos identificados e dúvidas não resolvidas.

## Open Questions
Decisões que dependem do Architect ou do usuário.

## Recommended Next Agent
Especialista recomendado para continuar.
```

## Regras

- Sem alterações, declare explicitamente `Changes: (nenhuma)` e `Files Modified: (nenhuma)`.
- `Findings` vazio não significa que a inspeção não foi realizada: se nada foi
  encontrado, diga o que foi inspecionado.
- Em `Tests`, registre o comando exato e o resultado observado. Teste não executado é
  declarado como **não executado**, com o motivo.
- Em `Findings`, separe o que foi **verificado** (com fonte) do que é **hipótese**.
- Se houve escalonamento, acrescente ao fim de `Risks` o registro previsto em
  `ESCALATION_POLICY.md`.
- `Recommended Next Agent` usa o nome do arquivo do agente (ex.: `testing-qa`) ou
  `architect` quando a continuação depende de decisão.
