# 03 — Pares exploratórios: avaliação de comparabilidade (Ciclo 2.1, lote .c9)

Autor: `research`, 2026-11-17, delegação do `architect`. Estado: **preliminar, não auditado**.
Universo **exploratório**: estas empresas não entram em ranking e este documento não propõe inclusão.
Registros novos: `data/staging/<entidade>/{documents,observations,coverage_notes}.c9.jsonl`
(`uv run seib-registry validate`: OK). Os excertos de todas as observações novas foram conferidos
mecanicamente contra o texto da página citada (0 divergências); as demais conferências do protocolo
(amostra de 10 valores reabertos) ficam para a auditoria.

Legenda das tabelas: **D** = valor publicado e registrado; **C** = não publicado como indicador, mas os
insumos estão registrados (cálculo pela plataforma); **P** = valor publicado só para perímetro parcial;
**—** = não publicado no documento lido. Exercício: Life Time, Xponential e Leejam = ano-calendário;
Fast Fitness Japan (FFJ) = exercício encerrado em março (2025 = abr/2024 a mar/2025).

## 1. Resumo

| Empresa | Modelo de negócio | Indicadores com dado (de 18) 2025 / 2024 | Parecer em uma linha |
|---|---|---|---|
| Life Time (US) | clubes próprios/arrendados premium de grande porte, com piscina, spa e café | 11 (9 D + 2 C) / 11 (9 D + 2 C; E31 só P) | comparável em social e governança; **não comparável** em energia, água, resíduos e emissões por unidade |
| Xponential (US) | franqueadora pura de estúdios boutique (3.097 estúdios, 1 próprio) | 5 / 5 (só governança) | **não comparável** em E e na maior parte de S; comparável apenas em governança do conselho |
| Leejam (SA) | clubes próprios com segregação por gênero em clima quente (239 centros) | 3 (+1 P) / 4; ESG quantitativo parou em 2023 | modelo de operação próxima da Smart Fit, mas **sem dado ESG novo** desde o relatório de 2023 |
| FFJ (JP) | master franqueada do Anytime Fitness no Japão (184 próprias, 1.010 franqueadas) | 7 (6 D + 1 C) / 7 (6 D + 1 C) | comparável em governança e igualdade de gênero; **não comparável** em E (só tCO2 médio por loja); empresa **excluída da bolsa em 2026-04-20** |

Achado transversal: **FFJ deixou de ser companhia aberta** (MBO, exclusão em 2026-04-20; fonte: lista
de exclusões da JPX, documento `79723cdd...` em `data/raw/jpx-tdnet/`). Não foi localizado yuho do
exercício encerrado em março de 2026, e a disclosure futura de ESG é incerta.

## 2. Life Time Group Holdings (`life-time`)

**Modelo.** Operadora de "athletic country clubs" nos EUA e Canadá: 189 centros no fim de 2025
(`CTX-CLUBS-TOTAL`), 179 em 2024; 18,3 milhões de pés quadrados (`CTX-FLOOR-AREA`), de modo que a unidade
média é de grande porte (ordem de 97 mil pés², cálculo de apoio, não registrado). 55 centros "owned"
(`CTX-CLUBS-OWNED`; a classificação dos demais não foi lida nesta rodada). Receita 2025 de US$ 2,995 bilhões. Amenidades de alto consumo de
água e energia (piscinas, spas, lavanderia, café), que o próprio relatório de 2025 cita
(pp.25 e 30). Sem franquias. Clima: múltiplas zonas, estresse hídrico no Sudoeste (p.30).

**Divulgação.** SEC (10-K, proxy, XBRL) mais Relatório ESG anual com apêndice SASB (p.46 do relatório de
2025). O `www.sec.gov` respondeu HTTP 403 ao cliente genérico; os proxies foram obtidos nas páginas de RI da
companhia (`ir.lifetime.life`, CloudFront), nos mesmos arquivos do filing.

