# Reauditoria independente da v0.8.1 (método v0.3.1) — Ciclo 3

Data: 2026-11-18. Auditor: `independent-auditor` (somente leitura; execução distinta da que
fez a auditoria da candidata e sem participação em nenhum artefato do Ciclo 3). Transcrição
do relatório entregue ao architect; o texto dos achados é do auditor.

Objeto: `exports/ciclo2/` (motor 0.8.1, gerado em 2026-11-18T06:52:34Z, `config_sha256`
3db23922…), `config/scoring/pilot_v0.8.yaml`, `rubrics_v0.4.yaml` (sha c1393a0f…),
`rubric_passes_v0.2.yaml` (sha 81b439f8…). `rubrics_v0.3.yaml` e `rubric_passes_v0.1.yaml`
intactos (mesmo hash do manifesto da candidata). HEAD `01cf607`; nenhum arquivo commitado de
`config/` alterado; `git status` inalterado durante a auditoria.

## 1. Vereditos por resultado

| Resultado | Veredito |
|---|---|
| Aritmética (pilares, ESG, posições, parcial, médias, lado a lado; 2025 e 2024) | **Validado.** Recomputação independente bate em 100% das células; reexecução do motor idêntica à publicação (34 CSVs, 0 linhas diferentes) |
| Ranking principal 2025 | **Validado com condições.** SATS 49,31 ≈ The Gym Group 49,21 (empate técnico) > Basic-Fit 35,52 > Smart Fit 25,91. A presença da The Gym Group depende do S08 indicativo (Y-1) e do S23 nível 0 (Z-4). A 1ª posição da SATS depende do G01 provisório (C10) e dos pesos (C07 e C08 põem a The Gym Group em 1º). No C17, Basic-Fit e Smart Fit ficam em empate técnico (Z-13) |
| Ranking 2024 | **Não validado como ordem.** Duas empresas em empate técnico; o C24 põe a The Gym Group em 1º, o C23 põe a SATS em 1º |
| ESG parcial | **Validado** na aritmética e na separação. Ressalva: a nota parcial 62,25 da The Gym Group no C17 é a maior da tabela e pode ser lida como liderança |
| Pilar E | **Validado com condições.** "Plena" significa 2 de 4 temas (cobertura estrutural 0,50, no limite). Três valores da Smart Fit são limites. E19 nível 3 da The Gym Group conferido no painel SBTi |
| Pilar S | **Validado com condições.** Nenhum S é pleno. O S de 2025 é 50% o S23 binário, 25% o S08 (definições não homogêneas) e 25% o S02 (3 pares) |
| Pilar G | **Validado com condições.** Assimetria remanescente no G39 níveis 2 e 3 (Z-3); G01 da SATS provisório; G13 retirado por empate nos dois anos |
| Rubricas v0.4 | **Validado com condições.** Tabela antes × depois aplicada exatamente; P1/P2 coerente e aplicado por chave às seis (43 chaves, 0 órfãs). Restam Z-3, Z-5, Z-11; nenhuma muda posição |
| Sensibilidade | **Validado com lacunas.** C17, C23, C24, C20 conferidos por recomputação. O C22 de 2025 perdeu o efeito por causa de Z-1. Faltam cenários de S23 isolado e de G39 simétrico |
| Apresentação | **Validado com condições** (Z-2, Z-6, Z-7, Z-8, Z-13) |

## 2. Esperado × recalculado

Script próprio a partir dos valores brutos e dos níveis de `indicator_scores.csv`: percentis
por posto médio, pesos por tema, teto de 0,50 para rubricas, pilar, ESG renormalizado,
ranking de três pilares e empate pela faixa C07–C09.

**2025**

| Empresa | E | S | G | ESG | Situação | Confere? |
|---|---|---|---|---|---|---|
| SATS | 52,075 | 50,00 | 46,2417 | 49,3071 | 1º (empate técnico com The Gym Group) | sim |
| The Gym Group | 68,75 | 25,00 | 56,675 | 49,2112 | 2º (empate técnico com SATS) | sim |
| Basic-Fit | 47,9167 | 12,50 | 47,90 | 35,515 | 3º | sim |
| Smart Fit | 39,5833 | 29,15 | 10,9429 | 25,9075 | 4º | sim |
| Viva Leisure | — | 8,3333 | 45,5444 | 26,9389 | parcial S+G | sim |
| Planet Fitness | 0,00 | — | 49,0571 | 26,4154 | parcial E+G | sim |

Médias 2025: principal 39,9852 (mediana 42,3631); todas 35,5492 (mediana 31,2269); E 41,665
(n = 5), S 24,9967 (n = 5), G 42,7269 (n = 6). Empate técnico: diferença SATS–The Gym Group
0,096 < faixa 5,58; Basic-Fit–The Gym Group 13,7 e Smart Fit–Basic-Fit 9,6 maiores que as
faixas.

