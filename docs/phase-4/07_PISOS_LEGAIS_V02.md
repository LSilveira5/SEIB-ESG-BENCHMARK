# Pisos legais das rubricas - segunda rodada (v0.2)

Autor: research. Data: 2026-11-18. Delegação do architect (Fase 4). Dados estruturados:
[`config/scoring/legal_floors_v0.2.yaml`](../../config/scoring/legal_floors_v0.2.yaml) (o v0.1 foi preservado).
Primeira rodada: [`docs/phase-3/02_PISOS_LEGAIS.md`](../phase-3/02_PISOS_LEGAIS.md). Fontes novas no registry:
[`registry/sources/cycle4_sources.yaml`](../../registry/sources/cycle4_sources.yaml) (entradas com prefixo `leg2-`).
Regra de leitura dos pisos: `legal_floor_rule_v0_4` em [`config/scoring/rubrics_v0.5.yaml`](../../config/scoring/rubrics_v0.5.yaml) (não alterado).

Este documento registra o que os textos dizem e onde. Não é parecer jurídico.

## 1. Resultado em números

22 células estavam `unverified` no v0.1. Após a releitura nos textos que o usuário baixou:

| Veredito | v0.1 | v0.2 |
|---|---|---|
| confirmed | 11 | 27 |
| corrected | 9 | 9 |
| unverified | 22 | 6 |

Das 22 células relidas: 16 viraram `confirmed`, 0 viraram `corrected`, 6 seguem `unverified`.
**Nenhuma das 22 passou a ser P1 em jurisdição alguma**: a leitura dos textos mostrou, em todos os casos conferidos,
dever de DIVULGAR (P2), cumpra-ou-explique ou ausência de dever. Nenhum critério das rubricas precisa sair do crédito
das seis empresas por causa desta rodada (seção 4).

## 2. Como ler

- **Três perguntas por célula:** (1) a existência da prática é exigida? (2) a divulgação é exigida? (3) é cumpra-ou-explique?
  Classe do piso conforme a regra do projeto: **P1** = a lei ou regra de listagem obriga a TER ou FAZER (o critério deixa de dar crédito a todas);
  **P2** = só obriga a DIVULGAR (o fato executado continua contando); cumpra-ou-explique não é obrigação de ter.
- **Páginas** são as do PDF pelo índice do arquivo (quebras de página `\f` da extração), não a numeração impressa
  (no Código de Governança do Reino Unido e no Código holandês, por exemplo, a impressa difere em 1).
- **Citações:** uma por célula, literal e curta. Nas Recomendações ASX (duas colunas) a extração de texto intercala colunas; as citações
  foram conferidas na leitura do trecho, e na Rec. 7.4 as marcas de nota de rodapé foram omitidas. Na Res. CVM 80 (item 8.1(c)(i)) a coluna 'X' de campos facultativos
  intercala o texto.
- **Textos são versões consolidadas atuais**, não necessariamente as vigentes em 2024-2025: Companies Act (gerado em 06-07/11/2026), UKLR 6 (novembro 2026),
  MSA 2015 (07/11/2026). Onde isso pode importar, está em `lacunas`.
- **Natureza dos textos recebidos que não são a lei:** o FAQ da NYSE (revisado em 04/01/2010) não é o Listed Company Manual; `BILLS-117hr1155rds.xml`
  é o H.R.1155 como recebido no Senado em 22/12/2022 (não é a lei promulgada); o arquivo da Califórnia é resumo do Procurador-Geral colado pelo usuário
  (não é o texto da lei); `ser.pdf` é página explicativa do SER (fonte oficial secundária); a orientação britânica `transperency.pdf` é a
  'Transparency in supply chains: a practical guide' (orientação estatutária atualizada em 01/12/2025), não o regulamento do limite de faturamento.

## 3. Arquivos recebidos e uso

| Arquivo | O que é (verificado) | Uso |
|---|---|---|
| `UKLR 6 ...pdf` / `UKLR.pdf` | UK Listing Rules, cap. 6 (novembro 2026) e o conjunto; citei o cap. 6 | E19, G24, S23, G39 (6.6.6R) |
| `data.pdf` | Companies Act 2006, Parte 15 (gerado em 06/11/2026) | E19, G39, G27, G13 |
| `data (1).pdf` | Large and Medium-sized Companies and Groups Regulations 2008, Sch. 8 (versão 'draft', 2023) | G27 |
| `uk_corporate_governance_code_2024_krcm5ss.pdf` | Código 2024 | S23, G27, G39 |
| `data (2).pdf` | Public Interest Disclosure Act 1998 | S23 |
| `data (3).pdf` | Modern Slavery Act 2015 | S38, G13 |
| `transperency.pdf` (84 p., sem texto) | orientação 'Transparency in supply chains' (p.4 lida como imagem) | S38 (limite de GBP 36 milhões) |
| `data (4).pdf` / `bribery-act-2010-guidance.pdf` | Bribery Act s.7 / orientação do MoJ | G13 |
| `cgc-principles-and-recommendations-fourth-edn.pdf` | ASX CGC 4ª ed. (fevereiro de 2019) | G13, G24, G27, G39 |
| `Chapter04.pdf` | ASX Listing Rules cap. 4 (regra 4.10.3, p.9) | G13, G24, G39 |
| `AASBS2_09-24.pdf` | AASB S2 (setembro 2024) | E19, G27, G39 |
| `80_20200205 ASIC ...pdf` | carta de perguntas ao Parlamento sobre auditoria (s.307A etc.); lida e descartada: irrelevante | nenhum |
| `www5.austlii...pdf` (0 bytes) | Corporations Act: não recebido | ver lacunas |
| `33-11275.pdf` | regra climática da SEC (release de 2024) | E19, G24 |
| `final_faq_nyse...pdf` | FAQ da NYSE 303A (2010) | G13, G24 |
| `BILLS-117hr1155rds.xml` | H.R.1155 como recebido no Senado | S38 |
| `california_..._resumo.txt` | resumo do OAG | S38 |
| `EMI.0011.pdf` | Regulamento do Novo Mercado (entrada em vigor 02/01/2018 no art. 68; data da revisão não identificada) | S38, G24, G39 |
| `resol080consolid.pdf` | Res. CVM 80 consolidada, com duas versões do Anexo C | S38, G24, G27, G39 |
| `resol193consolid.pdf` | Res. CVM 193 consolidada (Res. 219/24, 227/25, 244/26) | E19 |
| `LEI-FEDERAL-N°-12.846...pdf` | Lei 12.846/2013 | S38 |
| `decreto.pdf` (17 p., sem texto) | Decreto 11.129/2022 (confirmado na p.1); art. 57 lido na p.14 como imagem | S38 |
| `Dutch+Corporate+Governance+Code+2022.pdf` | Código holandês 2022 | G24 |
| `ser.pdf` (4 p., sem texto) | página do SER sobre a lei de metas de gênero (p.1-2 lidas como imagem) | G24 |

As páginas sem camada de texto foram lidas por renderização local do Windows (sem OCR, sem download); a tool Read não renderizou PDF no ambiente.

## 4. Células revistas (22)

Legenda do veredito: confere, corrigido, não verificado. Antes (v0.1) = não verificado em todas.

### E19 - Metas climáticas validadas

#### E19 / BR (Smart Fit) - **confere** (antes: não verificado)

