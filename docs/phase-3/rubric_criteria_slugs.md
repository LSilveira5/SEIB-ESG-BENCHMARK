# Vocabulário de slugs de critério de rubrica (passada de rubrica igual, Ciclo 3)

Uso: `basis = "rubric_criterion:<slug>"` nas observações de evidência de rubrica. O mesmo
slug vale para as seis empresas. Criado por `document-intelligence` (lote `.c11`, The Gym
Group, SATS, Basic-Fit); o outro coletor (Smart Fit, Planet Fitness, Viva Leisure) usa estes
slugs e **acrescenta** linhas/slugs novos ao fim de cada rubrica, sem renomear os existentes.

Convenções:
- O slug descreve o que o TEXTO precisa conter (critério fechado), não o nível.
  A plataforma atribui o nível; o coletor não.
- Observação com `value_bool: true` = critério presente no texto. `value_bool: false` =
  a empresa DECLARA a ausência (trecho literal). Silêncio vira coverage_note `not_available`.
- Critério numérico: `value_num` + `unit_reported` (ex.: peso % da métrica, % de cobertura).
- Critério que pode ocorrer várias vezes (uma métrica, um tema, um escopo): sufixo
  `#<qualificador>` no slug (ex.: `esg_metric_sti_weight_target#employee_engagement`).
  Quem consome agrupa pelo slug antes do `#`.
- Elemento coberto por piso legal ou regra de política: `comparability_flags`.

