# Referências ESG–valuation → insumos do módulo Financial Transmission

| Campo | Valor |
|---|---|
| Status | Rascunho metodológico. **Requer decisão do usuário (§3.3, §6) e revisão do `architect`/`independent-auditor`** |
| Autor / data | `financial-analyst`, 2026-11-16 |
| Fontes | `ref-mckinsey-five-ways-esg-value`, `ref-kpmg-esg-lens-business-valuations`, `ref-itau-asset-climate-scenarios` (`registry/sources/methodology_references.yaml`). PDFs restritos em `data/restricted/user-provided/inbox/2026-11-17_metodologia_esg_valuation/` |
| Liga-se a | `FINANCIAL_TRANSMISSION.md` (§1.2 canais, §4 controles D1–D8); Proposta v1.0 §4.1 (FMS) e §12; nota restrita `bank_reports_smartfit.md` |
| Fora de escopo | Valuation próprio, preço-alvo, recomendação, scoring ESG |

Rótulos: **[EVIDÊNCIA-CIT]** estudo empírico citado pela publicação (não relido aqui) ·
**[OPINIÃO]** afirmação ou número da consultoria/gestora sem método publicado ·
**[HIPÓTESE]** leitura do SEIB · **[BASE]** valor da `data/gold/indicator_values.parquet`
(`entity_id = smartfit`; quase todo `ai_extracted`, `unverified`) · **[CALC]** conta feita
aqui com valores [BASE]. Páginas = página do PDF.

## 1. Fichas

### 1.1 McKinsey — *Five ways that ESG creates value*
- **Autoria:** W. Henisz; T. Koller e R. Nuttall (sócios da McKinsey, p.10). McKinsey Quarterly 2019, n.4. Cópia: 10 p., impressão EBSCO de 19/09/2020.
- **Tese:** ESG liga-se ao fluxo de caixa por cinco canais: receita, custos, intervenção regulatória/legal, produtividade dos empregados e otimização de investimento (p.2). Os canais são um checklist sistemático, não garantia de que cada um se aplique (p.2). O lado negativo (eventos adversos, quedas de valor) pede cenários para choques no lucro operacional (p.7).
- **Evidência usada:** meta-análise de Friede et al. (2015) e Khan, Serafeim e Yoon (2016) para retornos; Edmans (2011) para satisfação de empregados (2,3–3,8% a.a. acima dos pares, p.4); Chava (2014) e outros para spreads de crédito (p.8). Tudo **[EVIDÊNCIA-CIT] de associação**, e já catalogado em `FINANCIAL_TRANSMISSION.md` §7.
- **Limitações:** os números mais citáveis são **[OPINIÃO]** sem método no texto: até 60% do lucro operacional afetado por custos de insumos/água/carbono (p.3), cerca de 1/3 dos lucros em risco por intervenção estatal (p.4), cerca de 30% do valor destruído por mau engajamento externo (p.7). Os exemplos são anedóticos e selecionados (3M, Unilever, Neste, FedEx), de setores intensivos em recursos. O texto não trata de taxa de desconto nem de dupla contagem. Viés de quem publica: consultoria que vende estratégia ESG.
- **Uso no SEIB:** taxonomia de canais e lembrete de que o cenário de base de "não fazer nada" se deteriora (p.5). **Não** usar os percentuais como parâmetro.

### 1.2 KPMG — *Incorporating an ESG lens in business valuations*
- **Autoria:** KPMG Advisory N.V. (equipe de Valuations dos Países Baixos), 2020, 4 p. Republicado em 2021 pela KPMG Hong Kong.
- **Tese:** a prática comum de embutir ESG como prêmio na taxa é "mais prática", mas a KPMG recomenda ajustes **explícitos no fluxo de caixa** (p.2), linha a linha (receita, impostos/multas, CAPEX adicional). É preciso evitar contar o mesmo risco na taxa, inclusive o que o beta setorial já capta (p.3). A subjetividade se trata com **cenários ponderados por probabilidade** (p.3).
- **Evidência usada:** nenhuma empírica. Casos de mídia (Dieselgate, multa ao Google) e uma tabela declaradamente ilustrativa (p.2).
- **Limitações:** nota comercial (a p.4 oferece o serviço). Não discute múltiplos, valor terminal, horizonte, nem como estimar as probabilidades. Sugere redes sociais e IA para avaliar materialidade (p.3), um critério fraco que conflita com a regra 5 do `CLAUDE.md` (extração por IA não é dado verificado).
- **Uso no SEIB:** base da regra operacional de §3.