- **(1) Existência exigida?** não
- **(2) Divulgação exigida?** Voluntária em 2024-2026; a obrigatoriedade de 2026 (art. 2º) foi revogada pela Res. CVM 244/2026; a partir de 01/01/2027 quem optar por não arquivar relatório de sustentabilidade deve justificar por comunicado ao mercado.
- **(3) Cumpra-ou-explique?** Sim, a partir de 2027 (pratique-ou-explique sobre arquivar o relatório); não é dever de ter meta.
- **Citação:** "Fica estabelecida, em caráter voluntário, a opção de elaboração e divulgação"
- **Arquivo e página:** resol193consolid.pdf - p.2 (art. 1º); p.3 (art. 2º revogado); p.4 (parágrafo único do art. 3º)
- **Classe do piso:** nenhum (P2 só a partir de 2027, e sobre arquivar o relatório, não sobre ter meta)
- **Veredito:** Confere. O texto consolidado da Res. CVM 193 mostra relato voluntário, art. 2º revogado pela Res. 244 e pratique-ou-explique só a partir de 2027. Não há dever de ter meta. A correção pedida na v0.1 (citar a Res. 244) está atendida na v0.5 das rubricas.
- **Lacuna:** Adesão voluntária da Smart Fit ao padrão CBPS/ISSB em 2024-2025 não conferida em documento da empresa.

#### E19 / US (Planet Fitness) - **confere** (antes: não verificado)

- **(1) Existência exigida?** não (a regra da SEC, mesmo se vigente, só exige descrever meta que o registrante já definiu e que seja material)
- **(2) Divulgação exigida?** A regra final da SEC (Release 33-11275) exige descrever metas materiais já definidas (Item 1504); a efetividade da regra em 2024-2025 NÃO consta do release (suspensão e retirada de defesa só em fonte secundária).
- **(3) Cumpra-ou-explique?** Não
- **Citação:** "If a registrant has set a material target or goal to reduce emissions"
- **Arquivo e página:** 33-11275.pdf - p.214 (Item 1504); p.1 (data de vigência); p.168 (supervisão do conselho, Item 1501)
- **Classe do piso:** P2 (se vigente)
- **Veredito:** Confere quanto ao que importa para o piso: a regra só exige DIVULGAR meta já definida e material; não exige ter meta. Se a regra estava ou não em vigor em 2024-2025 o release não diz e continua só em fonte secundária (Mintz, v0.1); isso não altera nenhum critério, porque em qualquer hipótese o dever é de divulgação (P2).
- **Lacuna:** Suspensão judicial e retirada de defesa só em fonte secundária; leis estaduais (ex.: Califórnia) não examinadas; Regulation S-K não recebida.

#### E19 / UK (The Gym Group) - **confere** (antes: não verificado)

- **(1) Existência exigida?** não (nenhum dispositivo lido obriga a TER meta; a lei manda descrever as metas 'usadas' pela empresa)
- **(2) Divulgação exigida?** Sim: strategic report de companhia 'traded' com mais de 500 empregados deve conter descrição das metas usadas para gerir riscos climáticos e do desempenho contra elas; os subitens (e) a (h) podem ser omitidos com explicação (4A)-(4B).
- **(3) Cumpra-ou-explique?** Sim para o TCFD nas Listing Rules (UKLR 6.6.6R(8): declarar se divulgou de forma consistente com o TCFD e, se não, explicar); a lei societária é dever de divulgar, com omissão justificada.
- **Citação:** "a description of the targets used by the company to manage climate-related risks"
- **Arquivo e página:** data.pdf; UKLR 6 Equity shares (commercial companies)_ continuing obligations.pdf - data.pdf p.57 (s.414CA), p.60-61 (s.414CB(2A)(g),(4A)-(4B)); UKLR 6 p.22 (6.6.6R(8))
- **Classe do piso:** P2 / cumpra-ou-explique
- **Veredito:** Confere: ter meta não é exigido. O texto é dever de DESCREVER metas usadas e, para os subitens (e)-(h), com possibilidade de omissão justificada (P2). A Listing Rule é comply-or-explain (não é obrigação de ter). A afirmação da rubrica 'planos de transição não obrigatórios' não pôde ser conferida: o s.414CB lido não menciona plano de transição.
- **Lacuna:** Os textos são as versões consolidadas de 06-07/11/2026 e da Listing Rule de novembro 2026, não necessariamente as vigentes em FY2024-2025 (o s.414CB(A1) vem de 2022, logo já vigorava). A Gym Group ser 'traded company' com mais de 500 empregados e companhia constituída no Reino Unido não foi conferido em documento da empresa.

#### E19 / AU (Viva Leisure) - **confere** (antes: não verificado)

- **(1) Existência exigida?** não (AASB S2 manda divulgar metas que a entidade 'definiu'; não manda definir)
- **(2) Divulgação exigida?** Sim, para as entidades que a Corporations Act determinar (três datas de aplicação: exercícios iniciados em 01/01/2025, 01/07/2026 e 01/07/2027); a classificação da Viva em grupo depende da Corporations Act, que não foi recebida (arquivo de 0 bytes).
- **(3) Cumpra-ou-explique?** Não
- **Citação:** "the quantitative and qualitative climate-related targets it has set"
- **Arquivo e página:** AASBS2_09-24.pdf - p.13 (par. 33); p.4 (application date)
- **Classe do piso:** P2
- **Veredito:** Confere quanto ao ponto de piso: AASB S2 exige divulgar metas definidas, não ter meta (P2). A parte escalonada (grupos e datas) agora tem confirmação primária das três datas (p.4), mas QUAL grupo a Viva integra depende dos limiares da Corporations Act, não recebida.
- **Lacuna:** Grupo da Viva (G1, G2 ou G3) e limiares de receita, ativos e empregados: Corporations Act (Capítulo 2M, via www5.austlii...pdf, 0 bytes) não lida. Sem efeito de nível, porque o dever é de divulgação em qualquer grupo.


### S23 - Cobertura do canal de denúncias

#### S23 / UK (The Gym Group) - **confere** (antes: não verificado)

- **(1) Existência exigida?** não por lei lida: a PIDA protege quem denuncia, não manda criar canal; o Código de Governança (Provision 6) recomenda um meio para a força de trabalho, em cumpra-ou-explique
- **(2) Divulgação exigida?** A listada deve declarar como aplicou os Princípios do Código e se cumpriu as Provisions, explicando os desvios (UKLR 6.6.6R(5)-(6)).
- **(3) Cumpra-ou-explique?** Sim (Provision 6 do Código, via UKLR 6.6.6R(6))
- **Citação:** "a means for the workforce to raise concerns in confidence"
- **Arquivo e página:** uk_corporate_governance_code_2024_krcm5ss.pdf; data (2).pdf; UKLR 6 Equity shares (commercial companies)_ continuing obligations.pdf - Código p.8 (Provision 6) e p.5 (comply-or-explain); PIDA p.1-4; UKLR 6 p.21 (6.6.6R(5)-(6))
- **Classe do piso:** nenhum (cumpra-ou-explique)
- **Veredito:** Confere: a PIDA não obriga a ter canal, e o Código recomenda em cumpra-ou-explique, restrito à 'workforce'. A abertura do canal a externos (atributo b) e a operação por terceiro (atributo a) não são exigidas no Reino Unido.
- **Lacuna:** Páginas do Código citadas pelo índice do PDF (a numeração impressa tem deslocamento de 1). Aplicabilidade de UKLR 6.6.6R a The Gym Group não conferida em documento da empresa.


