# 02 — Fontes alternativas por indicador (Ciclo 2.1)

Autor: `research`, 2026-11-17, delegação do `architect`. Estado: **preliminar, não auditado**.
Registry: [`registry/sources/cycle21_alternative_sources.yaml`](../../registry/sources/cycle21_alternative_sources.yaml)
(`uv run seib-registry validate`: OK).

Método: WebFetch/WebSearch e `curl` simples, sem login, sem contornar controle de acesso, sem User-Agent
pessoal. A ferramenta de leitura devolve resumos de páginas e não executa aplicações JavaScript; onde isso
impediu a leitura, está dito. Nenhum valor ou licença foi preenchido por suposição.

Classes do usuário: 4 = fonte pública externa; 5 = base comercial/especializada disponível no projeto;
8 = sem fonte.

## 1. Resultado em uma frase

Nesta rodada **nenhuma fonte pública nova entregou valor de empresa** que ainda não estivesse em staging.
O único dado público por empresa que o teste confirmou já está coletado (gender pay gap de The Gym Group,
gov.uk). O ganho real foi: (a) fechar evidências negativas verificadas, (b) catalogar fatores de emissão
abertos para proxies, (c) listar as consultas manuais que dependem do usuário. Por isso **não criei**
`observations.c8x.jsonl` nem `documents.c8x.jsonl`: não há dado novo a registrar.

## 2. Bases do projeto (classe 5)

| Local | Conteúdo verificado | Campos ESG estruturados |
|---|---|---|
| `data/restricted/factset/inbox/` (2 pastas) | PDFs de documentos: SMFT3-BR (relatórios, políticas, código de ética, sustentabilidade 2024/2025) e SATS (comunicados, prospecto, participações relevantes 2019-2025) | **Nenhum.** São documentos, não exportações de dados. |
| `data/restricted/user-provided/inbox/` | Planet Fitness (relatórios ESG 2022-2025, TCFD, revisão KPMG FY25), Smart Fit (sustentabilidade 2022-2024), ~110 itens da FactSet sobre Smart Fit (RF, ITR, apresentações, teleconferências, notícias), 3 PDFs metodológicos | **Nenhum** campo estruturado. |
| `data/inbox/2026-11-17_ciclo2/` | Brochuras Sustainalytics (ESG Risk Ratings, Country Risk), IETA/PwC, relatório ESG Planet Fitness (cópia de agregador), análise ESG SMFT3 | **Nenhum.** Brochuras metodológicas, sem score por empresa. |
| Pasta local `Concorrentes` | 382 PDFs e 111 HTML por empresa | Documentos; já tratados nos lotes c3 a c7. |

Conclusão: **não há planilha/exportação FactSet com campos ESG** (nem Truvalue, nem MSCI/Sustainalytics por
empresa) no projeto. O ganho de classe 5 só virá de nova exportação feita pelo usuário (ver seção 5).

## 3. Tabela indicador × empresa × fonte

Legenda de estado: **DADO** = valor encontrado; **JÁ NO STAGING**; **NÃO COBRE** (verificado);
**NÃO TESTADO/NÃO ACESSÍVEL** (motivo); **MANUAL** = exige consulta do usuário.
Todas as consultas em 2026-11-17.

### 3.1 Gender pay gap (S06)

| Empresa | Fonte testada | URL | O que contém | Ano/perímetro | Termos | Classe |
|---|---|---|---|---|---|---|
| The Gym Group | gov.uk Gender Pay Gap Service | https://gender-pay-gap.service.gov.uk/viewing/download | CSV por ano de reporte, campos de diferença média/mediana horária e bônus. **DADO, JÁ NO STAGING** (S06 2022-2025). Baixei o CSV 2026-27 (222.658 bytes, parcial): não contém The Gym Group nem outro operador de academias do universo. | Entidade legal britânica (Gym Group Ltd), não o grupo | OGL v3.0 (página) | 4 |
| Viva Leisure | WGEA Employer Data Explorer | https://www.wgea.gov.au/Data-Explorer/Employer | Existe GPG por empregador 2024-25 (100+ empregados). Aplicação dinâmica; a busca por Viva Leisure **não pôde ser executada**. **MANUAL** | Empregador/ABN | Licença não localizada | 4 |
| Smart Fit | Relatório de Transparência Salarial (Lei 14.611/2023) | https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/acoes-e-programas/programas-projetos-acoes-obras-e-atividades/estatisticas-trabalho/relatorio-igualdade | O MTE só publica painel **agregado** (Power BI, sem empresa). A obrigação recai sobre a empresa (IN MTE/GM 6/2024, fonte secundária). Busca pública por relatório da Smartfit não retornou nada. **NÃO COBRE em fonte pública; MANUAL** (relatório por CNPJ) | CNPJ | Site gov.br CC BY-ND 3.0 | 4 → 8 |
| Basic-Fit | Relatório anual 2025 (ESRS S1) / registros NL | https://annualreport.basic-fit.com/2025/mbr/sustainability-statement | Já há S06 2024-2025 no staging. Busca por valor em outra fonte não achou nada novo. **JÁ NO STAGING** | Grupo | n/d | 4 |
| SATS, Planet Fitness | Relatório anual / 10-K | (existentes) | S06 já no staging (SATS 2023-2025; Planet Fitness 2022-2025). **JÁ NO STAGING** | — | — | — |
| Fast Fitness Japan | EDINET (relatório de valores mobiliários) | https://disclosure2dl.edinet-fsa.go.jp/ | S06 2022-2024 já no staging. Banco MHLW (positive-ryouritsu) retornou 403 | — | — | 4 |

