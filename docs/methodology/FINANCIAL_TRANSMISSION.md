# Transmissão financeira de fatores ESG — necessidades de dados

| Campo | Valor |
|---|---|
| Status | Rascunho metodológico (Fase 0/1) — **requer revisão do `architect` e auditoria independente** |
| Autor | `financial-analyst` |
| Data | 2026-11-16 |
| Escopo | Orientar **quais dados financeiros** a plataforma deve coletar e preservar para uma futura integração ESG–valuation |
| Fora de escopo | Cálculos, pesos, scoring ESG, quantificação de impactos, recomendação de investimento |
| Base taxonômica | `registry/indicators/indicator_themes.yaml` (28 temas **provisórios**; os 120 indicadores do SEIB ainda não foram fornecidos) |

## 0. Como ler este documento

- **[EVIDÊNCIA]** — existe estudo empírico verificado em 2026-11-16 (seção 7). A coluna
  "Escopo da evidência" diz onde ela vale. Quase toda a evidência citada é de **associação**
  (correlação, retornos, Q de Tobin) em amostras de outros países e setores. Ela **não**
  prova causalidade nem se transpõe automaticamente para academias ou para a Smart Fit; a
  transposição é sempre **[HIPÓTESE]**.
- **[HIPÓTESE]** — mecanismo plausível, sem referência verificada nesta execução. Precisa
  ser testado com dados históricos e comparáveis antes de qualquer uso em valuation.
- Horizonte: **C** = curto (até 1 ano) · **M** = médio (1–5 anos) · **L** = longo (> 5 anos).
- Nenhum número da Smart Fit ou de pares aparece aqui. Onde um número seria necessário, o
  texto diz **"a verificar"** e indica o tipo de documento onde procurá-lo.

## 1. Estrutura de transmissão financeira

### 1.1 Arcabouço geral

O documento adota três canais de transmissão dentro de um modelo de fluxo de caixa
descontado: (i) fluxo de caixa, (ii) risco idiossincrático/de cauda e (iii) risco
sistemático/custo de capital. **[EVIDÊNCIA]** Giese et al. (2019) usam esses três canais e
relatam associação entre ratings ESG MSCI e rentabilidade, risco de cauda e custo de
capital. Escopo: universo global de ações coberto pela MSCI. Os ratings são do próprio
provedor e a relação é de associação.

Para a plataforma, os canais se desdobram nas variáveis que o valuation usa:

| Canal | Variáveis financeiras afetadas |
|---|---|
| Fluxo de caixa operacional | Receita · EBITDA/OPEX · capital de giro |
| Investimento | CAPEX (expansão, manutenção, adaptação) · ROIC |
| Risco | Contingências/provisões · volatilidade de resultado · eventos de cauda |
| Custo de capital | Custo do equity (beta, prêmio) · custo da dívida (spread, covenants) |

Dois princípios condicionam todo o resto:

1. **Materialidade setorial.** **[EVIDÊNCIA]** Khan, Serafeim e Yoon (2016) encontram
   desempenho superior (retornos e indicadores contábeis futuros) associado a temas
   materiais pelo mapa SASB, e não a temas imateriais. Escopo: empresas dos EUA, ratings
   MSCI KLD. Implicação para os dados: cada tema precisa de um vínculo explícito com o
   setor, e o default é **não** assumir transmissão.
2. **Agregados não autorizam inferência causal.** **[EVIDÊNCIA]** Friede, Busch e Bassen
   (2015) agregam cerca de 2.200 estudos, com predominância de relações não negativas
   entre ESG e desempenho financeiro. Os estudos são heterogêneos e majoritariamente
   correlacionais, então o resultado serve como contexto e não estima canais.

### 1.2 Canais por tema

Os temas `X-RATINGS`, `X-BENCH-*`, `X-FIN`, `X-MARKET`, `X-MACRO` e `X-GEO` são insumos ou
comparáveis, não fatores de transmissão. Eles aparecem nas seções 3 a 5.

