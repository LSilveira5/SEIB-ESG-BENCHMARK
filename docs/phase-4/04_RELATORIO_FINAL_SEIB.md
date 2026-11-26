# SEIB — Relatório final da nota ESG da Smart Fit

Data: 2026-11-18, atualizado em 2026-11-19 (retorno do grupo, seção 12). Versão publicada:
**v0.14** (motor `seib.scoring@0.13.0`, `config/scoring/pilot_v0.14.yaml`), em `exports/ciclo2/`.
As notas são idênticas às da v0.13; a v0.14 acrescenta três cenários e corrige a origem dos pesos.
O motor 0.13.0 fecha pendências menores das auditorias sem mudar nenhuma nota (seção 12).
Uma v0.15, que punha a comparação com a B3 numa data só, foi testada e não adotada (seção 12). Resultado **preliminar**: posição
relativa entre seis redes de academias listadas, não nível absoluto de sustentabilidade.
Escopo exclusivamente ESG; nada aqui trata de valuation.

Por decisão do usuário, este relatório cita só os 13 indicadores que entraram no motor e
contaram para as notas dos pares em 2025. O que foi coletado e não pontua está no dashboard e
em `PAINEL_POR_TEMA.md`.

Documentos irmãos: decisões em
[03_DECISOES_CICLO_4.md](03_DECISOES_CICLO_4.md); auditorias em `docs/audits/`.

## 1. Resposta em uma página

| Posição 2025 | Empresa | ESG | Ambiental | Social | Governança | Confiança |
|---|---|---|---|---|---|---|
| 1 (empate técnico) | SATS | 52,12 | 52,08 | 50,00 | 54,57 | média |
| 2 (empate técnico) | The Gym Group | 51,19 | 68,75 | 35,42 | 56,68 | média |
| 3 | Basic-Fit | 33,74 | 47,92 | 12,50 | 47,90 | média |
| 4 | **Smart Fit** | **23,72** | 39,58 | 24,98 | 10,94 | média |
| fora do ranking | Planet Fitness (E+G) | 28,62 | 0,00 | sem nota | 49,06 | baixa |
| fora do ranking | Viva Leisure (S+G) | 25,70 | sem nota | 8,33 | 45,54 | baixa |

- Média do ranking principal: 40,19; mediana 42,47. A Smart Fit está 16,5 pontos abaixo da
  média das quatro (a média só dos três pares é 45,68).
- 2024: só SATS (51,87) e Basic-Fit (48,59) têm os três pilares, em empate técnico. A Smart Fit
  tem nota parcial (16,21, Social e Governança): seu primeiro inventário de emissões é de 2025
  e a energia renovável de 2024 ficou fora da nota por não ter posição robusta, o que deixou o
  Ambiental de 2024 com um só indicador.
- **O que se sustenta:** a Smart Fit em 4º e a Basic-Fit em 3º em todos os 30 cenários em que
  o ranking tem as mesmas quatro empresas (de 35 cenários).
- **O que não se sustenta:** a ordem entre SATS e The Gym Group; qualquer ordem de 2024.
- **Onde a Smart Fit perde:** Governança (a menor das seis). Ambiental abaixo da mediana;
  Social na mediana.

## 2. Por que a Smart Fit fica onde fica

| Indicador (2025) | Smart Fit | Melhor do grupo | Posição | Nota |
|---|---|---|---|---|
| Energia por academia | 228,6 MWh | Basic-Fit 181,3 | 3ª de 5 | 50 |
| Energia renovável | 30,1% | The Gym Group 76,2% | 2ª de 5 | 75 |
| Emissões de energia por aluno | 6,64 kgCO2e | SATS 4,54 | 3ª de 4 | 33 |
| Meta climática (rubrica) | nível 0 | The Gym Group nível 3 | última (empatada) | 0 |
| Rotatividade de empregados | 45,0% | SATS 23,3% | 3ª de 4 | 33 |
| Mulheres na liderança | 19,2% | SATS 60,0% | 5ª de 5 | 0 |
| Canal de denúncia com terceiro independente | nível 1 | Smart Fit e Planet Fitness | 1ª (empatada) | 33 |
| Independência do conselho | 37,5% | SATS 100% | 6ª de 6 | 0 |
| Mulheres no conselho | 12,5% | SATS 42,9% | 6ª de 6 | 0 |
| Independência do comitê de auditoria | 66,7% (limite inferior) | quatro com 100% | última (empatada) | 10 |
| ESG na remuneração variável | nível 0 | The Gym Group nível 2 | última (empatada) | 0 |
| Supervisão de ESG pelo conselho | nível 1 | The Gym Group nível 3 | quatro empatadas | 33 |

