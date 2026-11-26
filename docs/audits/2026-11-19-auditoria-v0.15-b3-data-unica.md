# Auditoria independente — v0.15, comparação com a B3 numa data só

Data: 2026-11-19. Auditor: `independent-auditor` (somente leitura; sem participação no trabalho; não executou o
motor). Transcrição condensada; vereditos, números e achados são do auditor. Objeto: árvore de trabalho sobre o
commit `eb7e6cd` (regra `single_board_date`, `b3_fre_rules_v0.4.yaml`, `pilot_v0.15.yaml`, testes, textos).

**Desfecho:** a regra não foi adotada. A configuração publicada voltou a ser a v0.14 (regras B3 v0.3).

## 1. Vereditos

| # | Item | Veredito |
|---|---|---|
| 1 | Nota das seis redes inalterada | **Confirmado.** Oito tabelas do grupo das academias idênticas às da v0.14; contrafactual igual fora versão e hash |
| 2 | A regra faz o que o cabeçalho diz | **Parcial.** Contagens recomputadas de Silver batem (2025: 16 / 7 / 9; 2024: 13 / 3 / 10); o cabeçalho errava o efeito da exclusão (V15-01) |
| 3 | Smart Fit | **Confirmado.** 2025: 4 de 9 e 1 de 9; 38,62; 29ª de 40 (antes 42,71; 30ª de 49). 2024: 31ª de 38 (antes 38ª de 48) |
| 4 | Riscos de método | **Há problemas** (V15-02, 03, 04, 06, 09, 10) |
| 5 | Inerte com a v0.3 | **Confirmado.** 568 passed, 1 xfailed |
| 6 | Testes novos | **Corretos, com lacunas** (V15-08) |
| 7 | Citação XP/MSCI | **Em geral correto, com ressalvas menores** (V15-07) |
| 8 | Regras do projeto | **Confirmado.** Só configuração nova; Silver sem alteração desde 2026-11-18 |

## 2. Achados e tratamento

| # | Severidade | Achado | Tratamento |
|---|---|---|---|
| V15-01 | Importante | O cabeçalho dizia que o agregado usaria só o G01; na saída a companhia sai do agregado | Cabeçalho reescrito; regra não adotada |
| V15-02 | Importante | Textos afirmavam "mesmo conselho / mesma data" com base só em totais iguais | Frases retiradas; o CFA diz "report the same number of directors" e que o teste não foi adotado |
| V15-03 | Importante | Totais iguais casam conselhos diferentes: 4 entidades-ano com lista 7.3 idêntica e tabela de gênero diferente; o mecanismo "tabela não atualizada" é hipótese | Motivo para não adotar; registrado como hipótese |
| V15-04 | Importante | Falsos desencontros: o total do G01 exclui suplentes e códigos 29/39 (bradsaude 2025; yduqs e hoteis-othon 2024) | Motivo para não adotar |
| V15-06 | Importante | Efeito em 2024 descrito só pela posição da Smart Fit | Números de 2024 e a causa do ganho de posições no registro de decisões |
| V15-05 | Menor | "17 de 49" e "16 tratadas" sem conciliação | Explicado no registro de decisões |
| V15-07 | Menor | "team decision"; tensão entre "sem redistribuição" e a citação pública | Texto e registry corrigidos; risco de licença declarado |
| V15-08 | Menor | Lacunas nos testes | Não será corrigido: regra rejeitada por método e desligada; pré-requisito se for reaberta |
| V15-09 | Menor | Rótulo de período errado nas linhas com tabela do ano seguinte; mesma tabela em dois exercícios | Não será corrigido, pelo mesmo motivo do V15-08 |
| V15-10 | Menor | "29ª de 40" sugere melhora; a posição relativa piorou de 61% para 72,5% | Posição relativa mostrada no relatório |

À parte, fora do escopo: `data/raw/cvm-fre/5a/5af003e5….pdf` tem exatamente 16.777.216 bytes, o que sugere
arquivo truncado. Tratado depois da auditoria: a cópia foi descartada e os fatos conferidos na cópia íntegra já
registrada em Silver (registro de decisões, §11).

## 3. Não auditado

Fonte primária da CVM; o filtro de verificação e conflito do motor; dashboard, planilha e relatórios gerados;
termos de uso do relatório da XP; as correções feitas depois desta auditoria.
