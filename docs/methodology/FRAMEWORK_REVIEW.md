# Revisão de frameworks ESG — SEIB

| Campo | Valor |
|---|---|
| Responsável | `esg-specialist` |
| Data da verificação | 2026-11-16 |
| Status | Proposta para revisão do `architect` e do `independent-auditor` |
| Catálogo correspondente | [`registry/sources/esg_frameworks.yaml`](../../registry/sources/esg_frameworks.yaml) |
| Taxonomia analisada | [`registry/indicators/indicator_themes.yaml`](../../registry/indicators/indicator_themes.yaml) (provisória, 28 temas) |

## Como ler este documento

- **[E]** = **evidência**: afirmação apoiada em documento primário, com a referência
  `[R#]` da seção final. A data de acesso de todas as referências é 2026-11-16.
- **[H]** = **hipótese** do `esg-specialist`: juízo metodológico ainda não validado. Não
  deve ser tratado como conteúdo de norma.
- **[S]** = fonte secundária (relato de empresa, imprensa, escritório de advocacia),
  usada apenas onde a fonte primária não pôde ser lida.

Fora de escopo: os 120 indicadores candidatos do SEIB (não fornecidos ao repositório),
pesos e scoring. Nada aqui reconstrói ou antecipa essa lista.

---

## (a) Quadro comparativo dos frameworks

### a.1 Finalidade, materialidade e acesso

| Framework | Finalidade | Perspectiva de materialidade | Acesso ao texto |
|---|---|---|---|
| GRI Standards | Relatar impactos da organização na economia, no ambiente e nas pessoas [E][R1] | Impacto [E][R1] | Copyright GRI; uso requer permissão escrita prévia [E][R2]. Gratuidade e cadastro não confirmados |
| SASB Standards (Leisure Facilities) | Métricas setoriais de sustentabilidade úteis para avaliação da empresa [H] | Financeira, setorial [H] (o ED 2022 do ISSB trata os volumes setoriais como requisitos de riscos e oportunidades da entidade [E][R4]) | Copyright IFRS Foundation; reprodução estritamente limitada [E][R4]; recursos premium no Navigator [E][R6] |
| IFRS S1 | Requisitos gerais para divulgar a investidores riscos e oportunidades relacionados à sustentabilidade [E][R8] | Financeira (foco no investidor) [E][R8] | Gratuito com registro; uso não comercial livre, outros usos exigem licença [E][R9] |
| IFRS S2 | Divulgações climáticas; usado com IFRS S1; incorpora a TCFD [E][R8][R11] | Financeira [E][R8] | Igual a IFRS S1 [E][R9] |
| ESRS (CSRD) | Padrões de relato de sustentabilidade da UE | Dupla: impacto e financeira, mantida na versão simplificada de dez/2025 [E][R13] | EUR-Lex reutilizável com atribuição [E][R14]; publicações EFRAG com copyright [E][R15] |
| GHG Protocol (Corporate, Scope 2, Scope 3) | Contabilização de inventários de GEE [E][R16][R17][R18] | Não é framework de materialidade: é método de mensuração [H] | Termos de uso proíbem reproduzir, arquivar e distribuir sem permissão [E][R19] |
| CDP | Questionário de divulgação ambiental; scores | Declara alinhamento com ISSB, ESRS e TNFD [E][R21] | Portal com registro; dados exigem Data License Agreement [E][R21][R22] |
| TNFD | Recomendações para natureza; abordagem LEAP | Considerada pelo ISSB em projeto de Practice Statement [E][R23] | Não verificado (site retornou 403) |
| TCFD | Recomendações climáticas (2017) | Financeira [H] | Encerrada em out/2023; incorporada a IFRS S1/S2 [E][R11] |
| SBTi | Validação de metas de redução de GEE | Não se aplica (padrão de metas) [H] | Termos não lidos |
| Resolução CVM 193 + CBPS 01/02 | Relatório de informações financeiras relacionadas à sustentabilidade, padrão ISSB [E][R25] | Financeira (deriva do ISSB) [H] | Ato oficial, sem proteção autoral (Lei 9.610/98, art. 8º, IV) [E][R26]; texto dos CBPS com regime não confirmado |
| Resolução CVM 59 / FRE | Prestação de informações por emissores, com itens ASG em pratique ou explique [E][R27] | Não define; pede a matriz de materialidade da empresa, se houver (item 1.9.e) [E][R27] | Ato oficial [E][R26] |
| Regulamento do Novo Mercado (B3) | Requisitos de listagem e governança do segmento [E][R29] | Não se aplica | Termos não localizados |
| Anexo ASG (B3) | Diversidade na liderança, critérios de indicação e ASG na remuneração variável, em pratique ou explique [E][R31] | Não se aplica | Somente comunicado da B3 lido |
| Código Brasileiro de Governança (GT Interagentes/IBGC) | Princípios e práticas para companhias abertas, aplique ou explique [E][R32] | Não se aplica | Termos não localizados |
| ISE B3 (metodologia e diretrizes) | Carteira teórica de empresas com compromisso de sustentabilidade [E][R33] | Setorial: tópico material quando relevante para a geração de valor do segmento [E][R34] | Termos vedam uso comercial e criação de índices ou dados derivados sem autorização [E][R35] |

