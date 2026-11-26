# SEIB — benchmark ESG quantitativo para academias de ginástica

Plataforma de dados e motor de pontuação ESG que compara a Smart Fit com pares globais do setor de
academias, com cada número rastreável até documento, página e trecho.

![Python 3.12](https://img.shields.io/badge/python-3.12-blue) ![Licença MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-green)

> **English summary.** SEIB (Smart Fit ESG Institutional Benchmark) is a local-first data platform and
> scoring engine that ranks Smart Fit against listed fitness-club peers (Basic-Fit, The Gym Group, SATS,
> Planet Fitness, Viva Leisure) on Environmental, Social and Governance indicators taken from public
> company reports. Every value keeps its source document, page and excerpt; missing disclosure is never
> scored as zero; reported, calculated, estimated and AI-extracted values are stored apart. The engine
> scores 25 units with peer percentiles, aggregates them into pillar and ESG scores with explicit
> confidence grades, and runs a sensitivity suite. Built in Python (polars, DuckDB, pydantic, Parquet)
> and developed with a team of Claude Code subagents under a written protocol with independent audits.
> Academic project; not investment advice.

## Problema e motivação

Ratings ESG de provedores comerciais divergem muito entre si, raramente mostram o dado por trás da nota
e cobrem mal empresas médias de mercados emergentes. A pergunta do projeto é: **usando só o que as
empresas publicam, como a Smart Fit se compara aos pares do setor em ESG, e quão firme é essa
conclusão?**

O projeto nasceu da análise ESG da Smart Fit (SMFT3) feita para o CFA Institute Research Challenge
2026–2027. A exigência era que cada afirmação pudesse ser conferida: de onde veio o número, como foi
calculado e o que muda se uma escolha de método mudar.

## Metodologia

**Fontes.** Relatórios anuais e de sustentabilidade, formulários regulatórios (CVM, SEC), proxy
statements e dados abertos da B3, todos públicos. Nenhuma nota de provedor comercial entra no cálculo.

**Armazenamento com proveniência (Bronze → Silver → Gold).** Os documentos originais ficam intactos.
Cada valor extraído vira uma observação em Silver (Parquet, só acréscimo) com fonte, documento, página,
trecho, data de coleta e natureza do dado: reportado, calculado, estimado ou extraído por IA. Correções
viram novas versões, nunca sobrescrita. Contrato de dados:
[`docs/phase-2/01_DATA_CONTRACT_V1.md`](docs/phase-2/01_DATA_CONTRACT_V1.md).

**Harmonização.** Antes de comparar, cada célula passa por uma tabela versionada
([`config/scoring/harmonized_inputs_v0.11.yaml`](config/scoring/harmonized_inputs_v0.11.yaml)) que
decide se o valor é comparável: mesmo perímetro, mesmo denominador, mesma definição. O que não é
comparável fica fora, com o motivo escrito.

**Construção da nota (método v0.3.1).**

| Etapa | Regra |
|---|---|
| Unidades | 25 unidades em 12 temas: 8 ambientais, 8 sociais, 9 de governança. Indicadores quantitativos (intensidade de energia, rotatividade, independência do conselho etc.) e rubricas de gestão com níveis definidos |
| Normalização | Percentil por posto médio entre os pares de referência (0–100), com sentido "maior é melhor" ou "menor é melhor" por indicador. Sem winsorização: com até 7 pares, o posto já neutraliza extremos |
| Publicação do indicador | Pleno com 4 ou mais pares com dado; indicativo com 3; abaixo disso, só exibido |
| Pilar | Média ponderada das unidades com nota; tema sem dado comparável não é avaliado e seu peso vai para os demais |
| Ausência | Nunca vira zero: a empresa fica sem nota no indicador, e a cobertura baixa reduz o grau de confiança |
| Nota ESG | Ambiental 25%, Social 40%, Governança 35% (julgamento da equipe pela materialidade do setor: custo de pessoal pesa mais que energia). Ranking principal só com os três pilares avaliados |
| Confiança | Alta, média ou baixa, por regras explícitas de cobertura, número de temas e peso de valores frágeis (limites, estimativas, proxies) |
| Sensibilidade | Bateria de cenários: pesos alternativos, exclusão de indicadores, regras de proxy, leituras alternativas de dados ambíguos |

Especificação completa: [`docs/methodology/SCORING_METHOD_V0.3.md`](docs/methodology/SCORING_METHOD_V0.3.md).
Uma comparação nacional separada posiciona a Smart Fit entre empresas da B3 com dados do Formulário de
Referência da CVM, sem misturar com o grupo de academias.

## Arquitetura de subagentes

O projeto foi desenvolvido no Claude Code com nove subagentes definidos em
[`.claude/agents/`](.claude/agents/) e coordenados por um protocolo escrito
([`docs/agents/AGENT_PROTOCOL.md`](docs/agents/AGENT_PROTOCOL.md)): cada tarefa segue
INSPECT → PLAN → IMPLEMENT → TEST → REVIEW → REPORT e termina num handoff padronizado.

Os agentes são ferramentas de desenvolvimento, não um serviço em execução: **o código Python não chama a
API da Anthropic** e roda sem chave nenhuma. O que os agentes produziram (código, configuração,
auditorias, decisões) está versionado aqui.

```mermaid
flowchart TD
    U[Usuário] --> A[architect<br/>coordenação]
    A --> DE[data-engineer<br/>armazenamento e pipelines]
    A --> R[research<br/>fontes e licenças]
    A --> ES[esg-specialist<br/>indicadores e método]
    A --> FA[financial-analyst<br/>materialidade financeira]
    A --> DI[document-intelligence<br/>extração com evidência]
    A --> GC[geospatial-climate<br/>risco físico]
    A --> QA[testing-qa<br/>testes e validação]
    DE & ES & DI & QA --> IA[independent-auditor<br/>revisão somente leitura]
    IA --> A
```

| Agente | Papel | Modelo padrão | Escalonamento |
|---|---|---|---|
| architect | Decompõe a tarefa, escolhe especialistas, consolida e decide o que vai ao usuário | Opus | Fable |
| data-engineer | Contrato de dados, Silver/Gold, pipelines, linhagem | Opus | Fable |
| esg-specialist | Frameworks (GRI, SASB, ISSB), indicadores, materialidade, método de nota | Opus | Fable |
| financial-analyst | Materialidade financeira dos temas ESG | Opus | Fable |
| independent-auditor | Auditoria independente, somente leitura, nunca do próprio trabalho | Opus | Fable |
| research | Catálogo de fontes, licenças e cobertura | Sonnet | Opus |
| document-intelligence | Extração de tabelas e trechos com página | Sonnet (triagem: Haiku) | Opus |
| geospatial-climate | Fontes territoriais e de risco físico | Sonnet | Opus |
| testing-qa | Testes, validação de schema e regressão | Sonnet | Opus |

O critério: tarefas que mudam método ou contrato de dados, ou que exigem julgamento, ficam com o modelo
mais forte; busca, extração e testes repetitivos vão para modelos mais rápidos e baratos. O
escalonamento é manual, feito por quem delega. A tabela vem de uma fonte única,
[`config/model_routing.yaml`](config/model_routing.yaml), e `uv run seib-agents check` falha se as
definições dos agentes divergirem dela. Auditorias independentes estão em [`docs/audits/`](docs/audits/)
e as decisões de arquitetura em [`docs/decisions/`](docs/decisions/).

## Resultados

Resultado **preliminar** do motor 0.13.0, configuração 0.14.0, exercício 2025, gerado em 2026-11-19.
As figuras são desenhadas por [`scripts/make_readme_figures.py`](scripts/make_readme_figures.py) a
partir das tabelas gravadas pelo motor; nenhum número foi digitado à mão.

![Ranking ESG 2025](docs/img/esg_ranking_2025.png)

| Empresa | Nota ESG | Posição | Ambiental | Social | Governança |
|---|---|---|---|---|---|
| SATS | 52,12 | 1ª de 4 | 52,08 | 50,00 | 54,57 |
| The Gym Group | 51,19 | 2ª | 68,75 | 35,42 | 56,68 |
| Basic-Fit | 33,74 | 3ª | 47,92 | 12,50 | 47,90 |
| **Smart Fit** | **23,72** | **4ª** | 39,58 | 24,98 | 10,94 |
| Planet Fitness | fora do ranking | — | 0,00 | sem nota | 49,06 |
| Viva Leisure | fora do ranking | — | sem nota | 8,33 | 45,54 |

![Notas por pilar 2025](docs/img/pillars_2025.png)

Leitura:

- A Smart Fit fica em último entre as quatro empresas com os três pilares avaliados. A maior distância
  está na Governança (10,94, a menor das seis): menor independência do conselho (37,5%), menor fatia de
  mulheres no conselho (12,5%) e nenhum incentivo ligado a metas ESG na remuneração, segundo os
  documentos de 2025.
- As notas são **relativas**: medem posição entre pares (percentil), não um nível absoluto de qualidade
  ESG. Uma nota 23,7 não significa "23,7% de desempenho".
- Planet Fitness e Viva Leisure ficam fora do ranking principal porque um pilar não tem dados
  comparáveis suficientes; ausência de divulgação não foi tratada como desempenho ruim.
- As quatro notas do ranking são de nível indicativo e confiança média: o grupo é pequeno e vários
  indicadores têm de 3 a 5 pares com dado.

## Como rodar

Requer Python 3.12 e [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/LSilveira5/SEIB-ESG-BENCHMARK.git
cd SEIB-ESG-BENCHMARK
uv sync
```

Variáveis de ambiente são opcionais (veja [`.env.example`](.env.example)): `SEIB_DATA_DIR` aponta para a
pasta de dados e `SEIB_REGISTRY_DIR` para o catálogo. Nenhuma chave de API é necessária.

O que roda direto do clone:

```bash
uv run pytest                    # suíte de testes
uv run seib-registry validate    # valida o catálogo de fontes, indicadores e entidades
uv run seib-registry list --category climate --cost free
uv run seib-registry show cvm-fre
uv run seib-agents check         # confere o roteamento de modelos dos subagentes
```

Exemplo de saída:

```text
$ uv run seib-registry validate
OK: 188 fontes, 27 repositórios, 28 temas, 133 relações de cobertura, 120 indicadores, 46 métricas FIN/CTX, 62 entidades.
```

**Motor de nota.** `uv run seib-score` lê a base Silver em `data/`, que não está no repositório (2,3 GB
de documentos e observações, parte deles de uso restrito). Sem ela, os testes que dependem dos dados
reais aparecem como `skipped`, e `seib-score` para com código 2, listando os insumos da tabela
harmonizada que não encontrou: é o comportamento esperado, o motor não calcula nota sem a evidência. Para reconstruir a base, os documentos públicos listados no catálogo
(`registry/sources/`) precisam ser baixados e ingeridos com `uv run seib-data ingest`; o protocolo de
coleta está em [`docs/phase-2/02_COLLECTION_PROTOCOL.md`](docs/phase-2/02_COLLECTION_PROTOCOL.md). Com a
base presente:

```bash
uv run seib-score --export-dir exports/ciclo2      # notas, ranking, matriz e dashboard_data.json
uv run seib-dashboard --data exports/ciclo2/dashboard_data.json --out exports/ciclo2/dashboard
```

Sem uv: `pip install -r requirements.txt` (versões fixadas, exportadas do `uv.lock`) e `pip install -e .`.

## Estrutura do repositório

```text
.
├── src/seib/
│   ├── registry/     catálogo de fontes, indicadores e entidades (schema pydantic + CLI)
│   ├── pipeline/     ingestão, validação, Silver em Parquet, cálculos e derivações com linhagem
│   ├── scoring/      motor de nota: harmonização, normalização, pilares, ESG, sensibilidade
│   └── dashboard/    dashboard estático em HTML
├── config/scoring/   parâmetros versionados do motor (cada versão preservada)
├── registry/         catálogo YAML: 188 fontes, 120 indicadores, 62 entidades
├── tests/            suíte pytest
├── scripts/          geração das figuras do README
├── docs/
│   ├── methodology/  método de pontuação e referências
│   ├── decisions/    ADRs
│   ├── audits/       auditorias independentes
│   ├── agents/       protocolo, roteamento e delegação dos subagentes
│   └── phase-*/      registro de cada fase do projeto
├── .claude/agents/   definições dos nove subagentes
└── data/             vazio no repositório (só READMEs)
```

## Limitações e próximos passos

- **Grupo pequeno.** Seis empresas de referência, quatro no ranking principal. Com tão poucos pares, uma
  empresa a mais ou a menos num indicador muda percentis inteiros; por isso as notas são indicativas.
- **Divulgação desigual.** Empresas que divulgam mais têm mais indicadores pontuados. Não transformar
  ausência em zero evita punir quem não divulga, mas a cobertura diferente continua afetando a
  comparação.
- **Comparabilidade.** Perímetros, denominadores e definições diferem entre países e relatórios (ex.:
  emissões com ou sem gás refrigerante, rotatividade por quadro médio ou final). Cada diferença
  conhecida está registrada, mas algumas assimetrias permanecem.
- **Sobrevivência e seleção.** Só entram empresas listadas que publicam relatório; redes privadas e
  empresas que deixaram de reportar ficam de fora.
- **Extração por IA.** Parte dos valores foi extraída com ajuda de IA e ainda aguarda segunda leitura
  humana; esses valores ficam marcados e não são tratados como verificados.
- **Série curta.** Dois exercícios (2024 e 2025) com cobertura razoável; sem série longa para tendência.
- **Próximos passos:** segunda leitura humana dos trechos extraídos por IA; ampliar o grupo com empresas
  que publiquem os indicadores sociais; série histórica mais longa; testes para os geradores de
  relatório.

Partes do trabalho original não estão neste repositório: o texto da seção ESG do relatório do CFA, a
análise do grupo e um cenário de sensibilidade que usava pesos de um provedor comercial de ratings
(dado sob licença restrita). Por isso `config/scoring/pilot_v0.14.yaml` difere da configuração usada nas
saídas de 2026-11-19 apenas pela ausência desse cenário; as notas oficiais não dependem dele.

## Aviso

Projeto acadêmico e pessoal. Não é recomendação de investimento, oferta ou análise de valores
mobiliários. As notas são preliminares, baseadas apenas em informação pública, e não substituem ratings
ESG profissionais.

## Autor

**Luciano Lorenzato da Silveira** — Economia na Universidade Federal de Uberlândia (UFU), Diretor
Acadêmico da Liga de Mercado Financeiro UFU.
[linkedin.com/in/luciano-lorenzato-da-silveira](https://www.linkedin.com/in/luciano-lorenzato-da-silveira)

Licença: [MIT](LICENSE).
