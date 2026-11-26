# Ciclo 4, Frente 2 — Harmonização de indicadores sociais (PRELIMINAR)

Autor: esg-specialist, 2026-11-18, delegação do architect. Somente leitura de `config/` e `src/`:
nenhum pilot, matriz, harmonização ou motor foi alterado. Base: motor 0.8.1, saídas em
`exports/ciclo2/indicator_matrix_long.csv`; conjunto de referência smartfit, basic-fit,
planet-fitness, the-gym-group, sats, viva-leisure (SF, BF, PF, TGG, SATS, Viva).

Entregáveis:

- este documento;
- `docs/phase-4/02_proposta_derivacoes_social.yaml`: regras de derivação PROPOSTAS, no formato de
  `config/derivations_esg_v1.yaml` (não lidas por nenhum código);
- staging do Ciclo 4 (`.c14`), **não ingerido**:
  `data/staging/the-gym-group/{observations,documents,coverage_notes}.c14.jsonl`,
  `data/staging/planet-fitness/coverage_notes.c14.jsonl`,
  `data/staging/smartfit/coverage_notes.c14.jsonl`.

Classificação usada (regra vigente: 4+ pares para ranking, 3 = descritivo):
**pleno (4+)**, **indicativo (3)** ou **só dado (≤2 ou definição heterogênea)**.

## Resumo

| Indicador | Definição homogênea proposta | Comparáveis 2025 | Comparáveis 2024 | Classificação |
|---|---|---|---|---|
| S02 turnover | saídas ÷ quadro em 31/12 × 100 | **4** (SF, BF, SATS, TGG derivado) | 3 (SF, BF, SATS) | **2025 pleno, com marca** em TGG; 2024 indicativo |
| S07 % mulheres | mulheres ÷ headcount × 100, grupo | **6** | 6 (SF só Brasil) | **dado pronto para pleno**; pontuar depende de uma decisão de método (paridade) |
| S06 gap salarial | bruto, média, remuneração por hora/FTE, entidade inteira | 2 (BF, TGG) | 2 (BF, TGG); 3 com Viva se a regra de período mudar | só dado (2025); indicativo condicional (2024) |
| S10 horas de treinamento | horas totais ÷ empregados, todo tipo de treinamento | 0 homogêneos | 0 | só dado |
| S12 avaliação de desempenho | % de todos os empregados avaliados | 2 (BF, TGG) | 0 | só dado |
| S17 frequência de acidentes | casos registráveis × 1.000.000 ÷ horas | 4 números, definições diferentes | 2 | só dado |

Resultado frente ao objetivo da frente (dois indicadores com 4+ e definição homogênea): **um
indicador fica limpo (S02 2025, com o 4º par derivado)**. Um segundo (S07) tem dado homogêneo
para as seis, mas hoje é "contexto, sem meta universal", e pontuá-lo é decisão de método, não de
dado. S06, S10, S12 e S17 não chegam lá sem forçar uma homogeneidade que não existe.

---

## 1. S07 — Participação feminina no quadro total

### 1.1 Valores (headcount de mulheres ÷ headcount total)