### a.2 Obrigatoriedade no Brasil e aplicabilidade a uma rede de academias

| Framework | Obrigatoriedade no Brasil (2026-11-16) | Aplicabilidade a rede de academias |
|---|---|---|
| Resolução CVM 193 | **Voluntária.** O art. 2º (obrigatoriedade a partir de 2026) foi **revogado** pela Resolução CVM 244/2026. Quem adota publica por no mínimo três exercícios (art. 1º §4º). A partir de 01/01/2027, companhia aberta que não arquivar o relatório deve justificar por comunicado ao mercado (art. 3º, parágrafo único). A asseguração é razoável a partir de 2026 (art. 6º) [E][R25] | Alta para companhia aberta [H]. Atenção: a ausência do relatório agora tem justificativa formal prevista e **não pode ser lida como desempenho ruim** |
| CBPS 01/02 | Normas de referência da Resolução 193, aprovadas pelas Resoluções CVM 217 e 218/2024 [E][R24] | Idem |
| FRE (Res. CVM 59/80) | Obrigatório para emissores registrados. Itens ASG em pratique ou explique (1.9.i) [E][R27] | Alta: item 10.1 (diversidade e rotatividade), item 7.1 (diversidade dos órgãos e supervisão climática), item 1.9 (relato ASG) [E][R27] |
| Novo Mercado | Obrigatório para as companhias do segmento [E][R29] | Depende do segmento de listagem da empresa analisada (**não verificado**) |
| Anexo ASG | Pratique ou explique para companhias listadas, sem sanção pela não adoção justificada [E][R31] | Alta (diversidade, remuneração) |
| Código Brasileiro de Governança | Informe do Código exigido de emissores categoria A pela Res. CVM 80 [S] | Média/alta para companhia aberta [H] |
| ISE B3 | Voluntário (convite e resposta voluntária) [E][R34] | Referência setorial brasileira. A participação de qualquer empresa específica não foi verificada |
| GRI, SASB, GHG Protocol, CDP, SBTi, TNFD | Voluntários [H] | GHG Protocol: base de qualquer métrica de GEE. SASB Leisure Facilities: o padrão setorial mais próximo. TNFD: baixa [H] |
| IFRS S1/S2 | Via CBPS/CVM 193 (voluntária) [E][R25] | Alta |
| ESRS | Não se aplica a companhia brasileira sem operação no escopo da CSRD [H] | Útil como referência metodológica de dupla materialidade [H] |
| TCFD | Encerrada [E][R11]. O FRE 1.9(g) ainda a menciona [E][R27] | Histórica |

### a.3 Qual padrão SASB se aplica a redes de academias

1. **[E]** A descrição da indústria *Leisure Facilities* inclui expressamente
   *athletic clubs* entre as atividades das empresas da indústria [R4].
2. **[E]** A lista SICS de 10/10/2025 coloca *Leisure Facilities* no setor *Services* [R5].
3. **[E]** Métricas confirmadas em documentos do ISSB: SV-LF-130a.1 (energia total,
   percentual da rede elétrica, percentual renovável), SV-LF-000.A (attendance) e
   SV-LF-000.B (customer-days) [R4]. Também SV-LF-320a.1 (TRIR e NMFR de empregados
   diretos e contratados), objeto de emenda proposta no ED de 2025 [R7].