### S38 - Fornecedores submetidos a critérios sociais

#### S38 / BR (Smart Fit) - **confere** (antes: não verificado)

- **(1) Existência exigida?** não: nenhum texto lido obriga a aplicar critérios sociais a fornecedores
- **(2) Divulgação exigida?** Parcial: o FRE (Anexo C da Res. CVM 80) exige dizer se o código de conduta abrange terceiros como fornecedores; o Decreto 11.129 (art. 57) lista a extensão do código e a diligência de terceiros apenas como parâmetros de avaliação do programa de integridade (anticorrupção).
- **(3) Cumpra-ou-explique?** Não
- **Citação:** "O código de conduta pode abranger terceiros, tais como fornecedores e prestadores de serviço"
- **Arquivo e página:** EMI.0011.pdf; decreto.pdf; LEI-FEDERAL-N°-12.846_2013-DISPOE-SOBRE-A-RESPONSABILIZACAO-ADMINISTRATIVA-E-CIVIL-DE-PESSOAS-JURIDICAS-POR-ATOS-CONTRA-A-ADMINISTRACAO-PUBLICA.pdf; resol080consolid.pdf - EMI.0011 p.22; decreto.pdf p.14 (lido como imagem); Lei p.3; Res. 80 p.139-140 e p.67
- **Classe do piso:** P2 / facultativo
- **Veredito:** Confere com ressalva de escopo: no conjunto lido (Novo Mercado completo, Res. CVM 80 completa, Lei 12.846 e Decreto 11.129 art. 57) não há dever de diligência social em fornecedores; o que existe é facultativo ('pode'), parâmetro de dosimetria ou divulgação. Legislação fora do conjunto (ex.: normas trabalhistas gerais) não foi lida.
- **Lacuna:** O arquivo EMI.0011.pdf traz entrada em vigor em 02/01/2018 (art. 68) e não identifica a data da revisão; o art. 31 lido coincide com o da versão 2023 da rodada anterior. Adesão da Smart Fit ao Novo Mercado e versão vigente em 2024-2025 não conferidas.

#### S38 / US (Planet Fitness) - **não verificado** (antes: não verificado)

- **(1) Existência exigida?** nenhum dos textos recebidos cria dever de aplicar critérios sociais a fornecedores, mas os textos NÃO são os vigentes (ver lacunas)
- **(2) Divulgação exigida?** Indício: a lei da Califórnia (resumo do Procurador-Geral) exige divulgar 'em que medida, se alguma' a empresa faz verificação, auditoria, certificação, responsabilização interna e treinamento na cadeia, para varejista ou fabricante com receita global acima de US$ 100 milhões.
- **(3) Cumpra-ou-explique?** Não
- **Citação:** "disclose information regarding their efforts to eradicate human trafficking and slavery"
- **Arquivo e página:** BILLS-117hr1155rds.xml; california_transparency_in_supply_chains_act_oag_resumo.txt - UFLPA: seções 4 e 9; resumo da Califórnia: texto inteiro
- **Classe do piso:** nenhum confirmado (P2 provável na Califórnia, aplicabilidade não conferida)
- **Veredito:** Continua não verificado. O que os textos mostram: nenhum cria dever de critério social em fornecedores e a lei da Califórnia é dever de DIVULGAR (P2), com a ressalva de que o enquadramento 'retail seller or manufacturer' da Planet Fitness (franqueadora de academias) não foi conferido. Falta o texto da UFLPA promulgada, o Tariff Act s.307 e o texto da lei californiana.
- **Lacuna:** Texto promulgado da UFLPA (Public Law); Tariff Act of 1930 s.307; texto do S.B. 657 e do Cal. Civ. Code (só o resumo); outras leis estaduais; enquadramento da Planet Fitness (varejista/fabricante e receita na Califórnia).

#### S38 / UK (The Gym Group) - **confere** (antes: não verificado)

- **(1) Existência exigida?** não: o MSA permite declarar que a organização não tomou nenhuma medida
- **(2) Divulgação exigida?** Sim, para organização comercial que fornece bens ou serviços e tem faturamento igual ou acima do valor prescrito em regulamento (GBP 36 milhões segundo a orientação oficial); o conteúdo do s.54(5) é facultativo ('may include').
- **(3) Cumpra-ou-explique?** Não (dever legal de publicar a declaração, exequível por ação civil do Secretary of State)
- **Citação:** "a statement that the organisation has taken no such steps"
- **Arquivo e página:** data (3).pdf; transperency.pdf - data (3).pdf p.52-53 (s.54); transperency.pdf p.4 (limite de GBP 36 milhões; lido como imagem)
- **Classe do piso:** P2
- **Veredito:** Confere exatamente o que a rubrica afirma: declaração anual acima do limite de faturamento, conteúdo não obrigatório. O limite de GBP 36 milhões foi lido na orientação estatutária (p.4), não no regulamento que o fixa. P2: só o dever de publicar a declaração; o fato executado (avaliação, auditoria, achado) continua contando.
- **Lacuna:** O regulamento (SI) que fixa o limite não foi recebido; o faturamento da The Gym Group não foi comparado ao limite. A orientação lida é a versão de 01/12/2025.


### G13 - Treinamento em ética e integridade

#### G13 / US (Planet Fitness) - **não verificado** (antes: não verificado)

- **(1) Existência exigida?** não verificado
- **(2) Divulgação exigida?** Não verificado quanto a treinamento. O FAQ da NYSE mostra que a empresa listada deve ter e publicar no site código de conduta e ética e divulgar dispensas (303A.10), sem tratar de treinamento.
- **(3) Cumpra-ou-explique?** não verificado
- **Citação:** "Code of Business Conduct and Ethics Requirements"
- **Arquivo e página:** final_faq_nyse_listed_company_manual_section_303a_updated_1_4_10.pdf - p.13 (Section G); p.1-2 e p.4
- **Classe do piso:** nenhum confirmado
- **Veredito:** Continua não verificado. O FAQ confirma a obrigação de ter código de conduta, mas não responde se há dever de treinamento. Falta o texto do 303A.10 e o Item 406 da Regulation S-K.
- **Lacuna:** Texto do NYSE Listed Company Manual 303A.10 (comentário); Regulation S-K Item 406; FCPA; edição do FAQ posterior a 2010 (se houver).

#### G13 / UK (The Gym Group) - **confere** (antes: não verificado)

- **(1) Existência exigida?** não: 'procedimentos adequados' são defesa, não obrigação; treinamento é item de orientação não prescritiva
- **(2) Divulgação exigida?** Parcial: a declaração do MSA 'may include' o treinamento disponível; o strategic report deve descrever políticas anticorrupção e antissuborno (e explicar se não há política).
- **(3) Cumpra-ou-explique?** Não (nenhum dos textos lidos é cumpra-ou-explique sobre treinamento)
- **Citação:** "a defence for C to prove that C had in place adequate procedures"
- **Arquivo e página:** data (4).pdf; bribery-act-2010-guidance.pdf; data.pdf; data (3).pdf - data (4).pdf p.1 (s.7(2)); guidance p.21 e p.30 (Principle 5); data.pdf p.59-60; data (3).pdf p.53
- **Classe do piso:** P2 (descrever políticas); defesa (não é obrigação)
- **Veredito:** Confere: o Bribery Act não impõe treinamento; cria uma defesa (que o réu deve provar) e a orientação oficial diz que seus princípios não são prescritivos. O dever de descrever políticas anticorrupção (s.414CB) é de divulgação (P2).
- **Lacuna:** A defesa de 'adequate procedures' cria incentivo forte, mas isso não é obrigação legal de ter ou fazer. Aplicabilidade do s.414CB a The Gym Group não conferida em documento da empresa.

