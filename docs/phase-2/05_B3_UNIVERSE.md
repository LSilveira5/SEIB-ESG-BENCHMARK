# Universo B3 ajustado por setor e modelo de negócio

- **Autor:** `research`, 2026-11-16. **Arquivos:** [`registry/entities/b3_universe.yaml`](../../registry/entities/b3_universe.yaml), [`registry/sources/b3_universe_sources.yaml`](../../registry/sources/b3_universe_sources.yaml), staging `data/staging/<entity_id>/*.opendb.jsonl`.
- **Finalidade:** benchmark "B3 Sector & Business Model Adjusted" (`SEIB_Proposta_Metodologica_v1.0` §9.2). Comparabilidade com a Smart Fit **não é presumida**: o universo é candidato, não validado.

## 1. Critério de inclusão

Passos, todos sobre fontes lidas em 2026-11-16 (nenhuma empresa entrou por memória):

1. **Cadastro CVM** (`cad_cia_aberta.csv`): situação `ATIVO`, `CATEG_REG` = Categoria A (519 companhias). CNPJ, código CVM, razão social, setor (`SETOR_ATIV`) e situação do emissor vêm daí.
2. **Listada**: FCA da CVM 2026 (`valor_mobiliario`) com ação negociada em Bolsa sem data de fim de negociação (332 das 519). Companhias só com debêntures ou sem negociação (ex.: Unidas, Maestro Locadora, Madero, Mais Mu) ficam fora.
3. **Triagem setorial**: 201 companhias listadas em setores CVM candidatos; 110 consultadas, uma a uma, no serviço de dados da página de empresas listadas da B3 (`GetDetail`, por código CVM) para obter classificação setorial B3, atividade, ticker e segmento de listagem.
4. **Modelo de negócio** (decisão do research, revisável): entram (a) varejo ao consumidor (vestuário e calçados, eletro/variedades/e-commerce, alimentar, farmácias) e (b) serviços ao consumidor com unidades físicas: educação, saúde (hospitais, diagnóstico, planos), restaurantes, lazer/turismo/hotelaria, estacionamento e locação de veículos. A âncora é a classificação B3 da Smart Fit (Consumo Cíclico / Viagens e Lazer / Atividades Esportivas), que não tem pares listados no mesmo subsetor.
5. **Exclusões**: fabricantes, distribuição/atacado B2B, logística e locação de equipamentos B2B, tecnologia, locadores de imóveis, holdings e editoras (seção 3).
6. **Já nas entidades do piloto** e por isso fora deste arquivo: Smart Fit e Bluefit (`entities.yaml`).

**Resultado: 48 companhias** (alvo 40 a 80). Ticker só aparece se confirmado no B3 (`otherCodes` com ISIN de ação); onde também consta do FCA da CVM, a nota do identificador diz. Nenhum ticker ficou `unknown`.

`peer_group`: o valor pretendido é `b3_adjusted`, mas o enum de `Entity.peer_group` só aceita `focal|core|complementary|extended`; usado `extended` e anotado em `notes` (código não alterado). `business_model_tags` também não é campo do schema: vão em `notes`.

### Regra das tags (`R` = regra, `J` = julgamento)

- `retail`: `R` se setor CVM é Comércio (ou Emp. Adm. Part. - Comércio) **e** a descrição B3 aponta varejo; `J` para híbridas (confecção + varejo, holdings, atacarejo).
- `direct_to_consumer`: `R` quando a descrição B3 indica venda/serviço ao consumidor final; `J` caso contrário.
- `physical_network`: `R` só quando a descrição B3 cita operação física (restaurantes, hotelaria, comércio físico e digital). **Nenhuma contagem de unidades foi verificada**; nos demais casos é `J`.
- `recurring_services`: sempre `J` (serviço prestado repetidamente ao consumidor; mensalidade/assinatura não consta de dado estruturado).
- `labor_intensive`: sempre `J` (não há razão empregados/receita validada; os empregados do FRE e a receita do DFP estão no staging para teste posterior).
- `franchising`: **não atribuída a ninguém**: nenhuma das fontes lidas (cadastro, FCA, B3, FRE/DFP estruturados) informa franquias. Verificar no texto do FRE (item 1) no próximo ciclo.

## 2. Universo por categoria

### Varejo - vestuário (8)

