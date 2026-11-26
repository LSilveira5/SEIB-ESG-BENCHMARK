# Resposta à auditoria da v0.8: método e rubricas (Ciclo 3)

- **Data:** 2026-11-18
- **Autor:** `esg-specialist`, por delegação do `architect`. Este documento cobre a parte de **método e
  rubricas**. Motor, testes e apresentação ficam com o `data-engineer` (motor 0.8.1, em paralelo).
- **Auditoria respondida:** [`docs/audits/2026-11-17-auditoria-v0.8-ciclo-3.md`](../audits/2026-11-17-auditoria-v0.8-ciclo-3.md).
- **Origem das decisões:** o usuário recusou ser consultado ponto a ponto e mandou continuar. As
  decisões 1 a 12 são **recomendações do `architect`, registradas como tais**. Onde este documento
  escolheu uma regra (P1/P2 do piso global, R-G39-1, nível 1 do G13), isso está marcado como escolha do
  `esg-specialist`, que precisa ser validada pelo `architect`.
- **Arquivos novos:** [`config/scoring/rubrics_v0.4.yaml`](../../config/scoring/rubrics_v0.4.yaml),
  [`config/scoring/rubric_passes_v0.2.yaml`](../../config/scoring/rubric_passes_v0.2.yaml),
  [`docs/phase-3/tools/gen_criterion_exclusions_v04.py`](tools/gen_criterion_exclusions_v04.py). A
  [`SCORING_METHOD_V0.3.md`](../methodology/SCORING_METHOD_V0.3.md) ganhou a seção "Revisão
  pós-auditoria (v0.3.1)". **Não foram editados** `rubrics_v0.3.yaml`, `rubric_passes_v0.1.yaml` (objetos
  auditados), `pilot_v0.8.yaml`, `src/`, `tests/`, Silver, staging nem `exports/`.
- **Para o `pilot_v0.8.yaml`** (fica com o `data-engineer` ou o `architect`):
  `method_v03.rubrics_file: config/scoring/rubrics_v0.4.yaml` e
  `method_v03.rubric_passes_file: config/scoring/rubric_passes_v0.2.yaml`.
- **Tudo continua PRELIMINAR** e precisa de reauditoria.

## 1. Achado por achado

