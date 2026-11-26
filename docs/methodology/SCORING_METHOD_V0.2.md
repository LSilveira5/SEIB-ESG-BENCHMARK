# Metodologia de scoring do Ciclo 2 — v0.2 (PRELIMINAR)

- **Estado:** proposta do `esg-specialist`, 2026-11-17. Substitui, para o Ciclo 2, a
  [`SCORING_PILOT_V0.1.md`](SCORING_PILOT_V0.1.md), que fica preservada como registro do
  Ciclo 1. As regras marcadas **(U)** são decisões do usuário; as marcadas **(H)** são
  hipóteses ainda não aprovadas.
- **Entradas:** matriz [`config/scoring/indicator_matrix_v0.3.yaml`](../../config/scoring/indicator_matrix_v0.3.yaml)
  (120 indicadores), proxies [`config/scoring/proxy_metrics_v0.3.yaml`](../../config/scoring/proxy_metrics_v0.3.yaml),
  dicionário original (IDs, nomes e definições intocados), documento-base §4, §6–§8.
- **Não altera** o motor, `pilot_v0.2.yaml` nem `indicator_roles_v0.1.yaml`. Adotar a
  matriz no motor é decisão do `architect` com o usuário.
- **Escopo exclusivamente ESG.** Nada aqui estima valor, preço ou custo de capital. FMS e
  IMS são dimensões de materialidade ESG, não transmissão para valuation.

## 1. Universo e regras de publicação

- **(U) Universo quantitativo principal:** Smart Fit, Basic-Fit, Planet Fitness, The Gym
  Group, SATS, Viva Leisure. Life Time é referência complementar (posicionada, não define
  postos). Demais redes só em análises complementares. B3 é grupo separado, nunca
  misturado com o de academias.
- **(U) Regra por indicador e exercício**, contando pares do universo principal com valor
  elegível **e** comparável (§4):

| Pares comparáveis | O que se publica |
|---|---|
| ≥ 4 | Ranking quantitativo do indicador (percentil por posto médio, §3) |
| = 3 | Comparação **descritiva**: valores lado a lado, distância à mediana; sem posto, sem nota |
| < 3 | Só os dados disponíveis e suas limitações |

- **(U) Pilar:** sem nota consolidada válida se a cobertura ponderada do pilar for < 50%.
  Nenhum critério é relaxado para forçar resultado; cenários com critério reduzido, se
  exibidos, levam o rótulo "exploratório" e nunca substituem o oficial.
- **(U) Indicador em que todos empatam é retirado** do exercício (vale para mapas fixos,
  como G07), não conta como pontuado.
- **Proibido:** dado ausente virar zero; imputação; proxy no lugar do indicador original;
  indicador de contexto, escala ou divulgação no desempenho.

## 2. Taxonomia de ausência

Toda célula indicador × empresa × exercício sem nota recebe exatamente uma categoria. A
categoria é exibida; nenhuma delas gera nota.

| Categoria | Definição operacional | De onde vem hoje |
|---|---|---|
| **não divulgado** | O documento relevante foi lido e o dado não está lá | Nota de cobertura `not_available`. Se a empresa declarou o tema não material (Basic-Fit e SATS para água e resíduos), acrescenta-se a marca "declarado não material" — continua não divulgado, não vira "não aplicável" |
| **não aplicável** | O indicador não faz sentido para o modelo da empresa | Campo `applicability` da matriz (ex.: G32–G34 em rede sem franquias). Decidido pela metodologia, nunca pela empresa |
| **não coletado** | Ninguém procurou ainda | Sem observação e sem nota de cobertura (`under_investigation` por padrão); também `potential` (fonte provável, não lida) |
| **não comparável** | Há valor, mas fere uma regra de comparabilidade (§4) | Linha `exclude` da tabela harmonizada; falha de perímetro, base, período ou definição |
| **não verificável** | Há valor, mas não se pode confirmar o que ele mede | Sem evidência localizada; `in_conflict` não resolvido; verificação `rejected`; base ou fórmula não declarada (ex.: TRIR da Life Time, índice SASB da Smart Fit) |
| **estimado** | Valor contrafactual ou estimado (natureza `estimated`) | Ex.: E08 da Smart Fit. Valor reportado que contém estimativa parcial da empresa (Basic-Fit E01) continua elegível, com marca |

`indirect` (calculável a partir de outros dados) não é ausência: é insumo de cálculo.

## 3. Normalização

