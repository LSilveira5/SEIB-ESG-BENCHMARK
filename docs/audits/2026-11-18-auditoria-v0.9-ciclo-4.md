# Auditoria independente da candidata v0.9 — Ciclo 4

Data: 2026-11-18. Auditor: `independent-auditor` (somente leitura; sem participação no ciclo).
Transcrição condensada do relatório entregue ao architect; vereditos, números e achados são do
auditor. Objeto: `exports/ciclo4_candidato/` (motor 0.9.0, `pilot_v0.9.yaml`, `rubrics_v0.5.yaml`,
`harmonized_inputs_v0.9.yaml`, `derivations_esg_v2.yaml`), contra a v0.8.1 publicada.

Observação do auditor: durante a auditoria a árvore mudou (criação da v0.10 pelo architect). A
candidata foi reexecutada antes e depois da mudança, com 0 diferenças nas duas. **A v0.10 não foi
auditada neste relatório.**

## 1. Vereditos

| # | Item | Veredito |
|---|---|---|
| 1 | "Nenhuma regra de método mudou"; C27+C28 devolvem a v0.8.1; configurações auditadas intactas | **Validado** |
| 2 | Recomputação de E/S/G/ESG, ranking, parcial, empates, médias e cenários | **Validado** (0 divergências) |
| 3 | AD-17 (SATS G27 nível 1) | **Validado com condições** (V9-3) |
| 4 | AD-18 (S02 da The Gym Group 2025) | **Validado com condições**: dado e linhagem corretos; a entrada na nota fere a regra de robustez (V9-2) |
| 5 | Marcas e apresentação | **Validado com condições** (V9-1, V9-4) |
| 6 | Z-5 (Planet Fitness G13 2024) | **Validado** (assimetria registrada em V9-6) |
| 7 | Lotes .c13/.c14 em Silver | **Validado** (12 de 13 trechos conferidos no documento) |
| 8 | Afirmações do 03_DECISOES_CICLO_4 | **Validado com condições** (omissões em V9-2 e V9-3) |
| 9 | Regras gerais e pytest (520 passed, 1 xfailed) | **Validado** |

## 2. Esperado × recalculado (v0.9, 2025)

| Empresa | ESG publicado | ESG recalculado | E | S | G |
|---|---|---|---|---|---|
| The Gym Group | 52,86 | 52,857 | 68,75 | 35,417 | 56,675 |
| SATS | 52,22 | 52,221 | 52,075 | 50,00 | 54,567 |
| Basic-Fit | 35,52 | 35,515 | 47,917 | 12,50 | 47,90 |
| Smart Fit | 24,45 | 24,449 | 39,583 | 24,983 | 10,943 |
| Viva (parcial S+G) | 26,94 | 26,939 | — | 8,333 | 45,544 |
| Planet Fitness (parcial E+G) | 26,42 | 26,415 | 0,00 | — | 49,057 |

2024: Basic-Fit 52,969 e SATS 50,824 em empate técnico; parciais The Gym Group 31,879, Planet
Fitness 27,185, Smart Fit 15,884. Empates, médias, cenários C17, C25, C26, C27, C28 e a
estabilidade "mesma base" (24 cenários em 2025; 23 em 2024) conferem.

Execução com `pilot_v0.9` + `harmonized_v0.8` e cenário C27 contra o oficial da v0.8.1: 120 de
120 linhas, 0 diferenças.

## 3. AD-17 — alternativas (com a AD-18 mantida)

| Alternativa | 2025 (SATS × The Gym Group) | 2024 (SATS × Basic-Fit) |
|---|---|---|
| Nível 0 (C27) | SATS 49,31 (2ª, empate) × 52,86 | 47,49 (2ª, empate) × 52,97 |
| Nível 1 (AD-17) | SATS 52,22 (2ª, empate) × 52,86 | 50,82 (2ª, empate) × 52,97 |
| Conflito, sem nível | SATS 54,70, **1ª** (empate) × 52,86 | 53,83, **1ª** (empate) × 52,97 |

Texto literal confirmado nos relatórios de remuneração (p.6, FY2024 e FY2025) e nos relatórios
anuais (2024 p.30 e 49; 2025 p.34 e 50). Leitura simétrica com The Gym Group, Basic-Fit e Smart
Fit pela regra AD-11.

## 4. Achados