**Ambiental**

| Tema | Canal | Mecanismo plausível | Hor. | Rótulo | Escopo da evidência |
|---|---|---|---|---|---|
| E-ENERGY | EBITDA/OPEX | Energia elétrica (climatização, esteiras, iluminação) é custo recorrente da unidade; tarifa × consumo afeta a margem | C | [HIPÓTESE] | — (o SASB SV-LF trata Energy Management como tema do setor; enquadramento normativo, não evidência empírica — ver 7.2) |
| E-ENERGY | CAPEX | Investimento em eficiência (HVAC, LED, geração própria/contratos de energia) troca CAPEX por OPEX | M | [HIPÓTESE] | — |
| E-GHG | Custo de capital | Investidores e credores podem exigir retorno maior de emissores | M/L | [EVIDÊNCIA] | Chava (2014): custo implícito de equity e spreads de empréstimos maiores para firmas com preocupações ambientais, EUA. Bolton & Kacperczyk (2021): retornos maiores para ações com mais emissões, EUA. Transposição para academias, com emissões majoritariamente de Escopo 2: [HIPÓTESE] |
| E-GHG | OPEX | Precificação futura de carbono ou exigências de reporte com custo de conformidade | L | [HIPÓTESE] | — |
| E-WATER | OPEX | Consumo em vestiários/chuveiros; tarifas e racionamento | C/M | [HIPÓTESE] | — |
| E-WATER | Receita | Restrição operacional de unidades em regiões com estresse hídrico | M | [HIPÓTESE] | — |
| E-WASTE | CAPEX/OPEX | Vida útil, reposição e descarte de equipamentos; valor residual | M | [HIPÓTESE] | — |
| E-CLIMATE-PHYS | Receita | Fechamento temporário ou queda de frequência por enchente ou calor extremo | M/L | [HIPÓTESE] | — |
| E-CLIMATE-PHYS | CAPEX/OPEX | Reparos, reforço de climatização, seguros | M/L | [HIPÓTESE] | — |
| E-CLIMATE-TRANS | OPEX | Trajetória de tarifas de energia e encargos regulatórios | M/L | [HIPÓTESE] | — |
| E-CLIMATE-TRANS | Custo de capital | Mesmo mecanismo de E-GHG; **não somar aos dois temas** (seção 4) | L | [EVIDÊNCIA] | Mesmo escopo e mesmas ressalvas de E-GHG |

**Social**

| Tema | Canal | Mecanismo plausível | Hor. | Rótulo | Escopo da evidência |
|---|---|---|---|---|---|
| S-WORKFORCE | EBITDA/OPEX | Folha, encargos, terceirização e rotatividade (custo de reposição e treinamento) | C | [HIPÓTESE] | — |
| S-WORKFORCE | Receita | Qualidade do atendimento → retenção de alunos | M | [HIPÓTESE] | — |
| S-WORKFORCE | Valor (ROIC/valuation) | Satisfação dos funcionários associada a retornos anormais de longo prazo | L | [EVIDÊNCIA] | Edmans (2011): "100 Best Companies to Work For", EUA, 1984–2009. Associação com retornos, não com um canal contábil específico |
| S-HEALTH-SAFETY | Fluxo de caixa / provisões | Indenizações, autuações, afastamentos | C/M | [HIPÓTESE] | — |
| S-HEALTH-SAFETY | Receita | Incidente com cliente → efeito reputacional local | C/M | [HIPÓTESE] | — |
| S-LABOR | Fluxo de caixa / provisões | Contingências trabalhistas (provisões e acordos); desembolsos defasados | M | [HIPÓTESE] | — |
| S-TRAINING | OPEX / produtividade | Custo de capacitação versus produtividade e retenção | M | [HIPÓTESE] | — |
| S-DIVERSITY | Custo de capital / valor | Canal indireto e pouco definido; tratar como baixa prioridade até haver evidência | L | [HIPÓTESE] | — |
| S-CUSTOMER | Receita | Churn, reativação, preço médio; práticas de cancelamento e cobrança | C | [HIPÓTESE] | — |
| S-CUSTOMER | Capital de giro | Recebíveis de cartão recorrente, inadimplência, chargebacks | C | [HIPÓTESE] | — |
| S-CUSTOMER | Fluxo de caixa / provisões | Contencioso consumerista e sanções de órgãos de defesa do consumidor | C/M | [HIPÓTESE] | — |
| S-PRIVACY | OPEX / provisões | Incidentes com dados (inclusive biométricos), multas LGPD, custo de resposta | C/M | [HIPÓTESE] | — |
| S-ACCESS | Receita | Preço acessível e capilaridade ampliam o mercado endereçável | M/L | [HIPÓTESE] | — |
| S-ACCESS | CAPEX | Adequação de acessibilidade física exigida por norma | M | [HIPÓTESE] | — |

