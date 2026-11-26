# 05 — Derivações do Ciclo 2.1 e tabela harmonizada v0.7

Autor: `esg-specialist`, 2026-11-17, por delegação do `architect`. Estado: **PRELIMINAR, v0.7 candidata, corrigida
após a auditoria independente** ([`docs/audits/2026-11-17-auditoria-v0.7-ciclo-2.1.md`](../audits/2026-11-17-auditoria-v0.7-ciclo-2.1.md));
a correção ainda não foi reauditada nem promovida.
Mandato do usuário: preencher o máximo de dados defensáveis; valores calculados e estimados marcados como tais.
Regras mantidas: ≥ 4 pares para ranking, 3 = descritivo, pilar ≥ 50 %, ausência nunca vira zero, proxy com id
próprio fora da nota, regra única por indicador (exceções só para limites com posição robusta, ou por decisão
explícita do usuário, marcadas na linha).

Arquivos:

- Regras: [`config/derivations_esg_v1.yaml`](../../config/derivations_esg_v1.yaml). Na correção: 5 regras novas
  `DRV-E16H-*` (E16 harmonizado) e `DRV-S02-BASICFIT-2025` passa a 1.1.0 (achado X-10). Nenhuma regra removida.
- Métricas de Silver para os proxies: [`registry/indicators/metrics/esg_proxy_metrics_v1.yaml`](../../registry/indicators/metrics/esg_proxy_metrics_v1.yaml).
- Proxies: [`config/scoring/proxy_metrics_v0.4.yaml`](../../config/scoring/proxy_metrics_v0.4.yaml) — 21 proxies, todos
  no formato exigido pelo usuário (X-14); novo `PX-E16-S1FULL`.
- Tabela: [`config/scoring/harmonized_inputs_v0.7.yaml`](../../config/scoring/harmonized_inputs_v0.7.yaml); mudanças da
  correção listadas no topo do cabeçalho do arquivo.
- Parâmetros: [`config/scoring/pilot_v0.7.yaml`](../../config/scoring/pilot_v0.7.yaml) (mantido pelo `architect`; aceita
  `estimated` só com marca `ESTIMATIVA` na linha).