| entity_id | Empresa | CVM | Tickers (B3) | Setor CVM | Classificação B3 | Tags | Obs. importadas |
|---|---|---|---|---|---|---|---|
| `lojas-renner` | Lojas Renner | 8133 | LREN3 | Comércio (Atacado e Varejo) | Consumo Cíclico / Comércio / Tecidos. Vestuário e Calçados | retail[R], direct_to_consumer[R], physical_network[J] | 245 |
| `c-and-a-modas` | C&A Modas | 24848 | CEAB3 | Têxtil e Vestuário | Consumo Cíclico / Comércio / Tecidos. Vestuário e Calçados | retail[R], direct_to_consumer[R], physical_network[J] | 253 |
| `marisa-lojas` | Marisa Lojas | 22055 | AMAR3 | Comércio (Atacado e Varejo) | Consumo Cíclico / Comércio / Tecidos. Vestuário e Calçados | retail[R], direct_to_consumer[R], physical_network[J] | 234 |
| `grazziotin` | Grazziotin | 4537 | CGRA3, CGRA4 | Comércio (Atacado e Varejo) | Consumo Cíclico / Comércio / Tecidos. Vestuário e Calçados | retail[R], direct_to_consumer[R], physical_network[J] | 239 |
| `guararapes-confeccoes` | Guararapes Confecções | 4669 | RIAA3 | Têxtil e Vestuário | Consumo Cíclico / Comércio / Tecidos. Vestuário e Calçados | retail[J], direct_to_consumer[J], physical_network[J] | 247 |
| `track-and-field` | Track & Field | 25208 | TFCO4 | Têxtil e Vestuário | Consumo Cíclico / Tecidos. Vestuário e Calçados / Vestuário | retail[R], direct_to_consumer[R], physical_network[J] | 220 |
| `azzas-2154` | Azzas 2154 | 22349 | AZZA3 | Têxtil e Vestuário | Consumo Cíclico / Comércio / Tecidos. Vestuário e Calçados | retail[J], direct_to_consumer[J], physical_network[J] | 248 |
| `veste-estilo` | Veste Estilo | 21440 | VSTE3 | Emp. Adm. Part. - Comércio (Atacado e Varejo) | Consumo Cíclico / Comércio / Tecidos. Vestuário e Calçados | retail[J], direct_to_consumer[J], physical_network[J] | 230 |

### Varejo - joalheria/acessórios (1)

| entity_id | Empresa | CVM | Tickers (B3) | Setor CVM | Classificação B3 | Tags | Obs. importadas |
|---|---|---|---|---|---|---|---|
| `vivara-participacoes` | Vivara Participações | 24805 | VIVA3 | Comércio (Atacado e Varejo) | Consumo Cíclico / Tecidos. Vestuário e Calçados / Acessórios | retail[J], direct_to_consumer[J], physical_network[J] | 240 |

### Varejo - geral/eletro/e-commerce (9)

| entity_id | Empresa | CVM | Tickers (B3) | Setor CVM | Classificação B3 | Tags | Obs. importadas |
|---|---|---|---|---|---|---|---|
| `magazine-luiza` | Magazine Luiza | 22470 | MGLU3 | Comércio (Atacado e Varejo) | Consumo Cíclico / Comércio / Eletrodomésticos | retail[R], direct_to_consumer[R], physical_network[J] | 291 |
| `grupo-casas-bahia` | Grupo Casas Bahia | 6505 | BHIA3 | Comércio (Atacado e Varejo) | Consumo Cíclico / Comércio / Eletrodomésticos | retail[R], direct_to_consumer[R], physical_network[J] | 203 |
| `americanas` | Americanas | 20990 | AMER3 | Comércio (Atacado e Varejo) | Consumo Cíclico / Comércio / Produtos Diversos | retail[R], direct_to_consumer[R], physical_network[J] | 249 |
| `lojas-quero-quero` | Lojas Quero-Quero | 25038 | LJQQ3 | Comércio (Atacado e Varejo) | Consumo Cíclico / Comércio / Produtos Diversos | retail[R], direct_to_consumer[R], physical_network[J] | 234 |
| `grupo-sbf` | Grupo SBF | 24694 | SBFG3 | Comércio (Atacado e Varejo) | Consumo Cíclico / Comércio / Produtos Diversos | retail[R], direct_to_consumer[J], physical_network[J] | 267 |
| `westwing` | Westwing Comércio Varejista | 25518 | WEST3 | Comércio (Atacado e Varejo) | Consumo Cíclico / Utilidades Domésticas / Móveis | retail[R], direct_to_consumer[R], physical_network[R] | 223 |
| `grupo-toky` | Grupo Toky | 25461 | TOKY3 | Comércio (Atacado e Varejo) | Consumo Cíclico / Utilidades Domésticas / Móveis | retail[R], direct_to_consumer[R], physical_network[J] | 238 |
| `enjoei` | Enjoei | 25259 | ENJU3 | Comércio (Atacado e Varejo) | Tecnologia da Informação / Programas e Serviços / Programas e Serviços | retail[R], direct_to_consumer[R] | 246 |
| `uniao-pet-participacoes` | União Pet Participações | 27766 | AUAU3 | Comércio (Atacado e Varejo) | Consumo Cíclico / Comércio / Produtos Diversos | retail[R], direct_to_consumer[R], physical_network[J] | 282 |

