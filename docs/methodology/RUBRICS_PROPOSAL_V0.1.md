# Rubricas para indicadores de gestão e processo — proposta v0.1 (PARA DECISÃO DO USUÁRIO)

- **Estado:** proposta do `esg-specialist`, 2026-11-17. **Nada aqui foi aprovado.** Nenhum
  resultado oficial muda; o motor não lê nenhum arquivo desta proposta.
- **Arquivo estruturado:** [`config/scoring/rubrics_v0.1_proposal.yaml`](../../config/scoring/rubrics_v0.1_proposal.yaml)
  (`status: proposed`, `read_by_engine: false`).
- **Base lida:** [`indicator_matrix_v0.3.yaml`](../../config/scoring/indicator_matrix_v0.3.yaml),
  dicionário (`registry/indicators/dictionary/seib_data_dictionary_v1.0.yaml`),
  [`SCORING_METHOD_V0.2.md`](SCORING_METHOD_V0.2.md), [`pilot_v0.5.yaml`](../../config/scoring/pilot_v0.5.yaml),
  [reauditoria v0.4](../audits/2026-11-17-reauditoria-v0.4-ciclo-2.md) (W-1 a W-3),
  [resposta v0.5](../phase-2/17_V04_REAUDIT_RESPONSE.md), `src/seib/scoring/aggregate.py` e
  `engine.py`, `exports/ciclo2/indicator_matrix_long.csv` e `pillar_scores.csv`.
- **Escopo:** exclusivamente ESG. Nada aqui estima valor, preço ou custo de capital.

## 0. Resumo para decisão

1. Dos 102 indicadores fora da nota de pilar, **2 são rubricáveis agora (A)**, **8 com
   ressalva ou decisão sua (B)** e **92 não devem pontuar (C)**. A maioria dos C é contexto,
   evento (já no painel de risco), disclosure (já no DDQ), alternativa de um grupo de
   sobreposição ou indicador cujo nível é ditado pela lei do país.
2. **Lote A: G27** (remuneração variável ligada a ESG) e **G39** (supervisão ESG pelo
   conselho). Ambos têm evidência localizada na base para 4 a 6 das seis empresas em 2025.
3. **Nem com todas as rubricas os pilares E e S chegam a 50%** em 2025. Teto estimado,
   depois de coleta dirigida e com hipóteses otimistas: E 30–40% (Viva 0%), S 33%. O motivo
   não é falta de rubrica: água e resíduos não são divulgados pelos pares (dois declaram não
   material), energia e clima têm problemas de perímetro, e os indicadores sociais de
   resultado não são comparáveis.
4. **G já fecha (60%).** O lote A eleva a cobertura de G para 86,7% (53,3% para quem não tem
   G27), mas desloca o peso: cada rubrica passaria a valer 1/3 do pilar e os cinco
   indicadores de conselho dividiriam o terço restante. Acrescentar o lote B em G pode
   **derrubar** a Viva abaixo de 50% (temas novos entram na base mesmo sem dado).
5. **Nenhum indicador está pronto para nota sem uma "passada de rubrica"** uniforme nas
   seis empresas: a base foi coletada para outros fins, e atribuir nível com ela daria
   limites inferiores — o defeito que a W-1 apontou no G09.

## 1. Princípios da rubrica

### 1.1 Escala única: níveis 0–3, cumulativos, mapa fixo

| Nível | Nota | Significado genérico |
|---|---|---|
| 0 | 0 | Evidência positiva de que a prática não existe ou não atende ao mínimo da rubrica |
| 1 | 33,3 | Prática formalizada e verificável |
| 2 | 66,7 | Prática implementada com elemento quantificado ou cadência definida |
| 3 | 100 | Prática com evidência de atuação/abrangência no exercício |

- **Por que quatro níveis:** cada degrau exige um artefato distinto e verificável
  (declaração → documento formal → número ou cadência → atuação no exercício). Sem nível
  do meio, o avaliador não "estaciona" casos duvidosos no centro.
- **Alternativas consideradas:** 0/50/100 (mais robusta entre avaliadores, mas com n = 6
  gera empate total com frequência — e empate retira o indicador); 0–4 (mais fina, exige
  mais julgamento e mais evidência do que os relatórios dão); checklist com pontos por
  item (usado só no G31, onde os elementos não formam escada).
