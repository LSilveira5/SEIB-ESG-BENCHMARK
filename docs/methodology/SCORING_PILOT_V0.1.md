# Metodologia mínima do piloto de scoring — v0.1 (PRELIMINAR)

- **Estado:** proposta do `esg-specialist`, 2026-11-16. Toda regra abaixo é **hipótese do
  piloto (H)**, sem aprovação do usuário. Resultados gerados com ela levam o rótulo
  "Ranking ESG preliminar — SEIB v0.1, não validado".
- **Entradas:** papéis em [`config/scoring/indicator_roles_v0.1.yaml`](../../config/scoring/indicator_roles_v0.1.yaml);
  observações Silver de [`01_DATA_CONTRACT_V1.md`](../phase-2/01_DATA_CONTRACT_V1.md);
  base: [`SEIB_Proposta_Metodologica_v1.0.md`](original/SEIB_Proposta_Metodologica_v1.0.md) §3.1, §6–§8.
- **Fora do escopo:** FMS e IMS (exibidos como "não avaliado"), penalização
  `SEIB Adjusted = Core × (1 − C)` (C não calibrado), rubricas qualitativas 0–100.
- **Saídas obrigatórias, sempre separadas:** Environmental · Social · Governance ·
  ESG Performance · Disclosure & Data Quality · Risk & Controversy · Indicator Coverage ·
  FMS (não avaliado) · IMS (não avaliado). Nenhuma delas multiplica ou corrige outra.

Todos os parâmetros numéricos citados aqui (limiares, pesos, mapas) devem viver num
arquivo de configuração versionado do motor (sugestão: `config/scoring/pilot_v0.1.yaml`,
a criar pelo `architect`/`data-engineer`), e cada resultado registra a versão usada.

## 1. Normalização para grupo de pares pequeno (n ≤ 7)

- **H1.1 Conjunto de referência.** Normalizam: `smartfit`, `basic-fit`, `planet-fitness`,
  `the-gym-group`, `sats`, `viva-leisure`. `life-time` (modelo premium) é posicionada
  **contra** esse conjunto, sem alterar as notas dos demais. Configurável.
- **H1.2 Valor elegível.** Só entra valor vigente, não rejeitado, de natureza `reported`,
  `ai_extracted` ou `calculated` (com transformação registrada), que passe o §6.
  `estimated` e qualquer imputação **não entram** na v0.1. Ausente não é zero: a empresa
  fica sem nota naquele indicador.
- **H1.3 Mínimo de pares.** Um indicador só é normalizado num exercício se ≥ 4 empresas do
  conjunto de referência tiverem valor elegível e comparável; abaixo disso ninguém recebe
  nota nele ("comparação insuficiente"), mas os valores brutos continuam exibidos.
- **H1.4 Método (quantitativo).** Percentil por posto médio:
  `nota = 100 × (posto − 1) / (n − 1)`, com posto ascendente na direção favorável
  (`polarity`). Empates recebem a média dos postos. Se todos empatam, o indicador não
  discrimina e é retirado daquele exercício. Fora do conjunto (Life Time): posição por
  interpolação linear entre os postos vizinhos, limitada a [0, 100].
  - Transformação prévia declarada: S06 usa `|gap|` (CSV: "mais próximo de zero").
  - Alternativas consideradas: min–max (sensível a um único outlier com n = 4–6); z-score
    (média e desvio instáveis com n pequeno); limiares absolutos (inexistentes e não
    aprovados para o setor). O posto médio foi escolhido por robustez; seu custo é
    exagerar diferenças pequenas — por isso o valor bruto e a distância ao melhor par são
    exibidos ao lado de cada nota.
- **H1.5 Boolean e categórico.** Não são relativizados: mapa fixo configurável
  (G07: separado = 100, acumulado = 0; G22: nenhuma = 0, limitada = 50, razoável = 100).
- **H1.6 Ressalva obrigatória na saída.** Posição relativa entre sete academias **não é
  nível absoluto de sustentabilidade** (documento-base §7.1); a melhor do grupo pode estar
  longe de um patamar adequado.

## 2. Agregação por pilar

- **H2.1 Unidade de agregação.** Só indicadores `pilot_use: pillar_score`. Cada
  `overlap_group` conta uma vez (pelo `preferred_in_group`); indicador sem grupo é unidade
  própria. Membro não preferido **não substitui** o preferido ausente (cada empresa seria
  medida por régua diferente).
