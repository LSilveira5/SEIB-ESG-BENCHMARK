> **Estado: coleta preliminar, não ingerida em Silver.** Feita pelo agente `document-intelligence` em 2026-11-19,
> por delegação do architect, para o ADR-0011. Todos os valores são extraídos por IA, sem conferência humana, e
> **não entram em nenhuma nota**. Cópia do arquivo de trabalho, preservada aqui para não se perder.

# Coleta documental: estrutura acionária (G10), exercício 2025, seis empresas

Convenções. "p." = página do PDF (índice 1-based do arquivo), salvo indicação. Natureza: **R** = reportado (publicado no documento); **C** = calculado por mim (conta indicada); **NP** = não publicado / não localizado nos documentos fornecidos (busca por palavras-chave; ausente é ausente). Nenhuma extração aqui é verificada; todas entram como `ai_extracted` até conferência humana. Tabelas foram lidas via texto estruturado do PyMuPDF e conferidas por imagem renderizada nos casos TGG p.46, SATS p.30 e Viva p.49.

Indicador: G10 "Concentração acionária" (SEIB_Data_Dictionary_v1.0.csv, linha 91): "Reportar participação do maior acionista, top 3/top 5 e HHI dos direitos de voto e econômicos"; "Separar participação econômica e direitos de voto; identificar controlador e acordos". Sem HHI aqui: as tabelas não permitem (ver problemas de comparabilidade).

---

## 1. Smart Fit (SMARTFIT ESCOLA DE GINÁSTICA E DANÇA S.A., CNPJ 07.594.978/0001-78)

Documentos: DFP 2025 (`241297a0…3da49.pdf`, 138 p., rodapé "PÁGINA n de 136" = p. PDF − 2); FRE 2025 v6 (`dc861d96…4964d.pdf`, 428 p.; rodapé = p. PDF − 4; data de entrega 12/01/2026 conforme a delegação, **não verificada no PDF**); FRE 2025 v18 (`f336d0f3…1f29.pdf`, 386 p.); FRE 2026 v8 (`c165c3a4…a55c.pdf`, 372 p.); dados abertos CVM (zip `d2961f8d…` FRE 2025 e `1ec3835a…` FRE 2026).

**Achado crítico de datação.** As três versões do FRE trazem posições acionárias em datas diferentes:
- v6: posição em 30/12/2025 (6.3 "30/12/2025"; última alteração dos acionistas ≤ 30/12/2025). **É a base correta para 31/12/2025** e bate exatamente com a DFP.
- v18: posição em 14/05/2026, **já após** o fim do acordo (23/02/2026) e o aumento de capital de 04/02/2026 (616.129.844 ações).
- v8 do FRE 2026: posição em 14/08/2026.
- Os dados abertos CVM do zip "2025" (`fre_cia_aberta_posicao_acionaria_2025.csv`) trazem Data_Referencia = 2025-12-31 e Versao = 18, mas com os números da v18 (14/05/2026). Usar esse CSV como "31/12/2025" daria a composição pós-resilição (sem bloco de controle, 616,1 mi de ações). O CSV do zip "2026" traz Data_Referencia = 2026-12-31 (data posterior à data de hoje, anômala), v8. Nenhum dos dois serve para 31/12/2025; usar PDF v6 + DFP.
- No CSV 2025 as linhas dos detentores do Coronfim RV2 estão com Acionista_Controlador = S e Participante_Acordo = S, enquanto o PDF v18 traz "Não/Não". Inconsistência interna da CVM (dado aberto não reconstitui o PDF).

### A. Maior acionista individual (31/12/2025 e 30/12/2025)
| Item | Valor | Doc / p. | Trecho literal | Natureza |
|---|---|---|---|---|
| Nome | Canada Pension Plan Investment Board (CPPIB), residente no exterior, **não** controlador, **não** parte do acordo | FRE v6 p.190 (6.1/2) | "Canada Pension Plan Investment Board \| 08.840.524/0001-00 \| Canadá \| Não \| Não \| 09/05/2025 \| Sim" | R |
| % capital | 12,101% (72.274.207 ON de 597.250.053) | FRE v6 p.190; DFP p.111 (nota 21) | "Canada Pension Plan Investment Board – CPPIB (1) 72.274.207 12,10%" | R |
| % votos | 12,101% (uma classe só, ON; ver E) | derivado de E | n/a | C (= % do capital, pois só há ON e tesouraria 2.788) |
| Data-base | 30/12/2025 (FRE v6) e 31/12/2025 (DFP) | | | R |

