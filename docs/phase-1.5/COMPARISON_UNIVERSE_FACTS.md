# Universo de comparação da Smart Fit — fatos verificados (Fase 1.5)

Levantamento do agente `research`. Data de acesso de todas as fontes: **2026-11-16**.
Este documento reúne fatos com fonte. Não afirma comparabilidade nem recomenda inclusão ou
exclusão; o julgamento é do Architect.

## Convenções e limites do método

- Método: leitura de páginas com WebFetch/WebSearch. Nenhum arquivo foi baixado para disco
  de propósito (a ferramenta WebFetch salvou internamente cópias de dois PDFs em seu cache,
  ver "Não verificado" nº 20).
- Rótulos de fonte: **[P]** primária (RI da empresa, filing em regulador, comunicado oficial),
  **[S]** secundária (imprensa, agregadores, espelhos de comunicados). Fato apoiado só em [S]
  deve ser tratado como pendente de confirmação.
- "não verificado" = não localizado ou não legível na fonte consultada. Nada foi preenchido
  de memória.
- Moeda e padrão contábil: quando a fonte só mostra um sinal indireto (ex.: "before IFRS 16"),
  isso está dito.
- Métricas de datas diferentes não são comparáveis entre fichas sem ajuste; cada número
  traz a data-base.

---

## 1. Smart Fit (B3: SMFT3) — empresa-alvo

| Item | Fato | Fonte / data-base |
|---|---|---|
| Bolsa / ticker | B3, SMFT3 | [P] https://investor.smartfit.com.br/ (acesso 2026-11-16); registry `smartfit-ri` |
| País-sede | Brasil (razão social "Smartfit Escola de Ginástica e Dança S.A.") | [S] brapi.dev/quote/SMFT3; sede não verificada em [P] |
| Moeda / padrão contábil | não verificado (página de RI lista "Demonstrações Financeiras (ITR & DFP)" sem citar padrão) | [P] investor.smartfit.com.br |
| Fim do exercício | não verificado diretamente; trimestres divulgados "3T26" com resultado em 2026-11-05 sugerem ano-calendário (inferência) | [S] mercadoeconsumo.com.br/05/11/2026 |
| Modelo | Rede de academias; a empresa divulga guidance de "cerca de 80% de unidades próprias" nas aberturas de 2026 (330–350 aberturas líquidas). Receita em linhas "academias próprias", "franquias" e "Outras" (inclui TotalPass) | [S] euqueroinvestir.com (3T26); [S] bpmoney.com.br |
| Posicionamento baixo custo vs. premium | não verificado em [P] | — |
| Proporção própria/franqueada do parque | não verificado (não localizada contagem de franquias) | [S] |
| Geografia | 17 países em set/2026 | [S] euqueroinvestir.com/acoes/smart-fit-surpreende-no-3t26 (acesso 2026-11-16). Em 3T25: 16 países [S] |
| Escala | 3T26: 2.259 academias (+21% a/a; 30 unidades Evolve incluídas). 3T25: 1.867 academias e 5.228 mil alunos (base-data 30/09/2025). Alunos 3T26: não verificado; 2T26: 5,6 milhões [S] | [S] idem; [S] brasil247 / quartr (3T25) |
| Consolidação / segmentos | não verificado (DFP/ITR não lidos) | — |
| Estrutura de capital | não verificado qualitativamente em [P]; CEO comentou juros elevados [S] | — |
| ESG | Relatório de Sustentabilidade 2023 (metodologia GRI); Relatório 2024 descrito como "o primeiro ... assegurado por auditoria externa", com GRI e SASB; primeiro inventário de GEE (GHG Protocol) cobrindo só operação no Brasil, sem ano nem link na página. IFRS S1/S2 e TCFD: não mencionados na página | [P] https://investor.smartfit.com.br/o-grupo/sustentabilidade/ |
| Dados | CVM (ITR/DFP/FRE/IPE) e RI. Registry: `smartfit-ri`, `cvm-dfp`, `cvm-itr`, `cvm-fre`, `cvm-ipe`, `cvm-cadastro-cias-abertas` | `uv run seib-registry list --text cvm` |

