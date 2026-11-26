# Decisões do architect — Ciclo 4 (versão candidata v0.9)

Data: 2026-11-18. Motor `seib.scoring@0.9.0`, `config/scoring/pilot_v0.9.yaml`. Saída candidata
em `exports/ciclo4_candidato/`. Resultado **preliminar**; a publicada segue sendo a v0.8.1 em
`exports/ciclo2/` até a auditoria desta candidata. Nada commitado (último commit `01cf607`).

## 1. O que mudou e o que não mudou

- **Nenhuma regra de método mudou.** Os parâmetros de `method_v03` da v0.9 são os da v0.8, salvo
  as marcas de apresentação, a lista de cenários e o arquivo de rubricas (v0.5 = v0.4 + uma
  exclusão de critério). Há teste para isso (`tests/test_scoring_v09.py`).
- **As notas mudam por dois dados novos** (AD-17 e AD-18). Sem eles (cenários C27 e C28
  juntos), a v0.9 reproduz as notas da v0.8.1; conferido antes da entrada dos lotes novos:
  0 diferenças em pilares, ESG e rankings.
- A configuração auditada (`pilot_v0.8.yaml`, `rubrics_v0.4.yaml`, `harmonized_inputs_v0.8.yaml`,
  `derivations_esg_v1.yaml`) não foi editada; tudo entrou em arquivos novos (Z-9).

## 2. Decisões

### AD-17 — SATS, remuneração ligada a ESG (G27): nível 1 em 2024 e 2025

O relatório de remuneração da SATS (lido neste ciclo, p.6) diz que as metas individuais do bônus
são "partly linked to some of our ESG targets" (número de treinos, QALYs, eNPS), sem peso nem
meta por indicador. O relatório anual do mesmo exercício declara que não há integração de
sustentabilidade na remuneração variável (GOV-3). Os dois textos são da própria empresa.

Decisão: vale o documento específico de remuneração. A declaração do relatório anual sai da
derivação (`criterion_exclusions`, `rubrics_v0.5.yaml`) e a SATS passa de nível 0 a nível 1
("elemento ESG não mensurável"). É a mesma leitura aplicada à The Gym Group, cujo engajamento
de empregados conta. Efeito: Governança da SATS 46,24 → 54,57 (2025) e 45,23 → 54,74 (2024).
Cenário C27 mostra a leitura contrária (nível 0).

Ressalva: é leitura de fronteira entre dois documentos que se contradizem; não houve segunda
leitura independente do relatório de remuneração.

### AD-18 — Rotatividade da The Gym Group em 2025 (S02): 40,04%, estimada

A empresa publica contratações (954) e os quadros de início e fim de ano (1.851 e 2.003), mas
não as saídas. Pela identidade de estoque, saídas = 1.851 + 954 − 2.003 = 802; 802 ÷ 2.003 =
40,04%. Regra `DRV-S02-TGG-2025-ROLLFWD` em `config/derivations_esg_v2.yaml`, natureza
`estimated`, com linhagem em Silver.

Efeito: a rotatividade passa a ter quatro empresas em 2025 (SATS 23,3%; The Gym Group 40,0%;
Smart Fit 41,0%; Basic-Fit 47,4%) e deixa de ser indicador de três pares. A The Gym Group
ganha um segundo indicador social quantitativo e permanece no ranking principal mesmo sem
"mulheres na liderança" (C17) e sem o canal de denúncia (C25). Cenário C28 mostra a nota sem
a estimativa.

Ressalvas: supõe que não houve transferência de pessoal por aquisição; as contratações incluem
temporários; a faixa é 40,0% a 41,7% conforme o denominador, e por isso **a ordem entre The Gym
Group e Smart Fit nesse indicador não é robusta**. A Smart Fit cobre só o Brasil.

### Não adotadas (ficam como proposta ao usuário)

- **Mulheres no quadro total (S07) pontuado por distância à paridade.** Há dado homogêneo das
  seis empresas (Basic-Fit 48,4%; Planet Fitness 42,9%; Smart Fit 41,4% ou 43,6%; The Gym Group
  33,1%; Viva 70,0%; SATS 70,4%), mas o dicionário do SEIB diz "sem meta universal" e a nota
  premiaria a composição ocupacional do país, não a gestão. É mudança de método.
- **Diferença salarial de gênero (S06).** Recorte homogêneo só com Basic-Fit 2,9%, The Gym
  Group 9,4% e Viva 0,7% (a Viva bloqueada pela regra de período). A SATS publica razões por
  subgrupo, sem conversão defensável. A Smart Fit só publicou os dois relatórios de
  estabelecimento já lidos. Segue só como dado.
- **Treinamento (S10), avaliação de desempenho (S12) e acidentes (S17).** Definições
  incompatíveis; pontuar premiaria o sub-registro. Seguem só como dado.
- **Planet Fitness, treinamento de ética 2024 (G13, Z-5).** Perímetro corrigido em Silver para
  operações próprias. O relatório não diz literalmente que esse perímetro é o quadro inteiro da
  empresa, então o nível 2 não foi atribuído.
