# Metodologia de scoring do Ciclo 3 — v0.3 (PRELIMINAR)

- **Estado:** especificação do `esg-specialist`, 2026-11-17, delegação do `architect` (Ciclo 3).
  Aplica as opções **recomendadas** do rascunho
  [`07_PROMPT_PROXIMO_CICLO.md`](../phase-2.1/07_PROMPT_PROXIMO_CICLO.md), autorizadas pelo
  usuário ("fazer essa nota de ESG, ranking, médias etc custe o que custar"). Substitui, para o
  Ciclo 3, a [`SCORING_METHOD_V0.2.md`](SCORING_METHOD_V0.2.md), que fica preservada. Todo
  resultado é **preliminar até a auditoria independente**.
- **Arquivos novos que acompanham este documento:**
  [`config/scoring/rubrics_v0.2.yaml`](../../config/scoring/rubrics_v0.2.yaml) (rubricas, para os
  coletores), [`config/scoring/scoring_set_v0.3.yaml`](../../config/scoring/scoring_set_v0.3.yaml)
  (conjunto pontuável), [`config/scoring/proxy_substitution_v0.1.yaml`](../../config/scoring/proxy_substitution_v0.1.yaml)
  (proxies admitidos na nota). Especificação do motor:
  [`docs/phase-3/01_ESPECIFICACAO_MOTOR_V08.md`](../phase-3/01_ESPECIFICACAO_MOTOR_V08.md).
- **Não altera** `src/`, `tests/`, Silver, `exports/` nem arquivos existentes de `config/scoring/`.
- **Escopo exclusivamente ESG.**

## 0. O que muda e o que não muda

| Regra | v0.2 / motor 0.7 | v0.3 (mandato do usuário) |
|---|---|---|
| Tema sem indicador comparável no grupo-ano | peso continua na base; derruba a cobertura de todos | **não avaliado**; peso redistribuído entre os temas avaliados (2.1a) |
| Indicador com 3 pares | descritivo, sem nota | **ranking com nota indicativa** (2.3a) |
| Limiar do pilar | 50% ou nada | **plena** ≥ 50%; **indicativa** 25–50% (2.2a) |
| Proxy | fora da nota | substitui o original **só** para quem não tem o dado direto, peso × 0,5 (2.4a) |
| Nota do pilar | média das unidades com nota, sujeita ao limiar | idem, com cobertura individual e piso mínimo; sem penalização nem imputação na nota oficial (2.5a) |
| Gestão e política | fora da nota | 7 rubricas na nota, com piso legal e teto de peso (2.6) |
| ESG | sem consolidação se faltar pilar | consolida com ≥ 2 pilares incluindo G, pesos renormalizados e marca |

**Não muda:** nada inventado; ausência nunca vira zero na nota oficial; toda nota reconstituível
até documento/página/trecho ou até fórmula e insumos; toda marca (direto, calculado, proxy,
estimativa, limite, provisório, rubrica) visível; pares exploratórios fora do ranking e das
estatísticas do grupo; B3 em grupo separado; resultado preliminar.

## 1. Universo e unidade de análise

- Grupo `fitness_core`, conjunto de referência: Smart Fit (SF), Basic-Fit (BF), Planet Fitness
  (PF), The Gym Group (TGG), SATS, Viva Leisure (Viva). Exercícios 2025 e 2024 (2021–2023 seguem
  calculados, sem garantia de cobertura).
- Exploratórias (Life Time, Xponential, Leejam, Fast Fitness Japan e demais `positioned_only`):
  posição por interpolação por indicador, como hoje; **fora** de pilar, ESG, ranking e médias
  (opção 2.9).
- Unidade: indicador × empresa × exercício; agregação por `overlap_group`.

## 2. Conjunto pontuável v0.3 (item a)

Fonte: [`scoring_set_v0.3.yaml`](../../config/scoring/scoring_set_v0.3.yaml). Tipos: **Q** =
quantitativo por percentil de posto médio; **R** = rubrica por nível (mapa fixo
0 / 33,3 / 66,7 / 100); **M** = mapa fixo do pilot. Contagens: base v0.7
(`exports/ciclo2/indicator_scores.csv`, conjunto de referência; rubricas:
`indicator_matrix_long.csv`). "Evid." = trecho avaliável já na base, **sem nível atribuído**.

### 2.1 Pilar Ambiental — 8 unidades em 4 temas

| ID | Tipo | Direção | Tema | overlap_group | 2025 | 2024 |
|---|---|---|---|---|---|---|
| E02 | Q | menor | Energia e eficiência | energy_intensity | 5 (SF limite inf.) → **pleno** | 5 → pleno |
| E05 | Q | maior | Energia e eficiência | renewable_energy | 5 (SF limite sup.; TGG estimativa) → **pleno** | 3 (BF, PF, SATS) → **indicativo** |
| E16 | Q | menor | Clima e emissões | ghg_intensity | 4 (SF e BF limite sup.) → **pleno**; PF por proxy | 2 → só dado |
| E19 | R | maior | Clima e emissões | climate_target | evid. 3 + SF a coletar | evid. 2 + TGG a coletar |
| E22 | Q | menor | Água | water_intensity | 0 → só dado | 0 |
| E30 | Q | menor | Resíduos e circularidade | waste_intensity | 1 (TGG) | 1 |
| E31 | Q | maior | Resíduos e circularidade | waste_destination | 1 (TGG) | 1 |
| E34 | Q | maior | Resíduos e circularidade | equipment_circularity | 1 (PF) | 1 |

Temas avaliáveis: **Energia** e **Clima** (2 de 4). Água e Resíduos ficam **não avaliados** —
não por falta de rubrica, mas porque os pares não divulgam (BF e SATS declaram não material).
Viva não tem nenhum dado ambiental.

### 2.2 Pilar Social — 8 unidades em 4 temas

