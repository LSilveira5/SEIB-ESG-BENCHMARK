# Reauditoria focalizada do Ciclo 1 (primeira atividade do Ciclo 2)

- **Data:** 2026-11-17 · **Agente:** `independent-auditor` (claude-opus-5-5), somente leitura.
- **Estado auditado:** commit `21a2167` (branch `fase-2/piloto-dados-e-scoring`). Os 748
  arquivos de `C:\dev\ESG_CFA_backups\2026-11-17_pre-ciclo2\BACKUP_MANIFEST.sha256` foram
  conferidos integralmente, antes e depois do commit: 748/748, sem divergência. O manifesto
  não cobre `src/`, `docs/`, `exports/` nem `data/raw`.
- **Configuração auditada:** `pilot_v0.2.yaml` 10bf45b5… · `harmonized_inputs_v0.2.yaml`
  aa1e5157… · `indicator_roles_v0.1.yaml` 038fb7f4… · `b3_fre_rules_v0.1.yaml` 0dd93731….
- **Mudanças de terceiros durante a auditoria (não auditadas):** criação de
  `config/scoring/indicator_matrix_v0.3.yaml` e `proxy_metrics_v0.3.yaml`, apesar do
  congelamento de `config/`; arquivos `*.c3.jsonl` em `data/staging` (fora do objeto).
- **Arquivamento:** transcrito pelo `architect` a partir do handoff do auditor; achados,
  números e severidades preservados, formatação ajustada. Respostas em
  [`../phase-2/11_REAUDIT_RESPONSE.md`](../phase-2/11_REAUDIT_RESPONSE.md).

## Veredito por prioridade

| # | Prioridade | Veredito |
|---|---|---|
| 1a | C-1 (G07 totalmente empatado) | **Sustenta** |
| 1b | B-1 (ano da composição do conselho na B3) | **Não sustenta** |
| 2 | TGG S15 e Xponential G20 | Sustenta com ressalva |
| 3 | Normalização (E02, E05, G01, G03, S08) | Sustenta: a conta confere; comparabilidade na prioridade 5 |
| 4 | Dados ausentes | Sustenta com ressalva |
| 5 | Comparabilidade | **Não sustenta** para E05 2024, S08 e E02 da Smart Fit |
| 6 | Pesos e agregação | Sustenta |
| 7 | Cobertura mínima | Sustenta |
| 8 | Desempenho × disclosure | Sustenta com ressalva |
| 9 | Integridade de Silver | Sustenta com ressalva |
| 10 | Harmonização da B3 | **Não sustenta** como "exercício Y"; a conta está correta |

## O que foi verificado

**1a — C-1.** `normalization.py:147-151` gera `DROPPED_ALL_TIED`; `engine.py:352-353` põe G07
em `withdrawn`; `aggregate.py:93-96` calcula o peso sobre todas as unidades ativas e exclui
as retiradas da nota e da cobertura. Em 2025, G07 tem os 4 pares em `separated`, status
`dropped_all_tied`; pilar G com cobertura 0,4 (G01 e G03) para Smart Fit, Basic-Fit, Planet
Fitness e TGG, e 0,2 para SATS e Viva — todos `insufficient`, sem número. A leitura "o peso
fica na base do pilar" é correta e conservadora (a alternativa daria 2/4 = 50% e reabriria o
C-1). Ressalva: a decisão não está em `SCORING_PILOT_V0.1.md`, só na nota 04, itens 15–16.

**2 — Atribuições rejeitadas.** `f6efaa38` e `69de6231` continuam em Silver com uma única
versão e um único evento `rejected`; nenhuma versão foi alterada. Ainda constam como `use`
em linhas de catálogo de risco da harmonizada v0.2 (linhas 8521 e 9948); o motor as exclui
como `linha_invalida_insumo_rejeitado`. Não estão em nenhum insumo de nota.

**3 — Normalização.** Recalculados à mão os 9 cortes indicador × ano com nota em 2024/2025
(E02 2024 e 2025; E05 2024; G01 2025; G03 2024 e 2025; S08 2024 e 2025), a partir dos
`version_id` da v0.2 e dos valores de Silver: valor derivado, teto de 50, postos médios,
empates e nota. Interpolações das `positioned_only` conferidas (Curves G03 2024 = 20,545;
Bluefit S08 2024 = 67,404; Bluefit S08 2025 = 63,596; Curves G03 2025 = 4,32). **Nenhuma
divergência** com `indicator_scores`.

