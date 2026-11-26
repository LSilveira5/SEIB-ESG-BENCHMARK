# 03 — Rubricas v0.3, passadas do lote .c11, harmonização v0.8 e resultado do motor 0.8.0

- **Autor:** `esg-specialist`, 2026-11-17, delegação do `architect` (Ciclo 3). **PRELIMINAR — método v0.3, não auditado.**
- **Entradas lidas:** [`SCORING_METHOD_V0.3.md`](../methodology/SCORING_METHOD_V0.3.md),
  [`01_ESPECIFICACAO_MOTOR_V08.md`](01_ESPECIFICACAO_MOTOR_V08.md), [`02_PISOS_LEGAIS.md`](02_PISOS_LEGAIS.md),
  [`legal_floors_v0.1.yaml`](../../config/scoring/legal_floors_v0.1.yaml), [`rubric_criteria_slugs.md`](rubric_criteria_slugs.md),
  `src/seib/scoring/{rubrics,v03,engine_v03,config}.py`, staging `data/staging/*/observations.c11.jsonl` e
  `coverage_notes.c11.jsonl` (lote .c11, Silver `20261117T220920197224Z-ingest-9cf23f`).
- **Arquivos gravados:** [`rubrics_v0.3.yaml`](../../config/scoring/rubrics_v0.3.yaml) (novo),
  [`rubric_passes_v0.1.yaml`](../../config/scoring/rubric_passes_v0.1.yaml) (preenchido),
  [`harmonized_inputs_v0.8.yaml`](../../config/scoring/harmonized_inputs_v0.8.yaml) (novo),
  [`pilot_v0.8.yaml`](../../config/scoring/pilot_v0.8.yaml) (só dois caminhos). Nada em `src/`, `tests/`, Silver,
  staging, `exports/` ou em arquivo commitado de `config/scoring/`.

## 0. Resumo em cinco linhas

1. Com o lote .c11 e as passadas registradas, as **seis redes têm nota ESG em 2025** (cinco em 2024; Viva sem ESG em 2024
   porque só tem G). Todas as notas ESG são **indicativas**, exceto a da The Gym Group em 2025 (plena).
2. **O motor como está contradiz as decisões em 12 células de rubrica** (piso legal e casos de fronteira não chegam a
   ele; ver §3). O resultado recomendado é o do motor **com o pedido de código C-1 simulado em memória** (§6); o do
   motor puro está ao lado (§6.4). Em 2025 as posições ESG são as mesmas nos dois; em 2024 mudam três.
3. Ranking ESG 2025 (recomendado): **SATS 56,11 · TGG 46,29 · BF 39,89 · PF 29,84 · SF 28,19 · Viva 26,33**. Média
   37,77; mediana 34,86. Smart Fit 5ª, −9,58 da média.
4. As rubricas pesam de **25% a 67% da nota de cada pilar** e **42% da nota ESG da Smart Fit**; 2024 depende de uma
   única decisão de fronteira (ano-base da meta da SATS) que troca três posições (§7).
5. Pedidos de código ao architect: C-1 (ler `criterion_exclusions`), C-2 a C-5 de baixa prioridade (§3).

## 1. Rubricas v0.3: o que mudou por causa dos pisos legais

Regra D4 (rubricas v0.2): piso confirmado que contradiz critério obriga a retirar o critério para a jurisdição, nunca
a reinterpretá-lo. Cada rubrica × jurisdição tem agora `legal_floor_status` (11 confirmed, 9 corrected, 22 unverified;
fonte `legal_floors_v0.1.yaml`). Aplicadas só as correções **confirmadas ou corrigidas em texto primário**.

| # | Rubrica × jurisdição | Piso (fonte) | Mudança na v0.3 | Efeito no lote .c11 |
|---|---|---|---|---|
| 1 | S23 × BR (Smart Fit) | Regulamento do Novo Mercado (2023) art. 31: canal para denúncias internas **e externas**, anonimato, proteção | Atributo (b) "aberto a clientes/externos" **nunca conta** para a Smart Fit; teto estrutural nível 1 (assimetria registrada) | Nenhum: a SF não tem observação do atributo (b); fica no nível 1 pelo atributo (a) |
| 2 | G13 × BR (Smart Fit) | Mesmo art. 31: código deve **prever treinamentos periódicos** | Nível 1 da SF exige **execução no exercício**; descrição/FRE 5.4 viram piso | Nenhum: a SF tem cobertura quantificada (nível 2 nos dois anos) |
| 3 | G13 × NO (SATS) e NL | ESRS G1-1 10(g) (frequência) e G1-3 21(b) (% de funções em risco) | Para quem relata ESRS **por obrigação**: % só de funções em risco não sustenta nível 2; frequência não acrescenta | **SATS G13: 2 → 1 em 2024 e 2025**. BF: voluntária, sem efeito |
| 4 | G39 × NL/NO | ESRS 2 GOV-1/GOV-2: **divulgar** órgão, cargo, periodicidade, temas; existência não exigida | Nenhum critério retirado; **assimetria de divulgação** registrada (como a D3) | Nenhum (nenhuma declaração de ausência de G39) |
| 5 | S38 × NO (SATS) | Åpenhetsloven §5: riscos, medidas e resultados em forma **narrativa**, sem números | Narrativa e "zero impactos" são piso; só números sustentam nível; regra geral para `#findings = 0` | Nenhum: SATS 2024 tem nível 1 por número (72 fornecedores); SATS 2025 sem passada |
| 6 | Basic-Fit (todas) | AR2025 p.28: "prepared voluntarily applying the ESRS" (conferido em observação G21 do mesmo documento) | `esrs_regime.basic-fit: voluntary`: nenhuma divulgação ESRS é piso para a BF | Declarações de ausência da BF valem como nível 0 sem assimetria legal |
| 7 | SATS (todas) | Relato por obrigação; vigência norueguesa da CSRD **não resolvida** (fonte secundária contraditória) | `mandatory_to_confirm`, com marca | Se não for obrigação: SATS G13 volta a 2 (efeito em §7) |