- **H2.2 Pesos.** Peso igual por tema (coluna "Subcategoria" do CSV) dentro do pilar e,
  dentro do tema, igual por unidade. Justificativa: impede que temas com mais indicadores
  dominem e não iguala automaticamente os 120. Não é julgamento de materialidade — essa
  ponderação depende da matriz de materialidade (§4.3), ainda não construída. Temas
  pontuáveis na v0.1:
  - E: Energia (E02, E05) · Clima (E16) · Água (E22) · Resíduos (E30, E31, E34).
  - S: Trabalhadores (S02, S06) · Saúde e segurança (S16, S18) · Clientes (S30).
  - G: Conselho (G01, G05, G07, G09). Compliance e integridade vão a Risk & Controversy.
- **H2.3 Renormalização.** Nota do pilar = média ponderada só sobre unidades com nota,
  pesos reescalados para somar 1. Exibir sempre a **cobertura ponderada** (soma dos pesos
  originais disponíveis) e quais unidades faltaram.
- **H2.4 Limiar.** O pilar só recebe nota se cobertura ponderada ≥ 50% **e** ≥ 2 unidades
  com nota; caso contrário, estado "insuficiente" (sem número).

## 3. ESG Performance

- **H3.1** `ESG Performance = 0,30 E + 0,35 S + 0,35 G` (pesos-hipótese do documento-base
  §7.4, configuráveis, a testar com sensibilidade, ex.: ±10 p.p. e pesos iguais).
- **H3.2 Pilar ausente.** Se qualquer pilar estiver "insuficiente", **não há consolidação**
  (exibir "insuficiente — pilar X"). Alternativa considerada e não adotada por padrão:
  renormalizar sobre os pilares disponíveis com marca — muda o significado da nota.
  Configurável (`missing_pillar_policy: no_consolidation | renormalize_flagged`).
- **H3.3 Ranking.** Ordena só empresas com ESG Performance consolidado; diferenças menores
  que a sensibilidade observada são exibidas como empate técnico. Alertas críticos (§5)
  aparecem ao lado da posição e exigem revisão humana antes de qualquer divulgação.

## 4. Disclosure & Data Quality (DDQ)

Mede o que foi divulgado e com que confiabilidade; **não** entra no desempenho e **não** o
multiplica (§8). Aqui a ausência de divulgação pesa, porque é exatamente o que se mede.
Componentes por empresa × exercício, pesos-hipótese de §8:

| Comp. | Peso | Cálculo observável a partir das observações |
|---|---|---|
| R rastreabilidade | 0,30 | % de observações elegíveis com evidência localizada (página/tabela) × fator de verificação (confirmada por humano = 1; não verificada = 0,5; hipótese) |
| C cobertura | 0,25 | % dos indicadores prioritários do protocolo de coleta (§2) com status `confirmed` |
| A asseguração | 0,20 | mapa de G22 (nenhuma 0 · limitada 50 · razoável 100), escalado pela fração das métricas asseguradas quando divulgada |
| T tempestividade | 0,15 | dias entre fim do exercício e publicação do relatório ESG (G21): ≤ 120 d = 100, linear até 365 d = 0; sem relatório = 0 |
| K consistência | 0,10 | **não avaliado** na v0.1 (exige reapresentações/cross-source); peso redistribuído e sinalizado |

- **H4.1** Classe de evidência A–E (§8) exibida como distribuição, não somada à nota.
- **H4.2** E09, E18, E25 e G23 aparecem no painel DDQ sem peso (evita duplicar C).
- **H4.3** `ai_extracted` não verificado conta como dado de menor confiança, nunca como
  verificado (CLAUDE.md, regra 5).

## 5. Risk & Controversy

- **H5.1 Base disponível.** Só indicadores de evento **autodeclarados** (`risk_score`):
  E39, S15, S21, S35, S36, G11, G12, G18, G19, G20, G29, G30, deduplicados por Event ID
  (grupos `sanctions_fines`, `integrity_events`, `data_privacy_events`, `audit_reporting`).
- **H5.2 Por que é fraco.** Viés de autodeclaração: a empresa escolhe o que relata e com
  que definição; quem divulga mais parece pior; "zero divulgado" não é "zero ocorrido". Sem
  base externa (reguladores, tribunais, imprensa, §6), não existe nota de risco.