**4 — Dados ausentes.** Nenhum `fill_null`, imputação ou média em caminho de valor (a exceção
de `b3_rules.py:201` só alimenta uma marca). Categorias pedidas pelo usuário:

| Categoria | Situação |
|---|---|
| Não divulgado | Existe, misturado com "não coletado" |
| Não aplicável | Não existe (água declarada não material por Basic-Fit e SATS vira `missing`) |
| Não coletado | Não existe separado |
| Não comparável | Parcial: códigos `exclusion_reason` dispersos, sem categoria própria |
| Não verificável | Não existe |
| Estimado | Só a natureza `estimated` é excluída; estimativa da própria empresa dentro de valor reportado não é marcada |
| Em conflito | Existe |

**5 — Comparabilidade.** A guarda de bases de medição está correta. A defasagem de exercício
só é checada para `fiscal_year` (`inputs.py:281`). Linhas `use` discutíveis da v0.2:

1. E02 Smart Fit 2024 (só eletricidade, 993 unidades medidas, denominador de fim de período): **não**.
2. E02 Smart Fit 2025: **não** (denominador inclui unidades inauguradas até nov/2025).
3. E02 Planet Fitness 2024: com ressalva forte (numerador inclui escritórios; a p.41 publica a linha "Corporate clubs", 429.914.548 kBtu, ≈454,9 MWh/clube contra 460,0, e a energia das franquias; a posição não muda).
4. E02 Basic-Fit 2024/2025: com ressalva (inclui carros e escritórios; 27–32% da energia é estimada pela empresa e não está marcada).
5. E02 SATS 2024/2025: com ressalva (só energia comprada; aquecimento nórdico; sem controle de tamanho).
6. E02 TGG 2024/2025: sustenta com ressalva (fim de período).
7. E05 Smart Fit 2024 (35,64%): **não** (R-5).
8. E05 Planet Fitness 2024: com ressalva (só operações próprias).
9. E05 Basic-Fit × SATS: com ressalva (garantias de origem × energia comprada).
10. E05 TGG 2025 (excluída): exclusão certa, mas incoerente com a inclusão da Smart Fit.
11. S08 SATS 70% em 2024 e 2025: **não** (provável erro da fonte; empata em 1º após o teto).
12. S08 Planet Fitness (gerentes de clube incluídos, só próprias): **não**.
13. S08 Viva 2025 (20%): **não** (CEO + subordinados diretos, n muito pequeno, fotografia de junho).
14. S08 Smart Fit 2025 (FRE "Liderança", provavelmente só Brasil): com ressalva.
15. S08 Basic-Fit (Hay 18+) e TGG (definição ampliada em 2025): com ressalva (quebra de série).
16. G01 Basic-Fit 83,3% (conselho de supervisão em estrutura de dois níveis): com ressalva (viés estrutural a favor).
17. G01 Planet Fitness 2025 (proxy de mar/2026, H6.3b): sustenta com ressalva.
18. G01 Smart Fit 2025 (3/9, RS): sustenta; diverge da B3 (44,4%) — R-1.
19. G03 Smart Fit 2025 (FRE de 25/05/2026): **não**, pelo período (C-2); a composição de 31/12 seria 1/9 = 11,1%; a posição não muda.
20. G03 Viva (junho) e Planet Fitness (mar/2026, 10% de gênero não declarado): com ressalva (data-base não uniforme).

**6 — Pesos e agregação (2025, à mão).** E: E02 e E05 a 0,125; E16 e E22 a 0,25; E30, E31 e
E34 a 0,0833 — só E02 pontuado, cobertura 12,5%. S: S02, S06, S08 a 1/9; S16 e S18 a 1/6;
S30 a 1/3 — só S08, cobertura 11,1%. G: cinco unidades a 0,2 — 0,4 ou 0,2. Tudo confere com
`pillar_scores`; a renormalização de `aggregate.py:105` está correta.

**7 — Cobertura mínima.** Nenhum pilar abaixo do limiar exibe número em `pillar_scores`,
`esg_performance`, `rankings` ou `RANKING_PRELIMINAR.md`.

**8 — Desempenho × disclosure.** Nenhum `disclosure_score`, `context_only` ou `risk_score`
entre os 18 `pillar_score`; o DDQ não toca a nota. DDQ da Smart Fit 2025 recalculado:
R = (27×1 + 129×0,5)/156 = 58,65; C = 31/40 = 77,5; A = 50; T não avaliado;
DDQ = (0,3·58,65 + 0,25·77,5 + 0,2·50)/0,75 = **62,63**, igual ao Gold.