**Governança e transversal**

| Tema | Canal | Mecanismo plausível | Hor. | Rótulo | Escopo da evidência |
|---|---|---|---|---|---|
| G-BOARD / G-OWNERSHIP | Valor / custo de capital | Proteção ao acionista associada a valor (Q de Tobin) e a retornos | M/L | [EVIDÊNCIA] | Gompers, Ishii & Metrick (2003): índice de governança, ~1.500 firmas dos EUA, anos 1990. Os autores discutem a causalidade sem estabelecê-la |
| G-OWNERSHIP | ROIC | Partes relacionadas e alocação de capital (aquisições, expansão) | M/L | [HIPÓTESE] | — |
| G-COMPENSATION | ROIC | Metas de remuneração (crescimento versus retorno) orientam a alocação de capital | M | [HIPÓTESE] | — |
| G-ETHICS | Fluxo de caixa / provisões | Sanções e acordos; custo de remediação | C/M | [HIPÓTESE] | — |
| G-RISK-AUDIT | Custo de capital | Ressalvas e fraquezas de controle elevam o risco de informação | M | [HIPÓTESE] | — |
| G-DISCLOSURE | Custo de capital | Assimetria de informação; qualidade dos dados de entrada do próprio modelo | M | [HIPÓTESE] | — |
| X-CONTROVERSIES | Valor de mercado | Reação negativa forte a eventos de RSC negativos; fraca a positivos | C | [EVIDÊNCIA] | Krüger (2015): estudo de eventos com dados de RSC, JFE. Efeito de anúncio, não fluxo de caixa realizado |
| X-CONTROVERSIES | Fluxo de caixa | Multas, acordos e perda de receita efetivamente realizados | C/M | [HIPÓTESE] | — |

### 1.3 Leitura do mapa

- Para este setor, os canais **mais diretos e mensuráveis** com dados reportados parecem
  ser OPEX de energia e pessoal, receita/churn e contingências. Isso é [HIPÓTESE] e
  depende de validação com dados da companhia e de pares.
- Os canais via **custo de capital** têm a evidência mais robusta, mas em setores e
  amostras diferentes. São os mais sujeitos a dupla contagem (seção 4).

## 2. Modelo de negócio: academias de baixo custo e alto volume

Os condicionantes abaixo vêm do modelo de negócio genérico. A magnitude de cada um para a
Smart Fit é **a verificar** nos documentos indicados. Nenhuma métrica foi extraída nesta
execução.

