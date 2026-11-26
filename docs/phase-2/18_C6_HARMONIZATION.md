# 18 — Harmonização do lote .c6 (tabela v0.6)

Autor: `esg-specialist`, 2026-11-17, por delegação do `architect`. Estado: **preliminar, não auditado**.

- Tabela: [`config/scoring/harmonized_inputs_v0.6.yaml`](../../config/scoring/harmonized_inputs_v0.6.yaml)
  (cópia da v0.5; 36 linhas alteradas, nenhuma criada ou removida).
- Parâmetros: [`config/scoring/pilot_v0.6.yaml`](../../config/scoring/pilot_v0.6.yaml) (só versão, rótulo e
  `harmonized_inputs_file` mudam).
- Silver: commit `20261117T163216728785Z-ingest-6f50b1` (186 observações, 98 notas de cobertura do lote .c6).
- Regras do piloto mantidas: ≥ 4 pares para ranking, 3 = descritivo, pilar ≥ 50 %, ausência ≠ zero, sem imputação,
  regra única por indicador (W-1, [reauditoria v0.4](../audits/2026-11-17-reauditoria-v0.4-ciclo-2.md)).

## 1. Resumo

O lote .c6 trouxe dados novos, mas **quase nenhum vira nota nova** com as regras atuais:

| Situação | Linhas |
|---|---|
| Muda o valor (use → use) | E02 Planet Fitness 2023–2025 (linha *Corporate clubs*) |
| Entra (missing → use) | G07 Planet Fitness 2025, Viva 2024 e 2025. Todas as empresas empatam (cargos separados) e o motor retira G07, como esperado |
| Ressalva, sem mudar a conta | E02 Basic-Fit 2025 (W-9 Clever Fit) |
| Decidido pelo architect, **bloqueado em Silver** | E16 SATS 2025 (decisão 1); G05 The Gym Group 2023–2025 e Viva 2024–2025 (decisão 4) |
| Continua fora, com motivo ou categoria atualizados | E05, E30, E31, S02, S06, S08, S17, S30, Smart Fit E02/E16/G05 (ver §4) |

As notas de pilar da execução temporária são **idênticas às da v0.5** (§5). A única mudança com potencial de
alterar ranking, G05 em 2025, depende de uma correção de rótulo de perímetro em Silver.

## 2. Regra aplicada por indicador

| Indicador | Regra (vale para as seis empresas) | Fonte da regra |
|---|---|---|
| E02 | Energia do perímetro ÷ média (início + fim) das contagens de clubes **do mesmo perímetro** (R-6) | v0.4/v0.5, R-6 |
| E05 | % renovável sobre a energia **total**; percentual sobre eletricidade vai ao proxy | R-5 |
| E16 | (Escopo 1 + Escopo 2 location) ÷ alunos no fim do período, mesmo perímetro nos três insumos | v0.3 |
| E30 | Resíduo total (kg) ÷ academias, mesmo perímetro, unidade inequívoca e massa medida | v0.3 |
| E31 | Resíduo reciclado ÷ resíduo total do mesmo perímetro × 100, ou taxa publicada; massa medida | v0.6 (esta nota) |
| G05 | Soma das presenças ÷ soma das reuniões elegíveis × 100, como publicado, só conselho pleno; declaração textual "todos em todas" = 100 (mapa fixo); percentual publicado da presença em reuniões do conselho | decisão 4 do architect |
| G07 | Mapa fixo `separated` = 100 / `combined` = 0; empate geral retira o indicador | C-1 |
| S08 | % de mulheres no nível de gestão publicado, com gênero **declarado pela empresa**; descritivo forçado (V-2) | V-2, R-7 |
| S30 | Só NPS com pergunta, amostra e período declarados | §4.8 da metodologia v0.2 |

## 3. Decisões do architect: aplicação