| ID | Tipo | Direção | Tema | overlap_group | 2025 | 2024 |
|---|---|---|---|---|---|---|
| S02 | Q | menor | Trabalhadores | workforce_turnover | 3 (SF, BF, SATS) → **indicativo** | 3 → **indicativo** (SATS com quebra de série) |
| S06 | Q (abs) | menor | Trabalhadores | — | 2 (BF, TGG) → só dado | 2 |
| S08 | Q (teto 50) | maior | Trabalhadores | gender_representation | 5 → **descritivo forçado (V-2 mantido)** | 5, descritivo |
| S17 | Q | menor | Saúde, segurança e direitos | safety_frequency | 1 (PF) → só dado | 1 |
| S18 | Q | menor | Saúde, segurança e direitos | — | 0 | 0 |
| S23 | R | maior | Saúde, segurança e direitos | whistleblowing | evid. 3 (SF completa; TGG, Viva parciais) + BF, PF, SATS a coletar | evid. 3 parciais |
| S30 | Q | maior | Clientes e impacto social | customer_experience | 0 → só dado | 0 |
| S38 | R | maior | Consumidores, fornecedores e comunidades | supplier_assessment_social | evid. 0; SATS, TGG, Viva a coletar em declarações legais | 0 |

**O pilar S, com exatidão:**

- **Com 3 pares (indicativo):** só **S02** (SF, BF, SATS), em 2025 e 2024.
- **Com ≥ 4 pares:** nenhum quantitativo. S08 tem 5, mas continua **descritivo** pela decisão V-2
  (definições de liderança não homogêneas); ranqueá-lo é o cenário C17.
- **Por rubrica:** **S23** (canal de denúncias) e **S38** (fornecedores).
- **Por proxy:** **nenhum**. Todos os proxies sociais caem na regra R2 (o original não tem ranking
  direto: S06 com 2 pares, S17 com 1) ou são de outro conceito (ver §6.3).
- **Temas não avaliados:** Clientes e impacto social (S30 sem nenhum par comparável); Saúde e
  segurança só é avaliado pelo S23.

**Quem consegue nota S (2025), com números** (piso: 2 unidades e cobertura ≥ 25%):

| Empresa | Hoje (rubricas a coletar) | Depois da coleta, se a evidência estiver onde a base indica | Por quê |
|---|---|---|---|
| SF | sem nota (1 unidade: S02) | indicativa (S02 + S23; cobertura 75%) | S02 é indicativo e pesa 67% da nota da empresa |
| BF | sem nota (1 unidade) | indicativa (S02 + S23; 75%) | idem; depende do atributo do canal da BF |
| SATS | sem nota (1 unidade) | indicativa (S02 + S23 + S38; 100%) | S02 e S38 indicativos (75% do peso) |
| TGG | sem nota (0) | indicativa **só se o S38 tiver ≥ 3 empresas com nível** (S23 + S38; 50%) | sem S02; nota 100% de gestão |
| Viva | sem nota (0) | indicativa **só se o S38 tiver ≥ 3 empresas com nível** (S23 + S38; 50%) | idem |
| PF | sem nota (0) | **sem nota** (só S23; 25%, 1 unidade) | S02, S08, S06 e S30 não comparáveis ou não divulgados; S38 não divulgado no relatório ESG |

Ninguém chega a S **pleno** em 2025 com os dados atuais. O que destrava: um **4º par no S02**
(candidato: Viva, derivável do WGEA com defasagem ≤ 6 meses, a verificar; TGG e PF estão como
"não divulgado") torna o S02 pleno e leva SF, BF e SATS a S pleno (cobertura 75%, sem parcela
indicativa). Para a PF não há caminho com evidência conhecida: ela só terá nota S nos cenários
de penalização ou imputação (C05, C06), que não são oficiais.

### 2.3 Pilar de Governança — 9 unidades em 4 temas

| ID | Tipo | Direção | Tema | overlap_group | 2025 | 2024 |
|---|---|---|---|---|---|---|
| G01 | Q | maior | Conselho de administração | — | 6 (SATS provisório) → pleno | 6 → pleno |
| G03 | Q (teto 50) | maior | Conselho de administração | board_gender | 6 → pleno | 6 → pleno |
| G05 | Q | maior | Conselho de administração | — | 4 → pleno | 3 (BF, TGG, Viva) → **indicativo** |
| G07 | M | — | Conselho de administração | — | 6, todos iguais → **retirado** | 5, retirado |
| G09 | Q | maior | Conselho de administração | — | 6 (SF limite inf.) → pleno | 6 → pleno |
| G13 | R | maior | Compliance e integridade | ethics_training | evid. 3 + TGG a coletar | evid. 2 |
| G24 | R | maior | Transparência e remuneração | esg_targets | evid. 3 + SF, PF a coletar | evid. 3 parciais |
| G27 | R | maior | Transparência e remuneração | esg_incentives | evid. 5 (Viva não verificável) | evid. 5 |
| G39 | R | maior | Cibersegurança, franquias e estratégia | board_esg_oversight | evid. 6 | evid. 3 + 2 a coletar |

Hoje G tem **um** tema avaliado (Conselho); com G27 e G39 passa a ter três; com G13, quatro.

### 2.4 Por que só isso

Foram examinados e ficaram fora (motivos em `scoring_set_v0.3.yaml` e `rubrics_v0.2.yaml`):
G38 (piso legal para 3 das 6), G31 (controles básicos são lei; checklist sem evidência), E37
(evidência para 2–3; ganharia um tema inteiro do E com materialidade baixa), S07 (contexto, não
proxy de S08), S03, S16. Nenhum indicador de contexto, escala, divulgação ou evento entrou.

## 3. Rubricas (item b)

Lista final (detalhe normativo, evidência por nível e piso por jurisdição no
[YAML](../../config/scoring/rubrics_v0.2.yaml)):

