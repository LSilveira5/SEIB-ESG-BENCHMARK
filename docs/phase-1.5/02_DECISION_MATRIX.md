# Matriz de decisões D-01 a D-14

Origem: [`../LIMITATIONS_AND_PENDING_DECISIONS.md`](../LIMITATIONS_AND_PENDING_DECISIONS.md).
**Nenhuma decisão foi tomada nesta fase.** A coluna "Recomendação" é a opinião do
Architect; a decisão é do usuário onde indicado.

Para leitura mais fácil, cada decisão tem uma linha em duas tabelas: a primeira com o
problema e as alternativas, a segunda com consequências, dependências e recomendação.

## Problema e alternativas

| ID | Problema que a decisão resolve | Alternativas |
|---|---|---|
| D-01 | A metodologia prevê 120 indicadores candidatos, mas nenhum arquivo foi fornecido; a matriz atual usa 28 temas provisórios criados pelo Architect | (a) Fornecer o arquivo original como está · (b) Fornecer por partes (um pilar primeiro) · (c) Adiar e continuar só com temas |
| D-02 | Não se conhecem os termos do acesso à plataforma de dados do CFA Research Challenge — nem está confirmado se é FactSet, LSEG ou ambas | (a) Obter os termos e responder ao inventário · (b) Tratar a plataforma como inutilizável no SEIB · (c) Usar só para conferência visual, sem exportar nada |
| D-03 | Quando e como introduzir PostgreSQL e PostGIS, previstos na Fase 3 | (a) Por etapas: Parquet+DuckDB, depois PostgreSQL, depois PostGIS · (b) Tudo no início da Fase 3 · (c) Só DuckDB, inclusive espacial. Instalação: nativa ou contêiner (Docker está instalado na máquina) |
| D-04 | Não há universo de comparação definido; sem ele não se dimensionam entidades, fontes nem o que significa "benchmark" | (a) Aprovar a proposta de [`06_COMPARISON_UNIVERSE.md`](06_COMPARISON_UNIVERSE.md) · (b) Só operadores de academias · (c) Só B3 · (d) Definir outro conjunto |
| D-05 | Manifestos de ingestão de dados públicos: versionar no git ou não | (a) Versionar os de fontes abertas · (b) Não versionar nenhum · (c) Versionar todos, inclusive de dado restrito |
| D-06 | `data/raw/` e `data/restricted/` não são recriáveis e não têm backup | (a) Backup local cifrado em disco externo · (b) Nuvem pessoal · (c) Sem backup |
| D-07 | O repositório não tem remoto nem licença definida | (a) Privado, sem licença pública · (b) Privado com licença interna · (c) Público com licença aberta |
| D-08 | Escolha do extrator de PDF é teórica; testar exige baixar relatórios públicos e instalar ferramentas | (a) Autorizar o teste em ambiente isolado · (b) Adiar para a Fase 3c · (c) Não usar extração automática |
| D-09 | Cinco ADRs estão "aceitos provisoriamente" e três "propostos" | (a) Ratificar conforme [`03_ADR_REVIEW.md`](03_ADR_REVIEW.md) · (b) Ratificar só os que não precisam de emenda · (c) Reabrir algum |
| D-10 | Abordagem de valuation de referência e horizonte histórico | (a) Fluxo de caixa descontado · (b) Múltiplos · (c) Ambas |
| D-11 | A revisão do `esg-specialist` propõe mudar a taxonomia de temas | (a) Rever na Fase 2, com os indicadores em mãos · (b) Rever agora · (c) Manter como está |
| D-12 | O auditor é "somente leitura" apenas por instrução | (a) Camadas: árvore isolada + bloqueio por gancho + verificação de integridade · (b) Negar o shell ao auditor · (c) Manter como está |
| D-13 | Regra para classificar uma relação como confirmada | (a) Regra estrita: empresa, indicador, período e granularidade (pedida nesta fase) · (b) Nível intermediário "fonte comprovada" · (c) Regra anterior, por tema |
| D-14 | Os termos de uso do ISE B3 vedam usar o conteúdo para criar índices, dados derivados ou benchmarks sem autorização da B3 | (a) Não usar conteúdo do ISE · (b) Pedir autorização à B3 · (c) Usar apenas o fato público de a companhia integrar ou não a carteira |

## Consequências, dependências e recomendação