- **Como o nível vira nota:** mapa fixo absoluto (como G07 e G22 hoje), **não** percentil
  por posto. Ranquear níveis ordinais exageraria: uma diferença de um nível viraria até
  100 pontos. Custo: o pilar passa a misturar notas relativas (percentil, média 50 entre
  os pares por construção) e absolutas (nível); isso já acontece com G07 e fica declarado.
  Alternativa para você: aplicar posto médio aos níveis (decisão D2).
- **Publicação igual à dos demais:** o motor já exige ≥ 4 pares também nos mapas fixos
  (`score_fixed_map(..., min_peers=4)` em `engine.py`). ≥ 4 empresas com nível → nota;
  3 → descritivo; < 3 → só dados. **Empate total → indicador retirado do exercício**
  (`drop_if_all_tied_applies_to_fixed_maps: true`), sem nota e sem cobertura.
- **Não reduz critérios:** 4 pares e 50% de cobertura ficam como estão.

### 1.2 Ausência e disclosure separados do desempenho

- **Sem evidência positiva, sem nível.** Documento lido e item não tratado = "não
  divulgado" (categoria de ausência da §2 da metodologia), sem nota, sem zero.
- **Nível 0 só com evidência positiva:** (a) a empresa declara que não tem a prática
  ("não adota critérios ambientais na triagem de fornecedores"), ou (b) a empresa divulga
  algo sobre o item que não atende ao nível 1 (ex.: "meta" sem valor nem prazo).
- **Assimetria conhecida (decisão D3):** quem reporta sob ESRS (Basic-Fit; SATS cita
  ESRS GOV-3) é obrigado a declarar ausências e por isso recebe nível 0 com mais
  frequência; quem silencia fica sem nota. O DDQ continua a medir o silêncio, e a
  cobertura do pilar cai para quem silencia. Alternativa: tratar declaração de ausência
  como silêncio — elimina a assimetria, mas a rubrica passa a pontuar só quem tem a
  prática (viés para cima) e perde pares.

### 1.3 Evidência mínima por nível (contra o "texto bonito")

1. Documento oficial da empresa referente ao exercício (fotografias de governança: janela
   de 6 meses da H6.3b), com `document_id`, página e trecho literal que contenha o
   critério.
2. Futuro e intenção ("will", "planeja", "em desenvolvimento", "a definir") nunca
   satisfazem nível ≥ 1; podem sustentar nível 0.
3. Adjetivo sem elemento verificável (número, órgão nomeado, cadência, data) não conta.
4. Fonte de terceiros só onde a rubrica a nomeia (ex.: painel público da SBTi no E19).
5. Nível ≥ 2 exige segunda leitura (pessoa ou verificação registrada).
6. **Passada de rubrica obrigatória:** o nível só é atribuído depois de ler as mesmas
   seções definidas para as seis empresas. Nível derivado de coleta parcial é limite
   inferior e não pontua (lição da W-1).
7. Natureza do dado do nível: julgamento do analista sobre observações. Proposta:
   `calculated`, com as observações-insumo e `rubric_version`; decisão do `data-engineer`.

### 1.4 Regra única e piso legal

- A mesma rubrica vale para as seis empresas e jurisdições (BR, NL, US, UK, NO, AU).
- **Elemento que é obrigação legal em qualquer das seis jurisdições não pode ser critério
  de nível.** Recomendação de código de governança (comply-or-explain) não é lei, mas a
  influência é registrada caso a caso.
- Indicador cujo nível seria ditado sobretudo pelo regime fica em C (G26, G22, G08, S14,
  S31…) ou é adiado (G38).

### 1.5 Dupla contagem

- Uma unidade por `overlap_group` (regra do motor). Política, meta e resultado do mesmo
  tema não contam três vezes: no máximo **uma unidade de gestão por tema**, ao lado do(s)
  resultado(s).
- Rubrica **nunca substitui** indicador de resultado ausente (a regra H2.1 já impede o não
  preferido de substituir o preferido).
- Grupos propostos: `esg_incentives` (G27), `board_esg_oversight` (G39; os aspectos ESG do
  G08 viram evidência), `climate_target` (E19, separado de `esg_targets`), `esg_targets`
  (G24 preferido, sem clima; G25 não pontua), `whistleblowing` (S23 preferido; S24 e G15
  viram evidência do nível 3), `supplier_assessment_env` (E37) e
  `supplier_assessment_social` (S38) no lugar de `supplier_assessment` (G35, integrado, não
  pontua; S20 e S37 também não), `ethics_training` (G13), `privacy_security_controls`
  (G31), `climate_risk_mgmt` (G38; G28 não pontua).