Presença nas reuniões do conselho não é divulgada pela Smart Fit e não entra na nota dela
(ausência não é zero).

Leitura: o que derruba a nota são escolhas de governança (composição do conselho, comitê de
auditoria, remuneração sem métrica ESG) e a falta de meta climática. No operacional a empresa
está no meio do grupo. Três valores ambientais são limites: energia por academia e energia
renovável, porque a empresa declara não controlar o consumo de combustíveis; emissões por aluno,
porque o número de alunos usado não inclui os das outras marcas do grupo no Brasil, cujas
emissões estão no inventário. Na independência do comitê de auditoria, o formulário de
referência rotula dois de três membros como independentes e o relatório de sustentabilidade só
um; a posição da Smart Fit não muda em nenhum dos casos.

## 3. O que é o SEIB

Plataforma de dados local para avaliação ESG quantitativa, com as seguintes regras fixas:

- **Só dado com proveniência:** cada observação guarda fonte, documento, página e data de
  coleta. Documentos originais não são sobrescritos; correções entram como novas versões ou
  eventos de verificação.
- **Naturezas separadas:** reportado, calculado, estimado e extraído por IA ficam marcados.
- **Ausência não é zero:** o que a empresa não divulga reduz cobertura e confiança, não a nota.
- **Nada inventado:** valor desconhecido fica como desconhecido.

Universo: Smart Fit, Basic-Fit, Planet Fitness, The Gym Group, SATS e Viva Leisure (conjunto de
referência). Outras redes foram examinadas e ficaram só como exploratórias, sem nota. Fontes:
relatórios anuais e de sustentabilidade, formulários de referência e demais documentos
regulatórios, registros públicos (SBTi, WGEA, Registro Público de Emissões). Há também uma
aba de comparação nacional com empresas da B3, separada e nunca cruzada com as academias.

## 4. Método (v0.3.1, com as decisões do Ciclo 4)

1. **Indicadores quantitativos** harmonizados para uma definição e um perímetro; nota por
   percentil de posto médio entre os pares. Pontua com 4 ou mais empresas (nota plena) ou 3
   (indicativa); com menos, só dado.
2. **Rubricas de 0 a 3** para política e gestão (meta climática, canal de denúncia, ESG na
   remuneração, supervisão pelo conselho), em escala fixa 0 / 33,3 / 66,7 / 100, limitadas a
   metade do peso de um pilar no grupo (uma empresa sem um dos indicadores quantitativos pode
   passar disso: na Governança da Smart Fit as rubricas pesam 57%). O que é obrigação legal em qualquer das seis jurisdições não
   dá crédito a ninguém.
3. **Temas sem nenhum indicador comparável** ficam "não avaliados" e o peso é redistribuído.
4. **Pilar:** pesos iguais por tema e, dentro do tema, por indicador. Nota plena exige
   cobertura de 50% dos temas avaliados e do pilar inteiro.
5. **ESG:** Ambiental 25%, Social 40%, Governança 35%. Só entra no ranking quem tem os três
   pilares; quem tem dois recebe nota parcial, fora do ranking.
6. **Confiança** (alta, média, baixa) ao lado de cada nota, conforme cobertura e parcela de
   limites, estimativas e proxies. Limite cuja posição foi testada nos dois extremos não conta
   como fraco.
7. **Empate técnico** quando a diferença entre duas notas é menor que a variação delas sob
   pesos alternativos.
8. **Sensibilidade:** 35 cenários, cada um mudando uma regra ou uma decisão de dado.