**Por que não uma transformação única.** Os indicadores medem coisas de natureza distinta:
um absoluto de escala (E01) mede porte, não desempenho; uma intensidade só é comparável
quando numerador e denominador dividem o perímetro; uma proporção com alvo de paridade
satura (S08, G03); um gap tem ótimo em zero (S06); um binário tem dois estados. Aplicar
min–max ou z-score a todos misturaria escala com desempenho e daria a binários a mesma
granularidade de contínuos.

| Forma (`normalization.form`) | Uso | Indicadores pontuáveis |
|---|---|---|
| `intensity_per_unit` | Denominador mais disponível e comum aos pares (academia) | E02, E22, E30 |
| `intensity_per_member` | Uso do serviço; só com definição uniforme de aluno ativo | E16 |
| `intensity_per_revenue` | Evitada: penaliza modelos de preço baixo e depende de câmbio | — (E15 alternativa) |
| `intensity_per_area` / `per_visit` | Conceitualmente melhores, quase sem dado | — (E04, E24) |
| `percentage` | Proporções com denominador definido; `transform` quando há alvo | E05, E31, E34, S02, S06 (`abs`), S08 e G03 (`cap_50`, U), G01, G05, G09 |
| `rate_per_exposure` | Taxas por horas trabalhadas; conversão de escala registrada (200 mil → 1 milhão = × 5) | S17, S18 |
| `none` | Já é escala própria | S30 (NPS) |
| `binary_map` / `categorical_map` | Mapa fixo, sem relativizar | G07; DDQ: G21, G22 |
| `absolute` | Contexto, numeradores, eventos | não pontuam |

**Método entre pares (H, mantido da v0.1):** percentil por posto médio,
`nota = 100 × (posto − 1) / (n − 1)`, na direção favorável, empates com posto médio.
Alternativas consideradas: min–max (um extremo domina com n = 4–6), z-score (média e desvio
instáveis com n pequeno), limiares absolutos (inexistentes e não aprovados para o setor).
Custo do posto: exagera diferenças pequenas; por isso o valor bruto e a distância à
mediana acompanham toda nota. Posição relativa não é nível absoluto (documento-base §7.1).

**Outliers.** Sem winsorização: com n ≤ 7 o posto já neutraliza magnitude (no grupo B3,
n ≈ 46, o posto também é robusto). Em vez disso, **triagem de plausibilidade** antes do
posto, que não altera o valor: faixas por indicador (na matriz), percentuais fora de
[0, 100], valor > 3× ou < 1/3 da mediana dos pares, valor idêntico a outro indicador da
mesma tabela (SATS S08 = S07 = 70%) → revisão humana de unidade, perímetro e atribuição.

## 4. Regras de comparabilidade

Excluem o valor da comparação, nunca da base. Cada exclusão registra a regra.

1. **Período fiscal.** Ano de comparação = ano-calendário do fim do exercício; defasagem
   > 3 meses marca, > 6 meses exclui. Fotografias de governança/pessoal seguem H6.3b
   (data-base até 6 meses após o exercício, com marca; composição posterior a troca de
   conselho não vale para o exercício anterior — achado C-2).
2. **Moeda.** Sem conversão cambial no Ciclo 2: indicadores monetários não se comparam.
3. **Perímetro.** Numerador e denominador no mesmo perímetro; `unstated` exclui; parcial
   só se ambos os lados forem o mesmo parcial, com marca de viés.
4. **Próprias × franquias.** Redes muito franqueadas comparam só operações próprias, com
   marca (Planet Fitness ~10% próprias). Nunca misturar emissões das próprias com alunos
   do sistema (E16).
5. **Definições contábeis e de medição.** `basis` distinta impede comparação
   (location × market-based; bruto × ajustado; média × mediana; razão × gap; % da
   eletricidade × % da energia; registrável × qualquer acidente).
6. **Geografia e regulação.** Indicadores dominados por regime nacional (licença médica,
   benefícios obrigatórios, litigiosidade trabalhista, exigência legal de comitê) não
   pontuam ou ficam no painel de risco. Clima não é ajustado no Ciclo 2 (limitação de E02).
7. **Número de unidades.** Denominador de média do exercício preferido; fim de período
   aceito com marca.
8. **Método de mensuração.** Pesquisas (NPS) só com pergunta, amostra e período declarados;
   códigos de independência diferentes ficam marcados (G01).

## 5. Proxies e métricas alternativas