| Condicionante | Por que importa para a transmissão | Dado a verificar | Documento candidato |
|---|---|---|---|
| Ocupação de imóveis alugados | Aluguel é custo fixo relevante. Com IFRS 16 ele sai do EBITDA e vai para depreciação e juros, distorcendo comparações de margem e de "OPEX ESG" | Despesa de arrendamento, passivo de arrendamento, pagamentos de principal | DFP/ITR (notas de arrendamento); release (métricas pré/pós-IFRS 16) |
| Intensidade energética | Liga E-ENERGY e E-CLIMATE-TRANS diretamente à margem | Gasto com energia (se divulgado separadamente), consumo em kWh, contratos | Notas de custos por natureza; relatório de sustentabilidade; FRE |
| Base de assinantes e churn | O canal de receita de S-CUSTOMER e S-ACCESS passa por número de alunos, preço médio e retenção | Alunos (fim e média do período), ticket médio, churn (se divulgado) | Release de resultados; apresentação a investidores |
| Recorrência via cartão | Afeta capital de giro (recebíveis, antecipação) e o risco de inadimplência | Contas a receber, antecipação de recebíveis, perdas esperadas | DFP/ITR (notas de contas a receber) |
| CAPEX de abertura e maturação | O retorno das unidades depende do ciclo de maturação. Choques físicos e regulatórios alteram CAPEX e prazo de maturação | CAPEX de expansão vs. manutenção, unidades abertas, safras (*cohorts*) | Release; DFP (fluxo de caixa de investimento); apresentação |
| Mão de obra enxuta e terceirização | S-WORKFORCE e S-LABOR transmitem via folha, terceiros e contingências | Despesa com pessoal, número de empregados, terceiros, provisões trabalhistas | DFP/ITR; FRE (recursos humanos) |
| Unidades próprias vs. franquias/JVs | O perímetro muda o que entra em receita, CAPEX e ESG (Escopo 1/2 vs. 3) | Composição do portfólio, critério de consolidação | DFP (notas de consolidação); release |
| Operação multinacional | Moeda, inflação (eventual economia hiperinflacionária, IAS 29), regulação e clima variam por país | Receita, EBITDA e unidades por país/segmento | DFP (nota de segmentos); release |
| Sazonalidade | Captação de alunos e consumo de energia variam ao longo do ano; afeta comparações trimestrais | Séries trimestrais | ITR; release |

Pares de comparação (operadores internacionais de baixo custo) entram via `X-BENCH-INTL`.
A lista de pares e a comparabilidade de definições (alunos, churn, EBITDA pré/pós-IFRS 16)
são **a verificar**. As definições de "aluno" e de "churn" costumam diferir entre empresas,
então a plataforma deve guardar a definição junto com o número.

## 3. Necessidades de dados financeiros

Natureza: **R** = reportado · **C** = calculado pela plataforma · **E** = estimado
(consenso, modelo, terceiros). Conforme o `CLAUDE.md` (regra 5), as naturezas são
armazenadas separadamente. As fontes são **tipos**: a catalogação com ids é do `research`.