- **G39, cargo responsável e periodicidade anual (Z-3).** Regra não decidida; cenário C26
  publicado. Nenhuma posição muda.

## 3. Achados da reauditoria da v0.8.1

| Achado | Situação |
|---|---|
| Z-1 evento do SBTi | corrigido (novo evento em Silver) |
| Z-2 decisões pendentes | manifesto, RANKING e dashboard listam as seis pendências |
| Z-3 G39 assimétrico | cenário C26; regra pendente |
| Z-4 S23 sem cenário | cenário C25; decisão de peso pendente do usuário |
| Z-5 perímetro Planet Fitness | corrigido em Silver; nível inalterado (ver acima) |
| Z-6 marca de piso não verificado | implementada (célula e nota ESG "condicional") |
| Z-7 marca de declaração de ausência | implementada |
| Z-8 textos do dashboard | corrigidos; faixa de estabilidade "com as mesmas empresas" |
| Z-9 configuração sem versão | arquivos novos v0.9 |
| Z-10 imprecisões do relatório | corrigidas |
| Z-11 Basic-Fit com políticas não lidas | aberto: os PDFs não têm texto e OCR exige nova dependência |
| Z-12 rejeitadas como "confirmed" | corrigido (`rejected_observation`) |
| Z-13 empate no cenário sem S08 | exibido |

## 4. Resultado da candidata (2025)

| Posição | Empresa | ESG | Ambiental | Social | Governança | v0.8.1 |
|---|---|---|---|---|---|---|
| 1 (empate técnico) | The Gym Group | 52,86 | 68,75 | 35,42 | 56,68 | 49,21 |
| 2 (empate técnico) | SATS | 52,22 | 52,08 | 50,00 | 54,57 | 49,31 |
| 3 | Basic-Fit | 35,52 | 47,92 | 12,50 | 47,90 | 35,52 |
| 4 | Smart Fit | 24,45 | 39,58 | 24,98 | 10,94 | 25,91 |

ESG parcial: Viva Leisure 26,94 (S+G); Planet Fitness 26,42 (E+G). 2024: Basic-Fit 52,97 e SATS
50,82 em empate técnico; demais parciais.

Estabilidade em 2025: em 24 dos 29 cenários o ranking principal tem as mesmas quatro empresas;
neles a Smart Fit é 4ª em todos, a Basic-Fit 2ª–3ª, SATS 1ª–2ª e The Gym Group 1ª–3ª.

## 5. Pendências

- Decisões do usuário: S08 indicativo; ranking de três pilares; piso legal global; peso do S23;
  G01 da SATS em 7 de 7; proposta do S07.
- Pisos legais não verificados (22 de 42): exigem os textos legais entregues pelo usuário.
- Documentos não obtidos: políticas da Basic-Fit (sem texto), código de fornecedores da Planet
  Fitness, política de fornecedores e regimento do comitê de auditoria da Smart Fit, políticas
  de 2024 da Viva.
- Segunda leitura dos níveis ≥ 2 de 2024 e do relatório de remuneração da SATS.
- Regra de período para exercícios não civis (Viva, WGEA) — destravaria o S06 de 2024.

## 6. Versão v0.10 — duas regras decididas pelo usuário (2026-11-18)

Arquivo novo `config/scoring/pilot_v0.10.yaml` (a v0.9 não foi editada), motor `0.10.0`, saída
em `exports/ciclo4_v010/`. São as únicas diferenças de regra em relação à v0.9 (há teste).

### DU-1 — Pesos ESG 25 / 40 / 35 (Ambiental / Social / Governança)

Antes 30 / 35 / 35. Cenário C29 mostra a nota com os pesos antigos. Ressalvas registradas pelo
architect: o Social é o pilar com dados mais frágeis (nenhuma nota social é plena), e os pesos
foram escolhidos depois de os resultados serem conhecidos; a justificativa a apresentar é de
materialidade do setor (serviço intensivo em pessoas), não de resultado.

### DU-2 — Valor-limite com posição robusta não conta como "fraco" na confiança

Um valor-limite cuja marca declara que a posição da empresa foi testada nos dois extremos e não
muda deixa de contar como classe fraca (`confidence.robust_limit_markers: ["posição robusta"]`).
Não altera nenhuma nota; altera só o grau de confiança. Vale para as seis empresas. Hoje alcança
uma célula por ano: energia por academia da Smart Fit (extremos 228,6 e 304,8 MWh em 2025). A
energia renovável da Smart Fit segue fraca (posição não demonstrada como robusta), assim como
emissões por aluno. Cenário C30 mostra a regra antiga.

Efeito: Ambiental da Smart Fit em 2025 passa de confiança baixa a média (parcela fraca 75% →
50%), e a nota ESG dela também.

### Resultado da v0.10 (2025)