| # | Severidade | Achado | Efeito | Correção recomendada |
|---|---|---|---|---|
| V9-1 | Importante | Dashboard empacotado e PAINEL_POR_TEMA da candidata gerados antes dos lotes novos: mostram números da v0.8.1 sob rótulo v0.9 | Dois artefatos da mesma versão discordam sobre quem lidera | Reconstruir a partir do JSON final e conferir carimbos |
| V9-2 | Importante | A estimativa do S02 da The Gym Group entra na nota sem passar no teste de robustez da harmonização v0.7 (a ordem com a Smart Fit Brasil 41,0% não é robusta) e é o 4º par que torna o indicador pleno; decisão fora de `pending_user_approval`. A própria Smart Fit publica 45% para o grupo na mesma definição (FRE 2026 p.301): com esse perímetro a ordem fica robusta e nenhuma nota muda | Sem a estimativa (C28): The Gym Group 49,21, SATS 1ª (em empate); Smart Fit S 29,15 e ESG 25,91 | Decisão do usuário, ou S02 da Smart Fit no grupo com o teste registrado, ou C28 oficial |
| V9-3 | Importante | AD-17 é defensável, mas é regra de precedência documental do architect, sem aprovação nem evento de segunda leitura; o documento omite que a alternativa "conflito" é a mais favorável à SATS | Tabela da seção 3 | Listar nas pendências, registrar a alternativa e gravar o evento de verificação |
| V9-4 | Importante | A marca "condicional" segue a jurisdição própria (C21b), não o piso global oficial: pela regra oficial todas as notas com rubricas são condicionais. C21 reordena (2025: SATS 82,17, Basic-Fit 50,00, The Gym Group 48,42, Smart Fit 21,38) | Sugere que SATS e Basic-Fit não dependem de pisos não verificados | Marcar todas ou explicar o escopo; exibir o C21 |
| V9-5 | Menor | A estimativa não aparece no nível ESG | — | Flag "usa estimativa" na nota ESG |
| V9-6 | Menor | Planet Fitness G13 2024: `owned_ops` é todo o quadro da empresa; exigir "group" cria assimetria | Não muda o ranking principal; parciais: Planet Fitness 27,18 → 30,61 ou 34,02 | Regra explícita e cenário |
| V9-7 | Menor | Rótulos de proveniência: método do evento de rejeição de c50ecd30; papéis trocados na transformação 55d910c7; `coverage_status` "confirmed" para o S02 estimado | — | Corrigir os rótulos |
| V9-8 | Menor | Reprodutibilidade: com a Silver atual `pilot_v0.8` não reproduz a v0.8.1 (SATS G27 em conflito); manifesto sem ponteiro de Silver nem SHA das derivações; código não congelado | — | Ponteiro no manifesto; commit e tag antes de publicar |

## 5. O que pode ir a uma banca (v0.9)

- **Sem ressalva:** a aritmética; a configuração auditada intacta; C27+C28 reproduzem a v0.8.1;
  Smart Fit em 4º no ranking principal de 2025 em todos os cenários com a mesma base; empate
  técnico no topo de 2024.
- **Com ressalva:** empate técnico The Gym Group × SATS no topo de 2025; SATS no nível 1 do G27;
  S02 com 4 pares; qualquer nota com rubricas (piso global não verificado).
- **Não afirmar:** "a The Gym Group lidera"; "SATS e Basic-Fit não são condicionais"; o dashboard
  empacotado da candidata como versão v0.9.

## 6. A candidata substitui a v0.8.1?

**Ainda não; pode substituir com condições:** reconstruir dashboard e PAINEL (V9-1); decisão ou
correção da AD-18 e registro de AD-17 e AD-18 nas pendências (V9-2, V9-3); corrigir o escopo da
marca "condicional" (V9-4); commit e tag com ponteiro de Silver no manifesto (V9-8).

Não verificado pelo auditor: Z-10, Z-11, conteúdo do xlsx, grupo B3, a v0.10, o PDF restrito da
Planet Fitness, os valores de S07 das outras empresas e a renderização visual do dashboard.

## 7. Tratamento pelo architect (2026-11-18, aplicado na v0.10)

| Achado | Tratamento |
|---|---|
| V9-1 | Dashboard e PAINEL da v0.10 gerados da mesma execução do motor (carimbos no manifesto) |
| V9-2 | AD-19: S02 da Smart Fit volta ao valor de grupo do FRE (46% em 2024, 45% em 2025); a ordem com a The Gym Group fica robusta e nenhuma nota muda. A estimativa como 4º par entra em `pending_user_approval` |
| V9-3 | AD-17 em `pending_user_approval`; alternativa "conflito" registrada em 03_DECISOES; dois eventos de segunda leitura gravados em Silver |
| V9-4 | Nota ESG marcada como condicional pelo piso global para todas as que usam rubricas; a marca de jurisdição própria permanece ao lado |
| V9-5 | Flag "USA ESTIMATIVA" na nota ESG |
| V9-6 | Cenário C31; regra segue pendente |
| V9-7 | Não corrigido (rótulos em Silver só mudam por novos eventos); registrado |
| V9-8 | Manifesto com último commit de Silver e SHA dos arquivos de derivações. Commit e tag dependem de autorização do usuário |