1. **SATS E16 2025 (3.287 pela tabela ESRS E1-6).** Registrada na linha, **não implementável só na tabela**. Em
   Silver, a observação `8a934e92…` tem a versão `2983190d…` (3.287, seq 1, superada) e a vigente `7afebb43…`
   (3.274, `version_reason: conflicting_value`); as duas formam um grupo de conflito não resolvido. O motor recusa
   `version_id` não vigente e exclui valor em conflito; a linha `use` seria descartada (erro). Continua
   `exclude/in_conflict`. Para implementar: o `data-engineer` registra a resolução (verificação `confirmed` de
   3.287 e `rejected` de 3.274, como exige `_unresolved_conflicts`, e uma versão vigente com 3.287). Mesmo assim,
   E16 2025 teria **2 pares** (SATS e The Gym Group): só dado.
2. **Planet Fitness E02.** Implementada para 2023–2025: numerador = linha *Corporate clubs* (sem CSC/HQ);
   denominador = média das contagens `CTX-CLUBS-OWNED` com o mesmo rótulo
   `partial:corporate-owned clubs only (excludes CSC/HQ)` (fim de 2022 a fim de 2025). 2021 e 2022 ficam como na
   v0.5 (2021 sem contagem de 2020 com esse rótulo; 2022 excluído pela aquisição de fevereiro).
3. **Basic-Fit E02 2025.** A premissa da delegação ("denominador = 1.575") não confere com a v0.5: o denominador
   **já era** a média R-6 de 1.575 (31/12/2024) e 1.716 (clubes próprios em 31/12/2025, com 56 Clever Fit, 17 sem
   controle transferido), a mesma regra das outras empresas. Insumos mantidos; marcada a ressalva W-9. Não existe
   contagem de fim de ano com o perímetro exato do numerador (1.660 Basic-Fit + 39 Clever Fit com consumo só desde
   10/11/2025, estimado pela mediana). Somar contagens de rótulos diferentes não é admitido pelo motor, e trocar a
   regra só para a Basic-Fit violaria a regra única. **Proposta, não aplicada:** se o architect quiser a ressalva
   tratada na conta, a alternativa coerente para todas as empresas é ponderar o denominador por meses de operação
   no perímetro (exige dados de abertura e aquisição que nenhuma empresa publica de forma uniforme).
4. **G05 (presença).** Regra única registrada nas linhas, com contagens por conselheiro de The Gym Group (2023–2025)
   e Viva (FY2024 e FY2025, coluna Board). **Bloqueio técnico:** cada contagem está em Silver com um perímetro
   próprio (`partial:director:<nome>`). O motor exige perímetro idêntico entre numeradores em `ratio`/`sum`, ou o
   mesmo recorte antes de `|` em `percent_of_count`, e descartaria a linha. As linhas ficam `exclude/not_comparable`
   com os `version_id` de presença (numerador) e de elegibilidade (denominador) já listados. Basta o `data-engineer`
   registrar as contagens com um recorte comum (por exemplo `partial:board|director=<nome>`) e trocar `derivation`
   para `percent_of_count` e `status` para `use`.
   - **Mesma grandeza?** Basic-Fit: declaração "todos os membros do Conselho de Supervisão presentes em todas as
     reuniões" (p.126 do AR) = 100, conselho pleno (supervisão, estrutura de dois níveis). SATS: "attendance over the
     year at the Board meetings was 97.1 per cent" (AR2025 p.26), também conselho pleno. É a mesma grandeza (presença
     em reuniões do conselho), mas a SATS **não declara a agregação** (soma ÷ soma ou média das taxas individuais).
     As duas coincidem quando todos têm o mesmo número de reuniões elegíveis. Viva: a tabela inclui comitês, mas
     só a coluna Board foi registrada.
5. **G07.** Planet Fitness 2025 e Viva 2024–2025 entram como `separated`. Em 2024 há 5 empresas com valor e em 2025
   há 6, todas `separated`: o motor retira G07 (`dropped_all_tied`). É o esperado, sem contorno.
6. **Smart Fit.** Nada entra. E02 2023–2025: a coleta confirmou que não há contagem de início ou média do perímetro
   medido (só eletricidade; a empresa declara não controlar combustíveis). E16 2025: o perímetro do inventário não
   é declarado em unidades ou marcas; os alunos do Brasil (1.595 mil próprias Smart Fit; 2.216 mil região Brasil)
   **não foram usados**. G05: FRE e RS lidos, sem presença (2024: só "uma reunião a cada bimestre").
   `absence_category` mantida (not_comparable / not_disclosed), com flags que citam o que a coleta leu.