Também corrigidos, sem efeito de nível: S23 NL (abertura a fornecedores é facultativa, não piso), E19 NL (ESRS E1-4
define conteúdo; não é piso para a BF).

**AR2024 p.28 da Basic-Fit:** não conferido (o ambiente não tem biblioteca de PDF; a busca bruta nos fluxos do PDF não
achou o texto porque as fontes estão codificadas). Vale a afirmação do coletor, marcada.

### 1.1 Células com piso NÃO verificado e o efeito de retirá-las

22 células `unverified`: E19 (BR, US, UK, AU), S23 (UK), S38 (BR, US, UK), G13 (US, UK, AU), G24 (BR, NL, US, UK, AU),
G27 (BR, UK, AU), G39 (BR, UK, AU). **O Reino Unido não tem nenhuma célula verificada** (as sete rubricas da The Gym
Group dependem de piso não conferido), a Austrália tem 5 de 7 sem verificação.

Simulação "retirar toda célula de rubrica com piso não verificado" (C-1 aplicado; execução temporária `v_unv`):

| ESG | 2025 recomendado | 2025 sem células não verificadas | 2024 recomendado | 2024 sem células não verificadas |
|---|---|---|---|---|
| SATS | 56,11 (1º) | 61,11 (1º) | 51,52 (2º) | 62,08 (1º) |
| TGG | 46,29 (2º, plena) | 36,35 (3º, indicativa, sem S) | 27,71 (3º) | sem ESG (só G) |
| BF | 39,89 (3º) | 44,89 (2º) | 54,65 (1º) | 57,34 (2º) |
| PF | 29,84 (4º) | 28,41 (6º) | 27,18 (4º) | 27,18 (3º) |
| SF | 28,19 (5º) | 32,57 (4º) | 19,14 (5º) | 14,17 (4º) |
| Viva | 26,33 (6º) | 30,00 (5º) | sem ESG | sem ESG |

Leitura: o efeito é grande e concentrado na The Gym Group (perde S e todas as rubricas de G). Não se retira nada na
versão recomendada porque "não verificado" não é "é piso": a v0.2 já afirmava que nenhum desses critérios é exigido
por lei, e o research não achou indício contrário. Mas a posição da TGG em 2025 **depende de piso britânico não
conferido**.

## 2. Decisões do architect aplicadas (regra única às seis)

Registradas em `rubrics_v0.3.yaml: architect_decisions` (AD-1 a AD-10) e executadas por `criterion_exclusions`
(14 entradas, 22 observações):

| Decisão | Aplicação | Efeito |
|---|---|---|
| AD-1 fronteira = contexto | Viva G27 2025 (objetivo de diversidade nos KPIs, só na Diversity Policy); SF G39 2025 (conselho valida "este relato", já `ctx_`); SATS E19 2024 (ano-base do inventário, não da meta) | Viva G27 1 → sem nível; SATS E19 2024 1 → sem nível |
| AD-2 mandato de comitê de auditoria | Regra única: nível 1 exige matéria ESG nomeada como objeto de supervisão. SF ("riscos que possam afetar a sua sustentabilidade") não conta; Viva (riscos ambientais e sociais) e SATS (relato de sustentabilidade, compromissos ESG) contam | SF G39 1 → sem nível (2024 e 2025) |
| AD-3 Listen360 | Plataforma de feedback ≠ canal de denúncia | PF S23 2 → 1 (2024 e 2025) |
| AD-4 cadência sem pauta ESG | Viva ARC "quarterly" já gravada como `ctx_`. Não se aplica à PF ("quarterly updates on the ESG program" do CCAO) | Nenhum |
| AD-5 LTI de um exercício | TGG PSP 2023 com Social Value FY2025 | TGG G27 2025 3 → 2 |
| AD-6 S38 | SATS 2024: 72 de ~3.000 conta com marca; zero declarado (TGG, SATS 2025) é contexto | Nenhum além do registrado |
| AD-7 política web sem data | Já fora das células 2024/2025 (coletores gravaram em 2026) | Automático |
| AD-8 meta sem ano-base | TGG G24 (slug `_no_baseline`, contexto para o motor) e, por coerência, E19 SATS 2024 | Ver AD-1 |
| AD-9 exercício declarado | Climate Resilience Summary 2025 da PF = FY2024: sai da célula 2025; não pode entrar em 2024 sem correção em Silver | Nenhum |
| Leitura 4 corrigida | Declarações de escopo parcial (BF G13 `#insider_instruments`, BF G27 `#climate`) | BF G13 2025 e BF G27 2025: conflito → 1; BF G13 2024: 0 → sem nível |