| Empresa | 2025 | 2024 | Fonte (doc / página / version_id) | Perímetro e ressalvas |
|---|---|---|---|---|
| SF (Brasil) | 43,55 % | 42,98 % | FRE 2026 p.299 (4.639 ÷ 10.652), v. `67674f29`; 2024 RS p.55/68, v. `d4985685` | Brasil; FRE e RS divergem no quadro Brasil (10.652 × 11.754) |
| SF (10 países) | **41,36 %** (proposta) | n/d | RS 2025 p.46: 9.381 ÷ 22.681 (v. `b23b5293`, `45c1fccd`); regra `DRV-S07-SMARTFIT-2025-10P` | grupo sem Marrocos; sexo registrado |
| BF | 48,40 % | 48,76 % | AR 2025 p.55 (4.565 F, 4.860 M, 7 neutros), v. `8a2d6059`; 2024 v. `71585f1c` | grupo; sem Clever Fit, 48,6 % |
| PF | 42,94 % | 42,13 % | ESG Report 2025 p.43, v. `b56cb9c4`; 2024 p.38, v. `f2ebf0d6` | operações próprias (escritório + clubes próprios); franqueados fora |
| TGG | 33,05 % | 31,44 % | AR 2025 p.36 (662 ÷ 2.003), v. `ae0f7293`; 2024 v. `e76c2c3b` | grupo (Reino Unido); 316 personal trainers autônomos fora (GRI 2-8) |
| SATS | 70,36 % | 70,22 % | AR 2025 p.61 (7.241 ÷ 10.291), v. `5d98440f`; 2024 v. `06285bb5` | grupo; a matriz anota "contagem por papéis" (ver riscos) |
| Viva | 70 % | 70 % | Corporate Governance Statement 30/06/2025 p.5, v. `4465508a` / `f17445ce` | grupo; exercício termina em junho (marca "exercício defasado", 6 meses). WGEA 2025-26 mostra 1.578 ÷ 2.248 = 70,2 % |

Com a definição "mulheres ÷ headcount", o dado é homogêneo para as seis. As diferenças de
perímetro (PF só operações próprias, TGG sem autônomos) mudam o valor em poucos pontos, muito
menos que a distância entre os grupos de empresas (31–48 % contra 70 %).

### 1.2 Versão pontuável: distância à paridade

| Empresa | \|x − 50\| 2025 | Faixa 40–60 % (2025) |
|---|---|---|
| BF | 1,60 | dentro |
| SF Brasil / SF 10 países | 6,45 / 8,64 | dentro |
| PF | 7,06 | dentro |
| TGG | 16,95 | fora |
| Viva | 20,00 | fora |
| SATS | 20,36 | fora |

**A favor**

- Cobre as seis empresas nos dois anos com uma definição simples e auditável. É o único
  indicador social quantitativo com cobertura completa.
- Uma medida simétrica trata um quadro 70 % feminino e um 30 % feminino como igualmente
  desequilibrados, sem supor que "mais mulheres é sempre melhor". Isso evita o viés da
  polaridade `higher_is_better` com teto 50, que daria a SATS e à Viva a nota máxima.