- **H5.3 Saída.** Estado geral **"não avaliado — base de controvérsias inexistente"**, com
  um painel de eventos autodeclarados por categoria e **alertas críticos**: S15 > 0;
  G19 diferente de "sem modificação"; G20 material; G11/G18 com caso confirmado. Alerta
  crítico não é compensado por desempenho (§3.1, não compensação) e não aplica teto
  automático na v0.1: aciona revisão humana.

## 6. Regras de comparabilidade (excluem o valor da comparação, nunca da base)

- **H6.1 Perímetro.** Absolutos nunca se comparam entre empresas. Intensidades só se
  numerador e denominador têm o mesmo perímetro declarado; `unstated` ou `partial:*` sem
  denominador correspondente → excluído. Redes muito franqueadas (Planet Fitness) costumam
  reportar só operações próprias: comparar a intensidade das próprias, com marca.
- **H6.2 Base.** Valores com `basis` diferente não se comparam (location vs. market-based;
  bruto vs. ajustado em S06; LTIFR por 200 mil vs. 1 milhão de horas só após conversão de
  escala registrada).
- **H6.3 Período.** Exercício de comparação Y = exercícios cujo `period_end` cai no ano Y.
  Defasagem > 3 meses em relação a 31/dez (Viva Leisure, fim em junho) → valor comparado
  com marca "exercício defasado"; > 6 meses → excluído.
- **H6.4 Moeda.** Sem conversão cambial no piloto: indicadores monetários não se comparam
  (por isso E15 está excluído).
- **H6.5 Definição.** `comparability_flags` que indiquem definição distinta da do
  dicionário (ex.: aluno ativo, independência do conselho) → excluído, salvo se a flag for
  só informativa; a decisão fica registrada por observação.
- **H6.6 Reapresentação.** Usa a versão vigente; a anterior é preservada e exibida.

## 7. Perguntas metodológicas para o usuário

1. Aceita o posto médio (H1.4) com n mínimo = 4, ou prefere min–max/limiares?
2. Life Time fica fora do conjunto de referência (H1.1)?
3. Pesos iguais por tema (H2.2) até existir matriz de materialidade? Clima e Água devem
   ter o mesmo peso para academias?
4. Limiar de pilar 50% + 2 unidades (H2.4) e não consolidação com pilar ausente (H3.2)?
5. Processos de E/S (coberturas de gestão, metas) ficam fora do pilar na v0.1, mas estrutura
   de conselho (G01, G05, G07, G09) entra: aceita essa assimetria, ou quer um subíndice
   separado de "gestão/processo" (fórmula Qj, §7.3)?
6. Representação feminina (S08, G03): manter excluída ou pontuar por distância da paridade?
7. Representantes dos grupos: E02 (por academia) vs. E04 (por m²); S02 vs. S03; S16 vs. S17.
8. Valores `ai_extracted` não verificados podem compor o ranking preliminar ou exige-se
   verificação humana (`verification_event`) antes?
9. Controvérsias: autorizar uma base externa (fontes do §6) para sair de "não avaliado"?
10. Pesos 30/35/35 mantidos para o primeiro ranking, com análise de sensibilidade?

## 8. Decisões posteriores (2026-11-16)

Registradas pelo `architect`; as do usuário prevalecem sobre as hipóteses acima.

- **Usuário:** valores `ai_extracted` não verificados entram no ranking preliminar,
  marcados (responde à pergunta 8). S08 e G03 pontuam como proporção até 50% — acima da
  paridade não acrescenta nota (pergunta 6). Pesos 30/35/35 mantidos, com sensibilidade
  (pergunta 10).
- **Architect, hipóteses do piloto:** H6.3b — fotografia de governança ou de pessoal
  publicada em documento que relata o exercício Y é atribuída a Y se a data-base cai até
  6 meses depois do fim do exercício, com marca. Mapas fixos adicionais: G05
  `full_attendance` = 100; G21 `published`/`not_published` (só DDQ). `ratio` aceita vários
  numeradores do mesmo perímetro e período (E16 = Escopo 1 + Escopo 2 location-based).
- **Cenário exploratório:** o resultado oficial mantém o mínimo de 4 pares. Um cenário
  com mínimo de 3 é exibido ao lado, rotulado como exploratório, porque na primeira
  harmonização só S08 e G07 atingiram 4 pares e nenhum pilar recebeu nota.
- **Grupo B3:** comparado apenas em indicadores deriváveis de forma uniforme do FRE
  estruturado (G01, G03, G07, S08), como "Governança (conselho) — parcial", sem ESG
  Performance consolidado.