| # | Decisão (origem) | O que mudou | Onde |
|---|---|---|---|
| Y-1 | S08 continua **indicativo** (decisão 10 do `architect`) | Decisão, objeção da auditoria e efeito registrados. O C17 ("S08 só descritivo") é publicado lado a lado com o oficial, com destaque. Continua **sem aprovação do usuário** | método v0.3.1 §10; §3 abaixo |
| Y-2 | Ranking principal só com os três pilares; ESG parcial à parte; "seis juntas" vira cenário (decisão 9) | Regra no método. O motor 0.8.1 já a implementa (`ranking_scope: all_pillars`; C20 = seis juntas) | método §9 |
| Y-3 | Leitura simétrica do G39 da Smart Fit (decisão 3) | Regra única R-G39-1 (mandato **ou** arranjo de reporte/aprovação). Smart Fit G39 = 1 em 2024 e 2025 pelas observações `#board` do lote `.c12`. A AD-2 continua só para o trecho do FRE | rubricas G39; tabela §2.3 |
| Y-4 | Métrica de clientes não é ESG na remuneração para ninguém (decisão 4) | AD-11. The Gym Group perde o "% de membros com 4+ visitas" e mantém o nível 2 pelo engajamento de empregados. Smart Fit continua no nível 0 | rubricas G27; exclusão AD-11 |
| Y-5 | Regra única para o S23 de The Gym Group e Basic-Fit (decisão 5) | Passada da Basic-Fit registrada com a ressalva "Speak-Up Policy e Code of Conduct sem camada de texto, não lidos". As duas são lidas pelo relatório anual. O nível 0 exige evidência positiva de que o canal existe. Atributos restantes e níveis na §2.4 | passes v0.2; rubricas S23 |
| Y-6 | Plena exige cobertura estrutural ≥ 0,50 (decisão 8) | Regra no método; o C15 vira o inverso. O motor 0.8.1 já a implementa | método §8 |
| Y-7 | Piso legal **global** (decisão 1) | `legal_floor_rule_v0_4` com P1 (conduta, retira para todas) e P2 (divulgação, não retira fato), por escolha do `esg-specialist`. S23 atributo (b) retirado para as seis. G13 "descrito/previsto" e periodicidade retirados para as seis. Sai a exclusão do G13 da SATS (G1-3 21(b) passa por P2), e com ela a dependência da vigência norueguesa | rubricas; método §1 |
| Y-8 | G13 nível 2 exige perímetro majoritário (decisão 2) | Nível 2 = `group` ou parcela > 50%. **Precisa de código (R-2)**; não dá para expressar em `criterion_exclusions` | rubricas G13; §4 |
| Y-9 | Células `unverified` continuam pontuando, com marca (decisão 1) | Sem mudança de nível. **Alerta:** o cenário C21 do motor 0.8.1 retira o piso não verificado só "na jurisdição da empresa", e isso é a lógica antiga. Com o piso global, um piso não verificado confirmado retiraria o critério de todas. Como as sete rubricas têm pelo menos uma jurisdição `unverified`, o C21 coerente com a regra global é "sem nenhuma rubrica" (pedido ao `data-engineer`) | §3 |
| Y-10 | O `architect` registra a segunda leitura das células ≥ 2 que sobrarem (decisão 12) | Lista de células e `version_id` na §5 | §5 |
| Y-11 | Apresentação (domínio do `data-engineer`) | Sem mudança aqui | — |
| Y-12 | Cenários decisivos | O motor 0.8.1 traz C20 a C24. Os demais pedidos da auditoria viraram regra (piso global, leituras simétricas, três pilares). Fica a redefinição do C21 (Y-9) | §3 |
| Y-13 | E19 SATS 2024 continua excluído, como **decisão de fronteira** (decisão 6) | AD-15. No cenário com a célula aceita (C24), a The Gym Group ganha o pilar E em 2024 e passa à 1ª posição (49,82) | rubricas; §3 |
| Y-14 | Nível 0 por declaração de ausência continua, marcado (decisão 7) | AD-16. Cenário C23 no motor | §3 |
| Y-15 | Sem efeito | Sem mudança de método. O rótulo proposto pela auditoria fica para a apresentação | — |
| Y-16 | Comentários obsoletos | Corrigidos na `rubrics_v0.4.yaml` (cabeçalho e bloco `criterion_exclusions`). O `data-engineer` corrigiu o `pilot_v0.8.yaml` | rubricas |
| Y-17 | Sem achado | — | — |

## 2. Regras novas de nível

### 2.1 Piso global: P1 × P2 (Y-7)

- **P1 (obrigação de ter ou fazer).** Em qualquer das seis jurisdições, com status `confirmed` ou
  `corrected`, retira o elemento de todas as empresas. Aplicações: S23 "aberto a públicos externos"
  (BR, Novo Mercado art. 31: canal para denúncias internas **e externas**); G13 "treinamento
  descrito, obrigatório ou previsto" e "periodicidade declarada" (BR, Novo Mercado art. 31: o código
  deve **prever treinamentos periódicos**).
- **P2 (obrigação só de divulgar).** Nada sai. G39 (GOV-1/GOV-2, Item 407(h)), G27 (GOV-3, Item 402),
  E19 (E1-4) e o % de funções em risco do G13 (G1-3 21(b)) continuam pontuando para as seis.
- **Decisão para o G39** (a "cautela" pedida pelo `architect`): a existência do arranjo não é exigida
  em lugar nenhum, e por isso nenhum critério do G39 sai. Tirar os conteúdos do GOV-1/GOV-2 apagaria
  os níveis 1 a 3 e puniria quem relata sob ESRS por fatos reais. A **mesma** regra decide o G13: o %
  de funções em risco treinadas é fato executado e conta (nível 1, não 2).
- **Forma de máquina:** 17 entradas de `criterion_exclusions` geradas por script para todas as
  observações vigentes desses slugs-base nas seis empresas (2024 e 2025), mais 11 entradas de decisão,
  num total de 28 entradas e 43 chaves (indicador, entidade, ano, slug). O motor aplicou as 43, sem
  nenhuma órfã. O script precisa rodar de novo a cada lote, até a mudança R-1.

### 2.2 G13 (Y-7 e Y-8)

- Nível 1 = execução **quantificada** no exercício.
- Nível 2 = perímetro `group` ou parcela declarada > 50% do quadro.
- Nível 3 = ≥ 90% `group`, sem periodicidade.