---

## 2. Basic-Fit N.V. (Euronext Amsterdam: BFIT)

| Item | Fato | Fonte / data-base |
|---|---|---|
| Bolsa / ticker | Euronext Amsterdam; ticker "BFIT" | [S] quartr.com ("BFIT"); bolsa/ticker não confirmados em página [P] |
| País-sede, moeda, padrão contábil, fim do exercício | não verificado (annual report 2025 excedeu o limite de tamanho do fetch) | — |
| Modelo | Baixo custo vs. premium: não verificado em [P]. Franquia: o negócio de franquia começou com a aquisição da Clever Fit em novembro/2025; primeiro clube Basic-Fit franqueado previsto antes do fim de 2026, provavelmente França | [S] Basic-Fit Q1 2026 (via pesquisa); [S] bolero.be |
| Geografia | França, Países Baixos, Bélgica, Espanha, Luxemburgo, Alemanha | [P] https://corporate.basic-fit.com/investors |
| Escala | 3T26 (trading update de 2026-10-21): 2.246 clubes na rede (+36%), 6,25 mi de associações (+32%); marca Basic-Fit própria: 1.711 clubes, 5,19 mi | [S] quartr.com (resumo); [P] não lido |
| Consolidação | não verificado (tratamento contábil de franquias Clever Fit) | — |
| Estrutura de capital | não verificado | — |
| ESG | Declaração de sustentabilidade dentro do Annual Report 2025, "in accordance with the European Sustainability Reporting Standards"; compromisso com SBTi sem metas validadas; DMA 2024 publicada, nova DMA em andamento. GRI e asseguração: não mencionados na página | [P] https://corporate.basic-fit.com/sustainability |
| Dados | corporate.basic-fit.com/investors (annual report, trading updates); AFM/Euronext não consultados. Registry: `basic-fit-investors` (cataloged, P2) | registry |

---

## 3. Planet Fitness, Inc. (NYSE: PLNT)

| Item | Fato | Fonte / data-base |
|---|---|---|
| Bolsa / ticker | NYSE, PLNT | [P] SEC (CIK 1637207, 10-K FY2025); bolsa não lida na cover |
| País-sede / moeda | EUA (sede não lida); moeda USD (valores em "$") | [P] 10-K / comunicado |
| Padrão contábil | US GAAP não verificado no texto lido (notas truncadas) | [P] 10-K |
| Fim do exercício | 31 de dezembro ("fiscal year ended December 31, 2025") | [P] https://www.sec.gov/Archives/edgar/data/1637207/000163720726000011/plnt-20251231.htm |
| Modelo | Franquia predominante: "Planet Fitness franchises are independently owned and operated businesses". 31/12/2025: 2.896 clubes, 2.604 franquiados e 292 próprios. 30/09/2026: 2.962 clubes; "aproximadamente 90%" pertencem a donos independentes; 33 aberturas no trimestre (25 franquiadas, 8 próprias). Revisão estratégica de refranquia dos ~280 clubes próprios domésticos anunciada | [P] 10-K; [P/espelho] comunicado 3T26 (finviz.com/news/416588) |
| Outras linhas | Segmento Equipment (receita 2025 US$ 310,1 mi) e Corporate-Owned Club (US$ 546,1 mi), segundo comunicado 4T25 | [S] pesquisa sobre comunicado 4T25 |
| Geografia | 50 estados dos EUA, DC, Porto Rico, Canadá, Panamá, México, Austrália, Espanha; aquisição Be-Fit (Portugal) no 4T26 (25 clubes) | [P] 10-K; [P/espelho] comunicado 3T26 |
| Membros | ~20,8 milhões (31/12/2025); ~21,5 milhões (30/09/2026) | [P] 10-K; [P/espelho] comunicado 3T26 |
| Consolidação / segmentos | Segmentos Franchise, Corporate-Owned Club, Equipment (inferido de tags XBRL). Conclusão sobre consolidação de franquias (VIE): não verificado | [P] 10-K (leitura parcial: 100.000 de 333.101 caracteres) |
| Estrutura de capital | Tags XBRL indicam "Fixed Rate Senior Secured Notes" (Class A-2), variable funding notes e "SecuritizedSeniorNotesMember"; termos não lidos. Recompra de ações de até US$ 500 mi aprovada (3T26) [S] | [P] 10-K (tags); [S] |
| ESG | "2025 ESG Report" a ser publicado na primavera de 2026, segundo o 10-K; proxy afirma preparo com SASB (Leisure Facilities) e referência GRI e asseguração limitada de terceiros sobre GEE escopos 1 e 2. Publicação final e conteúdo: não verificados | [P] 10-K; [S] pesquisa sobre DEF 14A (sec.gov/Archives/edgar/data/1637207/000163720726000019/plnt-20260325.htm) |
| Dados | SEC EDGAR. Registry: `sec-edgar-apis`, `edgartools` (cataloged/under_evaluation) | registry |

