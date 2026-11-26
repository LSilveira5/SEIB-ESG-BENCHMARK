# Grupo B3 — dados abertos estruturados da CVM para a comparação nacional

- **Autor:** `data-engineer`, 2026-11-17, a pedido do `architect`. **Status:** PRELIMINAR, não auditado.
- **Pedido do usuário:** comparação ESG nacional da Smart Fit com o grupo `b3_adjusted` (48 companhias + Smart Fit, [`registry/entities/b3_universe.yaml`](../../registry/entities/b3_universe.yaml)), por indicador.
- **Entregáveis:** regras [`config/scoring/b3_fre_rules_v0.3.yaml`](../../config/scoring/b3_fre_rules_v0.3.yaml) (arquivo novo; a v0.2 segue intacta), importador [`src/seib/pipeline/b3_open_data.py`](../../src/seib/pipeline/b3_open_data.py), fonte nova [`registry/sources/cycle21_b3_open_data.yaml`](../../registry/sources/cycle21_b3_open_data.yaml), métricas de insumo [`registry/indicators/metrics/b3_open_data_metrics_v1.yaml`](../../registry/indicators/metrics/b3_open_data_metrics_v1.yaml), testes [`tests/test_b3_open_data.py`](../../tests/test_b3_open_data.py).

## 1. Resultado em uma frase

O grupo B3 passa de 4 para **19 indicadores comparáveis por regra uniforme** (4 com nota, como na v0.2, e
**15 novos exibidos sem nota**), todos com cobertura de 45 a 49 das 49 entidades nos exercícios/anos-ref
encerrados. Nenhum dos novos ganhou nota: na matriz v0.3 nenhum é `pillar_score` com direção; a
comparação é por valor, mediana do grupo e ordem descritiva rotulada.

## 2. Fontes e licença (verificado em 2026-11-17)

| Fonte (`source_id`) | Arquivos usados | Licença / termos | Evidência |
|---|---|---|---|
| `cvm-fre` (já registrada) | `fre_cia_aberta_2024/2025/2026.zip` (já em `data/raw/cvm-fre/`); `fre_cia_aberta_2023.zip` e `meta_fre_cia_aberta.zip` baixados agora | ODbL 1.0 (registro existente) | https://dados.cvm.gov.br/dataset/cia_aberta-doc-fre |
| `cvm-cgvn` (**nova**) | `cgvn_cia_aberta_2023…2026.zip` e `meta_cgvn_cia_aberta.zip` | "Licença Aberta para Bases de Dados (ODbL) do Open Data Commons" na página do conjunto | https://dados.cvm.gov.br/dataset/cia_aberta-doc-cgvn |
| ISE B3 / ICO2 B3 | **não baixado** | termos de uso não localizados: `https://www.b3.com.br/pt_br/termos-de-uso.htm` redireciona para página de erro; a composição da carteira vem de serviço JavaScript sem documentação | página do ISE B3 lida em 2026-11-17 |

Arquivos novos em `data/raw` (públicos, sem login; SHA-256 = nome do arquivo):

| Arquivo | `source_id` | SHA-256 | Bytes | Uso |
|---|---|---|---|---|
| cgvn_cia_aberta_2024.zip | cvm-cgvn | 0ca408184f15c58f… | 4.449.323 | exercício 2023 |
| cgvn_cia_aberta_2025.zip | cvm-cgvn | 1452c9ead33799af… | 4.268.180 | exercício 2024 |
| cgvn_cia_aberta_2026.zip | cvm-cgvn | 56c4bbb3738facdf… | 4.085.996 | exercício 2025 |
| cgvn_cia_aberta_2023.zip | cvm-cgvn | b552814d0d21bd02… | 4.604.756 | só inventário (exercício 2022) |
| fre_cia_aberta_2023.zip | cvm-fre | 64bd40014e3f7bb3… | 8.133.296 | só inventário (ano-ref 2023) |
| meta_fre_cia_aberta.zip | cvm-fre | 4e6c3d3ef4d4e973… | 32.148 | dicionário de dados |
| meta_cgvn_cia_aberta.zip | cvm-cgvn | 6ca0940dfa45f294… | 1.147 | dicionário de dados |

Os lotes FRE 2022–2026 e CGVN 2022–2026 aparecem na listagem com data de 15/11/2026 (reprocessados
pela CVM); os FRE 2024–2026 já guardados são os mesmos usados pelo importador anterior. Todos os
documentos novos estão nas fichas `documents.b3v3.jsonl` de cada entidade.

