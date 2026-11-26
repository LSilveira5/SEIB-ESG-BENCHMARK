# Protocolo de colaboração dos agentes

Vale para o `architect` e para todos os especialistas. Complementa o
[`CLAUDE.md`](../../CLAUDE.md); em caso de conflito, o `CLAUDE.md` prevalece.

Fluxo obrigatório:

```
INSPECT → PLAN → IMPLEMENT → TEST → REVIEW → REPORT
```

Tarefas somente de leitura (pesquisa, auditoria, revisão) percorrem o mesmo fluxo;
IMPLEMENT e TEST se reduzem à produção e à verificação do próprio entregável.

## INSPECT

- Ler os arquivos e módulos relevantes antes de opinar ou alterar.
- Consultar o `CLAUDE.md` e os ADRs em `docs/decisions/`.
- Consultar o que já está no registry antes de pesquisar de novo.
- Identificar dependências com outros agentes e arquivos.
- Não presumir comportamento não verificado: executar, ler ou citar a fonte.

## PLAN

Antes de implementar, declarar:

- Objetivo.
- Escopo (e o que fica fora).
- Arquivos envolvidos.
- Dependências.
- Riscos.
- Critérios de aceitação.
- Estratégia de teste.
- Especialistas necessários.

Para tarefas T1/T2 delegadas com escopo fechado, o plano pode ser de poucas linhas no
início do trabalho. Para T3/T4 o plano é apresentado ao `architect` (e ao usuário quando
envolver escopo, ADR aceito ou componente complexo) **antes** da implementação.

## IMPLEMENT

- Fazer o menor conjunto de alterações necessário.
- Preservar implementações existentes.
- Não modificar arquivos fora do escopo nem fora do próprio domínio
  ([`DELEGATION_MATRIX.md`](DELEGATION_MATRIX.md)).
- Não implementar funcionalidades não solicitadas.
- Respeitar contratos (schema do registry, layout de armazenamento) e ADRs. Mudança de
  contrato não é feita por conta própria: vira `Open Question`.

## TEST

- Executar os testes relevantes (`uv run pytest`, `uv run seib-registry validate`).
- Criar testes novos quando a alteração for relevante.
- Não apagar nem enfraquecer testes existentes.
- Registrar comandos exatos e resultados.

## REVIEW

- Revisar regressões e efeitos colaterais.
- Verificar integridade (schema, referências, proveniência).
- Alterações críticas — schema, contratos, metodologia, licenças, fim de fase — exigem
  revisão do `independent-auditor`, acionado pelo `architect`.
- Antes de uma auditoria o objeto é congelado (commit ou tag autorizados pelo usuário);
  ninguém altera os arquivos auditados enquanto ela ocorre. O relatório do auditor é
  preservado em `docs/audits/`, com os achados na forma em que foram entregues.

## REPORT

Entregar o handoff de [`HANDOFF_TEMPLATE.md`](HANDOFF_TEMPLATE.md).

## Regras transversais

1. **Evidência.** Afirmações factuais sobre fontes, licenças, APIs e cobertura citam URL
   e data de acesso. Sem evidência, o campo é `unknown` e a afirmação é hipótese.
2. **Domínio.** Cada arquivo tem um responsável. Dois agentes não escrevem no mesmo
   arquivo em paralelo.
3. **Contexto.** Quem delega envia objetivo, arquivos a ler, arquivos que pode alterar,
   critérios de aceitação e formato de retorno — não o histórico da conversa.
4. **Escalonamento.** Critérios e registro em [`ESCALATION_POLICY.md`](ESCALATION_POLICY.md).
   O agente não troca de modelo sozinho: devolve o handoff pedindo escalonamento.
5. **Usuário.** Mudança de escopo, de objetivo ou de ADR aceito depende do usuário.
6. **Ações destrutivas** (apagar dados, reescrever histórico git, sobrescrever bruto)
   são proibidas sem autorização explícita do usuário.
7. **Somente leitura é literal.** Em tarefa de pesquisa ou auditoria não se baixa
   arquivo (nem PDF de norma para um diretório temporário) sem autorização na delegação.
8. **Coleta.** Nenhum agente baixa em massa, raspa ou armazena dados de uma fonte sem
   que a permissão esteja registrada no Source Registry.