A extensão da AD-8 ao E19 (SATS 2024) é **decisão minha**, não do architect; ela muda o ranking de 2024 (§7).

## 3. Leituras do data-engineer e pedidos de código

A lista numerada citada pelo architect não está em `tests/` nem em `src/`. Revisei as onze leituras explícitas em
`rubrics.py` (numeradas pela ordem do docstring e dos comentários; texto completo em
`rubrics_v0.3.yaml: engine_readings_review`):

| n | Leitura | Veredito |
|---|---|---|
| 1 | nível = maior N cuja regra é satisfeita, sem exigir literalmente os níveis abaixo | **Confirmada** (a cumulatividade já está escrita nas regras; G27 1 e 2 são excludentes por desenho) |
| 2 | "presente" = `value_bool` true ou `value_num` qualquer | **Corrigida em parte**: `value_num = 0` não pode satisfazer critério positivo de magnitude |
| 3 | `legal_floor:` exclui em qualquer rubrica | Confirmada |
| 4 | conflito genérico `declares_no_*` + nível ≥ 1 | **Corrigida**: declaração com qualificador de escopo parcial não é declaração de ausência nem gera conflito; o casamento por slug-base também a faz disparar o nível 0 |
| 5 | provisório se **qualquer** observação da célula não for confirmada | **Corrigida, sem efeito hoje**: devem contar só as que sustentam o nível |
| 6 | G27: só `climate` para clima; sem qualificador rejeita | Confirmada |
| 7 | G13 nível 3: variante "quadro total" não lida | Confirmada (conservadora) |
| 8 | S38 transitório | Confirmada |
| 9 | S23 marca "atributos não mencionados" | Confirmada |
| 10 | nível 0 só sem nível ≥ 1 | Confirmada |
| 11 | célula com passada e sem observação: `not_collected` se a nota não for `not_available` | **Corrigida, só rótulo**: com passada, silêncio é `not_disclosed` |

**Pedidos de mudança de código ao architect (não mexi em `src/`):**

- **C-1 (necessário para o resultado recomendado).** Em `seib.scoring.rubrics.derive_cell` (ou em
  `engine_v03.build_context`), descartar antes da derivação as observações cuja chave
  `(indicator_id, entity_id, fiscal_year, slug completo)` esteja em `criterion_exclusions` do arquivo de rubricas
  (`fiscal_years` é lista), anotando em `notes` "N observação(ões) excluída(s) por criterion_exclusions (<kind>)" e
  gravando os `version_id` excluídos numa coluna nova ou em `flags`. `config.load_v03` passa a ler o bloco (já está no
  YAML; `_RubricsFile` aceita campos extras) e valida: indicador do scoring set, entidade do conjunto de referência,
  `kind ∈ {legal_floor, context, partial_declaration}`. Teste: uma célula com e sem a exclusão. A simulação que usei é
  exatamente isso, em memória (`scratchpad/s/run_patched.py`, 30 linhas).
- **C-2.** Em `Obs.true`/`Obs.num`, exigir `value_num > 0` para `supplier_social_assessment_coverage_quantified`,
  `supplier_social_findings_remediation_disclosed#*`, `supplier_social_capacity_programme_coverage` e
  `ethics_training_coverage_quantified`. Sem efeito no lote .c11 depois de C-1.
- **C-3.** Conflito só para (a) a regra explícita do E19 e (b) `declares_no_*` **sem qualificador** (ou com
  qualificador de conteúdo do nível 0 listado na rubrica — hoje os do G24) junto com nível ≥ 1; declaração com outro
  qualificador não dispara nível 0 nem conflito. Evita repetir à mão as exclusões `partial_declaration`.
- **C-4.** `provisional` calculado sobre as observações usadas pelos critérios do nível disparado (`Obs.used`
  filtrado), não sobre `o.rows`. Sem efeito hoje.
- **C-5.** Célula com passada registrada e sem observação de critério → `not_disclosed` (hoje sai `not_collected` em
  SF G24 2025, PF G24 2025, Viva E19 2025 e BF G13 2024 depois de C-1). Só rótulo.

Parâmetros do `pilot_v0.8.yaml`: não mudei nenhum. Observação para decisão: o teto de rubricas (50%) é aplicado ao peso
**de grupo**; na empresa, quando falta uma unidade não-rubrica, a parcela de rubrica passa de 50% (2025: PF G 57%, TGG e
Viva S 67%; 2024: PF G e SATS G 57%). Se o architect quiser o teto também por empresa, é parâmetro novo (não existe hoje).

## 4. Passadas, tabela harmonizada v0.8 e pilot

### 4.1 Regra das passadas não uniformes