## 3. Inventário das tabelas

### 3.1 FRE (`fre_cia_aberta_<ano>.zip`; 36 tabelas em 2024–2026)

Lotes 2024–2026: índice (`fre_cia_aberta_<ano>.csv`), `acao_entregue`, `administrador_declaracao_genero`,
`administrador_declaracao_raca`, `administrador_membro_conselho_fiscal`, `administrador_PCD`, `auditor`,
`capital_social` (+ `_classe_acao`, `_titulo_conversivel`), `distribuicao_capital` (+ `_classe_acao`),
`empregado_local_declaracao_genero`, `empregado_local_declaracao_raca`, `empregado_local_faixa_etaria`,
`empregado_PCD`, `empregado_posicao_declaracao_genero`, `empregado_posicao_declaracao_raca`,
`empregado_posicao_faixa_etaria`, `empregado_posicao_local`, `membro_comite`, `mercado_estrangeiro`,
`outro_valor_mobiliario`, `participacao_sociedade`, `posicao_acionaria` (+ `_classe_acao`),
`relacao_familiar`, `relacao_subordinacao`, `remuneracao_acao`, `remuneracao_maxima_minima_media`,
`remuneracao_total_orgao`, `remuneracao_variavel`, `responsavel`, `titular_valor_mobiliario`,
`titulo_exterior`, `transacao_parte_relacionada`. O META (`meta_fre_cia_aberta.zip`) descreve 51
tabelas, inclusive as do leiaute antigo (2022: `ativo_imobilizado`, `auditor_responsavel`,
`capital_social_aumento` etc.).

Cobertura = entidades das 49 com a última versão do ano-ref no lote (contagem nos arquivos).

| Tabela / campo | Conteúdo | 2023 | 2024 | 2025 | 2026 | Uso no SEIB | Regra / observação |
|---|---|---|---|---|---|---|---|
| `empregado_posicao_declaracao_genero` | empregados por posição (Liderança, Não-liderança) × gênero (F, M, não binário, outros, sem resposta) | 47 | 48 | 49 | 47 | **S07** (novo); S08 (v0.2) | §4 |
| `empregado_posicao_local` | posição × região (5 regiões + Exterior) | 47 | 48 | 49 | 47 | **S01** (novo) | soma; confere com o total por gênero |
| `empregado_posicao_declaracao_raca` | posição × cor ou raça (IBGE) | 47 | 48 | 49 | 47 | **PX-S09-NEGROS** (novo) | proxy: uma dimensão |
| `empregado_local_declaracao_genero` / `_raca` / `_faixa_etaria` | região × gênero / raça / faixa etária | 47 | 48 | 49 | 47 | não usado | totais iguais aos das tabelas por posição em 2024–2026 (conferido); raça e idade do quadro total não são indicadores do dicionário (candidatos a contexto) |
| `empregado_PCD` | posição × PCD | — | 2 | 49 | 48 | não usado | só a partir do ano-ref 2025; fora do dicionário |
| `administrador_declaracao_genero` | órgão (CA efetivos/suplentes, CF, Diretoria) × gênero | 47 | 48 | 49 | 48 | G03 (v0.2); **PX-S08-DIRETORIA** (novo) | §4 |
| `administrador_declaracao_raca` | órgão × raça | 47 | 48 | 49 | 48 | **PX-G02-NEGROS** (novo) | proxy: uma dimensão |
| `administrador_PCD` | órgão × PCD | — | 11 | 49 | 48 | não usado | cobertura só desde 2025 |
| `administrador_membro_conselho_fiscal` | uma linha por administrador: órgão, cargo (código), datas de eleição, posse, **início do primeiro mandato**, prazo, eleito pelo controlador, nascimento, `Numero_Mandatos_Consecutivos`, `Percentual_Participacao_Reunioes` | — | 48 | 49 | 48 | G01, G07 (v0.2); **G06** (novo) | `Percentual_Participacao_Reunioes` e `Numero_Mandatos_Consecutivos` **vazios em 100%** das linhas do conselho em 2024–2026 → G05 inviável |
| `membro_comite` | membros de comitês: tipo (Auditoria, Financeiro, Remuneração, Risco, "Outros Comitês" + descrição livre), cargo (Membro, Presidente, Coordenador, Outros), datas | — | 39 c/ comitê de auditoria | 39 | — | não usado | **não há campo de independência** → G09 inviável pelo FRE; participação em reuniões vazia |
| `remuneracao_total_orgao` (item 8.2) | por órgão e exercício: total, salário, benefícios, comitês, bônus, PLR, reuniões, comissões, pós-emprego, cessação, baseada em ações, nº de membros (média) | — | 49 | 49 | 48 | **CTX-REM-DIR-VARIABLE-PCT** (novo) | exercícios Y−3…Y−1 + previsão Y; só Y−1 é usado |
| `remuneracao_maxima_minima_media` (8.15) | maior, menor e média por órgão | — | 48 | 49 | 46 (exerc. 2025) | **CTX-REM-DIR-MAX** (novo) | 0 = órgão não remunerado ou não informado → ausente |
| `remuneracao_variavel`, `remuneracao_acao`, `acao_entregue` | bônus/PLR previstos × efetivos; opções | — | 47 / 34 | 47 / 34 | 46 / 32 | não usado | não há vínculo a metas ESG (G27) nem rubrica de transparência (G26) |
| `distribuicao_capital` (6.3) | nº de acionistas PF/PJ/institucionais; ações em circulação (%) | — | 48 | 49 | 48 | **PX-G10-FREEFLOAT** (novo) | valor como publicado |
| `posicao_acionaria` (6.1) | acionistas ≥ 5% e cadeia de controle (`ID_Acionista_Relacionado`), controlador, acordo | — | 48 | 49 | 48 | não usado | maior acionista/HHI exigiriam agregar grupos de controle e acordos: não determinístico |
| `relacao_familiar` (7.5) | relações familiares declaradas entre administradores | — | 26 | 27 | 27 | não usado | ausência de linha não prova ausência de relação; fora do dicionário |
| `auditor` | auditor, datas de contratação, serviços, honorários | — | 48 | 49 | 48 | não usado | **não traz opinião** → G19 inviável (também não há opinião no DFP estruturado) |
| `transacao_parte_relacionada` (11.2) | uma linha por transação: parte, objeto, montante, saldo, natureza | — | — | — | 34 (já em staging, G17) | não usado | texto livre e montantes por contrato; G17 exige ÷ receita e processo de aprovação (não avaliado a fundo) |