### Varejo - alimentar (3)

| entity_id | Empresa | CVM | Tickers (B3) | Setor CVM | Classificação B3 | Tags | Obs. importadas |
|---|---|---|---|---|---|---|---|
| `companhia-brasileira-de-distribuicao` | Companhia Brasileira de Distribuição | 14826 | PCAR3 | Comércio (Atacado e Varejo) | Consumo não Cíclico / Comércio e Distribuição / Alimentos | retail[R], direct_to_consumer[R], physical_network[J], labor_intensive[J] | 255 |
| `grupo-mateus` | Grupo Mateus | 25186 | GMAT3 | Emp. Adm. Part. - Comércio (Atacado e Varejo) | Consumo não Cíclico / Comércio e Distribuição / Alimentos | retail[R], direct_to_consumer[R], physical_network[J], labor_intensive[J] | 258 |
| `sendas-distribuidora` | Sendas Distribuidora | 25372 | ASAI3 | Comércio (Atacado e Varejo) | Consumo não Cíclico / Comércio e Distribuição / Alimentos | retail[J], physical_network[J], labor_intensive[J] | 248 |

### Varejo - farmácias (4)

| entity_id | Empresa | CVM | Tickers (B3) | Setor CVM | Classificação B3 | Tags | Obs. importadas |
|---|---|---|---|---|---|---|---|
| `raia-drogasil` | Raia Drogasil | 5258 | RADL3 | Comércio (Atacado e Varejo) | Saúde / Comércio e Distribuição / Medicamentos e Outros Produtos | retail[R], direct_to_consumer[R], physical_network[J], labor_intensive[J] | 268 |
| `empreendimentos-pague-menos` | Empreendimentos Pague Menos | 22608 | PGMN3 | Comércio (Atacado e Varejo) | Saúde / Comércio e Distribuição / Medicamentos e Outros Produtos | retail[R], direct_to_consumer[R], physical_network[J], labor_intensive[J] | 286 |
| `dimed` | Dimed Distribuidora de Medicamentos | 9342 | PNVL3 | Comércio (Atacado e Varejo) | Saúde / Comércio e Distribuição / Medicamentos e Outros Produtos | retail[R], direct_to_consumer[R], physical_network[J], labor_intensive[J] | 230 |
| `d1000-varejo-farma` | D1000 Varejo Farma Participações | 25046 | DMVF3 | Comércio (Atacado e Varejo) | Saúde / Comércio e Distribuição / Medicamentos e Outros Produtos | retail[J], direct_to_consumer[J], physical_network[J] | 235 |

### Educação (8)

| entity_id | Empresa | CVM | Tickers (B3) | Setor CVM | Classificação B3 | Tags | Obs. importadas |
|---|---|---|---|---|---|---|---|
| `cogna-educacao` | Cogna Educação | 17973 | COGN3 | Emp. Adm. Part. - Educação | Consumo Cíclico / Diversos / Serviços Educacionais | recurring_services[J], physical_network[J], labor_intensive[J] | 254 |
| `yduqs` | YDUQS Participações | 21016 | YDUQ3 | Emp. Adm. Part. - Educação | Consumo Cíclico / Diversos / Serviços Educacionais | recurring_services[J], physical_network[J], labor_intensive[J] | 243 |
| `ser-educacional` | Ser Educacional | 23221 | SEER3 | Educação | Consumo Cíclico / Diversos / Serviços Educacionais | recurring_services[J], physical_network[J], labor_intensive[J] | 246 |
| `anima-holding` | Ânima Holding | 23248 | ANIM3 | Educação | Consumo Cíclico / Diversos / Serviços Educacionais | recurring_services[J], physical_network[J], labor_intensive[J] | 249 |
| `cruzeiro-do-sul-educacional` | Cruzeiro do Sul Educacional | 25526 | CSED3 | Educação | Consumo Cíclico / Diversos / Serviços Educacionais | recurring_services[J], physical_network[J], labor_intensive[J] | 262 |
| `vitru-educacao` | Vitru Educação | 27057 | VTRU3 | Educação | Consumo Cíclico / Diversos / Serviços Educacionais | recurring_services[J], physical_network[J], labor_intensive[J] | 270 |
| `bioma-educacao` | Bioma Educação | 701 | BIED3 | Emp. Adm. Part. - Educação | Consumo Cíclico / Diversos / Serviços Educacionais | recurring_services[J], physical_network[J], labor_intensive[J] | 261 |
| `grupo-salta-educacao` | Grupo Salta Educação | 27820 | SALT3, SALT5, SALT6 | Emp. Adm. Part. - Educação | Consumo Cíclico / Diversos / Serviços Educacionais | recurring_services[J], physical_network[J], labor_intensive[J] | 175 |

### Saúde (9)