Maior acionista pessoa física: Edgard Gomes Corona, 44.869.894 ON = 7,513% (FRE v6 p.192, "EDGARD GOMES CORONA \| 000.846.408-12 \| Brasil \| Sim \| Sim \| 30/12/2025 \| Não \| 44.869.894 \| 7,513"). Segundo maior: GIC (Novastar Investment Pte Ltd + GIC Pte Ltd) 48.695.824 = 8,153% (FRE v6 p.192; composição em p.205: "Novastar Investment Pte Ltd. (40.153.432; 6,72305%) e GIC Pte Ltd. (8.809.943; 1,47508%)"). Nota: se considerado o Grupo Pátria como detentor único, 41.007.845 = 6,866% (C, soma de 39.757.003 + 1.250.842, FRE v6 p.193).

### B. Bloco de controle em 31/12/2025 (antes da resilição de 23/02/2026)
O acordo de acionistas estava vigente em 31/12/2025 (7º aditamento de 30/12/2025).

Composição (FRE v6 p.190-193, colunas "Participa de acordo = Sim / Acionista controlador = Sim"):

| Parte | ON | % capital |
|---|---|---|
| Ana Carolina Corona Goldfarb | 10.084.384 | 1,688 |
| Camila Corona de Godoy Bueno | 10.084.384 | 1,688 |
| Diogo Ferraz de Andrade Corona | 10.085.684 | 1,689 |
| Edgard Gomes Corona | 44.869.894 | 7,513 |
| Maria Clara Lopes Corona (donatária, adesão em 22/12/2025) | 4.000.000 | 0,670 |
| Maria Paula Lopes Corona (donatária) | 4.000.000 | 0,670 |
| Coronfim 95 FIM | 7.238 | 0,001 |
| Coronfim RV2 FIM | 5.631.325 | 0,943 |
| Pátria Private Equity Co-Investimento Smartfit FIP | 39.757.003 | 6,657 |
| Pátria Co-Investimento Smartfit Partners Fund FIP | 1.250.842 | 0,209 |

- **Família Corona: 88.762.909 ações = 14,86%** (R, DFP p.111: "Família Corona 88.762.909 14,86%"; conferido por mim: soma das 8 linhas Corona = 88.762.909, 14,862% de 597.250.053).
- **Fundos Pátria: 41.007.845 = 6,87%** (R, DFP p.111; C idem).
- **Bloco de controle (acordo): 129.770.754 ações = 21,73%** (R, DFP p.111: "Ações dos controladores 129.770.754 21,73%"; C: soma das 10 linhas = 129.770.754, 21,728%).
- Comparativo 31/12/2024 na mesma nota: Família Corona 87.015.094 (14,84%), Pátria 176.621.477 (30,13%), controladores 263.636.571 (44,97%). A queda do bloco em 2025 decorre dos block trades dos Fundos Pátria em 09/05/2025 (98.530.020 ações) e 19/11/2025 (34.901.911 + 1.098.089), DFP p.85 (nota "Alienação de participação acionária").
- **Direitos políticos**: FRE v6 p.205 (6.6): "Edgard Gomes Corona detém usufruto dos direitos políticos (i.e. direito de voto) da totalidade das ações detidas por Diogo Corona, Camila Corona, Ana Carolina Corona, Maria Paula Corona e Maria Clara Corona" (R). Também p.61-62 (1.13, 7º aditamento): doação de 8.000.000 ações "com reserva integral e vitalícia dos direitos políticos ... em favor do Sr. Edgard". Voto efetivo sob Edgard (C): 44.869.894 + 10.084.384 + 10.084.384 + 10.085.684 + 4.000.000 + 4.000.000 = 83.124.346 = 13,92% do capital; **exclui** as cotas Coronfim (frase não as menciona) e é cálculo meu, não publicado.
- **Natureza do controle em 31/12/2025**: controle **compartilhado** (Família Corona e Fundos Pátria), sem maioria. FRE v6 p.139 (fator de risco): "Nenhum acionista ou grupo de acionistas reunidos mediante acordo para exercício do direito de voto detém mais do que 50% mais uma ação do capital votante da Companhia." e p.138: "O bloco de controle é formado por dois grupos de acionistas em condições paritárias". DFP p.85: "os Fundos Pátria, que exerciam o controle compartilhado da Companhia em conjunto com a Família Corona".
- **Resilição**: FRE v18 p.62 (1.13): "o referido Acordo de Acionistas foi resilido automaticamente, deixando de produzir quaisquer efeitos, conforme Fato Relevante publicado pela Companhia em 23 de fevereiro de 2026" (venda de 6,88% pelos Fundos Pátria). FRE v18 p.61: "Atualmente a Companhia não possui acordo de acionistas vigente que vincule ações de sua emissão." DFP p.64 e p.128 (eventos subsequentes) idem.
- Pós-resilição (informativo, v18 p.191-194, 14/05/2026): Família Corona soma 91.745.766 ações = 14,89% de 616.129.844 (C; DFP p.64 diz 14,88%, R, na data do fato, 23/02/2026). Nenhum acordo; nenhum "controlador" marcado ("Não/Não").
- Não há dados de 31/12/2025 para votos separados dos econômicos (uma classe).