| ID | Tema | Nível 0 | Nível 1 | Nível 2 | Nível 3 |
|---|---|---|---|---|---|
| E19 | Clima | sem meta, "em desenvolvimento", meta incompleta | meta própria quantificada (ano-base, prazo, escopos 1+2) | + compromisso SBTi | meta validada SBTi |
| S23 | Saúde, seg. e direitos | canal só no piso legal (interno; empregados/fornecedores) | terceiro independente **ou** aberto a clientes/alunos | ambos | + estatística de desfecho |
| S38 | Consum., fornec. e comunid. | declara não aplicar, ou só política/declaração legal | triagem social com cobertura quantificada | + achados quantificados | + remediação quantificada |
| G13 | Compliance | declara não haver programa | treinamento descrito | cobertura quantificada com perímetro | ≥ 90% do grupo + reciclagem |
| G24 | Transp. e remuneração | sem metas ou só de atividade | 1 tema de referência com meta de resultado | 2–3 temas | ≥ 4 temas |
| G27 | Transp. e remuneração | declara não haver ESG na remuneração variável | ESG sem métrica/peso | métrica ESG com peso e meta (curto ou longo prazo) | idem no longo prazo |
| G39 | Ciber., franq. e estratégia | declara não haver supervisão | mandato formal com ESG nomeado | + cadência + executivo responsável | + atuação no exercício |

Regras comuns:

1. **Conversão:** mapa fixo **0 → 0; 1 → 33,3; 2 → 66,7; 3 → 100**. Absoluto, não relativizado:
   ranquear níveis ordinais exageraria um degrau para até 100 pontos. Alternativa (posto médio
   dos níveis) no cenário C18. Custo assumido: o pilar mistura notas relativas (percentil, média
   ≈ 50 por construção) e absolutas (nível).
2. **Publicação:** ≥ 4 empresas com nível → plena; 3 → indicativa; < 3 → só dado.
3. **Todas empatam:** indicador **retirado** do exercício (sem nota, sem cobertura, peso fora da
   base), exibido com o motivo — mesma regra C-1 dos mapas fixos. Todas menos uma no mesmo
   nível: marca "baixa discriminação".
4. **Silêncio não é nível.** Nível 0 só com evidência positiva (declaração de inexistência ou
   divulgação que não atende ao nível 1). Assimetria conhecida: quem reporta sob ESRS (BF, SATS)
   declara ausências e recebe nível 0 mais vezes; quem silencia fica sem nota e perde cobertura.
5. **Piso legal:** elemento que é obrigação legal em qualquer das seis jurisdições (BR, NL, US,
   UK, NO, AU) não é critério. Consequências concretas nesta versão: no S23, abertura a
   fornecedores saiu do critério (piso na UE e na AU); no S38, cláusulas e política de
   fornecedores viraram nível 0 (piso na NO); no G24, metas de gênero exigidas por lei (NL, NO)
   ou por código (ASX) não contam. Os pisos foram escritos de memória e estão marcados
   `a_confirmar_research`; piso confirmado que contradiga um critério obriga a retirá-lo.
6. **Evidência:** o coletor não atribui nível. Grava em Silver uma observação por critério
   (`basis = rubric_criterion:<slug>`, vocabulário em
   [`docs/phase-3/rubric_criteria_slugs.md`](../phase-3/rubric_criteria_slugs.md)), com documento
   oficial do exercício, página e trecho literal curto; a plataforma deriva o nível pelas
   `level_rules` do YAML. Nível ≥ 2 exige segunda leitura (observações `confirmed`; sem ela, a nota
   sai **PROVISÓRIA**); passada de rubrica uniforme nas seis empresas (nível de coleta parcial não
   pontua).

## 4. Níveis de publicação (item c)

### 4.1 Indicador

| Estado | Condição (grupo-ano, só valores diretos ou níveis de rubrica) | Nota |
|---|---|---|
| **pleno** | ≥ 4 pares | sim |
| **indicativo** | exatamente 3 pares | sim, com rótulo; percentil assume só 0, 50 ou 100 |
| **só dado** | < 3 pares, ou descritivo forçado (S08), ou unidade/base incompatível | não |
| **retirado** | todos os pares com a mesma nota | não; fora da base |

Proxies não contam como pares (§6).

### 4.2 Pilar (por empresa)

Definições: *cobertura avaliada* `c_e` (§5.4); *parcela indicativa* `ι_e` e *parcela de proxy*
`π_e` = fração do peso efetivo da empresa vinda de unidades indicativas e de unidades substituídas
por proxy; *temas próprios* = temas em que a empresa tem ao menos uma unidade com dado direto ou
nível de rubrica (proxy não conta).

| Nível | Condições (todas) |
|---|---|
| **sem nota** | qualquer uma: o pilar não tem tema avaliado no grupo-ano; a empresa tem < 2 unidades com nota (proxy conta); `c_e` < 0,25 |
| **plena** | `c_e` ≥ 0,50 **e** ≥ 2 temas avaliados no grupo-ano **e** ≥ 2 temas próprios **e** `ι_e + π_e` < 0,50 **e** ≥ 1 unidade não-rubrica com nota **e** o pilar não é só de rubricas |
| **indicativa** | tem nota e não é plena |

Justificativas: o piso de 2 unidades e 25% impede que uma empresa tenha nota de pilar a partir de
um único número; exigir 2 temas para a plena impede que um pilar inteiro seja representado por um
tema (é o caso de G hoje: só composição do conselho); a regra de 50% de parcela fraca impede que a
plena se apoie majoritariamente em 3 pares ou em proxy; a unidade não-rubrica impede nota plena
feita só de política e gestão ("não confundir políticas com resultados"). Alternativa considerada
e rejeitada: "qualquer componente indicativo torna o pilar indicativo" — com S02 como único
quantitativo social, nenhuma empresa teria S pleno mesmo com coleta completa, e o rótulo deixaria
de distinguir casos muito diferentes.

### 4.3 Propagação para o ESG

- ESG existe se a empresa tem nota (plena ou indicativa) em **≥ 2 pilares e G entre eles**.
- ESG **pleno** só com os três pilares plenos; caso contrário **indicativo**.
- Pilar faltante: pesos renormalizados (§8) e marca "renormalizado sem o pilar X".

## 5. Cobertura e pesos (item d)

### 5.1 Tema avaliado