Alternativa rejeitada para o nível 1: aceitar execução qualitativa ("issued in 2025" da The Gym
Group; "implemented as of 2025" da Basic-Fit). Ela exige julgamento texto a texto e reabre o risco de
assimetria. Com os dados atuais, não muda nada: com ela, TGG e BF teriam nível 1 em 2025, e o G13
continuaria saindo por empate.

### 2.3 G39: tabela comparativa dos textos de nível 1 (Y-3)

Régua R-G39-1: a matéria ESG nomeada precisa estar atribuída ao conselho ou a um comitê do conselho,
via (i) mandato ou (ii) arranjo em que o órgão recebe reporte sobre a matéria ESG ou aprova relato,
estratégia ou temas materiais.

| Empresa | Texto (fonte; excerto gravado em Silver) | Via | Nível 1? |
|---|---|---|---|
| Planet Fitness 2025 | NCGC: "providing oversight of the Company's sustainability policies and practices…" (Proxy p.31) | (i) | sim |
| The Gym Group 2025 | Sustainability Committee: "Assisting the Board in overseeing … climate, sustainability…" (AR25 p.39; p.21) | (i) | sim |
| Basic-Fit 2025 | "responsibility to perform strategy development, management, and supervision addressing sustainability is covered in the … Supervisory Board rules" (AR2025 p.28) | (i) | sim |
| SATS 2025 | Sustainability Committee "under a mandate from the Board"; Audit Committee: "Oversee the company's approach to sustainability reporting…" (AR2025 p.34; p.26) | (i) | sim |
| Viva 2025 | ARC Charter: "… management of economic, environmental and social sustainability risks…" (p.4) | (i) | sim |
| **Smart Fit 2025** | "tanto o Conselho quanto o Comitê de Auditoria Estatutário recebem atualizações periódicas sobre os resultados ESG" (RS2025 p.66); mesmo bloco: o Conselho valida políticas e o relato e examina os temas materiais | (ii) | **sim** |
| **Smart Fit 2024** | "A gestão dos impactos é reportada ao Conselho de Administração por apresentações executivas, relatórios específicos e reuniões anuais…" (RS2024 p.75); no mesmo parágrafo, os conselheiros recebem "materiais e resultados das iniciativas ESG"; p.74: o Conselho analisa e aprova os temas materiais | (ii) | **sim** |
| Smart Fit (FRE, Comitê de Auditoria) | "avaliar e monitorar a exposição da Companhia a riscos que possam afetar a sua sustentabilidade" | — | não (continuidade do negócio; AD-2 mantida para o trecho) |

Os dois textos da Smart Fit foram conferidos pelo `esg-specialist` no PDF (pdftotext, RS2024 p.74–75 e
RS2025 p.66). As observações usadas são `d4a5ff5d…` (2024) e `6694e9d4…` (2025), com source
`smartfit-relatorio-sustentabilidade`. As homônimas com source `cvm-fre` (`f794724a…`, `818d1b53…`)
estão **rejeitadas** e o motor não as lê.

**Questão aberta (não decidida aqui):** a Smart Fit tem "reuniões anuais" (2024) e uma diretora
estatutária "Jurídica, Compliance, Proteção de Dados e ESG". A Basic-Fit tem "informed annually" (lido
como periodicidade) e um "Director of Treasury, IR and Sustainability" (não lido como cargo
responsável, por aparecer só no diagrama). A The Gym Group teve o Chief Property Officer aceito como
cargo. Os coletores gravaram esses elementos da Smart Fit e o cargo da Basic-Fit como `ctx_`, e o
motor não os lê. Uma leitura simétrica pode levar a Basic-Fit 2024 ao nível 3 (ela tem reunião
contada e tema descrito) e a Smart Fit 2024 ao nível 2. É uma questão para o `architect` (Risks).

### 2.4 S23 depois do piso global (Y-5)

O único atributo que resta é o **(a), operação por terceiro independente**. Escala: 0 = canal
descrito sem (a); 1 = (a); níveis 2 e 3 sem caminho (teto 1 para todas).