### 3.2 Acidentes (TRIR/LTIFR, dias perdidos) (S-HEALTH-SAFETY)

| Empresa | Fonte | URL | Resultado | Classe |
|---|---|---|---|---|
| Planet Fitness (clubes próprios) | OSHA ITA, dados por estabelecimento | https://www.osha.gov/Establishment-Specific-Injury-and-Illness-Data | Existe 300A desde 2016 por estabelecimento. **NÃO VERIFICADO** se os clubes (NAICS 713940) são de reporte obrigatório; página de indústrias cobertas deu 404; CSV **não baixado** (arquivo grande, decisão do architect). Agregadores (FastDOL) contraditórios: **descartados**. **MANUAL/decisão** | 4 |
| Demais seis empresas | Equivalentes nacionais (CAT/SmartLab; RIDDOR UK; Arbeidstilsynet NO; SZW NL) | — | SmartLab já no registry (por empresa? **não verificado**). Os demais **NÃO TESTADOS** por tempo | 8 |

### 3.3 Energia, Escopo 1+2, água, resíduos (E05, E16, E30, E31)

| Empresa | Fonte | Resultado | Classe |
|---|---|---|---|
| Viva Leisure | CER NGER 2024-25 (CSV por corporação) | **NÃO COBRE (verificado):** li as 400 linhas do CSV; sem Viva Leisure/fitness/gym/leisure; só Viva Energy (outra empresa). | 4 |
| Planet Fitness, Life Time, Xponential | EPA GHGRP/FLIGHT | **NÃO TESTADO.** O programa exige instalação com 25.000 t CO2e/ano (conhecimento prévio, não verificado nesta sessão); improvável para academias. | 4/8 |
| Basic-Fit, SATS, TGG | CDP respostas públicas; SBTi | SBTi já no staging (E19). CDP: **NÃO ACESSÍVEL** (404 em cdp.net/en/responses); busca web não achou score. | 4 |
| Todas | Água por academia, resíduos, reciclagem | Nenhuma fonte regulatória pública por empresa localizada em 2026-11-17. Possíveis (IBAMA/CTF no Brasil) **NÃO TESTADAS** | 8 |

### 3.4 Satisfação/NPS e reclamações (S-CUSTOMER)

| Empresa | Fonte | Resultado | Classe |
|---|---|---|---|
| Smart Fit | consumidor.gov.br, indicadores por empresa | Página existe (Índice de Solução, Satisfação 1-5, prazo, % respondidas); **tabelas sem linhas na renderização** (dinâmicas) e Smartfit não aparece no texto. A aba Dados Abertos não é descrita no texto (arquivos, campos, licença **não verificados**, como já anotado no registry). **MANUAL** | 4 |
| Smart Fit | Reclame Aqui | **Não coletado**: termos já registrados como restritivos; exige consulta manual. | 8 |
| Demais | Procon/Which?/Trustpilot | **NÃO TESTADOS** | 8 |

### 3.5 Conselho, turnover, outros

Sem fonte alternativa testada. Conselho (G05, presença) é divulgado no próprio relatório anual: já tratado no
lote .c7. Turnover: nenhum registro público por empresa localizado; RAIS/CAGED é agregado (já no registry).

### 3.6 Ratings de terceiros (X-RATINGS)