| Indicador | 2025 | 2024 | Observação |
|---|---|---|---|
| E02 energia/academia | C | C | E01 3.820.195 GJ (perímetro não declarado) e nº de centros |
| E05 % renovável | D 1,35% | D 1,64% | SASB p.46; 39,71% de eletricidade da rede (sem indicador) |
| E16 Escopo 1+2 por aluno | C | C | E11/E12 + "center memberships" 822.380 (2025) e 812.062 (2024), 10-K; sem `CTX` de membros |
| E22 água/academia | — | — | só gráfico de intensidade e "50 milhões de galões gerenciados/dia" (volume de piscinas) |
| E30 resíduos/academia | — | — | apenas itens isolados (28 t de papelão; eventos >75%) |
| E31 reciclagem | — | P 51% | só 2 edifícios corporativos (Chanhassen) |
| E34 equip. reutilizados | — | — | qualitativo |
| S02 turnover | — | — | só variações relativas (2025: -2,4% novatos, -2,9% líderes) |
| S06 gender pay gap | — | — | sem ocorrência de pay equity/pay gap |
| S08 mulheres na liderança | D 53% (grupo) / 44% (corp.) | D 52% | |
| S17 TRIR | D 4,1 perm. / 2,48 sazonais | D 3,9 / 2,46 | base de horas não informada |
| S18 dias perdidos | D 4.446 (absoluto) | D 5.181 | dias absolutos, sem taxa |
| S30 NPS | — | — | NPS de colaboradores, só variação relativa; NPS de membros ausente |
| G01 independência | D 11 de 13 | D 9 de 12 | proxy pp.12 e 20 (2025); pp.11 e 18 (2024); composição na data do proxy |
| G03 mulheres no conselho | D 3 (inferido por "Ms.") | D 2 | proxy não publica estatística de gênero |
| G05 presença | D (todos >= 75%; 4 reuniões) | D (todos >= 75%; 6 reuniões) | agregada não publicada |
| G07 CEO/chair | D (mesma pessoa, Akradi) | D | linha existente; `independent lead director` (Danhakl) |
| G09 comitê de auditoria | D (4 membros, todos independentes) | D (3 membros, todos independentes) | |

**Parecer.** Comparável com as seis principais em **S08, S17 (com reservas de base de horas), G01, G03, G05,
G07, G09**; E05 comparável só como percentual. **Não comparável em E02, E16, E22, E30 e E31** por dois motivos
independentes: (1) a unidade premium de grande porte, com piscina, spa e restaurante, tem perfil de consumo de
água e energia por clube de outra ordem que o de clubes low-cost, de modo que a normalização por academia
mede o formato e não a gestão; (2) o perímetro de E01 e das emissões não é declarado de forma alinhada (E11/E12
2025 excluem Life Time Living, pré-abertura e eventos; E31 2024 cobre só o campus corporativo).

**O que precisaria ser verdade para considerar.** (a) Indicadores de E por m² ou por visita, como o próprio
relatório já usa em água (KGAL por 1.000 visitas), em vez de por academia; (b) consumo absoluto de água e
resíduos publicado; (c) perímetro de energia declarado; (d) decisão do usuário de que a intensidade por área
ou visita substitui a por academia para o grupo, em outra regra de pontuação.

## 3. Xponential Fitness (`xponential-fitness`)

**Modelo.** Franqueadora pura de marcas de estúdios boutique (pilates, yoga, barre, ciclismo etc.): 3.097
estúdios no fim de 2025 (2.606 na América do Norte e 491 internacionais), 2.896 em 2024; apenas **1 estúdio
próprio** (`CTX-CLUBS-OWNED`, 2025). Receita 2025 de US$ 314,9 milhões, contra vendas do sistema de US$ 1,746
bilhão (`CTX-SYSTEM-WIDE-SALES`, ajustadas). AUV de US$ 695 mil na América do Norte. Estúdios de pequeno porte operados por franqueados.

