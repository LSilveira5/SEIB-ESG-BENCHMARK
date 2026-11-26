# Relatório do Ciclo 2 — matriz quantitativa, ranking e comparabilidade

- **Data:** 2026-11-17 · **Consolidação:** `architect`
- **Escopo:** exclusivamente ESG. Nada de valuation foi desenvolvido; a planilha de
  valuation da equipe não foi aberta, copiada nem alterada.
- **Estado:** resultados **preliminares, não validados**. Execução oficial: motor
  `seib.scoring@0.4.0`, `pilot_v0.4.yaml` (sha256 a11feeb0…), `harmonized_inputs_v0.4.yaml`
  (252de538…), matriz `indicator_matrix_v0.3.yaml`, Silver no commit `…ingest-d20894`.
- **Validação independente:** a v0.3 foi auditada
  ([relatório](../audits/2026-11-17-auditoria-v0.3-ciclo-2.md)). A v0.4, que corrige os
  achados, **não foi reauditada**; a única conferência independente dela é que o ranking de
  mulheres no conselho de 2024 reproduz os valores calculados pelo auditor.

## 1. Respostas às perguntas do critério de sucesso

| Pergunta | Resposta |
|---|---|
| Melhor desempenho ambiental | **Sem resposta por pilar** (cobertura de 12,5%). No único indicador com ranking, energia por academia: Basic-Fit, The Gym Group, SATS, Planet Fitness, nessa ordem, em 2024 e 2025. Smart Fit e Viva Leisure fora |
| Melhor desempenho social | **Sem resposta.** Nenhum indicador social tem ranking (cobertura 0%) |
| Melhor governança | Pilar com nota em 2024 e 2025 para cinco empresas, com 60% de cobertura: Planet Fitness, SATS, Viva Leisure, The Gym Group, Smart Fit. **O pilar só fecha por causa de um indicador frágil** (§4) |
| Onde a Smart Fit se destaca | Em nenhum indicador ranqueado. Fora da nota: maior nota e maior taxa de recomendação no Glassdoor entre as seis (referência externa de contexto) |
| Fragilidades da Smart Fit | Última em independência do conselho, em mulheres no conselho e em independência do comitê de auditoria, em 2024 e 2025. Não comparável em energia (só eletricidade, perímetro parcial). Sem inventário de emissões antes de 2025 |
| Evolução | Independência do conselho: 33,3% (2023) → 37,5% (2024, 2025). Mulheres no conselho: 12,5% em 2024 e 2025. Séries ambientais e sociais não são comparáveis entre anos por mudança de perímetro ou de fórmula |
| Divulgação em relação aos pares | Sem nota agregada (a auditoria mostrou que ela mediria a profundidade da nossa coleta). Por componentes: a Smart Fit tem relato desde 2022 e asseguração limitada desde 2024; em células com valor comparável (26 de 80 nos indicadores pontuáveis, 2022–2025) fica no meio do grupo |
| Lacunas que impedem conclusões | §5 |

## 2. Resultados da execução oficial (universo principal)

Estado dos 18 indicadores pontuáveis:

| Ano | Com ranking (≥ 4 pares) | Descritivo (3 pares ou forçado) | Só dados |
|---|---|---|---|
| 2025 | E02, G01, G03, G09 | E05, S08 | 12 |
| 2024 | E02, G01, G03, G09 | E05, E16, S08 | 11 |
| 2023 | G01, G03 | E02, G07, G09, S08 | 12 |

**Energia por academia (E02), MWh por academia — menor é melhor**

| Empresa | 2024 | 2025 | Posição |
|---|---|---|---|
| Basic-Fit | 174,3 | 181,3 | 1ª |
| The Gym Group | 219,9 | 213,1 | 2ª |
| SATS | 369,9 | 347,7 | 3ª |
| Planet Fitness | 478,1 | 499,7 | 4ª |

**Independência do conselho (G01), % — maior é melhor**