| # | Dado necessário | Granularidade | Frequência | Natureza | Tema(s) | Tipo de fonte candidata |
|---|---|---|---|---|---|---|
| 1 | Receita líquida | Consolidado; por país/segmento | Trimestral | R | X-FIN, S-CUSTOMER, S-ACCESS | DFP/ITR (CVM); release |
| 2 | Custos e despesas por natureza (pessoal, energia/utilidades, aluguel não-IFRS 16, manutenção, marketing) | Consolidado; segmento quando houver | Trimestral/anual | R | E-ENERGY, E-WATER, S-WORKFORCE | DFP/ITR (notas); release |
| 3 | EBITDA reportado e ajustado (pré e pós-IFRS 16), com reconciliação | Consolidado; segmento | Trimestral | R | X-FIN | Release; DFP/ITR |
| 4 | Depreciação, amortização, *impairment* | Consolidado | Trimestral | R | E-CLIMATE-PHYS, E-WASTE | DFP/ITR |
| 5 | Arrendamentos: direito de uso, passivo, juros, pagamentos | Consolidado | Trimestral | R | X-FIN | DFP/ITR (notas IFRS 16) |
| 6 | CAPEX de expansão vs. manutenção | Consolidado; país quando houver | Trimestral | R (se divulgado) / E | E-ENERGY, E-CLIMATE-PHYS, S-ACCESS | Release; DFP (DFC) |
| 7 | Capital de giro: recebíveis, antecipações, fornecedores, receita diferida | Consolidado | Trimestral | R | S-CUSTOMER | DFP/ITR |
| 8 | Fluxo de caixa operacional, de investimento e livre | Consolidado | Trimestral | R / C | X-FIN | DFP/ITR (DFC) |
| 9 | Capital investido e ROIC (com definição registrada) | Consolidado; segmento | Anual/trimestral | C | G-COMPENSATION, G-OWNERSHIP | Calculado a partir de 1–8 |
| 10 | Provisões e contingências (trabalhista, cível/consumidor, tributária, ambiental): saldo, adições, baixas, perda possível | Consolidado | Trimestral | R | S-LABOR, S-CUSTOMER, G-ETHICS, X-CONTROVERSIES | DFP/ITR (notas); FRE (processos relevantes) |
| 11 | Número de unidades (próprias, franquias, JVs) e aberturas/fechamentos | País; unidade | Trimestral | R | S-ACCESS, X-GEO | Release; site de RI |
| 12 | Alunos, ticket médio, churn (com definição) | Consolidado; país | Trimestral | R (se divulgado) | S-CUSTOMER, S-ACCESS | Release; apresentação |
| 13 | Quadro de pessoal e terceiros | Consolidado; país | Anual | R | S-WORKFORCE | FRE; relatório de sustentabilidade |
| 14 | Dívida: saldo, custo, indexador, prazo, covenants, títulos vinculados a metas ESG | Instrumento | Trimestral | R | X-MARKET, G-RISK-AUDIT | DFP/ITR (notas de empréstimos); escrituras de debêntures |
| 15 | Cotações, retornos, volume, ações em circulação | Ação/classe | Diária | R | X-MARKET | Bolsa / provedor de mercado (FactSet somente via exportação manual autorizada) |
| 16 | Curva de juros, inflação, câmbio | País | Diária/mensal | R | X-MACRO, X-MARKET | Bancos centrais (BCB e equivalentes); institutos de estatística |
| 17 | Insumos de custo de capital (beta, prêmio de risco, risco-país) | Ação; país | Mensal | C / E | X-MARKET | Calculado (15–16); terceiros com a metodologia registrada |
| 18 | Estimativas de consenso (receita, EBITDA, CAPEX) | Consolidado | Snapshot datado | E | X-FIN | FactSet via exportação manual |
| 19 | Múltiplos de mercado da empresa e de pares | Empresa | Snapshot datado | C | X-BENCH-B3, X-BENCH-INTL | Calculado (15 + 1–8 dos pares) |
| 20 | Tarifas de energia e água por região | Distribuidora/região | Mensal/anual | R | E-ENERGY, E-WATER, E-CLIMATE-TRANS | Reguladores setoriais (ANEEL e equivalentes) |
| 21 | Consumo de energia/água e emissões | Consolidado; unidade se houver | Anual | R | E-ENERGY, E-WATER, E-GHG | Relatório de sustentabilidade; inventário de GEE |
| 22 | Seguros: cobertura, prêmios, sinistros | Consolidado | Anual | R (se divulgado) | E-CLIMATE-PHYS | FRE; notas |
| 23 | Remuneração da administração e métricas de meta | Órgão | Anual | R | G-COMPENSATION | FRE |
| 24 | Transações com partes relacionadas | Contraparte | Anual/trimestral | R | G-OWNERSHIP | DFP/ITR; FRE |
| 25 | Parecer do auditor (ressalvas, PAAs), reapresentações | Exercício | Anual | R | G-RISK-AUDIT, G-DISCLOSURE | DFP |
| 26 | Eventos (data, tipo, valor divulgado, desfecho) | Evento | Contínua | R / extraído | X-CONTROVERSIES, G-ETHICS | Fatos relevantes (CVM); mídia (extração separada, não verificada) |
| 27 | Ratings ESG institucionais (valor, data, metodologia/versão) | Empresa | Snapshot datado | E (terceiros) | X-RATINGS | Provedores; FactSet via exportação manual |
| 28 | Localização das unidades | Unidade | Trimestral | R | X-GEO, E-CLIMATE-PHYS, E-WATER | Site da empresa; base geoespacial (`geospatial-climate`) |