#### G13 / AU (Viva Leisure) - **não verificado** (antes: não verificado)

- **(1) Existência exigida?** não verificado
- **(2) Divulgação exigida?** não verificado na lei; o código ASX recomenda ter e divulgar código de conduta (Rec. 3.2) e o comentário diz que todos os empregados devem receber treinamento adequado
- **(3) Cumpra-ou-explique?** Sim (as Recomendações ASX são 'if not, why not', via Listing Rule 4.10.3)
- **Citação:** "all employees must receive appropriate training on their obligations under the code"
- **Arquivo e página:** cgc-principles-and-recommendations-fourth-edn.pdf; Chapter04.pdf - CGC p.19 (Rec. 3.2 e comentário); Chapter04 p.9 (regra 4.10.3)
- **Classe do piso:** nenhum confirmado (cumpra-ou-explique)
- **Veredito:** Continua não verificado. O código ASX é comply-or-explain e o texto sobre treinamento está no comentário, não na recomendação. A pergunta de fundo (a lei australiana de 2024 impõe procedimentos?) não é respondida por nenhum arquivo recebido.
- **Lacuna:** Lei de 2024 (Crimes Legislation Amendment, suborno estrangeiro, 'failure to prevent'); Corporations Act. Edição da ASX vigente em 2026 (o arquivo é a 4ª ed., fev. 2019).


### G24 - Metas ESG com baseline e prazo

#### G24 / BR (Smart Fit) - **confere** (antes: não verificado)

- **(1) Existência exigida?** não: o FRE só pede objetivos de diversidade 'se houver'
- **(2) Divulgação exigida?** Sim: o FRE (Anexo C) exige informar a composição por gênero e cor ou raça e, se houver, os objetivos específicos de diversidade; o Novo Mercado art. 33 exige critérios de diversidade na política de indicação (critério, não meta).
- **(3) Cumpra-ou-explique?** Sim para o Informe do Código de Governança (Anexo D da Res. 80: prática 'se segue e, se não, justifique'); não para o FRE e para o Novo Mercado
- **Citação:** "se houver, objetivos específicos que o emissor possua com relação à diversidade de gênero"
- **Arquivo e página:** resol080consolid.pdf; EMI.0011.pdf - Res. 80 p.144 (7.1(e)); p.181 (Anexo D); EMI.0011 p.23 (art. 33)
- **Classe do piso:** P2 / cumpra-ou-explique
- **Veredito:** Confere: não há meta obrigatória. Ter objetivo de diversidade é opcional ('se houver') e o resto é divulgação (P2) ou comply-or-explain.
- **Lacuna:** O arquivo da Res. 80 traz duas versões do Anexo C (p.55-116 e p.117-172) sem dizer qual vigora em cada exercício; o item 7.1(e) consta da segunda. Metas ambientais ou sociais não discutidas na norma lida (nenhuma exigência encontrada).

#### G24 / NL (Basic-Fit) - **não verificado** (antes: não verificado)

- **(1) Existência exigida?** Metas de gênero: sim, segundo a nota explicativa do Código e a página do SER (a lei não foi lida); metas ESG em geral: não
- **(2) Divulgação exigida?** Segundo as duas fontes, a 'grande' NV ou BV deve fixar metas apropriadas e ambiciosas para conselho, diretoria e subtopo e relatá-las ao SER; companhias listadas na Euronext Amsterdã têm cota de um terço no conselho de supervisão.
- **(3) Cumpra-ou-explique?** O Código 2022 (2.1.5) é comply-or-explain e pede metas específicas de diversidade; a lei é obrigação, não cumpra-ou-explique
- **Citação:** "go further than the legal requirements of Article 2:142b of the Dutch Civil Code"
- **Arquivo e página:** Dutch+Corporate+Governance+Code+2022.pdf; ser.pdf - Código p.24 (2.1.5 e nota), p.9 (comply-or-explain); ser.pdf p.1-2 (lido como imagem)
- **Classe do piso:** P1 provável, só para metas de gênero (já excluídas na rubrica)
- **Veredito:** Continua não verificado quanto à lei, mas agora com dois indícios convergentes de que as metas de GÊNERO são obrigação legal para a 'grande' vennootschap. A rubrica já exclui metas de gênero por lei da contagem do G24; por isso a célula não muda critério. Se fosse promovida a confirmed, só reforçaria a exclusão atual.
- **Lacuna:** Texto do art. 2:166 e 2:142b do Código Civil holandês e do Stb. 2022, 182. A Basic-Fit ser 'grande' e listada na Euronext Amsterdã não foi conferido em documento da empresa.

#### G24 / US (Planet Fitness) - **não verificado** (antes: não verificado)

- **(1) Existência exigida?** não verificado (a regra climática da SEC trata só de metas de clima, que o E19 já cobre)
- **(2) Divulgação exigida?** não verificado: Regulation S-K Item 407(c)(2)(vi) não foi recebida
- **(3) Cumpra-ou-explique?** Não
- **Citação:** sem trecho literal aproveitável
- **Arquivo e página:** 33-11275.pdf; final_faq_nyse_listed_company_manual_section_303a_updated_1_4_10.pdf - 33-11275 p.214 (só metas climáticas)
- **Classe do piso:** nenhum confirmado
- **Veredito:** Continua não verificado: o item que a rubrica cita (Reg. S-K 407(c)(2)(vi)) não foi recebido e nenhum outro arquivo dos EUA responde.
- **Lacuna:** Regulation S-K Items 407 e 402; regras de listagem NYSE sobre diversidade.

#### G24 / UK (The Gym Group) - **confere** (antes: não verificado)

- **(1) Existência exigida?** não: a regra de listagem fixa metas de diversidade do conselho e exige DECLARAR se foram atingidas; não obriga a atingi-las
- **(2) Divulgação exigida?** Sim: declaração com os alvos não atingidos, as razões, a data de referência, mudanças posteriores, dados numéricos por gênero e etnia e a abordagem de coleta (UKLR 6.6.6R(9)-(11)).
- **(3) Cumpra-ou-explique?** Sim (cumpra-ou-explique sobre os alvos de 40% de mulheres, uma mulher em cargo sênior e um membro de minoria étnica)
- **Citação:** "whether the listed company has met the following targets on board diversity"
- **Arquivo e página:** UKLR 6 Equity shares (commercial companies)_ continuing obligations.pdf - p.23 (6.6.6R(9)-(11))
- **Classe do piso:** cumpra-ou-explique
- **Veredito:** Confere: cumpra-ou-explique sobre alvos de diversidade do conselho, sem meta obrigatória. Metas de gênero em conselho já são excluídas pelo G24.
- **Lacuna:** Versão de novembro de 2026 da regra; texto do exercício 2024-2025 não confrontado.

