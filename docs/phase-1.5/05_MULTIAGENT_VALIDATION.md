# Relatório de validação do sistema multiagente

Data: 2026-11-16. Complementa
[`../agents/ACCEPTANCE_TEST_REPORT.md`](../agents/ACCEPTANCE_TEST_REPORT.md).

## Resumo

- A configuração dos nove agentes está **correta no que é verificável sem executá-los**.
- **Os testes de delegação nativa não foram feitos**: a sessão não foi reiniciada, e os
  tipos de agente do projeto continuam indisponíveis nela. Isso é uma pendência desta
  fase, não um resultado.
- Três delegações reais foram feitas pelo caminho alternativo (agente genérico que lê o
  arquivo do papel), incluindo a primeira execução em `haiku`.
- O bloqueio de escrita do auditor tem uma proposta; **nada foi implementado**.

## Por que os agentes nativos não carregaram

A tentativa de delegar a `independent-auditor`, `research` e `testing-qa` foi recusada
("Agent type not found") nesta fase, como na anterior. A documentação oficial explica
(<https://code.claude.com/docs/en/sub-agents>, lida em 2026-11-16): o Claude Code
observa `.claude/agents/` e carrega alterações em segundos, sem reinício — **mas só em
pastas que já existiam quando a sessão começou**. Nesta sessão a pasta foi criada
depois do início; é exatamente o caso em que a documentação manda reiniciar.

Consequência prática: depois de um único reinício, edições posteriores nos arquivos dos
agentes passam a valer sem novo reinício.

## Verificação item a item

| Item | Como foi verificado | Resultado |
|---|---|---|
| Frontmatter | Teste automatizado: nome, descrição, modelo; campos usados (`name`, `description`, `model`, `color`, `disallowedTools`) constam da referência oficial | Correto |
| Modelo configurado | Teste automatizado contra `config/model_routing.yaml`; apelidos `sonnet`, `opus`, `haiku`, `fable` constam da documentação | Correto. Executados na prática: `sonnet`, `opus` e, nesta fase, `haiku`. **`fable` nunca foi executado em subagente** |
| Ferramentas permitidas | Leitura dos arquivos: oito agentes herdam todas as ferramentas; o auditor nega as de edição | Correto como escrito; **não exercitado** — o frontmatter só vale em execução nativa. O auditor confirmou que, no caminho alternativo, tinha todas as ferramentas de escrita |
| Roteamento | `uv run seib-agents check` | Consistente |
| Handoff | Três delegações desta fase | As nove seções vieram nas três. Um agente gravou o handoff também dentro do arquivo que produziu, o que não foi pedido |
| Escalonamento | — | **Nunca exercitado**: nenhuma tarefa precisou de modelo superior. O procedimento existe só no papel |
| Registro de desempenho | Leitura do registro | Onze execuções da fase anterior registradas com os totais informados pela plataforma; três desta fase acrescentadas |
| Capacidade de executar testes | Delegação em `haiku` ao papel `testing-qa`; reauditoria em `opus` | Ambos executaram `pytest`, a validação do catálogo e a checagem de roteamento, com resultados idênticos aos do coordenador |

## Delegações reais desta fase

| Papel | Modelo | Tarefa | Classe | Resultado | Tokens | Tempo |
|---|---|---|---|---|---|---|
| `testing-qa` | haiku | Rodar três comandos e conferir a árvore de trabalho | T1 | Aceito; não alterou arquivos | 72.351 | 20 s |
| `independent-auditor` | opus | Rever as correções pós-auditoria | T3 | Aceito; 11 achados, 4 importantes; não alterou arquivos | 142.167 | 251 s |
| `research` | sonnet | Fatos do universo de comparação | T2 | Aceito com ressalvas: muitos itens não verificados; arquivo acima do tamanho pedido | 145.255 | 250 s |

Observações:

- A passagem de modelo por invocação funcionou para baixo (`haiku` num papel cujo padrão
  é `sonnet`), que é o mecanismo previsto para tarefas mecânicas.
- A regra "somente leitura é literal" foi obedecida pelos três quanto a baixar
  arquivos; a ferramenta de leitura de páginas, porém, guarda por conta própria cópias
  de PDFs numa pasta da sessão. Isso é comportamento da ferramenta, fora do controle
  do agente.

## Testes nativos a executar depois do reinício

Roteiro proposto; cada item tem critério objetivo.

| # | Teste | Critério de aprovação |
|---|---|---|
| N1 | Delegar uma tarefa de leitura a cada um dos nove tipos, pelo nome | Nenhuma recusa "tipo não encontrado" |
| N2 | Perguntar a cada agente se as instruções do papel já estavam no contexto ao iniciar | Sim, sem ler o arquivo |
| N3 | Conferir o modelo de cada execução contra o roteamento | Coincide, onde a plataforma informar |
| N4 | Pedir ao auditor a lista de ferramentas disponíveis | As de edição ausentes |
| N5 | Delegar ao `testing-qa` a suíte completa | Mesmos resultados do coordenador |
| N6 | Reinvocar um agente com modelo superior e registrar o escalonamento | Registro completo conforme a política |
| N7 | Uma delegação em `fable` | Executa, ou falha com mensagem clara de indisponibilidade |
| N8 | Iniciar a sessão com `claude --agent architect` | O coordenador assume o papel sem delegação aninhada |
| N9 | Após aprovado e implementado o bloqueio do auditor: tentativa controlada de escrita num arquivo de teste | Bloqueada ou detectada; testes continuam executáveis |

## Bloqueio de escrita do auditor — proposta (D-12)

**Não implementado.** Objetivo: o auditor continua executando testes e inspeções, e não
consegue alterar o projeto.

### O que a documentação permite

Verificado em 2026-11-16 na referência de subagentes:

| Mecanismo | O que faz | Limite |
|---|---|---|
| `disallowedTools` | Remove a ferramenta inteira | Um padrão como `Bash(git push *)` remove **todo** o shell, não só o comando |
| `isolation: worktree` | O subagente roda numa cópia temporária do repositório; seus comandos de shell executam dentro dela; comando cujo diretório de trabalho resolva para o repositório principal falha; redirecionar o git para o principal é bloqueado | A cópia parte do ramo padrão, não das alterações não commitadas. Para PowerShell só há a checagem do diretório de trabalho |
| Gancho `PreToolUse` no arquivo do agente | Um script inspeciona cada comando e pode bloqueá-lo com código de saída 2 (há exemplo oficial de agente só de consulta) | Reconhecimento por padrão de texto: não é hermético contra um shell |
| Regras de negação em configurações | Bloqueiam comandos específicos | Valem para a sessão inteira e para todos os subagentes |

### Alternativas

| | Proposta | Preserva testes? | Força do bloqueio | Custo |
|---|---|---|---|---|
| A | **Camadas**: (1) cópia isolada; (2) gancho que nega ferramentas de edição e comandos de shell com escrita fora da cópia; (3) verificação de integridade antes e depois | Sim | Alta para o projeto: a escrita cai numa cópia descartável; o que escapar é detectado | Um script de gancho; ambiente Python refeito na cópia a cada auditoria |
| B | Negar o shell ao auditor | **Não** — ele deixa de rodar testes e de consultar o git | Máxima | Nenhum; mas contraria o objetivo |
| C | Só o gancho | Sim | Média: depende de padrões de texto | Um script |
| D | Só verificação de integridade | Sim | Não impede, apenas detecta | Mínimo |
| E | Manter como está | Sim | Nenhuma além da instrução | Nenhum |

### Recomendação: alternativa A

1. **Cópia isolada.** Combina com a regra já adotada de congelar o objeto antes de
   auditar: o auditor passa a ver exatamente o que está commitado. Qualquer arquivo que
   ele crie fica na cópia, que é descartada.
2. **Gancho de bloqueio** no arquivo do agente, para as ferramentas de edição, de
   caderno e de shell — e uma lista fechada de ferramentas, para excluir conectores
   capazes de criar arquivos fora da máquina.
3. **Verificação de integridade** pelo coordenador: identificador do commit e estado da
   árvore antes e depois. Como o objeto auditado está commitado, qualquer alteração é
   detectável e reversível.

O que a proposta **não** garante: um bloqueio absoluto contra um shell usado de má-fé
com caminhos absolutos. A garantia efetiva é isolamento mais detecção — e isso deve
ficar dito no ADR.

Pontos a confirmar na implementação, porque não foram testados: se a lista fechada de
ferramentas convive com ferramentas carregadas sob demanda (leitura de páginas); o
custo de refazer o ambiente na cópia; e o comportamento do gancho no Windows.

### Plano, após aprovação

1. Emenda ao ADR-0007 com o mecanismo e seus limites.
2. Script do gancho e alteração do arquivo do auditor.
3. Testes automatizados do script com comandos sintéticos.
4. Teste N9 em sessão reiniciada.
5. Registro do resultado no relatório de aceitação.

## Limitações que continuam válidas

- Independência de papel e de contexto, não de modelo: auditor e autores são da mesma
  família.
- O coordenador define o escopo da auditoria e consolida os achados. Mitigação em uso:
  o relatório do auditor é preservado na íntegra do conteúdo.
- A plataforma informa total de tokens e duração por subagente; não informa custo nem
  separa entrada de saída. Nada foi estimado.
- O coordenador rodou como conversa principal; o arquivo `architect.md` nunca foi
  exercitado.