| Empresa | 2025 | 2024 | Motivo |
|---|---|---|---|
| Smart Fit | 1 | 1 | operado por empresa terceirizada (RS2025 p.72; RS2024 p.79) |
| Planet Fitness | 1 | 1 | PF Integrity Line operada pela NAVEX Global (Código p.17) |
| SATS | 0 | 0 | canal descrito, operado internamente; a abertura ao público e aos membros agora é piso global |
| The Gym Group | 0 | 0 | canal descrito no AR (portal online, gestor de linha); operador não informado (marca "atributos não mencionados") |
| Basic-Fit | 0 | 0 | canal descrito no AR (Speak-Up officers por país); abertura a fornecedores é piso; políticas sem texto não lidas (ressalva) |
| Viva | 0 | sem passada | Whistleblower Protection Officers internos; a política vigente no FY2024 não foi coletada |

O redesenho da escala, por exemplo nível 2 = (a) + estatística de desfecho além da contagem, fica em
aberto para o `architect`. Ele favoreceria a Smart Fit, única com estatística de desfecho ("646
queixas, das quais 284 foram solucionadas"), e por isso não foi adotado sem decisão.

## 3. Níveis de rubrica ANTES × DEPOIS

ANTES = `exports/ciclo3_candidato/indicator_scores.csv` (v0.3, motor 0.8.0). DEPOIS = simulação E
(§4: v0.4 + passes v0.2 + mudanças de código R-1 a R-3 aplicadas em memória). "p" = provisório (nível
≥ 2 sem segunda leitura); "—" = sem nível (com a categoria de ausência).

### 2025

| Rubrica | Empresa | Antes | Depois | Motivo |
|---|---|---|---|---|
| S23 | SATS | 1 | **0** | abertura a clientes/público é piso global (P1, BR) |
| S23 | Basic-Fit | — (sem passada) | **0** | passada registrada com ressalva (Y-5); canal descrito no AR |
| S23 | Smart Fit, PF, TGG, Viva | 1, 1, 0, 0 | igual | — |
| G13 | Smart Fit | 2p | **1** | 65% dos líderes no Brasil não é perímetro majoritário (Y-8) |
| G13 | Planet Fitness | 2p | **1** | 100% do CSC não é perímetro majoritário (Y-8) |
| G13 | SATS | 1 | 1 | % de funções em risco conta como execução (P2); exclusão da v0.3 retirada |
| G13 | Basic-Fit, TGG, Viva | 1, 1, 1 | **— (não verificável)** | "descrito/obrigatório" e periodicidade são piso global (P1); sem execução quantificada |
| G13 | (indicador) | pleno | **retirado por empate** | as três com nível ficam no nível 1 |
| G27 | The Gym Group | 2p | 2p | a métrica de visitas sai (AD-11); o engajamento de empregados sustenta o 2 |
| G27 | demais | SF 0, BF 1, PF 0, SATS 0, Viva — | igual | — |
| G39 | Smart Fit | — (não verificável) | **1** | R-G39-1 via (ii), RS2025 p.66 (Y-3) |
| G39 | demais | BF 1, PF 2p, TGG 3p, SATS 1, Viva 1 | igual | — |
| E19, S38, G24 | todas | — | igual | sem mudança de regra que as alcance |

### 2024

| Rubrica | Empresa | Antes | Depois | Motivo |
|---|---|---|---|---|
| S23 | SATS | 1 | **0** | piso global (P1) |
| S23 | Basic-Fit | — (sem passada) | **0** | passada registrada (Y-5) |
| G13 | Smart Fit | 2p | **1** | 3% dos líderes no Brasil/LatAm: perímetro não majoritário |
| G13 | The Gym Group | 1 | **— (não verificável)** | só "descrito" (P1) |
| G13 | PF, SATS | 1, 1 | 1, 1 | execução quantificada (PF: perímetro gravado como `unstated`) |
| G13 | (indicador) | pleno | **retirado por empate** | as três com nível ficam no nível 1 |
| G27 | The Gym Group | 2p | 2p | a métrica de visitas sai (AD-11); fica o engajamento de empregados |
| G39 | Smart Fit | — (não verificável) | **1** | R-G39-1 via (ii), RS2024 p.75 |
| demais | — | — | igual | — |

## 4. Simulação

Todas as execuções usaram uma pasta temporária, com cópias de `data/silver` e `data/staging`, e
nunca os diretórios padrão. O motor carregado foi o do working tree às 06:31–06:45 UTC de 2026-11-18,
**`ENGINE_VERSION` 0.8.1**, que estava sendo alterado pelo `data-engineer` naquele momento e já
implementava as regras 8 (`full_min_structural_coverage: 0.50`) e 9 (`ranking_scope: all_pillars`).
Execuções:

- **0 (linha de base):** `pilot_v0.8.yaml` atual sem nenhuma mudança (rubricas v0.3). Reproduz a
  candidata, salvo a Smart Fit, que vai a 29,24 em 2025 porque o lote `.c12` já está em Silver (o
  mesmo valor que a auditoria estimou no Y-3), e salvo os rótulos de plena (regra 8 já ligada).
- **D (motor sem mudança de código):** cópia do `pilot_v0.8.yaml` atual só com os dois caminhos
  trocados (rubricas v0.4, passes v0.2). Comando:
  `uv run seib-score --config <tmp>/pilot_sim_D.yaml --data-dir <tmp>/simdata_D --export-dir <tmp>/out_D`.
- **E (motor + R-1 a R-3 simulados):** o mesmo, rodado por um script que troca em memória as funções
  `_s23` e `_g13` de `seib.scoring.rubrics` pelas regras v0.4 (`<tmp>/run_patched.py`), sem tocar em
  `src/`. É uma conta do `esg-specialist`, não o motor oficial.

**O que é saída do motor e o que é conta minha.** Notas, níveis, posições, empates técnicos e médias
abaixo são **saída do motor** (D, ou E com a ressalva acima). O ranking principal de três pilares e as
médias sobre ele já vêm do motor 0.8.1 (`rankings.csv`, `group_stats.csv` com base principal). Eu os
recalculei à mão a partir de `pillar_scores.csv` e `esg_performance.csv`, e os valores conferem.

### 4.1 Notas DEPOIS (execução E)

| 2025 | E | S | G | ESG | Ranking principal |
|---|---|---|---|---|---|
| SATS | 52,08 plena | 50,00 indicativa | 46,24 plena | 49,31 indicativa | 1 (empate técnico com TGG) |
| The Gym Group | 68,75 plena | 25,00 indicativa | 56,67 plena | 49,21 indicativa | 2 (empate técnico com SATS) |
| Basic-Fit | 47,92 plena | 12,50 indicativa | 47,90 plena | 35,52 indicativa | 3 |
| Smart Fit | 39,58 plena | 29,15 indicativa | 10,94 plena | 25,91 indicativa | 4 |
| Viva Leisure | sem nota | 8,33 indicativa | 45,54 indicativa | 26,94 (S+G) | ESG parcial |
| Planet Fitness | 0,00 indicativa | sem nota | 49,06 plena | 26,42 (E+G) | ESG parcial |

Médias 2025: ESG sobre o ranking principal 39,99 (mediana 42,36; n = 4). Por pilar, com todas as que
têm nota: E 41,67 (mediana 47,92; n = 5); S 25,00 (25,00; n = 5); G 42,73 (47,07; n = 6). Nenhum pilar
S é pleno e nenhuma nota ESG é plena.

| 2024 | E | S | G | ESG | Ranking principal |
|---|---|---|---|---|---|
| Basic-Fit | 100,00 indicativa | 12,50 indicativa | 53,12 plena | 52,97 indicativa | 1 (empate técnico com SATS) |
| SATS | 37,50 indicativa | 58,33 indicativa | 45,23 plena | 47,49 indicativa | 2 |
| The Gym Group | sem nota | 8,33 indicativa | 55,42 plena | 31,88 (S+G) | ESG parcial |
| Planet Fitness | 0,00 indicativa | sem nota | 50,49 plena | 27,18 (E+G) | ESG parcial |
| Smart Fit | sem nota | 20,82 indicativa | 10,94 plena | 15,88 (S+G) | ESG parcial |
| Viva Leisure | sem nota | sem nota | 58,75 indicativa | sem ESG | — |

Médias 2024: ESG sobre o ranking principal 50,23 (n = 2). E 45,83 (mediana 37,50; n = 3); S 25,00
(16,66; n = 4); G 45,66 (51,81; n = 6).

**D × E (efeito de não fazer a mudança R-2):** 2025 fica idêntico, porque o G13 sai por empate também
no nível 2. Em 2024 o G13 pontua como indicativo (PF 1, SF 2, SATS 2), e o ESG muda: SATS 50,83, BF
53,19, SF 20,65 (parcial) e TGG 29,09 (parcial). A ordem do ranking principal 2024 se mantém, com BF e
SATS em empate técnico.

### 4.2 Antes × depois (2025)

| Empresa | ESG antes (candidata) | ESG depois | O que mudou |
|---|---|---|---|
| SATS | 56,11 (1ª de 6) | 49,31 (1ª de 4, empate) | S23 1 → 0 (S 66,65 → 50,00); G13 retirado (G 49,02 → 46,24) |
| The Gym Group | 46,29 plena (2ª) | 49,21 indicativa (2ª, empate) | G13 retirado (G 48,33 → 56,67); S perde a plena (regra 8) |
| Basic-Fit | 39,89 (3ª) | 35,52 (3ª) | S23 passa a 0 e entra no S (S 25,00 → 12,50) |
| Smart Fit | 28,19 (5ª de 6) | 25,91 (4ª de 4) | G39 0 → 1, mas G13 2 → 1 e retirado (G 17,46 → 10,94) |
| Planet Fitness | 29,84 (4ª) | 26,42 ESG parcial | G13 2 → 1 e retirado (G 55,41 → 49,06); sem posição |
| Viva | 26,33 (6ª) | 26,94 ESG parcial | G13 retirado; G e S passam a indicativa (regra 8) |

### 4.3 Cenários decisivos (saída do motor 0.8.1, execução E, ranking principal)

| Cenário | 2025 | 2024 |
|---|---|---|
| Oficial | SATS 49,31 · TGG 49,21 · BF 35,52 · SF 25,91 | BF 52,97 · SATS 47,49 |
| C17 S08 só descritivo (Y-1) | SATS 49,31 · BF 31,14 · SF 30,28; TGG parcial 62,25 (E+G) | BF 48,59 · SATS 47,49 |
| C20 seis juntas (inverso de Y-2) | SATS · TGG · BF · Viva 26,94 · PF 26,42 · SF 25,91 | BF · SATS · TGG · PF · SF |
| C21 sem piso não verificado (lógica antiga, ver Y-9) | SATS 54,31 · BF 40,52 · SF 25,74; TGG parcial | BF 52,97 · SATS 44,58 |
| C22 níveis provisórios ≥ 2 rebaixados (Y-10) | SATS 46,39 · BF 35,52 · TGG 35,45 · SF 22,58 | BF 50,05 · SATS 44,16 |
| C23 declaração de ausência = silêncio (Y-14) | SATS 59,70 · TGG 41,71 · BF 40,52 · SF 29,94 | SATS 53,83 · BF 52,97 |
| C24 E19 SATS 2024 aceito (Y-13) | igual ao oficial | **TGG 49,82** · SATS 46,86 · BF 37,97 |

Leitura: em 2025, só se sustentam a SATS no topo (1ª em todos os cenários, empatada com a TGG no
oficial) e a Smart Fit na última posição do ranking principal (4ª ou 3ª de 3). A 2ª e a 3ª posições
dependem do S08 e dos níveis provisórios. Em 2024, o 1º lugar depende de uma célula de fronteira (C24)
e da D3 (C23).

## 5. Células com nível ≥ 2 depois das decisões 2 e 4 (Y-10)

Todas são PROVISÓRIAS. As observações de suporte foram conferidas contra a Silver: estão vigentes, não
rejeitadas, sem conflito e com `verification_status = unverified`. A coluna é
`rubric_support_version_ids` da execução E. Ela é idêntica à da candidata, salvo onde indicado.

| Exercício | Célula | Nível | `version_id` de suporte | 2ª leitura da auditoria? |
|---|---|---|---|---|
| 2025 | E19 The Gym Group | 3 | 04f1266b-54ec-5ac4-ba20-b86b82f109e5, 1ce1d51e-4c4a-5cd8-bff2-6b0a5e4f1fa9, 374fb175-bff9-50bc-8c1d-73f251912139, 4eb1de35-5a19-5d3f-b3b5-9c77aa188606, c896798e-882f-57ea-94f8-fc325cc096e8, ce3cdc35-5a7c-5345-9aa8-e7b966b72713, dd58428e-7c57-5ee5-ad8a-33e0c7a7213a, e0a898f8-85ca-55b4-a5eb-b42b4d54e6fe | sim (texto; painel SBTi não aberto) |
| 2025 | G39 The Gym Group | 3 | 555d1e20-9e46-54c5-876e-84688d74ab12, 70f99852-26c4-5060-833e-62401d35a7f6, 7e69b527-e9be-53b1-9330-ffd754044bc8, c6fbe478-a6cd-59a6-a073-324457b81ae1, cb928624-5c5f-5213-b358-498721734465 | sim |
| 2025 | G27 The Gym Group | 2 | 1efe0fac-2337-5802-9ce4-5218c811a3a0 (a candidata tinha também 18a686cd…, a métrica de visitas, que saiu pela AD-11) | sim |
| 2025 | G39 Planet Fitness | 2 | 0d922e43-63fa-5236-b0cd-5f7f9b49ab01, 86bcd6ff-1ca6-5976-b811-e93b0bc3ea1d, 9f2d80f8-9f82-5e57-bf05-936f852b480c | sim |
| 2024 | E19 The Gym Group | 3 | 3f4c8a4a-a906-513b-9f51-85e6bd57956d, 73f42c7b-060b-5fcb-bc1e-4188ec7fdb79, 7862aa74-54b0-50e9-8106-cb1373d3b262, b70c8ff2-13ca-57fb-a783-9d55950187d9, be29e9e2-348b-5109-b5a0-1bdb85790d4c, ca26fd92-340e-52e5-b347-c228ffeee712, f1ac2c64-8b27-51a3-ac02-6ad41505558e | **não** (a auditoria não leu 2024) |
| 2024 | G39 The Gym Group | 3 | 5754703c-f7a6-539e-bdde-2c038df855e8, 99d95574-9471-57b8-a2fa-2ce42f08de90, be26326d-d584-53f6-a59f-30baf9bc2ad6, cd6ab6a9-05a7-503b-a0c6-102691b6b572, d2370011-0971-55a3-b55d-8879263e8c02 | **não** |
| 2024 | G39 Planet Fitness | 2 | 92407dc7-bf39-590b-8b90-4655ac8edd37, b7475ff5-3478-5030-976d-33013fdfdfd0, c00a8ea8-793c-549a-863a-53cb8d408106 | **não** |
| 2024 | G27 The Gym Group | 2 | 6c5f034c-1a29-5615-b8bd-87b9fb974f64 (a candidata tinha também d2d3af09…, a métrica de visitas) | **não** |
| 2024 | G27 Basic-Fit | 2 | 64af04a1-7b97-5e10-9434-6b7dbcfcd254 | **não** |

Saem da lista: G13 Planet Fitness 2025 (c0e0b9e3…) e G13 Smart Fit 2025 (d36a5187…) e 2024
(90f5777e…), todas no nível 1 pela Y-8. **Atenção:** sem a mudança de código R-2, o motor ainda põe no
nível 2 o G13 de PF, SF e SATS em 2025 (c0e0b9e3…, d36a5187…, 5f1be8f2…) e de SF e SATS em 2024
(90f5777e…, 0fff0eb6…). A segunda leitura da auditoria cobriu só as quatro células de 2025 da lista; as
cinco de 2024 não têm segunda leitura.

## 6. Mudanças de código pedidas (para o `data-engineer`, via `architect`)

Detalhe em `rubrics_v0.4.yaml: code_change_requests_v0_4`. Arquivo: `src/seib/scoring/rubrics.py`.

| Id | Função | Regra | Expressável hoje em `criterion_exclusions`? |
|---|---|---|---|
| R-1 | `_s23`, `_g13` | `_s23`: não ler `whistleblowing_open_external#customers` (atributo b); `level_0 = channel_described AND NOT a`; níveis 2 e 3 sem caminho. `_g13`: `level_1` deixa de aceitar `ethics_training_described` | sim, para o lote atual (17 entradas geradas); não para lotes futuros |
| R-2 | `_g13` | `level_2` só com `perimeter == "group"` ou parcela do quadro > 50% (slug novo `ethics_training_perimeter_workforce_share`, a pedir ao dono do vocabulário) | **não**: excluir a cobertura apaga também o nível 1 |
| R-3 | `_g13` | `level_3 = value_num >= 90 AND perimeter == "group"`, sem `ethics_training_periodicity_declared` | não (sem efeito hoje) |
| R-4 (opcional) | `_g27` | qualificador próprio para métrica de clientes, rejeitado | sim (entrada AD-11) |

O motor 0.8.1 também precisa redefinir o **C21** para a regra global (Y-9) e confirmar que o C15 e o
C20 estão invertidos (os rótulos do 0.8.1 já indicam isso).
