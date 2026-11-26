# Auditoria independente da versão candidata v0.8 (Ciclo 3, método v0.3)

- **Data:** 2026-11-17
- **Auditor:** `independent-auditor` (somente leitura; não participou de nenhum artefato do
  Ciclo 3). Transcrito pelo `architect`; o conteúdo dos achados não foi alterado.
- **Objeto:** `exports/ciclo3_candidato/` (ENGINE 0.8.0), `pilot_v0.8.yaml`,
  `rubrics_v0.3.yaml`, `rubric_passes_v0.1.yaml`, `harmonized_inputs_v0.8.yaml`,
  `src/seib/scoring/{v03,engine_v03,rubrics}.py`, lote `.c11`. Último commit: `01cf607`; o
  Ciclo 3 não está commitado. Nenhum arquivo commitado de `config/` foi editado no lugar.

## Em uma frase

A aritmética está certa: a recomputação independente reproduz todas as notas, níveis,
posições e médias. O ranking, porém, depende de quatro escolhas que não vêm dos dados: (1) o
S08 passou de descritivo para indicativo por adendo do architect; (2) há leituras assimétricas
de rubrica (Smart Fit e The Gym Group); (3) a regra de piso legal foi aplicada empresa a
empresa, e não "em qualquer jurisdição" como diz o método; (4) a renormalização premia a
empresa a quem falta um pilar.

## 1. Vereditos

| Resultado | Veredito |
|---|---|
| Aritmética (nota ESG 2025 e 2024, pilares, posições, médias) | **Validado.** Recomputação independente bate em 100% das células; a reexecução da v0.8 é idêntica à candidata |
| Nota ESG e ranking 2025 | **Validado com condições.** Só se sustentam: SATS entre a 1ª e a 2ª; Smart Fit entre a 4ª e a 6ª; 4ª a 6ª em empate técnico. A ordem completa de 1 a 6 **não** se sustenta (Y-1, Y-2, Y-5) |
| Ranking 2024 | **Não validado como ordem.** O 1º lugar é decidido por uma célula de fronteira (Y-13); o S08 inverte o topo; 3 empresas com ESG renormalizado |
| Pilar E | **Validado com condições.** "Plena" significa 2 de 4 temas. Smart Fit apoiada 75% em limites; The Gym Group em estimativa e nível provisório |
| Pilar S | **Não validado quanto ao rótulo** (Y-6); os valores conferem |
| Pilar G | **Validado com condições** (Y-3, Y-4, Y-8) |
| Rubricas | **Validado com condições.** 24 de 25 células com nível conferidas na fonte: 21 conferem, 3 com ressalva. A célula sem nível da Smart Fit em G39 e o nível 0 dela em G27 não seguem a regra única |
| Proxy | **Validado.** Sem efeito na nota (Y-15) |
| Sensibilidade | **Validado com lacunas.** Os 19 cenários conferem; faltam cenários decisivos (Y-12) |
| Apresentação | **Validado com condições** (Y-11) |

## 2. Esperado × recalculado (2025)

| Empresa | E | S | G | ESG | Posição |
|---|---|---|---|---|---|
| SATS | 52,08 plena | 66,65 indicativa | 49,02 plena | 56,11 indicativa | 1 |
| The Gym Group | 68,75 plena | 25,00 plena | 48,33 plena | 46,29 plena | 2 |
| Basic-Fit | 47,92 plena | 25,00 indicativa | 47,90 plena | 39,89 indicativa | 3 |
| Planet Fitness | 0,00 indicativa | sem nota | 55,41 plena | 29,84 indicativa (E+G) | 4 |
| Smart Fit | 39,58 plena | 29,15 indicativa | 17,46 plena | 28,19 indicativa | 5 |
| Viva Leisure | sem nota | 8,33 plena | 44,32 plena | 26,33 indicativa (S+G) | 6 |

