# Relatório do Ciclo 2.1 — recuperação e expansão da coleta de indicadores

Data: 2026-11-17. Resultado **preliminar**. Motor `seib.scoring@0.7.0`, configuração
`config/scoring/pilot_v0.7.yaml`. Saídas em `exports/ciclo2/` (v0.6 arquivada em
`exports/ciclo2/_v0.6/`). Nada commitado: o último commit é `cad5e49`.

## 1. Resultado

Universo principal (seis redes de academias), exercício 2025.

**Pilar Ambiental** (novo neste ciclo; cobertura de exatamente 50%: E02, E05 e E16)

| Empresa | Nota | E02 energia por academia | E05 energia renovável | E16 emissões por aluno |
|---|---|---|---|---|
| SATS | 68,8 | 347,7 MWh (4ª) | 24,4% (3ª) | 4,54 kg (1ª) |
| Basic-Fit | 64,6 | 181,3 MWh (1ª) | 22,0% (4ª) | 6,24 kg (2ª) [limite superior] |
| Smart Fit | 47,9 | 228,6 MWh (3ª) [limite inferior] | 30,1% (2ª) [limite superior] | 6,64 kg (3ª) [limite superior] |
| The Gym Group | 43,8 | 213,1 MWh (2ª) | 76,2% (1ª) [estimativa] | 10,39 kg (4ª) |
| Planet Fitness | sem nota (25%) | 494,2 MWh (5ª) | 0,6% (5ª) | não comparável |
| Viva Leisure | sem nota (0%) | não divulga | não divulga | não divulga |

**Pilar de Governança**

| Empresa | 2024 | 2025 |
|---|---|---|
| SATS | 83,3 | 75,8 |
| Planet Fitness | 73,3 | 70,0 |
| Basic-Fit | 50,0 | 62,5 |
| Viva Leisure | 53,3 | 51,7 |
| The Gym Group | 36,7 | 30,0 |
| Smart Fit | 3,3 | 3,3 |

G01 da SATS em 7 de 7, **provisório** por decisão do usuário (leitura estrita: 5 de 7, que
devolve SATS 60,8 e Planet Fitness 76,7 em 2025).

**Pilar Social:** insuficiente (0%) para todas. Comparações descritivas: turnover (saídas ÷
quadro final) SATS 23,3%, Smart Fit 41,0%, Basic-Fit 47,4%. Diferença salarial com 2 pares
(Basic-Fit 2,9%; The Gym Group 9,4%); Smart Fit (cerca de 6,0%, dois estabelecimentos, 21% do
quadro no Brasil) e Viva (0,7%, base australiana, período defasado) só como dado.

**Nota ESG consolidada:** não há, porque o pilar Social é insuficiente.

## 2. Evolução da cobertura em relação ao Ciclo 2 (v0.6 → v0.7), 2025

| Medida | v0.6 | v0.7 |
|---|---|---|
| Células com valor comparável ou harmonizado (de 720) | 225 | 282 |
| Células com algum valor publicado | 256 | 310 |
| Células "não coletado" | 265 | 200 |
| Células "não divulgado" | 199 | 210 |
| Indicadores pontuáveis com ranking (de 18) | 5 | 7 |
| Indicadores pontuáveis em comparação descritiva | 2 | 2 |
| Pilares com nota | G (6 empresas) | G (6) e E (4) |
| Células com valor por empresa: Smart Fit / Basic-Fit / Planet Fitness / The Gym Group / SATS / Viva | 58 / 42 / 57 / 44 / 41 / 14 | 62 / 49 / 62 / 61 / 48 / 28 |
| Observações na base Silver | cerca de 16,5 mil | 28.614 (187 calculadas, 6 estimadas) |
| Indicadores do grupo B3 | 4 | 19 (15 exibidos sem nota) |

"Não divulgado" subiu porque parte do "não coletado" foi lida e confirmada como ausente no
documento.

## 3. O que foi feito

1. **Diagnóstico dos 120 indicadores** nas oito classes do usuário, por empresa
   (`01_DIAGNOSTICO_120_INDICADORES.md`, `availability_matrix.csv`,
   `availability_cells_long.csv`).
2. **Fontes alternativas** testadas e registradas (`02_FONTES_ALTERNATIVAS.md`;
   `registry/sources/cycle21_alternative_sources.yaml`). Dado novo de fonte externa: gender
   pay gap da Viva na base australiana WGEA (lido no navegador) e dois relatórios de
   transparência salarial da Smart Fit entregues pelo usuário. FactSet: a conta do usuário não
   tem o módulo ESG.
3. **Coletas** `.c8x`, `.c9`, `.c10` nas seis principais e nas quatro exploratórias, e
   `.b3v3` (dados abertos da CVM para as 49 entidades do grupo B3).