Tema `t` do pilar `p` é **avaliado** no grupo-ano se tem ao menos uma unidade com estado **pleno
ou indicativo**. Unidades só dado e retiradas não avaliam tema. Proxy nunca avalia tema.

### 5.2 Pesos de grupo

Seja `R_p` o conjunto de unidades ranqueadas (pleno ou indicativo) do pilar e `T*_p` os temas
avaliados. Para `u ∈ R_p` no tema `t(u)`:

`w0_u = (1 / |T*_p|) × (1 / |R_p ∩ t(u)|)`; unidades fora de `R_p` têm peso 0 e são exibidas como
"não avaliadas no grupo-ano" (só dado) ou "retiradas" (empate). Soma de `w0` no pilar = 1.

### 5.3 Teto de rubricas

`ρ = Σ w0_u` sobre as rubricas de `R_p`. Se `ρ > 0,50` e existe ao menos uma unidade não-rubrica
em `R_p`: `w_u = w0_u × 0,50/ρ` (rubricas) e `w_u = w0_u × 0,50/(1−ρ)` (demais). Senão `w_u = w0_u`.
Se todas as unidades de `R_p` são rubricas, o teto não se aplica e o pilar recebe a marca "pilar só
de gestão" (nível máximo indicativa, §4.2).

Por quê: com peso igual por tema, G39 sozinho valeria 25% do G e as quatro rubricas de G, 75%,
deixando a composição do conselho (4 indicadores de resultado) com 25%. O teto garante que
resultado pese ao menos tanto quanto gestão onde há resultado. Alternativa: sem teto (cenário C16).

### 5.4 Cobertura da empresa

Para a empresa `e`, `f_{u,e} = 1` com dado direto ou nível, `= 0,5` com proxy (§6), `= 0` sem nota.
Peso efetivo `ω_{u,e} = w_u × f_{u,e}`.

- **Cobertura avaliada:** `c_e = Σ_u ω_{u,e}` (base: temas avaliados).
- **Cobertura estrutural:** `c*_e = Σ_u ws_u × f_{u,e}`, com `ws_u = (1/|T_p|) × (1/|U_p ∩ t(u)|)`
  sobre **todos** os temas da estrutura (`pillar_structure`) e todas as unidades do conjunto
  pontuável, avaliadas ou não. Mostra quanto do pilar pretendido foi observado; entra no grau de
  confiança e no cenário C15.
- **Nota:** `s_e = Σ ω_{u,e} × nota_{u,e} / c_e`.

As duas coberturas aparecem sempre ao lado da nota. A cobertura avaliada é a que decide plena ou
indicativa (consequência direta de 2.1a); a estrutural impede que o leitor confunda "100% do que
foi avaliado" com "100% do pilar".

### 5.5 Indicador retirado por empate

Sai de `R_p` (peso 0). Se era a única unidade do tema, o tema deixa de ser avaliado. Na v0.7 o
peso do retirado ficava na base (C-1); na v0.3 sai, porque com a redistribuição por tema a regra
antiga puniria todos por um indicador que não discrimina. É exibido com o motivo.

## 6. Substituição por proxy (item e)

### 6.1 Regras

Arquivo: [`proxy_substitution_v0.1.yaml`](../../config/scoring/proxy_substitution_v0.1.yaml).

1. Substitui o original **só** para a empresa sem valor direto comparável no grupo-ano. Com valor
   direto, o proxy é ignorado.
2. Só se o original tiver ranking (pleno ou indicativo) **formado por valores diretos**. Proxy
   nunca cria unidade nem tema.
3. Nunca altera a nota de outra empresa.
4. **Modo `positioned`** (mesma unidade e conceito, ordenação conjunta possível): nota por
   interpolação contra os valores diretos, como as redes posicionadas. **Modo `own_ranking`**
   (unidade ou conceito diferente): ranking próprio do proxy entre as empresas do conjunto de
   referência com valor do proxy (≥ 3; com 3, a unidade substituída conta como indicativa para a
   empresa); só a empresa sem dado direto usa essa nota.
5. **Desconto:** peso efetivo × **0,5**, na nota e na cobertura. A unidade substituída não conta
   como tema próprio para a plena e entra na parcela `π_e`.
6. Marca "PROXY <id> — desconto ×0,5"; classe de suporte `proxy` (ou `estimated` se o proxy for
   estimado).
7. Teste de robustez registrado: a posição não pode depender da imprecisão conhecida do proxy.

**Por que 0,5.** O proxy mede um conceito adjacente com erro desconhecido mas limitado (passou no
teste de robustez). O fator 1 trataria proxy como dado (rejeitado: viola a distinção entre
naturezas); o fator 0 é a regra antiga (cenário C03); 0,5 é o ponto em que a incerteza não é nem
ignorada nem tratada como ausência, e é simples de explicar e de auditar. Efeito: a unidade
substituída pesa metade na média da empresa e metade na cobertura. Cenário C19 testa fator 1.

### 6.2 Tabela de substituições admitidas

| Original | Proxy | Modo | Beneficiário | Situação |
|---|---|---|---|---|
| E16 (kgCO2e/aluno) | PX-E16-PERCLUB (tCO2e/academia, calculado) | own_ranking (BF, PF, SATS, TGG: 4) | PF 2025 | admitido, prioridade 1. PF 143,2 contra 38,0 / 18,3 / 12,6: último com folga de 3,8× |
| E16 | PX-E16-MEMBEST (kgCO2e/aluno, estimado) | positioned | PF 2025 | admitido, prioridade 2 (só se o 1 faltar) |

Em 2024 nenhum proxy é usado: o E16 direto tem 2 pares (regra 2).

### 6.3 Rejeitados

Todos os demais 19 proxies de `proxy_metrics_v0.4.yaml`, com motivo no YAML. Os sociais (S06, S17,
S18) e o PX-G05-FLOOR75 da PF merecem nota: o primeiro grupo cai porque o original não tem
ranking direto; o piso "≥ 75%" da PF não é taxa e a posição real entre os pares (96,9% a 100%) é
indeterminada.