**Divulgação.** SEC (10-K, proxy). Sem relatório de sustentabilidade localizado. Existe fraqueza material de
controle interno declarada em exercícios anteriores (`CTX-ICFR-MATERIAL-WEAKNESS`) e reapresentação de 2023.

| Indicador | 2025 | 2024 | Observação |
|---|---|---|---|
| E02, E05, E16, E22, E30, E31, E34 | — | — | notas `not_available` existentes: 10-K lido, sem valor |
| S02, S06, S08, S17, S18, S30 | — | — | idem; só nº de empregados (corporativo ~340 em 2025) |
| G01 independência | D 3 de 5 | D 5 de 7 | proxy 2026 p.16; proxy 2025 p.17 |
| G03 mulheres no conselho | D 3 (inferido) | D 2 (inferido) | tratamento "Ms." |
| G05 presença | D (16 reuniões; todos >= 75%) | D (24 reuniões) | muitas reuniões especiais (12 e 20) |
| G07 CEO/chair | D (separados: Grabowski chair; Nuzzo CEO) | D | linhas existentes |
| G09 comitê de auditoria | D (3 membros, independentes) | D (4 membros, independentes) | |

**Parecer.** **Não comparável** com as seis principais em energia, emissões, água, resíduos e na maior parte
de S: a franqueadora não opera unidades (1 estúdio próprio), logo as métricas "por academia" e por aluno não
se aplicam ao perímetro que ela controla, e o consumo ocorre nos franqueados, fora do relatório. Comparável só
em **G01, G03, G05, G07 e G09**, com a ressalva de conselho pequeno (5 a 7 membros), de reuniões especiais
numerosas e de histórico de reapresentação.

**O que precisaria ser verdade.** Relatório que cubra o sistema de franquias (energia e emissões por
estúdio-franqueado), ou decisão do usuário de que franqueadora pura seja avaliada só em governança, S de
colaboradores corporativos e qualidade de controles, com pesos próprios.

## 4. Leejam Sports Company (`leejam-sports`)

**Modelo.** Operadora de clubes próprios (marca Fitness Time) na Arábia Saudita e nos Emirados: **239
centros** no fim de 2025 (223 em 2024), 468 mil membros (354 mil homens, 114 mil mulheres), contra 486 mil
em 2024; 40,1 milhões de visitas (apresentação Q4 2025, p.5, valores conferidos na imagem da página). Formatos:
175 "big box", 44 Xpress, 20 estúdios e academias; 165 centros masculinos e 74 femininos (segregação por
gênero). Camadas: premium 4, intermediária 171, low-cost 44 (apresentação, p.6). Clima quente (contexto, não
registrado). Receita 2025 de SAR 1,614 bilhão. Não é franquia.

**Divulgação.** Saudi Exchange/CMA: relatório anual com relatório do conselho (tabelas de presença e comitês),
demonstrações auditadas, apresentações trimestrais. O único relatório ESG localizado é o **inaugural, de
2023**: a página Result Center do site não lista relatório ESG de 2024 nem de 2025, e os relatórios anuais de
2024 e 2025 não trazem energia, emissões, água, resíduos, rotatividade ou diferença salarial na camada de
texto. Não foi localizado o Relatório de Governança separado.

| Indicador | 2025 | 2024 | Último valor (2023, relatório ESG) |
|---|---|---|---|
| E02 energia/academia | — | — | 969.475 kWh/centro (KSA+UAE, matriz exclui subsidiárias); 1.095.880 em 2022 |
| E05, E22, E30, E31, E34 | — | — | não publicados em 2023 (notas existentes) |
| E16 emissões por aluno | — | — | gráfico de 2023 ilegível/ambíguo (nota `under_investigation`); membros 468 mil / 486 mil são insumo |
| S02 turnover | — | — | 21% (2023); 27% (2022) |
| S06 pay gap | — | — | razão salarial 81% (2023); 79% (2022) |
| S08 mulheres na liderança | — | — | 12,5% sênior (2023) |
| S17, S18 | — | — | não publicados |
| S30 satisfação | — | — | 87% (2023); 2024 só texto qualitativo |
| G01 independência | D 3 de 7 | D 4 de 7 | relatório do conselho |
| G03 mulheres no conselho | — | D 1 | 2025: tabela só traz "Mr." e "Dr."; sem declaração, nota em investigação |
| G05 presença | D (todos 5/5) | D (todos 4/4) | |
| G07 CEO/chair | D | D | chair não executivo, CEO separado |
| G09 comitê de auditoria | P | — | Al-Kinani independente; dois membros externos sem independência declarada |