4. **[S]** Um operador de academias do Reino Unido reporta pelo padrão Leisure
   Facilities os tópicos Energy Management (130a.1), Customer Safety (250a.1: taxas de
   fatalidade e de lesão de clientes; 250a.2: inspeções de segurança das unidades) e
   Workforce (320a.1) [R3].
5. **[H]** Conclusão: Leisure Facilities (SV-LF) é o padrão aplicável. A confirmação
   formal depende de (i) ler o texto vigente no SASB Navigator (exige cadastro) e
   (ii) verificar a classificação SICS da empresa analisada. A lista completa de
   tópicos e métricas vigentes não foi lida em fonte primária.

---

## (b) Tópicos que tendem a ser materiais para academias

| Tópico | O que os frameworks dizem | Rótulo | Tema provisório |
|---|---|---|---|
| Energia (consumo, rede, renováveis) | SASB SV-LF-130a.1. O ED 2022 afirma que instalações de lazer podem consumir quantidade significativa de energia, majoritariamente eletricidade comprada [R4] | [E] | E-ENERGY |
| Emissões de Escopo 2 | Decorrem da eletricidade comprada (mesmo trecho do ED) [R4]. O método market-based está em revisão no GHG Protocol [R17][R20] | [E] para a revisão. [H] para a materialidade no setor | E-GHG |
| Segurança do cliente | SASB Customer Safety (SV-LF-250a.1/250a.2) [R3] | [S] | S-HEALTH-SAFETY (hoje misturado com o trabalhador) |
| Saúde e segurança do trabalhador | SASB SV-LF-320a.1 [R7] | [E] | S-HEALTH-SAFETY |
| Atendimento e experiência do cliente | ISE B3 tem os temas 2.4 Experiência do Cliente e 2.7 Qualidade e Segurança do Produto ou Serviço [R34]. A aplicação ao segmento de academias não foi verificada | [E] para a existência do tema. [H] para a materialidade | S-CUSTOMER |
| Diversidade da força de trabalho e da liderança | FRE 10.1 e 7.1 [R27]; Anexo ASG [R31] | [E] (exigência de divulgação, não materialidade setorial) | S-DIVERSITY, G-BOARD |
| Rotatividade e terceirização | FRE 10.1(b)(c) [R27] | [E] (divulgação) | S-WORKFORCE |
| Privacidade e segurança de dados (inclusive biometria de acesso) | ISE B3 3.9 Proteção de Dados e 3.10 Segurança da Informação [R34] | [E] para o tema. [H] para a materialidade (biometria de acesso às unidades) | S-PRIVACY |
| Acessibilidade | ISE B3 2.1 Acessibilidade [R34] | [E] para o tema. [H] para a materialidade | S-ACCESS |
| Risco climático físico (calor, enchentes) | IFRS S2 / CBPS 02 [R8][R24] | [E] para a exigência geral. [H] para a relevância setorial | E-CLIMATE-PHYS |
| Água | Nenhum documento lido aponta água como tópico SASB de Leisure Facilities | [H] (chuveiros, piscinas). Materialidade a testar | E-WATER |
| Resíduos e descarte de equipamentos | Sem evidência setorial | [H] | E-WASTE |
| Governança (independência, comitês, compliance) | Novo Mercado, arts. 15, 22–24, 31–32 [R29] | [E] (requisitos de listagem, não materialidade) | G-BOARD, G-ETHICS, G-RISK-AUDIT |

Observações:

- **[E]** O GRI não tem Sector Standard para lazer ou academias [R1]. Os tópicos
  materiais vêm da avaliação de impactos da própria empresa.
- **[H]** O volume climático do ISSB para Leisure Facilities contém só a métrica de
  energia [R4]. Para academias, portanto, a métrica climática setorial é de energia,
  não de emissões diretas.
- **[H]** Hipóteses setoriais a testar (sem evidência de framework nesta execução):
  gases refrigerantes de climatização (Escopo 1), saúde pública e acesso a preços
  baixos (impacto positivo), práticas de cobrança e cancelamento (Código de Defesa do
  Consumidor), e governança do modelo de franquias.

---

## (c) Revisão crítica da taxonomia provisória (28 temas)