### 1.6 Efeito do peso igual por tema (atenção)

`aggregate.unit_weights` divide o pilar igualmente entre os temas **que têm ao menos uma
unidade** e, dentro do tema, entre as unidades. Consequências:

- Rubrica sozinha num tema novo ganha um tema inteiro: G27 e G39 valeriam 1/3 do pilar G
  cada (lote A); E37 valeria 1/5 do E; S38, 1/4 do S; G13, 1/4 do G (lote B).
- Tema novo entra na base mesmo para quem não tem dado: a cobertura dessa empresa cai.

## 2. Triagem dos 102 indicadores fora da nota

A = rubricável agora · B = rubricável com ressalva/decisão · C = não deve pontuar.
"Regime" = nível ditado pela lei do país de listagem.

### 2.1 Ambiental (33: A 0 · B 2 · C 31)

| ID | Indicador | Hoje | Veredito | Motivo |
|---|---|---|---|---|
| E01 | Consumo total de energia | context_only | C | Absoluto de escala |
| E03 | Consumo por aluno | context_only | C | Dupla contagem (energy_intensity; E02 preferido); aluno ativo heterogêneo |
| E04 | Consumo por área | context_only | C | Dupla contagem; sem dado de área |
| E06 | % unidades com renovável | context_only | C | Dupla contagem com E05 (dicionário) |
| E07 | Climatização automatizada | context_only | C | Adoção de tecnologia em tema com dois resultados (E02, E05); dicionário: não substitui resultado; 2 pares |
| E08 | Economia atribuída à automação | not_scored | C | Estimativa contrafactual |
| E09 | Monitoramento energético | context_only | C | Infraestrutura de medição: DDQ |
| E10 | Variação do consumo | not_scored | C | Trajetória bruta penaliza expansão; sem série like-for-like |
| E11 | Escopo 1 | context_only | C | Absoluto; insumo de E16 |
| E12 | Escopo 2 location | context_only | C | Absoluto; insumo de E16 |
| E13 | Escopo 2 market | context_only | C | Absoluto; alternativa |
| E14 | Escopo 3 | context_only | C | Absoluto; cobertura de categorias heterogênea |
| E15 | Carbono por receita | context_only | C | Alternativa em ghg_intensity; moeda |
| E17 | Variação das emissões | not_scored | C | Trajetória (dicionário) |
| E18 | Cobertura do inventário | context_only | C | DQS/disclosure: DDQ |
| E19 | Metas climáticas validadas | context_only | **B** | Ordinal objetivo no próprio dicionário; mas uso proposto diz "separado de desempenho" (D6a) |
| E20 | Investimentos em descarbonização | context_only | C | Input monetário, não comparável sem câmbio |
| E21 | Captação de água | context_only | C | Absoluto |
| E23 | Água por aluno | context_only | C | Alternativa; sem dado |
| E24 | Água por visita | context_only | C | Alternativa; visitas não divulgadas |
| E25 | Telemetria hídrica | context_only | C | DDQ |
| E26 | Reúso de água | not_scored | C | Conceito a validar (dicionário); 0–1 par |
| E27 | Estresse hídrico | materiality_input | C | Exposição (FMS/IMS) |
| E28 | Planos de gestão hídrica | context_only | C | Depende de E27 (inexistente); água declarada não material por 2 pares; sem dado |
| E29 | Resíduos totais | context_only | C | Absoluto |
| E32 | % para aterro | context_only | C | Espelho de E31 (dupla contagem) |
| E33 | Resíduos perigosos | risk_panel | C | Conformidade/evento: painel de risco |
| E35 | Vida útil de equipamentos | not_scored | C | Faixa ótima indefinida |
| E36 | Cobertura de gestão de resíduos | context_only | C | Destinação por prestador habilitado é obrigação legal nas seis (regime, a confirmar por país); cobertura ≠ resultado; sem dado |
| E37 | Cobertura ambiental de fornecedores | context_only | **B** | Não é obrigação legal; seria tema novo valendo 20% do E (D6b) |
| E38 | Risco climático físico | materiality_input | C | Exposição |
| E39 | Ocorrências ambientais | risk_panel | C | Evento já no painel |
| E40 | Investimentos em resiliência | context_only | C | Input monetário |