### C. Soma dos três maiores acionistas (31/12/2025)
- Por registro individual (FRE v6): CPPIB 12,101 + GIC 8,153 + Edgard 7,513 = **27,77%** (C: 72.274.207 + 48.695.824 + 44.869.894 = 165.839.925 / 597.250.053). Mistura investidor institucional e pessoa física; a 4ª posição é o FIP Pátria (6,657%).
- Alternativa por grupo: bloco de controle 21,73% (R) + CPPIB 12,10% + GIC 8,15% = 41,98% (C; não é "top 3 individual").

### D. Ações em circulação (free float)
- FRE v6 p.201 (6.3, 30/12/2025): 467.468.554 ON = **78,270%**. Definição literal: "Ações em circulação correspondente a todas ações do emissor com exceção das de titularidade do controlador, das pessoas a ele vinculadas, dos administradores do emissor e das ações mantidas em tesouraria" (R).
- DFP p.111 (31/12/2025): "Ações de livre circulação no mercado 467.479.299 78,27%" (R). Diferença de 10.745 ações entre as duas fontes (provável tratamento de administradores); conflito imaterial, registrado.
- Nesta definição, CPPIB e GIC **contam como free float** (não são controladores). Para v18 (14/05/2026): 90,353% (p.199) e v8 (14/08/2026): 90,146% (p.208); incomparáveis com 31/12/2025 por terem deixado de ter bloco de controle.
- Nº de acionistas (30/12/2025): 13.917 PF; 220 PJ; 1.012 investidores institucionais (R, FRE v6 p.201).

### E. Classes e votos
- Uma classe: DFP p.111: "597.250.053 ... ações ordinárias, todas nominativas, escriturais e sem valor nominal" (R). FRE v6 p.390 (12.1): ordinárias 597.250.053; preferenciais 0 (R). Tesouraria 2.788 ON (DFP p.3).
- Novo Mercado: FRE v6 p.304 descreve a regra "emitir apenas ações ordinárias" do segmento (R, descritivo do segmento; a p.206 cita o Regulamento do Novo Mercado e o Estatuto, art. 10).
- "Um voto por ação" não localizado literalmente (busca por "um voto"); inferível de ON única mas **não publicado nesses termos** nos trechos pesquisados. Ações sem voto / voto plural: nenhuma mencionada.

### F. Mecanismos de defesa
- Conselho com mandato **unificado** de 2 anos (sem escalonamento): FRE v6 p.206: "mandato unificado de 2 (dois) anos, sendo permitida a recondução" (R).
- Cláusula de proteção à dispersão acionária (poison pill) / teto de voto: **NP** (buscas por "dispers", "poison", "oferta pública de aquisição" não retornaram cláusula estatutária; o único hit sobre alienação de controle é a definição de "Evento de Liquidez" do plano de opções, p.325, que não é defesa).
- Estatuto social não foi lido (não está entre os documentos fornecidos).

### G. Declaração da empresa sobre controlador
- 31/12/2025 (FRE v6 p.139): "o controle da Companhia é exercido pelos atuais acionistas signatários do Acordo de Acionistas" (controle compartilhado, sem maioria).
- Após 23/02/2026 (DFP p.64 e p.128; FRE v18 p.62): "a Companhia deixou de ter controlador definido, nos termos da legislação aplicável, mantendo-se a Família Corona como acionista de referência, titular de 14,88% do capital social".

---

## 2. Basic-Fit (Basic-Fit N.V.), Annual Report 2025 (`87cf5b91…63bf5.pdf`, p. PDF = p. impressa)