Regra única (cabeçalho de `rubric_passes_v0.1.yaml`): a célula é registrada quando todas as fontes de
`collection_sections` foram lidas **ou** quando a fonte não lida não pode mudar o resultado da célula (o que ela traria
é piso para a empresa, só pode vir de fonte lida, ou a fonte lida tem declaração explícita e abrangente). Se a fonte não
lida **pode** mudar o resultado, a célula não é registrada (seria limite inferior, W-1). Alternativas rejeitadas:
registrar tudo com ressalva (pontua limite inferior) e não registrar nada com fonte faltante (descarta células que a
fonte faltante não altera).

| Não uniformidade | Células | Decisão |
|---|---|---|
| Viva 2024 sem as políticas do exercício | S23, G13, G39 2024 | **Não registradas** (a versão vigente no FY2024 pode ter conteúdo diferente) |
| Viva: Modern Slavery Statement não coletado | S38 2024 e 2025 | **Não registradas** |
| PF sem Global Vendor Code (anti-bot) | S38 2024 e 2025 | **Não registradas** (o código poderia sustentar o nível 0) |
| SATS: relato da Lei de Transparência do FY2025 não coletado | S38 2025 | **Não registrada** |
| BF: Speak-Up Policy e Code of Conduct em PDF sem texto | S23 2024 e 2025 | **Não registradas** (a política pode declarar operador externo) |
| BF: Code of Conduct sem texto | G13 2024 e 2025 | Registradas com ressalva (código não traz cobertura do exercício) |
| SF sem código de ética / política de fornecedores | S23, G13, S38 | Registradas com ressalva ((b) e previsão de treinamento são piso; cobertura viria do RS, lido) |
| SATS sem relatório de remuneração separado | G27 2024 e 2025 | Registradas com ressalva (GOV-3 declara ausência de integração em todos os incentivos) |

Total: 74 células registradas, 10 não registradas.

### 4.2 Harmonizada v0.8 e pilot

- O lote .c11 só tem observações de critério (287 em Silver, 301 linhas de staging com 14 duplicatas de chave
  fundidas, nenhuma em quarentena): **nenhuma linha quantitativa muda**. Rubricas não passam pela tabela.
- Única linha alterada: **PX-E16-MEMBEST Planet Fitness 2025** `exclude/estimated` → `use` com marca **ESTIMATIVA**
  (exceção X-05; proxy de prioridade 2 já admitido). Não é usado: o PX-E16-PERCLUB (prioridade 1, `use` desde a v0.7)
  está disponível. PX-E16-MEMBEST 2024 continua fora (E16 2024 tem 2 pares; R2).
- Prefixos conferidos em todas as linhas `use` das seis em 2024-2025 (LIMITE INFERIOR, LIMITE SUPERIOR, ESTIMATIVA,
  PROVISÓRIO, PERÍMETRO APROXIMADO). E02 BF 2024 cita "estimativa parcial da empresa" em minúsculas e fica sem prefixo,
  como manda o teste 7 da especificação.
- `pilot_v0.8.yaml`: só `harmonized_inputs_file` → v0.8 e `method_v03.rubrics_file` → v0.3. O `MethodV03` é estrito e
  não tem campo para o arquivo de pisos (registrado em comentário).

## 5. Níveis de rubrica por empresa (recomendado = motor + C-1)

Todas as observações são `ai_extracted` sem segunda leitura: **todo nível ≥ 2 sai PROVISÓRIO**. "—" = sem nível
(categoria entre parênteses); "s/p" = sem passada registrada.

### 5.1 Exercício 2025