### 2.2 Social (34: A 0 · B 2 · C 32)

| ID | Indicador | Hoje | Veredito | Motivo |
|---|---|---|---|---|
| S01 | Funcionários | context_only | C | Denominador |
| S03 | Turnover voluntário | context_only | C | Subconjunto de S02 (dupla contagem) |
| S04 | Absenteísmo | context_only | C | Regime (licença médica nacional) |
| S05 | Remuneração média | not_scored | C | Sem direção (dicionário); moeda |
| S07 | Mulheres no quadro | context_only | C | Sem meta universal (dicionário) |
| S09 | Diversidade na liderança | not_scored | C | Categorias legalmente divulgáveis variam por país |
| S10 | Horas de treinamento | context_only | C | "Maior não é necessariamente melhor" (dicionário) |
| S11 | Investimento em treinamento | context_only | C | Input monetário |
| S12 | Avaliações de desempenho | context_only | C | Processo de baixa materialidade (baixa/baixa); "elegível" com definições distintas; não é desempenho |
| S13 | Promoções internas | not_scored | C | Neutro (dicionário) |
| S14 | Cobertura de benefícios | context_only | C | Regime (benefícios obrigatórios) |
| S15 | Fatalidades | risk_panel | C | Evento crítico já no painel |
| S16 | LTIFR | context_only | C | Alternativa em safety_frequency |
| S19 | Treinamento em segurança | context_only | C | Processo em tema com resultado (S17/S18); treinamento de SST é obrigação legal (regime) |
| S20 | Auditorias trabalhistas em fornecedores | context_only | C | Dupla contagem (vira evidência do nível 3 de S38) |
| S21 | Violações de direitos humanos | risk_panel | C | Evento |
| S22 | Reclamações trabalhistas | risk_panel | C | Evento; litigiosidade por país |
| S23 | Canal de denúncias | context_only | **B** | Existência é piso legal quase em todo o universo; rubrica pontua só atributos acima do piso (D6c) |
| S24 | Denúncias resolvidas | context_only | C | Dupla contagem (evidência do nível 3 de S23) |
| S25 | Alunos ativos | context_only | C | Denominador |
| S26 | Crescimento de alunos | context_only | C | Crescimento não é impacto |
| S27 | Preço médio | context_only | C | Insumo de S32 |
| S28 | Reclamações por mil clientes | context_only | C | Volume depende do canal; alternativa |
| S29 | Resolução de reclamações | context_only | C | Alternativa; sem dado |
| S31 | Acessibilidade física | not_scored | C | Sem checklist comum; conformidade (ex.: ADA) é regime |
| S32 | Acessibilidade financeira | not_scored | C | Quantitativo que exige renda local; candidato futuro, não rubrica |
| S33 | Cobertura por renda | materiality_input | C | Exposição |
| S34 | Projetos sociais | context_only | C | Premiaria volume e narrativa; resultados raramente medidos; 2 pares |
| S35 | Incidentes com clientes | risk_panel | C | Evento (candidato ao pilar se ≥ 4 com mesma definição) |
| S36 | Incidentes de privacidade | risk_panel | C | Evento |
| S37 | Fornecedores avaliados | context_only | C | Dupla contagem com E37/S38 |
| S38 | Critérios sociais em fornecedores | context_only | **B** | Piso legal na NO; declarações MSA no UK/AU; seria tema novo valendo 25% do S (D6d) |
| S39 | Reclamações comunitárias | risk_panel | C | Evento |
| S40 | Investimento social / receita | context_only | C | Input monetário |

### 2.3 Governança (35: A 2 · B 4 · C 29)