### 1.3 Itaú Asset — *Integração de Cenários Climáticos nos Investimentos*
- **Autoria:** Itaú Asset Management, 48 p. Sem data na capa; conteúdo de 2021 (IPCC AR6, carteira Ibovespa de abr/2021; PDF criado em 19/11/2021).
- **Tese:** a ferramenta proprietária avalia empresas e carteiras em três cenários (1,5 °C, 2 °C e BAU, pp.8–9), com uma matriz de materialidade setorial de seis macro drivers climáticos (pp.7–8). A precificação de emissões é apontada como o principal tema para os resultados, com alta incerteza de escopo, valor e prazo (p.8). Os impactos são calculados empresa a empresa e levados a VPL e a EBITDA da carteira até 2050 (pp.12–13).
- **Evidência usada:** cenários científicos de preço de carbono (IPCC SR15 e LSE/Grantham, p.10), preços praticados (Banco Mundial 2021, pp.10–11), estatísticas de desastres (UNDRR, Munich Re). O resultado da carteira é **[OPINIÃO]** de modelo proprietário.
- **Limitações:** parâmetros por empresa, probabilidades e taxa de desconto não são divulgados. O BAU "não possui base científica" (p.9). As faixas de preço do IPCC SR15 são enormes (1,5 °C em 2030: 135–6.050 USD/tCO2e, p.10). O exemplo de transmissão (p.12) divide um impacto anual pela taxa de desconto, o que é uma perpetuidade simplificada. O gráfico de EBITDA (p.13) não tem unidade no eixo. **NGFS** aparece só nas referências (p.47), não como cenário usado. Viés: gestora que vende produtos ESG. Não há setor "academias" na matriz (p.8).

## 2. Correspondência: canais McKinsey × SEIB §12 × Data Dictionary × modelo × base

Disponibilidade na base: **sim** = série com perímetro de grupo ou país relevante; **parcial** = ano, país ou perímetro incompleto, ou estimativa da companhia; **não** = ausente.

| Canal McKinsey (p.2, Exh.2) | Canal SEIB §12 | IDs (Data Dictionary v1.0) | Linha do modelo | Smart Fit na base |
|---|---|---|---|---|
| 1. Receita | Experiência do cliente; Acessibilidade | S25, S26, S27, S28, S29, S30, S31–S33 | Receita (alunos × ticket); crescimento no valor terminal | S25 **sim** (2021–25; 5,21 mi em 2025, RI p.2); S26 **parcial**; S30 **parcial** (marca Smart Fit; NPS 73 em dez/25, RI p.7); S27, S28, S29, S32, S33 **não**; churn **não** (não divulgado) |
| 2. Custos | Eficiência energética; Gestão hídrica; Climatização | E01–E10, E21–E26 | OPEX → EBITDA | E01 **parcial** (275.660 MWh em 2025, 1.206 próprias, exceto Peru, Relatório Sust. p.41); E05 **sim** (30,11% renovável em 2025); E06, E07 **sim** (608 unid. automatizadas em 2025); E08 **parcial** (estimativa da cia vs. 2019); E21/E25 **parcial** (BR/MX); gasto em R$ com energia e água **não** |
| 3. Regulação e jurídico | Acidentes; Regulação | S16, S17, S22, S28, S35, S36, G11, G12; E11–E14 (carbono) | Contingências/provisões; OPEX de conformidade; tributos | S17, S35 **parcial** (618 lesões de clientes em 2024); S36 **sim** 2024–25; S22 **parcial** (só processos relevantes do FRE); G12 **parcial**; E11–E14 **parcial** (2025, só BR); provisão total e perda possível **não** |
| 4. Produtividade | Turnover | S01–S05, S10–S13 | OPEX de pessoal (reposição, treinamento); receita (indireto) | S01 **sim** (22.681 em 10 países em 2025, Rel. p.46); S02 **sim** BR 2023–25 (49,03% em 2025) e grupo 45% (FRE 2025 p.301); S10 **parcial**; S05 e despesa de pessoal **não** |
| 5. Investimento e ativos | Equipamentos; Climatização (CAPEX) | E20, E34, E35, E38, E40, G37, G38 | CAPEX; D&A; vida útil; *impairment*; valor terminal (reinvestimento) | FIN-CAPEX **sim** (manutenção R$345,9 mi e expansão R$1.915,6 mi em 2025, RI p.30); FIN-DA **sim**; E34 **parcial**; E35, E38, E40 **não** |
| — (fora dos 5) | Governança | G01–G10, G16, G17, G26 | Taxa de desconto (só via §3.3); ROIC (alocação) | G01–G10, G17 **sim/parcial** |
| — | — | S-CUSTOMER (tema provisório) | Capital de giro (recebíveis de cartão, receita diferida) | Recebíveis **não** (DFP) |