- Silver: commit de derivação da correção `20261117T204621704985Z-derive-e92378` (6 versões novas: 5 originais
  E16H e 1 recálculo de S02 Basic-Fit 2025; reexecução: 0 novas, 76 sem mudança, 1 desabilitada). Backup verificado
  antes do cálculo: `C:\dev\ESG_CFA_backups\2026-11-17_pre-derive3\` (464 arquivos, SHA-256 idênticos,
  `SHA256SUMS.txt`), feito depois dos dois eventos de verificação do Escopo 2 da SATS (`...-verify-ac0977` e
  `...-verify-8ed8b7`). Derivação original do ciclo: `20261117T184143692971Z-derive-e6f86f` (backup `..._pre-derive2`).

## 0. Correção pós-auditoria: o que mudou

| Achado | Decisão | Aplicação |
|---|---|---|
| X-01 (crítico) | `architect`: harmonizar E16 = (Escopo 1 de energia + Escopo 2 location) ÷ membros | Regras `DRV-E16H-*`; linhas E16 2025 apontam as versões novas; marca nos anos anteriores; Basic-Fit 2024 e Leejam 2023 saem (§3); Escopo 1 completo vira proxy `PX-E16-S1FULL` (fugitivas visíveis) |
| X-02 | **usuário** (2026-11-17, "pode manter smartfit com renovavel"): manter o E05 da Smart Fit 2025 na nota | `use` com a marca "LIMITE SUPERIOR — posição NÃO demonstrada como robusta (auditoria X-02); mantido na nota por decisão do usuário em 2026-11-17" e os riscos nos dois sentidos; cenário sem a Smart Fit documentado (§7.2) |
| X-06 | retirar S06 Smart Fit 2025 | `exclude/not_comparable`, valor 5,96 % exibido como dado; `perimeter_note` corrigido |
| X-07 | G01 SATS 7/7 provisório mantido | primeira flag de 2024 e 2025 já começa com `PROVISÓRIO` (conferido) |
| X-08 | denominador Smart Fit | mantido 1.595 mil (sem observação inequívoca da parcela Bio Ritmo/Nation própria no Brasil); marca `LIMITE SUPERIOR` com o extremo 1.648 mil |
| X-10 | S02 Basic-Fit 2025 com quadro sem Clever Fit | regra 1.1.0: 4.309 ÷ 9.084 = **47,44 %** (era 45,68 %); 2024 conferido (sem Clever Fit) |
| X-11 | S02 SATS 2024 | flag `QUEBRA DE SÉRIE` |
| X-13 | documentação | este documento e o cabeçalho da tabela |
| X-14 | proxies | todos os campos preenchidos; `unknown` com motivo onde o dado não existe |
| X-15 | conflito do Escopo 2 da SATS | resolvido em Silver pelo `architect` (3.287 confirmed, 3.274 rejected); a regra nova usa a chave natural, sem insumo fixado |
| X-18 | E02 Smart Fit | flags "inauguradas até novembro" (viés a favor) e "teto de combustível extrapola o Brasil" |
| Marcação | prefixos padronizados | ver §2.1 |

## 1. Derivações gravadas em Silver (Parte A)

Natureza `calculated` = conta sobre valores publicados; `estimated` = conta com hipótese declarada. Valores em
unidade normalizada. "Uso" diz onde o valor aparece na v0.7 corrigida.

### 1.1 Indicadores pontuáveis

| Regra | Fórmula e insumos | Valor | Natureza | Uso na v0.7 |
|---|---|---|---|---|
| DRV-E02-SMARTFIT-2023 / 2024 / 2025 | energia medida ÷ academias do perímetro medido (836 / 993 / 1.206) | 231,18 / 225,59 / 228,57 MWh/acad. | calculated | E02 `use`, `LIMITE INFERIOR` (posição robusta) |
| DRV-E05-SMARTFIT-2025 | 82.995 ÷ 275.660 MWh × 100 (RS 2025 p.41) | 30,11 % | calculated | E05 2025 `use`, `LIMITE SUPERIOR` com posição **não** demonstrada, por decisão do usuário (X-02) |
| DRV-E05-SMARTFIT-2024 | 79.827 ÷ 224.009 MWh × 100 | 35,64 % | calculated | E05 2024 `exclude` (posição não robusta) |
| DRV-E05-TGG-2025 | ~92 % × eletricidade ÷ energia total | 76,17 % | estimated | E05 2025 `use`, `ESTIMATIVA` (robusta: 75,3 % a 77,0 %) |
| DRV-E05-SATS / BASICFIT 2024–2025 | renovável ÷ E01 total (mix .c9) | conferência | calculated | usado o publicado |
| **DRV-E16H-SMARTFIT-2025** | (estacionária 4.952,27 + móvel 3,77 + Escopo 2 5.634,25) ÷ 1.595 mil × 1000 | **6,64** kgCO2e/aluno | calculated | E16 2025 `use`, `LIMITE SUPERIOR` |
| **DRV-E16H-BASICFIT-2025-UPPER / -LOWER** | (6.851 + 23.216) ÷ 4,82 mi; só 23.216 ÷ 4,82 mi | **6,24** (teto) / **4,82** (piso) | calculated | E16 2025 `use` com o teto, `LIMITE SUPERIOR` |
| **DRV-E16H-SATS-2025** | (139 + 3.287) ÷ 755 mil × 1000 | **4,54** | calculated | E16 2025 `use` |
| **DRV-E16H-TGG-2025** | (1.554 + 8.040) ÷ 923 mil × 1000 | **10,39** | calculated | E16 2025 `use` |
| DRV-E16-SATS / BASICFIT / SMARTFIT-2025 (Escopo 1 completo) | (E11 total + E12) ÷ alunos × 1000 | 4,54 / 6,24 / 15,27 | calculated | proxy `PX-E16-S1FULL` (fora da nota) |
| DRV-S06-SMARTFIT-2025-WAVG | (4,3 × 944 + 7,2 × 1.264) ÷ 2.208 | 5,96 % | estimated | S06 `exclude/not_comparable` (X-06), exibido como dado |
| DRV-S02-* (BF, SATS, SF 2024–2025) | saídas ÷ quadro de 31/12 × 100; BF 2025 1.1.0 sem Clever Fit | ver §4 | calculated | S02 `use` (descritivo, 3 pares) |
| DRV-G01-SATS-2025 / 2024-ALLDECL | numerador = CTX-BOARD-SIZE (7), coberto pela declaração "all members ... independent" | 7 | calculated | G01 `use`, 7 ÷ 7 `PROVISÓRIO` |

Smart Fit, fugitivas: 13.758,37 tCO2e, 56,5 % do Escopo 1+2 publicado (RS 2025 p.37). Saem do E16 harmonizado e
aparecem em `PX-E16-S1FULL` (15,27 kgCO2e/aluno, dos quais 8,63 de fugitivas) e nas flags da linha E16, com a marca
de que os pares não as reportam (SATS, The Gym Group) ou não as separam (Basic-Fit).

### 1.2 Contexto (não pontuam; ficam em Silver)

| Regra | Fórmula | Valores 2024 → 2025 |
|---|---|---|
| E03 TGG / SATS / BF | E01 ÷ média de alunos (fim do ano anterior + fim do ano) × 1000, kWh/aluno | TGG 60,4 → 59,3; SATS 138,5 → 127,4; BF 64,4 → 65,8 (BF 2025: energia com 39 Clever Fit, memberships sem) |
| E10 (5 empresas) | (E01ₜ ÷ E01ₜ₋₁ − 1) × 100 | TGG +0,5 → +2,4; SATS +14,4 → −6,5; BF — → +15,0; PF (próprias) +11,6 → +11,6; SF +15,9 → +23,1 (perímetro medido mudou 836 → 993 → 1.206) |
| E17 (4 empresas) | ((E11 + E12 loc.)ₜ ÷ (…)ₜ₋₁ − 1) × 100 | TGG +1,2 → −10,5; SATS −13,5 → −12,6; BF — → +0,9; PF (próprias) +6,9 → +8,9 (Escopo 1 completo) |
| E15 TGG / PF | (E11 + E12 loc.) ÷ receita × 10⁶, moeda própria | TGG 47,4 → 39,2 tCO2e/mi GBP; PF 74,5 → 74,6 tCO2e/mi USD (só contexto: moedas diferentes) |
| S07 (4 empresas) | mulheres ÷ quadro da mesma fonte × 100 | SF 43,0 → 43,6 (BR); BF 48,8 → 48,4; TGG 31,4 → 33,1; SATS 70,2 → 70,4 |
| DRV-S03-VIVA-WGEA-2026 | (72 + 21 + 544) ÷ 2.256 × 100 | 28,24 % (abr/2025–mar/2026), LIMITE INFERIOR do turnover |

**S03 em vez de um proxy de S02.** O dicionário já tem S03 (desligamentos voluntários ÷ headcount). Os 637 pedidos de
demissão da Viva são o numerador de S03; gravei como S03 calculado, com marca de limite inferior de S02.

### 1.3 Proxies (ids próprios, fora da nota)

| Proxy | Empresa: valor 2024 → 2025 | Natureza | Linha na v0.7 |
|---|---|---|---|
| PX-E03-DENS | Smart Fit 81,5 → 91,1 kWh/aluno | estimated | `exclude/estimated`, exibido como dado |
| PX-E16-PERCLUB | PF 140,4 → 143,2; TGG 44,8 → 38,0; BF 20,0 → 18,3; SATS 14,3 → 12,6 tCO2e/academia | calculated | `use` (bloco de proxies) |
| PX-E16-MEMBEST | PF 18,7 → 19,4 kgCO2e/aluno | estimated | `exclude/estimated` |
| **PX-E16-S1FULL** (novo) | 2025: SF 15,27; BF 6,24; SATS 4,54; TGG 10,39 kgCO2e/aluno (Escopo 1 completo) | calculated | `use` (bloco de proxies) |
| PX-S35-CFATCOUNT | Smart Fit 0 (2024, 2025) | reported | `exclude/in_conflict` (§5) |
| PX-G05-FLOOR75 | Life Time, Xponential 2024–2025 (piso de 75 %) | reported | `use` (exploratórias) |
| PX-E16-PERCLUB | Fast Fitness Japan 37,8 / 35,4 tCO2 por loja | reported | `exclude/not_comparable` |

**Não criado:** Escopo 2 location estimado por fator de rede (nenhum valor de fator do SIN está no projeto) e
PX-E02-ELECPERCLUB (repetiria o E02 da Smart Fit).

## 2. Decisões aplicadas na tabela v0.7 (estado final)

| # | Decisão | Aplicação | Resultado |
|---|---|---|---|
| 1 | Derivado com perímetro casado entra na nota | Linhas apontam a versão derivada (`derivation: none`) | E02 SF, E05 SF 2025, E16 SATS/BF/SF/TGG 2025, S02 ×6 |
| 2 | Limite/estimativa só com posição robusta | Teste nos extremos (§3) | E05 SF 2024 fora; E16 BF 2024 e Leejam 2023 fora; **exceção: E05 SF 2025, mantido por decisão do usuário sem robustez demonstrada** |
| 3 | G01 SATS 7 de 7, PROVISÓRIO (usuário) | `percent_of_count` com CTX-BOARD-SIZE | SATS 1ª em G01 2024 e 2025; leitura estrita (5/7) na auditoria |
| 4 | E16 SATS 2025 | conflito resolvido em Silver; regra E16H pela chave natural | entra sem marca de provisório |
| 5 | S06 Viva 2025 | bloqueado pelo motor (defasagem de 9 meses > 6) | `exclude/not_comparable` |
| 6 | S02 com definição uniforme | BF, SATS, SF com saídas ÷ quadro final; BF 2025 sem Clever Fit; SATS 2024 com quebra de série | 3 pares: descritivo |
| 7 | G05 permanece | não tocado | — |
| 8 | Achados do diagnóstico | S35 SF `in_conflict`; S35 PF `not_comparable` | §5 |
| 9 | E16 harmonizado (X-01) | Escopo 1 de energia + Escopo 2 location | SATS 1ª, BF 2ª, **SF 3ª**, TGG 4ª |
| 10 | E05 TGG 2025 como estimativa | `use` com `ESTIMATIVA` (motor exige a marca) | TGG 1ª no E05 |
| 11 | S06 SF 2025 fora (X-06) | `exclude/not_comparable` | S06 2025 com 2 pares (só dado) |

### 2.1 Linhas `use` com prefixo de marcação (estado final)

| Linha | Prefixo |
|---|---|
| E02 Smart Fit 2023, 2024, 2025 | `LIMITE INFERIOR` |
| E02 Basic-Fit 2025 | `PERÍMETRO APROXIMADO` (ressalva W-9 Clever Fit já existente; padronizada) |
| E05 Smart Fit 2025 | `LIMITE SUPERIOR` (posição não demonstrada; decisão do usuário) |
| E05 The Gym Group 2025 | `ESTIMATIVA` |
| E16 Basic-Fit 2025 | `LIMITE SUPERIOR` (com `PERÍMETRO APROXIMADO` no mesmo texto) |
| E16 Smart Fit 2025 | `LIMITE SUPERIOR` |
| G01 SATS 2024, 2025 | `PROVISÓRIO` |
| G09 Smart Fit 2024, 2025 | `LIMITE INFERIOR` |

E16 SATS 2025 não leva prefixo: o insumo deixou de ser fixado sobre conflito (resolvido em Silver).

## 3. Testes de robustez (contas)

### 3.1 E16 2025 harmonizado (Escopo 1 de energia + Escopo 2 location; menor é melhor)

| Empresa | Extremo baixo | Extremo alto | Base do intervalo |
|---|---|---|---|
| SATS | 4,52 (Escopo 2 = 3.274, rejeitado) | 4,54 | Escopo 1 já é só frota |
| Basic-Fit | 4,82 (só Escopo 2; com −1 % pelo efeito Clever Fit: 4,77) | 6,24 (Escopo 1 com refrigerantes) | refrigerantes não separados (AR2025 p.43) |
| Smart Fit | 6,43 (÷ 1.648 mil, com Bio Ritmo/Nation próprias) | 6,64 (÷ 1.595 mil) | X-08 |
| The Gym Group | 8,71 (só Escopo 2) | 10,39 (como publicado) | "Scope 1 (Gas)"; exclusão de refrigerantes é hipótese |

Ordem nos extremos: SATS (≤ 4,54) < Basic-Fit (4,77–6,24) < Smart Fit (6,43–6,64) < The Gym Group (8,71–10,39).
Folgas mínimas: 0,23 (SATS × piso BF), 0,19 (teto BF × SF com 1.648 mil), 2,07 (SF × TGG). **Todas as posições são
robustas**; as quatro linhas ficam `use`. Ressalvas: (a) o método do Escopo 2 da Smart Fit não é declarado; se 5.634,25
fosse market-based, o location seria maior e a Smart Fit continuaria 3ª salvo se o market-based fosse menos de 48,5 %
do location (Escopo 2 location > 11.616 tCO2e); (b) o denominador de 5,8 mi da Basic-Fit (com franquias Clever Fit,
cujas emissões estão no Escopo 3) não é do mesmo perímetro e foi descartado como extremo.

Anos anteriores, pela regra única: SATS e The Gym Group 2022–2024 já estão no conceito (marca adicionada). Basic-Fit
2024: teto 7,01, piso 4,94, SATS 5,35 no meio → posição não robusta → `exclude/not_comparable` (2024 já era
descritivo). Leejam 2023: Escopo 1 basicamente refrigerantes, sem combustão declarada → `exclude/not_comparable`
(rede só posicionada; sem efeito em nota).

### 3.2 E02 e E05 da Smart Fit

Extremos de combustível (RS 2025 p.37, Escopo 1 estacionário Brasil 4.952,27 tCO2e; menor fator fóssil usual, gás
natural 56,1 tCO2/TJ, IPCC 2006): energia máxima 24.521 MWh; (a) ÷ ~723 academias próprias no Brasil = 33,9
MWh/academia; (b) ÷ 497 (parte brasileira estimada das 1.206) = 49,4 MWh/academia.

| Teste | Extremo baixo | Extremo alto | Pares vizinhos | Posição | Decisão |
|---|---|---|---|---|---|
| E02 SF 2025 | 228,57 | 304,9 | TGG 213,07; SATS 347,70 | 3ª de 5 nos dois; para passar a SATS seriam precisos ~88 MWh/academia | `use`, `LIMITE INFERIOR` + X-18 |
| E02 SF 2024 | 225,59 | 298,6 | TGG 219,89; SATS 369,91 | 3ª de 5 | `use`, `LIMITE INFERIOR` |
| E02 SF 2023 | 231,18 | 280,6 | TGG 226,35; SATS 321,66 | 2ª de 4 | `use`, `LIMITE INFERIOR` |
| E05 SF 2025 | 24,76 % (b); 26,22 % (a) | 30,11 % (teto) | SATS 24,39 % | 2ª de 5 no teto; **piso não demonstrado** (X-02) | `use` por decisão do usuário |
| E05 SF 2024 | 29,24 % | 35,64 % | Basic-Fit 31,0 % | 1ª no teto, 2ª nos pisos | `exclude/not_comparable` |
| E05 TGG 2025 | 75,34 % | 77,00 % | SF 30,11 % | 1ª de 5 em todos | `use`, `ESTIMATIVA` |
| S06 SF 2025 | 4,3 % | 7,2 % | BF 2,90 %; TGG 9,40 % | — | `exclude/not_comparable` (X-06: amostra não representativa) |

**E05 Smart Fit 2025 — decisão do usuário e objeção da auditoria, lado a lado.**

| Decisão do usuário (2026-11-17) | Objeção da auditoria (X-02) |
|---|---|
| "pode manter smartfit com renovavel": o E05 da Smart Fit 2025 fica na nota, marcado `LIMITE SUPERIOR` com posição não demonstrada | O combustível só é conhecido no Brasil, mas as 1.206 academias medidas estão em 9 países; bastam ~53,6 MWh de combustível por academia para a Smart Fit cair abaixo da SATS (intensidade derivada do Brasil: 33,9 a 49,4); folga de 0,37 p.p. no extremo (b) não demonstrada |
| Em sentido contrário (registrado na linha): a Smart Fit conta só o renovável contratado, enquanto Basic-Fit e SATS seguem ESRS E1-5, que tende a dar percentuais maiores; o viés não tem sentido único | Recomendação: `exclude/not_comparable`, ou decisão explícita do usuário registrando o risco (o que foi feito) |
| Efeito: Smart Fit com pilar E (47,92) | Sem a linha: Smart Fit sem pilar E (37,5 % de cobertura) — §7.2 |

## 4. Pares por indicador (estado final da execução temporária)

| Indicador | 2023 | 2024 | 2025 | Estado 2025 |
|---|---|---|---|---|
| E02 | 4 | 5 | 5 | ranking |
| E05 | 2 | 3 | **5** (TGG estimado, SF por decisão do usuário) | ranking |
| E16 | 2 | **2** (BF 2024 fora) | 4 | ranking (harmonizado) |
| S02 | 0 | 3 | 3 | descritivo |
| S06 | 1 | 2 | **2** (SF e Viva fora) | só dado |
| G01 / G03 / G09 | 5 / 4 / 3 | 6 / 6 / 6 | 6 / 6 / 6 | ranking |
| G05 | 2 | 3 | 4 | ranking |
| G07 | 3 | 5 (empate) | 6 (empate) | retirado |

Valores 2025 nos indicadores que mudaram (posição / nota):

- E02: BF 181,29 (1ª/100); TGG 213,07 (2ª/75); **SF 228,57 (3ª/50)**; SATS 347,70 (4ª/25); PF 494,22 (5ª/0).
- E05: TGG 76,17 (1ª/100); **SF 30,11 (2ª/75)**; SATS 24,39 (3ª/50); BF 22,0 (4ª/25); PF 0,62 (5ª/0).
- E16: SATS 4,54 (1ª/100); BF 6,24 (2ª/66,7); **SF 6,64 (3ª/33,3)**; TGG 10,39 (4ª/0).
- S02 (descritivo): 2024 SATS 19,75 (quebra de série); SF 42,42; BF 55,97. 2025 SATS 23,32; SF 41,02; BF 47,44.
- G01 2025: SATS 100 (provisório); BF 83,3; PF 80; Viva 75; TGG 50; SF 37,5.

## 5. Achados do diagnóstico

- **S35 Smart Fit.** RS 2025 (p.26) e RS 2024 declaram 0 fatalidade de clientes; `_controversies` registra mortes de
  clientes em unidades Smart Fit (smartfit-2024-002, smartfit-2025-004, smartfit-2025-005). Linhas S35 e
  PX-S35-CFATCOUNT de 2024 e 2025 `in_conflict`, sem escolha.
- **S35 Planet Fitness.** Denominador "per million customers": `exclude/not_comparable`.
- **E37 Planet Fitness** e **SBTi "SATS Ltd."**: sem linha na tabela; reclassificação de E37 em Silver é do `data-engineer`.

## 6. O que ficou fora, exceções e divergências

1. **E05 Smart Fit 2025 na nota sem robustez demonstrada** (decisão do usuário, §3.2). É a única linha `use` cuja
   posição não passou no teste; a marca diz isso.
2. **S06 Smart Fit 2025 fora** (X-06): dois estabelecimentos, ~21 % do quadro, vínculo da raiz 58.410.341 não
   conferido, mediana 0,0 % anômala. Valor 5,96 % exibido como dado.
3. **S06 Viva 2025** bloqueado por `fiscal_offset_exclude_months: 6` (período WGEA termina em 31/03/2025).
4. **E02 Smart Fit: exceção à regra única** (contagem de fim, não média R-6), aceita porque a posição é robusta;
   o extremo alto extrapola ao exterior a intensidade de combustível do Brasil (X-18).
5. **E16 harmonizado**: o conceito mudou para todos os anos; Basic-Fit 2024 e Leejam 2023 saíram por isso.
6. **G01 SATS 7/7 PROVISÓRIO**: inconsistente com a regra V-3 das demais e com a SATS 2023 (60 %).
7. **Recusados:** Escopo 2 por fator de rede; E16 SF 2024 (sem inventário de 2024); E05 TGG 2024; E31 novo; S08 pelo
   FRE; E15 entre empresas.

## 7. Execução temporária (PRELIMINAR, não auditada)

Comando: `uv run seib-score --config config/scoring/pilot_v0.7.yaml --export-dir <scratch>/exp --data-dir
<scratch>/data --no-silver` sobre cópia de `data/silver` (commit `20261117T204621704985Z-derive-e92378`) e
`data/staging`. Código 0. `dropped_rows`: só os 8 avisos do catálogo de risco (os mesmos da v0.6); nenhuma linha
`use` descartada.

### 7.1 Resultado oficial (E05 com a Smart Fit, decisão do usuário)

Pilares 2025 (grupo `fitness_core`; nota e cobertura ponderada):

| Empresa | E 2025 | S 2025 | G 2025 |
|---|---|---|---|
| Basic-Fit | 64,58 (50 %) | insuf. (0 %) | 62,50 (80 %) |
| Planet Fitness | insuf. (25 %) | insuf. (0 %) | 70,00 (60 %) |
| SATS | 68,75 (50 %) | insuf. (0 %) | 75,83 (80 %) |
| Smart Fit | **47,92 (50 %)** | insuf. (0 %) | 3,33 (60 %) |
| The Gym Group | 43,75 (50 %) | insuf. (0 %) | 30,00 (80 %) |
| Viva Leisure | insuf. (0 %) | insuf. (0 %) | 51,67 (80 %) |

Smart Fit E = (E02 50 × 12,5 + E05 75 × 12,5 + E16 33,3 × 25) ÷ 50. 2024: pilar E insuficiente para todas
(12,5 %); G 2024: SATS 83,33; PF 73,33; Viva 53,33; BF 50,0; TGG 36,67; SF 3,33. Pilar S: 0 % para todas.
Desempenho ESG consolidado: nenhuma empresa (pilar S insuficiente).

**Fragilidade (X-03):** o pilar E de todas fecha exatamente em 50 % e o E16 tem exatamente 4 pares; qualquer
exclusão em E02, E05 ou E16 derruba o pilar de quem a sofre (e a de um par do E16 derruba todos).

### 7.2 Cenário alternativo (sem o E05 da Smart Fit, recomendação da auditoria)

Mesma cópia, tabela com E05 SF 2025 `exclude` (`--harmonized` temporário). E05 2025 com 4 pares (TGG 100; SATS
66,7; BF 33,3; PF 0).

| Empresa | E 2025 |
|---|---|
| Basic-Fit | 66,67 |
| SATS | 72,92 |
| The Gym Group | 43,75 |
| Smart Fit | **insuficiente (37,5 %)** |
| Planet Fitness | insuficiente (25 %) |

## 8. Pendências

1. Reauditoria da correção (E16 harmonizado, E05 SF por decisão do usuário, S06 SF fora, proxies).
2. Coleta: parcela das academias próprias de outras marcas (Bio Ritmo/Nation) na base de clientes do Brasil em
   31/12/2025, com perímetro inequívoco (release 4T25 p.11, 53 mil segundo a auditoria) — fecharia o E16 da Smart Fit
   em ~6,43; método do Escopo 2 da Smart Fit; parcela de refrigerantes do Escopo 1 da Basic-Fit (AR2025 p.43).
3. `architect`: E02 Basic-Fit 2024/2025 têm parcela de energia estimada pela própria empresa (27 % da eletricidade e
   31–32 % do gás pela mediana por m²); não recebeu prefixo `ESTIMATIVA` (não está na lista da auditoria e não aciona
   V-14); decidir se recebe.
4. `data-engineer`: reclassificar E37 da Planet Fitness e S15 → PX-S35-CFATRATE da The Gym Group em Silver; permitir id
   `PX-` no registry (hoje `CTX-PX-`).
5. Coleta: contagens numéricas do comitê de auditoria de Life Time e Xponential (G09 só texto).