| Rubrica (publicação) | Smart Fit | Basic-Fit | Planet Fitness | The Gym Group | SATS | Viva Leisure |
|---|---|---|---|---|---|---|
| **E19** (plena, 4) | **0** — RS2025 p.36: "meta" sem redução quantificada nem prazo | **0** — AR2025 p.40: "do not have ... climate-related targets"; compromisso SBTi (p.30) sem meta | — (not_disclosed; fora do painel SBTi) | **3 PROV** — SR2025 p.19: −50% Esc. 1+2 vs 2019 até 2030; painel SBTi "Validated Targets" | **1** — SR2025 p.52: −30% até 2030, base 2022; sem SBTi | — (sem meta) |
| **S23** (plena, 5) | **1** — RS2025 p.72 e FRE 2026 5.4(b)(i) p.195: canal "administrado por uma empresa independente"; (b) é piso | s/p | **1** — Code of Ethics p.17: NAVEX, "outside organization"; Listen360 excluído | **0** — ARC Report p.39: portal para colaboradores (atributos não mencionados) | **1** — SR2025 p.65: canal aberto a "the public, our members and our employees"; equipe interna | **0** — Whistleblower Policy 4(a): oficiais internos (rev. 18/06/2025) |
| **S38** (retirada: empate) | 0 — RS2025 p.63: conformidade contratual, sem pontuação social | 0 — AR2025 p.72: seleção "do not take into account social ... criteria" | s/p | 0 — MSA FY2025 p.2: Código de Fornecedores, "no formal KPIs" | s/p | s/p |
| **G13** (plena, 6) | **2 PROV** — RS2025 p.74: 65,37% dos líderes no Brasil concluíram anticorrupção | **1** — AR2025 p.53: (re)treinamento anual obrigatório a partir de 2025; sem % | **2 PROV** — ESG 2025 p.35: 100% do CSC (sede) | **1** — AR2025 p.46: obrigatório anual para todos; sem % | **1** — SR2025 p.68: obrigatório para todos; % só de funções em risco = piso ESRS | **1** — Code of Conduct 1.2 e ABC Policy 8(b) (rev. 18/06/2025) |
| **G24** (só dado, 2) | — | 0 — AR2025 p.30 (MDR-T, voluntário): "not defined any specific targets" | — | — (metas sem ano-base) | 0 — SR2025 p.39: alvos relativos, sem valor-alvo | — |
| **G27** (plena, 5) | **0** — FRE 2026 8.1 p.259: "não considerou indicadores ASG" | **1** — Rem. Report p.139: KPI do CFO "automated sustainability reporting" (10%) | **0** — Proxy 2026 p.41 e p.43: STI e LTI só financeiros | **2 PROV** — Rem. Report p.43: % de membros com 4+ visitas/mês (10%) e engajamento (10%), com metas; LTI de um exercício = teto 2 | **0** — SR2025 p.34 (GOV-3): "no integration of sustainability matters" | — (KPIs individuais do STI sem conteúdo) |
| **G39** (plena, 5) | — (mandato do Comitê de Auditoria = contexto) | **1** — AR2025 p.28-29: supervisão nos regimentos do Supervisory Board; informado anualmente | **2 PROV** — Proxy 2026 p.31 (NCGC: ESG oversight); ESG 2025 p.34: "quarterly updates" do CCAO | **3 PROV** — AR2025 p.39-40: Sustainability Committee, ≥ 3 reuniões/ano, 3 em 2025, metas revisadas; p.21: CPO | **1** — SR2025 p.34 e p.26: Sustainability Committee por mandato do conselho; Audit Committee; sem cargo nomeado | **1** — ARC Charter 3.3(b)(iv): riscos ambientais e sociais |

### 5.2 Exercício 2024

| Rubrica (publicação) | Smart Fit | Basic-Fit | Planet Fitness | The Gym Group | SATS | Viva Leisure |
|---|---|---|---|---|---|---|
| **E19** (só dado, 2) | — | 0 — AR2024 p.42: "will be defined in 2025" | — | 3 PROV — SR2024 p.23 e p.41 | — (ano-base da meta não declarado; AD-1/AD-8) | — |
| **S23** (plena, 4) | **1** — RS2024 p.79: "Gerido por empresa terceirizada" | s/p | **1** — NAVEX (Code of Ethics vigente no FY2024) | **0** — ARC Report p.46 | **1** — SR2024 p.62: público e membros | s/p |
| **S38** (plena, 4; baixa discriminação) | **0** — RS2024 p.52: cláusulas contratuais | **0** — AR2024 p.73 | s/p | **0** — MSA FY2024 p.2 | **1** — Relato de direitos humanos FY2024 p.11: 72 fornecedores avaliados (~3.000 no total; marca) | s/p |
| **G13** (plena, 4) | **2 PROV** — RS2024 p.82: 3% (só novos contratados; liderança) | — (declaração parcial excluída) | **1** — ESG 2024 p.32: 100% sem perímetro declarado | **1** — AR2024 p.57 | **1** — % só de funções em risco (piso) | s/p |
| **G24** (retirada: empate em 0) | 0 — RS2024 p.39-40: metas de atividade | 0 | 0 — LED até 2027 (atividade) | — | 0 | — |
| **G27** (plena, 5) | **0** — FRE 2025 8.1 p.263 | **2 PROV** — Rem. Report 2024 p.142: −8% de energia por clube, peso 10% (CEO e CFO) | **0** — Proxy 2025 | **2 PROV** — Rem. Report p.50: visitas 10%, engajamento 10% | **0** — SR2024 p.30 (GOV-3) | — |
| **G39** (plena, 4) | — | **1** — AR2024 p.29-30 | **2 PROV** — Proxy 2025 (NCGC); ESG 2024 p.31 (trimestral, CCAO) | **3 PROV** — AR2024 p.47 (3 reuniões; atividades); p.25 (CDSO) | **1** — SR2024 p.31 | s/p |

Mudanças em relação ao motor puro (12 células): PF S23 2→1 (2024, 2025); SATS G13 2→1 (2024, 2025); BF G13 2025
conflito→1; BF G27 2025 conflito→1; BF G13 2024 0→—; TGG G27 2025 3→2; Viva G27 2025 1→—; SF G39 1→— (2024, 2025);
SATS E19 2024 1→— (o E19 2024 cai de indicativo para só dado).

## 6. Resultado (recomendado: motor 0.8.0 + C-1 simulado)

Execução: cópia de `data/silver` e `data/staging` em diretório temporário; `pilot_v0.8.yaml`; código de saída 0 nas
seis execuções (motor puro, recomendado e quatro variantes). Nenhum diretório padrão tocado.