Leitura: o artigo da McKinsey cobre **fluxo de caixa**, não **taxa**. Capital de giro e
governança ficam fora dos cinco canais; no SEIB eles vêm do `FINANCIAL_TRANSMISSION.md`.
O canal 2 é o mais bem documentado na base. Os canais 1 e 3 têm o maior efeito
potencial, mas os dados críticos (churn, ticket, provisões) **faltam**. [HIPÓTESE]

## 3. KPMG: onde ajustar, dupla contagem e regra para o SEIB

### 3.1 O que a KPMG propõe
| Ponto de ajuste | Posição da KPMG | Página |
|---|---|---|
| Fluxo de caixa | Preferido. Ajuste explícito por fator material: receita (S), impostos/multas (G), CAPEX de adaptação a 2 °C (E) | p.2 |
| Taxa de desconto | Prêmio ESG é comum e "prático", mas não é recomendado; se usado, verificar o que o beta setorial já capta | pp.2–3 |
| Múltiplos | Não tratado | — |
| Valor terminal | Não tratado (o DCF projeta até a perpetuidade, p.1) | — |
| Cenários | Avaliações por cenário com pesos de probabilidade ligados à materialidade; exemplo 50/50 (p.3) | p.3 |

### 3.2 Dupla contagem: o problema no caso Smart Fit
Os WACC dos bancos vão de 9,9% (MS) a 14,6% (GS), e o Bradesco usa Ke de 15,5%. São
cerca de 4,7 p.p. entre WACC, segundo `bank_reports_smartfit.md` §2.7 (estimativas de
analista; o 9,9% pode estar em base USD, a verificar). Nenhum dos bancos tem componente
ESG explícito. Consequências [HIPÓTESE]:
1. Um prêmio ESG de algumas dezenas de pontos-base na taxa não se distingue do ruído entre os bancos. Ele não é identificável nem auditável.
2. O beta, o prêmio de risco e o risco-país já captam parte do risco ESG sistemático (D7). Qualquer prêmio adicional exigiria provar que o risco não está nesses componentes.
3. Os riscos ESG da Smart Fit mapeados até aqui são operacionais e idiossincráticos (energia, pessoal, contencioso, clima local). Em teoria de finanças, risco diversificável não entra na taxa: entra no fluxo ou nos cenários.