| Posição | Empresa | ESG | Confiança | v0.9 |
|---|---|---|---|---|
| 1 (empate técnico) | SATS | 52,12 | média | 52,22 |
| 2 (empate técnico) | The Gym Group | 51,19 | média | 52,86 |
| 3 | Basic-Fit | 33,74 | média | 35,52 |
| 4 | Smart Fit | 23,72 | média | 24,45 (baixa) |

ESG parcial: Planet Fitness 28,61 (E+G); Viva Leisure 25,69 (S+G). 2024: SATS 51,87 e Basic-Fit
48,59 em empate técnico (ordem invertida em relação à v0.9, dentro do empate).

Estabilidade em 2025 (antes das correções da auditoria; o número final está na seção 7): em 26 dos 31 cenários o ranking principal tinha as mesmas quatro empresas;
neles Smart Fit é 4ª e Basic-Fit 3ª em todos, e SATS e The Gym Group alternam entre 1ª e 2ª.

### Inventário de GEE da Smart Fit (Registro Público de Emissões, FGV)

Arquivo entregue pelo usuário em 2026-11-18. Não traz consumo de energia nem de combustíveis;
confirma verificação por terceiro (ABNT, confiança razoável) e declara "não relatado" para
compra e autoprodução de energia renovável. A registrar em Silver depois da auditoria.

Restrição registrada: o CFA Research Challenge não permite contato com a empresa; lacunas de
dado só se resolvem por fonte pública.

## 7. Correções da auditoria da v0.9 aplicadas na v0.10

Relatório: `docs/audits/2026-11-18-auditoria-v0.9-ciclo-4.md` (v0.9 validada na aritmética;
quatro achados importantes).

### AD-19 — Rotatividade da Smart Fit no perímetro de grupo (V9-2)

O formulário de referência publica a taxa do grupo, na mesma definição da plataforma (saídas ÷
quadro de fim de período): 46% em 2024 e 45% em 2025. A v0.7 tinha trocado esse valor por um
derivado só do Brasil (42,4% e 41,0%). A v0.10 volta ao valor de grupo, que casa com o
perímetro das demais empresas. Com 45%, a ordem com a The Gym Group (40,0% a 41,7%) passa a ser
robusta. Nenhuma nota muda: a Smart Fit continua em 3º de 4 nesse indicador.

### AD-17 — alternativa omitida (V9-3)

Pelas regras vigentes, dois critérios contraditórios deixariam a célula "em conflito, sem
nível". Essa saída é a mais favorável à SATS (na v0.9: 54,70 em 2025 e 53,83 em 2024, 1ª nos
dois anos, em empate técnico). O nível 1 da AD-17 é intermediário entre ela e o nível 0 (C27).
A AD-17 e a AD-18 passaram a constar de `pending_user_approval`.

### Marcas (V9-4, V9-5)

Toda nota ESG que usa rubricas é condicional aos pisos legais não verificados (piso global); no
cenário C21, sem essas rubricas, o ranking se reordena. A nota ESG que usa estimativa traz a
marca "USA ESTIMATIVA" (The Gym Group em 2025: energia renovável e rotatividade).

### Estado da v0.10 depois das correções (2025)

Notas iguais às da seção 6. Estabilidade: em 27 dos 32 cenários o ranking principal tem as
mesmas quatro empresas; neles Smart Fit é 4ª e Basic-Fit 3ª em todos; SATS e The Gym Group
alternam entre 1ª e 2ª.

### Registro das decisões do usuário (para a auditoria)

- DU-1 e DU-2 foram dadas numa única mensagem do usuário em 2026-11-18, depois de ele ter visto
  o resultado da candidata v0.9 e a explicação da confiança baixa da Smart Fit. Texto: "opcao 2
  é o melhor, pra facilitar isso vamos tambem mudar o peso do ESG para 25 40 35". "Opção 2" era a
  proposta do architect de não contar como fraco o limite com posição robusta.
- Os pesos foram, portanto, escolhidos **depois** de os resultados serem conhecidos. O efeito na
  empresa focal é negativo (24,45 → 23,72).

## 8. Versão v0.11 — fechamento (2026-11-18)

Arquivo novo `config/scoring/pilot_v0.11.yaml` (a v0.10 auditada não foi editada); mesmo motor
`0.10.0`. Publicada em `exports/ciclo2/` (v0.10 arquivada em `_v0.10/`, v0.8.1 em `_v0.8.1/`).
**Nenhuma nota mudou em relação à v0.10 auditada** (0 diferenças em pilares e ESG; há teste).
A v0.11 não passou por auditoria própria: as diferenças são as três abaixo.

### Decisões de método delegadas pelo usuário

Em 2026-11-18 o usuário escreveu: "sobre os metodos, deixo que voce decida, desde que saia o
resultado na tabela". O architect manteve todas como estavam aplicadas; cada uma tem o cenário
contrário publicado na aba de sensibilidade.

