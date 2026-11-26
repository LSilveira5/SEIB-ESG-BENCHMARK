# Auditoria independente da versão candidata v0.7 (Ciclo 2.1)

- **Data:** 2026-11-17
- **Auditor:** `independent-auditor` (somente leitura). Transcrito pelo `architect` a partir do
  relatório devolvido; o conteúdo dos achados não foi alterado, só condensado nas tabelas de
  insumos.
- **Objeto:** `exports/ciclo2_1_candidato/` (ENGINE 0.7.0), `harmonized_inputs_v0.7.yaml`,
  `pilot_v0.7.yaml`, `derivations_esg_v1.yaml`, `derive.py`, lotes `.c8x`/`.c9`/`.c10`/`.b3v3`.
  Silver `20261117T185906129659Z-ingest-c8260b`. Nada commitado além de `cad5e49`.
- **Independência:** o auditor não participou da implementação. O scratchpad é compartilhado;
  no início ele gravou por cima de quatro arquivos de trabalho na raiz do scratchpad (fora do
  repositório), que podem ter sido de outros agentes. Nada no repositório foi alterado.
- **Cobertura:** itens 1 a 4 do pedido por completo; itens 5 a 8 por amostragem (lacunas no
  fim). A auditoria foi interrompida por limite de uso e retomada do ponto em que parou.

## 1. Vereditos

| Resultado | Veredito |
|---|---|
| **Pilar E 2025** (Basic-Fit 64,58; SATS 68,75; The Gym Group 60,42; Smart Fit 31,25; cobertura 50%) | **NÃO VALIDADO.** A aritmética confere. O resultado depende de duas leituras não demonstradas: fronteira do Escopo 1 no E16 (X-01) e robustez do E05 da Smart Fit (X-02) |
| E02 2023–2025 (Smart Fit como limite inferior) | **VALIDADO COM CONDIÇÕES.** Posição da Smart Fit robusta pelo lado inferior; para passar a SATS seriam precisos ~88 MWh de combustível por academia em 2025 (1,8 a 2,6 vezes a intensidade derivada do Brasil). Condições: X-18 e marcação visível (X-04) |
| E05 2025 (5 pares) | **VALIDADO COM CONDIÇÕES** para The Gym Group, SATS, Basic-Fit e Planet Fitness; **NÃO VALIDADO** para a posição da Smart Fit (X-02). The Gym Group em 1º é robusto (75,3% a 77,0% contra 30,1%) |
| E16 2025 (4 pares) | **NÃO VALIDADO** (X-01). Insumos conferem; inventários não comparáveis |
| S02 (descritivo, 3 pares) | **VALIDADO COM CONDIÇÕES** (X-10, X-11). A ordem não muda |
| S06 Smart Fit 2025 (descritivo, estimado) | **NÃO VALIDADO** (X-06) |
| Pilar G 2025 com SATS em 7 de 7 | **VALIDADO COM CONDIÇÕES**, só como decisão provisória do usuário e com a marca visível (X-04, X-07). Na leitura estrita (5 de 7): PF 76,67 > BF 67,5 > SATS 60,83 > Viva 56,67 > TGG 30,0 > SF 3,33 |
| Grupo B3 | **VALIDADO COM CONDIÇÕES.** 441 linhas de indicador e 441 de pilar idênticas às da v0.6; os 15 indicadores novos sem nota e sem posição; 9 valores conferidos contra os zips da CVM. Ressalva X-17 |
| Lotes `.c8x`/`.c9`/`.c10` | **VALIDADO COM CONDIÇÕES.** 38 de 40 valores da amostra automática aparecem na página citada. X-09 e X-12 |

## 2. Achados