### 3.3 Regra operacional proposta (HIPÓTESE, para decisão do usuário)
- **R1 — Fluxo primeiro.** Todo efeito ESG com mecanismo, dado e parâmetro externo citável entra como linha explícita no fluxo (receita, OPEX, CAPEX, capital de giro, tributos/provisões), no formato da tabela KPMG (p.2). Cada linha registra fator, ID do indicador, base (histórico ou consenso, D6), horizonte e fonte de cada parâmetro.
- **R2 — Taxa só por exceção.** O SEIB não aplica prêmio nem desconto ESG na taxa. A exceção é um risco **não diversificável**, documentado, que não esteja no beta/ERP/CRP nem no fluxo (D1, D7). Nesse caso o prêmio entra **em vez** do ajuste de fluxo, nunca somado a ele.
- **R3 — Cauda em cenários.** Eventos de baixa probabilidade e alto impacto (eventos climáticos extremos, sanção regulatória relevante, incidente com dados biométricos) vão para cenários ponderados (KPMG p.3), com probabilidades explícitas e sensibilidade aos pesos. Não entram no caso base nem na taxa.
- **R4 — Múltiplos e valor terminal.** Múltiplos de pares não recebem ajuste ESG (D2); servem só de checagem. No valor terminal entram apenas efeitos **persistentes** (margem de energia em regime, reinvestimento em equipamentos, crescimento de alunos). Efeitos transitórios se esgotam no período explícito.
- **R5 — Neutralidade quanto à taxa.** Como a equipe ainda não escolheu o WACC, cada ajuste ESG é reportado como ΔEBITDA/ΔFCF em faixa e, quando houver modelo, como ΔVP nos dois extremos da faixa dos bancos (9,9% e 14,6%). Isso mostra que a conclusão ESG não depende da taxa escolhida, sem criar uma taxa própria.
- **R6 — Rastreabilidade.** Os campos `channel` (único), `already_in_financials` e `lease_basis` de `FINANCIAL_TRANSMISSION.md` §4–5 são obrigatórios em cada ajuste.

## 4. Itaú Asset: cenários climáticos e aplicação à Smart Fit

### 4.1 O que o white paper usa
| Elemento | Conteúdo | Página |
|---|---|---|
| Cenários | 1,5 °C e 2 °C (premissas científicas, predomínio de risco de transição) e BAU (preços de mercado, transição lenta, risco físico maior) | p.9 |
| Preço de carbono | 2 °C em 2030: LSE 40–80 e IPCC 15–220 USD/tCO2e; 2050: LSE 100–250 e IPCC 45–1.050. BAU: preços atuais, geralmente abaixo de 40 USD/tCO2e | pp.10–11 |
| Risco físico | Incidência de eventos extremos com CAGR de 0,3% (1,5 °C), 0,6% (2 °C) e 1,5% (BAU) | p.12 |
| Fórmula (exemplo) | Impacto = receita perdida por interrupção (ano 0) × % ligado a eventos extremos × (1 + variação da incidência), descontado | p.12 |
| Outras variáveis | Ecoeficiência (energia, água), ciclo hidrológico, padrão de consumo, insumos agrícolas | pp.7–8 |
| Horizonte | 2021–2050 (gráfico de EBITDA do Ibovespa) | p.13 |
| Repasse | Parte do impacto pode ser repassada à cadeia | p.13 |