| Empresa | 2024 | 2025 | Posição em 2025 |
|---|---|---|---|
| Basic-Fit | 83,3 | 83,3 | 1ª |
| Planet Fitness | 75,0 | 80,0 | 2ª |
| Viva Leisure | 75,0 | 75,0 | 3ª |
| SATS | 71,4 | 71,4 | 4ª |
| The Gym Group | 42,9 | 50,0 | 5ª |
| Smart Fit | 37,5 | 37,5 | 6ª |

**Mulheres no conselho (G03), % dos assentos — pontua até 50%**

| Empresa | 2024 | 2025 | Posição em 2025 |
|---|---|---|---|
| SATS | 42,9 | 42,9 | 1ª |
| Planet Fitness | 50,0 | 40,0 | 2ª |
| Basic-Fit | 33,3 | 33,3 | 3ª |
| The Gym Group | 14,3 | 25,0 | 4ª (empate) |
| Viva Leisure | 25,0 | 25,0 | 4ª (empate) |
| Smart Fit | 12,5 | 12,5 | 6ª |

**Independência do comitê de auditoria (G09), %** — Planet Fitness, The Gym Group, SATS e
Viva Leisure: 100% (empatadas em 1º). Smart Fit: 66,7% (5ª). Basic-Fit: não divulga.

**Pilar de Governança** (média de G01, G03 e G09; cobertura 60%; separação CEO/chairman
retirada por empate)

| Empresa | 2024 | 2025 |
|---|---|---|
| Planet Fitness | 77,5 | 74,2 |
| SATS | 60,8 | 67,5 |
| Viva Leisure | 57,5 | 50,8 |
| The Gym Group | 34,2 | 37,5 |
| Smart Fit | 0 | 0 |
| Basic-Fit | sem nota (40%: não divulga G09) | sem nota |

Ambiental: 12,5% de cobertura (só E02). Social: 0% (S08 passou a descritivo). **Não há nota
ESG consolidada nem ranking ESG.** Risk & Controversy, FMS e IMS: não avaliados.

A nota é posição relativa por posto: quem fica em último num indicador recebe 0 nele. O 0
da Smart Fit significa "última nos três indicadores", não "governança nula".

## 3. Entregáveis

| # | Entregável | Onde | Estado |
|---|---|---|---|
| 1 | Reauditoria do motor | `docs/audits/2026-11-17-reauditoria-ciclo-1.md`; `…-auditoria-v0.3-ciclo-2.md` | Entregue |
| 2 | Matriz dos 120 indicadores | `config/scoring/indicator_matrix_v0.3.yaml`; `docs/methodology/SCORING_METHOD_V0.2.md` | Entregue |
| 3 | Matriz de cobertura das seis | `exports/ciclo2/` (CSV e aba do Excel) | Entregue |
| 4 | Base harmonizada | `config/scoring/harmonized_inputs_v0.4.yaml`; `exports/ciclo2/SEIB_matriz_quantitativa_ciclo2.xlsx` | Entregue |
| 5 | Score ambiental | — | **Não produzido**: cobertura de 12,5% |
| 6 | Score social | — | **Não produzido**: nenhum indicador com ranking |
| 7 | Score de governança | `exports/ciclo2/pillar_scores.csv` | Produzido para 5 empresas em 2024 e 2025, com ressalva forte (§4) |
| 8 | Disclosure & Data Quality | `exports/ciclo2/ddq.csv` | Só componentes; sem nota agregada |
| 9 | Risk & Controversy | painel de eventos e alertas | Não avaliado como nota |
| 10 | Ranking ESG preliminar | — | **Não produzido**: dois pilares insuficientes |
| 11 | Dashboard interativo | `exports/ciclo2/dashboard/index.html` | Entregue |
| 12 | Comparabilidade e limitações | este documento | Entregue |

## 4. Ressalvas de comparabilidade por resultado