| Decisão | Mantida como | Cenário contrário |
|---|---|---|
| Mulheres na liderança (S08) | nota indicativa, apesar de definições não homogêneas | C17 |
| Ranking principal | só empresas com os três pilares | C20 |
| Piso legal | global: obrigação de ter ou fazer em qualquer das seis jurisdições não pontua | C21, C21b |
| Canal de denúncia (S23) | rubrica com o peso do tema inteiro (metade do Social) | C25 |
| Conselho da SATS (G01) | 7 de 7 independentes | C10 |
| Bônus da SATS (G27, AD-17) | nível 1, pelo relatório de remuneração | C27 |
| Rotatividade da The Gym Group (AD-18) | estimativa conta como 4º par | C28 |
| Segurança (S16 → S17) | S17 como preferido; sem efeito, nenhum dos dois tem pares | — |

`pending_user_approval` ficou vazio. O que segue aberto não é decisão de método: são os pisos
legais não verificados e os documentos não obtidos.

### Pesos 25 / 40 / 35

O usuário informou que os pesos se baseiam nos pesos de pilar da MSCI. **O architect não
conferiu esses pesos:** o mapa de materialidade da MSCI (ESG Industry Materiality Map) exige
cadastro, que não foi feito. A citação exata (sub-setor GICS, data e pesos) precisa ser
fornecida pela equipe antes de ir à banca. A ressalva de que os pesos foram definidos depois
dos primeiros resultados continua valendo e está nas saídas.

### Limite robusto, duas grafias (V10-2)

`robust_limit_markers` passou a aceitar "Posição robusta". A regra agora alcança também as
emissões por aluno de 2025 da Basic-Fit e da Smart Fit, cujas posições foram testadas nos
extremos (doc 05 da fase 2.1, §3.1). Efeito: o Ambiental da Smart Fit em 2025 passa de
confiança média a alta; a nota ESG dela continua em confiança média, limitada pelo Social.

### Inventário de GEE da Smart Fit (lote .c15)

Registrado em Silver (documento + 5 observações, fonte nova `fgv-registro-publico-emissoes`).
Confirma que o Escopo 2 é pela abordagem de localização — a ressalva "método não declarado"
saiu da tabela harmonizada v0.11 — e que o inventário foi verificado pela ABNT com nível de
confiança razoável. Não traz consumo de energia nem de combustíveis.

## 9. Versões v0.12 e v0.13 — pisos legais conferidos (2026-11-18)

O usuário entregou os textos legais (data/raw/legal/). O agente de pesquisa conferiu as 22 células
que estavam sem verificação (`docs/phase-4/07_PISOS_LEGAIS_V02.md`), o auditor independente revisou
(`docs/audits/2026-11-18-auditoria-v0.12-pisos-legais.md`) e as correções entraram em
`legal_floors_v0.3.yaml` e `v0.4.yaml`, `rubrics_v0.7.yaml` e `pilot_v0.13.yaml` (arquivos novos; os
anteriores foram preservados). A v0.13 está publicada em `exports/ciclo2/` (v0.11 arquivada em `_v0.11/`).

- **Nenhuma nota mudou** (0 diferenças em pilares, ESG, confiança e rankings em relação à v0.11).
- **Nenhum critério virou obrigação de ter ou fazer.** Os textos exigem divulgar, ou cumprir ou
  explicar. Caso de fronteira decidido: o Regulamento do Novo Mercado (arts. 22 e 34) não é piso para
  a supervisão de ESG pelo conselho.
- **Contagem:** 28 confirmados, 9 corrigidos, 5 sem verificação (de 42). Os cinco são de rubricas que
  não pontuam em 2025: treinamento em ética (EUA, Austrália), metas ESG (EUA, Países Baixos) e
  critérios para fornecedores (EUA).
- **Marca de nota condicional:** saiu de todas as notas de 2025. Em 2024 continua, porque a rubrica de
  fornecedores pontua naquele ano e o piso dos EUA não foi conferido.
- **Semântica mantida:** "confirmado" vale só quando a afirmação inteira foi conferida em texto
  primário. Por isso o piso de remuneração do Reino Unido ficou sem verificação até chegar a redação
  revista do Schedule 8 (os dois primeiros arquivos eram a redação original de 2008).

Ressalvas: a leitura da redação revista do Schedule 8 (G27 Reino Unido) foi feita pelo architect, sem
segunda leitura independente; a v0.13 não teve auditoria própria; textos britânicos são consolidações
de 2026, a regra climática dos EUA é atestada por uma proposta de revogação (não por ato final) e o
Corporations Act australiano é a compilação de 2019; aplicabilidade por porte ou segmento não conferida.

Relatórios: por decisão do usuário, o relatório final e a seção do CFA citam só os 13 indicadores que
entraram no motor e contaram para as notas dos pares.

## 10. Auditoria final da v0.13 e encerramento (2026-11-18)

Relatório: `docs/audits/2026-11-18-auditoria-final-v0.13.md`. Notas, posições e saídas da v0.13 corretas,
reproduzíveis e idênticas às da v0.10 auditada. Dois achados importantes e doze menores, todos de texto ou registro.

Correções a registros anteriores deste documento:

- §8, "limite robusto, duas grafias": a regra **não** alcança as emissões por aluno da Basic-Fit em 2025; uma das duas
  marcas de limite dessa célula não traz o texto "posição robusta". Só a célula da Smart Fit mudou de classe. Sem efeito
  em nota nem em confiança (o Ambiental da Basic-Fit já era alto).
- §9, "a leitura do Schedule 8 foi feita só pelo architect": o auditor final fez a segunda leitura e confirmou.

Tratado nesta entrega: afirmações de auditoria na seção do CFA (VF-01), proveniência do G27 Reino Unido no doc 07 e no
registry (VF-02), redação do relatório final e da seção do CFA (VF-05 a VF-10, VF-12 a VF-14).

Fica para uma versão futura de configuração, porque exige arquivo novo: ressalvas contraditórias na célula de emissões
da Smart Fit (VF-04), marca de limite robusto da Basic-Fit (VF-03), cabeçalhos dos arquivos de pisos legais (VF-11) e
ordenação determinística de duas linhas do ranking detalhado (VF-14).

## 11. Retorno do grupo e v0.14 (2026-11-19)

Origem: retorno escrito do grupo, que comparou a nota do SEIB com uma análise absoluta própria, mais dois
arquivos entregues pelo usuário: relatório de corretora de 2023 (material restrito, não versionado) e
Formulário de Referência 2026 da Smart Fit, versão 8. A cópia entregue nesta data (sha256 `5af003e5…e057e`,
16.777.216 bytes) estava truncada e foi descartada; os fatos citados foram conferidos na cópia íntegra do mesmo
formulário já registrada em Silver (`data/restricted/user-provided/c1/c165c3a4…a55c.pdf`), nas mesmas passagens.
O relatório da corretora está em `data/restricted/user-provided/` (material de corretora, termos de
uso não lidos); nenhum é versionado e **não** foram ingeridos em Silver: nenhuma observação foi criada, alterada ou rejeitada.
O usuário aprovou as correções de dado e de texto e, em princípio, a inclusão de estrutura acionária.

Conferência, ponto a ponto:

1. **Pesos.** 25/40/35 é julgamento da equipe. A atribuição a um provedor comercial de ratings (registrada em §8,
   no relatório final e no comentário de `pilot_v0.10` a `v0.13`) estava errada e foi feita sem conferência. Peso
   oficial mantido; houve um cenário C32 com os pesos do provedor (retirado da cópia pública: dado de provedor comercial).
2. **Conselho.** O grupo propôs 9 membros, 4 independentes e 1 mulher para 2025. O Formulário de Referência
   2026 (item 7.3) mostra que essa é a composição eleita em 24/04/2026; Pedro Ripper (independente) e André
   Pezeta têm primeiro mandato nessa data. O formulário de 2026 sozinho não demonstra a composição de
   31/12/2025: ela vem do formulário ano-base 2024, versão 6, de 12/01/2026, já na base, com 8 membros, 3
   independentes e 1 mulher. O relatório de sustentabilidade de 2025 (p. 66) lista 9 nomes: esses 8 mais Edgard
   Corona. O conflito V-10 segue aberto; com 9, a independência seria 33,3%. (Correção da auditoria V14-04: a
   primeira redação deste item dizia que o relatório listava 8 nomes e sugeria que a diferença vinha da data
   de publicação; as duas afirmações estavam erradas. Entre janeiro e abril de 2026 houve três entradas e duas
   saídas.) **Decisão do architect** (método delegado pelo usuário): vale, para cada empresa, a divulgação mais
   próxima do fim do exercício. Para a Smart Fit é a de 12/01/2026; para a Planet Fitness, a do proxy de
   25/03/2026; para a Viva Leisure, 30/06/2025; para as demais, 31/12/2025. A composição de 24/04/2026 também
   seria admissível pela regra H6.3b (até seis meses), mas é mais distante; vira o cenário C34. A proposta
   feita ao usuário antes da conferência ("o certo é 9 membros") estava errada. Efeito na nota: nenhum em
   qualquer das leituras (37,5%, 33,3% ou 44,4% ficam abaixo dos 50% da The Gym Group).
3. **Emissões fugitivas.** Fora do indicador de emissões por aluno desde a v0.7 onde a parcela é publicada em
   separado, o que só acontece na Smart Fit. SATS não reporta refrigerantes; a The Gym Group rotula o Escopo 1
   como gás (exclusão suposta, hipótese registrada); a Basic-Fit **inclui** refrigerantes no número que pontua,
   marcado como limite superior. A comparação oficial é, portanto, assimétrica a favor da Smart Fit em relação
   à Basic-Fit (auditoria V14-01). Cenário C33: só a Smart Fit com o Escopo 1
   inteiro, 15,27 kg por aluno. É um teste de um lado só e está rotulado assim.
4. **Controle acionário.** O acordo entre os acionistas controladores terminou em 23/02/2026 (item 1.13) e o
   formulário declara que não há controlador. Em 31/12/2025 havia. Contexto no texto do CFA, sem nota.