### 4.2 Canais materiais para uma rede de ~2 mil academias na América Latina [HIPÓTESE]
Base: 2.084 academias em 2025, sendo 1.683 próprias e 401 franquias (RI p.10). O número
de 17 países vem da delegação e não foi verificado na base; o Bradesco cita 16. A matriz
do Itaú (p.8) não tem "academias". Como o setor combina serviço ao consumidor com imóvel
alugado e climatizado, combinamos as linhas "Consumo" e "Imobiliário":
| Canal | Transmissão | Material? | Dado na base | Falta e onde buscar |
|---|---|---|---|---|
| Custo de energia e climatização (transição + crônico) | OPEX = MWh × tarifa; calor eleva a carga de HVAC | **Sim**, curto e médio prazo | E01 [CALC] ≈ 229 MWh/unidade/ano (275.660 MWh ÷ 1.206 unidades, 2025); E05, E07, E08 | Gasto em R$ (DFP, nota de custos por natureza); tarifa por país e distribuidora (ANEEL e reguladores nacionais: CRE/MX, CREG/CO, Osinergmin/PE, CNE/CL); graus-dia por unidade |
| Carbono, Escopo 1 (fugitivas) | Gás refrigerante regulado; troca de equipamento | **Sim (achado)**: fugitivas = 13.758 de 18.714 tCO2e do Escopo 1 BR em 2025 (73,5%) [BASE/CALC] | E11 (BR, 2025) | Tipo de gás e calendário regulatório de HFC por país (`esg-specialist`); inventário fora do BR |
| Carbono, Escopo 2 | Preço de carbono repassado na tarifa elétrica (indireto) | Médio prazo; depende do mix da rede | E12 = 5.634 tCO2e (BR, 2025, método não declarado) | Fatores de rede por país; método location × market (E12/E13) |
| Carbono, Escopo 3 | Franquias e resíduos; risco reputacional e contratual | Baixo no fluxo próprio | E14 = 30.712 tCO2e (BR, 2025; 5 categorias) | Escopo 3 fora do BR; regra de perímetro das franquias |
| Risco físico agudo | Fechamento temporário (receita), reparo (CAPEX/OPEX), seguro | **Sim**, localizado; terremoto na Colômbia no 3T26 citado pelo GS (nota restrita) | E38, E40 **não** | **Georreferenciamento das unidades** (`geospatial-climate`); cláusulas de dano nos contratos de aluguel; apólices (FRE/DFP) |
| Ciclo hidrológico | Água em vestiários; racionamento | Médio prazo, regional | E21 = 777 ML (478 unidades BR, 2025); E27 (texto) | Tarifas de água; estresse hídrico por unidade (Aqueduct, via `geospatial-climate`) |

Tradução em premissas (R1): o custo de energia vira premissa de **OPEX por unidade por
país**, e o risco físico vira **dias de fechamento × receita por unidade-dia** em
cenários (R3). O preço de carbono só entra se houver vetor de repasse identificado
(tarifa ou regulação de HFC); emissões absolutas não se convertem automaticamente em
custo. Ordem de grandeza [CALC], apenas estrutural: Escopo 1+2 BR 2025 =
24.349 tCO2e × 40–80 USD/tCO2e (LSE, 2 °C, 2030) ≈ USD 1,0–1,9 mi/ano, **se** houvesse
precificação plena sem repasse. A comparação com o EBITDA exige câmbio datado (PTAX/BCB)
e a cobertura dos outros países.

## 5. Análises de sensibilidade ESG → valuation (próximo ciclo)