| ID | Indicador | Hoje | Veredito | Motivo |
|---|---|---|---|---|
| G02 | Diversidade do conselho | not_scored | C | Sem índice universal; categorias legais variam; duplica G03 |
| G04 | Reuniões | context_only | C | Contagem bruta não mede qualidade (dicionário) |
| G06 | Mandato médio | context_only | C | Sem faixa (dicionário) |
| G08 | Comitês especializados | context_only | C | Regime: comitês de auditoria, remuneração e nomeação são exigência de listagem nos EUA (NYSE/Nasdaq, Rule 10A-3) e recomendação de código no UK, NL e AU (Novo Mercado, a confirmar); função ESG vai para G39; sobrepõe G09 |
| G10 | Concentração acionária | context_only | C | Sem direção universal |
| G11 | Corrupção | risk_panel | C | Evento |
| G12 | Sanções | risk_panel | C | Evento |
| G13 | Treinamento em ética | context_only | **B** | Não é obrigação legal; limiar e peso de tema novo a decidir (D6e) |
| G14 | Compliance de fornecedores | not_scored | C | Depende da cobertura de auditoria; sem dado |
| G15 | Tempo de resolução de denúncias | context_only | C | Dupla contagem (whistleblowing); sem dado |
| G16 | Conflitos de interesse | risk_panel | C | Evento/catálogo |
| G17 | Partes relacionadas | context_only | C | Neutro (dicionário) |
| G18 | Fraude | risk_panel | C | Evento |
| G19 | Ressalvas de auditoria | risk_panel | C | Alerta crítico |
| G20 | Republicações | risk_panel | C | Evento |
| G21 | Relatório ESG | disclosure_score | C | Disclosure: DDQ |
| G22 | Asseguração | disclosure_score | C | Disclosure: DDQ; asseguração limitada é obrigatória sob CSRD (regime para BF; SATS a confirmar) |
| G23 | Cobertura de métricas materiais | context_only | C | Medida pela plataforma |
| G24 | Metas ESG com baseline | context_only | **B** | Denominador da empresa não é comparável; lista SEIB de temas e limiares a decidir (D6f) |
| G25 | Metas vencidas cumpridas | not_scored | C | Metas autodefinidas (dicionário) |
| G26 | Transparência da remuneração | not_scored | C | Regime: o conteúdo mínimo é fixado por lei em cada país (SEC Item 402; relatório de remuneração no UK, NL e NO; Corporations Act na AU; FRE item 8 no BR); a nota mediria a regulação |
| G27 | Remuneração variável ligada a ESG | context_only | **A** | Escolha da empresa em todas as jurisdições; 5–6 com evidência |
| G28 | Divulgação de riscos ESG | not_scored | C | Disclosure: DDQ; exigida por ESRS, regime TCFD no UK e recomendação ASX 7.4 |
| G29 | Incidentes cibernéticos | risk_panel | C | Evento |
| G30 | Vazamentos | risk_panel | C | Evento |
| G31 | Controles de privacidade | not_scored | **B** | Controles básicos são lei (LGPD, GDPR, UK GDPR); só checklist acima do piso (D6g) |
| G32 | Auditorias em franquias | context_only | C | Aplicável só a franqueadoras, com peso de franquias muito desigual; reavaliar |
| G33 | Franquias com critérios ESG | context_only | C | Idem |
| G34 | Não conformidades em franquias | risk_panel | C | Evento |
| G35 | Avaliação ESG de fornecedores | context_only | C | Dupla contagem (integra E37 e S38) |
| G36 | Due diligence | context_only | C | "Alto risco" definido pela empresa; sem dado |
| G37 | CAPEX com critério ESG | context_only | C | Sem dado; influência real não verificável |
| G38 | Gestão de riscos climáticos | not_scored | **B (adiar)** | Exigida por regra de divulgação para 3 das 6 em 2024-2025 (D6h) |
| G39 | Supervisão ESG pelo conselho | not_scored | **A** | Não é obrigação legal; evidência para as seis em 2025 |
| G40 | Auditoria interna ESG | context_only | C | Baixa materialidade; sobrepõe G22/G39; 1 par |

## 3. Rubricas A e B

Critérios completos, evidência exigida e armadilhas estão no
[YAML](../../config/scoring/rubrics_v0.1_proposal.yaml). Resumo:

| ID | Lote | Tema (Subcategoria) | overlap_group | Nível 1 | Nível 2 | Nível 3 |
|---|---|---|---|---|---|---|
| G27 | A | Transparência e remuneração | esg_incentives | ESG presente sem métrica/peso, ou KPI de processo/relato | Métrica ESG quantitativa de tema material com peso e meta (STI ou LTI) | Nível 2 no plano de longo prazo |
| G39 | A | Ciber., franquias e estratégia | board_esg_oversight | ESG nomeado no mandato do conselho/comitê | + cadência definida + executivo responsável | + atuação no exercício (reuniões com pauta ESG e tema/decisão descrito) |
| E19 | B | Clima e emissões | climate_target | Meta própria quantificada (ano-base, prazo, escopos 1+2) | + compromisso na SBTi | Meta validada pela SBTi |
| E37 | B | Exposição e resiliência | supplier_assessment_env | Requisitos ambientais formalizados | Avaliação com cobertura quantificada | + resultados/remediação ou meta de engajamento medida |
| S23 | B | Saúde, segurança e direitos | whistleblowing | Terceiro independente OU aberto a alunos e fornecedores | Ambos | + estatística de desfecho |
| S38 | B | Consumidores, fornecedores e comunidades | supplier_assessment_social | Cláusulas sociais em contrato | Diligência com cobertura quantificada | + achados e remediação |
| G13 | B | Compliance e integridade | ethics_training | Treinamento descrito | Cobertura quantificada com perímetro | ≥ 90% + reciclagem (limiar a decidir) |
| G24 | B | Transparência e remuneração | esg_targets | 1 tema SEIB com meta de resultado | 2–3 temas | ≥ 4 temas |
| G31 | B | Ciber., franquias e estratégia | privacy_security_controls | 1 de 4 elementos acima do piso | 2 | 3–4 |
| G38 | B | Ciber., franquias e estratégia | climate_risk_mgmt | Riscos físicos e de transição no processo de riscos | + ≥ 2 cenários e horizontes | + exposição/efeito quantificado e plano com métrica |

**Nível 0** em todas: declaração de inexistência ou divulgação que não atende ao nível 1.

**Piso legal caso a caso** (detalhe no YAML, campo `legal_floor`):

| ID | O nível é ditado pela lei? |
|---|---|
| G27 | Não. Só a divulgação é obrigatória; divulgação ex-post de atingimento (obrigatória no UK) foi retirada dos critérios |
| G39 | Não. ESRS e o regime TCFD do UK obrigam a descrever, não a ter; códigos (ASX, UK) recomendam |
| E19 | Não. ESRS E1-4 obriga a divulgar metas ou a ausência delas |
| E37 | Não nos exercícios 2024-2025 (CSDDD não aplicável, a confirmar) |
| S23 | Sim para a existência (UE, US/SOX 301, AU, BR/CIPA — a confirmar por país); só atributos acima do piso pontuam |
| S38 | Parcialmente: diligência na NO (a confirmar para a SATS); declarações no UK e AU. Só cobertura quantificada e achados pontuam |
| G13 | Não (parâmetro de programa de integridade/defesa, não obrigação) |
| G24 | Metas exigidas por lei (cotas de gênero em conselho na NO e NL) ficam fora da contagem |
| G31 | Sim para os controles básicos (LGPD, GDPR, UK GDPR); só o checklist acima do piso pontua |
| G38 | Sim, em boa parte, para BF, SATS (ESRS E1) e TGG (UK, a confirmar); recomendação: adiar |

**Referências de framework.** Os códigos citados (ESRS 2 GOV-1/2/3, ESRS E1-4, S1-3, S1-17,
S2, G1-1/2/3, MDR-T; GRI 2-12/13/14, 2-19, 2-26, 3-3, 205-2, 308-1/2, 414-1/2; TCFD; IFRS
S1/S2; SBTi) são **de conhecimento do especialista e não foram relidos nesta tarefa**. Os
números de parágrafo do IFRS S2 estão marcados "a confirmar". O texto integral de SASB e
de parte do ISSB é restrito (já registrado em `FRAMEWORK_REVIEW.md`). Antes da aprovação,
o `research` deve confirmar cada referência com URL e data de acesso.

## 4. Disponibilidade de dados hoje (2024 e 2025, seis empresas)

**Consulta.** DuckDB sobre `exports/ciclo2/indicator_matrix_long.csv`, filtro
`universe_role = 'universo principal' AND is_proxy = 'false' AND fiscal_year IN
('2024','2025')`, agrupado por indicador × empresa × ano, com `value_raw`,
`value_category`, `evidence_excerpt`, `page`, `absence_category` e `absence_note`. Cada
célula foi lida e classificada à mão pelo critério do nível 0 (§1.2): conta "com
evidência" a célula com valor ou com declaração da empresa avaliável pela rubrica;
silêncio não conta. Nenhum nível foi atribuído.