| # | Sev. | Achado | Evidência | Impacto | Correção recomendada |
|---|---|---|---|---|---|
| X-01 | **Crítico** | E16 2025 compara inventários com fronteiras de Escopo 1 diferentes. Smart Fit inclui emissões fugitivas (13.758,37 tCO2e, 56,5% do Escopo 1+2); Basic-Fit inclui fluidos refrigerantes; SATS só carros; The Gym Group "Scope 1 (Gas)" (exclusão de refrigerantes é hipótese) | RS 2025 da Smart Fit p.37; Basic-Fit AR2025 p.43; SATS AR2025 p.53; TGG AR2025 p.20 | Com Escopo 1 só de energia a Smart Fit fica em 6,64 kg/aluno (3ª) e a The Gym Group cai para 4ª; pilar E: Smart Fit 47,92 e The Gym Group 43,75. A posição "4ª de 4" penaliza o inventário mais completo | (a) harmonizar para "Escopo 1 de energia + Escopo 2 location", marcando a Basic-Fit; ou (b) Smart Fit `not_comparable` (E16 vira descritivo e o pilar E some para todas) |
| X-02 | Importante | O teste de robustez do E05 da Smart Fit 2025 não estabelece piso: o combustível só é conhecido no Brasil, e as 1.206 academias medidas estão em 9 países. Bastam 53,6 MWh de combustível por academia para cair abaixo da SATS (derivado do Brasil: 33,9 a 49,3). Em sentido contrário, a Smart Fit conta só o renovável contratado, enquanto Basic-Fit e SATS seguem ESRS E1-5 | RS 2025 p.37 e p.41; BF AR2025 p.42; SATS AR2025 p.54 | Folga de 0,37 p.p. não demonstrada. Sem a linha: Smart Fit sem pilar E (37,5%); Basic-Fit 66,67; SATS 72,92; The Gym Group 60,42 | `exclude/not_comparable`, ou decisão explícita do usuário registrando o risco |
| X-03 | Importante | O pilar E fecha exatamente em 50% e com exatamente 4 pares no E16: qualquer exclusão derruba o pilar para todas | cenários recalculados (§4) | Fragilidade estrutural | Publicar o pilar E como frágil, com os cenários ao lado |
| X-04 | Importante | Estimativas, limites e decisões provisórias não aparecem no `RANKING_PRELIMINAR.md`; a linha 195 afirma que `estimated` não entra | RANKING linhas 17–19, 33, 188, 195; `grep PROVIS` = 0 | Leitor do RANKING não vê a natureza dos valores | Marcar LIMITE/ESTIMATIVA/PROVISÓRIO no texto; corrigir as limitações |
| X-05 | Importante | `eligibility.natures` aceita `estimated` sem guarda no motor; a mesma mudança desligaria a exclusão das estimativas da própria empresa (V-14) | `pilot_v0.7.yaml:61`; `inputs.py:325-332`. Hoje só duas linhas `estimated`; nenhuma célula V-14 entrou | Porta aberta para estimativa sem teste | Exigir flag/lista explícita; manter V-14 excluído; teste |
| X-06 | Importante | S06 Smart Fit 2025 funciona como proxy gravado no id original: 2 estabelecimentos (~21% do quadro); raiz 58.410.341 com relação não conferida; mediana 0,0% anômala; `perimeter_note` desatualizado | relatórios MTE p.1 (valores conferem) | Comparação descritiva apoiada em amostra não representativa | Retirar a linha ou movê-la para `PX-S06-…` |
| X-07 | Importante | G01 SATS 7 de 7 conta 2 representantes de empregados como independentes; o mesmo parágrafo restringe a independência aos eleitos pelos acionistas | AR2024 p.22; AR2025 p.25 | Leitura estrita devolve os números da v0.6 | Manter só como decisão provisória visível |
| X-08 | Menor | E16 Smart Fit: o inventário cobre a operação própria no Brasil de todas as marcas; o denominador (1.595 mil) exclui Bio Ritmo e Nation (53 mil). Franquias estão no Escopo 3 | RS p.37; release 4T25 p.11 | Com 1.648 mil o valor seria 14,77 (posição igual). `perimeter_note` errado | Corrigir denominador e nota |
| X-09 | Importante | Regras de política da Viva (lote `.c10`) gravadas em indicadores de resultado inflaram a cobertura: G11, G13, G14, G16, G17 passaram a `confirmed`; componente de cobertura do DDQ 35,0 → 42,5 | Silver; `coverage_matrix_six.csv`; `ddq.csv` | Nenhuma nota muda | Mover para métrica de política ou excluir da Coverage Matrix |
| X-10 | Menor | S02 Basic-Fit 2025 divide saídas sem Clever Fit (4.309) por quadro com Clever Fit (9.432; sem: 9.084) | AR2025 p.58 e p.55 | Valor coerente 47,44%, não 45,68%; ordem igual | Corrigir a regra |
| X-11 | Menor | S02 SATS 2024 (19,75% derivado) contradiz os 13,20% publicados; AR2025 fala em efeitos pontuais de qualidade de dados | AR2024 p.58; AR2025 p.62 | Série não comparável | Marcar quebra de série |
| X-12 | Menor | Contratações da Viva (WGEA) e quadro médio da Basic-Fit gravados em S02 | Silver | Risco de inflar a cobertura de S02 | Reassociar |
| X-13 | Menor | Doc 05, cabeçalho do pilot v0.7 e lista de mudanças da tabela desatualizados em relação à execução candidata | doc 05 §1.1, §2, §6.1, §7 | Documentação incoerente | Atualizar |
| X-14 | Menor | `proxy_metrics_v0.4.yaml` só tem o formato completo em 3 dos 20 proxies | arquivo | Não atende ao formato exigido pelo usuário | Completar |
| X-15 | Menor | `derive.py`: insumo fixado por `version_id` passa por cima de `in_conflict` sem registrar a resolução (conflito SATS E12 2025, 3.287 × 3.274, segue aberto; a leitura do auditor sustenta 3.287); saídas derivadas antigas não são retiradas | AR2025 p.53; Silver | Rastreabilidade | Registrar evento de verificação; checar saídas obsoletas |
| X-17 | Menor | Dashboard, aba nacional: a tabela por indicador mostra ordinais sem o rótulo "(ordem)" para indicadores sem direção; `b3Dir` cairia no dicionário se a direção viesse nula | `app.js:1335-1336`, 1322 | Risco de leitura como desempenho | Rotular; tornar `b3Dir` estrito |
| X-18 | Menor | Denominador do E02 da Smart Fit: academias "inauguradas até novembro" entram com fatura de parte do ano (favorece a Smart Fit); o teto de combustível extrapola o Brasil | RS p.41 nota 2 | Exceção à regra única, defensável pela robustez | Marcar |