**Pilar de Governança.**
- Fecha só porque G09 entra. Sem ele a cobertura seria 40% e não haveria nota.
- G09 quase não discrimina: quatro empresas empatam em 100% e ele só separa a Smart Fit.
- O valor da Smart Fit em G09 (2 de 3) é limite inferior: o terceiro membro não tem rótulo
  no Formulário de Referência, e o relatório de sustentabilidade de 2025 rotula só 1.
- A SATS tem comitê de 2 pessoas e independência declarada coletivamente.
- O pilar cobre um único tema, composição do conselho. Compliance, remuneração,
  transparência e gestão de riscos não entram.
- A Basic-Fit, primeira em independência, fica sem nota por não declarar a independência
  do comitê.

**Independência do conselho (G01).**
- Definições de independência diferem por mercado e não foram harmonizadas.
- Basic-Fit: conselho de supervisão em estrutura de dois níveis (viés estrutural a favor).
- SATS: 5 de 7 pela definição estrita; pela declaração ampla da empresa seria 7 de 7.
- Viva Leisure: 3 de 4; se o secretário/CFO listado contasse como conselheiro, 3 de 5.
- Smart Fit: 3 de 8 (Formulário de 12/01/2026) ou 3 de 9 (relatório de sustentabilidade);
  última em qualquer leitura.
- Valores de Smart Fit, Planet Fitness, Viva, The Gym Group e SATS são contagens de rótulos
  publicados por conselheiro.

**Mulheres no conselho (G03).** Datas-base não uniformes (junho na Viva; março do ano
seguinte na Planet Fitness, que tem 10% de gênero não declarado).

**Energia por academia (E02).** Perímetros heterogêneos: Planet Fitness só clubes próprios
(cerca de 10% da rede) e ainda com escritórios no numerador (a linha só dos clubes foi
coletada, mas o motor não a casou com o denominador; o valor de 2024 seria 472,8 em vez de
478,1, sem mudar a posição); SATS só energia comprada; Basic-Fit com carros, escritórios e
27–32% estimado pela empresa. Sem ajuste de clima nem de tamanho da unidade.

**Mulheres na alta gestão (S08).** Só descritivo: os níveis não são os mesmos entre
empresas e os grupos têm de 5 a 39 pessoas.

## 5. O que impede cada resultado

| Resultado | Impedimento |
|---|---|
| Pilar ambiental | Só energia tem pares. Renovável tem 3 (Smart Fit e The Gym Group medem só eletricidade). Emissões por aluno: perímetros de emissões e de alunos não casam em quase todas. Água e resíduos: não divulgados por Basic-Fit, SATS, The Gym Group e Viva. Viva Leisure não publica nenhum dado ambiental |
| Pilar social | LTIFR e dias perdidos: nenhuma das seis publica. Taxa de acidentes: só a Planet Fitness em base comparável. Turnover: fórmulas diferentes. Gender pay gap: 2 pares. NPS: nenhum comparável |
| Nota ESG consolidada | Dois pilares insuficientes |
| Risk & Controversy | A base de eventos é desigual entre empresas (Smart Fit com Formulário de Referência e busca prioritária) |
| DDQ comparável | A cobertura mede a profundidade da nossa coleta; faltam datas de publicação |
| FMS e IMS | Matriz de materialidade não construída |

Categorias de ausência em 2025 (120 indicadores × 6 empresas = 720 células): com valor 222;
não coletado 268; não divulgado 202; não comparável 21; em conflito 3; estimado 2; não
verificável 2.

## 6. Dados novos do ciclo

- Coleta aprofundada das seis empresas (2022–2025): cerca de 480 observações e 410 notas
  de cobertura; Silver com 16.353 valores vigentes.
- Proxy statements da Planet Fitness (2022–2025) e relatório ESG de 2025 completo;
  Relatórios de Sustentabilidade da Smart Fit de 2022 a 2024 (ciclo anterior) e lacunas
  dirigidas; rótulos de conselho de The Gym Group, Viva e SATS.