| ID | 2024 | 2025 | Situação | Observação |
|---|---|---|---|---|
| G27 | 5 | 5 (4 completas) | **pronto** (passada de rubrica) | PF: métricas do bônus localizadas, falta confirmar o LTI no proxy 2026. Viva: "objetivos individuais" sem conteúdo → não verificável |
| G39 | 3 (+2 a coletar) | 6 | **pronto** (passada de rubrica) | Nível 3 exige reler a atuação do exercício para todas |
| E19 | 2 (+TGG a coletar) | 4 | pronto em 2025 | PF e Viva em silêncio: não divulgado. SF em 2025 depende da regra do nível 0 (b) |
| G13 | 2 | 4 | pronto em 2025, com ressalva | Perímetro do % da SF a verificar (parece só Brasil) |
| G38 | 1 (+4 com seção localizada) | 5 com seção localizada | falta coleta | PF em conflito (`in_conflict`) a resolver |
| G24 | 3 | 5 com trechos parciais | falta coleta | Contagem por tema exige ler toda a seção de metas |
| G31 | 3 parciais | 4 parciais | falta coleta | Significado de 98,8%/99,6% da TGG a verificar |
| E37 | 1–2 | 2 (+BF e TGG a verificar) | falta coleta | Métrica da TGG (22,2%/27,0% "of suppliers by spend") sem definição na base |
| S38 | 0 | 3 | falta coleta | SATS, TGG e Viva: declarações legais (separadas do relatório) não coletadas |
| S23 | 3 parciais | 1 completa (+3 parciais) | falta coleta | Atributos (independência, abertura a externos) só transcritos para a SF |

"Pronto" = evidência localizada (documento e página) para ≥ 4 empresas; a passada de
rubrica continua necessária.

## 5. Simulação de impacto — ESTIMATIVA NÃO OFICIAL (cobertura, 2025)

Mesma regra de `aggregate.unit_weights` (peso igual por tema, depois por unidade);
unidade conta para a empresa se o indicador tiver ≥ 4 empresas com nível e a empresa
estiver entre elas. Partida: `pillar_scores.csv` oficial v0.5. Empate total não simulado.
Não há nota de empresa aqui. Script de cálculo: arquivo temporário do especialista (não
versionado); refazível com as tabelas abaixo.

| Cenário | Pilar | SF | BF | PF | TGG | SATS | Viva |
|---|---|---|---|---|---|---|---|
| Oficial v0.5 | E | 0 | 12,5 | 12,5 | 12,5 | 12,5 | 0 |
| | S | 0 | 0 | 0 | 0 | 0 | 0 |
| | G | 60 | 60 | 60 | 60 | 60 | 60 |
| Lote A, evidência localizada | G | **86,7** | **86,7** | 53,3 | **86,7** | **86,7** | 53,3 |
| Lote A, com o LTI da PF confirmado | G | 86,7 | 86,7 | **86,7** | 86,7 | 86,7 | 53,3 |
| A + B, evidência localizada | E | 10 | 20 | 10 | 20 | 20 | 0 |
| | S | 0 | 0 | 0 | 0 | 0 | 0 |
| | G | 81,7 | 81,7 | 56,7 | 81,7 | 56,7 | **35,8 (cai)** |
| A + B após coleta dirigida (otimista) | E | 30 | 40 | 30 | 40 | 40 | 0 |
| | S | 33,3 | 33,3 | 33,3 | 33,3 | 33,3 | 33,3 |
| | G | 90 | 90 | 90 | 90 | 65 | 44,2 (cai) |

Leitura:

- **E não passa de 50% em nenhum cenário.** Sem o E37 (se você não o aprovar), o teto é 25%
  (E02 + E19 em quatro temas).
- **S não passa de 50% em nenhum cenário.** Com S23 e S38 completos, 33%; somar S02 (hoje
  com 3 pares) levaria a ~42%.
- **G:** o lote A reforça um pilar que já existe, mas cada rubrica vira 1/3 do pilar. O
  lote B em G, com os dados atuais, tira a Viva do pilar (35,8%), porque acrescenta três
  temas em que ela não tem dado.
- Pilares que passariam de 50%: só G (já passa hoje).

## 6. O que você precisa decidir (em ordem)

1. **D1 — Rubricas de gestão entram na nota do pilar?** Recomendação: sim, como unidade
   própria do tema, nunca substituindo resultado (§1.5). Alternativa: subíndice "Gestão"
   separado, como o DDQ (não aumenta a cobertura dos pilares).