---

## 4. The Gym Group plc (LSE: GYM)

| Item | Fato | Fonte / data-base |
|---|---|---|
| Bolsa / ticker | LSE; "GYM" (Investegate "the-gym-group--gym") | [S] investegate.co.uk; [P] não confirmado em página da LSE |
| País-sede / moeda | Reino Unido; moeda GBP (valores em £) | [P] https://www.tggplc.com/news-and-media/press-releases/interim-results-for-the-six-month-period-ended-30th-june-2026/ |
| Padrão contábil | não verificado na página lida (IFRS não citado) | [P] idem |
| Fim do exercício | Provavelmente 31 de dezembro (comparativos "Dec 2025", resultado FY25 em 2026-03-11) — inferência | [P] idem; [S] investegate (FY25) |
| Modelo | "pioneer of the low cost gym model"; "c.260 high quality sites across the UK"; nenhuma menção a franquia ou JV na página lida | [P] idem |
| Escala | 30/06/2026: 264 sites (RNS tem erro tipográfico "2646", ajustado por fonte secundária); média de membros ~1 milhão (+5%) | [P] idem; [S] pulse2.com |
| Geografia | Reino Unido | [P] idem |
| Estrutura de capital | Non-Property Net Debt £58,0 mi (30/06/2026); facilidades bancárias £117 mi (jun/2026); recompra £3,8 mi de £10 mi propostos (H1 2026); medida "Normalised Rent" nas métricas. Passivo de arrendamento: não divulgado na página lida | [P] idem |
| Consolidação / segmentos | não verificado | — |
| ESG | Relatório de Sustentabilidade 2025 publicado em 2026-03-13; alinhado a GRI (Core) e SASB; metas net zero validadas pelo SBTi em 2023; TCFD "iterative". Escopos de GEE e asseguração: não verificados | [S] pesquisa (sustainabilityreports.com/gym-group/2025/sustainability-report; tggplc.com/media/mfcm5u41/tgg_sustainability-report-2025_web-ready.pdf) |
| Dados | tggplc.com (RNS), Companies House, Investegate. Registry: `companies-house-api` (cataloged, P3); sem entrada para o RI do TGG nem para a LSE/RNS | registry |

---

## 5. SATS ASA (Oslo Børs: SATS)