### A. Maior acionista
- René Moos (CEO e fundador, direto e via AM Holding B.V.): **11,74%** (R, p.114, "René Moos, our CEO (directly and indirectly via AM Holding B.V.) 11.74%"; p.153 e p.253 arredondam 11,7%). Data-base: 31/12/2025, "as reported to the AFM's register of substantial interests". Votos: mesmo percentual (1 voto por ação, ver E) mas o relatório não publica coluna de votos (C: igualdade por regra 1 ação = 1 voto; AFM pode divergir por posições potenciais).
- Segundo: Impactive Capital LLC 10,09%. Fonte é registro AFM (≥3%), não registro de acionistas. Nota p.114: "These figures do not necessarily reflect the actual shareholding in the company due to the requirements to notify the AFM."
### B. Acordos / atuação em conjunto
- Não publicado. Nenhum acordo de acionistas ou grupo declarado (busca por "shareholders' agreement", "acting in concert"). p.112: "Basic-Fit is not aware of any agreement pursuant to which the transfer of ordinary shares i[s restricted]" (trecho truncado na minha leitura; conferir).
### C. Top 3
- Moos 11,74 + Impactive 10,09 + 3i 6,62 = **28,45%** (C, p.114). Top 5 (acrescenta North Peak 5,01 e Abrams Bison 3,37) = 36,83% (C). Lista inteira ≥3% (p.114): 3i Investments plc 6,62; North Peak 5,01; Abrams Bison 3,37; UBS Group 3,08; CAS Investment Partners 3,01.
### D. Free float
- NP (sem definição nem %; busca "free float" sem resultado). Ações emitidas 66.000.000 (p.111, p.198, p.253); tesouraria 1.190.677 em 31/12/2025 (p.198: "the Company held 1,190,677 of the Company's shares") = 1,80% do emitido (C). Em circulação ex-tesouraria 64.809.323 (C).
### E. Classes e votos
- Uma classe de ações ordinárias (capital autorizado 150.000.000, valor nominal €0,06): p.111, "each share confers the right to cast a single vote in the General Meeting" e "Each shareholder may cast one vote ... for each ordinary share held". Ações em tesouraria sem voto (p.111/198). p.114: "Basic-Fit has not issued shares to which special rights of control are attached, and there are no limitations on the voting rights attached to the shares" (R).
### F. Defesa
- Declarado: nenhuma ação com direitos especiais de controle, nenhum limite de voto (p.114). Conselho de supervisão: mandato máximo de 4 anos com cronograma de rotação "to avoid ... multiple members ... due for reappointment in the same year" (p.105); diretoria (Management Board): CEO nomeado por prazo indeterminado, desvio do Código Holandês (p.113). Foundation/preference shares de proteção: NP (busca "Stichting", "preference shares" sem hit relevante). Maioria qualificada de 1/3 do capital emitido para destituição (p.103/105), regra legal/estatutária de Basic-Fit.
### G. Controlador
- NP (nenhuma declaração sobre ter ou não ter controlador).

---

## 3. Planet Fitness (Planet Fitness, Inc.), Proxy Statement 2026 (`097f008f…5769.pdf`)

Base: contagem de ações em **9/3/2026** (record date); percentuais de 5% holders conforme os 13G mais recentes (datas distintas). Não há 10-K 2025 em data/raw (apenas o JSON XBRL "companyfacts", ver abaixo). Não há dado em 31/12/2025.