**O arquivo `indicator_themes.yaml` não foi editado.** As propostas abaixo dependem de
decisão do `architect`. Todas são [H].

### c.1 Problema estrutural: eixos misturados

A taxonomia combina três eixos diferentes num mesmo nível:

1. **Temas ESG substantivos** (E-*, S-*, G-*).
2. **Fontes e tipos de avaliação externa** (X-RATINGS, X-CONTROVERSIES).
3. **Domínios de dados de contexto ou de uso** (X-BENCH-B3, X-BENCH-INTL, X-FIN,
   X-MARKET, X-MACRO, X-GEO).

X-BENCH-B3 e X-BENCH-INTL não são temas: são universos de comparação. X-FIN, X-MARKET e
X-MACRO são insumos da integração ESG–valuation. X-GEO é um insumo espacial.

- **Proposta:** manter os temas ESG como taxonomia de indicadores. Mover os X-* de
  contexto para um atributo separado (p. ex. `data_domain` na coverage matrix), fora do
  conjunto de temas que poderão receber indicadores do SEIB.
- **Alternativas consideradas:**
  - (i) Manter como está. É simples, mas induz a pontuar benchmark ou macro como se
    fossem desempenho ESG.
  - (ii) Criar um pilar "C" (contexto). Exige mudança no schema (`Pillar`), ou seja,
    mudança de contrato.
  - A proposta principal não altera o schema de temas se for feita na coverage matrix.
    A decisão é do `architect`.

### c.2 Lacunas

| Lacuna | Justificativa | Proposta | Alternativa considerada |
|---|---|---|---|
| Segurança do cliente separada da segurança do trabalhador | O SASB trata Customer Safety e Workforce como tópicos distintos [R3][R7]. S-HEALTH-SAFETY junta os dois e mistura públicos e denominadores (por milhão de visitas vs. por horas trabalhadas) | Dividir em `S-OHS` (trabalhador) e `S-CUSTOMER-SAFETY` | Manter um tema e separar por atributo `stakeholder` no indicador |
| Cadeia de fornecimento e direitos humanos | ISE B3 tem 2.2 Direitos Humanos e 3.3 Gestão de Fornecedores [R34]. Equipamentos e serviços terceirizados (limpeza, segurança) não têm tema hoje | Criar `S-SUPPLY-HR` (ou `G-SUPPLIERS`) | Absorver em S-LABOR (terceirizados), mas perde-se a cadeia de bens |
| Cibersegurança separada de privacidade | ISE B3 separa 3.9 Proteção de Dados e 3.10 Segurança da Informação/Cibersegurança [R34] | Manter S-PRIVACY e criar `G-CYBER`, ou explicitar ambos no escopo | Manter unificado (menos temas, mais heterogêneo) |
| Inteligência artificial e uso de dados | ISE B3 3.8 Inteligência Artificial [R34] | Avaliar após a Fase 2. Possivelmente irrelevante para o setor | Não criar |
| Finanças sustentáveis | ISE B3 3.2 [R34] (títulos verdes, sustainability-linked) | Tratar como atributo de X-FIN ou de E-CLIMATE-TRANS | Novo tema |
| Investimento social e relação com a comunidade | ISE B3 2.5 e 2.8 [R34]. S-ACCESS mistura acessibilidade física, preço, capilaridade e saúde pública | Dividir S-ACCESS em acessibilidade (PcD) e impacto em saúde/comunidade | Manter, com subtemas |
| Modelo de franquias e fronteira organizacional | O GHG Protocol tem anexo sobre ativos arrendados [R16]. Para redes com franquias, a fronteira (controle operacional vs. financeiro) muda E-* e S-* [H] | Não é tema. Exigir no Data Dictionary o campo `boundary` (d.1) | — |
| Conformidade ambiental e licenças | Ausente. Provavelmente pouco material para academias [H] | Não criar até evidência | — |

### c.3 Sobreposições e riscos de dupla contagem