#### G24 / AU (Viva Leisure) - **confere** (antes: não verificado)

- **(1) Existência exigida?** não: Rec. 1.5 é recomendação
- **(2) Divulgação exigida?** Sim: a entidade deve divulgar no relatório de governança em que medida seguiu as recomendações e identificar as não seguidas com as razões (regra 4.10.3).
- **(3) Cumpra-ou-explique?** Sim (Rec. 1.5: política de diversidade, objetivos mensuráveis de gênero ou, alternativamente, indicadores da lei de igualdade de gênero; a regra 4.10.3 impõe o relato 'if not, why not')
- **Citação:** "set measurable objectives for achieving gender diversity"
- **Arquivo e página:** cgc-principles-and-recommendations-fourth-edn.pdf; Chapter04.pdf - CGC p.12 (Rec. 1.5); Chapter04 p.9 (4.10.3)
- **Classe do piso:** cumpra-ou-explique
- **Veredito:** Confere: objetivo mensurável de gênero é recomendação com relato 'if not, why not', não lei. Metas de gênero já são excluídas do G24.
- **Lacuna:** É a 4ª edição (fev. 2019); edição vigente em 2026 não confirmada. Lei australiana de igualdade de gênero (WGEA) citada no código, não lida. Corporations Act não lida.


### G27 - Remuneração variável vinculada a metas ESG

#### G27 / BR (Smart Fit) - **confere** (antes: não verificado)

- **(1) Existência exigida?** não: nenhum dispositivo lido exige métrica ESG na remuneração
- **(2) Divulgação exigida?** Sim: o FRE exige descrever a política de remuneração e os principais indicadores de desempenho de cada elemento, 'se for o caso' os ligados a ASG; o Informe do Código de Governança pede relatar se a diretoria é avaliada por metas financeiras e não financeiras.
- **(3) Cumpra-ou-explique?** Sim, para o Informe do Código de Governança (práticas 3.3 e 3.4, comply-or-explain); não para o FRE
- **Citação:** "se for o caso, indicadores ligados a questões ASG"
- **Arquivo e página:** resol080consolid.pdf - p.149 (item 8.1(c)(i)); p.87-88 (item 13.1, primeira versão); p.188-189 (Anexo D, itens 20-21)
- **Classe do piso:** P2 / cumpra-ou-explique
- **Veredito:** Confere: dever de DIVULGAR o desenho e, se for o caso, os indicadores ASG; ter indicador ASG não é exigido (P2); o Informe do Código é comply-or-explain. A rubrica cita 'item 8', que corresponde à segunda versão do Anexo C.
- **Lacuna:** O arquivo traz duas versões do Anexo C; qual vigora em cada exercício não está no texto. A coluna 'X' marca campos facultativos para a categoria B; a categoria de registro da Smart Fit não foi verificada.

#### G27 / UK (The Gym Group) - **confere** (antes: não verificado)

- **(1) Existência exigida?** não: nenhum texto lido obriga a ter métrica ESG na remuneração
- **(2) Divulgação exigida?** Sim: a companhia 'quoted' deve preparar o relatório de remuneração; a política deve conter resumo detalhado das condições de desempenho dos LTIs e opções, explicação da escolha e, se não há condição, explicar por quê.
- **(3) Cumpra-ou-explique?** O Código 2024 (Provisions 32-40) é comply-or-explain e não menciona métricas ESG; a lei é dever de divulgar
- **Citação:** "a detailed summary of any performance conditions"
- **Arquivo e página:** data (1).pdf; data.pdf; uk_corporate_governance_code_2024_krcm5ss.pdf - data (1).pdf p.1-2 (Sch. 8 par. 3); data.pdf p.68-70 (ss.420-422); Código p.16-17
- **Classe do piso:** P2
- **Veredito:** Confere: dever de descrever condições de desempenho e explicar a escolha (P2); nada obriga a ter métrica ESG. A afirmação 'divulgação ex-post de atingimento obrigatória' da rubrica v0.2 não foi conferida porque o Schedule 8 lido é a versão de 2023 e o Companies Act traz alteração de 2025 (S.I. 2025/439) no cabeçalho do capítulo.
- **Lacuna:** O Schedule 8 recebido tem a legenda 'draft... since made as SI' e data de geração de 08/06/2023; alterações de 2025 não lidas. O trecho do relatório sobre o resultado do exercício (single figure) não foi localizado no recorte recebido.

#### G27 / AU (Viva Leisure) - **não verificado** (antes: não verificado)

- **(1) Existência exigida?** não verificado
- **(2) Divulgação exigida?** não verificado na lei; AASB S2 par. 29(g) exige descrever 'se e como' considerações climáticas entram na remuneração executiva e o percentual vinculado, para quem aplicar a norma
- **(3) Cumpra-ou-explique?** não verificado
- **Citação:** "whether and how climate-related considerations are factored into executive remuneration"
- **Arquivo e página:** AASBS2_09-24.pdf; cgc-principles-and-recommendations-fourth-edn.pdf - AASB S2 p.13 (par. 29(g)); CGC p.32-33 (Principle 8)
- **Classe do piso:** P2 (AASB S2, se a Viva aplicar); lei não lida
- **Veredito:** Continua não verificado: a rubrica cita o relatório de remuneração da Corporations Act, que não veio. O AASB S2 mostra dever de divulgar (P2), não de ter métrica.
- **Lacuna:** Corporations Act s.300A e regulamentos (arquivo www5.austlii...pdf, 0 bytes).


### G39 - Supervisão ESG pelo conselho

#### G39 / BR (Smart Fit) - **confere** (antes: não verificado)

- **(1) Existência exigida?** não: nenhum texto lido exige supervisão de ESG pelo conselho
- **(2) Divulgação exigida?** Sim: o FRE exige descrever o papel dos órgãos de administração na avaliação, gerenciamento e supervisão dos riscos e oportunidades relacionados ao clima.
- **(3) Cumpra-ou-explique?** Sim, para o Informe do Código de Governança (princípio 2.1: o conselho considera os impactos na sociedade e no meio ambiente e avalia a exposição a riscos); não para o Novo Mercado
- **Citação:** "papel dos órgãos de administração na avaliação, gerenciamento e supervisão"
- **Arquivo e página:** resol080consolid.pdf; EMI.0011.pdf - Res. 80 p.144 (7.1(f)) e p.179 (Anexo D); EMI.0011 p.16-17 e p.22-23
- **Classe do piso:** P2 (clima, FRE); fronteira registrada (NM art. 22 IV(d) e art. 34)
- **Veredito:** Confere com uma observação ao architect: o Novo Mercado exige comitê de auditoria que monitore exposições de risco e política de risco aprovada pelo conselho que cita risco ambiental como exemplo. Pelo padrão da própria rubrica (mandato sobre riscos em geral não atribui supervisão ESG) isso NÃO é P1, mas a fronteira é fina e fica registrada.
- **Lacuna:** Duas versões do Anexo C no arquivo (7.1(f) consta da segunda). Lei 6.404 e demais normas da CVM fora do conjunto.

#### G39 / UK (The Gym Group) - **confere** (antes: não verificado)