Treze indicadores pontuam em 2025: quatro ambientais, três sociais e seis de governança.

## 5. Sensibilidade

| Empresa | Oficial | Faixa com as mesmas quatro empresas (30 cenários) |
|---|---|---|
| SATS | 1ª | 1ª–2ª |
| The Gym Group | 2ª | 1ª–2ª |
| Basic-Fit | 3ª | 3ª |
| Smart Fit | 4ª | 4ª |

Cenários que mais mexem:

- **Pesos anteriores (30/35/35):** The Gym Group 52,86 e SATS 52,22 (ordem invertida, ainda em
  empate); Smart Fit 24,45.
- **Emissões da Smart Fit com o vazamento de gás refrigerante:** 15,3 kg por aluno, última de
  quatro; Ambiental 31,25 e ESG 21,64. A The Gym Group passa a 53,27 e fica à frente da SATS (52,12),
  ainda em empate. Teste de um lado só: SATS e The Gym Group não publicam essa parcela; a Basic-Fit já
  a inclui no número que pontua.
- **Conselho da Smart Fit eleito em 24/04/2026 (9 membros, 4 independentes, 1 mulher):** nada muda;
  44,4% e 11,1% seguem sendo os menores valores das seis.
- **Sem "mulheres na liderança":** Smart Fit 27,05 e Basic-Fit 28,74 ficam em empate técnico.
- **Sem a rotatividade estimada da The Gym Group:** ela cai a 47,02; SATS segue em 1º.
- **Sem rubricas com piso legal não verificado:** em 2025 não muda nada, porque as quatro
  rubricas que pontuam tiveram o piso conferido nos seis países.

## 6. Auditorias independentes

| Versão | Veredito |
|---|---|
| v0.8 candidata (Ciclo 3) | aritmética validada; ordem do ranking não validada; 17 achados |
| v0.8.1 publicada | aritmética validada; ranking de 2025 validado com condições; 13 achados |
| v0.9 candidata (Ciclo 4) | aritmética validada, 0 divergências; não publicada (4 achados importantes) |
| v0.10 congelada | aritmética e reprodutibilidade validadas; pode ser publicada com condições, atendidas |
| v0.11 | não auditada; notas idênticas às da v0.10 (0 diferenças, com teste) |
| v0.12 (pisos legais, 2ª rodada) | notas idênticas; 16 citações conferidas; nenhum critério é obrigação legal; 3 achados importantes, corrigidos |
| v0.13 publicada | **auditoria final:** notas, posições e saídas corretas, reproduzíveis e idênticas às da v0.10 (0 divergências; 35 CSV idênticos na reexecução); 2 achados importantes e 12 menores, de texto e registro, tratados |

Nas versões auditadas, o auditor recomputou as notas a partir das tabelas publicadas e reexecutou
o motor. A v0.11 não teve auditoria própria e as saídas da v0.12 não foram arquivadas (a
configuração permite reproduzi-las). Relatórios:
`docs/audits/2026-11-17-auditoria-v0.8-ciclo-3.md`,
`2026-11-18-reauditoria-v0.8.1-ciclo-3.md`, `2026-11-18-auditoria-v0.9-ciclo-4.md` (inclui a
v0.10), `2026-11-18-auditoria-v0.12-pisos-legais.md` e `2026-11-18-auditoria-final-v0.13.md`.

## 7. Decisões que moldam o resultado

| Decisão | Quem decidiu | Efeito |
|---|---|---|
| Pesos 25/40/35 | usuário, depois de ver os resultados da v0.9; julgamento da equipe. A atribuição à MSCI, registrada até a v0.13, estava errada (seção 12) | troca o 1º lugar nos dois anos, dentro do empate; Smart Fit 24,45 → 23,72 |
| Limite com posição robusta não é "fraco" | usuário | confiança da Smart Fit de baixa a média; nenhuma nota muda |
| Decisões de método (mulheres na liderança, três pilares, piso global, canal de denúncia, conselho e bônus da SATS, rotatividade estimada) | architect, por delegação do usuário | mantidas; cada uma tem cenário contrário publicado |
| Rotatividade da Smart Fit no perímetro de grupo (45%) | architect, por recomendação do auditor | nenhuma nota muda; ordem com a The Gym Group fica robusta |
| Energia renovável da Smart Fit mantida na nota | usuário (Ciclo 2.1), contra a auditoria da v0.7 | limite superior, posição não demonstrada como robusta |