### A. Maior acionista
- T. Rowe Price Investment Management, Inc.: 9.236.173 ClassA = **11,7%** da Classe A (R, p.69; fonte: 13G/A de 17/02/2026, p.69 nota 2). Beneficial ownership (13G), não registro. Outros: Vanguard 8.076.794 (10,2%; 13G/A de **13/02/2024**, p.70 nota 3), BlackRock 7.653.346 (9,7%; 13G/A de 24/04/2025), Steadfast 5.288.992 (6,7%; 13G de 15/01/2026), T. Rowe Price Associates 5.133.976 (6,5%; 13G de 14/11/2025), SRS 4.702.165 (5,9%; 13G/A de 12/11/2024), Amundi 4.073.560 (5,2%; 13G de 14/02/2024).
- % dos votos totais: a tabela p.69 diz que "the percentages of Class A common stock provided also reflect combined voting power" (R). Ou seja, o 11,7% já é aproximação do voto combinado, mas a base do percentual é só as 79.084.164 ClassA (p.68), então o voto combinado exato = 9.236.173 / (79.084.164 + 316.128) = 11,63% (C).
### B. Acordos / grupo
- Nenhum acordo de acionistas entre investidores publicado na seção consultada. Vínculo existente: Continuing LLC Owners (Class B + Holdings Units) com direito de troca 1:1 (p.68). T. Rowe Price Investment Management e T. Rowe Price Associates são entidades afiliadas separadas em 13G distintos; **somar 11,7% + 6,5% seria possível dupla contagem** e não faço. Membros do conselho e executivos como grupo: 485.528 ClassA (<1%) e 227.304 ClassB = 71,9% da Classe B (R, p.69).
### C. Top 3
- Por filer 13G (Classe A): 11,7 + 10,2 + 9,7 = **31,6%** (C, p.69), com datas-base heterogêneas (2024 a 2026) e três gestores de ativos; não é top 3 de proprietários finais.
### D. Free float
- % NP. XBRL "EntityPublicFloat" (valor de mercado de ações detidas por não afiliados): USD 9,1 bilhões em 30/06/2025, 10-K arquivado em 25/02/2026, acc. 0001637207-26-000011 (R, arquivo `data/raw/sec-edgar-apis/ec/eccfaed7…json`; unidade monetária, não %).
### E. Classes e votos
- Classe A: 79.084.164 ações; Classe B: 316.128 ações em 9/3/2026 (p.68, p.79). "Each share of our common stock outstanding on the record date is entitled to one vote per matter presented to stockholders" (p.11, p.26); p.80: "Each share of our common stock is entitled to one vote. There is no cumulative voting." Classe B emitida 1:1 com Holdings Units aos Continuing LLC Owners, permutável por Classe A (p.68). Peso da Classe B nos votos totais = 316.128 / (79.084.164 + 316.128) = **0,398%** (C). Se toda a Classe B fosse trocada, Classe A = 79.400.292 (C). Natureza econômica da Classe B (sem direito econômico) não é descrita nos trechos lidos (**NP** nesta fonte; consta do 10-K, que não está disponível). Sem classe de voto plural.
### F. Defesa
- **Conselho classificado (escalonado, mandatos de 3 anos)** (R, p.27: "At this time, the Board believes that the classified board structure is in the best interest of the Company" e "The structure also safeguards the Company from third-party takeover attempts"). **Sem poison pill**: p.26 "No 'Poison Pill' (Stockholder Rights Plan)". 
### G. Controlador
- NP (sem declaração de "controlled company" nos trechos pesquisados).

---

## 4. The Gym Group plc, Annual Report and Accounts 2025 (`7167e2ed…e754.pdf`; 75 p. PDF em spreads de 2 páginas impressas; p. PDF 46 = impressas 88-89)

### A. Maior acionista
- **Fidelity International: 14.518.676 ações = 8,08%** em 31/12/2025 (R, p.46 direita/impressa 89, tabela "Institution / Number of shares / Percentage", conferida por imagem). 8,08% = 14.518.676 / 179.622.261 (C, bate). Beneficial/notificação DTR 5, não registro: texto: "the Company was aware of the following interests representing 3% or more of the issued share capital ... these holdings may have changed since notified". Votos = capital (1 voto por ação, uma classe com voto).
- Tabela completa (31/12/2025, % do capital emitido): Fidelity International 8,08; Forum Family Office 7,89 (14.171.251); Liontrust Sustainable Investments 7,51 (13.493.622); RBC Bluebay Asset Management 7,33 (13.164.343); Blantyre Capital 6,14 (11.026.523); Goldman Sachs collateral account 5,86 (10.532.321); Barclays Capital collateral account 5,61 (10.082.063); Oxy Capital 4,84 (8.693.887); Gresham House AM 4,82 (8.656.002); Columbia Threadneedle 3,17 (5.692.203). Notificações posteriores ao ano (2026): Oxy Capital 5,04% e depois 4,95% (8 e 17/01/2026), Blackmoor 3% (12/01/2026), Barclays Capital Securities 6% (06/03/2026).
### B. Acordos
- "The Company is not aware of any arrangements between shareholders which may result in restrictions on the transfer of securities or voting rights" (R, p.46 direita). Sem bloco declarado.
### C. Top 3
- 8,08 + 7,89 + 7,51 = **23,48%** (C). Observação: duas linhas são "collateral account" de bancos (Goldman 5,86; Barclays 5,61), que não são acionistas econômicos finais; excluindo-as o top 3 é o mesmo.
### D. Free float
- NP. Ações emitidas 179.622.261 (p.46); EBT detém 3.659.556 e outro trust 686.529 (p.67; incluídas no total emitido). Recompra em curso desde 15/01/2026 (1.103.789 até 10/03/2026, p.47).
### E. Classes e votos
- Ordinárias de £0,0001, "one vote per share" (p.46) e "rank pari passu in all respects including for voting"; **Deferred Ordinary shares £1 (48.050)**: "constitute a separate, non-voting class of shares which is held in treasury" (p.67). Sem voto plural.
### F. Defesa
- Todos os diretores se submetem a reeleição anual: "every Director shall retire at each AGM and be eligible for election or re-election" (R, p.46). "no restrictions on transfers ... other than" restrições legais/planos (p.46). "The Company is not a party to any significant agreements which would take effect, alter or terminate upon a change of control" (p.47). Poison pill/teto de voto: NP.
### G. Controlador
- NP (sem declaração; nenhum acionista ≥10%).