Dados ao nível de **unidade** (receita, energia, CAPEX por unidade) provavelmente **não**
são divulgados. Isso é a verificar. A plataforma deve aceitar esse nível sem exigi-lo e
registrar a ausência como `unknown`, nunca como zero.

## 4. Riscos de dupla contagem e controles na estrutura de dados

| # | Risco | Exemplo | Controle exigido nos dados |
|---|---|---|---|
| D1 | Mesmo risco no fluxo de caixa **e** na taxa de desconto | Risco climático físico em CAPEX/receita e também como prêmio adicional no custo de capital | Todo ajuste futuro leva um campo `channel` único (fluxo de caixa **ou** taxa) e uma referência ao fator de origem. Regra de validação: um fator, um canal por cenário |
| D2 | ESG já refletido no preço ou nos múltiplos | Múltiplos de pares já embutem a percepção de risco ESG; somar um ajuste ESG ao múltiplo duplica o efeito | Preservar múltiplos brutos datados, separados de qualquer ajuste; registrar se o comparável vem de um universo filtrado por ESG |
| D3 | Ratings ESG agregam temas já modelados | Rating que inclui governança e controvérsias + ajuste separado de G-ETHICS | Guardar rating com versão e composição por pilar quando disponível; mapear rating → temas; impedir uso simultâneo sem marcação |
| D4 | Provisão contábil + evento de controvérsia | Contingência trabalhista já provisionada e o mesmo processo como evento de X-CONTROVERSIES | Chave de ligação entre evento e provisão (processo/caso) quando identificável; flag `already_in_financials` |
| D5 | Temas sobrepostos na própria taxonomia | E-GHG × E-CLIMATE-TRANS (custo de capital); S-LABOR × S-WORKFORCE; S-HEALTH-SAFETY × X-CONTROVERSIES | Matriz tema × canal com marcação de sobreposição, revisada com o `esg-specialist` |
| D6 | Consenso já incorpora o efeito | Estimativas de analistas já embutem alta de tarifas de energia | Consenso guardado com data de snapshot; ajustes referenciam a base (histórico ou consenso) |
| D7 | Beta histórico já captura parte do risco | Beta estimado em período com choques ESG | Guardar a janela e o método do beta; não aplicar prêmio ESG sem justificar que ele não está no beta |
| D8 | Mistura pré e pós-IFRS 16 | "Economia de OPEX" de energia comparada com EBITDA pós-IFRS 16 de um par e pré-IFRS 16 de outro | Campo `lease_basis` obrigatório em métricas de margem |

## 5. Requisitos para a plataforma de dados

Esta seção recomenda; não define o desenho. Contratos de schema e armazenamento são do
`data-engineer` e mudam por ADR.

**Bronze (bruto, imutável)**

- Documento original (DFP, ITR, FRE, release, exportação manual FactSet) preservado com
  hash, URL/origem, data de coleta e, para FactSet, o mecanismo de exportação e as
  restrições de uso.
- Nunca sobrescrever: reapresentações e versões retificadas entram como novos documentos.

**Silver (normalizado, com proveniência por observação)**

- **Bitemporalidade:** `reference_period` (início/fim, tipo trimestral/anual/LTM) separado
  de `published_at` (data de divulgação) e de `collected_at`. Sem isso não há reconstrução
  *point-in-time*, e as análises sofrem viés de antecipação (*look-ahead*).
- **Reapresentações:** versão da observação (`original`, `restated`), vínculo com a versão
  anterior e motivo quando divulgado.
- **Moeda e unidade:** moeda de apresentação, moeda funcional, escala (mil, milhão) e
  unidade física (kWh, m³, tCO2e). A conversão cambial é dado **calculado**, com taxa e
  data registradas, e fica separada do reportado.
- **Hiperinflação:** marcação de valores sob IAS 29 quando aplicável (a verificar por
  país).