7. **G01 da SATS:** não tocado.

## 4. Decisões a critério do esg-specialist

| Linha | Decisão | Justificativa | Alternativa considerada |
|---|---|---|---|
| E05 The Gym Group 2024–2025 | Fora (`not_comparable`) | Formar % sobre a energia total exigiria multiplicar "approximately 92 %" pela eletricidade em kWh: é estimativa, não razão entre valores publicados. Mesma regra que exclui a Smart Fit | Usar 92 % × eletricidade ÷ total: recusada (imputação a partir de valor aproximado) |
| E05 Smart Fit 2023 | missing → `exclude/not_comparable` | 148 "projetos de contratação", perímetro não declarado: não é % da energia | — |
| E30 Planet Fitness 2025 | missing → `exclude/not_verifiable` | Mesma regra de 2023–2024: "tons" sem sistema de unidade (conversão para kg não é exata) e massa contratada para coleta, não pesada | — |
| E31 Planet Fitness 2023–2025 | missing → `exclude/not_verifiable` | A razão reciclado ÷ total é formável e a ambiguidade da tonelada se cancela, mas as massas são volumes contratados, não pesados: o motivo que exclui E30 vale para E31 da mesma fonte. Mesmo incluída, E31 teria 2 pares | Incluir com marca: recusada para não aplicar critérios diferentes a E30 e E31 da mesma tabela |
| E16 2024–2025 (geral) | Sem mudança | 2024: Basic-Fit, SATS e The Gym Group (3, descritivo). Planet Fitness sem membros dos clubes próprios; Basic-Fit 2025 sem alunos do perímetro das emissões (Clever Fit próprios não publicados) | — |
| S02 | Sem mudança de status | SATS continua sem definição; Basic-Fit (saídas ÷ quadro médio) e Smart Fit (saídas ÷ quadro final, FRE) já estavam em `use` na v0.5. **Não são definições idênticas** (denominador médio × final); só 2 pares, sem efeito em nota | Excluir a Smart Fit por definição diferente: fica para o architect (mudaria linha `use` sem efeito em nota) |
| S06 Smart Fit 2025 | Fora; motivo atualizado | Sentido (mulheres ÷ homens) e perímetro global agora declarados, mas só há razões por categoria. Agregar exige pesos, e razão → gap não é conversão de escala (mesma regra da SATS) | — |
| S08 Planet Fitness 2025 | `not_comparable` → `not_verifiable` | 4 executive officers com nível definido, mas o gênero é deduzido de Ms./Mr. pelo coletor. As demais usam gênero publicado pela empresa. S08 segue descritivo forçado (5 empresas em 2024 e 2025) | Incluir como "contagem de tratamento publicado" (análogo à regra V-3 de rótulos): recusada, porque o tratamento não é declaração de gênero |
| S17 | Sem mudança | The Gym Group publica 0 casos registráveis, mas não acompanha horas; Basic-Fit publica todos os acidentes sem horas; SATS declara não material | — |
| S30 The Gym Group 2025 | missing → `exclude/not_comparable` | 94 % de notas 4–5 não é NPS (mesma regra de 2023–2024) | — |

## 5. Pares por indicador, antes (v0.5) × depois (v0.6)

Pares = empresas do conjunto de referência com valor comparável (`n_peers` do motor).

| Indicador | 2024 v0.5 | 2024 v0.6 | 2025 v0.5 | 2025 v0.6 | Estado v0.6 |
|---|---|---|---|---|---|
| E02 | 4 | 4 | 4 | 4 | ranking (só a Planet Fitness muda de valor) |
| E05 | 3 | 3 | 3 | 3 | descritivo |
| E16 | 3 | 3 | 1 | 1 | 2024 descritivo; 2025 só dado (seria 2 com a decisão 1) |
| E30 | 1 | 1 | 1 | 1 | só dado |
| E31 | 1 | 1 | 1 | 1 | só dado |
| G05 | 1 | 1 | 2 | 2 | só dado (**seria 3 em 2024 e 4 em 2025** com o perímetro corrigido) |
| G07 | 4 | 5 | 4 | 6 | retirado (empate geral) |
| S02 | 2 | 2 | 2 | 2 | só dado |
| S06 | 2 | 2 | 2 | 2 | só dado |
| S08 | 5 | 5 | 5 | 5 | descritivo forçado (V-2) |
| S17 | 1 | 1 | 1 | 1 | só dado |
| S30 | 0 | 0 | 0 | 0 | só dado |