- Divulgação ancorada em frameworks. **GRI 405-1(b)** pede a porcentagem de empregados por
  categoria e por gênero. **ESRS S1-6** pede o headcount por gênero, e **S1-9** a distribuição de
  gênero na alta gestão (Regulamento Delegado (UE) 2023/2772, Anexo I, ESRS S1;
  https://eur-lex.europa.eu/eli/reg_del/2023/2772/oj). *Os números de parágrafo foram citados
  de memória e não reconferidos nesta sessão. O GRI 405 (2016) é de download gratuito mediante
  cadastro em https://www.globalreporting.org/standards/.*

**Contra**

- **Nenhum framework dá direção de desempenho para a composição do quadro total.** O GRI 405-1 e
  o ESRS S1-6 só pedem divulgação. As metas numéricas conhecidas de equilíbrio de gênero (por
  exemplo, 40 % do sexo sub-representado em conselhos na Diretiva (UE) 2022/2381) valem para
  órgãos de administração, não para o quadro total. Adotar 50 % como referência é uma meta
  universal que o próprio dicionário rejeita: S07 está como "Elegível como representação,
  **sem meta universal arbitrária**" (`seib_data_dictionary_v1.0.yaml`, S07).
- O quadro de uma academia reflete a segregação ocupacional do mercado de trabalho local.
  Instrutores de aulas coletivas nos países nórdicos e na Austrália são majoritariamente
  mulheres, e a operação de academias no Reino Unido é majoritariamente masculina. A nota
  premiaria ou puniria a geografia, não a gestão. O dicionário manda controlar por "mercado de
  trabalho local, função" (denominators_and_controls), e não há referência setorial por país na
  base.
- A materialidade é fraca nas duas dimensões. As métricas de equidade com nexo de impacto são a
  representação em liderança (S08) e o gap salarial (S06), não a composição bruta. Não há
  evidência de transmissão financeira da composição total.
- **Dupla contagem:** S07, S08 e G03 medem composição de gênero. Pôr S07 como unidade a mais
  daria três unidades de gênero (duas no S e uma no G).

**Faixa 40–60 (binária) contra distância contínua.** A faixa é menos arbitrária no ponto
exato, mas divide as seis em 3 × 3 e perde a ordem. A distância contínua ordena, mas dá peso a
diferenças pequenas, como SF 10 países 8,64 contra PF 7,06.

**Perímetro da Smart Fit.** Recomendo o de 10 países (41,36 %, RS 2025 p.46), porque os pares
reportam no grupo e o valor do Brasil cobre só 47 % do quadro (10.652 de 22.681). O valor do
FRE para o Brasil (43,55 %) entra como sensibilidade. **A posição SF × PF não é robusta**: a SF
fica à frente da PF com o Brasil e atrás com 10 países. As demais posições não mudam.

**Recomendação.** Os dados estão prontos para pontuação plena com 6 empresas. Pontuar exige
decisão do architect e do usuário, porque contraria o texto do dicionário. Se o S07 for
pontuado, a forma menos ruim é:

- **substituir o S08** na unidade `gender_representation` (S08 segue descritivo forçado, V-2),
  com a transformação `abs_dev:50` (menor é melhor), em vez de abrir uma unidade nova;
- dar-lhe rótulo próprio ("equilíbrio de gênero no quadro, referência de paridade, sem controle
  por mercado local").

A transformação é do motor, não uma derivação; por isso não está no YAML de proposta.
Alternativa considerada e não recomendada: manter `higher_is_better` com teto 50 (premia a
geografia nórdica e australiana).

---

## 2. S02 — Rotatividade (turnover)

Definição uniforme vigente (decisão 6 do Ciclo 2.1): **saídas no ano ÷ headcount em 31/12 × 100**.
O dicionário prefere o headcount médio; a plataforma usa o quadro final para todas.

| Empresa | 2025 | 2024 | Fonte / version_id | Situação |
|---|---|---|---|---|
| SF | 41,02 % | 42,42 % | Silver `8075a1df` / `b3a82391` (RS, Brasil) | use |
| BF | 47,44 % | 55,97 % | `a8612b76` / `774404d7` (sem Clever Fit) | use |
| SATS | 23,32 % | 19,75 % | `b44867de` / `899ef233`; o AR 2025 p.62 publica 23,33 % | use (2024 com QUEBRA DE SÉRIE) |
| **TGG** | **40,04 %** (proposta) | n/d | `DRV-S02-TGG-2025-ROLLFWD`: (1.851 + 954 − 2.003) ÷ 2.003 | **novo, derivado** |
| PF | n/d | n/d | ESG Report 2025 pp.40-52 e 10-K FY2025 lidos | não divulgado (nota `.c14`) |
| Viva | n/d | n/d | WGEA 2025-26 só traz pedidos de demissão (S03 = 28,24 %, LIMITE INFERIOR) | não divulgado |

**Como saiu o valor da TGG.** O GRI Content Index 2025 (p.8, GRI 401-1) publica 954 contratações
em 2025, mas não as saídas. O quadro em 31/12/2024 (582 + 1.269 = 1.851, AR 2024 p.43) e em
31/12/2025 (662 + 1.341 = 2.003, AR 2025 p.36) vem do mesmo tipo de declaração do AR. A
identidade de estoque dá **802 saídas implícitas**. Sensibilidade: 41,6 % com o quadro médio e
41,7 % com a média mensal da nota 7 do AR.

**Riscos (ditos com franqueza):**

1. As saídas não são reportadas. A identidade supõe que não houve entrada ou saída de pessoal
   por aquisição ou transferência. Não encontrei aquisição de pessoal em 2025, mas isso é
   **hipótese**: o AR menciona "30 acquired gyms" no histórico do portfólio, sem data nem
   transferência de pessoal no exercício.
2. As contratações incluem temporários (49 em 31/12/2025). Se temporários contratados e
   desligados no mesmo ano não estiverem nos 954, as saídas ficam subestimadas.
3. **A posição TGG × SF não é robusta** (40,0 × 41,0 %; a SF é só Brasil). A posição frente à
   SATS (23 %) e à BF (47 %) é robusta.
4. Contagem 2024 indisponível: o GRI Content Index 2024 não foi coletado (nota
   `under_investigation`).

**Classificação:** 2025 **pleno (4)**, com marca "SAÍDAS IMPLÍCITAS" na linha da TGG. 2024
**indicativo (3)**. Proposta: o architect aprova a regra, roda `calc`, e a linha da TGG 2025
passa a `use` na harmonização v0.9 com a marca.

---

## 3. S06 — Diferença salarial de gênero

### 3.1 Recortes disponíveis

| Empresa | Média, remuneração total, por hora/FTE | Mediana | Salário-base | Período | Fonte |
|---|---|---|---|---|---|
| BF | **2,9 %** (2025), 3,1 % (2024) | — | — | ano civil | AR 2025 p.61: "weighted average pay gap per country", ESRS S1-16 §97(a); exclui Clever Fit |
| TGG | **9,4 %** (snapshots 05/04/2024 e 05/04/2025) | 0,0 % | — | snapshot de 5 de abril | gov.uk Gender Pay Gap Service, CSVs `47a922cb`/`a0e7beac` |
| Viva | **0,7 %** (WGEA 2024-25) | −13,6 % | média −0,6 %, mediana −14,7 % | 01/04/2024 a 31/03/2025 | WGEA Employer Data Explorer (`e9d78e13`); a média está em Silver, as demais em staging `.c8x` |
| SF | 4,3 % e 7,2 % (2 estabelecimentos); WAVG 5,96 % | razões 99,9 % e "0,0 %" | — | jan–dez 2025 | Relatórios de Transparência Salarial (`c13f0637`, `a10923cd`) |
| SATS | razões M/H por subgrupo (contrato fixo 92 %, por hora 107 %; por função) | — | — | 2025 | AR 2025 p.61-62 |
| PF | declaração: sem "statistically significant pay gaps" | — | — | 2025 | ESG Report 2025 p.19 |

**Recorte homogêneo possível:** gap bruto pela **média**, remuneração **total** normalizada por
hora ou FTE, **entidade inteira**. Atendem: BF (ESRS S1-16, média horária bruta), TGG (média
horária, regulamento do Reino Unido) e Viva (média da remuneração total anualizada em FTE,
WGEA). A mediana tem só três valores (TGG 0,0; Viva −13,6; SF com uma razão inválida de
"0,0 %") e o salário-base só um. **Nenhum recorte chega a 4.**

### 3.2 Casos difíceis

- **Viva.** Pela regra H6.3 (ano do `period_end`), o período WGEA que termina em 31/03/2025 cai
  em 2025, com 9 meses de defasagem, e é excluído (`fiscal_offset_exclude_months: 6`). Atribuído
  ao 31/12 mais próximo, cairia em 2024 com 3 meses de defasagem (marca, não exclusão). Com essa
  regra, **S06 2024 teria 3 pares (BF 3,1; TGG 9,4; Viva 0,7) = indicativo**. É mudança de regra
  de período, decisão do architect (Open Question). O WGEA 2025-26 só sai no início de 2027.
- **Inconsistência a registrar:** os snapshots da TGG de 5 de abril são atribuídos ao ano do
  snapshot (instantâneo). Pela H6.3b, uma fotografia até 6 meses depois do fim do exercício iria
  para o exercício anterior. Como os dois últimos snapshots têm o mesmo valor (9,4), isso não
  muda 2024 nem 2025 hoje, mas a regra precisa ser uma só para TGG e Viva.
- **SATS: conversão não defensável.** A SATS publica razões média-mulheres ÷ média-homens dentro
  de cada subgrupo (contrato fixo ou por hora, função, país), sem níveis salariais. O gap do
  grupo depende da composição (mais mulheres em contratos por hora, de remuneração menor), e
  ponderar as razões por headcount produz um gap "ajustado por tipo de contrato", outra base
  (H6.2: bruto e ajustado não se comparam). Fica fora.
- **Smart Fit: verificado no site oficial (2026-11-18).** O rodapé de https://www.smartfit.com.br
  ("Para empresas") traz dois links, "Transparência salarial e critérios remuneratórios Smart
  Fit" (`/contratos/transparenciasalarial2`) e "... Smart BIOMURUM"
  (`/contratos/transparenciasalarial1`). Os PDFs servidos têm **sha256 idêntico** aos dois
  documentos já registrados (`c13f0637...`, `a10923cd...`). A página `/contratos` não tem outros.
  **Não há relatórios de outros estabelecimentos publicados no site**, então nada foi baixado. A
  Lei 14.611/2023 obriga a publicação por estabelecimento com 100 ou mais empregados. Se outros
  CNPJs da SF passam do limite e não publicam, isso é uma **lacuna de conformidade a investigar,
  não um dado**. O portal do MTE com login não foi acessado (nota `potential` em
  `smartfit/coverage_notes.c14.jsonl`). Além disso, o relatório brasileiro usa remuneração
  **mensal** média, sem normalizar por hora, e agrega razões de estabelecimentos sem níveis
  salariais. Mesmo com todos os CNPJs, seria uma aproximação.
- **PF:** só declaração qualitativa, que não é valor (regra 7: ausência de divulgação ≠ zero).

**Classificação:** 2025 **só dado** (BF, TGG). 2024 **indicativo (3)** só se o architect adotar a
regra do 31/12 mais próximo para períodos não civis.

---

## 4. S10 — Horas de treinamento por empregado

| Empresa | Valor | O que mede |
|---|---|---|
| SF | 305,25 h (2025); 131,03 h (2024) | Universidade Corporativa, Brasil (RS 2025 p.52) |
| BF | 8,5 h (2025) | só treinamento obrigatório (AR 2025 p.60) |
| TGG | 2,5 a 51 h por 9 categorias | liderança + compliance digital; exclui desenvolvimento, aprendizagem e qualificações (GRI 404-1 pp.14-15) |
| SATS | 1,9 h (2024 e 2025) | horas registradas de treinamento formal (AR 2025 p.62) |
| PF, Viva | não divulgado | — |

A amplitude (1,9 a 305 h, fator de 160) é sobretudo de definição: o que entra como "hora de
treinamento" (e-learning, integração, obrigatório, desenvolvimento). A TGG não publica headcount
pelas 9 categorias, então não há média ponderada (as categorias da nota contábil, operacional e
administrativa, não casam; nota `indirect` em `.c14`). O dicionário já adverte que "maior não é
necessariamente melhor". **Só dado.** Não recomendo pontuar nem com rubrica de cobertura.

## 5. S12 — Cobertura de avaliação de desempenho

| Empresa | 2025 | População |
|---|---|---|
| BF | 85 % | todos os empregados (AR 2025 p.60) |
| TGG | 95 % / 93 % | operação de academias / funções de suporte (GRI 404-3 p.15). Qualquer ponderação fica em [93, 95]; com a média mensal da nota 7, 94,7 % (regra desabilitada `DRV-S12-TGG-2025-WAVG`) |
| SF | 100 % | só liderança (coordenadores e supervisores); 2024 por categoria, sem a operacional |
| SATS | ~65 % | só gestores; a empresa diz não ter dado completo (AR 2025 p.60) |
| PF, Viva | não divulgado | — |

Só BF e TGG medem toda a força de trabalho. Além disso, S12 é indicador de **processo**
(existência do ciclo), não de resultado. **Só dado.**

## 6. S17 — Frequência de acidentes

| Empresa | Publicado | Por 1.000.000 h | Definição |
|---|---|---|---|
| PF | TRIR 1,99 por 200.000 h | 9,95 (×5, já em Silver `2dbf8ba5`) | OSHA recordable, operações próprias |
| BF | 48,47 por 1.000.000 h | 48,47 | "qualquer caso relacionado ao trabalho, independentemente da gravidade" (AR 2025 p.62), sem Clever Fit |
| SF | 1,83 por 1.000.000 h (143 ÷ 78,2 mi h) | 1,83 | acidentes de comunicação obrigatória, 10 países. **Inconsistência interna** na mesma página (RS 2025 p.57): o texto fala em "mais de 127 milhões de horas" e TRIR 0,15 por 100 empregados em tempo integral (= 0,75 por milhão de horas). Três números incompatíveis |
| TGG | 0 por 1.000 empregados | 0 (numerador zero) | GRI 403-9: 0 lesões registráveis; "We do not track the number of hours worked" (pp.12-13); o SASB liga a taxa ao RIDDOR (lesões notificáveis por lei) |
| SATS, Viva | não divulgado | — | — |

A conversão de escala da PF é defensável (H6.2). A da TGG é aritmeticamente trivial (0 em
qualquer base), mas não resolve a definição. Zero registrável em ~2.000 empregados de academia,
ao lado de 48 por milhão de horas na BF, indica regras de registro muito diferentes. Ranquear
premiaria o subregistro. Somado à inconsistência interna da SF, **só dado**. Se a SF corrigir o
relatório, PF + BF + SF poderiam formar um descritivo com marca de definição, não um ranking.

---

## 7. Riscos transversais de comparabilidade

1. **Natureza:** os insumos novos são `ai_extracted` (leitura por `pdftotext`), sem verificação
   humana contra o PDF. Os derivados propostos herdam isso.
2. **Perímetro:** SF Brasil × grupo (S02, S07); PF só operações próprias; BF sem Clever Fit;
   TGG sem autônomos. Nenhum desses recortes inverte posições, exceto SF × PF em S07 e TGG × SF em
   S02, já marcadas como não robustas.
3. **SATS "contagem por papéis":** a nota metodológica da SATS sobre contar posições, e não
   pessoas, está na tabela de igualdade salarial (AR 2025 p.62). Não confirmei se o headcount de
   10.291 (p.61) também conta posições. Se contar, o S07 da SATS mede composição de posições.
4. **Gênero além do binário:** BF (7 neutros), TGG (13 "outro", 50 não informado no GRI) e SATS
   (5) entram no denominador do S07, conforme a fórmula do dicionário.
5. **Dupla contagem** (S07 × S08 × G03), tratada em §1.2.

## 8. Decisões pendentes (para o architect)

1. Aprovar `DRV-S02-TGG-2025-ROLLFWD` (saídas implícitas). Isso leva S02 2025 a 4 pares.
2. Decidir se o S07 vira pontuável (distância à paridade), substituindo o S08 na unidade
   `gender_representation`. Depende de mudar o texto do dicionário ("sem meta universal"), o que
   pede o usuário.
3. Escolher o perímetro da SF no S07 (proposta: 10 países, `DRV-S07-SMARTFIT-2025-10P`).
4. Regra de período para exercícios não civis (WGEA da Viva) e coerência com os snapshots da TGG
   (H6.3 × H6.3b).
5. Registrar o site institucional `smartfit.com.br` no Source Registry (domínio do `research`). A
   nota `.c14` usa o `source_id` dos relatórios (`mte-pdet-painel-transparencia-salarial`),
   porque `smartfit-site`, usado em notas antigas, não está no registry e é rejeitado pelo
   validador.