Todas produzem **faixas**. O EBITDA de referência é o ajustado pré-IFRS 16 de R$2.292,1 mi
em 2025 (FIN-EBITDA, RI p.26; `lease_basis` explícito, D8). Nenhuma estabelece causalidade.
| # | Fórmula | Insumos (ID → valor [BASE]) | Parâmetros externos (fonte) | O que NÃO se conclui | Saída |
|---|---|---|---|---|---|
| A1 Energia × automação | ΔEBITDA = Σ_país N_adotantes × MWh/unid × %redução × tarifa − OPEX de manutenção; VPL = ΔEBITDA anual descontado − CAPEX de automação | E01/CTX ≈ 229 MWh/unid (2025); E07 = 608 automatizadas de 1.683 próprias (36%); E08 = 14.261 MWh em 416 unid. ≈ 34 MWh/unid ≈ 15% [CALC] | Tarifa por país (reguladores, §4.2); CAPEX de automação: **falta** (RI ou fornecedores) | E08 é estimativa da companhia contra 2019, sem normalização climática; as unidades automatizadas não foram sorteadas (viés de seleção); perímetros diferem entre anos | ΔEBITDA em R$ e em % do EBITDA; *payback*; ΔROIC |
| A2 Turnover × reposição | Custo = headcount × turnover × custo unitário de reposição; sensibilidade de ±1 p.p. e ±5 p.p. | S01 = 22.681 (2025); S02 = 49,03% BR / 45% grupo; S10 (horas) | Custo unitário de reposição: **falta** (salário S05, encargos, horas de treinamento; literatura de RH a pesquisar pelo `research`) | Não prova que turnover menor eleva NPS ou receita; BR tem dois headcounts divergentes (11.754 no relatório × 10.652 no FRE) | ΔOPEX de pessoal em faixa |
| A3 Churn/NPS × receita | Alunos em regime = captação ÷ churn → ΔReceita ≈ Receita × (−Δchurn ÷ churn); cenários de ±0,5 p.p. no churn mensal | S25 = 5,21 mi (2025); S30 = NPS 73 | Churn e ticket: **falta** na base (release/RI; o banco cita ticket de R$150, estimativa A8); elasticidade NPS→churn: **falta** | A correlação NPS–churn não foi testada; o mix TotalPass e o preço confundem; NPS de marca não é por unidade | ΔReceita e ΔEBITDA (margem incremental a definir) em faixa |
| A4 Contingências × provisão | ΔFCF = Δ(adições − reversões) + baixas pagas; cenário de cauda: x% da "perda possível" se materializa (R3) | S22 = R$0,42 mi (só processos relevantes, FRE 2025 p.176); S35 = 618 lesões (2024); S36 = 51 queixas de privacidade (2025) | Provisão total por natureza e perda possível: **falta** (DFP, nota de provisões; FRE 4.3–4.7); reclamações S28 (consumidor.gov.br, Procon, Profeco): **falta** | O que já está provisionado não entra de novo (D4, `already_in_financials`); reclamação não é passivo | ΔFCF em faixa por cenário |
| A5 CAPEX × vida útil | CAPEX de manutenção/unid = 345,9 ÷ 1.545 unidades próprias médias ≈ R$0,22 mi [CALC]; Δ = valor de reposição dos equipamentos/unid × (1/N₁ − 1/N₂) × unidades | FIN-CAPEX (manutenção 2024–25); FIN-DA = R$1.757,2 mi; E34 = 0,83 t de equipamentos (2025) | Vida útil (E35): **falta** (nota de imobilizado da DFP); fração de equipamentos no CAPEX/unid: **falta** primária (o Bradesco estima 1/3) | Circularidade não reduz CAPEX automaticamente; leasing de equipamentos fica na dívida da companhia | ΔCAPEX, ΔFCF, ΔROIC; reinvestimento no valor terminal |

Cenário físico (opcional, depende do georreferenciamento): Δreceita = receita por
unidade-dia × dias de fechamento × unidades expostas × (1 + CAGR de incidência do Itaú,
p.12), tratado por R3.

## 6. Perguntas ao usuário
1. **Abordagem de valuation:** DCF (FCFF) com múltiplos como checagem, ou outra? Define se R4 e R5 se aplicam.
2. **Horizonte:** quantos anos de período explícito? O clima (Itaú, até 2050) excede qualquer DCF de 5–10 anos. Os cenários longos devem afetar só o valor terminal?
3. **IFRS 16:** modelar pré-IFRS 16 (aluguel no OPEX, como os bancos) ou pós? Isso muda a margem de comparação dos ajustes de energia e o tratamento da dívida (passivo de arrendamento de R$6.274 mi em 2025, DFP).
4. **WACC:** aprova a regra R2 (sem prêmio ESG na taxa) e R5 (reportar nos extremos 9,9%/14,6%)?
5. **Citação dos relatórios de bancos:** podem ser citados nominalmente no relatório do CFA (banco, data, página) ou só de forma agregada e anônima? Os termos de uso desses relatórios são desconhecidos.
6. **Publicações de referência:** podem ser citadas com página? McKinsey e KPMG proíbem redistribuição; a citação curta é o uso previsto.
7. **Coleta adicional:** autoriza pedir à RI churn, ticket, gasto de energia por país e CAPEX de automação, e acionar `geospatial-climate` para georreferenciar as unidades?