## 8. Limitações

- Seis empresas: uma nota muda a média e os percentis.
- O Social é o pilar mais frágil e o de maior peso: nenhuma nota social é plena.
- Rubricas medem gestão, não desempenho. Os pisos legais das quatro rubricas que pontuam foram
  conferidos em texto primário nos seis países (28 de 42 células confirmadas, 9 corrigidas, 5
  sem verificação, todas de rubricas que não pontuam em 2025). Parte dos textos é consolidação
  de 2026 ou edição anterior, não necessariamente a vigente em 2024 e 2025, e a aplicabilidade
  por porte ou segmento de cada empresa não foi conferida.
- Valores extraídos por IA de documentos; só parte teve segunda leitura.
- Duas estimativas na nota (The Gym Group: energia renovável e rotatividade).
- A Viva Leisure não tem nenhum dado ambiental comparável; a Planet Fitness não tem nota social.
- Regra do CFA: sem contato com a empresa. Lacunas só se fecham por fonte pública.
- Pesos definidos pela equipe depois dos primeiros resultados; não vêm de agência de rating.

## 9. Como reproduzir

```
uv sync
uv run pytest                                   # 574 passed, 1 xfailed
uv run seib-score --config config/scoring/pilot_v0.14.yaml --export-dir exports/ciclo2
uv run seib-score counterfactual
uv run python -m seib.dashboard.build --data exports/ciclo2/dashboard_data.json --out exports/ciclo2/dashboard
uv run python docs/phase-4/tools/gen_human_check.py
```

Para só conferir, sem regravar a saída oficial nem o Gold oficial, rode o motor com
`uv run seib-score --dry-run --export-dir <pasta fora do repositório>`. O Gold dessa execução vai para
`data/gold/*/dry-run/<versão>`; com `--data-dir`, vai para o Gold daquela raiz.