**Sem achado, verificado:** S35 da Smart Fit como `in_conflict` (correto e conservador);
proxies fora de nota e de cobertura; nenhum arquivo commitado de `config/scoring/` editado; a
mudança em `test_indicator_registry.py` atualiza o conjunto esperado sem enfraquecer o teste;
período do WGEA 2025-26 (abril de 2025 a março de 2026) correto.

## 3. Recomputação independente (sem `derive.py`)

Todos conferem com a Silver (tolerância 1e-6):

| Saída | Valor |
|---|---|
| E02 Smart Fit 2025 / 2024 / 2023 | 228,574 / 225,588 / 231,182 |
| E05 Smart Fit 2025 / 2024 | 30,108 / 35,636 |
| E05 The Gym Group 2025 | 76,171 |
| E05 SATS 2025 / 2024 | 24,392 / 19,906 |
| E05 Basic-Fit 2025 / 2024 | 22,412 / 31,250 |
| E16 Smart Fit / SATS / Basic-Fit 2025 | 15,266 / 4,538 / 6,238 |
| E16 The Gym Group 2025 (motor) | 10,394 |
| S02 Smart Fit 2025 / 2024 | 41,016 / 42,419 |
| S02 SATS 2025 / 2024 | 23,321 / 19,747 |
| S02 Basic-Fit 2025 / 2024 | 45,685 / 55,970 |
| S06 Smart Fit (dois CNPJs) / média ponderada | 4,3 e 7,2 / 5,960 |
| S03 Viva (WGEA) | 28,236 |
| E03 SATS 2025; E10 Smart Fit 2025; E17 TGG 2025; S07 TGG 2024; E15 TGG 2025 | 127,351; 23,057; −10,479; 31,443; 39,175 |
| PX-E16-PERCLUB SATS 2025; PX-E03-DENS Smart Fit 2025 | 12,572; 91,116 |

A fórmula (n − posto médio) ÷ (n − 1) × 100 reproduz todas as notas. Pilares E 2025
conferem. `derive.py`: gramática segura (sem `eval`); insumo ausente, ambíguo, rejeitado ou
em conflito impede o cálculo, exceto insumo fixado (X-15); `transformation_input` lista todas
as versões-insumo nas 71 saídas; idempotente; onde há valor derivado e publicado na mesma
célula (E05 SATS/BF) a tabela escolhe explicitamente o publicado.

## 4. Cenários do pilar E 2025 (recalculados)

| Cenário | Basic-Fit | SATS | The Gym Group | Smart Fit |
|---|---|---|---|---|
| Candidata | 64,58 | 68,75 | 60,42 | 31,25 |
| Sem o E05 da Smart Fit (X-02) | 66,67 | 72,92 | 60,42 | insuficiente (37,5%) |
| E16 com Escopo 1 só de energia (X-01) | 64,58 | 68,75 | 43,75 | 47,92 |
| X-01 e X-02 juntos | 66,67 | 72,92 | 43,75 | insuficiente |
| Sem o E05 estimado da The Gym Group | 66,67 | 72,92 | insuficiente | 37,5 |
| Qualquer valor de E16 excluído, ou sem E02, E05 ou E16 | insuficiente | insuficiente | insuficiente | insuficiente |