| Par de temas | Risco | Proposta de regra |
|---|---|---|
| E-ENERGY × E-GHG (Escopo 2) | O Escopo 2 = consumo de eletricidade × fator de emissão. Pontuar os dois conta duas vezes o mesmo fato físico | Na Fase 3, um dos dois deve ser primário. O outro fica derivado e não independente. Registrar `derived_from` no dicionário |
| E-GHG (metas de redução) × E-CLIMATE-TRANS (metas climáticas) | A mesma meta aparece nos dois temas | Metas ficam só em E-CLIMATE-TRANS (processo). E-GHG fica só com emissões medidas (resultado) |
| S-LABOR (processos trabalhistas, autuações) × X-CONTROVERSIES (litígios, sanções) | O mesmo processo entra duas vezes | Regra de propriedade única: o evento é registrado em X-CONTROVERSIES com `topic_ref` para S-LABOR. O tema temático usa só métricas agregadas e normalizadas (p. ex. provisões por empregado). Nunca o mesmo evento em ambos |
| G-ETHICS (sanções, processos administrativos) × X-CONTROVERSIES | Idem | Mesma regra |
| S-DIVERSITY (diversidade no conselho) × G-BOARD (composição) | A composição do conselho aparece nos dois | Diversidade do conselho fica em S-DIVERSITY. G-BOARD fica com independência, comitês e avaliação. Ou o inverso, mas com uma só casa |
| S-WORKFORCE (remuneração, terceirização) × S-LABOR (conformidade) | A terceirização aparece como estrutura e como risco | S-WORKFORCE = estrutura e resultados (quadro, rotatividade). S-LABOR = conformidade e contencioso |
| G-COMPENSATION (metas ESG na remuneração) × Anexo ASG | Não é sobreposição de temas, mas a medida é de processo (c.4) | Marcar como processo |
| G-DISCLOSURE (aderência a frameworks, asseguração) × X-RATINGS | Ratings premiam divulgação. Combinar os dois favorece duas vezes quem divulga mais | X-RATINGS como validação externa, não como componente agregado com G-DISCLOSURE |
| X-RATINGS × todos os temas | Um rating é um composto de temas já cobertos | Não agregar ratings com indicadores primários dos mesmos temas. Usar para triangulação e análise de divergência |
| E-CLIMATE-PHYS × X-GEO | X-GEO é insumo de E-CLIMATE-PHYS, não tema paralelo | Ver c.1 |

### c.4 Temas que misturam processo e resultado

| Tema | Processo (política, programa, compromisso) | Resultado (desempenho observado) |
|---|---|---|
| E-GHG | Metas de redução | Emissões (t CO2e), intensidade |
| E-ENERGY | Programas de eficiência | Consumo (GJ), % renovável [R4] |
| S-HEALTH-SAFETY | Inspeções de segurança (SV-LF-250a.2) [R3] | TRIR, taxa de lesão de clientes [R3][R7] |
| S-PRIVACY | Conformidade LGPD, políticas | Incidentes, titulares afetados |
| S-CUSTOMER | Práticas de cobrança e cancelamento | Reclamações, retenção |
| S-TRAINING | Programas | Horas por empregado (insumo, não resultado) |
| G-ETHICS | Programa de integridade, canal de denúncias | Sanções, condenações |
| G-COMPENSATION | Existência de metas ESG na remuneração [R31] | Pagamento efetivo vinculado a metas atingidas |
| G-RISK-AUDIT | Política de riscos (Novo Mercado art. 32) [R29] | Ressalvas de auditoria, deficiências materiais |
| S-DIVERSITY | Metas e políticas de diversidade (FRE 7.1.e) [R27] | Composição observada (FRE 10.1, 7.1.d) [R27] |

- **Proposta:** não dividir cada tema em dois. Tornar obrigatório, no nível do
  indicador, o atributo `indicator_kind ∈ {process, output, outcome}` (d.1). Exigir que
  os relatórios e a futura agregação mostrem processo e resultado separadamente.
- **Alternativa considerada:** temas espelhados (E-GHG-POL / E-GHG-PERF). Duplica a
  taxonomia (56 temas) sem ganho, pois a distinção é do indicador, não do tema.

---

## (d) Requisitos para a importação dos 120 indicadores (Fase 2)

### d.1 Campos mínimos do Data Dictionary