| Rubrica | Critério (pergunta fechada) | Slug |
|---|---|---|
| G27 | A empresa declara que nenhum indicador ESG entra na remuneração variável? | `declares_no_esg_in_variable_pay` |
| G27 | As métricas de TODOS os componentes variáveis (curto e longo prazo) estão listadas e nenhuma é ESG? | `metrics_listed_no_esg` |
| G27 | Há elemento ESG não mensurável (modificador discricionário, objetivo individual sem métrica/peso, KPI de processo/relato)? | `esg_element_unmeasurable` |
| G27 | Há métrica ESG quantitativa com peso e meta no plano de curto prazo? (`value_num` = peso %) | `esg_metric_sti_weight_target` |
| G27 | Há métrica ESG quantitativa com peso e meta no plano de longo prazo? (`value_num` = peso %) | `esg_metric_lti_weight_target` |
| G27 | Métrica ESG de LTI com peso divulgado mas meta/limiar não localizado no documento | `esg_metric_lti_weight_only` |
| G39 | Declara que conselho/comitês não têm responsabilidade por ESG? | `declares_no_board_esg_responsibility` |
| G39 | Supervisão de ESG/sustentabilidade/clima atribuída formalmente a conselho ou comitê do conselho nomeado, com ESG ou sustentabilidade nomeado? | `board_esg_oversight_assigned` |
| G39 | Periodicidade definida do reporte ESG ao conselho/comitê (não vale "regular"/"periódico")? (`value_num` = vezes por ano, se numérico) | `esg_reporting_frequency_defined` |
| G39 | Cargo executivo nomeado responsável pelo reporte ESG ao conselho/comitê? | `esg_reporting_executive_named` |
| G39 | Reuniões com pauta ESG contadas ou datadas no exercício? (`value_num` = nº) | `esg_meetings_counted_or_dated` |
| G39 | Tema examinado ou decisão ESG tomada descrito no exercício? | `esg_topic_or_decision_described` |
| E19 | Declara que não há meta climática / "em desenvolvimento" / sem redução, base ou prazo / meta vencida sem substituta? | `declares_no_climate_target` |
| E19 | Meta quantificada de redução de GEE (absoluta ou de intensidade)? (`value_num` = % de redução) | `ghg_target_quantified` |
| E19 | Meta com ano-base divulgado? (`value_num` = ano) | `ghg_target_base_year` |
| E19 | Meta com ano-alvo divulgado? (`value_num` = ano) | `ghg_target_target_year` |
| E19 | Meta cobre escopos 1 e 2? | `ghg_target_scope12_covered` |
| E19 | Meta cobre escopo 3? | `ghg_target_scope3_covered` |
| E19 | Empresa cita compromisso/submissão à SBTi (committed/submitted)? | `sbti_committed_or_submitted` |
| E19 | Empresa cita meta de curto prazo validada pela SBTi? | `sbti_near_term_validated` |
| E19 | Painel público da SBTi confirma status (committed, targets set, validada)? | `sbti_dashboard_status` |
| E37 | Declara que critérios ambientais não são aplicados a fornecedores? | `declares_no_env_supplier_criteria` |
| E37 | Requisitos ambientais formalizados para fornecedores (código de conduta com cláusulas ou perguntas obrigatórias em concorrência)? | `env_supplier_requirements_formalized` |
| E37 | Avaliação/triagem ambiental executada no exercício com cobertura quantificada? (`value_num` = %; base no `perimeter`/notes) | `env_supplier_assessment_coverage_quantified` |
| E37 | Resultados/encaminhamento divulgados ou meta de engajamento com progresso medido? | `env_supplier_results_or_engagement_progress` |
| S23 | Canal descrito (piso legal: empregados, operado internamente)? | `whistleblowing_channel_described` |
| S23 | Canal operado por terceiro independente? | `whistleblowing_third_party_operated` |
| S23 | Canal aberto a públicos externos (`#suppliers`, `#customers`, `#other`)? | `whistleblowing_open_external` |
| S23 | Estatística de desfecho do exercício (além da contagem)? | `whistleblowing_outcome_statistics` |
| S38 | Declara que critérios sociais não são aplicados a fornecedores? | `declares_no_social_supplier_criteria` |
| S38 | Código de fornecedores com cláusulas de trabalho/direitos humanos incorporado a contratos? | `supplier_social_requirements_in_contracts` |
| S38 | Avaliação/diligência social baseada em risco executada no exercício com cobertura quantificada? (`value_num` = %) | `supplier_social_assessment_coverage_quantified` |
| S38 | Achados e remediação divulgados (impacto negativo, auditorias de alto risco, ações corretivas)? | `supplier_social_findings_remediation_disclosed` |
| G13 | Declara que não há treinamento em ética/anticorrupção? | `declares_no_ethics_training` |
| G13 | Treinamento descrito? | `ethics_training_described` |
| G13 | Cobertura de empregados quantificada para o exercício, com perímetro? (`value_num` = %) | `ethics_training_coverage_quantified` |
| G13 | Periodicidade/reciclagem declarada? | `ethics_training_periodicity_declared` |
| G24 | Declara que não há metas ESG, ou só metas não quantificadas/de atividade? | `declares_no_esg_targets` |
| G24 | Meta de resultado quantificada, com ano-base, prazo e perímetro, por tema SEIB (qualificador: `#energy`, `#water`, `#waste`, `#workforce`, `#health_safety_rights`, `#customers_social_impact`, `#suppliers_communities`)? (`value_num` = valor da meta) | `esg_target_outcome_baseline_deadline_perimeter` |
| G31 | Divulgação de privacidade restrita à conformidade legal? | `privacy_legal_compliance_only` |
| G31 | C1 treinamento de privacidade/segurança com conclusão quantificada no exercício? (`value_num` = %) | `c1_privacy_training_completion_quantified` |
| G31 | C2 certificação/atestação externa do sistema de gestão cobrindo dados de clientes (ISO 27001/27701/SOC 2 tipo II), com escopo? | `c2_external_certification_customer_data` |
| G31 | C3 testes independentes periódicos (pentest externo) com periodicidade declarada? | `c3_independent_testing_periodic` |
| G31 | C4 supervisão de cibersegurança/privacidade por conselho/comitê com cadência definida? | `c4_board_cyber_privacy_oversight_cadence` |
| G38 | Declara que riscos climáticos não são avaliados/integrados à gestão de riscos? | `declares_climate_risks_not_assessed` |
| G38 | Riscos climáticos físicos e de transição identificados e integrados ao processo de gestão de riscos? | `climate_risks_identified_integrated_erm` |
| G38 | Análise de cenários com 2 ou mais cenários e horizontes de tempo declarados? (`value_num` = nº de cenários) | `climate_scenarios_ge2_with_horizons` |
| G38 | Exposição/efeito financeiro quantificado por cenário? | `climate_financial_exposure_quantified` |
| G38 | Plano de adaptação/mitigação com métrica de acompanhamento? | `climate_adaptation_plan_with_metric` |

## Slugs acrescentados pelo coletor Smart Fit / Planet Fitness / Viva Leisure (lote `.c11`)

Não renomeiam nada acima. Os slugs `ctx_*` são **contexto**, não critério de nível: servem para a
plataforma decidir se uma evidência de contexto pode ou não contar. Qualificadores `#...` seguem a
convenção acima (agrupar pelo slug antes do `#`).