- **(1) Existência exigida?** não: o texto manda DESCREVER a governança de riscos climáticos, não ter supervisão; o Código 2024 não trata de ESG no conselho
- **(2) Divulgação exigida?** Sim: o strategic report deve descrever os arranjos de governança para avaliar e gerir riscos e oportunidades climáticos; esse subitem (a) não pode ser omitido (a omissão do (4A) só alcança (e)-(h)).
- **(3) Cumpra-ou-explique?** Sim para o TCFD (UKLR 6.6.6R(8)) e para o Código (comply-or-explain); a lei é dever de divulgar
- **Citação:** "governance arrangements in relation to assessing and managing climate-related risks and opportunities"
- **Arquivo e página:** data.pdf; UKLR 6 Equity shares (commercial companies)_ continuing obligations.pdf; uk_corporate_governance_code_2024_krcm5ss.pdf - data.pdf p.60; UKLR 6 p.22; Código p.7
- **Classe do piso:** P2
- **Veredito:** Confere: dever de descrever a governança climática (P2) e comply-or-explain pelo TCFD; ter supervisão ESG no conselho não é exigido. Os elementos dos níveis 1 a 3 continuam a pontuar para todas.
- **Lacuna:** Aplicabilidade a The Gym Group (traded company, mais de 500 empregados) não conferida em documento da empresa; Código: leitura por busca de termos nas Provisions lidas, sem leitura integral da seção de risco.

#### G39 / AU (Viva Leisure) - **confere** (antes: não verificado)

- **(1) Existência exigida?** não: Rec. 7.1 e 7.4 são recomendações; a norma climática manda descrever o órgão responsável, não ter
- **(2) Divulgação exigida?** Sim: AASB S2 par. 6 exige identificar o órgão ou indivíduo responsável pela supervisão de riscos e oportunidades climáticos (para quem aplicar a norma); a Rec. 7.4 pede divulgar exposição material a riscos ambientais ou sociais e sua gestão.
- **(3) Cumpra-ou-explique?** Sim (Recs. 7.1 e 7.4 'if not, why not', via Listing Rule 4.10.3)
- **Citação:** "whether it has any material exposure to environmental or social risks"
- **Arquivo e página:** cgc-principles-and-recommendations-fourth-edn.pdf; Chapter04.pdf; AASBS2_09-24.pdf - CGC p.29 (Rec. 7.1) e p.30 (Rec. 7.4; marcas de nota de rodapé omitidas na citação); Chapter04 p.9; AASB S2 p.6-7
- **Classe do piso:** P2 / cumpra-ou-explique
- **Veredito:** Confere: o código ASX recomenda (não é lei) e a norma climática exige descrever. A Rec. 7.1 trata de comitê de RISCO em geral, sem nomear ESG, e a 7.4 de divulgação. Nenhum critério do G39 sai.
- **Lacuna:** Corporations Act não recebida (nada sobre dever legal de supervisão ESG pode ser afirmado além do conjunto lido); 4ª edição (2019); grupo da Viva no regime climático não determinado.


## 5. Efeito proposto nas rubricas

Base: `legal_floor_rule_v0_4` (P1 retira o critério do crédito das seis; P2 não retira nada). Escopo da regra: células `confirmed` ou `corrected`.

### 5.1 Slugs de critério que passam a ser P1 em alguma jurisdição

**Nenhum.** Por rubrica:

| Rubrica | Slug de critério que passa a P1 | Jurisdição e citação | Efeito |
|---|---|---|---|
| E19 | nenhum | BR: voluntário até 2026 (Res. 193 art. 1º, p.2). US/UK/AU: dever de descrever metas definidas (P2) | nada sai do crédito |
| S23 | nenhum | UK: PIDA não obriga canal; Código Provision 6 é cumpra-ou-explique (Código p.8) | nada sai |
| S38 | nenhum | UK: MSA s.54(4)(b) permite declarar que nada foi feito (data (3) p.52). BR: só 'pode abranger terceiros' (EMI.0011 p.22). US segue `unverified` | nada sai |
| G13 | nenhum | UK: Bribery Act s.7(2) é defesa (data (4) p.1). US e AU seguem `unverified` | nada sai |
| G24 | nenhum | BR: 'se houver' (Res. 80 p.144). UK/AU: cumpra-ou-explique. NL: P1 provável só para metas de GÊNERO, que a rubrica já exclui | nada sai |
| G27 | nenhum | BR: 'se for o caso' (Res. 80 p.149); UK: dever de descrever condições (Sch. 8 par. 3(2)) | nada sai |
| G39 | nenhum | BR: descrever (Res. 80 p.144); UK: descrever (s.414CB(2A)(a)); AU: recomendação | nada sai |

Portanto nenhum slug deve sair do crédito das seis empresas por causa desta rodada. O que já saiu na v0.4 (P1 do Novo Mercado art. 31: abertura do canal a externos no S23 e
treinamento descrito e periodicidade no G13; metas de gênero em conselho no G24 para a Noruega) não é alterado pelos textos novos.

### 5.2 Células que deixam de ser `unverified` sem mudar critério (16)

E19 BR, US, UK, AU; S23 UK; S38 BR, UK; G13 UK; G24 BR, UK, AU; G27 BR, UK; G39 BR, UK, AU. Em todas, `muda_criterio_de_nivel: nao`.
A sugestão ao esg-specialist é só atualizar `legal_floor_status` dessas células no bloco `legal_floor_by_jurisdiction` das rubricas, e ajustar quatro textos:

1. **E19 UK:** a rubrica diz 'planos de transição não obrigatórios em 2024-2025'; o s.414CB lido não menciona plano de transição, então a frase não está conferida (manter como 'não conferido').
2. **G27 BR:** a rubrica cita 'FRE item 8': é o item 8.1 da segunda versão do Anexo C; na primeira versão é o 13.1. O texto consolidado não diz qual vigora em cada exercício.
3. **G27 UK:** a frase 'divulgação ex-post de atingimento obrigatória' (v0.2) não foi conferida (Schedule 8 recebido é versão de 2023 em formato 'draft'; há alteração de 2025 no cabeçalho do capítulo do Companies Act).
4. **S38 UK:** o limite de GBP 36 milhões vem da orientação estatutária (atualizada em 01/12/2025), não do regulamento.

### 5.3 Células que seguem `unverified` (6) e o que falta

| Célula | O que falta |
|---|---|
| S38 US | texto promulgado da UFLPA; Tariff Act s.307; texto do S.B. 657 da Califórnia (só o resumo); enquadramento da Planet Fitness |
| G13 US | NYSE Listed Company Manual 303A.10 (comentário); Reg. S-K Item 406 |
| G13 AU | lei australiana de 2024 sobre suborno estrangeiro; Corporations Act |
| G24 NL | texto dos arts. 2:166 e 2:142b do Código Civil holandês (indícios convergentes de P1 só para metas de gênero, já excluídas da rubrica) |
| G24 US | Regulation S-K Item 407(c)(2)(vi) (nenhum arquivo dos EUA trata de metas ESG não climáticas) |
| G27 AU | Corporations Act s.300A (arquivo de 0 bytes); AASB S2 par. 29(g) só dá dever de descrever |

### 5.4 Aplicabilidade à empresa que depende de porte ou segmento não conferido