**2024**

| Empresa | ESG | Situação | Confere? |
|---|---|---|---|
| Basic-Fit | 52,9688 | 1º (empate técnico com SATS; diferença 5,48 < faixa 13,44) | sim |
| SATS | 47,4937 | 2º | sim |
| The Gym Group | 31,8792 | parcial S+G | sim |
| Planet Fitness | 27,1846 | parcial E+G | sim |
| Smart Fit | 15,8839 | parcial S+G | sim |
| Viva Leisure | — | sem ESG | sim |

Médias 2024: principal 50,2312; todas 35,082 (mediana 31,8792); E 45,83; S 24,996 (mediana
16,66); G 45,66 (mediana 51,81).

**Cenários conferidos por recomputação**

- C17 2025: SATS 49,31 · Basic-Fit 31,14 · Smart Fit 30,28; The Gym Group parcial 62,2481;
  Viva sem ESG. C17 2024: Basic-Fit 48,59 · SATS 47,49; parciais Smart Fit 22,13, The Gym
  Group 27,71, Planet Fitness 27,18.
- C24 2024: The Gym Group 49,8154 · SATS 46,8637 · Basic-Fit 37,9688.
- C23 2025: SATS 59,70 · The Gym Group 41,71 · Basic-Fit 40,52 · Smart Fit 29,94. C23 2024:
  SATS 53,83 · Basic-Fit 52,97.

## 3. Status de Y-1 a Y-17

| # | Status | Evidência e avaliação |
|---|---|---|
| Y-1 (Crítico) | **Não corrigido; mitigado** | `force_indicative: [S08]` continua (`pilot_v0.8.yaml:231`). Versão C17 publicada lado a lado. Pendente do usuário. A preferência registrada do usuário ("nota frágil com ressalva") trata de manter notas dentro das regras, não de inverter a V-2. Severidade mantida para uso externo |
| Y-2 | Corrigido (pendente de confirmação) | `ranking_scope: all_pillars`. Sem o S23, a The Gym Group vira parcial (62,25) e não sobe no ranking principal. Há teste dedicado |
| Y-3 | Corrigido; defensável | Smart Fit G39 = 1 em 2024 e 2025 pela via (ii). RS2025 p.66 e RS2024 p.74–75 conferidos. Sem assimetria no nível 1 |
| Y-4 | Corrigido | FRE 2026 p.256–261: metas incluem NPS, sem métrica de empregados. Regra única |
| Y-5 | Corrigido com ressalva | Basic-Fit e The Gym Group no nível 0; passada da Basic-Fit com políticas não lidas (Z-11) |
| Y-6 | Corrigido | `full_min_structural_coverage: 0.50`; nenhum S pleno |
| Y-7 | Corrigido (pendente de confirmação) | P1/P2 em `rubrics_v0.4.yaml:57-91`; 43 chaves, 0 órfãs; S23 com teto 1 para todas |
| Y-8 | Corrigido | R-2 em `rubrics.py:302-316`; G13 retirado por empate. Resíduo: Z-5 |
| Y-9 | **Não corrigido** | 7 pisos britânicos seguem `unverified`. A marca "condicional" não existe nas saídas (Z-6). No C21b a The Gym Group cai para parcial (36,35) em 2025 |
| Y-10 | **Parcialmente corrigido** | 17 eventos `confirmed` correspondem às quatro células de 2025. As de 2024 com nível ≥ 2 seguem provisórias (5). Um evento atribui ao auditor leitura que não ocorreu (Z-1) |
| Y-11 | Parcialmente corrigido | (a), (c), (f), (g) corrigidos; (b) com explicação errada (Z-8); (d) só cobre notas ≤ 10; (e) rótulos antigos |
| Y-12 | Parcialmente corrigido | C20–C24 e C21b entraram; faltam S23 isolado (Z-4) e G39 simétrico (Z-3) |
| Y-13 | Corrigido como decisão de fronteira | AD-15 e C24 |
| Y-14 | Parcialmente corrigido | C23 existe; a marca na apresentação não (Z-7) |
| Y-15 | Corrigido | Rótulo do E = 0,0 da Planet Fitness presente |
| Y-16 | Corrigido | Comentários atualizados |
| Y-17 | Sem regressão | Ver §4 |

## 4. Regras novas do motor

- Ranking só com três pilares: nenhuma empresa sobe no ranking principal ao perder um pilar.
  Persiste incentivo dentro do pilar: o silêncio no S23 favorece a nota (Z-4).
