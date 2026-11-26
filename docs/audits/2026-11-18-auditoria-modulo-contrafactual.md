# Auditoria independente — módulo de análise contrafactual (ADR-0010)

Data: 2026-11-18. Auditor: `independent-auditor` (somente leitura; sem participação no trabalho).
Transcrição condensada; vereditos, números e achados são do auditor. Objeto: a árvore de trabalho
sobre o commit `e3178c0` (`counterfactual.py`, extensão do motor, arquivo de alavancas, testes,
saídas em `exports/ciclo2/contrafactual/`, documento de método e trecho da seção do CFA).

Ressalva de processo do auditor: o protocolo pede congelamento por commit ou tag antes da
auditoria; aqui o congelamento foi só a palavra do architect (os arquivos não mudaram durante a
auditoria).

## 1. Vereditos por regra do pedido

| # | Regra | Veredito |
|---|---|---|
| 1 | ADR escrito e aprovado antes do código | **Cumprida, com ressalva:** horários de arquivo coerentes; a aprovação em si só consta da conversa; texto do ADR divergia do implementado (CF-03, CF-04) |
| 2 | Código só em `src/seib/scoring/`; parâmetros em `config/scoring/`; nenhum alvo no código | **Cumprida** |
| 3 | Reuso do motor; nenhum teste existente alterado | **Cumprida, com ressalva menor** (regra de empate técnico copiada, CF-09) |
| 4 | Percentis de todas as empresas recalculados; pares congelados em 2025 | **Cumprida** (recálculo independente bate nas 48 linhas; diferença máxima 4,4e-5) |
| 5 | Nenhuma ligação com valuation | **Cumprida** |
| 6 | Rótulo, versões e hashes em todo output | **Cumprida** |
| 7 | Mediana calculada dos dados | **Cumprida** (G01: 83,3; 80; 50; 100; 75 → 80,0. G03: 33,33; 40; 25; 42,86; 25 → 33,33) |
| 8 | Nenhum arquivo oficial muda; extensão inerte | **Cumprida, com ressalva de proveniência** (CF-03): 380 arquivos de `exports/ciclo2` com o mesmo hash; o comando oficial reproduz os 35 arquivos de dados |

## 2. Aceitação: usuário × módulo × recomputação independente

| Medida | Usuário | Módulo | Recomputação | ±0,1 |
|---|---|---|---|---|
| Base G / ESG | 10,95 / 23,73 | 10,9429 / 23,7192 | 10,9429 / 23,7192 | sim |
| G01, G03 ou G09 sozinho | 18,1 / 26,2 | 18,0857 / 26,2192 | idem | sim |
| G27 nível 1 | 20,5 / 27,1 | 20,4571 / 27,0492 | idem | sim |
| G39 nível 2 | 20,5 / 27,1 | 20,4857 / 27,0592 | idem | sim |
| Cinco de governança G / ESG | 51,4 / 37,9 | 51,4286 / 37,8892 | idem | sim |
| Basic-Fit / SATS / The Gym Group | 32,9 / 51,7 / 49,0 | 32,8692 / 51,6796 / 49,0029 | idem | sim |
| Mais E19 nível 2: E / ESG | 56,2 / 42,1 | 56,2583 / 42,0579 | idem | sim |

Nenhuma conta errada. A diferença 10,94 × 10,95 da base vem do mapa fixo das rubricas (33,3 em
vez de 33,33): 0,25 × (33,333 − 33,3) ÷ 0,875 = 0,0095. O mesmo mapa explica G27 e G39 darem
ganhos ligeiramente diferentes e o Ambiental ficar em 56,2583. O teto de rubricas não atua em
nenhum cenário. Posições e presença no ranking de todas as empresas batem em todos os cenários.

## 3. Achados e tratamento

| # | Severidade | Achado | Tratamento |
|---|---|---|---|
| CF-01 | Importante | O CFA chamava o nível 2 do E19 de "quantified climate target"; a rubrica exige também compromisso na SBTi. Com nível 1, o ESG seria 39,97, não 42,1 | Texto e arquivo de alavancas corrigidos; cenário com nível 1 acrescentado (39,97) |
| CF-02 | Importante | A alavanca do comitê de auditoria parte de um limite inferior e isso não aparecia na saída nem no CFA; o ganho real fica entre 0 e +3,0 no ESG | Coluna `base_caveats` no CSV e no manifesto; a ressalva não acompanha mais o valor hipotético no motor; frase no CFA e na linha do Exhibit |
| CF-03 | Importante | Motor alterado sem subir a versão; hashes de código do manifesto oficial desatualizados; ADR prometia 0.11.0 e mudança em `config.py` | Adendo no ADR-0010; manifesto oficial não regerado (decisão do usuário) |
| CF-04 | Menor | Contradições internas do ADR (riscos 3 e 8; pontos de decisão pendentes) | Adendo |
| CF-05 | Menor | Condições de aditividade incompletas | Lista completada; soma e ganho conjunto gravados no manifesto |
| CF-06 | Menor | Alavanca de rubrica criava nível onde não há leitura | Módulo passa a recusar; teste |
| CF-07 | Menor | Empates de valor e confiança ausentes da saída | Colunas de nível, confiança e `value_ties_created`; documento cita os três empates |
| CF-08 | Menor | Lacunas de teste (hash oficial vazio, sem ponta a ponta, pares com tolerância frouxa) | Teste de ponta a ponta via CLI, pares com 1e-3 contra a recomputação independente, aditividade e empates |
| CF-09 | Menor | Regra de empate técnico reimplementada | Auxiliar único `engine_v03.technical_ties`, usado pela nota oficial, pela sensibilidade e pelo módulo |
| CF-10 | Menor | Apresentação no CFA (arredondamento G27 × G39, rótulo no parágrafo, "stronger oversight" vago, frase antiga sobre rapidez) | Corrigido |
| CF-11 | Menor | A seção do CFA depende de arquivo não versionado | Gerador avisa quando a saída do módulo não existe |
| CF-12 | Menor | Registro de desempenho ausente | Registrado |

## 4. Veredito

Números corretos e reproduzidos de forma independente; regras 1 a 8 cumpridas; teste de aceitação
do usuário bate. O auditor recomendou não commitar antes de CF-01, CF-02 e CF-03, o que foi
tratado, junto com os menores.

## 5. Não auditado

A fonte primária dos valores de G01, G03 e G09; os níveis de rubrica dos pares; a regra de
confiança do motor em si; a aprovação do usuário (só consta da conversa); **as correções feitas
depois desta auditoria** (incluindo o auxiliar de empate técnico, que passou a ser usado pelo
caminho da nota oficial; conferido pelo architect por reexecução, sem nova auditoria).