### 3.2 Informe do Código de Governança (`cgvn_cia_aberta_<ano>.zip`)

Duas tabelas: índice (`CNPJ_Companhia`, `Codigo_CVM`, `Versao`, `Data_Inicio/Fim_Exercicio_Social`,
`Data_Entrega`) e práticas (`ID_Item`, `Pratica_Recomendada`, `Pratica_Adotada`, `Capitulo`,
`Principio`, `Explicacao`); 54 práticas. **O lote do ano Y traz o exercício Y−1.** Respostas
publicadas: Sim, Parcialmente, Não, Não se Aplica (e vazio).

| Lote | Exercício | Entidades com informe | Com respostas | Observação |
|---|---|---|---|---|
| 2023 | 2022 | 46 | 46 | só inventário |
| 2024 | 2023 | 47 | 47 | faltam Grupo Salta e União Pet |
| 2025 | 2024 | 47 | 47 | idem |
| 2026 | 2025 | 49 | 48 | uma companhia entregou as 54 respostas em branco (54 linhas ignoradas: vazio ≠ "Não") |

Mapeamento prática → indicador (texto das práticas mapeadas idêntico nos lotes 2024–2026, conferido):

| Item | Prática (resumo) | Uso | Por que não é o indicador |
|---|---|---|---|
| 2.3.1 | diretor-presidente não acumula a presidência do conselho | **PX-G07-CGVN** | resposta autodeclarada; o G07 do FRE continua sendo a referência (conferência) |
| 4.1.1 | comitê de auditoria estatutário com maioria independente e coordenado por independente | **PX-G09-CGVN** | resposta categórica, não proporção de independentes |
| 5.3.2 | política de transações com partes relacionadas aprovada pelo conselho | **PX-G17-CGVN** | existência de política ≠ valor/condições das transações |
| 3.4.1 | remuneração da diretoria por política aprovada, procedimento formal e transparente | **PX-G26-CGVN** | existência de política ≠ rubrica de transparência |
| 5.1.3 | canal de denúncias independente, autônomo e imparcial | **PX-S23-CGVN** | característica do canal ≠ cobertura |
| todos | taxa de "Sim" sobre as práticas aplicáveis | **CTX-CGVN-ADHERENCE** | não é indicador do dicionário |