- Referências externas de qualidade de trabalho (63 registros): pesquisas de engajamento
  das empresas, selos, e agregados do Glassdoor consultados manualmente pelo usuário.
- Conferência da análise ESG da equipe contra a base (`13_TEAM_ESG_ANALYSIS_CHECK.md`, retirado da cópia pública).
- Verificação: 337 valores conferidos por segunda extração em três auditorias, todos fiéis
  ao documento; 2 estavam no indicador errado.

## 7. Testes

`uv run pytest`: 295 testes passando, 1 falha esperada antiga. `seib-registry validate`:
OK. Dashboard regerado aberto em navegador sem interface: sem erros de console, nove abas.

## 8. Pendências

- ~~**Reauditoria da v0.4**, antes de qualquer nota ser tratada como válida.~~ Feita em
  2026-11-17 (§11): indicadores validados com condições; pilar de Governança **não validado**.
- ~~Decisão do usuário: manter a nota de governança com a ressalva, ou exigir que nenhum
  pilar feche por indicador que só discrimina uma empresa.~~ **Decidido em 2026-11-17: manter
  com ressalva** (§10); **posta em revisão pela reauditoria da v0.4** (§11).
- Decisão do usuário: troca de LTIFR por TRIR como preferido de segurança (sem efeito hoje).
- V-11: casar a linha "Corporate clubs" da Planet Fitness com o denominador.
- Confirmação humana dos quatro alertas que deixaram de disparar (dois da Xponential).
- Datas de publicação dos relatórios, para tempestividade.
- B3: divergência de tamanho de conselho entre seções do FRE (15 a 17 casos por ano).
- Manifesto de origem dos lotes FactSet em `data/restricted/` (achado B-5, ainda aberto).
- Backup fora da máquina.

## 9. Próximas prioridades

1. Reauditar a v0.4.
2. Fechar o pilar de governança com temas além do conselho: remuneração ligada a ESG,
   transparência da remuneração, canal de denúncias — exigem rubrica aprovada.
3. Ambiental: energia total e inventário de emissões da Smart Fit fora do Brasil; denominadores
   de alunos no perímetro das emissões.
4. Social: decidir o tratamento de segurança do trabalho e de turnover, que os pares não
   publicam de forma comparável.
5. Ratings de terceiros como referências independentes (MSCI, Sustainalytics, ISS, CDP).
6. Base estruturada de controvérsias para os pares.

## 10. Decisão do usuário: nota de governança mantida com ressalva (2026-11-17)

O usuário decidiu **manter a nota do pilar de Governança com a ressalva visível**. As regras
de publicação não mudaram (cobertura mínima de 50%, mínimo de 4 pares); nenhuma nota foi
alterada.

Para a ressalva não depender de texto manual, o motor passou a emitir dois diagnósticos por
linha de pilar com nota (`pillar_scores.csv`):

- `pivotal_units`: unidades com nota cuja ausência, sozinha, deixaria o pilar insuficiente.
- `low_discrimination_units`: unidades em que a nota só assume até 2 valores entre os pares
  de referência.

Resultado em 2024 e 2025 (academias): `pivotal_units` = G01, G03, G09 (o pilar está
exatamente no limite de 60% com mínimo de 50%: perder qualquer uma o torna insuficiente);
`low_discrimination_units` = G09. A ressalva aparece em `RANKING_PRELIMINAR.md`, logo abaixo
da linha do pilar, e na célula do pilar na aba "Visão geral" do dashboard.

Conferência: `pillar_scores.csv` e `indicator_scores.csv` regerados são idênticos aos
anteriores em todas as colunas preexistentes (612 e 1.467 linhas); só as duas colunas novas
foram acrescentadas. `ENGINE_VERSION` permanece 0.4.0 (diagnóstico aditivo, sem efeito em
notas); a reauditoria da v0.4 deve cobrir também este acréscimo. Teste:
`test_pillar_sensitivity_flags_units_that_close_the_pillar`. Suíte: 296 testes coletados,
`pytest` com código de saída 0.