## 7. Grau de confiança (item f)

Por empresa e pilar com nota. **Classe de suporte** de cada unidade com nota, pela mais fraca
aplicável: `proxy` > `estimated` > `provisional` > `limit` > `rubric` > `calculated` > `direct`.
Origem: substituição por proxy; natureza `estimated` ou flag iniciada por `ESTIMATIVA`; flag
iniciada por `PROVISÓRIO` ou nível de rubrica ≥ 2 sem segunda leitura; flag iniciada por
`LIMITE INFERIOR`/`LIMITE SUPERIOR`; nível de rubrica; natureza `calculated`; demais. Parcela
fraca `φ_e` = fração de `ω` em {proxy, estimated, provisional, limit}.

| Grau | Critério (todas as condições) |
|---|---|
| **alto** | nível plena; `c_e` ≥ 0,75; `c*_e` ≥ 0,50; ≥ 3 unidades; ≥ 2 temas próprios; `φ_e` ≤ 0,25; `ι_e` = 0 |
| **médio** | `c_e` ≥ 0,50; ≥ 2 unidades; `φ_e` ≤ 0,50; `ι_e + π_e` ≤ 0,50 |
| **baixo** | demais pilares com nota |

**ESG:** o pior grau entre os pilares usados; um degrau abaixo se faltar pilar; nunca "alto" se o
ESG for indicativo. Sempre exibidas ao lado: parcelas por classe (direto, calculado, proxy,
estimativa, limite, provisório, rubrica), nº de unidades, nº de temas, menor nº de pares entre as
unidades usadas, `c_e` e `c*_e`.

O dado `ai_extracted` não verificado continua classe `direct` (regra do usuário de 2026-11-16),
mas a parcela dele é exibida em coluna própria.

## 8. Nota ESG, ranking e médias (item g)

- **Consolidação:** `ESG_e = Σ_p (W_p / Σ_{q∈P_e} W_q) × s_{p,e}` sobre os pilares com nota `P_e`,
  com `W = {E: 0,30, S: 0,35, G: 0,35}` (opção 2.7). Pilar faltante → marca e pesos renormalizados
  (ex.: sem S, E 0,4615 e G 0,5385).
- **Entra no ranking ESG** quem tem ESG (§4.3). Um só ranking com plenas e indicativas, com o nível
  ao lado, e uma coluna `position_full_only` (ranking só entre plenas). Posição = 1 + nº de
  empresas do conjunto de referência com nota maior (arredondamento de 9 casas, como hoje).
  Empate técnico: regra da v0.7 (diferença ≤ maior faixa de sensibilidade de pesos C07–C09).
- **Estatísticas do grupo** por exercício e por medida (E, S, G, ESG), só com o conjunto de
  referência com nota: n, média, mediana, melhor (empresa), pior (empresa), nº plenas e
  indicativas; versão "só plenas" ao lado. **Smart Fit:** nota, nível, posição, distância à média e
  à mediana, e pontos fortes e fracos por tema (nota da empresa no tema contra a mediana dos pares
  no tema).

## 9. Sensibilidade obrigatória (item h)

Cada cenário roda o motor inteiro com uma única alteração e sai rotulado, ao lado do oficial,
nunca no lugar dele. Lista **fechada**:

| ID | Cenário | O que altera |
|---|---|---|
| C00 | Oficial v0.3 | — |
| C01 | Regras v0.7 | `method_v03` desligado: mínimo 4 pares, 3 = descritivo, limiar 50% sobre a estrutura completa, retirado fica na base, sem rubricas, sem proxies, sem consolidação com pilar faltante |
| C02 | Sem notas indicativas | indicador com 3 pares volta a descritivo; pilar indicativo não é publicado |
| C03 | Sem proxies | fator do proxy = 0 |
| C04 | Sem rubricas | unidades `rubric_level` fora do conjunto |
| C05 | Penalização por não divulgação | célula com categoria `not_disclosed` em unidade ranqueada recebe a menor nota entre os pares com dado (classe `penalized`); `not_collected`, `not_comparable`, `not_verifiable`, `estimated`, `in_conflict` e `not_applicable` não são penalizados |
| C06 | Imputação pela mediana | toda célula sem nota em unidade ranqueada (exceto `not_applicable`) recebe a mediana das notas dos pares (classe `imputed`) |
| C07 | Pesos iguais | E, S, G = 1/3 |
| C08 | Pesos 40/30/30 | E 0,40, S 0,30, G 0,30 |
| C09 | Pesos 20/40/40 | E 0,20, S 0,40, G 0,40 |
| C10 | SATS G01 5 de 7 | valor 71,43% no G01 da SATS (2024 e 2025) |
| C11 | Sem E05 da Smart Fit | linha excluída (X-02) |
| C12 | Sem G05 | unidade fora do conjunto |
| C13 | Limiar plena 25% | `full_min_coverage` = 0,25 |
| C14 | Limiar plena 33% | `full_min_coverage` = 0,33 |
| C15 | Limiar sobre cobertura estrutural | plena exige também `c*_e` ≥ 0,50 |
| C16 | Sem teto de rubricas | `rubric_weight_cap` = nulo |
| C17 | S08 ranqueado | retira S08 de `force_descriptive` |
| C18 | Rubricas por posto médio | níveis convertidos por percentil de posto médio em vez do mapa fixo |
| C19 | Proxy sem desconto | fator do proxy = 1,0 |

**Métricas de estabilidade** (tabela `ranking_stability`), sobre C01–C19, por exercício:

- Por empresa: posições ESG em cada cenário; faixa (máx − mín); nº de cenários em que tem posição;
  posição modal; nº de cenários com a mesma posição do oficial. Classe: **estável** se faixa ≤ 1 e
  posição em ≥ 80% dos cenários; **moderada** se faixa = 2; **instável** se faixa ≥ 3 ou posição em
  < 80% dos cenários.