Outras práticas com correspondência só parcial (não implementadas): 2.2.1 (≥ 1/3 de independentes no
estatuto, perto de G01), 2.4.1 (avaliação do conselho), 4.4.1 (auditoria interna ligada ao conselho),
4.5.1 (política de riscos), 5.1.1/5.1.2 (comitê e código de conduta).

### 3.3 DFP/ITR, FCA

Não usados. Nenhum dos indicadores viabilizados precisa de receita (as intensidades do dicionário
dependem de dados ambientais que o grupo B3 não tem). O FCA só traria auditor e setor, que já estão no
registry. Sem valuation.

## 4. Regras novas (todas `direction: none`, sem nota)

Bases de ano: `fre_reference_year` = ano-ref do FRE (composição na última versão do ano-ref, como G01/G03
na v0.2); `fre_reference_year_minus_1` = ano-ref − 1 (empregados, como S08 na v0.2); `period_end_year` =
ano do fim do exercício declarado no registro (item 8; CGVN). Em todas: várias versões no mesmo ano → a
mais recente, com marca.

| id | tipo | regra | unidade | base de ano | direção no dicionário (só citada) |
|---|---|---|---|---|---|
| S07 | indicador | Feminino ÷ (todas − "Sem resposta") × 100, somando Liderança e Não-liderança; marca se "Sem resposta" > 20% | % do quadro | ano-ref − 1 | "maior pode ser desejável"; matriz: context_only/not_rankable |
| S01 | indicador | soma posição × região; total 0 = ausente; marca se difere do total por gênero | headcount | ano-ref − 1 | neutra |
| PX-S09-NEGROS | proxy de S09 | (Preto + Pardo) ÷ (todas − "Sem resposta") × 100 na Liderança | % | ano-ref − 1 | S09 not_scored |
| PX-S08-DIRETORIA | proxy de S08 | mulheres ÷ (todas − "Sem resposta") na diretoria estatutária | % | ano-ref | S08 da B3 é a Liderança do 10.1 (R-7) |
| PX-G02-NEGROS | proxy de G02 | (Preto + Pardo) ÷ (todas − "Sem resposta") no CA efetivo; conselho completo e ninguém = 0% | % | ano-ref | G02 not_scored |
| G06 | indicador | média ponderada dos anos entre `Data_Inicio_Primeiro_Mandato` e a entrega da versão (365,25 d/ano), CA efetivos sem suplentes e sem códigos 29/39; datas ausentes fora, com marca | anos | ano-ref | faixa/contextual |
| PX-G10-FREEFLOAT | proxy de G10 | `Percentual_Total_Acoes_Circulacao` como publicado | % do total de ações | ano-ref | neutra |
| CTX-REM-DIR-MAX | contexto | maior remuneração individual da diretoria estatutária; 0 = ausente | R$ nominais | exercício | — |
| CTX-REM-DIR-VARIABLE-PCT | contexto | (bônus + PLR + reuniões + comissões + outros variáveis + ações) ÷ total do órgão × 100; campo ausente ou total 0 = ausente | % | exercício | — (G27 exige vínculo ESG) |
| CTX-CGVN-ADHERENCE | contexto | "Sim" ÷ ("Sim" + "Parcialmente" + "Não") × 100 | % | exercício | sem direção ("pratique ou explique") |
| PX-G07/G09/G17/G26/S23-CGVN | proxies | resposta como publicada ao item | resposta | exercício | ver §3.2 |

Critérios do pedido: (i) regra uniforme e determinística — sim para todos; (ii) cobertura ≥ 60% das 49
(≥ 30) — todos com 45 a 49 nos anos encerrados (§5); (iii) definição igual à do dicionário — só S07,
S01 e G06 entram com o id do dicionário; o resto é proxy (`PX-`) ou contexto (`CTX-`).

O agregado "Governança (conselho) — parcial" continua só com G01 e G03. Nenhum indicador novo entra
em nota, pilar ou ranking: a matriz v0.3 os classifica como context_only, not_scored ou not_rankable, e
dar direção a eles é decisão metodológica (Open Question do handoff).

## 5. Cobertura obtida (execução temporária, regras v0.3, 2026-11-17)