| Item | Fato | Fonte / data-base |
|---|---|---|
| Bolsa / ticker | Oslo Børs, SATS; "SATS ASA complies with the Oslo Børs Code of Practice for IR of 1 March 2021" | [P] https://satsgroup.com |
| País-sede | não verificado em [P] | — |
| Moeda | NOK ("NOK 1 324 million" no 3T26) | [S] inderes.se (espelho do release 2026-10-27) |
| Padrão contábil | Indício de IFRS: medidas "before IFRS 16"; padrão integral não citado no release | [S] inderes.se |
| Fim do exercício | não verificado (relatório anual 2025 publicado em 2026-03-27 [S] euronext) | — |
| Modelo | não verificado (baixo custo vs. premium; própria vs. franquia) | — |
| Geografia | Release não lista países. Comentários de 3T25 citam Noruega e Suécia [S]; Dinamarca aparece em site de clube sats.dk [P]; países completos: não verificado (página "Where We Operate" não lida) | [S]; [P] https://sats.dk/ |
| Escala | 3T26: 268 clubes (274 antes); membros: queda de 0,5% sem número absoluto. Relatório 3T26 em PDF não legível pela ferramenta | [S] inderes.se; [P] https://storage.mfn.se/355c2041-386d-46a0-a9b3-97d7629599e8/sats-asa-q3-2026-report.pdf (não lido) |
| Consolidação / segmentos | não verificado | — |
| Estrutura de capital | Meta de alavancagem ampliada para 1,0x–2,0x dívida líquida/EBITDA antes de IFRS 16; NOK 193 mi devolvidos a acionistas no 3T26 | [S] inderes.se |
| ESG | Relatórios de sustentabilidade 2018–2021 isolados; 2022–2024 incluídos no relatório anual. Relatório anual 2025 com sumário ESRS (E1, S1, S4, G1, taxonomia UE) | [P] https://satsgroup.com/sustainability-at-sats-2/sustainability/; [S] resumo de sustainabilityreports.com (sumário do PDF em storage.mfn.se). Asseguração: não verificado |
| Dados | Oslo Børs/Newsweb, MFN, satsgroup.com. Registry: nenhuma entrada | `uv run seib-registry list --text sats` (0) |

---

## 6. Viva Leisure Limited (ASX: VVA)

| Item | Fato | Fonte / data-base |
|---|---|---|
| Bolsa / ticker | ASX, VVA | [S] marketindex.com.au; [S] investsmart; [P] não confirmado em página ASX |
| País-sede / moeda | Austrália; valores em dólares australianos (símbolo "$") — moeda não confirmada em [P] | [S] |
| Padrão contábil | não verificado | — |
| Fim do exercício | 30 de junho (relatório anual 2025 cobre "Jul 1, 2024 – Jun 30, 2025"); FY26 divulgado em 2026-08-19 | [S] sustainabilityreports.com; [S] smallcaps.com.au |
| Modelo | Clubes corporativos e franqueados; FY25 receita Health Clubs $187,5 mi e Franchise $7,9 mi. Baixo custo vs. premium: não verificado | [S] pesquisa sobre ASX 2025-08-14 (announcements.asx.com.au/asxpdf/20250814/pdf/06mvxggjw5r40d.pdf) |
| Escala | FY26 (30/06/2026): 534 locais, 694.243 membros de rede, sendo 275.688 corporativos e 418.555 franqueados | [S] pesquisa sobre ASX FY26 (smallcaps.com.au; ausleisure.com.au); [P] ASX PDFs não lidos (HTTP 403) |
| Receita FY26 | $237,1 mi (+12,2%) | [S] idem |
| Geografia | não verificado | — |
| Consolidação / segmentos | não verificado (franqueados não consolidados? não confirmado) | — |
| Estrutura de capital | não verificado (primeiro dividendo de 3,0 c/ação declarado) | [S] |
| ESG | Relatório anual 2025 existe; presença de divulgação climática (AASB S2) e de relatório de sustentabilidade próprio: não verificado | — |
| Dados | ASX Announcements; RI da empresa. Registry: nenhuma entrada | `uv run seib-registry list --text asx` (0) |

---

## 7. Life Time Group Holdings, Inc. (NYSE: LTH)