| Provedor | O que é público | Verificado |
|---|---|---|
| Sustainalytics | Existem páginas públicas por empresa (URLs para The Gym Group, Planet Fitness, Basic-Fit). Busca web mostrou **26,6 (Medium, 246/468)** para The Gym Group, **apenas em resumo do buscador**. As páginas, lidas por mim, só renderizam texto de produto: **nenhum score** nem data. Rodapé: copyright, Termos de Uso em /third-party-terms-of-use (**não lidos**). | Valor NÃO verificado; não usar como dado. Ação: o usuário lê o score e a data no navegador. |
| MSCI ESG Ratings | Página aponta MSCI ONE com login para clientes. Ferramenta pública não localizada. | Exige licença/login. |
| CDP, S&P CSA, ISS | Sem acesso público comprovado. | Não verificado. |
| Agregadores (KnowESG, DitchCarbon, Sevva, CSRHub, Tracenable) | Valores contraditórios entre si (p. ex. emissões de Planet Fitness: 486,8 milhões kg vs 37.762 t CO2e). | **Descartados** (secundários, sem metodologia). |

## 4. Testado e descartado (não repetir)

| Fonte | Motivo |
|---|---|
| FastDOL e agregadores de OSHA | Terceiros, contraditórios; retornou 402 em uma página. Usar só a fonte OSHA. |
| Painel MTE de transparência salarial (Power BI) | Agregado; sem empresa; Power BI não extraível sem raspagem. |
| Consulta por CNPJ do relatório salarial | URL não encontrada em fonte primária; só citada por fonte secundária. |
| NGER para Viva Leisure | Verificado ausente da tabela 2024-25. |
| gov.uk GPG 2026-27 | TGG ainda não consta (arquivo parcial). 2022-2025 já no staging. |
| Páginas de produto Sustainalytics e MSCI | Sem score por empresa na renderização. |
| Sevva, DitchCarbon, KnowESG, Tracenable, CSRHub | Secundários e inconsistentes. |
| CIBSE TM46 (valor de eletricidade) | Pago; valor de terceiro (385 kWh/m2) sem citação à tabela. |
| MHLW Women's Advancement DB (JP) | 403; não contornado. |
| Páginas EPA/EEA/AIB | Servem só como fatores de emissão (seção 6); não trazem dado de empresa. |
| Smart Fit RI (arquivos mziq de 10+ MB) | Excederam o limite de leitura (10 MB); já são os relatórios de sustentabilidade tratados. |

Não testados por falta de tempo/ferramenta: CVM FRE/Informe de Governança (já em staging), CAT/SmartLab por
empresa, IBAMA/CTF, EEOC, Companies House (accounts), Brønnøysund, Procon, equivalentes de MX/CO/CL/PE,
RE100, UN Global Compact (busca não achou participante entre as empresas), ENERGY STAR (a página não diz se há
score 1-100 para academias), EuropeActive/HFA/ukactive/AUSactive (a base já está no registry).

## 5. Ações do usuário (login, exportação ou consulta manual)

1. **FactSet (exportação manual, por mecanismo autorizado).** Pedir, para as 10 empresas e 2021-2025:
   emissões Escopo 1, 2 (location e market) e 3; consumo total de energia e % renovável; água retirada;
   resíduos totais e reciclados; nº de empregados e rotatividade; % de mulheres (total, gestão, conselho);
   taxa de acidentes (TRIR/LTIFR) e fatalidades; gender pay gap; nº de conselheiros e % independentes;
   e o **ESG Score/Controversy** do provedor ESG que a Workstation oferecer. Não presumi que esses campos
   existam no entitlement: confirmar no menu da Workstation.
2. **WGEA:** pesquisar Viva Leisure (ou ABN) no Employer Data Explorer e anotar GPG mediano de remuneração
   total e base, 2024-25.
3. **Smart Fit:** relatório de transparência salarial por CNPJ (site da companhia ou Portal Emprega Brasil).
4. **Sustainalytics:** abrir as páginas públicas de The Gym Group, Planet Fitness e Basic-Fit e anotar
   score, categoria e data (conferir os termos antes de armazenar).
5. **OSHA:** decisão do architect sobre baixar o CSV 300A mais recente e filtrar por "Planet Fitness".
6. **consumidor.gov.br:** exportar a aba Por Empresa (Smartfit) e a aba Dados Abertos, com licença.

## 6. Proxies e derivados viáveis (somente proposta; nenhuma nota calculada)

Ids de proxy `PX-…` são propostos aqui; o `esg-specialist` decide se entram na tabela de harmonização.