Entidades com valor em cada ano (de 49). Ano em curso (ano-ref 2026 nas bases por ano-ref) aparece só como
valor, sem estatística.

| id | 2023 | 2024 | 2025 | 2026 (em curso) |
|---|---|---|---|---|
| S07 | 48 | 49 | 47 | — |
| S01 | 48 | 49 | 47 | — |
| PX-S09-NEGROS | 47 | 49 | 47 | — |
| PX-S08-DIRETORIA (ano-ref) | — | 48 | 49 | 48 |
| PX-G02-NEGROS (ano-ref) | — | 45 | 47 | 47 |
| G06 (ano-ref) | — | 48 | 49 | 48 |
| PX-G10-FREEFLOAT (ano-ref) | — | 48 | 49 | 48 |
| CTX-REM-DIR-MAX | 48 | 49 | 46 | — |
| CTX-REM-DIR-VARIABLE-PCT | 48 | 49 | 48 | — |
| CTX-CGVN-ADHERENCE e 5 proxies CGVN | 47 | 47 | 48 | — |

## 6. Armadilhas

1. **Versões do FRE:** dezenas de versões por ano-ref (Smart Fit: 18 no ano-ref 2025). Mantida a regra da
   v0.2: última versão do ano-ref. O ano-ref 2026 ainda recebe versões até maio de 2027.
2. **Ano dos empregados:** o arquivo não informa a data-base; mantida a convenção da v0.2 (ano-ref − 1).
3. **Item 8:** cada ano-ref traz três exercícios realizados e a previsão do corrente (`Data_Fim_Exercicio_Social`
   = ano-ref). Só o exercício ano-ref − 1 é importado. Número de membros fracionário (média de 12 meses);
   a média é calculada por cada companhia com critérios próprios (ex.: a Smart Fit divide pelos membros
   remunerados, conforme Ofício SEP, nota no campo `Observacao`); valores nominais; zeros por órgão não
   remunerado; companhias amparadas por decisão judicial podem omitir o 8.15.
4. **"Sem resposta" alto:** a Smart Fit tem 38% (2023) e 57% (2024) do quadro sem resposta de gênero — a
   linha fica marcada; "Sem resposta" nunca vira "não".
5. **Total zero:** formulário com todas as contagens zeradas vira ausente, não 0% nem 0 empregados.
6. **Campos vazios no leiaute novo:** participação em reuniões e mandatos consecutivos estão vazios em
   todas as linhas de 2024–2026 apesar de constarem do META.
7. **Campo sem descrição:** `Data_Inicio_Primeiro_Mandato` não tem descrição no META; uma linha sem data no
   ano-ref 2026, nenhuma em 2024–2025; nenhuma data posterior à posse.
8. **Comitês:** "Outros Comitês" é texto livre; não há marca de independência por membro.
9. **CGVN:** "Não" acompanhado de explicação é conformidade; "Não se Aplica" sai do denominador; informe
   com respostas em branco é ausente. PX-G07-CGVN é "Sim" para todas as 47–48 companhias: não discrimina.
10. **Divergência entre seções:** totais de empregados por local e por posição coincidem em 2024–2026
    (conferido em todas as entidades); a regra de S01 marca qualquer divergência futura.
11. **Identificação:** entidades por CNPJ do registry; a Smart Fit ganhou CNPJ e código CVM em
    `registry/entities/entities.yaml`, lidos do índice do FRE (linha do documento 148150 já usado).
12. **Matriz das academias:** após a ingestão, as contagens de G06 da Smart Fit aparecem como linhas de
    insumo na matriz longa das academias (como já acontece com as contagens de G01/G03); não entram em
    nota.

## 7. Como os dados entram

`uv run python -m seib.pipeline.b3_open_data` lê só `data/raw` (confere o SHA-256) e grava, por entidade,
`observations.b3v3.jsonl` e `documents.b3v3.jsonl` (49 pastas). Observações: G06 (contagens por data), 
`CTX-REM-FRE-ITEM` e `CTX-REM-FRE-MEMBERS` (campos do item 8 da diretoria estatutária) e
`CTX-CGVN-PRACTICE` (resposta por item); todas `reported`, `structured_import`, com arquivo, documento,
linha e campo. Nada de nome, CPF ou texto de explicação. S07, S01, S08 (diretoria), S09, G02 e G10 já
estavam em Silver (importador do Ciclo 1) e são só reaproveitados pelas regras.