5. **Estrutura acionária na Governança.** Não implementada. O indicador do catálogo (concentração acionária)
   está marcado como neutro, "não pontuar com direção universal". Proposta de rubrica em ADR-0011, com status
   Proposto, à espera de decisão do usuário sobre o desenho.

Motor `0.11.0`: `cell_toggles` aceita `value_overrides` e `esg_weights`. A marca do valor trocado é
"CENÁRIO <id>: valor alternativo"; a do módulo contrafactual não muda. Configuração `pilot_v0.14.yaml`
(arquivo novo; a v0.13 não foi editada). Resultado dos cenários em 2025:

| Cenário | Smart Fit ESG | Posição | Outras |
|---|---|---|---|
| Oficial | 23,72 | 4ª | SATS 52,12; The Gym Group 51,19; Basic-Fit 33,74 |
| C33, emissões com fugitivas (teste assimétrico) | 21,64 (Ambiental 31,25) | 4ª | The Gym Group 53,27 (Ambiental 77,08), à frente da SATS (52,12), em empate |
| C34, conselho de 24/04/2026 | 23,72 | 4ª | iguais ao oficial |

Estabilidade: 35 cenários; 30 mantêm as mesmas quatro empresas; nelas a Smart Fit fica em 4º em todos.

Conferências: as cinco tabelas de nota (`rankings`, `pillar_scores`, `esg_performance`, `indicator_scores`,
`esg_partial`) são idênticas às da v0.13, linha a linha, fora as colunas de versão. Testes: 562 passed, 1
xfailed. A v0.13 publicada foi copiada para `exports/ciclo2/_v0.13` antes da publicação.

Não feito: correção da comparação com a B3 (independência com 9 membros, mulheres com 8); ingestão do
Formulário de Referência 2026 em Silver; pendências da auditoria final que pedem arquivo novo (VF-03, VF-04,
VF-11, VF-14).

## 12. Três decisões do usuário (2026-11-19)

Depois da v0.14 (commit `eb7e6cd`), o usuário respondeu às três questões em aberto:

1. **ADR-0011 (estrutura acionária):** "pode colocar como nota"; perguntado sobre o sentido, respondeu "nota do
   score". A coleta feita antes de mexer no método mostrou que, em 31/12/2025, a Smart Fit tinha o bloco mais
   concentrado das seis (21,73%, com acordo de acionistas vigente) e que direitos de voto não diferenciam as
   empresas. Informado disso, o usuário decidiu: **só contexto, fora da nota**. ADR-0011 rejeitado; nada foi
   implementado; a coleta está em `11_COLETA_ESTRUTURA_ACIONARIA.md`, não ingerida em Silver.
2. **Citação do relatório da corretora:** autorizada para uso interno. O aviso à equipe saiu da seção do CFA; a fonte secundária e a data
   continuam identificadas. Os termos de uso do relatório seguem não lidos: é um risco de licença residual,
   assumido pelo usuário. O arquivo fica em `data/restricted/` e não é redistribuído.
3. **Regras da B3:** "corrija para uma data só" e, em seguida, "se a B3 não conseguir manter em uma data só pode
   deixar como está". **Testado e não adotado.**

Teste da data única (regra B3 v0.4, `single_board_date`, motor 0.12.0): quando o total da tabela de gênero (item
7.1D) difere do total da lista de membros (item 7.3) usada na independência, usa a tabela de gênero do
formulário do ano-ref seguinte, se tiver o mesmo total; se não, a participação de mulheres fica sem valor e a
companhia sai do agregado parcial (o pilar parcial exige duas unidades com nota).

Resultado do teste, conferido pelo auditor a partir de Silver:

| | 2025 | 2024 |
|---|---|---|
| Companhias com totais diferentes | 16 | 13 |
| Passam a usar a tabela seguinte | 7 | 3 |
| Ficam sem valor e saem do agregado | 9 | 10 |
| Agregado | 49 → 40 | 48 → 38 |
| Smart Fit | 30ª de 49 → 29ª de 40 | 38ª de 48 → 31ª de 38 |

Os "17 de 49" citados antes são a marca V-9 do motor, que compara com o denominador sem "Sem resposta"; a regra
compara com o total com "Sem resposta" e encontra 16. Em 2024, das 10 companhias que saem, 7 estavam acima da
Smart Fit: o ganho de posições vem da saída delas, não de melhora.

Por que não foi adotado (auditoria `docs/audits/2026-11-19-auditoria-v0.15-b3-data-unica.md`): totais iguais não
provam mesma data (4 entidades-ano com lista idêntica em dois anos-ref e tabela de gênero diferente); há
desencontros falsos por suplentes e códigos 29/39 (1 caso claro, 2 prováveis); a saída das companhias não é
aleatória, e a posição relativa da Smart Fit em 2025 piora de 61% para 72,5% da lista. A afirmação de que "a
tabela de gênero não é atualizada" é hipótese inferida do padrão, não fato demonstrado.