### 6.1 Pilares — 2025

c = cobertura avaliada; c* = estrutural; ι = parcela indicativa; rub = parcela de rubrica no peso efetivo da empresa.

| Empresa | E | S | G | ESG |
|---|---|---|---|---|
| Smart Fit | 39,58 plena · c 1,00 · c* 0,50 · baixo | 29,15 indicativa · c 1,00 · c* 0,25 · ι 0,50 · médio | 17,46 plena · c 0,71 · c* 0,53 · médio | **28,19 indicativa · baixo** |
| Basic-Fit | 47,92 plena · c 1,00 · c* 0,50 · alto | 25,00 indicativa · c 0,50 · c* 0,17 · ι 1,00 · baixo (1 tema) | 47,90 plena · c 1,00 · c* 0,83 · alto | **39,89 indicativa · baixo** |
| Planet Fitness | 0,00 indicativa · c 0,63 · c* 0,31 · proxy 0,20 · médio | sem nota (1 unidade) | 55,41 plena · c 0,88 · c* 0,78 · médio | **29,84 indicativa · baixo** (E+G, renormalizada) |
| The Gym Group | 68,75 plena · c 1,00 · c* 0,50 · médio | 25,00 plena · c 0,75 · c* 0,17 · ι 0,33 · médio | 48,33 plena · c 1,00 · c* 0,83 · médio | **46,29 plena · médio** |
| SATS | 52,08 plena · c 1,00 · c* 0,50 · alto | 66,65 indicativa · c 1,00 · c* 0,25 · ι 0,50 · médio | 49,02 plena · c 1,00 · c* 0,83 · alto | **56,11 indicativa · médio** |
| Viva Leisure | sem nota (0 unidades) | 8,33 plena · c 0,75 · c* 0,17 · ι 0,33 · médio | 44,32 plena · c 0,83 · c* 0,70 · alto | **26,33 indicativa · baixo** (S+G, renormalizada) |

### 6.2 Pilares — 2024

| Empresa | E | S | G | ESG |
|---|---|---|---|---|
| Smart Fit | sem nota (1 unidade) | 20,82 indicativa · c 1,00 · c* 0,50 · médio | 17,46 plena · c 0,71 · c* 0,53 · médio | **19,14 indicativa · baixo** (S+G) |
| Basic-Fit | 100,00 indicativa (só Energia; E02 e E05) · c 1,00 · c* 0,25 · médio | 16,67 indicativa · c 0,75 · c* 0,42 · baixo | 53,75 plena · c 0,83 · c* 0,58 · médio | **54,65 indicativa · baixo** |
| Planet Fitness | 0,00 indicativa · c 1,00 · c* 0,25 · médio | sem nota | 50,48 plena · c 0,88 · c* 0,78 · alto | **27,18 indicativa · baixo** (E+G) |
| The Gym Group | sem nota (1 unidade) | 8,33 plena · c 0,75 · c* 0,42 · médio | 47,08 plena · c 1,00 · c* 0,83 · médio | **27,71 indicativa · baixo** (S+G) |
| SATS | 37,50 indicativa · c 1,00 · c* 0,25 · médio | 66,65 indicativa · c 1,00 · c* 0,50 · médio | 48,40 plena · c 0,88 · c* 0,78 · alto | **51,52 indicativa · médio** |
| Viva Leisure | sem nota | sem nota | 58,75 indicativa (1 tema) · c 0,50 · médio | **sem ESG** (só G) |

### 6.3 Ranking ESG e médias

| Posição | 2025 | 2024 |
|---|---|---|
| 1 | SATS 56,11 (empate técnico: nenhum) | BF 54,65 (empate técnico com SATS) |
| 2 | TGG 46,29 (plena; empate técnico com BF) | SATS 51,52 |
| 3 | BF 39,89 | TGG 27,71 (empate técnico com PF) |
| 4 | PF 29,84 (empate técnico com BF, SF, Viva) | PF 27,18 |
| 5 | SF 28,19 (empate técnico com PF, Viva) | SF 19,14 |
| 6 | Viva 26,33 | — (Viva sem ESG) |

| Medida (base: todas com nota) | 2025: n · média · mediana · melhor · pior · SF − média | 2024: n · média · mediana · SF − média |
|---|---|---|
| E | 5 · 41,66 · 47,92 · TGG 68,75 · PF 0,00 · −2,08 | 3 · 45,83 · 37,50 · SF sem nota |
| S | 5 · 30,83 · 25,00 · SATS 66,65 · Viva 8,33 · −1,68 | 4 · 28,12 · 18,75 · −7,29 |
| G | 6 · 43,74 · 48,12 · PF 55,41 · SF 17,46 · −26,28 | 6 · 45,99 · 49,44 · −28,53 |
| ESG | 6 · 37,77 · 34,86 · SATS 56,11 · Viva 26,33 · −9,58 | 5 · 36,04 · 27,71 · −16,90 |

Base "só plenas": ESG 2025 tem uma empresa (TGG); G 2025 tem as seis (média 43,74).

### 6.4 Motor puro (sem C-1), para comparação