## 6. Resultado da execução temporária (preliminar, v0.6 não auditada)

Comando: `uv run seib-score --config config/scoring/pilot_v0.6.yaml --export-dir <scratch>/exp06 --data-dir
<scratch>/data06 --no-silver`, com cópia de `data/silver` e `data/staging` no scratchpad. Código de saída 0. A
tabela `dropped_rows` tem só os 8 avisos do catálogo de risco, os mesmos da v0.5 (nenhuma linha `use` descartada).

Pilares (grupo `fitness_core`, conjunto de referência; cobertura ponderada entre parênteses), **iguais à v0.5**:

| Empresa | E 2024 | S 2024 | G 2024 | E 2025 | S 2025 | G 2025 |
|---|---|---|---|---|---|---|
| Basic-Fit | insuf. (12,5 %) | insuf. (0 %) | 56,7 (60 %) | insuf. (12,5 %) | insuf. (0 %) | 56,7 (60 %) |
| Planet Fitness | insuf. (12,5 %) | insuf. (0 %) | 80,0 (60 %) | insuf. (12,5 %) | insuf. (0 %) | 76,7 (60 %) |
| SATS | insuf. (12,5 %) | insuf. (0 %) | 63,3 (60 %) | insuf. (12,5 %) | insuf. (0 %) | 70,0 (60 %) |
| Smart Fit | insuf. (0 %) | insuf. (0 %) | 3,3 (60 %) | insuf. (0 %) | insuf. (0 %) | 3,3 (60 %) |
| The Gym Group | insuf. (12,5 %) | insuf. (0 %) | 36,7 (60 %) | insuf. (12,5 %) | insuf. (0 %) | 40,0 (60 %) |
| Viva Leisure | insuf. (0 %) | insuf. (0 %) | 60,0 (60 %) | insuf. (0 %) | insuf. (0 %) | 53,3 (60 %) |

Desempenho ESG consolidado: não consolidado para nenhuma empresa (pilares E e S insuficientes;
`missing_pillar_policy: no_consolidation`).

E02 (MWh/academia; posição entre 4): Basic-Fit 174,27 (1º) e 181,29 (1º); The Gym Group 219,89 (2º) e 213,07
(2º); SATS 369,91 (3º) e 347,70 (3º); Planet Fitness 472,78 (4º) e 494,22 (4º), contra 478,14 e 499,68 na v0.5.
Planet Fitness 2023: 460,87 (v0.5: 466,72). Posições e notas inalteradas.

## 7. Sensibilidades

Contas feitas à mão sobre os valores das versões citadas, só para leitura. Não estão na tabela nem no motor.

- **G05, se o perímetro for corrigido.** The Gym Group: 2023 = 77/99 = 77,8 %; 2024 = 55/64 = 85,9 % (sem Ann-marie
  Murphy, 0/8 após sair em 31/01/2024: 55/56 = 98,2 %); 2025 = 62/64 = 96,9 % (sem Tamsin Todd, 6/8 após entrar em
  01/05/2025: 56/56 = 100 %). Viva: FY2024 = 52/52 = 100 %; FY2025 = 39/40 = 97,5 %.
  - 2025 teria 4 pares (Basic-Fit 100; Viva 97,5; SATS 97,1; The Gym Group 96,9), com notas 100 / 66,7 / 33,3 / 0.
    Sem Tamsin Todd, The Gym Group empata com a Basic-Fit em 100 (83,3 cada), a Viva cai para 33,3 e a SATS para 0.
    **Diferenças de 0,2 a 0,6 ponto percentual movem a nota em 33 pontos:** o indicador discrimina pouco e é
    sensível aos casos de entrada e saída. Recomendo exibi-lo com essa marca se entrar.
  - 2024 teria 3 pares (Basic-Fit, The Gym Group, Viva): descritivo.