- R-1 a R-3 só valem com rubricas ≥ 0.4. Reexecução com rubricas v0.3, passadas v0.1,
  `ranking_scope: any`, sem cobertura estrutural e Silver anterior ao `.c12`: pilares, ESG,
  rankings e grupos idênticos à `ciclo3_candidato`.
- C20–C24 alteram só o que declaram (C21 é igual ao C04; C24 só altera 2024).
- `pilot_v0.7.yaml` no motor 0.8.1: tabelas de nota idênticas a `exports/ciclo2/_v0.7/`.
  "Byte a byte" é exagero (Z-10).

## 5. Achados novos

| # | Severidade | Achado | Efeito recalculado | Correção recomendada | Responsável |
|---|---|---|---|---|---|
| Z-1 | Importante | Evento `confirmed` da versão `e0a898f8-…` (linha do painel SBTi, E19 The Gym Group 2025) atribui ao auditor uma leitura que não ocorreu; o próprio evento diz que a linha não foi aberta. Sem ele a célula seria provisória. O auditor abriu agora a linha no xlsx local: "The Gym Group plc — Validated Targets — 1.5°C — 2030; net zero 2045". Conteúdo confere; só o registro estava errado | Nenhum na nota oficial. C22 2025 com a célula provisória: SATS 49,31 · The Gym Group 44,21 · Basic-Fit 35,52 · Smart Fit 25,91 (o empate técnico desaparece) | Novo evento com a origem correta, sem apagar o anterior; eventos devem dizer quem gravou e quem leu | architect |
| Z-2 | Importante | Relatório chama de "aprovadas pelo usuário" regras que o próprio §7 dá como pendentes; manifesto, RANKING e dashboard só declaram pendente o S16→S17 | Não muda nota. As três decisões juntas definem o topo de 2025 (a candidata dava SATS 56,11 isolada) | Corrigir o título; incluir as três em `pending_user_approval`; exibi-las no RANKING e no dashboard | architect; data-engineer |
| Z-3 | Importante | G39 níveis 2 e 3: "informed annually" da Basic-Fit conta como periodicidade, "reuniões anuais" da Smart Fit 2024 não; cargos da The Gym Group contam, os da Basic-Fit e da Smart Fit não | Leitura simétrica ampla: 2025 Basic-Fit 38,44 (3º); 2024 Basic-Fit 58,81 (1º); Smart Fit 2024 parcial 20,66. Nenhuma posição muda, nem com a leitura estrita | Decidir a regra de cargo e de periodicidade anual e aplicá-la às seis; cenário publicado até lá | esg-specialist; architect |
| Z-4 | Importante | Depois do piso global, o S23 mede um único atributo (terceiro independente) e vale 50% do S (17,5% do ESG); não tem cenário próprio | Sem o S23: 2025 SATS 66,81 · Basic-Fit 39,89 · Smart Fit 24,46; The Gym Group parcial 62,25; Viva sem ESG. 2024: Basic-Fit 52,97 · SATS 50,41 | Publicar o cenário "S23 isolado"; decidir se rubrica binária ocupa um tema inteiro | esg-specialist; data-engineer; architect |
| Z-5 | Menor | Planet Fitness 2024 G13: perímetro gravado `unstated` contra o texto (ESG 2024 p.32: "100% of team members completed annual compliance trainings"; código aplica-se a todos) | G13 2024 deixa de ser retirado. Principal: Basic-Fit 53,19 · SATS 48,60. Parciais: Planet Fitness 34,02, The Gym Group 29,09, Smart Fit 17,47 | Nova versão em Silver com o perímetro correto e segunda leitura | document-intelligence |
| Z-6 | Importante | "The Gym Group marcada como condicional" e "marca de piso não verificado" não existem nas saídas | C21b 2025: The Gym Group parcial E+G 36,35; principal SATS 54,31 · Basic-Fit 40,52 · Smart Fit 25,74 | Implementar a marca ou corrigir a afirmação | data-engineer; architect |
| Z-7 | Menor | Marca de "nível 0 por declaração de ausência" ausente | — | Exibir a marca | data-engineer |
| Z-8 | Menor | Apresentação: (a) explicação do empate cita "uma leitura de rubrica" quando a regra é a faixa de pesos C07–C09, e é falsa em 2024; (b) notas parciais sem a marca na tabela de sensibilidade; (c) célula ESG sem as duas coberturas; (d) nota de "posição relativa" só para ≤ 10; (e) faixa de estabilidade mistura bases ("Smart Fit 3ª–6ª" junta cenários com 3 a 6 empresas); (f) rótulos "método v0.3, não auditado" antigos | — | Corrigir textos; marcar parcial; nota relativa nos dois extremos | data-engineer |
| Z-9 | Menor | `pilot_v0.8.yaml` editado no lugar depois da auditoria, com `config_version` 0.8.0 em duas configurações diferentes | — | Criar `pilot_v0.8.1.yaml` ou subir a versão; registrar o sha da candidata | data-engineer |
| Z-10 | Menor | Afirmações imprecisas no relatório: lista de rubricas que pontuam; "byte a byte"; "22 não verificadas (Reino Unido inteiro)" — são UK 7, BR 5, AU 5, US 4, NL 1; pendências omitem os 5 pisos do Brasil | — | Corrigir o texto | architect |
| Z-11 | Menor | Passada S23 da Basic-Fit registrada com políticas não lidas, contra a regra W-1 | Sem nível: 39,89 (3ª); com atributo (a): 41,34 (3ª) | Exceção explícita à W-1 ou OCR das políticas | architect; document-intelligence |
| Z-12 | Menor | Observações rejeitadas (818d1b53, f794724a) aparecem na matriz com `coverage_status` "confirmed"; nenhuma nota as usa | — | Corrigir o rótulo de cobertura | data-engineer |
| Z-13 | Menor | Tabela lado a lado sem empate técnico no C17: Basic-Fit 31,14 e Smart Fit 30,28 a 0,86 ponto (faixa 4,79) | "Smart Fit na última posição" não se sustenta nessa versão | Exibir o empate | data-engineer |