---

## 5. SATS ASA, Annual Report 2025 (`ba6d7430…79f.pdf`; p. PDF = p. impressa)

### A. Maior acionista
- **Folketrygdfondet: 14.348.765 ações = 7,0%** em 31/12/2025 (R, p.30 tabela "Shareholders / Number of ordinary shares / Ownership percentage", conferida por imagem). Fundo de pensão estatal norueguês; % de capital (uma classe, 1 voto: votos ≈ capital, mas ações próprias não votam).
- A lista é **registro VPS de 20 maiores**, com contas de custódia/nominee misturadas: J.P. Morgan SE, FI (7.889.563; 3,9%), BNY Mellon SA/NV UK (5.193.864; 2,5%), BNY Mellon IE (4.538.000; 2,2%), J.P. Morgan SE LU (3.463.377; 1,7%), Morgan Stanley (3.053.706; 1,5%), N.A. Citibank (2.984.868; 1,5%), BNY Mellon UK (2.751.000; 1,4%). **Tabela de participações relevantes (flagging) separada: NP** (não localizada).
- Outros: Maaseide Holdco AS 7.262.647 (3,6%); KLP Aksjenorge 6.019.890 (3,0%); Alfred Berg Gambak 2,9; DNB Am Norske Aksjer 2,8; **Sats ASA (tesouraria) 4.726.793 = 2,3%** (p.19 confirma 4.726.793). Total 203.694.588 ações; 8.859 acionistas (p.19, p.30).
### B. Acordos
- NP (nenhum acordo ou ação em conjunto declarado). Aviso: "Maaseide Holdco AS" e o membro do comitê de nomeação "Bjørn Maaseide" (p.25) têm sobrenome coincidente; o relatório não declara vínculo; **não inferido**.
### C. Top 3
- Lista literal (inclui nominee JPM): 7,0 + 3,9 + 3,6 = 14,5% (C, p.30). Excluindo nominees e tesouraria: Folketrygdfondet 7,0 + Maaseide 3,6 + KLP Aksjenorge 3,0 = **13,6%** (C, ordem pelos números de ações, soma 27.631.302 / 203.694.588 = 13,57%).
### D. Free float
- NP.
### E. Classes e votos
- p.24: "SATS has one class of shares, with each share carrying one vote." (R); valor nominal NOK 2,125. p.25: "The articles of association do not include any form of restrictions on the ownership, negotiability or voting rights relating to SATS' shares."
### F. Defesa
- p.28: "There are no defense mechanisms against takeover bids in SATS' articles of association or any underlying steering document" (R; trecho sobre "defense mechanisms"). Conselho: escalonamento NP (não pesquisado exaustivamente; só mandato do comitê de nomeação, 2 anos).
### G. Controlador
- NP. p.25 menciona "independent from ... largest shareholders" sem apontar controlador.

---

## 6. Viva Leisure Limited, Annual Report 2025 (exercício findo em 30/06/2025) (`d9c0f8ca…dd75.pdf`; 51 p. PDF em spreads, p. PDF 49 = impressas 96-97)

Base de datas: registro em **16/10/2025** (p.49 "current as at 16 October 2025"), não 30/06/2025. O quadro "4. Substantial Shareholders" traz o cabeçalho "listed in the holding company's register as at 16 September 2024" (provável resíduo do ano anterior; conflito interno de data registrado).

