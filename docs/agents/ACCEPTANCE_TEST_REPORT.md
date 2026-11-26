# Relatório dos testes de aceitação do sistema multiagente

Execução de 2026-11-16. "Automatizado" = coberto por `uv run pytest`
(`tests/test_agents_and_repo.py`); "Prático" = observado em delegações reais.

## Resultado

| # | Teste | Como foi verificado | Resultado |
|---|---|---|---|
| 1 | Os nove agentes existem | Automatizado | **Passa** |
| 2 | Todos têm instruções específicas | Automatizado (seções obrigatórias; regras especiais distintas entre si) | **Passa** |
| 3 | Modelos configurados são aceitos pelo Claude Code | Documentação oficial + automatizado (apenas aliases documentados) + prático: `sonnet` e `opus` executaram | **Passa com ressalva** — `fable` é aceito segundo a documentação, mas nenhum subagente foi executado com ele |
| 4 | O Architect identifica o especialista correto | Prático: 11 delegações roteadas pela matriz; nenhuma devolvida por domínio errado | **Passa com ressalva** — o Architect atuou como sessão principal; o arquivo `architect.md` não foi exercitado como agente |
| 5 | Handoff padronizado | Automatizado (modelo) + prático: os 11 handoffs trouxeram as nove seções | **Passa** |
| 6 | Regras de conflito e escalonamento | Automatizado (existência) + prático: arquivos disjuntos em paralelo, sem sobrescrita | **Passa com ressalva** — nenhum escalonamento de modelo ocorreu, logo o procedimento não foi exercitado |
| 7 | Independência do auditor | Automatizado (ferramentas de escrita negadas) + prático: auditor não alterou arquivos e apontou falhas do próprio Architect | **Passa com ressalva** — ver limitações 3 e 4 |
| 8 | `CLAUDE.md` referencia os documentos corretos | Automatizado (referências e links resolvem) | **Passa** |
| 9 | Agentes sem instruções contraditórias | Revisão do auditor (parcial: 2 de 9 arquivos lidos por inteiro) | **Não comprovado integralmente** — um ponto ambíguo encontrado e corrigido (modo de execução do Architect) |
| 10 | Tarefa experimental de catalogação de fontes | Prático: 8 delegações de catalogação → 78 fontes, 27 repositórios, 133 relações | **Passa** |
| 11 | Consolidação sem perda de contexto | Prático: resultados gravados em `registry/` e `docs/`; validação e 143 testes passam; QA e auditoria trabalharam só a partir dos arquivos | **Passa com ressalva** — a consolidação exigiu correções (ver abaixo) |
| 12 | Limitações registradas | Este documento | **Passa** |

## O que a prática mostrou

- **Paralelismo por arquivo funciona**, mas um arquivo YAML inválido de um agente quebrou
  a validação de todos os outros até ser corrigido: a validação é global.
- **Dois subagentes baixaram PDFs** de normas para leitura, apesar da instrução de só
  leitura. Ficaram fora do repositório, mas a instrução não bastou.
- **Classificação otimista:** 13 das 18 relações `confirmed` foram rebaixadas após a
  auditoria; a regra estava escrita e ainda assim foi aplicada com folga.
- **Lacuna de pesquisa relevante:** o relatório de sustentabilidade da Smart Fit só foi
  encontrado pelo auditor.
- **Acesso automatizado bloqueado** (HTTP 403/404) em muitos sites oficiais limitou a
  verificação: 85 das 105 entradas são `partially_verified` ou `unverified`.
- **Limite de uso da conta** interrompeu três agentes no meio; foram retomados do ponto
  em que pararam, sem perda.

## Limitações de compatibilidade identificadas

1. **Agentes criados no meio da sessão não são carregados.** A ferramenta de delegação
   recusou `research`, `esg-specialist` etc. ("Agent type not found"). Os arquivos em
   `.claude/agents/` passam a valer como tipos de agente **após reiniciar a sessão**.
   Nesta execução os especialistas rodaram por um agente genérico instruído a ler o
   arquivo do papel, com o modelo passado por invocação. Consequência: o frontmatter
   (`model`, `disallowedTools`) **não foi exercitado de fato**. Repetir os testes 3, 4 e 7
   em sessão nova.
2. **Não há troca de modelo em execução.** O escalonamento é reinvocação por quem delega.
3. **O auditor é somente leitura por instrução, não por bloqueio.** `disallowedTools`
   remove Write/Edit; o shell continua disponível e pode gravar arquivos. Bloqueio real
   exige negar o shell (o auditor deixa de rodar testes) ou um hook — decisão D-12.
4. **Independência limitada.** Auditor e autores são modelos da mesma família; quem
   coordena define o escopo da auditoria e consolida os achados. Mitigação adotada: o
   relatório do auditor é preservado em `docs/audits/`.
5. **Objeto auditado não congelado.** O Architect alterou arquivos durante a auditoria.
   O protocolo passa a exigir snapshot antes de auditar.
6. **Métricas:** a plataforma informa total de tokens, número de chamadas de ferramenta
   e duração por subagente. Não informa entrada × saída nem custo; nada foi estimado.
   Duração de agentes interrompidos e retomados não é confiável.
7. **Disponibilidade de `fable`** depende da conta e de política; não é testável aqui.
8. **Aninhamento:** se o Architect rodar como subagente, os especialistas consomem
   níveis do limite de aninhamento. Recomenda-se o Architect como sessão principal.
9. **Ferramentas de pesquisa** resumem as páginas com um modelo auxiliar; pontos de
   licença devem ser reconfirmados por uma pessoa antes de autorizar coleta.

## Comandos executados (estado final)

| Comando | Resultado |
|---|---|
| `uv run pytest` | 143 aprovados, 1 falha esperada (xfail estrito, documentada) |
| `uv run seib-registry validate` | OK: 78 fontes, 27 repositórios, 28 temas, 133 relações |
| `uv run seib-agents check` | Roteamento consistente |

A falha esperada: pares (fonte, tema) declarados em `related_indicators` sem relação na
matriz — pendência mantida até a Fase 2, quando a matriz é refeita por indicador.

## Não executado

- Delegação usando os tipos de agente nativos (limitação 1).
- Qualquer subagente em `fable` ou `haiku`.
- Um escalonamento de modelo real.
- Reauditoria das correções aplicadas após a auditoria.