4. **Derivação com linhagem** (`src/seib/pipeline/derive.py`, `config/derivations_esg_v1.yaml`):
   76 valores calculados ou estimados, cada um ligado às versões-insumo.
5. **Pares exploratórios** avaliados e mantidos fora de ranking (`03_PARES_EXPLORATORIOS.md`).
6. **Comparação nacional (B3)**: inventário (`04_B3_DADOS_ABERTOS.md`), regras
   `b3_fre_rules_v0.3.yaml` e aba nova no dashboard, com filtro por subsetor.
7. **Harmonização v0.7** com testes de robustez (`05_HARMONIZACAO_V07.md`).
8. **Auditoria independente** (`docs/audits/2026-11-17-auditoria-v0.7-ciclo-2.1.md`) e
   correções.

## 4. Auditoria e o que foi feito com cada achado

A auditoria não validou a primeira versão candidata do pilar E. Correções aplicadas:

| Achado | Tratamento |
|---|---|
| X-01 E16 comparava Escopo 1 com fronteiras diferentes | E16 harmonizado para "Escopo 1 de energia + Escopo 2 location". Ordem igual nos extremos testados. Fugitivas da Smart Fit visíveis na flag e no proxy `PX-E16-S1FULL` |
| X-02 E05 da Smart Fit sem piso demonstrado | **Mantido na nota por decisão do usuário**, marcado LIMITE SUPERIOR com a objeção da auditoria. Cenário sem ele no doc 05 §7.2 (Smart Fit sem pilar E) |
| X-03 pilar E no limiar | Registrado; ver §5 |
| X-04 marcas ausentes no RANKING | Marcas [LIMITE …], [ESTIMATIVA], [PROVISÓRIO] ao lado do valor |
| X-05 `estimated` sem guarda | Linha com insumo estimado exige flag "ESTIMATIVA"; estimativa da própria empresa nunca entra |
| X-06 S06 da Smart Fit | Retirado da comparação; só dado |
| X-07 G01 da SATS | Mantido como PROVISÓRIO, visível |
| X-08, X-10, X-11, X-13, X-14, X-18 | Corrigidos na tabela, nas regras de derivação, no arquivo de proxies e no doc 05 |
| X-09 regras de política da Viva como cobertura confirmada | Passam a cobertura indireta |
| X-15 conflito de Escopo 2 da SATS | Eventos de verificação registrados na Silver |
| X-17 aba nacional | Rótulo "(ordem)" e direção estrita |
| X-12 observações no indicador errado | **Pendente** |

Os números finais do pilar E (SATS 68,75; Basic-Fit 64,58; Smart Fit 47,92; The Gym Group
43,75) coincidem com o cenário que o auditor recalculou por conta própria. **A versão
corrigida não passou por nova auditoria.**

## 5. Fragilidades que acompanham o resultado

- O pilar E fecha em exatamente 50% e o E16 tem exatamente 4 pares: a saída de qualquer um
  dos três indicadores, ou de qualquer valor de E16, derruba o pilar para todas.
- Três dos valores da Smart Fit no pilar E são limites (E02, E05, E16); o E05 foi mantido
  contra a recomendação da auditoria.
- E05 da The Gym Group é estimativa ("approximately 92%").
- E16: exclusão de refrigerantes pela The Gym Group é hipótese; método do Escopo 2 da Smart
  Fit não declarado; parcela de refrigerantes da Basic-Fit não publicada.
- G05 (presença no conselho) segue na nota por decisão do usuário, com baixa dispersão.
- G01 da SATS é provisório.

## 6. O que continua sem dado, com evidência

Pilar Social: S17/S18 (acidentes e dias perdidos) e S30 (satisfação) pesam dois terços e não
têm caminho para 4 pares. Horas trabalhadas não acompanhadas (The Gym Group), S1-14 não
material (SATS), dias perdidos não reportados (Basic-Fit), NPS sem método (Smart Fit) ou
ausente. Ambiental: água e resíduos declarados não materiais por Basic-Fit e SATS; Viva sem
nenhum dado ambiental (não consta no registro australiano de emissões de 2024-25).

## 7. Pendências

- Nova auditoria da versão corrigida.
- X-12; período de referência do WGEA inferido; doze linhas em quarentena por formato.
- Insumos por coletar: clientes das academias próprias Bio Ritmo/Nation no Brasil; método do
  Escopo 2 da Smart Fit; demais relatórios de transparência salarial da Smart Fit; relação
  societária do CNPJ 58.410.341.
- Decisões do usuário: G01 da SATS (definitivo); troca S16→S17; rubricas de governança;
  commit do Ciclo 2.1.