- **Modern Slavery Act (The Gym Group):** o limite de GBP 36 milhões está na orientação (p.4), o faturamento da empresa não foi comparado ao limite.
- **Companies Act s.414CA (The Gym Group):** exige 'traded company' com mais de 500 empregados (s.414CA(1),(3)-(4)); não conferido em documento da empresa. UKLR 6.6.6R vale para companhia listada constituída no Reino Unido; idem.
- **Regime climático australiano (Viva):** o grupo (G1, G2, G3) depende dos limiares da Corporations Act, não recebida; sem efeito de nível (dever de divulgar em qualquer grupo). O A$100 milhões do Modern Slavery Act já estava lido na rodada 1; receita da Viva não conferida.
- **Lei da Califórnia (Planet Fitness):** exige 'retail seller or manufacturer' (declarado nas declarações de imposto), 'doing business' na Califórnia e receita global acima de US$ 100 milhões. O enquadramento de uma franqueadora de academias não foi conferido; texto da lei não recebido.
- **Lei holandesa de metas de gênero (Basic-Fit):** 'grande' vennootschap = 2 de 3 (ativos > EUR 20 mi, receita líquida > EUR 40 mi, 250 empregados), segundo o SER; ser listada na Euronext Amsterdã ativa também a cota de um terço. Não conferido em documento da empresa.
- **Novo Mercado e FRE (Smart Fit):** adesão ao segmento, versão do Regulamento vigente em 2024-2025 (o arquivo recebido não identifica a data da revisão) e categoria de registro na CVM (A ou B; campos 'X' são facultativos para B) não conferidas.
- **Regra climática da SEC (Planet Fitness):** a vigência em 2024-2025 não consta do release; a suspensão continua em fonte secundária.

### 5.5 Pontos para o architect

- **G39 BR, fronteira:** Novo Mercado art. 22 IV(d) (comitê de auditoria 'avalia e monitora as exposições de risco') e art. 34 (a política de risco cobre riscos 'tais como' o ambiental). Pelo padrão da rubrica (mandato sobre riscos em geral não atribui supervisão ESG) isso não é P1; se o architect preferir leitura mais estrita, o nível 1 do G39 via mandato do Comitê de Auditoria da Smart Fit mudaria de contexto para piso. Recomendo manter como está.
- **S23, atributo (a):** o FRE da Res. CVM 80 exige dizer se o canal é interno ou de terceiros e se recebe denúncias de terceiros (Anexo C, item 5.3 alínea b na segunda versão, p.139-140; p.67 na primeira): é divulgação (P2). O Informe do Código de Governança (Anexo D, item 27, p.194-195) recomenda canal independente em comply-or-explain: o atributo (a) não é P1 no Brasil, como a rubrica já assume.
- **G13 BR:** a primeira versão do Anexo C pede 'se e com que frequência' os empregados são treinados (p.67): P2, coerente com a rubrica. O Decreto 11.129 art. 57 (p.14 do PDF) confirma que treinamento (IV), canal aberto a terceiros (X) e diligência de terceiros (XIII) são parâmetros de avaliação para fins do art. 7º VIII da Lei 12.846, não obrigação.
- **Edição ASX:** os textos recebidos são a 4ª edição (fev. 2019). Se houver edição posterior vigente para os exercícios da Viva, as Recs. 1.5, 3.2, 7.1 e 7.4 precisam ser reconferidas.

## 6. Método e limites

- Leitura dos textos locais por extração (`_txt/`) e busca por termos, com leitura integral das páginas citadas. Nenhum site foi acessado, nenhuma conta criada, nenhum termo aceito, nenhum dado baixado.
- Três PDFs sem camada de texto (`decreto.pdf`, `ser.pdf`, `transperency.pdf`) foram lidos como imagem só nas páginas citadas (renderização local; sem OCR). As demais páginas desses arquivos não foram lidas.
- `rubrics_*.yaml`, `pilot_*.yaml`, `src/` e `legal_floors_v0.1.yaml` não foram alterados.

## Adendo v0.3 — correções da auditoria

Dados: [`config/scoring/legal_floors_v0.3.yaml`](../../config/scoring/legal_floors_v0.3.yaml) (cópia do v0.2, que fica preservado). Autor: research, 2026-11-18.
Decisão do architect: `confirmed` = a afirmação inteira da rubrica conferida em texto primário vigente.

### A. Células alteradas

| Célula | v0.2 | v0.3 | Citação (arquivo, página do PDF) |
|---|---|---|---|
| E19 US | confirmed | **confirmed** (reconfirmada com texto novo) | "the Final Rules have never gone into effect" (`33-11421.pdf` p.127) |
| E19 UK | confirmed | **confirmed** | "Where making disclosures on transition plans" (`UKLR 6 ...pdf` p.25) |
| G27 UK | confirmed | **unverified** | "a detailed summary of any performance conditions" (Sch. 8 par. 3(2)(a), redação de 2008: `data (1).pdf` p.2; `uk_si_2008_410_schedule8_data5.pdf` p.151) |
| G27 AU | unverified | **confirmed** (P2) | "a detailed summary of the performance condition" (Corporations Act s.300A(1)(ba), `C2019C00216VOL02REC01.pdf` p.89; impressa 55) |

**E19 US.** Primeiro a regra foi rebaixada (a citação da p.214 do release 33-11275 era do preâmbulo; o texto da regra está na p.856: "A registrant must disclose any climate-related target or goal if such target or goal has materially affected...", § 229.1504(a)). Depois o Release 33-11421 (SEC, "Rescission of Climate-Related Disclosure Rules", ação "Proposed withdrawal of final rules", 133 p.) trouxe o que faltava: a Comissão suspendeu as regras em 04/04/2024 "pending the completion of judicial review" e votou encerrar a defesa em 27/03/2025 (p.14); "the Final Rules remain stayed" (p.15); nunca foram codificadas no CFR por estarem suspensas (p.6); "have never gone into effect" (p.127). Isso sustenta a afirmação inteira (sem obrigação federal em vigor em 2024-2025). Registro: o 33-11421 é **proposta** de revogação (comentários até 03/08/2026), não ato final; a ordem de suspensão (Release 33-11280) e a decisão do Eighth Circuit só são relatadas, não foram recebidas. A classe do piso é **P2 em qualquer hipótese** (o Item 1504(a) só exige divulgar meta já definida).

**E19 UK.** A orientação da p.25 do UKLR 6 resolve a parte pendente: trata a divulgação de plano de transição como condicional ("Where making") e usa verbos de incentivo ("is encouraged to assess", "encourages"); o s.414CB não menciona plano de transição. Logo nenhum dispositivo lido obriga a ter plano de transição nem meta; mantida `confirmed`. Ressalva em `lacunas`: é orientação (G) na versão de novembro de 2026, que pode ter texto posterior ao exercício 2024-2025.

**G27 UK.** `data (1).pdf` é o Schedule 8 como originalmente feito em 2008; a legenda "draft... since made as SI" e a data de 08/06/2023 são só a geração do arquivo (a descrição anterior, "versão de 2023", estava errada e foi corrigida no YAML, aqui e no registry). O SI 2008/410 inteiro (`uk_si_2008_410_schedule8_data5.pdf`) confirma: cabeçalho "Status: This is the original version (as it was originally made)", data de geração 2026-09-30. Continua `unverified`. **Falta exatamente** a versão "latest available (revised)" do Schedule 8 do SI 2008/410 (o Companies Act anota alteração S.I. 2025/439 no capítulo do relatório de remuneração). O texto de 2008 só exige descrever as condições de desempenho (P2 provável), mas o dever atual não está comprovado.