**Parecer.** Modelo de negócio **o mais próximo da Smart Fit** do grupo exploratório (operação própria de
grande volume, mercado emergente, clima quente, clubes grandes e pequenos), mas **sem dado ESG comparável de
2024 e 2025**: só governança (G01, G05, G07; G03 em 2024) e os valores de 2023. Não comparável em ESG
ambiental e de pessoas nos exercícios de interesse, por ausência de divulgação, o que não é desempenho ruim.
Governança tem peculiaridades: conselho de 7 membros com 3 independentes, dois conselheiros Al-Sagri e transações com partes relacionadas do
grupo Al-Sagri (relatório do conselho, p.43), e
segregação por gênero, que afeta S08 e S07.

**O que precisaria ser verdade.** Publicação de relatório ESG de 2024 e 2025 com perímetro declarado
(energia por centro, Escopo 1 e 2, rotatividade, pay gap) em padrão estável; e definição de equivalência
entre "centro" masculino e feminino, de áreas diferentes, para normalizar por academia.

## 5. Fast Fitness Japan (`fast-fitness-japan`)

**Modelo.** Master franqueada do Anytime Fitness no Japão: **1.194 clubes** em março de 2025 (184 próprios
via subsidiárias, 1.010 franqueados; 1.134 em março de 2024), receita de JPY 18.009 milhões. Clubes sem piscina nem spa (o próprio yuho destaca isso como razão de emissão relativamente baixa por m²).
Exercício encerrado em março.

**Divulgação.** EDINET: relatório de valores mobiliários (有価証券報告書) com seção de capital humano, mudança
climática (TCFD), governança e tabela de diferença salarial e gerentes mulheres. Não há relatório integrado
nem de sustentabilidade (a lista de documentos da companhia os marcava "em preparação"). Relatório de
governança (TSE) de 2025-06-03 existe, mas o link xj-storage retorna HTTP 404. Companhia excluída da bolsa em
2026-04-20 (MBO).

| Indicador | 2025 (mar/2025) | 2024 (mar/2024) | Observação |
|---|---|---|---|
| E02, E05, E22, E30, E31, E34 | — | — | só tCO2 médio por loja: 35,4 / 37,8 (42,0 em mar/2023; base 46,4 em mar/2021), como `CTX-GHG-INTENSITY-PER-CLUB`; perímetro de lojas incerto |
| E16 | — | — | emissão por loja, não por aluno |
| S02 turnover, S17, S18, S30 | — | — | tabela de KPI (p.24) é imagem, lida: só metas |
| S06 pay gap | D 81,0 / 73,3 / 95,4 (todos / regulares / não regulares) | D 90,1 / 85,6 / 98,5 | só a controladora; razão salarial mulher/homem |
| S08 mulheres gerentes | D 7,1% | D 12,5% | só a controladora; queda relevante |
| G01 independência | D 7 externos | D 7 externos | de 9 diretores |
| G03 mulheres no conselho | D 22,2% | D 22,2% | |
| G05 presença | C | C | presença por diretor publicada, não agregada |
| G07 CEO/chair | D (ambíguo) | D (ambíguo) | chair (大熊) é o fundador e acionista controlador; presidente-executivo é outra pessoa |
| G09 comitê de auditoria | D 5 de 5 externos | D 5 de 5 externos | 監査等委員会 (conselho com comitê de supervisão) |