| entity_id | Empresa | CVM | Tickers (B3) | Setor CVM | Classificação B3 | Tags | Obs. importadas |
|---|---|---|---|---|---|---|---|
| `hapvida` | Hapvida Participações e Investimentos | 24392 | HAPV3 | Serviços Médicos | Saúde / Serv.Méd.Hospit..Análises e Diagnósticos / Serv.Méd.Hospit..Análises e Diagnósticos | recurring_services[J], physical_network[J], labor_intensive[J] | 271 |
| `rede-dor-sao-luiz` | Rede D'Or São Luiz | 24821 | RDOR3 | Serviços Médicos | Saúde / Serv.Méd.Hospit..Análises e Diagnósticos / Serv.Méd.Hospit..Análises e Diagnósticos | physical_network[J], labor_intensive[J] | 262 |
| `hospital-mater-dei` | Hospital Mater Dei | 25690 | MATD3 | Serviços Médicos | Saúde / Serv.Méd.Hospit..Análises e Diagnósticos / Serv.Méd.Hospit..Análises e Diagnósticos | physical_network[J], labor_intensive[J] | 249 |
| `oncoclinicas` | Oncoclínicas do Brasil Serviços Médicos | 26123 | ONCO3 | Serviços Médicos | Saúde / Serv.Méd.Hospit..Análises e Diagnósticos / Serv.Méd.Hospit..Análises e Diagnósticos | recurring_services[J], physical_network[J], labor_intensive[J] | 236 |
| `fleury` | Fleury | 21881 | FLRY3 | Serviços Médicos | Saúde / Serv.Méd.Hospit..Análises e Diagnósticos / Serv.Méd.Hospit..Análises e Diagnósticos | recurring_services[J], physical_network[J], labor_intensive[J] | 312 |
| `diagnosticos-da-america` | Diagnósticos da América | 19623 | DASA3 | Serviços Médicos | Saúde / Serv.Méd.Hospit..Análises e Diagnósticos / Serv.Méd.Hospit..Análises e Diagnósticos | recurring_services[J], physical_network[J], labor_intensive[J] | 292 |
| `alianca-saude` | Alliança Saúde e Participações | 24058 | AALR3 | Serviços Médicos | Saúde / Serv.Méd.Hospit..Análises e Diagnósticos / Serv.Méd.Hospit..Análises e Diagnósticos | recurring_services[J], physical_network[J], labor_intensive[J] | 175 |
| `bradsaude` | Bradsaúde | 20125 | SAUD3 | Serviços Médicos | Saúde / Serv.Méd.Hospit..Análises e Diagnósticos / Serv.Méd.Hospit..Análises e Diagnósticos | recurring_services[J], physical_network[J], labor_intensive[J] | 360 |
| `mpm-corporeos` | MPM Corpóreos | 25445 | ESPA3 | Serviços Médicos | Consumo não Cíclico / Produtos de Uso Pessoal e de Limpeza / Produtos de Uso Pessoal | recurring_services[J], physical_network[J], labor_intensive[J] | 242 |

### Restaurantes (1)

| entity_id | Empresa | CVM | Tickers (B3) | Setor CVM | Classificação B3 | Tags | Obs. importadas |
|---|---|---|---|---|---|---|---|
| `international-meal-company` | International Meal Company Alimentação | 23574 | MEAL3 | Alimentos | Consumo Cíclico / Hoteis e Restaurantes / Restaurante e Similares | direct_to_consumer[R], physical_network[R], labor_intensive[J], retail[J] | 248 |

### Lazer/turismo/hotelaria (2)

| entity_id | Empresa | CVM | Tickers (B3) | Setor CVM | Classificação B3 | Tags | Obs. importadas |
|---|---|---|---|---|---|---|---|
| `cvc-brasil` | CVC Brasil Operadora e Agência de Viagens | 23310 | CVCB3 | Hospedagem e Turismo | Consumo Cíclico / Viagens e Lazer / Viagens e Turismo | direct_to_consumer[R], physical_network[J], labor_intensive[J] | 233 |
| `hoteis-othon` | Hotéis Othon | 6700 | HOOT3, HOOT4 | Hospedagem e Turismo | Consumo Cíclico / Hoteis e Restaurantes / Hotelaria | direct_to_consumer[R], physical_network[R], labor_intensive[J] | 228 |

### Serviços diversos ao consumidor (1)

| entity_id | Empresa | CVM | Tickers (B3) | Setor CVM | Classificação B3 | Tags | Obs. importadas |
|---|---|---|---|---|---|---|---|
| `allpark` | Allpark Empreendimentos, Participações e Serviços | 24953 | ALPK3 | Serviços Transporte e Logística | Bens Industriais / Serviços / Serviços Diversos | recurring_services[J], physical_network[J], direct_to_consumer[J] | 236 |

### Locação de veículos (2)