Estado final: configuração publicada `pilot_v0.14.yaml` (regras B3 v0.3), motor 0.12.0. A opção
`single_board_date` existe no código e fica desligada; `b3_fre_rules_v0.4.yaml` está marcado como experimental,
não adotado; `pilot_v0.15.yaml` foi removido antes de qualquer commit. Conferido: com o motor 0.12.0 e a v0.14,
as saídas são as da v0.14. A seção do CFA cita 30ª de 49 com a ressalva das duas datas e o resultado do teste.

## 13. Fechamento das pendências menores (2026-11-19, motor 0.13.0)

Instrução do usuário: "pode fazer tudo que falta e dê o commit". O que faltava eram as pendências menores das
auditorias da v0.14 e da v0.15. A configuração publicada continua `pilot_v0.14.yaml`, sem edição.

1. **V14-08, valores alternativos de cenário (motor 0.13.0).**
   - `override_report`: para cada `value_overrides` de cenário, o motor registra o valor oficial, o valor do
     cenário e se havia célula utilizável. Sem célula, emite aviso (como a exclusão órfã) e o cenário roda igual
     ao oficial nessa célula. A lista vai para `manifest.json`, em `method_v03.scenario_value_overrides`. Na
     execução publicada: C33/E16 (6,64 → 15,27), C34/G01 (37,5 → 44,44) e C34/G03 (12,5 → 11,11), as três
     aplicadas; nenhum aviso.
   - A marca do valor trocado ("CONTRAFACTUAL" ou "CENÁRIO") passa a vir do campo `Variant.hypothetical`,
     preenchido pelo módulo contrafactual, e não do prefixo "CF" do identificador. Um teste existente do
     contrafactual, que construía a variante à mão, passou a informar `hypothetical=True`.
   - Decisão de método (architect, dentro da delegação do usuário): **um cenário não melhora a classe de suporte
     da célula**. Antes, o valor alternativo apagava as ressalvas da célula oficial. Agora a classe da ressalva
     (limite, estimativa, provisório) fica, com texto novo e sem o texto original, que pode declarar posição
     testada nos extremos, teste que não foi refeito para o valor alternativo. No contrafactual as ressalvas
     continuam saindo, porque o valor é hipotético. Efeito medido: uma única linha muda em todas as tabelas
     publicadas, a confiança do pilar Ambiental da Smart Fit no cenário C33, de "alto" para "médio". Nenhuma
     nota, nível ou posição muda, em nenhum cenário.
   - Teste de regressão dos números de C33 e C34 com a base local (pula onde não há `data/silver`).
2. **V14-09, fatos fixos no gerador do CFA.** Os fatos do texto que não saem das tabelas foram para
   `cfa_facts.yaml` (retirado da cópia pública), cada um com fonte e onde está registrado. O valor de emissões com
   vazamento e os percentuais do conselho de 2026 passaram a vir do manifest (cenários C33 e C34). O gerador
   para se os pesos do arquivo diferirem da configuração publicada. Texto gerado: idêntico ao anterior, fora a
   linha de versão.
3. **V14-06, linhagem na lista de conferência.** `gen_human_check.py` lê, só para leitura, a linhagem dos valores
   derivados no pipeline (`observation_version.transformation_id` → `transformation_input` → `evidence`). Das
   11 células sem trecho, 10 ganharam os insumos com documento, página e trecho. Resta 1: independência do
   conselho da SATS. O insumo registrado (tamanho do conselho) já aparece na célula; o que não tem trecho de
   evidência na base é a declaração de que os 7 membros são independentes, e a lista diz isso. Totais: 67 células, 162 trechos (antes 133), 100 extraídos por IA sem
   conferência (antes 80; os 20 a mais já existiam, atrás de valores derivados).
4. **V14-12.** A opção pedida já existia: `--dry-run --export-dir <pasta>` grava o Gold numa subpasta `dry-run`
   e não toca o Gold oficial. Documentado no relatório final, seção 9.
5. **V15-08 e V15-09.** Não serão corrigidos. A regra de data única foi rejeitada por método (V15-03, V15-04) e
   está desligada; corrigir rótulo e ampliar testes de uma regra que não se usa não muda nenhum resultado. Ficam
   registrados como pré-requisito caso a regra seja reaberta.

Conferido: tabelas de nota, de pilar, de ranking, de estabilidade e do contrafactual idênticas às do motor
0.12.0, fora colunas de versão. `uv run seib-registry validate`: OK. Nenhuma escrita em Silver.

Auditoria independente (`docs/audits/2026-11-19-auditoria-motor-0.13-pendencias.md`): nenhum achado crítico, um
importante e sete menores. Tratamento:

- **V16-01 (importante):** o aviso de valor alternativo sem célula não chegava ao manifest, e o teste que
  deveria provar isso passava sempre. Corrigido no motor e coberto por teste com valores órfãos injetados.