**Parecer.** Comparável com as seis principais em **S06, S08, G01, G03, G05 (calculável), G07, G09**, com a
ressalva de que S06/S08 cobrem só a controladora (cerca de 270 funcionários, 7,1% de mulheres gerentes) e G09
segue modelo japonês, em que o comitê de auditoria é parte do conselho. **Não comparável em energia, água,
resíduos, emissões absolutas, S02, S17, S18 e S30**: o grupo é principalmente franqueador de clubes pequenos e
só publica uma média de tCO2 por loja, sem totais, sem membros e sem energia. Pior, a empresa **deixou de ser
listada**, o que reduz a probabilidade de disclosure futura.

**O que precisaria ser verdade.** Relatório que abra energia, emissões e membros por clube e diga se os
franqueados entram no perímetro; ou decisão do usuário de usar `CTX-GHG-INTENSITY-PER-CLUB` apenas como
informação de contexto. Também seria necessário confirmar se a companhia segue filer na EDINET após a exclusão.

## 6. Documentos novos baixados (8, todos públicos, sem login)

| Entidade | Documento | `source_id` | Arquivo (em `data/raw/`) |
|---|---|---|---|
| life-time | Proxy 2026 (PDF), FY2025 | sec-edgar-apis | `sec-edgar-apis/a4/a43f0e2b...pdf` |
| life-time | Proxy 2026 (HTML, mesmo filing) | sec-edgar-apis | `sec-edgar-apis/e5/e5107202...htm` |
| life-time | Proxy 2025, FY2024 | sec-edgar-apis | `sec-edgar-apis/2c/2c82a768...pdf` |
| xponential-fitness | Proxy 2026, FY2025 | sec-edgar-apis | `sec-edgar-apis/2a/2afa693a...pdf` |
| xponential-fitness | Proxy 2025, FY2024 | sec-edgar-apis | `sec-edgar-apis/cf/cf2ef26d...pdf` |
| leejam-sports | Apresentação Q4/FY2025 | leejam-investor-relations | `leejam-investor-relations/56/560ead5c...pdf` |
| leejam-sports | Apresentação FY2024 | leejam-investor-relations | `leejam-investor-relations/3d/3ddd4a6e...pdf` |
| fast-fitness-japan | Lista JPX de exclusões (página) | jpx-tdnet | `jpx-tdnet/79/79723cdd...html` |

Todos os `source_id` já existiam no registry; nenhuma fonte nova foi cadastrada.
O arquivo `Leejam-Report-_A4_v20_English.pdf`, baixado novamente, é o mesmo relatório ESG de 2023 já
armazenado (hash idêntico `5ff0db5e...`), logo não gerou documento novo.

## 7. O que não foi acessado ou não pôde ser verificado

- `www.sec.gov/Archives` (HTTP 403 ao cliente genérico; contornado só com os PDFs oficiais de RI).
- Links `contents.xj-storage.jp` da FFJ (relatório de governança de 2025-06-03, avisos de TOB e de exclusão,
  assembleia extraordinária): HTTP 404. A exclusão foi confirmada na página da JPX.
- Yuho do exercício encerrado em março de 2026 da FFJ: não localizado.
- Relatórios ESG 2024 e 2025 da Leejam: não localizados (e provavelmente inexistentes: o IR não os lista).
- Relatório de Governança separado da Leejam e documentos Tadawul/CMA: não consultados na fonte.
- Camada de texto de PDFs gráficos (Life Time ESG): lida por busca de texto; gráficos de intensidade não
  são legíveis, de modo que valores só presentes em gráfico podem ter ficado de fora.
- Gênero dos conselheiros: inferido por tratamento (Ms./Mr.); nenhum proxy publica estatística, o que fica
  sinalizado em `comparability_flags`.
- Indicador de **membros** não tem `CTX` no registry (`fin_ctx_metrics_v1.yaml`); os valores estão apenas nas
  notas de cobertura de E16 (Life Time e Leejam).
