# Limitações e decisões pendentes

Atualizado em 2026-11-16, ao fim da primeira execução (Fases 0 e 1).

## Decisões que dependem do usuário

| ID | Decisão | Por que importa | Recomendação do Architect |
|---|---|---|---|
| D-01 | Fornecer os **120 indicadores candidatos** do SEIB (arquivo original) | Não havia nenhum arquivo da metodologia no diretório. A Fase 2 está bloqueada; a cobertura atual é por 28 temas provisórios | Enviar o arquivo como está; a importação preserva o original |
| D-02 | Confirmar os **termos do acesso à FactSet** (CFA Research Challenge): o que pode ser exportado, armazenado localmente, por quanto tempo, e se derivados podem ser publicados; e se há acesso ao Developer Portal/APIs | Define se e como o importador manual é construído. Hoje vale a leitura mais restritiva | Consultar o contrato/termos do programa; até lá nada da FactSet entra |
| D-03 | **PostgreSQL/PostGIS**: introduzir por etapas (3b e 4) ou já no início da Fase 3; instalação nativa ou contêiner | Custo operacional × fidelidade à lista original | Por etapas (ADR-0004) |
| D-04 | **Universo de comparação**: quais pares da B3 e quais operadores internacionais | Dimensiona entidades, fontes e cobertura | Definir antes da Fase 3 |
| D-05 | Versionar no git os manifestos de ingestão de dados **públicos**? | Reprodutibilidade × tamanho do repositório | Sim, apenas para fontes abertas |
| D-06 | Política de **backup** de `data/raw/` e `data/restricted/` | Não são recriáveis | Backup local cifrado; restrito conforme licença |
| D-07 | **Remoto e licença do repositório** (privado? qual licença?) | Condiciona ferramentas copyleft ou com restrição comercial (PyMuPDF/AGPL, pesos do Marker) | Privado, sem licença pública por ora; evitar AGPL até decidir |
| D-08 | Autorizar o **teste de viabilidade documental** (baixar relatórios públicos e instalar extratores em ambiente isolado) | Sem ele a escolha de extrator é teórica | Autorizar no início da Fase 3c |
| D-09 | **Ratificar os ADRs**: aceitos 0001, 0002, 0003, 0005, 0007; propostos 0004, 0006, 0008 | Arquitetura só é "aprovada" com o aceite | — |
| D-10 | Abordagem de **valuation** de referência (DCF, múltiplos, ambas) e horizonte histórico | Define as necessidades de dados financeiros (`FINANCIAL_TRANSMISSION.md`, Q1–Q3) | Decidir antes da Fase 5 |
| D-12 | **Bloqueio do auditor**: negar o shell ao `independent-auditor` (ele deixa de rodar testes e consultas) ou criar um hook que impeça escrita | Hoje a garantia de somente leitura é só instrução | Hook de bloqueio de escrita; até lá, manter como está |
| D-13 | **Regra de `confirmed`**: manter a exigência de evidência do dado da companhia (13 relações foram rebaixadas por isso) ou aceitar "fonte comprovada" como nível próprio | Define quanto da matriz aparece como confirmada | Manter a regra estrita e, na Fase 2, criar um nível intermediário se for útil |
| D-14 | **Termos do ISE B3** vedam usar o conteúdo para criar índices, dados derivados ou benchmarks sem autorização da B3 | O SEIB prevê benchmark B3 | Não usar conteúdo do ISE até avaliação jurídica |
| D-11 | Revisar a **taxonomia provisória** conforme `FRAMEWORK_REVIEW.md` agora, ou só ao importar os indicadores | Evita retrabalho na matriz | Só na Fase 2, junto com D-01 |

## Limitações do que foi entregue

### Registry
- **Verificação parcial.** Entradas `partially_verified` têm campos `unknown` ou
  apoiados em fonte secundária; a lista sai de
  `uv run seib-registry stats` e de cada campo `limitations`.
- **Termos de uso** de várias fontes não foram localizados: permissões de
  armazenamento e redistribuição ficam `unknown` e bloqueiam a coleta dessas fontes.
- **Quase nada está `confirmed`** (5 de 133 relações). Após a auditoria, relações que
  comprovavam a fonte mas não o dado da Smart Fit foram rebaixadas a `potential`.
  Nenhum dataset foi aberto para conferir a presença da companhia.
- **Relatório de sustentabilidade da Smart Fit**: catalogado só a partir da
  página-índice do RI; nenhum relatório foi lido.
- **Premissa regulatória alterada:** a obrigatoriedade do relatório de sustentabilidade
  pela Resolução CVM 193 foi revogada pela Resolução CVM 244 (29/05/2026); o regime é
  voluntário. Reverificado pelo auditor no texto consolidado.
- **ODbL** (CVM, BCB, Tesouro, OpenStreetMap) tem compartilhamento pela mesma licença
  para bases derivadas: precisa de decisão antes de combinar com dados restritos.
- **B3** proíbe coleta automatizada das cotações históricas em seu site.
- **Atividade de repositórios** reflete a API/páginas do GitHub em 2026-11-16. A API
  anônima atingiu o limite de requisições durante a pesquisa; para alguns repositórios
  os dados vieram de páginas de release e arquivos de licença (indicado em cada entrada).
- **Repositórios movidos**: alguns endereços do pedido redirecionam para outra
  organização; as entradas registram o endereço atual e o original.
- Os testes automatizados verificam **estrutura e regras**, não a veracidade do conteúdo.

### Coverage Matrix
- É **preliminar e por tema**, não por indicador.
- Um tema coberto não implica que todos os indicadores daquele tema o sejam.

### Arquitetura
- Bronze/Silver/Gold, contratos de observação e modelo de entidades são **propostas**
  não implementadas nem testadas.
- Nenhuma ferramenta da lista de investigação foi instalada ou executada; as
  avaliações são documentais.
- Python 3.12 foi escolhido por conservadorismo; compatibilidade pacote a pacote com
  versões mais novas não foi testada.

### Metodologia
- `FINANCIAL_TRANSMISSION.md` apoia-se em **resumos** de artigos, não em textos
  integrais; a evidência é de outros setores e mede associação, não causalidade.
- Nenhum número da Smart Fit ou de pares foi usado.

### Sistema multiagente
Ver [`agents/ACCEPTANCE_TEST_REPORT.md`](agents/ACCEPTANCE_TEST_REPORT.md) e a auditoria em
[`audits/2026-11-16-fases-0-1.md`](audits/2026-11-16-fases-0-1.md). As correções aplicadas
após a auditoria não foram reauditadas. A revisão de engenharia
([`architecture/PHASE0_ENGINEERING_REVIEW.md`](architecture/PHASE0_ENGINEERING_REVIEW.md))
lista dois pontos críticos no contrato de dados proposto, a resolver por ADR antes da Fase 3.

## Fora de escopo (deliberadamente não feito)

- Motor de scoring ESG, pesos e agregações.
- Pipelines de produção e conectores.
- Qualquer coleta de dados em volume, download de datasets ou criação de contas.
- Integração com APIs FactSet; automação da Workstation.