| Item | Fato | Fonte / data-base |
|---|---|---|
| Bolsa / ticker | NYSE, LTH | [S] press releases; [P] 10-K (CIK 1869198) não lido na cover |
| País-sede / moeda | EUA; USD | [S] |
| Padrão contábil | não verificado (US GAAP presumível, sem leitura) | — |
| Fim do exercício | 31 de dezembro | [P] https://www.sec.gov/Archives/edgar/data/1869198/000186919826000010/lth-20251231.htm (via resumo de busca) |
| Modelo | Centros próprios e alugados: 189 centros em 31/12/2025, 55 próprios (incl. ground leases) e 134 alugados, em 31 estados dos EUA e uma província canadense (Ontário, 3 centros próprios). Posicionamento premium: não verificado em [P]. Franquia: não verificado | [P] 10-K FY2025 (via resumo) |
| Escala | 30/09/2026: 196 centros (185 um ano antes); membros: 1,6 milhão atendidos em 2025 (relatório ESG) | [S] finviz (comunicado 3T26); [S] pesquisa sobre ESG report |
| Consolidação / segmentos | não verificado | — |
| Estrutura de capital | Prazos de arrendamento de centros alugados "from March 2027 through December 2054" (10-K); demais fatos: não verificado | [P] 10-K (via resumo) |
| ESG | Relatórios ESG 2022–2025 em lifetime.life/esg; seção GEE no relatório 2025; SASB/GRI/asseguração: não verificados | [S] https://www.lifetime.life/content/dam/lifetime/pdf/esg/2025-esg-report.pdf (não lido) |
| Dados | SEC EDGAR. Registry: `sec-edgar-apis` (genérico; sem entrada específica) | registry |

---

## 8. Brasil — outras operadoras de academias e candidatas na B3

### 8.1 Outra operadora de academias listada na B3
- Nenhuma outra operadora de academias listada foi **identificada** nas fontes consultadas. A
  ausência não está comprovada: a busca B3/CVM por setor não foi feita (a lista oficial da
  B3 não foi consultada).
- **Selfit (Self It Academias Holding):** pedido de IPO protocolado na CVM em 2021
  (registro RJ/2021-06871 segundo Status Invest); resultado do pedido não verificado.
  [S] https://statusinvest.com.br/ipo/acoes/self-it-academias-holding
- **Bodytech:** busca não retornou menção a ticker ou deslistagem. Status: não verificado.

### 8.2 Candidatas por modelo de negócio (apenas nome, ticker, segmento, motivo)

Todos os tickers abaixo vieram de fonte secundária ou não foram verificados. A B3 e o RI de cada
empresa não foram consultados. Nenhuma comparabilidade é afirmada.

| Empresa | Ticker | Segmento (como citado) | Motivo da candidatura | Verificação |
|---|---|---|---|---|
| Cogna | COGN3 | Educação | Serviços educacionais, receita recorrente de mensalidades, múltiplas unidades | [S] investidor10 / capitalaberto; ticker não verificado em B3/RI |
| YDUQ (Yduqs) | YDUQ3 | Educação | Idem | [S] geral; não verificado em B3/RI |
| Hapvida | HAPV3 | Saúde | Planos de saúde por mensalidade e rede própria de unidades | [S] acionista.com.br; não verificado em B3/RI |
| Rede D'Or | RDOR3 | Saúde | Rede multiunidade de serviços de saúde | [S] acionista.com.br; não verificado em B3/RI |
| Vivara | VIVA3 | Consumo discricionário (varejo) | Rede multiunidade com franquias (modelo de franquia não verificado) | [S] investimentos.com.br; não verificado em B3/RI |
| Ser Educacional, Ânima, Odontoprev, Zamp, Fleury, Dasa, Raia Drogasil e outras | — | — | Nomes citados na delegação ou pesquisa por tipologia, sem fonte | **não verificado** (nem nome, nem ticker, nem segmento confirmados) |

---

## 9. Tabela-resumo lado a lado

Legenda: nv = não verificado.