Todas as células conferem. Média 37,77; mediana 34,86. 2024 também confere (Basic-Fit 54,65;
SATS 51,52; The Gym Group 27,71 S+G; Planet Fitness 27,18 E+G; Smart Fit 19,14 S+G; Viva sem
ESG; média 36,04; mediana 27,71). Pesos: em G o peso das rubricas (0,75) é reduzido ao teto
de 0,50, o que dá 1/8 a cada indicador do Conselho e 1/6 a G13, G27 e G39.

## 3. Nível de rubrica 2025 × evidência conferida na fonte

| Célula | Nível | Fonte | Resultado |
|---|---|---|---|
| E19 Basic-Fit | 0 | AR2025 p.40; p.30 | confere (nível 0 por declaração voluntária: Y-14) |
| E19 SATS | 1 | AR2025 p.52 | confere com ressalva (evidência de escopo prospectiva) |
| E19 Smart Fit | 0 | RS2025 p.36 | confere |
| E19 The Gym Group | 3 | AR25 p.19 | confere no texto; painel SBTi não aberto |
| S23 Planet Fitness | 1 | Código p.17; ESG p.35 | confere; exclusão do Listen360 justificada |
| S23 SATS | 1 | AR2025 p.65 | confere com ressalva: a SATS apresenta a abertura como cumprimento de obrigação legal (Y-7) |
| S23 Smart Fit | 1 | RS2025 p.72 | confere |
| S23 The Gym Group | 0 | AR25 p.39 | confere com ressalva: nível 0 por não menção (Y-5) |
| S23 Viva | 0 | Política p.3 | confere |
| G13 Basic-Fit | 1 | AR p.53 e p.70 | confere |
| G13 Planet Fitness | 2 | ESG 2025 p.35 | confere com a regra; perímetro só da sede (Y-8) |
| G13 SATS | 1 | AR2025 p.68 | confere com a regra (Y-7, Y-8) |
| G13 Smart Fit | 2 | RS2025 p.74 | confere com a regra (Y-8) |
| G13 The Gym Group | 1 | AR25 p.46 | confere |
| G13 Viva | 1 | — | **não verificado** |
| G27 Basic-Fit | 1 | AR p.30 e p.139 | confere |
| G27 Planet Fitness | 0 | Proxy p.41 e p.43 | confere |
| G27 SATS | 0 | AR2025 p.34 | confere |
| G27 Smart Fit | 0 | FRE 2026 p.259 | **não confere com a regra única** (Y-4) |
| G27 The Gym Group | 2 | AR25 p.43 | confere |
| G39 Basic-Fit | 1 | AR p.28 e p.29 | confere (texto mais fraco que o da Smart Fit) |
| G39 Planet Fitness | 2 | Proxy p.31; ESG p.34 | confere |
| G39 SATS | 1 | AR2025 p.26 e p.34 | confere |
| G39 The Gym Group | 3 | AR25 p.21, p.39, p.40 | confere |
| G39 Viva | 1 | ARC Charter p.4 | confere |
| G39 Smart Fit | sem nível | RS2025 p.66 | **não confere com a regra única** (Y-3) |

Os 6 níveis ≥ 2 marcados como provisórios (The Gym Group E19, G39 e G27; Planet Fitness G39 e
G13; Smart Fit G13) têm o texto na fonte; a leitura do auditor vale como segunda leitura
independente, ainda não registrada em Silver.

## 4. Achados