| Rubrica | O que registra | Slug |
|---|---|---|
| G39 | Atribuição a comitê de auditoria/riscos de supervisão de RISCOS de sustentabilidade (não estratégia ESG); qualificador `#audit_risk_committee`, `#audit_committee`, `#board` | `board_esg_oversight_assigned#<qualificador>` |
| G39 | Empresa declara não ter comitê/interface específica de ESG (qualificador `#interface`) | `no_dedicated_esg_committee_declared` |
| G39 | Cadência do comitê em geral, todas as pautas (`value_num` = reuniões/ano) | `ctx_committee_meeting_frequency_all_agenda` |
| G39 | Contagem de reuniões do comitê, todas as pautas, sem pauta ESG discriminada (`value_num` = nº) | `ctx_committee_meetings_count_all_agenda` |
| G39 | Periodicidade com qualificador (`#climate`, `#annual_governance_meetings`) quando só vale para parte do reporte | `esg_reporting_frequency_defined#<qualificador>` |
| E37 | Código de fornecedores com cláusulas ambientais, conforme descrição da empresa (código não lido) | `env_supplier_requirements_formalized#vendor_code` |
| E37 | Percentual de compras com atributo ambiental de PRODUTO (armadilha: não é avaliação de fornecedor) | `ctx_env_attribute_spend_share_not_supplier_assessment` |
| S23 | Canal descrito em outro documento (`#code_of_conduct`); operador terceiro em segunda fonte (`#fre`); abertura a externos (`#customers`, `#suppliers`, `#business_partners`) | `whistleblowing_*#<qualificador>` |
| S38 | Política de escravidão moderna/direitos humanos aplicável a fornecedores (não é código com cláusulas em contrato) | `supplier_policy_applies_to_suppliers` |
| S38 | Empresa cita um código de fornecedores, conteúdo não verificado | `supplier_code_named_by_company_content_unverified` |
| S38 | Declaração de escravidão moderna é exigida por lei (piso legal AU/UK) | `ctx_modern_slavery_statement_legally_required` |
| G24 | Só metas de atividade; qualificadores `#activity_only`, `#energy_activity`, `#water_activity` | `declares_no_esg_targets#<qualificador>` |
| G31 | C1 exigido mas sem taxa de conclusão | `c1_privacy_training_required_completion_not_quantified` |
| G31 | C1: participação em evento (nº de participantes), não conclusão | `c1_privacy_training_participation_not_completion` |
| G31 | C3: "testes de penetração regulares" sem periodicidade nem independência | `c3_pentest_mentioned_periodicity_unspecified` |
| G31 | C4: supervisão atribuída a comitê/conselho SEM cadência definida (com cadência: usar `c4_board_cyber_privacy_oversight_cadence`) | `c4_board_cyber_privacy_oversight_assigned` |
| G31 | Declaração de conformidade com lei de privacidade (piso legal) | `ctx_privacy_legal_compliance_statement` |
| G31 | Comitê interno de privacidade (vínculo com o conselho não declarado) | `ctx_internal_privacy_committee` |
| G38 | Riscos climáticos identificados (sem exigir integração à gestão de riscos) | `climate_risks_identified` |
| G38 | Exposição financeira quantificada, sem divisão por cenário (`#transition`, `#physical`) | `climate_financial_exposure_quantified#<qualificador>` |

Complemento (lote `.c11`, mesmo coletor): slugs de contexto que NÃO satisfazem critério, usados quando o texto é
ambíguo ou parcial, e o slug pedido por `rubrics_v0.2.yaml` (`slugs_requested_to_vocabulary`).

| Rubrica | O que registra | Slug |
|---|---|---|
| S23 | Canal declarado/descrito como operado por executivos da empresa (pedido da v0.2) | `whistleblowing_channel_operator_internal` |
| G27 | Só o LTI tem métricas listadas e sem ESG; o STI tem KPIs individuais não divulgados (lista de TODOS os componentes não está completa) | `ctx_lti_metrics_listed_no_esg` |
| G39 | Mandato genérico do conselho que valida o relato de sustentabilidade, sem nomear ESG | `ctx_board_mandate_validates_sustainability_report` |
| G39 | Cargo executivo com ESG no título, sem atribuição literal do reporte ao conselho | `ctx_esg_executive_title_includes_esg` |
| G39 | Periodicidade anual de reuniões dos órgãos de governança em geral, não do reporte ESG | `ctx_esg_reporting_annual_governance_meetings` |

## Slugs e convenções acrescentados pelo coletor The Gym Group / SATS / Basic-Fit (lote `.c11`)

Alinhados a `config/scoring/rubrics_v0.2.yaml` (E19, S23, S38, G13, G24, G27, G39). G31, G38 e E37
estão fora da v0.2 (`not_adopted`), mas foram coletados conforme a instrução original e usam os
slugs da tabela acima.

Convenções adicionais:
- **Ausência declarada:** o trecho literal da declaração vira `value_bool: true` no slug `declares_no_*`
  (quando existe) e `value_bool: false` nos slugs afirmativos que a declaração nega (ex.: SATS G27:
  `declares_no_esg_in_variable_pay` true, `esg_metric_sti_weight_target` false,
  `esg_metric_lti_weight_target` false).