**G27 AU.** Corporations Act 2001, compilação nº 95 de 01/07/2019 (versão autorizada C2019C00216, volume 2): a s.300A(1) obriga a companhia listada a incluir, em seção separada do relatório dos diretores, a discussão da política de remuneração (a) e da relação com o desempenho (b) e, se um elemento depende de condição de desempenho, o resumo detalhado, a razão da escolha e o método de avaliação (ba); a alínea (d) exige explicar por que um elemento em valores mobiliários não depende de condição. Nada exige ter métrica ESG: classe **P2**. Ressalva: emendas posteriores a 2019 (inclusive o regime de relatório de sustentabilidade de 2024) não foram verificadas, e só a s.300A foi lida nos seis volumes.

### B. Vigência do Código de Governança do Reino Unido, por exercício (S23 UK, G27 UK, G39 UK)

O Código de 2024 só se aplica a períodos contábeis iniciados a partir de 01/01/2025 (Código 2024 p.6; Provision 29 a partir de 01/01/2026). O Código de julho de 2018 (`2018-uk-corporate-governance-code-final.pdf`, recebido e lido) aplica-se a períodos iniciados a partir de 01/01/2019 (p.6), logo ao FY2024 da The Gym Group.

| Ponto | FY2024 (Código 2018) | FY2025 (Código 2024) |
|---|---|---|
| Provision 6 (canal para a força de trabalho, S23) | p.8 do arquivo de 2018: "There should be a means for the workforce to raise concerns in confidence" | p.8 do arquivo de 2024, mesmo texto |
| Remuneração (G27) | Provisions 32-41 (p.16-17): política, comitê, malus e clawback; nenhuma métrica ESG | Provisions 32-40 (p.16-17): idem |
| Conselho e ESG (G39) | Provision 1 (p.7) e Provision 29 sobre risco (p.15): sem atribuição de ESG ao conselho | Provision 1 (p.7); Provision 29 só a partir de 2026 |

O texto da Provision 6 é idêntico nas duas edições, então o veredito de S23 UK vale para os dois exercícios; G39 UK e G27 UK não dependem do Código para o veredito (G39: s.414CB; G27: lei). A data de início do exercício da empresa não foi conferida em documento da empresa. O registro está em `lacunas` das três células.

### C. Registry

- `uv run pytest ... tests/test_qa_registry_rules.py` falhava por URLs compartilhadas. Fusões: Decreto 11.129, Código do Reino Unido (FRC), UKLR 6 e Novo Mercado passam a ser evidência nova das entradas já existentes (`leg-br-decreto-11129-2022`, `leg-uk-frc-corporate-governance-code`, `sec-uk-fca-diversity-listing-rules`, `fw-b3-novo-mercado`); Res. CVM 193 e 80 viraram uma entrada por órgão; ASX CGC e Listing Rules cap. 4 viraram uma entrada. Os textos legislation.gov.uk (Companies Act, SI 2008/410 Sch. 8, PIDA, MSA, Bribery Act s.7) viraram uma entrada por órgão. Nenhuma URL foi inventada: onde o arquivo não traz URL específica, a entrada usa a raiz do órgão emissor (ou, no caso do guia do Home Office, a URL do rodapé do PDF).
- `accessed` das entradas leg2 e das evidências acrescentadas é a data de recebimento do arquivo (2026-11-18); a nota diz que se trata de arquivo entregue pelo usuário em `data/raw/legal/`, origem do download não registrada.
- Novo Mercado: a nota agora diz o que o arquivo diz (vigência de 02/01/2018 no art. 68; data da revisão não identificada; o rótulo "Versão 2023" vem da URL).
- Novas fontes registradas: os seis volumes da Corporations Act compilação 95 (só o volume 2, s.300A, foi lido), `33-11421.pdf` (na entrada da SEC), o Código do Reino Unido de 2018 (na entrada do FRC) e `uk_si_2008_410_schedule8_data5.pdf` (na entrada legislation.gov.uk).

### D. Contagem

v0.2: confirmed 27, corrected 9, unverified 6. v0.3: **confirmed 27, corrected 9, unverified 6** (E19 US e E19 UK ficam confirmed; G27 UK passa a unverified; G27 AU passa a confirmed). Seguem `unverified`: S38 US, G13 US, G13 AU, G24 NL, G24 US, G27 UK.

## Adendo v0.4 — G27 Reino Unido confirmado (2026-11-18)

Dados estruturados: `config/scoring/legal_floors_v0.4.yaml` (cópia do v0.3 com esta única mudança).
Contagem final: **28 confirmados, 9 corrigidos, 5 sem verificação** (S38 US, G13 US, G13 AU, G24 NL, G24 US).

| Célula | v0.3 → v0.4 | Texto e página |
|---|---|---|
| G27 UK | unverified → **confirmed**, classe P2 | SI 2008/410, Schedule 8, redação revista: par. 2(5) (p.174), par. 7(1)(c) (p.177), par. 12(3)(a)–(c) "details of any performance measures and the relative weighting of each", metas e desempenho real (p.180), par. 26(d) e 27(a), explicação da escolha das medidas (p.193) |

- Arquivo: `data/raw/legal/uk_si_2008_410_schedule8_revised_data6.pdf` (nome original "data (6).pdf"; 208 páginas;
  SHA-256 66c65bb0a20e8c637fdc6383bffacb9f148cbad1f12134099b5ee908ce507d12), entregue pelo usuário em 2026-11-18;
  origem do download não registrada.
- É a redação revista: as pp.1–2 trazem "Changes to legislation: There are currently no known outstanding effects" e
  "Document Generated: 2026-09-22"; o texto incorpora a substituição de 2013 (SI 2013/1981) e o SI 2025/439.
- O Schedule 8 (pp.174–199) não traz nenhuma ocorrência de environment, sustainab, climate, ESG ou social: nada
  obriga a adotar métrica ESG. É dever de divulgar medidas, pesos, metas e resultado.
- Leituras: architect (primeira) e auditor independente da v0.13 (segunda, que confirmou; achado VF-02).
- Efeito: com G27 UK e G27 AU confirmados, as quatro rubricas que pontuam em 2025 (E19, S23, G27, G39) têm 24 células
  conferidas (19 confirmadas, 5 corrigidas, 0 sem verificação) e a marca de nota condicional sai das notas de 2025.

Ressalvas que valem para o conjunto (auditoria final, VF-09): a data de entrada em vigor nos Países Baixos e na Noruega
vem de fonte secundária (E19 NL e NO, G27 NO, G39 NO); na Austrália só a seção 300A da compilação de 2019 foi lida; nos EUA
a base é uma proposta de revogação; a aplicabilidade por porte ou segmento de cada empresa não foi conferida.

Inconsistências de cabeçalho registradas e não corrigidas, porque os arquivos são preservados (VF-11): `legal_floors_v0.3`
diz "E19 US rebaixada" (a célula está confirmada) e "Código 2018 não recebido" (foi lido); `rubrics_v0.7` e `pilot_v0.13`
citam "pisos legais v0.3" em comentário, mas o arquivo lido é o v0.4; a lacuna do G27 UK no v0.4 diz "data da consolidação
não identificada", e o PDF mostra 2026-09-22.