| Campo | Conteúdo | Por quê |
|---|---|---|
| `indicator_id` | Identificador estável do SEIB | Rastreabilidade |
| `name`, `definition` | Nome e definição operacional sem ambiguidade | Comparabilidade |
| `theme_ref` | Um tema da taxonomia (único) | Evita dupla contagem por tema |
| `pillar` | E/S/G | — |
| `unit` | Unidade (GJ, t CO2e, %, taxa por milhão de visitas, por 200 mil horas etc.) | Normalização |
| `normalization` | Denominador (receita, m², unidade, visitas, empregados) | Intensidades comparáveis |
| `data_nature` | `reported` / `calculated` / `estimated` / `ai_extracted` | Regra 5 do `CLAUDE.md` |
| `indicator_kind` | `process` / `output` / `outcome` | c.4 |
| `polarity` | Maior é melhor / menor é melhor / não direcional | Evita inversões |
| `materiality_perspective` | `financial` / `impact` / `double`, com justificativa e fonte | Dupla materialidade |
| `sector_materiality_evidence` | Documento e seção que sustentam a materialidade para academias, ou `hypothesis` | (b) |
| `source_frameworks` | Lista de framework + código (p. ex. `SASB SV-LF-130a.1`, `GRI 103`, `FRE 10.1.c`) | Origem e mapeamento |
| `framework_equivalence` | `equivalent` / `partial` / `none` entre frameworks | Não copiar indiscriminadamente |
| `measurement_standard` | Método (p. ex. GHG Protocol Corporate + Scope 2 location/market) | Comparabilidade |
| `boundary` | Consolidação (controle operacional/financeiro), inclusão de franquias | c.2 |
| `period_type` | Exercício, data-base, média | — |
| `derived_from` | Indicadores de origem quando calculado | c.3 (Energia × GEE) |
| `controversy_link` | Se o indicador é afetado por eventos de X-CONTROVERSIES, e como | c.3 |
| `missing_data_policy` | Tratamento de não divulgação (nunca imputar zero ou pior valor por padrão) | (e) |
| `assurance_flag` | Asseguração externa: nível (limitada/razoável) e emissor | Res. CVM 193 art. 6º [R25] |
| `candidate_sources` | `source_id` do registry | Coverage matrix |
| `applicability` | Aplicável / não aplicável ao setor, com justificativa | Não tratar tudo como igualmente material |
| `status` | Candidato / aceito / rejeitado, com justificativa | Governança da lista |

### d.2 Regras de importação

1. Importar a lista **exatamente como fornecida pelo usuário**, com versão e data. As
   adaptações vão para um arquivo de diferenças, não por sobrescrita.
2. Cada indicador recebe um único `theme_ref`. Se não couber em nenhum tema, registrar
   como lacuna da taxonomia, sem forçar.
3. Indicadores equivalentes em vários frameworks são **um** indicador com vários
   `source_frameworks`, não vários indicadores (evita dupla contagem).
4. Teste de duplicidade obrigatório: pares com `derived_from` ou com o mesmo fato
   físico são sinalizados.
5. Nenhum peso é atribuído na importação.

---

## (e) Cuidados metodológicos

1. **Ausência de divulgação ≠ desempenho ruim.** Vários itens ASG do FRE são pratique
   ou explique (1.9.i) [E][R27]. O Anexo ASG declara que a não adoção justificada não
   é infração [E][R31]. Com a revogação do art. 2º da Res. CVM 193, o relatório ISSB
   tornou-se voluntário com justificativa a partir de 2027 [E][R25]. O tratamento
   recomendado [H]:
   - o dado ausente é marcado `not_disclosed`;
   - o dado ausente é reportado à parte (indicador de transparência em G-DISCLOSURE);
   - não é imputado como zero nem como o pior valor;
   - a cobertura é sempre exibida ao lado de qualquer agregação.
2. **Política ≠ resultado.** Existência de código de conduta, política de riscos (Novo
   Mercado arts. 31–32) [E][R29] ou meta ESG na remuneração [E][R31] são indicadores de
   processo. Não substituem o desempenho medido (c.4). [H] Na Fase 3, processo e
   resultado devem ser exibidos separadamente, e processo não pode compensar ausência
   de resultado.