| entity_id | Empresa | CVM | Tickers (B3) | Setor CVM | Classificação B3 | Tags | Obs. importadas |
|---|---|---|---|---|---|---|---|
| `localiza` | Localiza Rent a Car | 19739 | RENT3, RENT4 | Serviços Transporte e Logística | Consumo Cíclico / Diversos / Aluguel de carros | recurring_services[J], physical_network[J], direct_to_consumer[J] | 243 |
| `movida` | Movida Participações | 23825 | MOVI3 | Serviços Transporte e Logística | Consumo Cíclico / Diversos / Aluguel de carros | recurring_services[J], physical_network[J], direct_to_consumer[J] | 409 |

Situação do emissor no cadastro (não é exclusão): em recuperação judicial ou equivalente — Americanas, Companhia Brasileira de Distribuição, Grupo Casas Bahia, Grupo Toky, Hotéis Othon.

## 3. Exclusões

Companhias consultadas no B3 e não incluídas (59), com o motivo:

| Classificação B3 | Empresa | Ticker B3 | CVM | Motivo |
|---|---|---|---|---|
| Bens Industriais / Construção e Engenharia / Serviços Diversos | ARMAC LOCAÇÃO. LOGÍSTICA E SERVIÇOS S.A. | ARML3 | 26069 | Logística, infraestrutura ou locação B2B de máquinas/caminhões: cliente é empresa. |
| Bens Industriais / Construção e Engenharia / Serviços Diversos | MILLS LOCAÇÃO. SERVIÇOS E LOGÍSTICA S.A | MILS3 | 22012 | Logística, infraestrutura ou locação B2B de máquinas/caminhões: cliente é empresa. |
| Bens Industriais / Serviços / Serviços Diversos | BBM LOGISTICA S.A. | BBML3 | 24660 | Logística, infraestrutura ou locação B2B de máquinas/caminhões: cliente é empresa. |
| Bens Industriais / Serviços / Serviços Diversos | CONTAX PARTICIPAÇÕES S.A | CTAX3 | 19100 | Logística, infraestrutura ou locação B2B de máquinas/caminhões: cliente é empresa. |
| Bens Industriais / Transporte / Exploração de Rodovias | CONC RIO-TERESOPOLIS S.A. | CRTE5 | 19208 | Logística, infraestrutura ou locação B2B de máquinas/caminhões: cliente é empresa. |
| Bens Industriais / Transporte / Exploração de Rodovias | ECORODOVIAS INFRAESTRUTURA E LOGÍSTICA S.A. | ECOR3 | 19453 | Logística, infraestrutura ou locação B2B de máquinas/caminhões: cliente é empresa. |
| Bens Industriais / Transporte / Transporte Ferroviário | FERROVIA CENTRO-ATLANTICA S.A. | VSPT4 | 15369 | Logística, infraestrutura ou locação B2B de máquinas/caminhões: cliente é empresa. |
| Bens Industriais / Transporte / Transporte Hidroviário | HIDROVIAS DO BRASIL S.A. | HBSA3 | 22675 | Logística, infraestrutura ou locação B2B de máquinas/caminhões: cliente é empresa. |
| Bens Industriais / Transporte / Transporte Hidroviário | LOG-IN LOGISTICA INTERMODAL S.A. | LOGN3 | 20710 | Logística, infraestrutura ou locação B2B de máquinas/caminhões: cliente é empresa. |
| Bens Industriais / Transporte / Transporte Rodoviário | JSL S.A. | JSLG3 | 22020 | Logística, infraestrutura ou locação B2B de máquinas/caminhões: cliente é empresa. |
| Bens Industriais / Transporte / Transporte Rodoviário | SEQUOIA LOGISTICA E TRANSPORTES S.A | SEQL3 | 25160 | Logística, infraestrutura ou locação B2B de máquinas/caminhões: cliente é empresa. |
| Bens Industriais / Transporte / Transporte Rodoviário | TEGMA GESTAO LOGISTICA S.A. | TGMA3 | 20800 | Logística, infraestrutura ou locação B2B de máquinas/caminhões: cliente é empresa. |
| Consumo Cíclico / Automóveis e Motocicletas / Automóveis e Motocicletas | AUTOMOB PARTICIPAÇÕES S.A. | AMOB3 | 27707 | Concessionária de tratores, máquinas e veículos: mix B2B não verificado. |
| Consumo Cíclico / Comércio / Eletrodomésticos | ALLIED TECNOLOGIA S.A. | ALLD3 | 25330 | Distribuidora/atacado B2B ou fabricante (descrição B3). |
| Consumo Cíclico / Diversos / Aluguel de carros | VAMOS LOCAÇÃO DE CAMINHÕES. MÁQUINAS E EQUIP. S.A. | VAMO99 | 24716 | Fora dos setores do critério. |
| Consumo Cíclico / Diversos / Serviços Educacionais | ATOM EDUCAÇÃO E EDITORA S.A. | ATED3 | 27677 | Editora/investimento (Atom, OranjeBTC); sem operação educacional presencial em rede (julgamento pelo texto B3). |
| Consumo Cíclico / Diversos / Serviços Educacionais | ORANJEBTC S.A. - EDUCAÇÃO E INVESTIMENTO | OBTC3 | 27910 | Editora/investimento (Atom, OranjeBTC); sem operação educacional presencial em rede (julgamento pelo texto B3). |
| Consumo Cíclico / Tecidos. Vestuário e Calçados / Acessórios | MUNDIAL S.A. - PRODUTOS DE CONSUMO | MNDL3 | 5312 | Fabricante (calçados, têxtil, acessórios, bicicletas, brinquedos); sem rede de serviço ao consumidor. |
| Consumo Cíclico / Tecidos. Vestuário e Calçados / Acessórios | TECHNOS S.A. | TECN3 | 22519 | Fabricante (calçados, têxtil, acessórios, bicicletas, brinquedos); sem rede de serviço ao consumidor. |
| Consumo Cíclico / Tecidos. Vestuário e Calçados / Calçados | ALPARGATAS S.A. | ALPA4 | 10456 | Fabricante (calçados, têxtil, acessórios, bicicletas, brinquedos); sem rede de serviço ao consumidor. |
| Consumo Cíclico / Tecidos. Vestuário e Calçados / Calçados | CAMBUCI S.A. | CAMB3 | 2100 | Fabricante (calçados, têxtil, acessórios, bicicletas, brinquedos); sem rede de serviço ao consumidor. |
| Consumo Cíclico / Tecidos. Vestuário e Calçados / Calçados | GRENDENE S.A. | GRND3 | 19615 | Fabricante (calçados, têxtil, acessórios, bicicletas, brinquedos); sem rede de serviço ao consumidor. |
| Consumo Cíclico / Tecidos. Vestuário e Calçados / Calçados | VULCABRAS S.A. | VULC3 | 11762 | Fabricante (calçados, têxtil, acessórios, bicicletas, brinquedos); sem rede de serviço ao consumidor. |
| Consumo Cíclico / Tecidos. Vestuário e Calçados / Fios e Tecidos | CIA FIACAO TECIDOS CEDRO CACHOEIRA | CEDO4 | 3077 | Fabricante (calçados, têxtil, acessórios, bicicletas, brinquedos); sem rede de serviço ao consumidor. |
| Consumo Cíclico / Tecidos. Vestuário e Calçados / Fios e Tecidos | DOHLER S.A. | DOHL4 | 5207 | Fabricante (calçados, têxtil, acessórios, bicicletas, brinquedos); sem rede de serviço ao consumidor. |
| Consumo Cíclico / Tecidos. Vestuário e Calçados / Fios e Tecidos | KARSTEN S.A. | CTKA4 | 4146 | Fabricante (calçados, têxtil, acessórios, bicicletas, brinquedos); sem rede de serviço ao consumidor. |
| Consumo Cíclico / Tecidos. Vestuário e Calçados / Fios e Tecidos | TEXTIL RENAUXVIEW S.A. | TXRX4 | 7544 | Fabricante (calçados, têxtil, acessórios, bicicletas, brinquedos); sem rede de serviço ao consumidor. |
| Consumo Cíclico / Viagens e Lazer / Bicicletas | BICICLETAS MONARK S.A. | BMKS3 | 1694 | Fabricante (calçados, têxtil, acessórios, bicicletas, brinquedos); sem rede de serviço ao consumidor. |
| Consumo Cíclico / Viagens e Lazer / Brinquedos e Jogos | MANUFATURA DE BRINQUEDOS ESTRELA S.A. | ESTR4 | 8427 | Fabricante (calçados, têxtil, acessórios, bicicletas, brinquedos); sem rede de serviço ao consumidor. |
| Consumo Cíclico / Viagens e Lazer / Produção de Eventos e Shows | REVEE S.A. | RVEE3 | 27650 | Eventos/concessão pontual; sem rede recorrente de unidades. |
| Consumo Cíclico / Viagens e Lazer / Produção de Eventos e Shows | SAO PAULO TURISMO S.A. | AHEB5 | 9415 | Eventos/concessão pontual; sem rede recorrente de unidades. |
| Consumo não Cíclico / Agropecuária / Agricultura | AGROGALAXY PARTICIPAÇÕES S.A. | AGXY3 | 25658 | Indústria/produtor de alimentos ou insumos agrícolas (setor industrial, não varejo). |
| Consumo não Cíclico / Agropecuária / Agricultura | BOA SAFRA SEMENTES S.A. | SOJA3 | 25704 | Indústria/produtor de alimentos ou insumos agrícolas (setor industrial, não varejo). |
| Consumo não Cíclico / Alimentos Processados / Alimentos Diversos | CAMIL ALIMENTOS S.A. | CAML3 | 24228 | Indústria/produtor de alimentos ou insumos agrícolas (setor industrial, não varejo). |
| Consumo não Cíclico / Alimentos Processados / Alimentos Diversos | CONSERVAS ODERICH S.A. | ODER4 | 4693 | Indústria/produtor de alimentos ou insumos agrícolas (setor industrial, não varejo). |
| Consumo não Cíclico / Alimentos Processados / Alimentos Diversos | JOSAPAR-JOAQUIM OLIVEIRA S.A. - PARTICIP | JOPA4 | 13285 | Indústria/produtor de alimentos ou insumos agrícolas (setor industrial, não varejo). |
| Consumo não Cíclico / Alimentos Processados / Alimentos Diversos | M.DIAS BRANCO S.A. IND COM DE ALIMENTOS | MDIA3 | 20338 | Indústria/produtor de alimentos ou insumos agrícolas (setor industrial, não varejo). |
| Consumo não Cíclico / Alimentos Processados / Carnes e Derivados | EXCELSIOR ALIMENTOS S.A. | BAUH4 | 1570 | Indústria/produtor de alimentos ou insumos agrícolas (setor industrial, não varejo). |
| Consumo não Cíclico / Alimentos Processados / Carnes e Derivados | FASA S.A. | FASA3 | 15423 | Indústria/produtor de alimentos ou insumos agrícolas (setor industrial, não varejo). |
| Consumo não Cíclico / Alimentos Processados / Carnes e Derivados | MARFRIG GLOBAL FOODS S.A. | MBRF3 | 20788 | Indústria/produtor de alimentos ou insumos agrícolas (setor industrial, não varejo). |
| Consumo não Cíclico / Alimentos Processados / Carnes e Derivados | MINERVA S.A. | BEEF3 | 20931 | Indústria/produtor de alimentos ou insumos agrícolas (setor industrial, não varejo). |
| Consumo não Cíclico / Alimentos Processados / Carnes e Derivados | MINUPAR PARTICIPACOES S.A. | MNPR3 | 13765 | Indústria/produtor de alimentos ou insumos agrícolas (setor industrial, não varejo). |
| Consumo não Cíclico / Produtos de Uso Pessoal e de Limpeza / Produtos de Limpeza | BOMBRIL S.A. | BOBR4 | 12190 | Fabricante/venda direta de cosméticos e limpeza (setor industrial). |
| Consumo não Cíclico / Produtos de Uso Pessoal e de Limpeza / Produtos de Uso Pessoal | NATURA COSMETICOS S.A. | NATU3 | 19550 | Fabricante/venda direta de cosméticos e limpeza (setor industrial). |
| Financeiro / Exploração de Imóveis / Exploração de Imóveis | ALLOS S.A | ALOS3 | 22357 | Locador de imóveis (shopping centers): receita de aluguel, não varejo nem serviço ao consumidor em rede própria. |
| Financeiro / Exploração de Imóveis / Exploração de Imóveis | GENERAL SHOPPING E OUTLETS DO BRASIL S.A. | GSHP3 | 21008 | Locador de imóveis (shopping centers): receita de aluguel, não varejo nem serviço ao consumidor em rede própria. |
| Financeiro / Exploração de Imóveis / Exploração de Imóveis | IGUATEMI S.A. | IGTI11 | 8672 | Locador de imóveis (shopping centers): receita de aluguel, não varejo nem serviço ao consumidor em rede própria. |
| Financeiro / Holdings Diversificadas / Holdings Diversificadas | SIMPAR S.A. | SIMH3 | 25003 | Holding diversificada; seus negócios entram individualmente (Movida). |
| Petróleo. Gás e Biocombustíveis / Petróleo. Gás e Biocombustíveis / Distribuição de Combustíveis | VIBRA ENERGIA S.A. | VBBR3 | 24295 | Distribuição atacadista de combustíveis. |
| Saúde / Comércio e Distribuição / Medicamentos e Outros Produtos | BLAU FARMACÊUTICA S.A. | BLAU3 | 24627 | Distribuição atacadista B2B ou fabricante (descrição B3); não varejo ao consumidor. |
| Saúde / Comércio e Distribuição / Medicamentos e Outros Produtos | CM HOSPITALAR S.A. | VVEO3 | 25682 | Distribuição atacadista B2B ou fabricante (descrição B3); não varejo ao consumidor. |
| Saúde / Comércio e Distribuição / Medicamentos e Outros Produtos | HYPERA S.A. | HYPE3 | 21431 | Distribuição atacadista B2B ou fabricante (descrição B3); não varejo ao consumidor. |
| Saúde / Comércio e Distribuição / Medicamentos e Outros Produtos | PROFARMA DISTRIB PROD FARMACEUTICOS S.A. | PFRM3 | 20346 | Distribuição atacadista B2B ou fabricante (descrição B3); não varejo ao consumidor. |
| Saúde / Medicamentos e Outros Produtos / Medicamentos e Outros Produtos | BIOMM S.A. | BIOM3 | 19305 | Fabricante farmacêutico/saúde animal. |
| Saúde / Medicamentos e Outros Produtos / Medicamentos e Outros Produtos | OUROFINO S.A. | OFSA3 | 23507 | Fabricante farmacêutico/saúde animal. |
| Tecnologia da Informação / Computadores e Equipamentos / Computadores e Equipamentos | INTELBRAS S.A. IND DE TELEC ELETRONICA BRASILEIRA | INTB3 | 25453 | Tecnologia (software, serviços digitais B2B, hardware); não varejo nem serviço ao consumidor em rede. |
| Tecnologia da Informação / Programas e Serviços / Programas e Serviços | INFRACOMMERCE CXAAS S.A. | IFCM3 | 25747 | Tecnologia (software, serviços digitais B2B, hardware); não varejo nem serviço ao consumidor em rede. |
| Tecnologia da Informação / Programas e Serviços / Programas e Serviços | LIVETECH DA BAHIA INDUSTRIA E COMERCIO S/A | WDCN3 | 25895 | Tecnologia (software, serviços digitais B2B, hardware); não varejo nem serviço ao consumidor em rede. |
| Tecnologia da Informação / Programas e Serviços / Programas e Serviços | QUALITY SOFTWARE S.A. | QUSW3 | 23302 | Tecnologia (software, serviços digitais B2B, hardware); não varejo nem serviço ao consumidor em rede. |