- **Responsabilidade textual (G39 `esg_reporting_executive_named`):** só é `true` quando uma frase do texto
  atribui a um cargo nomeado a responsabilidade pela gestão/monitoramento ESG ou climático. Cargo que
  só aparece em diagrama fica em coverage_note.
- **Temas como qualificador (G27 e G24):** `#energy`, `#water`, `#waste`, `#workforce`,
  `#health_safety_rights`, `#customers_social_impact`, `#suppliers_communities`, `#climate`. O tema
  é atribuído pelo coletor com base no objeto da métrica (nota em `comparability_flags`); a plataforma
  valida.
- **Categórico:** `sbti_dashboard_status` usa `value_type: categorical`, `value_text` em
  {`committed`, `targets_set`} (SBTi Target Dashboard). SATS ASA não consta do painel (a linha
  "SATS Ltd." é outra empresa).
- **Piso legal:** observações que cobrem elemento de piso legal que NÃO conta como atributo trazem o
  token `legal_floor:` em `comparability_flags` (usado em S23 `#non_employee_workers` e
  `#suppliers_*`). As demais citam o piso em texto livre ("exigência legal no país (piso legal)").
- **Documentos web sem data de versão** (políticas em página HTML do site): `period_type: instant` em
  2026-11-17 (data da coleta) e flag de fotografia.

| Rubrica | Critério | Slug |
|---|---|---|
| G27 | Métrica ESG de LTI com peso divulgado e meta/limiar não localizado (nível 1 na v0.2; qualificador de tema) | `esg_metric_lti_weight_only#<tema>` |
| G27 | Declaração de ausência restrita a clima/GEE | `declares_no_esg_in_variable_pay#climate` |
| G39 | Contagem de reuniões do comitê, todas as pautas (SATS Audit Committee) | `ctx_committee_meetings_count_all_agenda` (já na tabela do outro coletor) |
| G39 | Periodicidade do reporte com qualificador (`#to_audit_committee_quarterly`, `#to_board_annual`, `#annual_cycle`) | `esg_reporting_frequency_defined#<qualificador>` |
| E19 | Alvo de redução de GEE por qualificador (`#scope12_absolute_2030`, `#scope3_intensity_2030`, `#total_30pct_2030`, `#intensity_per_club_30pct_2030`) e anos-alvo (`#2030`, `#2045`, `#2050`) | `ghg_target_quantified#<q>`, `ghg_target_target_year#<ano>` |
| E19 | Status no painel SBTi (categórico) | `sbti_dashboard_status` |
| S23 | Canal operado internamente (equipe designada interna, ex.: Company Secretary) | `whistleblowing_channel_operator_internal` |
| S23 | Abertura a trabalhadores não empregados / fornecedores (piso legal; não conta) | `whistleblowing_open_external#non_employee_workers`, `#suppliers_*`, `#stakeholders` |
| S38 | Fornecedores avaliados em contagem absoluta (base declarada no texto) | `supplier_social_assessment_coverage_quantified#suppliers_assessed_count` |
| S38 | Achados (nº com impacto negativo; zero declarado) | `supplier_social_findings_remediation_disclosed#findings` |
| S38 | Fornecedores classificados como de alto risco (não é "impacto negativo") | `supplier_social_findings_remediation_disclosed#high_risk_suppliers` |
| G24 | Metas de resultado com prazo e perímetro mas SEM ano-base (parcial; não conta para k) | `esg_target_outcome_deadline_perimeter_no_baseline#<tema ou descrição>` |
| G24 | Só metas relativas/não quantificadas (nível 0(b); não é declaração de ausência) | `declares_no_esg_targets#non_quantified_targets_only` |
| G31 | C3 teste de penetração "regular", sem periodicidade/independência | `c3_pentest_mentioned_periodicity_unspecified` (já na tabela do outro coletor) |
| G31 | C3 auditoria GDPR bienal; simulação de ataque | `c3_independent_testing_periodic#gdpr_audit_biennial`, `#breach_attack_simulation_unspecified` |
| G31 | C2 PCI DSS (não consta da lista da rubrica) | `c2_external_certification_customer_data#pci_dss_not_in_rubric_list` |
| G38 | Cenários por tipo (`#physical_ssp`, `#transition_iea`, `#transition_ngfs_iea`, `#horizons`) | `climate_scenarios_ge2_with_horizons#<q>` |
| G13 | Declaração restrita a "instrumentos" de insiders (BF) | `declares_no_ethics_training#insider_instruments` |
