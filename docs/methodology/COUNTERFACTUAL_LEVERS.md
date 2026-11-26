# Análise contrafactual de alavancas — método e leitura

**CONTRAFACTUAL — hipotético, não é previsão nem saída oficial.**

Decisão: [ADR-0010](../decisions/ADR-0010-analise-contrafactual-de-alavancas.md). Código:
`src/seib/scoring/counterfactual.py`. Parâmetros: `config/scoring/counterfactual_levers_v0.1.yaml`.
Saída: `exports/ciclo2/contrafactual/` (`counterfactual_levers.csv` e `counterfactual_manifest.json`).

```
uv run seib-score counterfactual            # usa a configuração padrão do motor e o arquivo de alavancas v0.1
```

## O que o módulo responde

Quanto a nota ESG da empresa focal (Smart Fit) mudaria, no exercício de referência (2025), se
ela adotasse isoladamente ou em conjunto as práticas declaradas no arquivo de alavancas. Serve
para tratar ESG como risco monitorável: mostra **onde** a nota é sensível, não o que vai acontecer.

## Como calcula

1. Roda a nota oficial em memória e guarda a base.
2. Para cada alavanca, resolve o alvo pela regra declarada:
   - `peer_median`: mediana dos valores harmonizados das outras cinco empresas do conjunto de
     referência no exercício. É calculada na execução; nenhum número é digitado.
   - `fixed_value`: valor declarado (por exemplo, 100%).
   - `rubric_level`: nível mínimo de rubrica.
3. Se a empresa já está no alvo ou melhor, a alavanca fica "sem efeito". Ela nunca piora a empresa.
4. Para cada cenário, troca só os valores da empresa focal e chama **a mesma função de avaliação
   do motor** usada na nota oficial. Com isso o percentil por posto médio é recalculado para as
   seis empresas, as rubricas usam a escala fixa (0 / 33,3 / 66,7 / 100), o teto de rubricas é
   aplicado e o peso é renormalizado onde falta dado. Nenhuma regra de nota existe no módulo.
5. Grava o resultado numa subpasta própria. Nenhum arquivo oficial é tocado; há teste que compara
   os hashes antes e depois.

Os dados dos pares ficam congelados em 2025. O que muda neles é só a nota, porque o percentil
é relativo.

## Alavancas e alvos resolvidos (v0.1, dados de 2025)

| Alavanca | Indicador | Regra | Hoje | Alvo |
|---|---|---|---|---|
| Independência do conselho | G01 | mediana dos pares | 37,5% | 80,0% |
| Mulheres no conselho | G03 | mediana dos pares | 12,5% | 33,3% |
| Comitê de auditoria independente | G09 | valor fixo | 66,7% | 100% |
| ESG na remuneração variável | G27 | nível mínimo | nível 0 | nível 1 |
| Supervisão de ESG pelo conselho | G39 | nível mínimo | nível 1 | nível 2 |
| Meta climática com compromisso na SBTi (opcional, ambiental) | E19 | nível mínimo | nível 0 | nível 2 |
| Meta climática quantificada, sem SBTi (opcional, ambiental) | E19 | nível mínimo | nível 0 | nível 1 |

Os alvos por mediana são os que o módulo calculou e gravou no manifesto; mudam se os dados dos
pares mudarem.

## Resultado (v0.13, 2025)

| Cenário | Governança | ESG | Ganho no ESG | Posição |
|---|---|---|---|---|
| Base (nota oficial) | 10,94 | 23,72 | — | 4ª |
| Só independência do conselho | 18,09 | 26,22 | +2,50 | 4ª |
| Só mulheres no conselho | 18,09 | 26,22 | +2,50 | 4ª |
| Só comitê de auditoria 100% independente | 18,09 | 26,22 | +2,50 | 4ª |
| Só ESG na remuneração (nível 1) | 20,46 | 27,05 | +3,33 | 4ª |
| Só supervisão de ESG (nível 2) | 20,49 | 27,06 | +3,34 | 4ª |
| Todas as de governança | 51,43 | 37,89 | +14,17 | 3ª |
| Todas mais meta climática com compromisso SBTi (nível 2) | 51,43 | 42,06 | +18,34 | 3ª |
| Todas mais meta climática quantificada (nível 1) | 51,43 | 39,97 | +16,25 | 3ª |

No cenário com todas as alavancas de governança, as notas dos pares ficam: SATS 51,68; The Gym
Group 49,00; Basic-Fit 32,87 (passa a 4ª); e, fora do ranking, Planet Fitness 26,95 e Viva
Leisure 21,81. Com a meta climática no nível 2, o Ambiental da Smart Fit vai de 39,58 a 56,26;
no nível 1, a 47,91. Na rubrica, o nível 1 é a meta quantificada e o nível 2 exige, além dela, o
compromisso registrado na SBTi. O nível 2 da supervisão pelo conselho exige periodicidade de
reporte definida e executivo responsável nomeado.