Outras exclusões prévias: Zamp (Categoria B no cadastro, fora do critério); Unidas Locações, Maestro Locadora, Madero e Mais Mu (Categoria A ativa, mas sem ação negociada em Bolsa no FCA 2026); Odontoprev, Petz e Mobly não constam como ativas na Categoria A do cadastro de 2026-11-16 (motivo não pesquisado). Das 201 companhias listadas em setores CVM candidatos, 91 não passaram pela consulta individual ao B3 (setores como construção civil, máquinas, petróleo, seguros e holdings sem setor, por manifestamente fora do critério) e não foram avaliadas uma a uma.

## 4. Importação estruturada (staging)

Script determinístico (diretório temporário), `nature: reported`, `extraction_method: structured_import`, `table_ref` = arquivo/linha/campo. FRE ano-ref 2024, 2025 e 2026 (empregados com data-base 31/12 do ano anterior: 2023, 2024, 2025; governança na data de recebimento da versão mais recente de cada ano-ref) e DFP 2023, 2024 e 2025 (consolidado; individual com perímetro `partial:` quando não há consolidado). Convenções do importador anterior: contagens como insumo, sem percentuais; sem nomes ou CPFs de pessoas físicas (verificado: zero CPFs); reapresentações (coluna comparativa do DFP seguinte) com `version_reason: restatement`.