| Item | Smart Fit | Basic-Fit | Planet Fitness | The Gym Group | SATS | Viva Leisure | Life Time |
|---|---|---|---|---|---|---|---|
| Bolsa | B3 | Euronext Amsterdam | NYSE | LSE | Oslo Børs | ASX | NYSE |
| Moeda | nv | nv | USD | GBP | NOK | AUD (nv em [P]) | USD |
| Padrão contábil | nv | nv | nv (US GAAP não lido) | nv | indício IFRS | nv | nv |
| Fim do exercício | nv (ano-calendário inferido) | nv | 31/dez | 31/dez (inferido) | nv | 30/jun | 31/dez |
| Unidades (data-base) | 2.259 (set/26) [S] | 2.246 (set/26) [S] | 2.962 (30/09/26) | 264 (30/06/26) | 268 (set/26) [S] | 534 (30/06/26) [S] | 196 (30/09/26) [S] |
| Membros (data-base) | nv; 5,6 mi (2T26) [S] | 6,25 mi (set/26) [S] | ~21,5 mi (30/09/26) | ~1 mi médio (H1 26) | nv | 694.243 (30/06/26) [S] | nv; 1,6 mi (2025) [S] |
| Franquia | existe (royalties em "Outras") | iniciando (Clever Fit desde nov/25) | ~90% das unidades | nenhuma citada | nv | 418.555 de 694.243 membros em franquias | nv |
| Países | 17 [S] | 6 | 8 + Portugal (4T26) | 1 (Reino Unido) | nv | nv | 2 (EUA, Canadá) |
| Relatório de sustentab. | sim (GRI/SASB; 2024 assegurado) | sim (ESRS, no AR 2025) | sim (SASB/GRI; asseguração GEE 1-2 anunciada) | sim (GRI/SASB; SBTi) | sim (ESRS no AR 2025 [S]) | nv | sim (relatório ESG 2025) |
| Registry | `smartfit-ri`, `cvm-*` | `basic-fit-investors` | `sec-edgar-apis` | `companies-house-api` (parcial) | nenhuma | nenhuma | `sec-edgar-apis` (genérica) |

---

## 10. Diferenças que afetam a comparabilidade (apenas fatos)

1. **Franquia:** Planet Fitness opera ~90% dos clubes via franqueados (30/09/2026); Viva
   Leisure tem 418.555 de 694.243 membros em franquias (30/06/2026); Smart Fit tem ~80% de
   unidades próprias nas aberturas de 2026 (guidance) e receita de royalties em "Outras";
   Basic-Fit iniciou franquias em 2025–2026; The Gym Group não cita franquias na página lida.
2. **Linhas de receita:** Planet Fitness tem segmento Equipment (venda de equipamentos); Smart
   Fit tem TotalPass em "Outras"; Viva tem receita de franquia separada de Health Clubs.
3. **Geografia:** Smart Fit 17 países (Brasil, México e outros); Basic-Fit 6 países europeus;
   The Gym Group só Reino Unido; Planet Fitness EUA predominante com 8 jurisdições + Portugal;
   Life Time EUA e Canadá; SATS e Viva nv.
4. **Consolidação:** conclusão sobre consolidação de franquiados não verificada em nenhuma
   ficha (Planet Fitness: possível VIE nas notas, não lido; Basic-Fit/Clever Fit nv).
5. **Padrão contábil:** US GAAP presumível (não confirmado) para PLNT e LTH; indício de IFRS
   para SATS; nv nas demais. IFRS 16 influencia medidas "before IFRS 16" (SATS, TGG
   "Normalised Rent").
6. **Moeda de apresentação:** BRL (Smart Fit, inferida pela imprensa), EUR (nv), USD, GBP, NOK,
   AUD. A moeda de Smart Fit e Basic-Fit não foi confirmada em [P].
7. **Calendário fiscal:** Viva fecha em 30 de junho; PLNT e LTH em 31 de dezembro; TGG
   provável 31 de dezembro; demais nv. As datas-base dos números desta ficha diferem.
8. **Regime de divulgação ESG:** Basic-Fit reporta em ESRS; SATS com sumário ESRS [S];
   Smart Fit, TGG, Planet Fitness em GRI/SASB; asseguração externa: Smart Fit 2024 (relatório
   completo), Planet Fitness (limitada, GEE 1–2, anunciada), demais nv.