- **V16-02:** a queda de confiança do cenário C33 é **efeito da regra, não do dado**. A ressalva oficial do E16
  da Smart Fit declara posição robusta (3ª de 4 nos dois extremos), o que a tira da classe fraca. A ressalva
  mantida no cenário não carrega essa declaração, e a célula passa a contar como limite fraco. O auditor
  conferiu que o valor alternativo também seria robusto (4ª de 4 nos dois extremos). A regra fica, por ser
  conservadora e não exigir um teste de posição por cenário; o cenário C33 muda, portanto, o valor e a classe
  de suporte da célula. A marca de extração por IA passou a ser mantida no cenário.
- **V16-03:** o registro traz `cell_found`, `in_scope` e `applied`; há aviso para valor fora das entidades e
  exercícios pontuados e para cenário declarado e não executado.
- **V16-04, V16-05:** o gerador da lista de conferência para se a base não estiver disponível, usa o último
  evento de verificação, conta evidências adicionais e separa "insumo já listado" de "sem insumo".
- **V16-06:** `recorded_in` das emissões corrigido; o gerador do CFA confere as contagens do conselho de 2026
  contra o cenário C34 e o sha256 da configuração contra o manifest.
- **V16-07:** testes novos para o mecanismo da marca de posição robusta, a confiança de C33, o manifest e os
  casos de entidade e exercício errados.
- **V16-08:** `--dry-run` grava em `data/gold/*/dry-run/<versão>`; com `--data-dir` grava no Gold daquela raiz.
  `data/gold/{scoring,matrix}/0.15.0` é saída do teste não adotado e não foi apagada.

Ficam abertos, todos menores: registrar em Silver a evidência da declaração de independência da SATS; marcar
folha substituída na lista de conferência; posições ordinais fixas no texto do gerador do CFA; testes para os
dois geradores. As correções feitas depois da auditoria não foram reauditadas. Testes: 574 passed, 1 xfailed.

## 14. Teste não oficial: Planet Fitness no ranking (2026-11-19)

Pedido do usuário: verificar se documentos novos da Planet Fitness a colocam no ranking e, não colocando, rodar
um cenário com o dado dos diretores executivos.

Documentos entregues (cópias do agregador SustainabilityReports.com): relatório ESG 2025, declaração de emissões
de 2025 com revisão da KPMG, relatório ESG 2024 e relatório anual (10-K) de 2025. Os quatro documentos já
estavam registrados em Silver, em cópias anteriores; nenhum foi ingerido de novo. Nenhum publica rotatividade
de empregados nem a alta gestão por gênero. A Planet Fitness segue fora do ranking oficial: no pilar Social só
o S23 pontua, e o mínimo são duas unidades.

O único insumo de nível definido é o que já estava em Silver desde o lote .c6: 4 diretores executivos no proxy
de 09/03/2026, 1 tratada como "Ms." (versões `674f38f9…` e `a42169c7…`). A exclusão registrada em
`harmonized_inputs_v0.11.yaml` fica mantida: o gênero é deduzido do tratamento, não declarado pela empresa.

Cenário rodado, **fora da nota oficial**: cópia temporária da tabela harmonizada (v0.11, sha256 `69bcb3b5…`)
com a entrada S08 da Planet Fitness em 2025 trocada para `status: use`, `derivation: ratio`, numerador
`674f38f9…` (1 mulher), denominador `a42169c7…` (4 diretores), multiplicador 100, resultado 25%. Execução:
`uv run seib-score --dry-run --harmonized <cópia> --export-dir <pasta temporária>`, motor 0.13.0, configuração
`pilot_v0.14.yaml` sem edição. Resultado de 2025:

| Empresa | Oficial | Cenário |
|---|---|---|
| SATS | 52,12 (1ª de 4) | 52,12 (1ª de 5) |
| The Gym Group | 51,19 (2ª) | 51,69 (2ª) |
| Basic-Fit | 33,74 (3ª) | 34,74 (3ª) |
| Planet Fitness | fora (E e G: 28,62) | 31,38 (4ª); E 0,00, S 35,53, G 49,06 |
| Smart Fit | 23,72 (4ª) | 23,72 (5ª) |

Com pesos 40/30/30 a Smart Fit fica em 4º (26,61) e a Planet Fitness em 5º (25,38); com pesos iguais e com
20/40/40, a Smart Fit fica em 5º. A nota da Smart Fit não muda porque ela já tinha o menor valor em S08
(19,2%) e a Planet Fitness entra logo acima.

Ressalvas: gênero deduzido, não declarado; lista de 09/03/2026, não de 31/12/2025; só o primeiro nível da
diretoria, enquanto os pares usam alta gestão publicada; com n = 4, uma pessoa vale 25 pontos percentuais; o
Social da Planet Fitness sai com duas unidades. O cenário não foi auditado, não está em `pilot_v0.14.yaml` nem
nas saídas publicadas, e a cópia da tabela não foi versionada. Nenhuma escrita em Silver.

A declaração de emissões abre o Escopo 1 da Planet Fitness por gás: 386 de 6.712 tCO₂e são HFC, estimados por
taxa padrão de vazamento. Não foi conferido se essa abertura já está em Silver.