Nível e confiança das notas não mudam em nenhum cenário (Governança plena, ESG indicativa de
confiança média), e não surge empate técnico novo; essas colunas estão no CSV.

Os valores conferem com o cálculo feito fora do motor pelo usuário, dentro da tolerância de
±0,1. A pequena diferença na base (10,94 contra 10,95) vem do mapa fixo das rubricas, que usa
33,3 e 66,7 em vez de 33,33 e 66,67.

## Como ler, e o que não concluir

- **Não é previsão.** Nenhuma intenção da empresa foi verificada, e a regra do CFA impede
  contato com ela. O módulo não diz se, quando ou a que custo algo mudaria.
- **Nota não é qualidade de governança.** A nota mede posição relativa em poucos indicadores
  divulgados. Um conselheiro independente a mais sobe a nota; não prova governança melhor.
- **A soma dos ganhos isolados só fecha enquanto pesos e cobertura não mudam.** Aqui as cinco
  alavancas de governança somam 14,17 isoladas e dão 14,17 juntas, porque cada indicador é
  pontuado separadamente e os pesos do pilar ficam iguais. Isso deixa de valer se uma alavanca
  mudar a cobertura ou o nível de um pilar, a classe de publicação de um indicador (por exemplo,
  todas empatadas e o indicador retirado), o número de empresas com valor num indicador, se o
  teto de rubricas passar a atuar, se houver substituição por proxy, ou se mudar o conjunto de
  empresas do ranking. A posição no ranking nunca é aditiva. O manifesto grava, para cada cenário
  conjunto, a soma dos ganhos isolados e o ganho conjunto.
- **Os pares caem sem ter feito nada.** Quando a Smart Fit sobe num indicador, o posto dos
  outros muda. A queda da Basic-Fit de 33,74 para 32,87 é efeito do método, não um fato sobre ela.
- **Empate na mediana.** Com cinco pares, a mediana é sempre o valor de um deles, então o alvo
  cria empate de valor e rebaixa esse par. Independência do conselho em 80,0%: empate com a Planet
  Fitness (percentil 50 para as duas). Mulheres no conselho em 33,3%: empate com a Basic-Fit, que
  cai de 60 para 50 nesse indicador; é a causa da queda dela. Comitê de auditoria em 100%: cinco
  empresas empatadas, que descem de 70 para 60. O CSV traz a coluna `value_ties_created`.
- **Rubricas supostas.** Na nota oficial um nível de rubrica exige evidência documental e passa
  pelo piso legal. Aqui o nível é uma hipótese.
- **Base com limite.** A independência do comitê de auditoria entra hoje como limite inferior
  (66,7%: dois de três membros rotulados; o terceiro sem rótulo; outro documento rotula só um). O
  ganho de +2,5 dessa alavanca herda a incerteza: pela recomputação do auditor independente, vai
  de 0 (se o terceiro membro já for independente, a alavanca é só esclarecer o rótulo) a cerca de
  +3,0 (se só um for independente). A ressalva está na coluna `base_caveats` do CSV e no manifesto.
- **O que a empresa não divulga continua ausente.** Presença em reuniões do conselho não é
  divulgada: o peso é renormalizado, sem imputação, e não existe alavanca para esse indicador. O
  módulo recusa alavanca sobre célula sem valor ou sem leitura de rubrica.
- **Diferenças de arredondamento entre rubricas.** Remuneração (nível 0 para 1) e supervisão
  (nível 1 para 2) dão ganhos ligeiramente diferentes (3,33 e 3,34) porque o mapa fixo é 0 / 33,3
  / 66,7 / 100: o primeiro degrau vale 33,3 e o segundo 33,4.
- **Sem ligação com valuation, por desenho.** Nenhuma nota hipotética alimenta custo de capital,
  preço-alvo ou fluxo de caixa.

## Rastreabilidade

Cada linha do CSV leva o rótulo, a versão e o SHA-256 da configuração do motor, a versão do
motor, e a versão e o SHA-256 do arquivo de alavancas. O manifesto traz ainda os arquivos do
método (rubricas, conjunto pontuável), a tabela harmonizada, o último commit lido de Silver, os
alvos resolvidos e as empresas que entraram em cada mediana.

A versão do motor permanece `0.10.0`: o ADR propunha subir para `0.11.0`, mas isso exigiria
alterar um teste existente que fixa a versão, o que a regra do pedido proíbe. O módulo tem
versão própria (`counterfactual_module_version: 0.1.0`). A extensão feita no motor (troca de
valor numa variante, exposição do contexto do método e um auxiliar único para o empate técnico)
é aditiva e fica inerte na nota oficial: a reexecução do comando oficial reproduz os 35 arquivos
de dados de `exports/ciclo2`. Consequência registrada no adendo do ADR-0010: os hashes de código
gravados em `exports/ciclo2/manifest.json` são os do commit `e3178c0` e não coincidem com os
arquivos atuais de `engine.py`, `engine_v03.py` e `cli.py`.