9. **Estrutura de capital:** Planet Fitness com notas securitizadas (tags XBRL); Life Time com
   centros próprios (55) e alugados (134); TGG com facilidade bancária e Non-Property Net
   Debt; SATS com meta de alavancagem antes de IFRS 16.
10. **Escala:** número de unidades varia de 196 (Life Time) a 2.962 (Planet Fitness); membros de
    ~1 mi a ~21,5 mi (datas-base distintas, contagens com definições possivelmente distintas).

---

## 11. Não verificado

1. Padrão contábil e moeda de apresentação de Smart Fit, Basic-Fit, TGG, SATS, Viva, Life Time.
2. Fim do exercício de Smart Fit, Basic-Fit, SATS (e confirmação formal de TGG).
3. Posicionamento baixo custo/premium em fonte primária para todas as empresas.
4. Proporção própria/franqueada de Smart Fit e número de franquias.
5. Número de membros 3T26 da Smart Fit e de SATS.
6. Países de SATS e de Viva; clubes por país de SATS.
7. Tratamento contábil de franquiados (consolidação/VIE) de todas as empresas.
8. Segmentos reportados de Smart Fit, Basic-Fit, TGG, SATS, Viva, Life Time.
9. Notas de securitização de Planet Fitness (10-K lido apenas até 100.000 de 333.101 caracteres).
10. Annual Report 2025 de Basic-Fit (limite de tamanho do fetch) e relatório 3T26 de SATS (PDF ilegível).
11. ASX PDFs de Viva (HTTP 403); anúncios ASX FY25/FY26 lidos só via resumo de busca.
12. Indicadores ESG: GEE, escopos, asseguração, de SATS, TGG, Basic-Fit, Viva, Life Time; relatório ESG
    final 2025 de Planet Fitness; ano e link do inventário de GEE da Smart Fit.
13. Divulgação climática da Viva (AASB S2) e de Life Time (SASB/GRI).
14. Confirmação de bolsa/ticker em página primária da bolsa para Basic-Fit, TGG, SATS, Viva, Life Time.
15. Existência/status da Selfit e da Bodytech em B3/CVM; ausência de outras operadoras de academias
    listadas (não comprovada).
16. Tickers, segmentos e modelos das candidatas B3 em B3/RI.
17. Dados de 3T26 de Basic-Fit, SATS, Life Time e Smart Fit vêm de fontes secundárias (imprensa,
    agregadores, espelhos de comunicados).
18. Termos de uso e permissões de armazenamento/redistribuição das fontes novas.
19. Datas de publicação do relatório ESG 2025 de Life Time e Planet Fitness.
20. Cópias internas: WebFetch salvou cópias em cache de dois PDFs (SATS 3T26 e outro) no diretório de
    resultados de ferramenta do Claude Code (pasta local de resultados de ferramenta),
    fora do repositório; não foram solicitadas e não foram usadas. O Architect decide se isso é
    compatível com a regra "somente leitura é literal".

---

## 12. Fontes de dados ainda não catalogadas no registry

Consulta feita com `uv run seib-registry list --text <termo>` em 2026-11-16. Existentes: `sec-edgar-apis`,
`edgartools`, `companies-house-api`, `basic-fit-investors`, `smartfit-ri`, `cvm-*`, `b3-*`.

| Fonte | Necessária para | Situação no registry |
|---|---|---|
| Euronext Amsterdam / AFM (registro de divulgações) | Basic-Fit (ESEF/relatório anual) | nenhuma entrada (`afm` retorna 0; `basic-fit-investors` cobre só o RI) |
| Oslo Børs Newsweb / MFN | SATS (relatórios trimestrais, ESEF) | nenhuma |
| satsgroup.com (RI e sustentabilidade) | SATS | nenhuma |
| ASX Announcements | Viva Leisure | nenhuma |
| RI da Viva Leisure | Viva | nenhuma |
| RNS / LSE (Investegate) e tggplc.com | The Gym Group | nenhuma (só `companies-house-api`) |
| RI da Planet Fitness (investor relations, relatório ESG) | Planet Fitness | nenhuma (só `sec-edgar-apis`) |
| RI e relatório ESG da Life Time | Life Time | nenhuma (só `sec-edgar-apis`) |
| Sites agregadores (Quartr, Inderes, sustainabilityreports.com, tracenable) | cruzamento de dados | nenhuma; fontes terciárias, fora do escopo primário |
| B3 (lista de empresas por setor) e CVM Cadastro | Verificar operadoras de academias listadas e tickers de candidatas | `b3-*` e `cvm-cadastro-cias-abertas` existem; lista setorial da B3 não está catalogada |
| ASX / Oslo / Euronext como bases de preço (se aplicável) | cotações de pares | nenhuma |