| ID | Consequências técnicas e metodológicas | Dependências | Recomendação fundamentada | Aprovação do usuário | Se for adiada |
|---|---|---|---|---|---|
| D-01 | Define o Data Dictionary, a taxonomia definitiva e toda a matriz por indicador. Sem o arquivo, qualquer lista seria inventada | Nenhuma | **(a)**. O arquivo original é preservado sem alteração; lacunas de definição voltam ao usuário em vez de serem preenchidas | **Sim — só o usuário tem o arquivo** | A Fase 2 não começa |
| D-02 | Determina se existe importador manual, zona restrita, regra de retenção e se ratings de provedores podem entrar no benchmark | Documentos do programa | **(a)**, respondendo ao inventário de [`07_FACTSET_LSEG_PERMISSIONS.md`](07_FACTSET_LSEG_PERMISSIONS.md). Até lá vale a leitura mais restritiva | **Sim** | Fase 2 segue; o importador da Fase 3 e o benchmark de ratings ficam parados |
| D-03 | (a) menos peças no começo, mas duas fontes de verdade a partir da etapa 3b. (b) fiel à lista original, com custo operacional antes de haver dado. (c) mais simples, sem integridade relacional nem SIG maduro | Contrato de dados; D-04 | **(a)**, com contêiner quando o PostgreSQL entrar. A revisão de engenharia considerou a sequência adequada. A alternativa (c) não foi avaliada a fundo | **Sim** | Não afeta a Fase 2; bloqueia o aceite do ADR-0004 |
| D-04 | Define entidades, perímetros, moedas, padrões contábeis e quais fontes estrangeiras catalogar | Fatos da pesquisa de pares | Ver recomendação em `06_COMPARISON_UNIVERSE.md`: dois níveis — operadores de academias e referência B3 — sem presumir comparabilidade | **Sim** | A matriz da Fase 2 fica restrita à Smart Fit; o benchmark não avança |
| D-05 | (a) dá reprodutibilidade sem expor nada restrito. (c) arriscaria vazar metadados de dado licenciado | ADR-0004 | **(a)** | Sim, na aprovação do ADR-0004 | Nenhum efeito antes da Fase 3 |
| D-06 | Sem backup, perda de disco apaga documentos que podem ter saído do ar. Backup de dado restrito precisa respeitar a licença | D-02 | **(a)**, com dado restrito só se a licença permitir cópia | **Sim** | Sem efeito até haver dado; depois, risco de perda |
| D-07 | A licença decide se ferramentas AGPL (PyMuPDF) ou com restrição comercial (pesos do Marker) são utilizáveis. Um remoto público exporia o histórico, inclusive o e-mail institucional dos commits | Nenhuma | **(a)**. Evitar dependências AGPL enquanto não houver decisão | **Sim** | Trava a escolha de extrator; o repositório segue só local |
| D-08 | Sem teste, a recomendação de extrator continua não verificada para PDFs em português | D-07 | **(a)**, com lista fechada de documentos públicos e ambiente separado do projeto | **Sim** — envolve baixar arquivos e instalar software | Fase 2 pode começar; `confirmed` para dados em PDF fica fora de alcance |
| D-09 | Um ADR ratificado só muda por novo ADR aprovado. Ratificar com emendas pendentes cria retrabalho | [`03_ADR_REVIEW.md`](03_ADR_REVIEW.md) | **(b)**: ratificar 0001, 0002 e 0008 agora; 0003, 0005 e 0007 após as emendas; 0004 e 0006 após o contrato de dados e D-04 | **Sim** | A arquitetura permanece "provisória", sem proteção formal |
| D-10 | Define quais dados financeiros a plataforma precisa e com que histórico | `FINANCIAL_TRANSMISSION.md` | **(c)**, adiando a escolha do horizonte para quando houver dados | **Sim** | Sem efeito antes da Fase 5 |
| D-11 | Mudar agora obrigaria a refazer 133 relações que serão refeitas de qualquer forma na Fase 2 | D-01 | **(a)** | Sim, junto com a Fase 2 | Nenhum prejuízo; é a opção recomendada |
| D-12 | (a) preserva testes e inspeções e torna qualquer escrita impossível no projeto ou detectável. (b) é o bloqueio mais forte, mas o auditor deixa de rodar testes. (c) mantém o risco | Reinício da sessão para testar | **(a)**, detalhada em [`05_MULTIAGENT_VALIDATION.md`](05_MULTIAGENT_VALIDATION.md). Implementar só após aprovação | **Sim** | A independência do auditor continua dependendo de disciplina |
| D-13 | (a) reduz muito o número de confirmadas e exige abrir cada fonte; é a única que impede confirmação por inferência. (b) dá uma visão intermediária útil, ao custo de mais uma classe | D-01; ADR-0012 proposto | **(a)**, que é a regra que você estabeleceu nesta fase. Se a matriz ficar pouco informativa, acrescentar (b) como atributo, não como classe | Já indicada pelo usuário; falta formalizar no ADR | A matriz por indicador não pode ser construída |
| D-14 | Afeta o "Benchmark B3" da metodologia. Usar o questionário ou os scores do ISE sem autorização pode violar os termos | Avaliação jurídica | **(c)** agora, **(b)** se o ISE for importante para a metodologia. Não é parecer jurídico | **Sim** | O benchmark B3 precisa ser desenhado sem o ISE |

## Ordem sugerida para decidir

1. **D-01** — destrava a Fase 2.
2. **D-13** e **D-11** — definem como a Fase 2 trabalha.
3. **D-09** e **D-12** — fecham a Fase 1.5.
4. **D-04** — amplia a matriz além da Smart Fit.
5. **D-02**, **D-07**, **D-08** — condicionam a Fase 3.
6. **D-03**, **D-05**, **D-06**, **D-10**, **D-14** — podem esperar o início da Fase 3 ou da 5.