- **E02 Basic-Fit 2025 (W-9).** Valor 181,29 (denominador 1.645,5). Com fim = 1.660 (só Basic-Fit): 184,43. Com fim
  = 1.660 + 39 Clever Fit sob controle: 182,23. Variação de até 1,7 %; posição (1º) inalterada; o 2º colocado está
  em 213,07.
- **E02 Planet Fitness.** Retirar CSC/HQ reduz o valor em cerca de 1,1 % a 1,3 %; posição inalterada (4º).
- **E16 SATS 2025.** Com 3.287: (139 + 3.287) ÷ 755.000 = 4,54 kg CO2e/aluno; com 3.274: 4,52. Sem efeito em nota
  (2 pares).

## 8. O que continua fora e por quê (resumo)

- Ambiental da Viva (todos os anos): não publicado (`not_disclosed`).
- E05 da Smart Fit e da The Gym Group: percentual sobre eletricidade, não sobre energia total (R-5).
- E16 da Planet Fitness: membros dos clubes próprios não publicados. Basic-Fit 2025: membros dos Clever Fit próprios
  não publicados. Smart Fit: perímetro do inventário não declarado.
- E30/E31 da Planet Fitness: massa contratada, não pesada; unidade ambígua em E30.
- G05 de Planet Fitness (só piso de 75 % de conselho + comitês) e de Smart Fit (não divulgado).
- Pilar S: nenhum indicador social atinge 4 pares em 2024 ou 2025; cobertura 0 % para todas as empresas.

## 9. Pendências para o architect

1. `data-engineer`: rótulo de perímetro comum para as contagens G05 por conselheiro (The Gym Group, Viva). É a única
   mudança que pode criar ranking novo (G05 2025 com 4 pares).
2. `data-engineer`: resolução do conflito de Escopo 2 da SATS 2025 em Silver, conforme a decisão 1.
3. Decidir se a diferença de denominador de S02 (médio × final) entre Basic-Fit e Smart Fit exige excluir uma delas
   (sem efeito em nota hoje).
4. Auditoria independente da v0.6 antes de qualquer publicação.

## Adendo do architect (2026-11-17): lote .c7 e execução oficial da v0.6

- **G05 desbloqueado.** O bloqueio de perímetro por conselheiro foi resolvido com o lote `.c7`
  (`data/staging/{the-gym-group,viva-leisure}/observations.c7.jsonl`; Silver
  `20261117T164908320385Z-ingest-7e47d5`): duas observações por empresa × exercício (total de
  presenças e total de reuniões elegíveis), somadas por programa a partir das linhas `.c6`. O
  total não é impresso nos relatórios; as linhas levam essa marca. A tabela v0.6 foi ajustada
  antes de qualquer execução oficial (cabeçalho do arquivo).
- **E16 da SATS 2025 continua `in_conflict`.** A decisão 1 exige registrar em Silver a
  resolução do conflito (nova versão com 3.287 e eventos de verificação). Não foi feito: o
  indicador ficaria com 2 pares em 2025 e não mudaria nenhuma nota. Pendência do
  `data-engineer`.
- **Execução oficial v0.6** (`ENGINE_VERSION` 0.6.0; saídas da v0.5 em `exports/ciclo2/_v0.5/`):
  G05 2025 ranqueado com 4 pares (Basic-Fit 100; Viva 97,5; SATS 97,1; The Gym Group 96,9);
  G05 2024 descritivo (3 pares). E02 da Planet Fitness com perímetro de clubes próprios
  (472,8 e 494,2 MWh/academia). Pilares E e S insuficientes.
- **Ressalva do G05:** as quatro taxas diferem em até 3,1 pontos percentuais e a ordem
  depende de uma ou duas ausências. Sem a conselheira que entrou em 01/05/2025 (6 de 8), a
  The Gym Group teria 100% e empataria em primeiro. Preliminar; v0.6 não auditada.
- **Quarentena:** 4 linhas do lote `.c6` rejeitadas na ingestão (2 de G27 da Smart Fit com
  tipo booleano sem `value_bool`; 2 `CTX-MEMBERS` da The Gym Group, métrica ainda não
  cadastrada). Sem efeito em nota.