## 11. Reauditoria independente da v0.4 (2026-11-17)

Relatório: `docs/audits/2026-11-17-reauditoria-v0.4-ciclo-2.md`.

**Veredito: sim com condições no nível de indicador; não para o pilar de Governança.**

- Aritmética reproduzida de forma independente (E02, G01, G03, G09 e pilar G, 2024 e 2025):
  tudo bate. Reexecução do motor em pasta temporária: saídas byte a byte idênticas.
- 72 de 72 valores de insumo relidos conferem com os documentos (releitura confirmatória,
  não cega).
- **W-1 (crítico): o pilar de Governança não deve ser tratado como resultado.** Ele só fecha
  com o G09, e no G09 a regra foi aplicada de forma assimétrica: na Smart Fit o coordenador
  do comitê não tem rótulo de independência e foi contado como não independente (2 de 3);
  na Basic-Fit, em que o documento rotula só o membro não independente, a célula foi
  excluída por "exigir subtração". O `architect` conferiu a assimetria na
  `harmonized_inputs_v0.4.yaml` (G09 basic-fit 2023–2025: `exclude`). Sob regra única:
  - coordenador da Smart Fit tratado como independente, ou célula excluída por ser limite
    inferior: G09 empata, é retirado, cobertura cai a 40% e **nenhuma empresa tem nota**;
  - Basic-Fit incluída por subtração (2 de 3): Basic-Fit passa a ter nota (56,7), Smart Fit
    3,3, Planet Fitness 80,0/76,7.
- **W-2 (alto): G01 da SATS (5 de 7)** resulta de inferência por cargo (representantes de
  empregados), que a regra V-3 exclui; a empresa declara os 7 independentes. Com 7 de 7 o
  primeiro lugar do pilar passaria da Planet Fitness para a SATS.
- W-3 a W-10: critério de `force_descriptive` não explícito para G01/G09; objeto não
  congelado e versão do motor sem hash de código; fotografia de governança da Smart Fit de
  2024 fora da janela de 6 meses; páginas de evidência incompletas; saídas v0.3 retiradas
  sem marca; números do relatório não reproduzidos; perímetro Clever Fit; testes faltantes.

**Afirmações deste relatório retiradas ou corrigidas pela reauditoria:**

- "Smart Fit última em independência do comitê de auditoria (G09)" e, por consequência, a
  nota 0 de pilar descrita em §2 como "última nos três indicadores": **não se sustentam como
  fato**. O valor de G09 da Smart Fit é limite inferior. Em G01 e G03 a Smart Fit continua
  última em qualquer leitura.
- A tabela do pilar de Governança em §2 e a decisão registrada em §10 ficam **suspensas** até
  a regra única de G09 (e a definição de independência de G01) ser decidida pelo usuário. As
  saídas em `exports/ciclo2/` ainda mostram a nota com a ressalva de sensibilidade; não
  foram alteradas, porque a correção exige nova versão de configuração.
- "16.353 valores vigentes" (§6): a Silver tem 16.425 observações, 16.431 versões não
  substituídas e 15.624 valores normalizados (contagem do auditor).
- "26 de 80" (§1): a matriz longa dá 18 de 72 células com valor para a Smart Fit.

**Status de V-1 a V-14:** corrigidos V-2, V-7, V-8, V-10, V-12, V-14; corrigidos com ressalva
ou resíduo V-1, V-4, V-5, V-6; parciais V-3, V-9, V-13; não corrigido V-11.

## 12. Versão v0.5: Basic-Fit incluída no G09 (2026-11-17)

Decisão do usuário após a reauditoria. Detalhe em `17_V04_REAUDIT_RESPONSE.md`. **Substitui a
tabela do pilar de Governança de §2** (preliminar, v0.5 não reauditada):