ESG 2025: SATS 58,05 · TGG 48,23 · BF 42,45 · PF 29,84 · SF 29,24 · Viva 25,41 (mesma ordem). ESG 2024: SATS 53,11 ·
TGG 46,90 · BF 36,51 · PF 27,18 · SF 20,65 (TGG 2º e BF 3º, contra BF 1º e TGG 3º no recomendado). A diferença de
2024 vem quase toda do E19 2024 (ver §7).

### 6.5 Sensibilidade C01–C19 (posição ESG; recomendado)

| Empresa | 2025: oficial · faixa · cenários com posição · classe | 2024: oficial · faixa · classe |
|---|---|---|
| SATS | 1 · 1–2 · 18/19 · estável | 2 · 1–2 · estável |
| TGG | 2 · 1–4 · 18/19 · instável (C04 sem rubricas: 4º) | 3 · 3–5 · moderada |
| BF | 3 · 2–3 · 18/19 · estável | 1 · 1–2 · estável |
| PF | 4 · 3–6 · 17/19 · instável | 4 · 3–6 · instável |
| SF | 5 · 4–6 · 18/19 · moderada | 5 · 4–6 · moderada |
| Viva | 6 · 5–6 · 15/19 · instável (sem posição em C02, C04, C17) | sem posição oficial (posição só em C05 e C06) |

Posições 2025 por cenário (SF, BF, PF, TGG, SATS, Viva): C00 5·3·4·2·1·6; C02 4·3·–·1·2·–; C03 5·3·4·2·1·6;
C04 5·2·3·4·1·–; C05 4·3·5·2·1·6; C06 6·3·4·2·1·5; C07 4·3·5·2·1·6; C08 4·3·6·2·1·5; C09 5·3·4·2·1·6; C10 igual
ao oficial; C11 6·3·4·2·1·5; C12–C15 iguais ao oficial; C16 4·3·5·2·1·6; C17 4·3·5·1·2·–; C18 4·3·5·2·1·6; C19 igual
ao oficial. C01 (regras v0.7) não gera ESG. Grupo 2025: mesmo top 3 em 17 de 18 cenários elegíveis, mesma ordem em
15; tau de Kendall mediano 0,87. 2024: mesmo top 3 em 11 de 17, mesma ordem em 10.

### 6.6 Conferência à mão — Smart Fit 2025 (contra `indicator_scores` e `pillar_scores`)

- **E**: temas avaliados Energia (E02, E05) e Clima (E16, E19) → w = ½ × ½ = 0,25 cada; rubrica 0,25 ≤ 0,50 (sem
  teto). Notas 50 · 75 · 33,3333 · 0 → (158,3333) × 0,25 = **39,5833** ✓. c = 1; c* = 0,125 × 4 = **0,50** ✓ (estrutura
  de 4 temas; Água e Resíduos sem nota). Parcela fraca 0,75 (três LIMITES) > 0,50 → confiança **baixo** ✓.
- **S**: temas Trabalhadores (S02, S08) e Saúde (S23); S38 retirada → w = 0,25 · 0,25 · 0,50; ρ = 0,50 (não excede).
  0,25 × 50 + 0,25 × 0 + 0,5 × 33,3 = **29,15** ✓. ι = 0,50 (S02 indicativo, S08 indicativo forçado) não é < 0,50 →
  **indicativa** ✓; c* = 3/12 = **0,25** ✓.
- **G**: quatro temas; w0 = 1/16 para G01, G03, G05, G09 e ¼ para G13, G27, G39; ρ = 0,75 > 0,50 → rubricas × 2/3 =
  0,1667, demais × 2 = 0,125 ✓. SF: G01 0, G03 0, G09 10 (LIMITE INFERIOR), G13 66,7 (PROVISÓRIO), G27 0; G05 e G39
  sem nota. c = 3 × 0,125 + 2 × 0,1667 = **0,7083** ✓; nota = (1,25 + 11,1167) / 0,7083 = **17,459** ✓.
- **ESG**: 0,30 × 39,5833 + 0,35 × 29,15 + 0,35 × 17,4588 = **28,188** ✓; indicativa (S indicativa); confiança =
  pior pilar (E baixo) ✓.

## 7. Onde a nota depende de método e não de dado

Sem amenizar:

1. **Peso das rubricas (julgamento do analista sobre texto, não dado reportado).** Parcela de rubrica no peso efetivo,
   2025: E 25% (BF, SATS, SF, TGG); S 50% (SATS, SF) e **67% (TGG, Viva)**; G 40% (Viva), 47% (SF), 50% (BF, SATS,
   TGG), **57% (PF)**. Na nota ESG 2025: SF 42%, SATS 43%, TGG 48%, Viva 53%, PF 31%, BF 25%. O teto de 50% vale para o
   peso de grupo; por empresa ele é excedido em três células pilar × empresa em 2025 (PF G, TGG S, Viva S) e em duas em
   2024 (PF G, SATS G). Sem rubricas (C04) a TGG cai de 2º para
   4º e a Viva perde a posição.