### A. Maior acionista
- **SHJA Management Pty Ltd: 18.688.434 ações = 18,96%** (R, p.49; conferido por imagem). Vínculo declarado: p.24, nota de rodapé: "SHJA Management Pty Ltd, of which Harry and Angelo Konstantinou are related parties, owns 18,688,434 ordinary shares." Harry Konstantinou (CEO/MD, cofundador): "20,459,793 ordinary shares and options to acquire a further 1,406,468" (R, p.12; data do relatório 13/08/2025). Não está declarado se as 20.459.793 incluem as da SHJA; **não inferido**. 20.459.793 / 98.546.369 = 20,76% (C, base de 16/10/2025, só se incluídas; indeterminado).
- A tabela é do registro de acionistas (nomeado), com **nominees**: Citicorp Nominees 13,99%; JP Morgan Nominees 13,68%; HSBC Custody Nominees 11,68%; UBS Nominees 3,09%; Warbont 2,41%. Substantial holders (mesmo quadro, 6 linhas): SHJA 18,96; Citicorp 13,99; JPM 13,68; HSBC 11,68; CPG Investments Group 7,47 (7.362.239); Capital Property Corporation <Carrington> 3,97 (3.908.778). Observe que o quadro de "substantial holders" lista nominees, não beneficiários; as notificações de substantial holding (Form 603/604) não aparecem.
### B. Acordos
- NP. Nenhum acordo declarado. Vínculos: SHJA relacionada a Harry e Angelo Konstantinou (R, p.24). Soma de SHJA + participação direta de Harry/Angelo: NP (tabela de KMP equity não localizada no PDF).
### C. Top 3
- Literal (com nominees): 18,96 + 13,99 + 13,68 = 46,63% (C, p.49), **sem significado econômico**. Sem nominees (nomes não custodiantes): SHJA 18,96 + CPG 7,47 + Capital Property 3,97 = **30,40%** (C); CPG e Capital Property: titulares finais NP.
### D. Free float
- NP. Ações emitidas: 98.257.086 em 30/06/2025 (p.39, nota 23: 100.982.695 + 704.376 − 3.429.985); 98.546.369 em 16/10/2025 (p.49). Diferença de 289.283 entre as duas datas, não explicada no relatório lido. Recompra de 3.429.985 ações a A$1,36 médio (p.15).
### E. Classes e votos
- p.39: "The share capital of Viva Leisure consists only of fully paid ordinary shares. All shares are equally eligible to receive dividends ... and represent one vote at the shareholders' meeting". p.49: "one vote for each fully paid ordinary share, on a poll. Performance rights and Options have no voting rights" (R). Nenhuma ação restrita (p.49).
### F. Defesa
- NP (nenhum mecanismo declarado; Constituição não lida). Não há ação preferencial.
### G. Controlador
- NP (sem declaração).

---

# Tabela-resumo (A, B, D)

| Empresa | Data-base | A. Maior acionista (% capital; votos) | B. Bloco vinculado / acordo (soma) | D. Free float |
|---|---|---|---|---|
| Smart Fit | 30-31/12/2025 | CPPIB 12,10% (votos = capital) | Acordo vigente; Corona + Pátria = 21,73% (Corona 14,86% + Pátria 6,87%); controle compartilhado; acordo resilido em 23/02/2026 e "sem controlador definido" depois | 78,27% (DFP) / 78,270% (FRE v6); definição CVM |
| Basic-Fit | 31/12/2025 (registro AFM) | René Moos (CEO) 11,74%; votos = capital (1 ação = 1 voto) | NP (sem acordo declarado) | NP (tesouraria 1,80% C) |
| Planet Fitness | 9/3/2026 (13G de 2024-26) | T. Rowe Price IM 11,7% da Classe A (voto combinado 11,63% C) | NP (Continuing LLC Owners: 71,9% da Classe B por diretores/executivos; Classe B = 0,40% dos votos C) | NP em % (public float USD 9,1 bi em 30/06/2025) |
| The Gym Group | 31/12/2025 | Fidelity International 8,08% | NP ("not aware of any arrangements") | NP |
| SATS | 31/12/2025 (VPS) | Folketrygdfondet 7,0% | NP | NP |
| Viva Leisure | 16/10/2025 (FY jun/2025) | SHJA Management 18,96% (ligada a Harry e Angelo Konstantinou) | NP (SHJA + diretos: não somável pelo documento) | NP |