Indicadores: G01, G02, G03, G07, G08, G09, G10, G17, G19, G26, S01, S07, S08, S09 e FIN-REVENUE, EBIT, NET-INCOME (total e atribuível), PRETAX-INCOME, INCOME-TAX, CASH (caixa e aplicações separados), GROSS-DEBT (circulante/não circulante separados), LEASE-LIABILITIES, TOTAL-EQUITY, CAPEX. Contas padrão do plano CVM; arrendamento e CAPEX são localizados por `DS_CONTA` (regra determinística, componentes separados e nunca somados); onde a regra não acha conta há nota de cobertura `indirect`.

## 5. Limitações

- Cadastro, FCA e B3 são fotografias de 2026-11-16; o universo de 2023 a 2025 pode ter tido outras companhias (sobrevivência).
- O serviço de dados da B3 não tem documentação nem termos de uso localizados: usado só para conferência pontual (ver `b3-listed-companies`).
- As descrições de atividade da B3 são autodeclaradas, às vezes truncadas ou vazias; tags `J` dependem do julgamento do research e devem ser revistas pelo `esg-specialist`.
- Comparabilidade ESG/financeira é limitada: hospitais, planos de saúde, educação e locadoras têm estruturas de capital e intensidade de ativos muito diferentes de academias; Smart Fit paga arrendamentos (IFRS 16) como varejistas, mas isso não é evidência de equivalência.
- Em recuperação judicial: Americanas, Casas Bahia, Pão de Açúcar (CBD), Toky e Othon; seus números são válidos como reportados, não como "normais".
- Dados estruturados do FRE não cobrem meio ambiente: o benchmark ambiental depende de relatórios (ver `b3_universe_sources.yaml`).
- Ingestão em Silver **pendente** (`seib-data ingest` não executado por instrução).