| Empresa | 2024 | 2025 |
|---|---|---|
| Planet Fitness | 80,0 | 76,7 |
| SATS | 63,3 | 70,0 |
| Viva Leisure | 60,0 | 53,3 |
| Basic-Fit | 56,7 | 56,7 |
| The Gym Group | 36,7 | 40,0 |
| Smart Fit | 3,3 | 3,3 |

As seis empresas têm nota. G09 da Smart Fit segue como limite inferior; G01 da SATS (W-2)
aguarda decisão.

## 13. Painel por tema como entrega principal (2026-11-17)

A proposta de rubricas (`docs/methodology/RUBRICS_PROPOSAL_V0.1.md`; não aprovada, fora do
motor) mostrou que só 10 dos 102 indicadores fora da nota são rubricáveis e que os pilares
Ambiental e Social não chegam a 50% de cobertura em nenhum cenário. Decisão do usuário:
reorganizar a entrega como **painel comparativo por tema**, sem nota única nos pilares que
não fecham. As regras de publicação não mudaram e nenhuma nota foi alterada.

- Dashboard: nova primeira aba "Painel por tema" (`src/seib/dashboard/template/app.js`,
  `renderTema`). Por pilar e tema, os 18 indicadores de desempenho comparável × seis
  empresas: valor e posição quando há ranking, comparação descritiva quando há 3 pares, e a
  categoria de ausência nos demais casos. Cada célula abre a evidência. Os outros
  indicadores do tema ficam recolhidos como contexto.
- Markdown: `exports/ciclo2/PAINEL_POR_TEMA.md` (2025 e 2024), gerado por
  `src/seib/dashboard/theme_panel.py` a partir do `dashboard_data.json`.
- O módulo só reorganiza o que o motor publicou: não calcula nota nem preenche ausência.
  Teste: `test_theme_panel_never_turns_absence_into_a_value`.
- Conferido em navegador sem interface: dez abas, sem erros de console, clique na célula
  abre a evidência.

## 14. Coleta dirigida .c6/.c7 e versão v0.6 (2026-11-17)

Instrução do usuário: transformar em nota os dados existentes e coletar mais. Detalhe em
`18_C6_HARMONIZATION.md`. Coleta: 196 observações e 98 notas de cobertura novas nas seis
empresas (backups verificados em `C:\dev\ESG_CFA_backups\2026-11-17_pre-c6\`).

**Pilar de Governança (preliminar, v0.6 não auditada; substitui §12 para 2025):**

| Empresa | 2024 | 2025 | Indicadores em 2025 |
|---|---|---|---|
| Planet Fitness | 80,0 | 76,7 | 3 |
| Basic-Fit | 56,7 | 67,5 | 4 |
| SATS | 63,3 | 60,8 | 4 |
| Viva Leisure | 60,0 | 56,7 | 4 |
| The Gym Group | 36,7 | 30,0 | 4 |
| Smart Fit | 3,3 | 3,3 | 3 |

Novo em 2025: presença no conselho (G05) com ranking. Ambiental e Social seguem
insuficientes; a coleta confirmou que os insumos que faltam não são publicados (Smart Fit:
unidades do perímetro de energia, perímetro do inventário de emissões, presença no conselho;
pares: água, resíduos, dias perdidos, definições de turnover e de acidentes).

**Decisão do usuário (2026-11-17): G05 permanece na nota de Governança**, apesar da
recomendação do `architect` de deixá-lo descritivo (baixa dispersão: quatro taxas entre 96,9%
e 100%; a ordem depende de uma ou duas ausências; a The Gym Group teria 100% sem a
conselheira que entrou em 01/05/2025). As saídas oficiais da v0.6 já refletem essa decisão;
a ressalva consta nas marcas das linhas de G05 da tabela harmonizada v0.6 e em
`18_C6_HARMONIZATION.md`.