## 8. Auditoria da v0.10 congelada (mesmo auditor, 2026-11-18)

Objeto: `pilot_v0.10.yaml` e `exports/ciclo4_v010/` (13 SHA-256 conferidos; manifesto, JSON e
bundle do dashboard da mesma execução). Reexecução idêntica em cópia de `data/`.

| Item | Veredito |
|---|---|
| Diferenças de regra v0.9 → v0.10 (só pesos 0,25/0,40/0,35, `robust_limit_markers` e marcas) | **Validado** |
| Recomputação de ESG, ranking, empates, médias, estabilidade e cenários C27 a C31 | **Validado**, 0 divergências |
| AD-19 (S02 da Smart Fit de grupo; mesma definição e perímetro dos pares; nenhuma nota muda) | **Validado** |
| Regra do limite robusto | **Validado com condições** (V10-2) |
| V9-1, V9-4, V9-5 | Corrigidos |
| V9-8 | Parcial (V10-3) |
| Eventos de verificação novos | **Validado** |
| pytest | 522 passed, 1 xfailed |

ESG recalculado: 2025 — SATS 52,117; The Gym Group 51,190; Basic-Fit 33,744; Smart Fit 23,719;
parciais Planet Fitness 28,617 e Viva 25,699. 2024 — SATS 51,865; Basic-Fit 48,594; parciais The
Gym Group 30,309, Planet Fitness 29,450, Smart Fit 16,213. Empates técnicos: SATS × The Gym Group
(0,93 contra faixa 4,54) e SATS × Basic-Fit em 2024 (3,27 contra 13,44). Estabilidade na mesma
base: 27 de 32 cenários em 2025 (Smart Fit 4–4, Basic-Fit 3–3, SATS e The Gym Group 1–2).

| # | Severidade | Achado | Tratamento |
|---|---|---|---|
| V10-1 | Importante | Pesos escolhidos depois de ver os resultados; trocam o 1º lugar nos dois anos (dentro do empate técnico); 40% vão para o pilar mais frágil; sem justificativa de materialidade escrita antes | Tabela oficial × pesos anteriores (C29) e declaração no RANKING e no dashboard. **Justificativa de materialidade pendente do usuário** |
| V10-2 | Menor | A regra do limite robusto depende da redação da flag: o E16 de 2025 da Basic-Fit e da Smart Fit foi testado nos extremos (doc 05 §3.1) e segue como "limite" | **Não corrigido** (exigiria nova tabela harmonizada). Nenhuma nota muda; o Ambiental da Smart Fit iria de confiança média a alta, e o ESG dela continuaria médio |
| V10-3 | Importante | O código usado não estava registrado em nenhum artefato | Manifesto passa a trazer o SHA-256 de cada arquivo de código. Commit e tag dependem do usuário |
| V10-4 | Menor | Texto "26 de 31" no doc 03 §6; painel por tema sem a marca de estimativa | Corrigidos |

Veredito do auditor: **a v0.10 pode substituir a v0.8.1 com condições** (SHA do código no
manifesto ou commit; C29 lado a lado com a declaração sobre os pesos; textos). A v0.9 não deve
ser publicada.

Pode ir a uma banca, segundo o auditor:

- **Sem ressalva:** a aritmética; a reprodutibilidade; Smart Fit em 4º e Basic-Fit em 3º em
  todos os 27 cenários com a mesma base em 2025; a AD-19.
- **Com ressalva:** empate técnico SATS × The Gym Group em 2025 e SATS × Basic-Fit em 2024,
  sempre com os pesos anteriores ao lado; a confiança média da Smart Fit (depende da regra do
  limite robusto); toda nota com rubricas (piso global não verificado).
- **Não afirmar:** "a SATS lidera" ou "a The Gym Group lidera"; que os pesos foram definidos antes
  de ver os resultados; que a regra do limite robusto alcançou todas as células testadas.

Publicação: em 2026-11-18 a v0.10 foi gravada em `exports/ciclo2/` (v0.8.1 arquivada em
`exports/ciclo2/_v0.8.1/`), depois das condições 2 e 3 e do SHA do código no manifesto. As
tabelas de nota, ranking, sensibilidade e estabilidade publicadas são idênticas às auditadas.
As alterações feitas depois do congelamento (tabela lado a lado dos pesos, marca de estimativa
no painel, SHA do código no manifesto) são de apresentação e **não foram auditadas**.