| # | Sev. | Achado | Efeito recalculado | Correção recomendada |
|---|---|---|---|---|
| Y-1 | **Crítico** | O ranking oficial depende do adendo do architect `force_indicative: [S08]`, que inverte a decisão V-2 e não está entre as opções aprovadas pelo usuário (CLAUDE.md, regra 10) | Com S08 só descritivo (C17): 2025 The Gym Group 57,76 (1ª, E+G), SATS 56,11, Basic-Fit 47,91 (E+G), Smart Fit 32,56, Planet Fitness 29,84; Viva sem ESG. 2024: SATS, Basic-Fit, Planet Fitness, Smart Fit, The Gym Group | Decisão explícita do usuário; até lá, publicar as duas versões lado a lado |
| Y-2 | Importante | A renormalização premia quem não tem um pilar; E+G, S+G e ESG completo estão no mesmo ranking | Retirar o S23 da The Gym Group a ELEVA de 46,29 (2ª) para 57,76 (1ª); retirar o S08 eleva a Basic-Fit de 39,89 para 47,91 | Ranking principal só com quem tem os três pilares (SATS 56,11 · The Gym Group 46,29 · Basic-Fit 39,89 · Smart Fit 28,19); Planet Fitness e Viva em tabela de "ESG parcial", sem posição comum; ao lado, ranking de G para as seis |
| Y-3 | Importante | Leitura assimétrica: Smart Fit sem nível em G39, com texto equivalente ou mais forte que o da Basic-Fit (nível 1). RS2025 p.66: o Conselho valida políticas e o relato; Conselho e Comitê de Auditoria recebem atualizações periódicas sobre os resultados ESG | Smart Fit G39 = 1: 29,24 em 2025 (5ª) e 20,65 em 2024 | Smart Fit G39 = 1 (nova observação de critério) |
| Y-4 | Importante | Leitura assimétrica: Smart Fit com nível 0 em G27, embora o NPS (satisfação de clientes, o S30 do SEIB) esteja nas metas das diretorias (FRE 2026 p.259); para a The Gym Group, métrica de visitas de clientes foi aceita como ESG | Smart Fit G27 = 1: 30,93, **4ª** (passa a Planet Fitness). Com Y-3: 31,46, 4ª | Smart Fit G27 = 1, ou retirar da The Gym Group a métrica de visitas |
| Y-5 | Importante | S23 da The Gym Group: nível 0 por não menção, enquanto a Basic-Fit, com o mesmo tipo de texto, ficou sem passada | The Gym Group tratada como a Basic-Fit: 57,76 (1ª, E+G). Com Y-3 e Y-4: The Gym Group 57,76 · SATS 56,11 · Basic-Fit 39,89 · Smart Fit 31,46 · Planet Fitness 29,84 · Viva 26,33. Basic-Fit tratada como a The Gym Group: 35,52, ainda 3ª | Regra única para as duas |
| Y-6 | Importante | "Plena" no S invertida: The Gym Group e Viva têm S "plena" com cobertura estrutural de 16,7%, apoiada no S08 e em S23 de nível 0; Smart Fit e SATS, com mais dados, ficam "indicativa". A única nota ESG plena depende disso | Com C15 (plena exige cobertura estrutural ≥ 50%) a The Gym Group fica indicativa; o ranking não muda | Plena exigir cobertura estrutural ≥ 0,50 ou ao menos uma unidade quantitativa plena |
| Y-7 | Importante | Piso legal aplicado empresa a empresa, contra o método §3.5 ("obrigação em qualquer das seis jurisdições não é critério" para ninguém). A exclusão do G13 da SATS depende de vigência norueguesa não resolvida | Leitura global: SATS 49,31 · The Gym Group 49,21 (empate) · Basic-Fit 39,89 · Viva 26,94 · Planet Fitness 26,42 · **Smart Fit 22,78 (6ª)** | Decidir qual regra vale e registrar |
| Y-8 | Importante | G13 premia perímetro estreito: 100% da sede (Planet Fitness) e 65% dos líderes no Brasil (Smart Fit) valem 66,7; treinamento anual para todos (The Gym Group, SATS) vale 33,3 | Planet Fitness e Smart Fit no nível 1: SATS 55,13 · The Gym Group 49,21 · Basic-Fit 39,89 · Viva 26,94 · Planet Fitness 26,42 · Smart Fit 22,78 | Nível 2 exigir perímetro que cubra a maioria do quadro |
| Y-9 | Importante | Posição e rótulo "plena" da The Gym Group dependem de pisos britânicos não verificados | Sem as 22 células não verificadas: 2025 SATS 61,11 · Basic-Fit 44,89 · The Gym Group 36,35 (3ª, E+G) · Smart Fit 32,57 (4ª) · Viva 30,00 · Planet Fitness 28,41; 2024 The Gym Group sem ESG | Verificar o piso britânico ou marcar a The Gym Group como condicional |
| Y-10 | Importante | Níveis ≥ 2 sem segunda leitura registrada | Rebaixados a 1: SATS 52,22 · Basic-Fit 39,89 · The Gym Group 35,45 · Viva 30,00 · Smart Fit 22,58 · Planet Fitness 16,15. A leitura do auditor confirma o texto dos 6 | Gravar a segunda leitura como `confirmed` |
| Y-11 | Importante | Apresentação: (a) o bloco ESG do RANKING não mostra as coberturas; (b) o dashboard não mostra o empate técnico da 4ª à 6ª; (c) o tooltip de "plena" diz "regras originais"; (d) "E 0,0" e "S 8,3" parecem nota absoluta; (e) o RANKING mantém o resumo do Ciclo 2 em contradição; (f) coluna `rubric_weight_share` mostra o valor antes do teto; (g) flag do S08 obsoleta | Risco de a banca ler a The Gym Group "plena" e a 2ª posição como robustas | Corrigir (a)–(g) |
| Y-12 | Importante | Sensibilidade: os cenários conferem, mas faltam os decisivos (pisos não verificados; níveis provisórios; só empresas com três pilares; S23 da The Gym Group; leituras simétricas da Smart Fit; piso global; Basic-Fit E19 como silêncio) | — | Acrescentar |
| Y-13 | Importante | Ranking 2024 decidido por uma célula de fronteira (E19 da SATS 2024) | Se aceito o nível 1: SATS 50,89 · The Gym Group 46,90 · Basic-Fit 39,65 · Planet Fitness 27,18 · Smart Fit 19,14 | Decisão explícita |
| Y-14 | Importante | Quem divulga ausência é punido no E19 (Basic-Fit declara voluntariamente e recebe 0) | Basic-Fit como silêncio: 44,68, ainda 3ª | Cenário e marca na apresentação |
| Y-15 | Menor | Proxy PX-E16-PERCLUB funciona como especificado. O E = 0,00 da Planet Fitness não é artefato: E02 e E05 já são 0 | — | Rótulo "último em tudo; perímetro de clubes próprios" |
| Y-16 | Menor | Comentários obsoletos dizendo que o motor não lê `criterion_exclusions` | — | Corrigir |
| Y-17 | Menor | Regressão e regras gerais conferidas: v0.7 idêntica; nenhuma nota de valor ausente; nenhuma exploratória em ranking; toda estimativa marcada | — | — |