3. **Controvérsia grave não é compensável.** [E] O ISE B3 usa o RepRisk como critério
   de exclusão (RRI-12 meses acima de 59 exclui) e como fator multiplicativo do Score,
   além de excluir empresas envolvidas em incidentes incompatíveis com o índice [R33][R34].
   É um precedente de tratamento não compensatório. [H] Para o SEIB, recomenda-se:
   - classificar a severidade das controvérsias;
   - aplicar às graves uma trava ou sinalização fora da média;
   - nunca permitir que bom desempenho em outros temas as neutralize.
   Os parâmetros dependem de decisão futura (fora de escopo).
4. **Autodeclaração e IA.** Questionários (CDP, ISE B3) são autodeclarados [E][R34].
   Extração por IA não é dado verificado (`CLAUDE.md`, regra 5).
5. **Métodos em revisão.** GHG Protocol Escopo 2 [E][R20], emendas IFRS S2 de
   2025 [E][R10] e GRI 102/103 com vigência em 2027 [E][R1][R3a] mudam definições.
   Séries históricas precisam registrar o método e a versão.
6. **Licenças de uso.** Os termos do ISE B3 vedam usar as informações do site para
   criar índices, dados derivados ou benchmarks sem autorização da B3 [E][R35]. Os
   termos do GHG Protocol vedam arquivar e reproduzir o conteúdo [E][R19]. [H] Exigem
   avaliação antes de qualquer uso desses conteúdos no SEIB.

---

## Referências

Todas acessadas em 2026-11-16.