### PX-E16-LOC — Escopo 2 location-based estimado (energia de rede × fator do país)
- **Indicador original:** E16 (intensidade Scope 1+2 por aluno), bloqueado quando Escopo 2 não é divulgado.
- **Definição operacional:** Escopo 2 location-based estimado de um perímetro.
- **Fórmula:** Σ(eletricidade comprada em MWh do perímetro × fator de emissão da rede do país no ano).
  Se a energia vem agregada por país: um termo por país.
- **Numerador:** MWh de eletricidade por país publicados pela empresa. **Denominador:** nenhum (a
  intensidade usa alunos no fim do período, igual a E16).
- **Fontes dos fatores:** Ember (mais de 200 países, CC BY 4.0, a verificar coluna e anos); DESNZ (Reino
  Unido, OGL v3.0); EPA eGRID (EUA, 2023); MCTI Brasil (já registrado); EEA (Europa).
- **Período:** ano de reporte; usar o fator do mesmo ano ou o último disponível, **rotulado**.
- **Perímetro:** o mesmo da eletricidade publicada. **Limitações:** fator médio da rede, não da fornecedora;
  não substitui Escopo 2 reportado; defasagem de eGRID (2023); eletricidade só entra se medida e não estimada
  pela empresa; sem MWh por país, não se calcula.
- **Relação conceitual:** mesma grandeza que Escopo 2 location-based do GHG Protocol; é **estimativa**
  (`nature: estimated`), nunca misturada ao reportado.
- **Justificativa:** libera E16 para empresas que publicam MWh mas não tCO2e.
- **Comparabilidade:** boa entre empresas que usam o mesmo método de fator; rotular que é derivado.

### PX-E05-ELEC — % renovável da eletricidade
- **Indicador original:** E05 (% renovável sobre energia **total**). Regra R-5: percentual sobre eletricidade vai ao proxy.
- **Definição:** % de eletricidade comprada de fonte renovável.
- **Fórmula:** MWh renováveis ÷ MWh de eletricidade total do perímetro × 100.
- **Fonte:** relatório da empresa; fatores de rede só para conferência (Ember). **Limitações:** ignora
  combustíveis; não equivale a E05. **Comparabilidade:** só entre empresas com o mesmo perímetro de eletricidade.

### PX-E02-BENCH — Intensidade energética por academia frente a benchmark setorial
- **Indicador original:** E02 (kWh por academia).
- **Fórmula:** kWh por academia da empresa ÷ benchmark do setor (CIBSE TM46: térmico fóssil típico 440 kWh/m2
  para fitness and health centre, de documento do governo do Reino Unido; eletricidade **não verificada**).
- **Limitações:** exige área por academia (CTX-FLOOR-AREA existe só para Life Time); benchmark de 2008 e do
  Reino Unido; pago. **Status:** diferido; só usar com a tabela original em mãos.

### PX-S06-BR — Razão salarial mulheres/homens por empresa no Brasil
- **Indicador original:** S06 (gender pay gap) para Smart Fit.
- **Fórmula:** salário contratual mediano feminino ÷ masculino (e remuneração média), como no relatório de
  transparência da empresa. **Fonte:** relatório por CNPJ (a obter, seção 5). **Limitações:** entidade legal
  (CNPJ) e não o grupo; diferença bruta, não ajustada. **Comparabilidade:** não é igual ao gap horário do
  gov.uk (mediana horária); marcar o conceito.

### PX-S35-LOC — Exposição territorial (apoio a E-CLIMATE-PHYS / E-WATER)
- Contagem de unidades em zona de estresse hídrico alto (WRI Aqueduct) a partir de lista de endereços
  (site de localização, OpenStreetMap). **Fonte já registrada** (`wri-aqueduct-40`, `openstreetmap-dados`).
  **Não testei** a lista de unidades por empresa nesta rodada. Limitações: cobertura OSM incompleta; lista de
  unidades da empresa é página web com termos próprios.

## 7. O que não consegui testar

CAT/SmartLab por empresa, IBAMA/CTF, RE100, UNGC (participante), EEOC, Companies House para dados de
pessoal, Brønnøysund/declarações da Åpenhetsloven, equivalentes de MX/CO/CL/PE, estudos setoriais por empresa
(EuropeActive/HFA/ukactive/AUSactive), listas de unidades por empresa, CSV Ember e planilhas DESNZ/AIB (não
abertas), dicionários de dados da OSHA, WGEA (aplicação dinâmica), Sustainalytics (sem score renderizado).