- **Perímetro de consolidação:** entidade, critério (controlada, JV, franquia), segmento e
  país. Mudanças de perímetro (aquisições, alienações) datadas.
- **Base contábil:** norma (IFRS/BR GAAP), `lease_basis` (pré/pós-IFRS 16), reportado vs.
  ajustado pela companhia (*non-GAAP*), com a reconciliação guardada.
- **Definições de KPIs operacionais** (aluno, churn, unidade madura) guardadas como
  metadado versionado, porque as definições mudam no tempo e entre empresas.
- **Natureza** (`reported`/`calculated`/`estimated`/`ai_extracted`) e **localização**
  (documento, página, tabela/nota) em toda observação.
- **Entidade** identificada por chave própria com mapeamento para CNPJ, código CVM, ISIN e
  ticker, nunca só por ticker.

**Gold (pronto para análise; ainda sem scoring)**

- Séries harmonizadas por período e moeda, com a regra de harmonização registrada.
- Painel de pares com flags de comparabilidade (base IFRS 16, definição de KPI, perímetro).
- Tabela tema × canal × horizonte × rótulo (espelho da seção 1.2) como **metadado**,
  sem pesos.
- Estrutura preparada para os controles D1–D8 (campos `channel`, `already_in_financials`,
  base de comparação). O preenchimento dos ajustes fica fora de escopo nesta fase.

## 6. Premissas, limitações e questões em aberto

**Premissas**

- P1. O valuation futuro seguirá uma estrutura de fluxo de caixa descontado complementada
  por múltiplos. Outra abordagem mudaria parte dos requisitos de dados.
- P2. A taxonomia de 28 temas é provisória. O mapeamento da seção 1.2 será refeito por
  indicador quando os 120 indicadores forem fornecidos.
- P3. FactSet entra apenas por exportação manual autorizada (`CLAUDE.md`, regra 1).

**Limitações**

- L1. As referências marcadas como [EVIDÊNCIA] vêm de amostras de outros países e setores,
  e na maior parte medem associação. Nenhuma estuda academias de baixo custo.
- L2. Para todos os estudos, só os metadados e o resumo foram verificados; em dois casos,
  o resumo é da versão *working paper* (seção 7). Achados de detalhe devem ser checados no
  texto integral antes de uso.
- L3. Nenhum dado da Smart Fit ou de pares foi extraído. A seção 2 lista o que verificar,
  não o que foi encontrado.
- L4. A disponibilidade de dados por unidade e de KPIs como churn é desconhecida.
- L5. Ausência de divulgação não é desempenho ruim (`CLAUDE.md`, regra 7). A plataforma
  não deve imputar.

**Questões em aberto (para o usuário / `architect`)**

- Q1. Qual abordagem de valuation será a referência (DCF, múltiplos, ambos)? Isso define a
  prioridade das linhas 9, 17–19 da seção 3.
- Q2. Qual o perímetro: só Smart Fit consolidada, ou também segmentos/países e um painel
  de pares (quais)?
- Q3. Horizonte histórico desejado (anos) para séries financeiras e para o teste das
  hipóteses?
- Q4. Há acesso a FactSet para consenso e ratings, e com quais restrições de armazenamento?
- Q5. A taxonomia tema × canal (seção 1.2) deve virar artefato do registry (YAML) ou ficar
  só em `docs/`? Isso exigiria ADR e decisão sobre o responsável.
- Q6. Validação com o `esg-specialist`: sobreposições D5 e materialidade setorial
  (SASB SV-LF como referência?).

## 6A. Referências de integração ESG–valuation (adendo de 2026-11-16)

[`ESG_VALUATION_REFERENCES.md`](ESG_VALUATION_REFERENCES.md) mapeia três publicações
entregues pelo usuário (McKinsey 2019, KPMG 2020, Itaú Asset 2021) para este módulo:
correspondência canal × indicador (IDs E/S/G) × linha do modelo × dado da Smart Fit na base,
uma **regra operacional contra dupla contagem fluxo × taxa** (R1–R6, hipótese pendente de
decisão do usuário), cenários climáticos aplicados à operação e cinco análises de
sensibilidade para o próximo ciclo. As fontes estão em
`registry/sources/methodology_references.yaml`. Este adendo não altera as seções 1–6.