- Grupo: nº de cenários (com ≥ 3 empresas ranqueadas) em que os três primeiros se mantêm na mesma
  ordem; nº em que o conjunto dos três primeiros se mantém; tau-b de Kendall entre o oficial e cada
  cenário sobre as empresas comuns, e a mediana dos taus.
- Smart Fit: faixa de posições e de distância à mediana.

## 10. Resultado esperado com os dados atuais (ESTIMATIVA, não oficial)

Simulação fora do repositório (script no scratchpad do especialista; reproduz a §5 sobre
`exports/ciclo2/indicator_scores.csv` v0.7 e o PX-E16-PERCLUB). **Rubricas a coletar.**

**2025**

| Empresa | E | S | G | ESG | Posição |
|---|---|---|---|---|---|
| SATS | plena 68,75 (médio) | sem nota | indicativa 75,83 (médio) | indicativa 72,56 (baixo) | 1ª |
| Basic-Fit | plena 64,58 (médio) | sem nota | indicativa 62,50 (médio) | indicativa 63,46 (baixo) | 2ª |
| Planet Fitness | indicativa 0,00 (proxy; médio) | sem nota | indicativa 70,00 (médio) | indicativa 37,69 (baixo) | 3ª |
| The Gym Group | plena 43,75 (médio) | sem nota | indicativa 30,00 (médio) | indicativa 36,35 (baixo) | 4ª |
| Smart Fit | plena 47,92 (baixo: 100% limites) | sem nota | indicativa 3,33 (médio) | indicativa 23,91 (baixo) | 5ª |
| Viva Leisure | sem nota (nenhum dado) | sem nota | indicativa 51,67 (médio) | sem nota | — |

Média ESG 46,79; mediana 37,69; melhor 72,56 (SATS); pior 23,91 (SF). Smart Fit: −22,88 da média,
−13,78 da mediana. G é indicativa para todas porque só o tema Conselho é avaliado.

**2024:** E indicativa para BF (100,00), SATS (37,50) e PF (0,00) — só tema Energia; sem nota para
SF, TGG, Viva. G indicativa: SATS 83,33; PF 73,33; Viva 58,75; BF 56,25; TGG 27,50; SF 3,33 (G05
indicativo com 3 pares muda BF, TGG e Viva em relação à v0.7). ESG indicativa: BF 76,44; SATS
62,18; PF 39,49; SF, TGG e Viva sem ESG.

**Depois da coleta das rubricas (2025), se a evidência estiver onde a base indica — só nível:**
E plena para SF, BF, TGG, SATS, indicativa para PF, sem nota para Viva; S indicativa para SF, BF,
SATS e, se o S38 tiver ≥ 3 empresas com nível, para TGG e Viva; PF sem S; G plena para as seis
(quatro temas). ESG **indicativa para as seis** (PF com E+G, Viva com S+G); nenhuma plena, porque
nenhum S é pleno.

Sensibilidade pré-coleta (12 cenários simulados): SATS e BF alternam 1ª–2ª (a troca vem do G01 da
SATS em 5 de 7); PF e TGG alternam 3ª–4ª conforme os pesos e o G05; SF fica em 5ª em todos;
"sem indicativas" elimina todas as notas ESG (G inteiro é indicativo hoje).

## 11. Riscos e limites (item i)

Onde a nota depende de decisão de método e não de dado:

1. **A redistribuição esconde o que falta.** E é calculado sobre 2 de 4 temas; S sobre 1 a 3 de 4;
   G hoje sobre 1 de 4. "Cobertura avaliada 100%" significa 100% do que pôde ser avaliado. A
   cobertura estrutural de SF no E é 37,5% e no G, 15%. Quem ler só a nota é enganado.
2. **Notas indicativas com 3 pares** assumem só 0, 50 ou 100: diferenças pequenas viram 50 pontos.
   O S02 (SF 41,0%; BF 47,4%; SATS 23,3%) decide sozinho a parte quantitativa do S.
3. **Rubricas medem gestão, não desempenho**, e passam a pesar até metade de G e de S. Para TGG e
   Viva, a nota S seria 100% de gestão. O teto de 50% e a exigência de unidade não-rubrica para a
   plena mitigam, não eliminam. O mapa 0/33,3/66,7/100 é absoluto e convive com percentis relativos.
4. **Pisos legais não verificados.** Foram escritos de memória; um piso confirmado pode retirar
   critérios (S38 é o mais exposto: a lei norueguesa pode exigir parte do que hoje pontua).
5. **Assimetria ESRS:** BF e SATS declaram ausências e tendem a nível 0; quem silencia não tem
   nível e não é punido na nota oficial (só na cobertura).
6. **Smart Fit no E é sustentada por limites** (E02 inferior, E05 superior sem piso demonstrado,
   E16 superior). Grau baixo. Sem o E05 (C11), cai de 47,92 para 38,89 no E (ESG 19,74) e a
   posição ESG não muda (5ª).
7. **G da SATS depende do G01 provisório** (7 de 7); em 5 de 7, BF passa à 1ª posição ESG.
8. **Proxy da PF**: a nota E da PF (0,00) vem de E02, E05 e de um proxy; o resultado é robusto
   (PF é a pior nos três), mas a metodologia está fazendo a ponte entre perímetros.
9. **Viva sem E e PF sem S** não são consertáveis por método sem violar "ausência ≠ zero": só os
   cenários C05/C06 dão nota, e eles não são oficiais.
10. **Pesos 30/35/35** são hipótese do usuário, não materialidade calibrada; com S faltando para
    todas hoje, o ESG pré-coleta é na prática 46% E e 54% G.
11. **Peso igual por tema** dá a um tema de uma unidade o mesmo peso de um tema com quatro.
12. **G05** tem baixa dispersão (96,9% a 100%) e decide posições (C12 troca PF e TGG).
13. **Pares pequenos:** com n = 4–6, a saída de um valor muda notas de todos; E16 tem exatamente
    4 pares em 2025.
14. **Nada disso foi auditado.** A versão corrigida da v0.7 também não foi reauditada.

## 12. Alternativas consideradas (resumo)