## 6. Verificação na fonte (7 células, 6 documentos)

| Documento | Conferido | Resultado |
|---|---|---|
| Smart Fit RS2025 p.66 | G39 nível 1 de 2025 | confere |
| Smart Fit RS2024 p.74–75 | G39 nível 1 de 2024 | confere |
| Smart Fit FRE 2026 p.256–261 | G27 nível 0 | confere |
| Planet Fitness ESG 2024 p.32 | G13 de 2024 | texto existe; perímetro mal gravado (Z-5) |
| Basic-Fit AR2024 p.29–30 | G39 nível 1 de 2024 | confere no PDF; excerto gravado truncado |
| Painel SBTi (xlsx) | E19 nível 3 da The Gym Group | confere; a linha "SATS Ltd." é de Singapura e não é usada |

Nenhum nível novo depende de leitura generosa de uma empresa.

## 7. Regras gerais

Ausência como zero: não há. Nota quantitativa sem valor: 0. Estimativa sem marca: 0.
Exploratória com nota ou no ranking: 0. Arquivo commitado de `config/` editado: nenhum.
Observações rejeitadas usadas em nota: nenhuma.

## 8. O que pode ir a uma banca

**Sem ressalva:** a aritmética; nenhuma nota ESG é plena; Smart Fit com G de 10,94, o último
entre seis (posição relativa, que precisa ser explicada).

**Só com ressalva explícita:** SATS e The Gym Group empatadas no topo de 2025, com a presença
da The Gym Group dependente do S08 e do S23; Basic-Fit em 3º; Smart Fit em último entre as
quatro com três pilares, mas empatada com a Basic-Fit no C17; médias com n = 4.

**Não afirmar:** a ordem SATS × The Gym Group; qualquer ordem de 2024; "The Gym Group é a
melhor" a partir do parcial de 62,25; que o método foi aprovado pelo usuário; que os pisos
legais foram verificados.

## 9. Testes e limites da reauditoria

- `uv run pytest` → 513 passed, 1 xfailed.
- Reexecuções: publicação (idêntica), candidata (idêntica), v0.7 (tabelas de nota idênticas).
- **Não verificado:** dashboard renderizado (só `app.js` e `dashboard_data.js`); pisos legais
  na fonte primária; textos de 2024 da Planet Fitness e da The Gym Group com nível ≥ 2; G13
  da SATS; Viva em geral; AR2024 da SATS; valores quantitativos de entrada (aceitos de
  `indicator_scores`); níveis inalterados desde a auditoria anterior; cenários C05, C06, C16
  e C18 por recomputação própria; o `.xlsx` exportado.

## 10. Questões abertas

1. Usuário: S08 indicativo ou descritivo (Y-1); ranking só com três pilares (Y-2); piso
   global P1/P2 (Y-7).
2. Architect: regra de cargo e periodicidade no G39 (Z-3); S23 binário como tema inteiro
   (Z-4); exceção à W-1 para a Basic-Fit (Z-11).

## 11. Tratamento pelo architect (2026-11-18)

- Z-1: novo evento de verificação gravado em Silver com a origem correta (leitura da linha do
  xlsx pelo auditor nesta reauditoria; gravação pelo architect). O evento anterior permanece.
- Z-2, Z-6 (texto), Z-10: corrigidos em `docs/phase-3/05_RELATORIO_CICLO_3.md`.
- Demais achados: não tratados; listados em `docs/phase-3/06_PROMPT_PROXIMO_CICLO.md`. Motor,
  regras e saídas publicadas não foram alterados depois da reauditoria.