| # | Documento | URL |
|---|---|---|
| R1 | GRI — Standards (língua inglesa), lista e datas | https://www.globalreporting.org/how-to-use-the-gri-standards/gri-standards-english-language/ e https://www.globalreporting.org/standards/ |
| R2 | GRI — Copyright | https://www.globalreporting.org/copyright/ |
| R3 | The Gym Group — SASB Index 2025 (fonte secundária) | https://www.tggplc.com/media/wcdabg33/2025-sasb-submission-final.pdf |
| R3a | GRI 102: Climate Change 2025 (capa, vigência 01/01/2027) | https://globalreporting.org/pdf.ashx?id=29514 |
| R4 | ISSB ED/2022/S2, Appendix B, Vol. B53 Leisure Facilities | https://www.ifrs.org/content/dam/ifrs/project/climate-related-disclosures/industry/services/issb-exposure-draft-2022-2-b53-leisure-facilities.pdf |
| R5 | SASB — SICS Industry List (10/10/2025) | https://sasb.ifrs.org/wp-content/uploads/2025/10/SICS-Industry-List-10102025.pdf |
| R6 | SASB Standards Navigator | https://navigator.sasb.ifrs.org/ |
| R7 | ISSB — Proposed amendments to the SASB Standards (ED 2025) | https://www.ifrs.org/content/dam/ifrs/project/enhancing-the-sasb-standards/sasb-ed-2025-1-proposed-amends.pdf |
| R8 | IFRS — ISSB issues IFRS S1 and IFRS S2 (26/06/2023); página IFRS S1 | https://www.ifrs.org/news-and-events/news/2023/06/issb-issues-ifrs-s1-ifrs-s2/ e https://www.ifrs.org/issued-standards/ifrs-sustainability-standards-navigator/ifrs-s1-general-requirements/ |
| R9 | IFRS Sustainability Standards Navigator (acesso e licença) | https://www.ifrs.org/issued-standards/ifrs-sustainability-standards-navigator/ |
| R10 | IFRS — Amendments to GHG Emissions Disclosures (IFRS S2), dez/2025 | https://www.ifrs.org/projects/completed-projects/2025/amendments-to-disclosure-of-greenhouse-gas-emissions-s2/ |
| R11 | IFRS — ISSB and TCFD | https://www.ifrs.org/sustainability/tcfd/ |
| R12 | Comissão Europeia — adoção dos ESRS revisados (03/07/2026) | https://finance.ec.europa.eu/news/commission-adopts-revised-sustainability-reporting-standards-reduce-administrative-burdens-eu-2026-07-03_en |
| R13 | EFRAG — Amended/Simplified ESRS; notícia da assessoria técnica | https://www.efrag.org/en/amended-esrs e https://www.efrag.org/en/news-and-calendar/news/efrag-provides-its-technical-advice-on-draft-simplified-esrs-to-the-european-commission |
| R14 | EUR-Lex — Legal notice (reutilização) | https://eur-lex.europa.eu/content/legal-notice/legal-notice.html |
| R15 | EFRAG — Disclaimer | https://www.efrag.org/en/disclaimer |
| R16 | GHG Protocol — Corporate Standard | https://ghgprotocol.org/corporate-standard |
| R17 | GHG Protocol — Scope 2 Guidance | https://ghgprotocol.org/scope-2-guidance |
| R18 | GHG Protocol — Scope 3 Standard | https://ghgprotocol.org/corporate-value-chain-scope-3-standard |
| R19 | GHG Protocol — Terms of Use | https://ghgprotocol.org/terms-use |
| R20 | GHG Protocol — Scope 2 public consultation, summary of feedback (29/07/2026) | https://ghgprotocol.org/sites/default/files/2026-07/S2-ExecutiveSummary-PublicConsultation%20ummaryofFeedback-2026.07.29.pdf |
| R21 | CDP — Disclosure 2026 | https://www.cdp.net/en/disclosure-2026 |
| R22 | CDP — Data licenses | https://www.cdp.net/en/data-licenses |
| R23 | ISSB — Staff paper AP3D, jun/2026 (TNFD no projeto de natureza) | https://www.ifrs.org/content/dam/ifrs/meetings/2026/june/issb/ap3d-consideration-tnfd-framework-standard-setting-nature-related-disclosures.pdf |
| R24 | CVM — Resoluções 217 e 218/2024 (CBPS 01 e 02) | https://conteudo.cvm.gov.br/legislacao/resolucoes/resol217.html e https://conteudo.cvm.gov.br/legislacao/resolucoes/resol218.html |
| R25 | CVM — Resolução 193, texto consolidado (alterações 219/24, 227/25, 244/26) | https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/resolucoes/anexos/100/resol193consolid.pdf |
| R26 | Lei 9.610/1998, art. 8º, IV | https://www.planalto.gov.br/ccivil_03/leis/l9610.htm |
| R27 | CVM — Resolução 59, texto consolidado (FRE itens 1.9, 7.1, 10.1) | https://conteudo.cvm.gov.br/export/sites/cvm/legislacao/resolucoes/anexos/001/resol059consolid.pdf |
| R28 | CVM — Resolução 80 | https://conteudo.cvm.gov.br/legislacao/resolucoes/resol080.html |
| R29 | B3 — Regulamento do Novo Mercado (arquivo Versão 2023; vigência 02/01/2018) | https://www.b3.com.br/data/files/ED/C4/C1/2D/F99068101BBF1068AC094EA8/Regulamento%20do%20Novo%20Mercado%20_Versao%202023_.pdf |
| R30 | B3 — Revisão dos regulamentos dos segmentos especiais | https://www.b3.com.br/pt_br/regulacao/regulacao-de-emissores/atuacao-normativa/revisao-dos-regulamentos-dos-segmentos-especiais-de-listagem.htm |
| R31 | B3 — CVM aprova medidas ASG (Anexo ASG), 20/07/2023 | https://www.b3.com.br/pt_br/noticias/cvm-aprova-medidas-propostas-pela-b3-para-aumentar-diversidade-em-diretoria-e-conselhos-de-administracao-de-empresas-listadas.htm |
| R32 | Código Brasileiro de Governança Corporativa — Companhias Abertas (IBGC, 2016) | https://www.anbima.com.br/data/files/F8/D2/98/00/02D885104D66888568A80AC2/Codigo-Brasileiro-de-Governanca-Corporativa_1_.pdf |
| R33 | ISE B3 — Metodologia (ago/2026) | https://iseb3-site.s3.amazonaws.com/Metodologia_Novo_ISEB3_2026.pdf |
| R34 | ISE B3 — Diretrizes 2026 | https://iseb3-site.s3.amazonaws.com/Diretrizes_Novo_ISEB3_2026.pdf |
| R35 | ISE B3 — Termos de Uso | https://iseb3-site.s3.amazonaws.com/termos-de-uso-iseb3.pdf |
| R36 | SBTi — Standards and guidance | https://sciencebasedtargets.org/standards-and-guidance |
| R37 | CFC — Comitê Brasileiro de Pronunciamentos de Sustentabilidade | https://cfc.org.br/comite-brasileiro-de-pronunciamentos-de-sustentabilidade-cbps/ |