Top 3 (C): Smart Fit 27,77% (individual) / Basic-Fit 28,45% / Planet Fitness 31,6% (Classe A, 13G) / Gym Group 23,48% / SATS 13,6% sem nominees (14,5% lista literal) / Viva 30,40% sem nominees (46,63% lista literal).

# Problemas de comparabilidade

1. **Datas-base diferentes**: Smart Fit 30-31/12/2025; Basic-Fit e Gym Group e SATS 31/12/2025; Viva 16/10/2025 (FY 30/06/2025); Planet Fitness 9/3/2026 (e 13G de 02/2024 a 02/2026). Smart Fit tem três versões do FRE com composições de 30/12/2025, 14/05/2026 e 14/08/2026.
2. **Fonte da participação**: registro de acionistas (Smart Fit FRE 6.1/2, SATS VPS, Viva) × notificações de participação relevante/beneficial ownership (Basic-Fit AFM ≥3%, Gym Group DTR 5, Planet Fitness 13G).
3. **Nominees/custodiantes**: Viva (Citicorp, JPM, HSBC = 13,99/13,68/11,68), SATS (JPM, BNY Mellon, Citibank, Morgan Stanley) e Gym Group (collateral accounts Goldman/Barclays) distorcem top 3 e HHI. Smart Fit e Basic-Fit não têm esse problema nas linhas principais.
4. **Percentual de classe × total**: Planet Fitness mostra % da Classe A (base 79.084.164) e não do total com Classe B; Basic-Fit/Gym/SATS/Viva uma classe com voto; Smart Fit só ON.
5. **Ações em tesouraria**: percentuais sobre capital emitido (Basic-Fit 66.000.000; SATS 203.694.588 inclui 2,3% de tesouraria; Smart Fit 597.250.053 inclui 2.788; Gym Group 179.622.261 inclui trusts). Votos reais excluem tesouraria; não ajustei.
6. **Conceito de controle**: Smart Fit tinha controle compartilhado por acordo (bloco 21,73%) e o FRE define free float excluindo o bloco, os administradores e a tesouraria; as demais empresas não declaram controlador e nenhuma define free float. Free float entre empresas é não comparável (apenas Smart Fit publica).
7. **Voto × economia na Smart Fit**: o usufruto dos direitos políticos de Edgard Corona (FRE v6 p.205) separa o voto da propriedade econômica dentro do bloco; não aparece na tabela 6.1/2.
8. **Dados abertos CVM**: o CSV "2025" não representa 31/12/2025 (v18, 14/05/2026) e o "2026" tem Data_Referencia futura (2026-12-31).
9. **Estrutura Planet Fitness (Up-C)**: Class B ligada a Holdings Units; participação econômica real dos Continuing LLC Owners é maior que o peso de voto (0,40%); o proxy não traz o % econômico agregado.
10. **Moeda/geografia do tipo de acionista**: SATS e Basic-Fit têm acionistas institucionais; Viva e Smart Fit têm fundadores. G10 "neutra/contextual" no dicionário: não há direção universal.

# O que não foi encontrado

- Tabela de participações relevantes ("substantial holders" via Form 603/604) da Viva; identificação dos beneficiários finais por trás dos nominees (Viva, SATS) e de CPG Investments e Capital Property.
- SATS: tabela de flagging separada do VPS; escalonamento do conselho; acordos entre acionistas.
- Free float em % para Basic-Fit, Planet Fitness, Gym Group, SATS, Viva.
- Planet Fitness: 10-K de 2025 (só o JSON XBRL); descrição textual da Classe B (direitos econômicos); declaração de "controlled company".
- Smart Fit: Estatuto Social (cláusula de dispersão, teto de voto, "um voto por ação" literal); data de entrega do FRE v6 (12/01/2026 vem da delegação).
- Declaração sobre existir ou não controlador em Basic-Fit, Gym Group, SATS, Viva e Planet Fitness.
- Viva: tabela de KMP equity interests e confirmação se as ações de Harry Konstantinou incluem as da SHJA; Basic-Fit: texto completo sobre acordos entre acionistas (p.112 lido apenas em trecho).
- Mecanismos de defesa declarados na Viva e Basic-Fit (foundation) e Gym Group (poison pill): NP.
- Os arquivos `bf.txt`, `pf.txt`, `sats.txt`, `tgg.txt`, `viva.txt` (pdftotext) não foram a base final; a base foi o PDF via PyMuPDF.