**9 — Integridade de Silver.** 16.034 versões; 51 são derivações antigas do scoring (49
observações), fora da visão de valores e da Coverage Matrix. Visão de valores: 15.983
versões, 15.907 vigentes. Conflitos: 19 grupos, 38 versões, nenhum resolvido. Eventos de
verificação: 257 → 297; `_commits.jsonl` 268 → 308. `seib-data validate` não escreve em
Silver (só em `dry-run/`); invariantes OK. `verify` repetido não gera commit (B-8 sustenta).

## Achados

| # | Sev. | Achado | Correção recomendada | Responsável |
|---|---|---|---|---|
| R-1 | **Crítico** | **B-1 não foi corrigido.** Na B3, a composição de conselho "do exercício Y" é a eleita na AGO de Y+1. Os arquivos de detalhe da CVM trazem só a ÚLTIMA versão de cada ano-ref, entregue em abril–maio de Y+1; a janela (30/06/Y, 30/06/Y+1] com "a mais recente" escolhe justamente essa. Em 100 de 101 entidade-anos de 2024/2025 a versão usada foi entregue depois de 31/12 (86 em maio–junho). Smart Fit 2025: FRE 2025 v18 (25/05/2026), `Data_Posse` = 2026-04-24 para 7 dos 9 conselheiros → G01 = 4/9 = 44,4%, contra 3/9 em 31/12/2025 (RS 2025 p.66). Contrafactual com 33,3%: 29º → 38º de 46 (pilar parcial de 42,6 para 28,2). A resposta 06 afirma que os grupos "devem usar a composição de 31/12": falso. Recalculados por código independente G01, G03 e o pilar parcial de 2024–2026 para as 46–48 companhias: 0 divergências — a regra é aplicada fielmente; ela é que está errada (`b3_rules.py:102-104,152-162`; `pilot_v0.2.yaml:44`) | (a) rotular como "composição na entrega anual do FRE (≈maio de Y+1)", manter a comparação uniforme dentro da B3, sem chamar de "exercício Y" nem cruzar com o grupo de academias; ou (b) reconstruir a composição em 31/12/Y com `Data_Posse`/`Data_Inicio_Primeiro_Mandato`, aceitando a perda de quem saiu, ou usar o relatório anual. Em qualquer caso: nova versão de `b3_fre_rules`, retificação da resposta 06 e do 08, reauditoria | `architect` (decisão), `data-engineer` |
| R-2 | Importante | O resumo e os rankings da B3 trazem 2026, exercício não encerrado ("Exercício mais recente com dados: 2026", Smart Fit 35º de 46); o grupo de academias também tem linhas de 2026 | Limitar a exercícios encerrados ou rotular "fotografia em curso" | `data-engineer` |
| R-3 | Importante | G01 da B3: conselho sem nenhum independente vira "ausente", não 0% (hoteis-othon 2024 e 2025; uniao-pet 2024; westwing 2025). O pior desempenho sai do ranking (`b3_rules.py:196-198`) | Composição completa no FRE e categoria ausente = 0 | `data-engineer` |
| R-4 | Importante | C-2 continua nos resultados oficiais: G03/smartfit/2025 usa o FRE 2025 v18 (25/05/2026); o relatório 08 publica "6ª de 6, 12,5%" | v0.3 com a fotografia de 31/12 | `esg-specialist` |
| R-5 | Importante | E05: tratamento incoerente; "1ª de 4 em energia renovável" (Smart Fit 2024) não se sustenta. O RS 2024 (p.39) registra consumo 100% elétrico (519.055 + 287.378 = 806.433 GJ), logo 35,64% é percentual da eletricidade; a TGG foi excluída por esse mesmo motivo, e Basic-Fit e SATS medem sobre a energia total | Excluir também a Smart Fit ou criar a base de medição `pct_electricity` | `esg-specialist` |
| R-6 | Importante | E02 viola a regra do dicionário ("número médio de academias… não apenas quantidade no fechamento") e favorece a Smart Fit: todas as linhas usam fim de período; Smart Fit só eletricidade em perímetro parcial; Planet Fitness soma escritórios | Denominador médio ou exclusão; Smart Fit "não comparável" até haver energia total; para a PF usar "Corporate clubs" | `esg-specialist` |
| R-7 | Importante | S08 compara definições incompatíveis (gerentes de clube × alta gestão × recorte Brasil); o 70% da SATS é idêntico ao total de mulheres | Fixar um nível (alta gestão) ou retirar S08 do conjunto de nota; investigar a SATS | `esg-specialist` |
| R-8 | Importante | O ranking de DDQ não é comparável entre entidades: conjuntos de componentes diferentes; R depende do esforço de verificação do próprio SEIB (55 amostras para a Smart Fit, 9 para a Viva); T da Smart Fit "não avaliado" embora a asseguração tenha data (07/05/2025, RS 2024 p.97); na B3 só a Smart Fit tem A | DDQ só com componentes comuns, R sem o fator de verificação do SEIB, datas coletadas | `esg-specialist`, `data-engineer` |
| R-9 | Importante | Painel de risco: `b9fa0d54` (Xponential 2025, fraqueza de controles como G20) segue ativo e entra no alerta crítico; e a exclusão da linha TGG S15 2025 fez sumir o S15 = 0 de empregados (`ba048c1b`, confirmado) | Reclassificar por NOVA observação (nunca editar): 0,04/milhão de visitas da TGG em S35; fraqueza de controles em métrica fora do dicionário, marcada "reclassificado de…"; v0.3 deixa de citar as rejeitadas e repõe `ba048c1b` | `document-intelligence`, `esg-specialist` |
| R-10 | Importante | Taxonomia de ausência insuficiente (tabela acima) | Novo campo de status; marcar estimativa da empresa | `data-engineer`, `architect` |
| R-11 | Menor | B-4 corrigido no código, mas as 4 versões históricas nunca entraram em Silver | Reingestão | `data-engineer` |
| R-12 | Menor | Governança da configuração: `b3_fre_rules_v0.1.yaml` editado no lugar mantendo 0.1.0 e descrevendo regras obsoletas; "ano-ref − 1" de S08 fixado no código; `pilot_v0.1.yaml` editado de novo; arquivos v0.3 criados em `config/` durante a auditoria | — | `architect` |
| R-13 | Menor | B3: G03 inclui "Sem resposta" no denominador e S08 exclui; G01 trata o código 20 como não independente e exclui os códigos 29/39 do denominador | Uniformizar | `data-engineer` |
| R-14 | Menor | Textos desatualizados (docstrings dizem que o motor grava em Silver; ajuda de `--harmonized` aponta a v0.1; metodologia não registra a decisão do C-1) | — | `data-engineer`, `esg-specialist` |
| R-15 | Menor | Fotografias de 30/06 (Viva) não recebem marca de defasagem do motor; a marca só existe na harmonizada | — | `data-engineer` |