---

## Handoff

## Task
Levantar fatos verificados e com fonte para uma proposta de universo de comparação da Smart Fit
(Fase 1.5), sem julgar comparabilidade, sem alterar arquivos existentes e sem baixar arquivos.

## Context
Fase 1.5 (consolidação), não Fase 2. Registry com entradas parciais (`smartfit-ri`, `cvm-*`,
`sec-edgar-apis`, `companies-house-api`, `basic-fit-investors`). Data de acesso 2026-11-16.

## Findings
Verificado em fonte primária: Planet Fitness (10-K FY2025: 2.896 clubes, 2.604 franquiados, 292
próprios, ~20,8 mi de membros, 31/12/2025; comunicado 3T26 espelhado: 2.962 clubes, ~21,5 mi);
Smart Fit (página de sustentabilidade com GRI/SASB e asseguração do relatório 2024); Basic-Fit
(página de sustentabilidade, ESRS; países); TGG (resultado semestral 2026: 264 sites, £58,0 mi
de dívida líquida não-propriedade); SATS (índice de relatórios). Hipótese/secundário: contagens
3T26 de Smart Fit, Basic-Fit, SATS, Viva e Life Time; padrão contábil e moeda em sua maioria
não verificados; nenhuma outra operadora de academias listada na B3 foi identificada, mas a
ausência não está comprovada. Inspecionado: CLAUDE.md, protocolo, registry (`list --text`),
RI da Smart Fit, páginas de RI e ESG das empresas, SEC 10-K PLNT, buscas web.

## Changes
Criado `docs/phase-1.5/COMPARISON_UNIVERSE_FACTS.md`. Nenhuma outra alteração.

## Files Modified
- `C:\dev\ESG CFA\docs\phase-1.5\COMPARISON_UNIVERSE_FACTS.md` (novo; diretório `docs/phase-1.5/` criado).

## Tests
`uv run seib-registry list --text <termo>` executado (sec, edgar, companies-house, euronext,
afm, oslo, newsweb, asx, cvm, b3, smart fit, basic, planet, gym, sats, viva, life time) e
`uv run seib-registry show smartfit-ri` / `basic-fit-investors`: resultados registrados na
seção 12. `uv run seib-registry validate` **não executado**: nenhum arquivo do registry foi
alterado.

## Risks
Muitos números do 3T26 dependem de fontes secundárias; ferramentas não leram PDFs longos
(Basic-Fit AR 2025, SATS 3T26) nem notas do 10-K. A ferramenta WebFetch salvou internamente
cópias de PDFs em cache fora do repositório (item 20 de "Não verificado"). Sem escalonamento.

## Open Questions
1. O Architect aceita fontes [S] para as contagens 3T26 ou exige complementação em [P]?
2. Autoriza leitura de PDFs completos (Basic-Fit AR 2025, SATS AR 2025, ASX Viva) para fechar padrão
   contábil, moeda, consolidação e segmentos?
3. Autoriza consulta à lista setorial da B3/CVM para confirmar candidatas e a ausência de outra operadora?
4. As cópias em cache da ferramenta (item 20) são aceitáveis frente à regra "somente leitura é literal"?

## Recommended Next Agent
`architect` (julgamento de comparabilidade e decisão sobre fontes); depois `research` para
catalogar as fontes da seção 12 e `document-intelligence` para extração dos PDFs, se autorizados.