Das 14 `criterion_exclusions`: justificadas e simétricas, exceto as contestadas — Smart Fit
G39 (Y-3), G13 da SATS (Y-7, Y-8) e E19 da SATS 2024 (Y-13).

## 5. Testes executados pelo auditor

`uv run pytest`: 467 passados, 1 xfail preexistente, código 0. `pilot_v0.7.yaml` no motor
0.8: notas, pilares, ESG e rankings idênticos a `exports/ciclo2/`. `pilot_v0.8.yaml`
reexecutado: idêntico à candidata. Recomputação e cenários em scripts próprios. Fontes lidas
com `pdftotext` nas páginas citadas.

## 6. Não verificado

Painel SBTi (xlsx); G13 da Viva; FRE 2025 da Smart Fit (G27 e G39 de 2024); AR2024 da SATS
(Y-13); células de 2024 em geral (exceto por recomputação); pisos legais na fonte primária;
valores quantitativos de entrada (aceitos de `indicator_scores`); definições do S08 por
empresa; dashboard renderizado.

## 7. Questões devolvidas

1. S08 descritivo (método e V-2) ou indicativo (adendo)? **Decisão do usuário.**
2. ESG parcial no mesmo ranking ou em tabela separada?
3. Piso legal para todas as empresas ou só para a da jurisdição?
4. Regra única para o S23 da The Gym Group e da Basic-Fit.
5. Leituras simétricas da Smart Fit em G39 e G27.
6. E19 da SATS em 2024.
7. Verificar o piso britânico antes de publicar a The Gym Group como "plena".