`exports/ciclo2/manifest.json` registra versão do motor, SHA-256 da configuração, das tabelas,
dos arquivos de derivação e do código, e o último commit lido de Silver. `data/` não é
versionado; há cópias verificadas por SHA-256 em `C:\dev\ESG_CFA_backups\`.

## 10. Pendências

1. Pisos legais: conferidos para as rubricas que pontuam (ver
   [07_PISOS_LEGAIS_V02.md](07_PISOS_LEGAIS_V02.md)). Em 2024 uma rubrica que pontua ainda tem
   um país sem verificação, e as notas de 2024 seguem marcadas como condicionais.
2. Ratings externos atuais (MSCI, Sustainalytics, S&P, CDP): o projeto só tem um rating de 2023, por fonte
   secundária (relatório de corretora, não redistribuído).
3. Documentos não obtidos: políticas da Basic-Fit (PDF sem texto), código de fornecedores da
   Planet Fitness, política de fornecedores e regimento do comitê de auditoria da Smart Fit,
   políticas de 2024 da Viva.
4. Segunda leitura dos níveis de rubrica de 2024.
5. Cópia de segurança fora desta máquina (o arquivo está pronto; a cópia cabe ao usuário).
6. Achados menores da auditoria final que só se resolvem numa versão nova de configuração
   (ressalvas contraditórias numa célula de emissões, cabeçalhos de arquivos de pisos legais,
   marca de limite robusto da Basic-Fit, ordenação de duas linhas do ranking detalhado).

## 11. Onde está cada coisa

| O quê | Onde |
|---|---|
| Dashboard | `exports/ciclo2/dashboard/index.html` |
| Ranking e detalhes | `exports/ciclo2/RANKING_PRELIMINAR.md`, `PAINEL_POR_TEMA.md` |
| Tabelas | `exports/ciclo2/*.csv` e `SEIB_matriz_quantitativa_ciclo2.xlsx` |
| Versões anteriores | `exports/ciclo2/_v0.3` a `_v0.11` e `_v0.13` |
| Configuração | `config/scoring/pilot_v0.14.yaml`, `rubrics_v0.7.yaml`, `harmonized_inputs_v0.11.yaml`, `legal_floors_v0.4.yaml` |
| Método | `docs/methodology/SCORING_METHOD_V0.3.md` |
| Análise social | `docs/phase-4/01_HARMONIZACAO_SOCIAL.md` |

## 12. Atualização de 2026-11-19: retorno do grupo

O grupo comparou esta nota com uma análise própria, em escala absoluta (5,0 de 10). As duas medem
coisas diferentes: aquela pergunta quão boa é a prática; esta, em que posição a empresa fica entre
cinco pares. Uma não se converte na outra. Cada ponto do retorno foi conferido na base; registro
completo em [03_DECISOES_CICLO_4.md](03_DECISOES_CICLO_4.md), §11.

| Ponto do grupo | Conferência | O que mudou |
|---|---|---|
| Pesos 25/40/35 não são da MSCI | procede | texto e configuração corrigidos: são julgamento da equipe |
| Conselho de 2025 teria 9 membros, 44% independentes | os 9 membros com 4 independentes foram eleitos em 24/04/2026. O formulário de referência de 12/01/2026 traz 8 (37,5%); o relatório de sustentabilidade de 2025 lista 9 nomes (conflito aberto na base) | nota mantida na divulgação mais próxima do fim do exercício; cenário novo com o conselho de 2026, sem efeito |
| Emissões sem o vazamento de gás favorecem a Smart Fit | procede: 13.758 tCO₂e, 74% do Escopo 1. SATS não reporta a parcela e a The Gym Group publica o Escopo 1 como gás (exclusão suposta); a Basic-Fit **inclui** o vazamento no número que pontua. A comparação oficial favorece a Smart Fit contra a Basic-Fit | cenário novo com o vazamento na Smart Fit; texto do CFA cita o fato e a assimetria |
| Governança em duas réguas | os dois números já existiam, mas a posição na B3 (30ª de 49) mistura duas datas de conselho | texto do CFA mostra os dois, com a ressalva: 30ª de 49 na B3 (só conselho) e última entre os pares globais. A tentativa de pôr a B3 numa data só não foi adotada (abaixo) |
| Rotatividade com definições diferentes | a nota já usa os 45% do grupo todo | nada |
| Canal de denúncia pesa metade do Social | procede; o cenário sem ele já existia | nada no método; mantido como sensibilidade |
| Estrutura acionária fora da Governança | procede como observação. A coleta mostrou que, em 31/12/2025, a Smart Fit tinha o bloco de controle mais concentrado das seis (21,73%) e que as seis têm uma ação, um voto | fica como contexto, fora da nota, por decisão do usuário ([ADR-0011](../decisions/ADR-0011-estrutura-acionaria-na-governanca.md), rejeitado) |
| Segunda leitura humana | procede | lista gerada por `docs/phase-4/tools/gen_human_check.py` (requer a base local) |

Dois fatos novos do Formulário de Referência 2026 (versão 8) entram como contexto, sem nota: o
acordo entre os acionistas controladores terminou em 23/02/2026, e o formulário declara que a
companhia não tem mais controlador. Em 31/12/2025, data da nota, havia controladores vinculados
por acordo.

A referência ao rating externo vem de relatório de corretora, cujos termos de uso não foram
lidos; os números foram retirados desta cópia pública. O arquivo está em `data/restricted/`. O usuário autorizou a citação no relatório do CFA em
2026-11-19; o texto identifica a fonte secundária e a data.

### Comparação com a B3 numa data só: testada e não adotada

No formulário de referência, a lista de conselheiros e a tabela de gênero podem retratar conselhos
de datas diferentes. Na Smart Fit, a independência (44,4%, 4 de 9) vem do conselho eleito em
24/04/2026 e as mulheres no conselho (12,5%, 1 de 8) de um conselho anterior.

Foi testada uma regra que só compara companhias cujas duas tabelas têm o mesmo número de membros,
buscando a tabela de gênero do formulário seguinte quando preciso.

| Comparação com a B3, 2025 | Como está (adotado) | Teste (não adotado) |
|---|---|---|
| Companhias no agregado de conselho | 49 | 40 |
| Smart Fit, mulheres no conselho | 12,5% (1 de 8) | 11,1% (1 de 9) |
| Smart Fit, nota e posição | 42,71; 30ª de 49 | 38,62; 29ª de 40 |
| Smart Fit, posição relativa | 61% da lista | 72,5% da lista |

A auditoria independente mostrou que a regra não garante uma data só:

- número igual de membros não prova mesma data: em 4 casos a lista de conselheiros é idêntica em
  dois formulários seguidos e a tabela de gênero muda mesmo assim;
- há desencontros falsos, porque a lista usada na independência exclui suplentes e a tabela de
  gênero pode contá-los;
- as 9 companhias que saem não são uma amostra aleatória.

### Pendências menores fechadas (motor 0.13.0)

| Pendência | O que foi feito |
|---|---|
| Lista de conferência sem trecho em 11 células (V14-06) | o gerador passou a ler a linhagem dos valores derivados na base. Sobrou 1 célula (independência do conselho da SATS): a declaração de que os 7 membros são independentes não tem trecho de evidência na base, e a lista diz isso. A lista tem agora 162 trechos, 100 deles extraídos por IA e ainda sem conferência (antes apareciam 80, porque 20 estavam escondidos atrás de valores derivados) |
| Cenário com identificador de célula errado rodava igual ao oficial, sem aviso (V14-08) | o motor avisa e grava no `manifest.json`, para cada valor alternativo, o valor oficial e se a troca foi aplicada. As três trocas dos cenários C33 e C34 constam como aplicadas |
| Cenário apagava a ressalva de limite da célula (V14-08) | a classe da ressalva é mantida no cenário. Único efeito: no cenário com vazamento de gás, a confiança do pilar Ambiental da Smart Fit cai de alta para média. A queda vem da regra, que é conservadora, e não de um dado novo. Nenhuma nota muda |
| Números dos cenários sem teste (V14-08) | teste de regressão com a base local |
| Fatos fixos no código do gerador do CFA (V14-09) | os fatos que não saem das tabelas estão em `cfa_facts.yaml` (retirado da cópia pública), cada um com a fonte. O texto gerado é o mesmo |
| Execução de verificação regravava o Gold (V14-12) | a opção já existia: `--dry-run --export-dir <pasta>`; passou a constar em "Como reproduzir" |
| Lacunas de teste e rótulo de período na regra de data única da B3 (V15-08, V15-09) | não serão corrigidos: a regra foi rejeitada por método e está desligada. São pré-requisito se alguém a reabrir |

A auditoria independente dessas correções
(`docs/audits/2026-11-19-auditoria-motor-0.13-pendencias.md`) não teve achado crítico. O achado
importante (um aviso que não chegava ao manifest) foi corrigido e ganhou teste. Ficam abertos quatro
itens menores, listados no registro de decisões, §13.

Pela instrução do usuário (se não der para manter numa data só, deixar como está), a comparação
publicada continua a da v0.14, com a ressalva no texto. A regra ficou no código, desligada, e o
arquivo `b3_fre_rules_v0.4.yaml` está marcado como não adotado. Os dados abertos da CVM trazem só
a última versão de cada formulário, e a lista de conselheiros não tem gênero; por isso não há como
reconstruir as duas tabelas numa mesma data anterior. A nota das seis redes de academias não muda.

### Teste não oficial: Planet Fitness no ranking

A Planet Fitness segue fora do ranking: os documentos dela não publicam rotatividade nem a alta gestão por
gênero, e o pilar Social fica com um indicador só. Num teste fora da nota, usando 1 mulher entre os 4 diretores
executivos do proxy de 09/03/2026 (gênero deduzido de "Ms." e "Mr.", não declarado), ela entraria em 4º de 5,
com 31,38, e a Smart Fit, com os mesmos 23,72, ficaria em 5º de 5. O teste não foi auditado e não altera as
saídas publicadas. Detalhe e ressalvas no registro de decisões, §14.