| Decisão | Adotada | Alternativas | Motivo |
|---|---|---|---|
| Tema sem dado | redistribuir (2.1a) | manter pesos e baixar limiar (2.1b); trocar indicadores (2.1c) | mandato |
| Unidade sem ranking dentro de tema avaliado | sai da base | fica na base com peso 0 | coerência com 2.1a; senão S e E nunca fecham |
| Retirado por empate | sai da base | fica (v0.7, C-1) | com redistribuição, ficar puniria todos |
| Plena × indicativa | regras §4.2 | qualquer indicativo → indicativo | §4.2 |
| Teto de rubricas | 50% | sem teto; subíndice de gestão separado | resultado não pode pesar menos que política |
| Fator do proxy | 0,5 | 0; 0,25; 0,75; 1 | §6.1 |
| Conversão de rubrica | mapa fixo | posto médio | §3 |
| ESG com pilar faltante | ≥ 2 pilares com G, renormalizado | exigir os três (sem ESG para ninguém hoje) | mandato |

---

## Revisão pós-auditoria (v0.3.1)

- **Estado:** revisão do `esg-specialist`, 2026-11-18, delegação do `architect`, depois da
  [auditoria independente da v0.8](../audits/2026-11-17-auditoria-v0.8-ciclo-3.md). As seções 0 a 12
  acima ficam como estavam (histórico); esta seção prevalece onde houver conflito.
- **Origem das decisões:** o usuário recusou ser consultado ponto a ponto e mandou continuar. As
  decisões abaixo são **recomendações do `architect`, registradas como tais**, e não aprovações do
  usuário. Mudança de escopo ou de ADR aceito continua exigindo o usuário (CLAUDE.md, regra 10).
- **Arquivos:** [`rubrics_v0.4.yaml`](../../config/scoring/rubrics_v0.4.yaml) e
  [`rubric_passes_v0.2.yaml`](../../config/scoring/rubric_passes_v0.2.yaml). A `rubrics_v0.3.yaml` e a
  `rubric_passes_v0.1.yaml` foram o objeto auditado e não foram editadas. Resposta achado por achado,
  tabela de níveis antes × depois e simulação:
  [`04_RESPOSTA_AUDITORIA_V08.md`](../phase-3/04_RESPOSTA_AUDITORIA_V08.md).
- **O resultado continua PRELIMINAR** e precisa de reauditoria independente.

### 1. Piso legal global (Y-7)

A regra do §3.5 passa a ser aplicada como foi escrita: um elemento que é obrigação legal ou de
listagem em **qualquer** das seis jurisdições, com `legal_floor_status` `confirmed` ou `corrected`,
não sustenta nível para **nenhuma** empresa. A v0.3 a aplicou empresa a empresa, e isso acabou.

Para que a regra seja a mesma em todas as rubricas, ela separa dois tipos de obrigação:

| Tipo | O que a norma exige | Efeito na rubrica | Exemplos |
|---|---|---|---|
| **P1: conduta ou existência** | que a empresa TENHA ou FAÇA o elemento (inclui regra de listagem cujo descumprimento é infração) | o elemento sai do critério para as seis | S23: canal aberto a públicos externos (Novo Mercado art. 31); G13: treinamento previsto ou obrigatório e periodicidade (Novo Mercado art. 31); G24: cota de gênero em conselho (NO) |
| **P2: só divulgação** | que a empresa DIVULGUE o elemento se ele existir (ou declare a ausência) | nada sai: a existência ou o desempenho divulgado continua pontuando para as seis; fica só a assimetria de observação da D3 | ESRS 2 GOV-1/2/3; ESRS G1-1/G1-3; ESRS E1-4; Reg. S-K Items 402 e 407(h); relato da Åpenhetsloven; declaração do Modern Slavery Act |

**Por que a distinção.** Lida ao pé da letra ("conteúdo de divulgação obrigatória não pontua"), a
regra eliminaria os níveis 1 a 3 do G39 inteiros, porque órgão, mandato, periodicidade, cargo e temas
tratados são todos conteúdo do GOV-1/GOV-2. Mas **ter** o arranjo não é exigido em lugar nenhum. O
mesmo raciocínio vale para o % de funções em risco treinadas (G1-3 21(b)): é um fato executado, conta
como execução (nível 1) e não chega ao nível 2 por ser um perímetro estreito (item 2). Com isso,
nenhum nível depende mais da vigência norueguesa da CSRD.

Células com piso `unverified` continuam pontuando, com marca. Com o piso global, um piso não
verificado que venha a ser confirmado retira o critério de **todas** as empresas, e não só da empresa
daquela jurisdição. O cenário "sem pisos não verificados" precisa ser redefinido nessa chave
(documento 04, Y-9). Recomendação de código de governança no regime pratique-ou-explique (ASX, UK
Code) não é piso.

Forma de máquina: o motor lê a regra por `criterion_exclusions` (casamento exato). As entradas de P1
são geradas por script ([`gen_criterion_exclusions_v04.py`](../phase-3/tools/gen_criterion_exclusions_v04.py))
para todas as observações vigentes. Um lote novo exige rodar o script de novo, até a mudança de
código R-1 ser feita.

**Alternativas consideradas:** (a) piso pela jurisdição da empresa (v0.3): rejeitada pela auditoria
e pelo próprio §3.5; (b) piso global sem separar P1 de P2: eliminaria G39 e G27 e puniria quem relata
sob ESRS; (c) excluir só quando o piso é `confirmed`: não há base para tratar `corrected` (conferido
e corrigido na fonte) como menos firme que `confirmed`.

### 2. G13: nível 2 exige perímetro majoritário (Y-8)

- **Nível 1:** execução **quantificada** no exercício (cobertura, concluintes ou turmas), com
  qualquer perímetro.
- **Nível 2:** cobertura com perímetro `group` ou com parcela declarada acima de 50% dos empregados.
- **Nível 3:** pelo menos 90% com perímetro `group`. A exigência de periodicidade declarada saiu por
  P1.