Cada proxy tem ID próprio `PX-<ID>-<sufixo>`, vínculo a um único indicador original,
definição, motivo de não ser o original, unidade e as observações que hoje caem nele. É
exibido só no bloco "Proxies" ao lado do original, sem posto nem nota, e **não aumenta a
cobertura** do original nem do pilar. Uma conversão que é identidade algébrica ou de escala
(TRIR por 200 mil → por 1 milhão) não é proxy: é o próprio indicador com transformação
registrada. 18 proxies definidos; ver o arquivo.

## 6. Agregação e pesos

- **Pilar (H, mantida):** só `pillar_score`; cada grupo de sobreposição conta uma vez pelo
  preferido; membro não preferido não substitui o preferido ausente. Peso igual por tema
  (coluna Subcategoria) e, dentro do tema, por unidade; renormalização sobre as unidades
  com nota, com a cobertura ponderada sempre exibida.
- **Contagem de unidades elegíveis (matriz v0.3):**

| Pilar | Temas com unidade | Unidades `pillar_score` | Com ≥ 4 pares em 2025 | Com 3 | Cobertura máx. 2025 |
|---|---|---|---|---|---|
| E | 4 de 5 | 7 (E02, E05, E16, E22, E30, E31, E34) | 1 (E02) | 1 (E05) | 12,5% |
| S | 3 de 4 | 6 (S02, S06, S08, S17, S18, S30) | 1 (S08) | 1 (S02) | 11,1% |
| G | 1 de 4 | 5 (G01, G03, G05, G07, G09) | 2 (G01, G03; G07 empata e sai) | 0 | 40% |

- **Avaliação dos pesos 30/35/35 (U como hipótese).** A base elegível **não sustenta**
  a distribuição como medida de importância relativa: (i) os 35% de G recaem sobre um único
  tema (composição do conselho) — compliance vai ao painel de risco, transparência ao DDQ,
  cibersegurança e franquias são processo ou evento; (ii) os temas materiais pelo padrão
  setorial (SASB SV-LF: energia, segurança do cliente, saúde e segurança do trabalhador)
  estão em E e S; (iii) S08 e G03 medem representação feminina com o mesmo teto: em 2025
  seriam 2 das 3 unidades com nota, o que daria ao tema um peso conjunto desproporcional
  num consolidado. **Recomendação (H, para o usuário):** não fixar pesos enquanto nenhum
  pilar atinge 50%; manter 30/35/35 configurável; quando houver consolidação, testar como
  hipótese principal uma distribuição justificada por materialidade setorial (ex.:
  E 35 / S 40 / G 25) e, como sensibilidade, pesos iguais e 30/35/35. Ponderar por número
  de indicadores foi rejeitado: quantidade de indicadores não é materialidade. Dentro dos
  pilares, peso igual por tema dá a Água (não material para dois pares, fora do SASB) o
  mesmo peso de Energia; a ponderação por materialidade de tema é a pergunta seguinte.

## 7. Disclosure & Data Quality (DDQ)

Mantido como na v0.1 (R 0,30 · C 0,25 · A 0,20 · T 0,15 · K 0,10, K não avaliado e
redistribuído), separado e **nunca** multiplicando desempenho. Aqui a ausência pesa,
porque é o que se mede. Entram com peso G21 (T) e G22 (A); E09, E18, E25 e G23 aparecem
sem peso. Cobertura (C) conta só valores do próprio indicador, nunca proxies.

## 8. Risk & Controversy (camada separada)

- **Base:** eventos autodeclarados (17 indicadores `risk_panel`, incluindo agora E33, S22,
  S39, G16 e G34 como catálogo) e a base de controvérsias do Ciclo 1 (40 eventos, 28 da
  Smart Fit — cobertura desigual entre empresas). **Sem nota agregada** enquanto a
  cobertura de fontes não for equivalente entre empresas; "zero divulgado" ≠ "zero ocorrido".
- **Registro por evento:** Event ID único (deduplica E39/G12/S22/G11/S36/G29/G30), e cinco
  eixos:
  - *Status:* alegação → investigação → decisão não definitiva → decisão definitiva ou fato
    admitido pela empresa. Notícia não é prova.
  - *Responsabilidade:* operação própria · franqueado · fornecedor · terceiro.
  - *Recorrência:* único · repetido (mesmo tipo em 3 anos) · sistêmico (várias unidades ou
    países).
  - *Situação:* aberto · remediado · encerrado sem responsabilização.
  - *Evidência:* classes A–E do documento-base §8.