## Segunda extração cega

40 insumos `use` da v0.2 antes não verificados (Smart Fit 17, Planet Fitness 12, Basic-Fit
6, SATS 4, TGG 1; 27 entram em E02, E05, G01, G03 ou S08). Ficha cega; leitura da página
renderizada e do texto, da tabela HTML ou da linha do CSV da CVM; comparação depois.
**40/40 confirmados** (limite inferior de 95% ≈ 91%). Ressalvas nas notas dos eventos: a
linha "Men" da tabela da PF soma mais de 100%; a lista de conselheiros da Smart Fit de 2023
pode ser posterior a abr/2024; o E01 da PF inclui os CSCs; o E05 da Smart Fit é percentual
de eletricidade. Eventos gravados com `seib-data verify` (método `second_extraction`).

## Resposta direta do auditor

- **Notas por indicador, internas e preliminares: sim, com condições.** Pode divulgar G01
  (academias, com ressalva de definição) e G03 (academias, depois de corrigir o C-2). E02
  só com a Smart Fit marcada "não comparável" ou depois de corrigir o R-6. E05 2024 e S08
  não devem ser divulgados na forma atual. Na B3, só rotuladas como "composição na entrega
  anual do FRE de Y+1", sem 2026, e depois do R-3.
- **Notas de pilar:** o mecanismo está correto e conservador, mas a divulgação depende de
  resolver R-1, R-4, R-5, R-6 e R-7 e de reauditar. Hoje nenhum pilar das academias atinge o
  limiar.

## Testes, limitações e não auditado

- `uv run pytest`: todos passaram, 1 xfailed. `seib-registry validate`: OK. `seib-data
  validate`: invariantes OK; com `--exclude "*.c3.jsonl"`, 4 versões B-4 pendentes.
- Limitações: mesma família de modelos dos coletores; a ficha "cega" mostrava seção e
  perímetro; nenhuma URL externa aberta.
- Não auditado: licenças e URLs; `calculations.yaml`; controvérsias; cenário exploratório;
  insumos das redes posicionadas além da conta; arquivos v0.3 e `*.c3.jsonl`; qualidade dos
  testes; `ESG_VALUATION_REFERENCES.md`.