"100% da sede" (PF), "65% dos líderes no Brasil" (SF) e "100% das funções de alto risco" (SATS)
ficam no nível 1. Isso exige mudança de código (R-2 e R-3 na `rubrics_v0.4.yaml`). Com os dados
atuais, o G13 sai por empate nos dois exercícios (todas as empresas com nível ficam no nível 1).

### 3. G39: regra única de nível 1 (Y-3)

O nível 1 exige que a supervisão de uma matéria ESG **nomeada** esteja atribuída ao conselho ou a um
comitê do conselho. Valem duas vias: um mandato formal, **ou** um arranjo descrito em que o órgão
recebe reporte sobre a matéria ESG ou aprova o relato, a estratégia ou os temas materiais de
sustentabilidade. Mandato sobre "riscos que possam afetar a sustentabilidade da Companhia"
(continuidade do negócio) não atende. A mesma régua dá nível 1 a Basic-Fit e Viva (via mandato) e à
Smart Fit em 2024 e 2025 (via arranjo de reporte: RS2024 p.75 e RS2025 p.66, lote `.c12`). A tabela
que compara os textos está no documento 04.

### 4. G27: métrica de clientes não é ESG (Y-4)

Satisfação/NPS e frequência ou engajamento de visitas de membros não contam como métrica ESG de
remuneração para nenhuma empresa. A The Gym Group fica com o engajamento de empregados (nível 2). A
Smart Fit continua no nível 0, porque declara não considerar indicadores ASG.

### 5. S23: regra única e atributos restantes (Y-5)

Com o piso global, a abertura a públicos externos sai para todas, e resta só o atributo (a):
operação por terceiro independente. A escala fica assim na v0.4:

- **Nível 0:** canal descrito no documento do exercício, sem o atributo (a). É a evidência positiva
  de que o canal existe; não se exige declaração de cada atributo ausente.
- **Nível 1:** atributo (a).
- **Níveis 2 e 3:** sem caminho (teto 1 para todas).

The Gym Group e Basic-Fit são lidas pelo relatório anual. A passada da Basic-Fit é registrada com a
ressalva "Speak-Up Policy e Code of Conduct sem camada de texto, não lidos". O redesenho da escala
fica em aberto para o `architect`. Uma opção seria nível 2 = atributo (a) + estatística de desfecho
além da contagem; ela favoreceria a Smart Fit, única com estatística de desfecho, e por isso não foi
adotada sem decisão.

### 6. E19 SATS 2024 (Y-13)

A exclusão é mantida, porque a frase da meta no relatório de 2024 não declara o ano-base. Fica
marcada como **decisão de fronteira**, e o motor publica o cenário com a célula aceita (C24 no motor
0.8.1). Nesse cenário, a The Gym Group ganha o pilar E em 2024 e passa a 1ª no ranking principal de
2024.

### 7. Nível 0 por declaração de ausência (Y-14)

A regra D3 é mantida, com marca na apresentação. O motor publica o cenário "declaração de ausência
tratada como silêncio" (C23 no motor 0.8.1).

### 8. Nota plena de pilar exige cobertura estrutural ≥ 0,50 (Y-6)

Às condições do §4.2 soma-se `c*_e ≥ 0,50`. O que era o cenário C15 vira regra, e o inverso ("sem a
exigência de cobertura estrutural") vira cenário. Parâmetro:
`method_v03.pillar_levels.full_min_structural_coverage: 0.50`.

Motivo: a auditoria mostrou que a nota "plena" do S de The Gym Group e Viva se apoiava em 16,7% da
estrutura do pilar, enquanto empresas com mais dados ficavam com nota indicativa. O rótulo invertia a
informação. Efeito com os dados atuais: nenhum pilar S é pleno, e nenhuma nota ESG é plena.

### 9. Ranking ESG principal só com os três pilares (Y-2)

- **Ranking principal:** só empresas com nota (plena ou indicativa) em E, S **e** G.
- **ESG parcial:** empresas com nota em dois pilares (G entre eles) têm nota ESG renormalizada,
  listada à parte e **sem posição** no ranking principal.
- **"Seis juntas"** (a regra anterior) vira cenário de sensibilidade (C20 no motor 0.8.1).
- **Médias do grupo:** a média e a mediana ESG são calculadas **sobre o ranking principal**. Por
  pilar, são calculadas separadamente, com todas as empresas que têm nota naquele pilar.
- **Motivo:** a renormalização premia quem não tem um pilar. No Y-2, retirar o S23 da The Gym Group
  a levava da 2ª para a 1ª posição. Alternativa rejeitada: imputar o pilar faltante, o que viola
  "ausência ≠ zero".
- **Parâmetro:** `method_v03.esg.ranking_scope: all_pillars`, já implementado pelo `data-engineer`
  no motor 0.8.1.

### 10. S08 continua INDICATIVO (Y-1)

- **Decisão do `architect`:** o S08 (participação feminina na alta gestão) segue com nota sempre
  indicativa (`force_indicative: [S08]`). A decisão é coerente com a preferência declarada do usuário
  por manter uma nota frágil, desde que dentro das regras e com a ressalva visível.
- **Objeção da auditoria (Y-1, crítico):** o adendo inverte a decisão V-2 (S08 descritivo por causa
  de definições não homogêneas) e não estava entre as opções aprovadas pelo usuário. A auditoria pediu
  decisão explícita do usuário e, até lá, as duas versões lado a lado.
- **Efeito:** com o S08 só descritivo (C17), em 2025 a The Gym Group perde o pilar S e sai do ranking
  principal (ESG parcial 62,25, E+G). O ranking principal fica SATS 49,31 · Basic-Fit 31,14 · Smart
  Fit 30,28. No oficial, o ranking principal é SATS 49,31 · The Gym Group 49,21 · Basic-Fit 35,52 ·
  Smart Fit 25,91.
- **Publicação:** o cenário C17 sai **lado a lado** com o oficial, com destaque. A decisão continua
  sem aprovação do usuário, e isso fica registrado.