- **Escala ordinal de gravidade (H; limiares a calibrar pelo usuário):**

| Nível | Critério observável (basta um) |
|---|---|
| G1 baixa | Sem dano a pessoas; sanção administrativa sem multa ou de valor irrelevante; caso isolado resolvido |
| G2 moderada | Lesão leve a cliente ou trabalhador; multa ou acordo de valor declarado não material; vazamento de dados com poucos titulares e sem dado sensível |
| G3 alta | Lesão grave; discriminação ou assédio confirmado; vazamento com dado sensível (biometria) ou grande número de titulares; sanção divulgada como material; recorrência |
| G4 severa | Fatalidade (S15 ou cliente); violação de direitos humanos, corrupção ou fraude confirmadas envolvendo a administração; opinião de auditoria modificada (G19); republicação material (G20); suspensão de operação por autoridade |

- G4 confirmado gera **alerta crítico**, não compensável por desempenho, com revisão humana
  (sem teto automático; `SEIB Adjusted` do documento-base §7.5 segue não calibrado).

## 9. FMS e IMS como dimensões ESG

Proposta (H) por empresa × tema material, **só onde os três insumos existem**:

- *Materialidade* (financeira para FMS; de impacto para IMS): nível alto/médio/baixo do
  campo `materiality` da matriz (SASB SV-LF e documento-base §4, hipóteses marcadas).
- *Exposição:* indicador `materiality_input` do tema (E27 estresse hídrico, E38 risco
  físico, S33 cobertura por renda) ou a escala operacional pertinente.
- *Desempenho/gestão:* percentil do indicador preferido do tema (§3), quando publicado.

Saída ordinal (não número): célula "alta prioridade" quando materialidade alta, exposição
acima da mediana e desempenho no terço inferior; "monitorar" quando dois dos três;
"baixa" nos demais. Agregação entre temas só depois de aprovada a matriz de materialidade
(documento-base §4.3). **Hoje: "não avaliado"** para todos os temas — nenhum indicador de
exposição tem dado comparável (E27, E38 exigem avaliação geoespacial; S33 só Planet Fitness).

## 10. Ratings externos

Exibidos como **referências independentes**, cada um com provedor, data, escala e o que
mede (ex.: o ESG Risk Rating da Sustainalytics mede risco não gerenciado = exposição menos
gestão, por subindústria; menor é melhor). Sem média, sem conversão para a escala SEIB, sem
uso como insumo. Divergência entre ratings e SEIB é analisada qualitativamente.

## 11. O que impede cada resultado hoje (dados do Ciclo 1, exercício 2025)

| Resultado | Impedimento |
|---|---|
| Pilar E | Só E02 com ≥ 4 pares; E05 com 3 (TGG publica % da eletricidade); E16 sem perímetro comum; água, resíduos e circularidade sem divulgação dos pares |
| Pilar S | Só S08 ranqueável; S02 com 3; S06 com 2 (razões por categoria); nenhum par publica TRIR comparável nem dias perdidos; NPS só da Smart Fit |
| Pilar G | G01 e G03 ranqueáveis; G07 empata; G05 e G09 sem contagens transcritas (lacuna de coleta, não de divulgação) |
| ESG consolidado | Nenhum pilar ≥ 50%; pesos sem base de materialidade aprovada |
| DDQ | Calculável; consistência (K) não avaliada |
| Risk & Controversy | Cobertura de fontes desigual; sem nota por desenho |
| FMS / IMS | Sem dado de exposição comparável; matriz de materialidade não aprovada |

## 12. Mudanças em relação à v0.1

1. S17 (TRIR) passa a preferido do grupo de frequência de acidentes; S16 (LTIFR) vira
   alternativa exibida — motivo: SASB SV-LF-320a.1 usa TRIR.
2. Regras de publicação ≥4 / =3 / <3 (U) substituem o mínimo único de 4.
3. Taxonomia de seis categorias de ausência e camada de proxies com ID próprio.
4. E33, S22, S39, G16, G34 passam ao painel de risco como catálogo; escala ordinal de
   gravidade proposta.
5. Classes renomeadas (`exposure`, `disclosure`, `risk_event`, nova `auxiliary` para
   numeradores E11–E13 e S27); elegibilidade explícita (`materiality_input`, `not_scored`).
6. Mantidos com justificativa: E22, E34, S18, G09 como pontuáveis (lacuna é de dado);
   E16 preferido a E15; S35 no painel de risco (candidato ao pilar S).