Pelo entendimento do auditor: E02 ranking com condições; E05 ranking com 4 pares sem a Smart
Fit; E16 só dado ou descritivo até a harmonização do Escopo 1; S02 descritivo; S06 só dado;
G01 ranking.

## 5. Insumos reconferidos no documento-fonte

- **Smart Fit:** E02 2025 (275.660.071 kWh; 1.206 academias; RS 2025 p.41), 2024 (806.433,39
  GJ; 993; RS 2024 pp.38–39) e 2023 (695.766 GJ; 836; RS 2023 pp.33–35): conferem. E05 2025
  (298.780,94 de 992.376,26 GJ) e 2024 (287.378 GJ; 35,64%): conferem. E16: Escopo 1
  18.714,41 (estacionária 4.952,27; fugitivas 13.758,37), Escopo 2 5.634,25, "Dados do
  Brasil", método não declarado (RS 2025 p.37); 1.595 mil alunos (release 4T25 p.11):
  conferem. S02 2025 (4.821 saídas; 11.754): não verificado (layout do PDF); S02 2024 (9.748):
  confere. S06: 95,7% e 92,8%; 944 e 1.264; CNPJs: conferem (vínculo do segundo CNPJ não
  verificado).
- **SATS:** Escopo 1 139; Escopo 2 location 3.287 (texto diz 3.274; tabela consistente);
  755.000 membros; E05 23.111 de 94.749 MWh; 2.400 saídas (2025); frases de independência
  (AR2024 p.22; AR2025 p.25): conferem. Quadro 10.291: não isolado no layout.
- **Basic-Fit:** Escopo 1 6.851; Escopo 2 location 23.216 (AR2025 p.44); 4,82 mi; mix
  energético; saídas 4.309 e 5.002; quadro 9.432 e 8.937: conferem (perímetro: X-10).
- **The Gym Group:** 53.798.928 e 44.542.501 kWh; "92%"; Escopo 1 1.554; Escopo 2 8.040;
  923.000 membros: conferem.
- **Viva:** 544 demissões de casuais (WGEA p.4): confere; 72, 21 e 2.256: não verificado.
- **Grupo B3:** S01 e S07 de Smart Fit, Cogna e Americanas; aderência ao Código de Smart Fit
  (48/50) e Cogna (47/50): conferem com os zips da CVM.

## 6. Linhas `use` apoiadas em estimativa, limite ou decisão provisória

E02 Smart Fit 2023/2024/2025 (limite inferior); E05 Smart Fit 2025 (limite superior); E05
The Gym Group 2025 (`estimated`); E16 Basic-Fit 2025 (Clever Fit); E16 Smart Fit 2025
(limite); S06 Smart Fit 2025 (`estimated`); G01 SATS 2024/2025 (provisório); G09 Smart Fit
2024/2025 (limite inferior, herdado da v0.5); E16 SATS 2025 (insumo fixado sobre conflito
não resolvido).

## 7. Testes executados pelo auditor

`uv run pytest`: código 0 (1 xfail documentado). `seib-registry validate`: OK (149 fontes,
120 indicadores, 46 métricas, 62 entidades). `calc --dry-run` em cópia: 71 sem mudança, 1
desabilitada. `seib-score` não executado (sensibilidades calculadas à mão).

## 8. Não verificado

- Item 5: amostra automática (número presente na página), não semântica; duplicatas entre
  lotes não procuradas de forma sistemática; lote `.c10` da SATS 2021 não conferido.
- Item 6: 9 valores do grupo B3 (não os 25 pedidos); remuneração e proxies do Código não
  conferidos.
- Item 8: só o doc 05 e a contagem do doc 04; docs 01, 02 e 03 não conferidos.
- Exclusão de refrigerantes pela The Gym Group (hipótese); intensidade de combustível fora
  do Brasil; valores da Viva no WGEA além do 544; renderização do dashboard.

## 9. Questões devolvidas ao architect e ao usuário

1. Harmonizar o Escopo 1 do E16 ou tirar a Smart Fit da comparação.
2. Aceitar o E05 da Smart Fit 2025 sem piso demonstrado.
3. Manter o G01 da SATS em 7 de 7.
4. Guarda no motor para `estimated`.
5. Tirar o S06 da Smart Fit do id original.