2. **D2 — Escala e conversão:** 0–3 → 0/33,3/66,7/100 em mapa fixo, com ≥ 4 pares e
   retirada no empate. Alternativa: aplicar posto médio aos níveis.
3. **D3 — Nível 0 por declaração de ausência**, aceitando a assimetria ESRS (§1.2).
4. **D4 — Regra do piso legal** (§1.4) como regra metodológica.
5. **D5 — Lote A (G27, G39)** e **a ponderação em G**: aceitar que cada um valha 1/3 do
   pilar, ou decidir antes a ponderação por tema em G (questão já aberta na §6 da
   metodologia).
6. **D6 — Lote B, caso a caso:** (a) E19 contra o "separado de desempenho" do dicionário;
   (b) E37 e o peso de 20% do E; (c) S23 com rubrica no lugar do %; (d) S38 e o piso
   norueguês; (e) G13, limiar de 90% ou posto do %; (f) G24, lista de temas e limiares;
   (g) G31, checklist; (h) G38, recomendação de adiar.
7. **D7 — Autorizar a coleta dirigida** (§7), incluindo cadastrar no Source Registry as
   declarações de escravidão moderna/transparência e o painel público da SBTi.

## 7. Plano de coleta dirigida (passada de rubrica)

Documentos já registrados na base, salvo indicação. "Nova fonte" exige cadastro e
permissão no Source Registry antes de baixar.

| Empresa | O que falta | Onde provavelmente está |
|---|---|---|
| Smart Fit | G39 cadência e atuação; G13 perímetro; G24 metas; G31; G38; S23 atributos de 2024; E37/S38 confirmação | RS2025 p.66, p.72, p.74, p.79, p.63; FRE 2026 p.196, 7.1(f) p.219-220, 1.9 p.54; RS2024 p.75, p.79 |
| Basic-Fit | G39 2024; E37 (confirmar declaração literal); S23 atributos; G13; G24; G31; G38 | AR2025 p.128, pp.62-72, p.30, p.65, p.101, pp.38-41; AR2024 pp.128-131 |
| Planet Fitness | G27 LTI; G39 atuação; E19 (confirmar silêncio no Climate Resilience); E37; S23 (Integrity Line); S38; G24; G31; G38 (resolver conflito) | Proxy 2026 (seção de remuneração, p.33, p.41); ESG Report 2025 p.31, p.34, p.37, p.45, p.49; Climate Resilience Summary pp.3-6 |
| The Gym Group | 2024 de E19, G39, G27; E37 (definição da métrica); S23; S38; G13; G24; G31; G38 | ARA2025 p.17, p.19-22, p.29, p.33, pp.38-43; GRI Index 2025 p.14; ARA2024; Modern Slavery Statement (**nova fonte**) |
| SATS | E37; S23 atributos; S38; G13 (descrição do treinamento); G24 (outras metas); G31 | AR2025 pp.62-66, p.52, seções ESRS S2/G1; relato da Lei de Transparência (**nova fonte**) |
| Viva Leisure | G27 (conteúdo dos objetivos individuais, se houver); S23; S38; G13; G31; G38; E37 | AR2025 Remuneration Report pp.18-24 e nota p.33; Corporate Governance Statement 2025 (p.4, p.16, política de whistleblower); Modern Slavery Statement no registro australiano (**nova fonte**, a confirmar se a Viva é obrigada) |

Ordem sugerida: G27 e G39 (lote A, seis empresas, 2024 e 2025) → E19 → S23 e S38 → G13,
G24, G31 (se aprovados).

## 8. Limites e o que não foi verificado

- Nenhum PDF foi relido; a disponibilidade vem da base (Silver exportada) e das notas de
  cobertura.
- Referências normativas e pisos legais por país marcados "a confirmar" não foram
  checados na fonte nesta tarefa (Diretiva 2019/1937 na NL/NO, AU Corporations Act, Lei
  14.457/2022, Lei de Transparência norueguesa e limiares, MSA australiana para a Viva,
  regras do Novo Mercado sobre comitês, status da regra climática da SEC, AASB S2 por
  grupo, CSDDD).
- A simulação supõe que nenhum indicador de rubrica empata; empate total o retiraria.
- O tratamento de dado biométrico (materialidade maior para quem coleta) não está nas
  rubricas.