## 7. Referências

### 7.1 Empíricas (verificadas em 2026-11-16)

| Ref. | Citação | DOI / URL aberta | O que foi verificado |
|---|---|---|---|
| Giese et al. (2019) | Giese, G.; Lee, L.-E.; Melas, D.; Nagy, Z.; Nishikawa, L. *Foundations of ESG Investing: How ESG Affects Equity Valuation, Risk, and Performance*. The Journal of Portfolio Management. | https://doi.org/10.3905/jpm.2019.45.5.069 (metadados: api.crossref.org; resumo: api.semanticscholar.org) | Metadados e resumo |
| Khan, Serafeim & Yoon (2016) | *Corporate Sustainability: First Evidence on Materiality*. The Accounting Review 91(6), 1697–1724. | https://doi.org/10.2308/accr-51383 (api.crossref.org) | Metadados e resumo |
| Friede, Busch & Bassen (2015) | *ESG and financial performance: aggregated evidence from more than 2000 empirical studies*. Journal of Sustainable Finance & Investment 5(4), 210–233. | https://doi.org/10.1080/20430795.2015.1118917 (crossref; resumo: semanticscholar) | Metadados e resumo |
| Chava (2014) | *Environmental Externalities and Cost of Capital*. Management Science 60(9). | https://doi.org/10.1287/mnsc.2013.1863 (api.crossref.org) | Metadados e resumo |
| Bolton & Kacperczyk (2021) | *Do investors care about carbon risk?* Journal of Financial Economics 142(2). | https://doi.org/10.1016/j.jfineco.2021.05.008 (crossref); resumo da versão NBER WP 26968: https://www.nber.org/papers/w26968 | Metadados (periódico) e resumo (versão working paper) |
| Edmans (2011) | *Does the stock market fully value intangibles? Employee satisfaction and equity prices*. Journal of Financial Economics. | https://doi.org/10.1016/j.jfineco.2011.03.021 (crossref; resumo: semanticscholar) | Metadados e resumo |
| Gompers, Ishii & Metrick (2003) | *Corporate Governance and Equity Prices*. The Quarterly Journal of Economics. | https://doi.org/10.1162/00335530360535162 (crossref); resumo da versão NBER WP 8449: https://www.nber.org/papers/w8449 | Metadados (periódico) e resumo (versão working paper) |
| Krüger (2015) | *Corporate goodness and shareholder wealth*. Journal of Financial Economics 115(2), 304–329. | https://doi.org/10.1016/j.jfineco.2014.09.008 (crossref); resumo: https://econpapers.repec.org/RePEc:eee:jfinec:v:115:y:2015:i:2:p:304-329 | Metadados e resumo |

Nenhum texto integral foi lido. As afirmações deste documento se limitam ao que consta dos
resumos.

### 7.2 Normativas (enquadramento, não evidência empírica)

- SASB *Leisure Facilities* (SV-LF), na versão anexada ao Exposure Draft ISSB 2022/2
  (Apêndice B, volume B53):
  https://www.ifrs.org/content/dam/ifrs/project/climate-related-disclosures/industry/services/issb-exposure-draft-2022-2-b53-leisure-facilities.pdf
  O PDF foi baixado, mas o texto **não pôde ser extraído** nesta execução. A existência do
  tema *Energy Management* (métrica SV-LF-130a.1) consta apenas de resultado de busca.
  **A verificar:** versão vigente do padrão, lista final de temas e se academias estão no
  escopo da indústria.
- IFRS 16 (arrendamentos) e IAS 29 (hiperinflação) são citados como normas contábeis
  aplicáveis em geral. A aplicação à Smart Fit é **a verificar** nas notas da DFP.