2. **Parcela indicativa.** S é indicativa para SF, BF e SATS (ι = 0,50 a 1,00); S08 é indicativo por decisão (adendo do
   architect) e, invertido (C17), troca SATS e TGG no topo e tira a Viva do ranking. **Cinco de seis notas ESG 2025 são
   indicativas**; em 2024, todas.
3. **Parcela provisória** (nível ≥ 2 sem segunda leitura): G 2025 PF 38%, TGG 33%, SF 24%, SATS 13%; E 2025 TGG 25%.
   Nenhuma observação de rubrica teve segunda leitura.
4. **S com um único tema**: em 2025, **uma** empresa com nota de S (Basic-Fit: só Trabalhadores, porque a célula S23
   não tem passada) e a PF sem nota de S; as outras quatro têm dois temas, sendo um deles só a rubrica S23 (no nível 0
   para TGG e Viva). Em 2024 ninguém com nota tem um único tema. O pilar S continua sem dado quantitativo pleno: S02 e
   S08 são indicativos, S17/S18/S30 não têm pares.
5. **Uma decisão de fronteira decide 2024.** Excluir o ano-base do inventário da SATS como ano-base da meta (extensão
   minha da AD-8) deixa o E19 2024 com 2 níveis (só dado): a TGG perde o pilar E e cai de 2º para 3º, a BF sobe de 3º
   para 1º. Contando o ano-base (variante `v_e19`): **SATS 50,89 · TGG 46,90 · BF 39,65 · PF 27,18 · SF 19,14**.
   2025 não muda. Recomendo ao architect decidir esta célula explicitamente.
6. **Pisos não verificados**: retirar as 22 células sem verificação move a TGG de 2º para 3º em 2025 e lhe tira o ESG
   em 2024 (§1.1). O Reino Unido não tem nenhuma célula conferida.
7. **SATS por obrigação ou voluntária**: se a CSRD norueguesa não valia para o exercício, o G13 da SATS volta a 2: ESG
   2025 56,11 → 58,05; 2024 51,52 → 53,74; nenhuma posição muda.
8. **Smart Fit, mandato de supervisão**: se o mandato do Comitê de Auditoria ("riscos que possam afetar a sua
   sustentabilidade") fosse aceito, SF G39 = 1: ESG 2025 28,19 → 29,24 (continua 5ª); 2024 19,14 → 20,65. O
   "validar este relato / examinar temas materiais" do conselho (RS2025 p.66) foi gravado como contexto pelo coletor;
   aceitá-lo exigiria nova observação de critério em Silver.
9. **Silêncio, células sem passada e ausência ≠ zero**: a BF não tem S23, e por isso o S dela é de um tema só; na
   penalização (C05) a SF sobe para 4º e a PF cai para 5º; na imputação pela mediana (C06) a SF cai para 6º.
10. **Pesos E/S/G**: pesos iguais (C07) e 40/30/30 (C08) põem a SF à frente da PF (4º); com 40/30/30 a PF cai para
    último. A PF e a SF estão em empate técnico com a Viva em 2025: a ordem 4º-6º não é robusta.

## 8. O que não foi verificado

- AR2024 p.28 da Basic-Fit (ESRS voluntário): só a afirmação do coletor.
- Vigência norueguesa da CSRD para o exercício 2024/2025 (contradição do research não resolvida).
- Versão do Regulamento do Novo Mercado vigente em 2024-2025 e a própria listagem da Smart Fit no segmento (citada no
  FRE 2026 segundo o architect; não li o FRE).
- Nenhum trecho foi relido no PDF original nesta tarefa: os níveis vêm das observações .c11 (trechos, páginas e flags
  dos coletores). Não há segunda leitura de nenhuma observação.
- 22 células de piso legal `unverified` (todas as do Reino Unido).
- A lista numerada de "leituras" do data-engineer (não localizada; revisei as onze leituras do código).
- `uv run pytest`: uma falha, `tests/test_scoring_v08.py::test_real_pilot_v08_loads_and_v07_default_unchanged`, que
  afirma `not b.v03.passes` (registro de passadas vazio). Ela é consequência direta de preencher
  `rubric_passes_v0.1.yaml`, que foi pedido; o teste tem de ser atualizado por quem cuida de `tests/` (por exemplo,
  para 74 células registradas). Nenhuma outra falha ou erro listado (a falha esperada de `cycle3_legal_sources.yaml`
  não apareceu).

## 9. Reprodução

```
# cópia temporária de data/silver e data/staging em <tmp>/data
uv run seib-score --config config/scoring/pilot_v0.8.yaml --data-dir <tmp>/data --export-dir <tmp>/exp1   # motor puro
uv run python <scratchpad>/s/run_patched.py <tmp>/data <tmp>/exp2                                       # + C-1 em memória
```

Variantes: `run_patched.py ... "E19:sats:ghg_target_base_year"` (ano-base SATS 2024 aceito);
`... "G13:sats:ethics_training_coverage_quantified" "G13:sats:ethics_training_periodicity_declared"` (SATS voluntária);
`... "G39:smartfit:board_esg_oversight_assigned#audit_committee"` (SF G39 aceito); `run_unverified.py` (sem células de
piso não verificado).
