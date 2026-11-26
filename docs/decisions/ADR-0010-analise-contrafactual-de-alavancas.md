# ADR-0010 — Análise contrafactual de alavancas de governança

- **Estado:** Aceito (aprovado pelo usuário em 2026-11-18: saída em subpasta `contrafactual/`; o resultado pode ser citado na seção do CFA, com o rótulo)
- **Data:** 2026-11-18
- **Relaciona-se com:** ADR-0009 (scoring preliminar confinado a `src/seib/scoring/` e
  `config/scoring/`); `docs/methodology/SCORING_METHOD_V0.3.md`; versão publicada v0.13.
- **Não altera:** nenhuma regra da nota oficial, nenhum ADR aceito.

## Contexto

A nota ESG da Smart Fit em 2025 é 23,72, 4ª de 4, e a diferença para os pares está na
Governança (10,94, a menor das seis). O usuário pediu um módulo que responda: quanto a nota
mudaria se a empresa adotasse, isoladamente ou em conjunto, práticas de governança no nível da
mediana dos pares. O uso pretendido é tratar ESG como risco monitorável, não projetar nota.

É mudança de metodologia: cria um tipo novo de saída (hipotética) ao lado das saídas oficiais.

## Decisão proposta

1. **Módulo.** `src/seib/scoring/counterfactual.py`, que monta cenários hipotéticos sobre o
   exercício de referência (2025) e os avalia **com o próprio motor**: mesma função de avaliação
   do grupo-ano usada na nota oficial e na sensibilidade (`engine_v03.evaluate_year`), que já
   recalcula os percentis de todas as empresas, aplica a escala fixa das rubricas, o teto de
   rubricas e a renormalização quando falta dado. Nenhuma lógica de nota é duplicada. A única
   extensão ao motor é permitir que uma variante troque o **valor** de uma célula quantitativa
   (hoje as variantes só trocam nível de rubrica ou retiram uma célula); é aditiva e desligada
   por padrão, e os testes existentes continuam passando sem alteração.
2. **Parâmetros.** `config/scoring/counterfactual_levers_v0.1.yaml`: empresa focal, exercício,
   alavancas e cenários. Cada alavanca declara indicador, **regra** do alvo e descrição. Regras
   admitidas: `peer_median` (mediana dos valores harmonizados das demais empresas do conjunto
   de referência no exercício, calculada na execução, nunca digitada), `fixed_value` (ex.: 100%)
   e `rubric_level` (nível mínimo). Nenhum alvo fica no código.
3. **Alavancas iniciais** (as pedidas): independência do conselho e mulheres no conselho na
   mediana dos pares; independência do comitê de auditoria em 100%; ESG na remuneração variável
   no nível 1; supervisão de ESG pelo conselho no nível 2; opcional ambiental: meta climática
   no nível 2.
4. **Cenários.** Cada alavanca sozinha; todas as de governança; todas mais a meta climática.
5. **Regras de aplicação.**
   - A alavanca nunca piora a empresa: se o valor atual já é igual ou melhor que o alvo, o
     cenário registra "sem efeito".
   - Os dados dos pares ficam congelados em 2025; o que muda nos pares é só a **nota**, porque
     o percentil é relativo.
   - O que a empresa não divulga continua ausente (presença em reuniões do conselho): o peso
     é renormalizado como na nota oficial, sem imputação.
   - O valor do alvo calculado, a regra e as empresas que entraram na mediana ficam gravados
     na saída.
6. **Saídas, separadas das oficiais.**
   - `exports/<dir>/counterfactual_levers.csv`: cenário, alavancas, pilares e ESG da Smart Fit,
     ganho contra a base, nota e posição de cada empresa no cenário.
   - `exports/<dir>/counterfactual_manifest.json`: rótulo, `config_version`, `engine_version`,
     SHA-256 da configuração do motor, do arquivo de alavancas, das rubricas e da tabela
     harmonizada, e o último commit lido de Silver.
   - O módulo **não escreve** em `rankings.csv`, `pillar_scores.csv`, `esg_performance.csv`,
     `sensitivity_v03.csv`, `manifest.json` nem em nenhum outro arquivo oficial, e não entra no
     dashboard. Há teste que compara os hashes dos arquivos oficiais antes e depois.
   - Todo arquivo e toda linha levam o rótulo **"CONTRAFACTUAL — hipotético, não é previsão nem
     saída oficial"**.
7. **CLI.** `uv run seib-score counterfactual [--config ... --levers ... --export-dir ...]`.
   O `seib-score` atual não tem subcomandos; a proposta é despachar pelo primeiro argumento,
   de modo que `uv run seib-score --config ...` continue idêntico.
8. **Documentação.** Seção curta em `docs/methodology/` com método, ressalvas e como ler.
9. **Fora do escopo, por desenho.** Nenhuma ligação com valuation: nada de custo de capital,
   Ke, preço-alvo ou fluxo de caixa. O módulo só produz notas hipotéticas.

## Por que fica fora do ranking oficial

- A nota oficial só usa dado com proveniência (fonte, documento, página). Um valor contrafactual
  não tem fonte: é uma suposição do analista. Misturá-lo violaria as regras 2, 4 e 5 do projeto.
- O ranking é relativo. Num cenário, a Smart Fit sobe e outra empresa cai sem ter feito nada.
  Publicar isso como ranking daria a impressão de que os pares pioraram.
- Os cenários de sensibilidade já existentes mudam **regras ou decisões de dado**; este módulo
  muda **fatos hipotéticos da empresa**. São naturezas diferentes e ficam em arquivos diferentes.

## Riscos de interpretação

1. **Ser lido como previsão.** O módulo não diz que a empresa fará algo, nem quando, nem a que
   custo. Nenhuma intenção da empresa foi verificada (e a regra do CFA impede contato com ela).
2. **Nota não é qualidade de governança.** A nota mede posição relativa em poucos indicadores
   divulgados. Subir de nota por um assento independente a mais não prova governança melhor.
3. **Não aditividade.** O ganho de "todas juntas" não é a soma dos ganhos isolados, porque os
   percentis e a renormalização interagem.
4. **Alvo móvel.** A mediana dos pares muda quando os dados dos pares mudam. O valor usado fica
   gravado, mas o cenário vale para a fotografia de 2025.
5. **Rubricas hipotéticas.** Um nível de rubrica exige evidência documental e passa pelo piso
   legal. No contrafactual o nível é suposto; não equivale a uma leitura de documento.
6. **Base com limites.** A independência do comitê de auditoria da Smart Fit entra hoje como
   limite inferior, com rótulos divergentes entre documentos; o ganho dessa alavanca herda a
   incerteza.
7. **Empates.** Colocar a empresa exatamente na mediana pode criar empate de valor com um par;
   o posto médio é aplicado como na nota oficial, e isso desloca a nota desse par.
8. **Uso em relatório.** O texto que citar o módulo deve levar o rótulo e a frase de que não é
   previsão. A seção do CFA não será alterada por este ADR.

## Teste de aceitação informado pelo usuário

Valores calculados fora do motor, a reproduzir com tolerância de ±0,1: base G 10,95 e ESG
23,73; cada alavanca de conselho ou comitê sozinha G 18,1 e ESG 26,2; remuneração no nível 1
ou supervisão no nível 2 sozinha G 20,5 e ESG 27,1; todas as de governança G 51,4 e ESG 37,9,
com Basic-Fit 32,9, SATS 51,7 e The Gym Group 49,0; todas mais meta climática no nível 2,
Ambiental 56,2 e ESG 42,1. Se o motor divergir, nada será ajustado para bater: a divergência
será investigada e relatada, dizendo qual conta está errada e por quê.

Conferência preliminar feita à mão pelo architect, antes de qualquer código, só para a primeira
alavanca: com independência do conselho em 80,0% a Smart Fit empata com a Planet Fitness, o
percentil vai a 50 e a Governança a (8,33 + 1,25 + 6,25) ÷ 0,875 = 18,1, com ESG 26,2. Bate
com o valor informado.

## Observação sobre uma referência do pedido

O pedido cita `docs/methodology/FINANCIAL_TRANSMISSION.md` como origem da regra "a
sensibilidade de Ke fica fora da engine, por design". Esse documento trata o custo de capital
como canal de transmissão (com evidência e hipóteses), mas **não contém essa frase**. A regra
passa a valer por este ADR (item 9) e pela restrição de escopo já dada pelo usuário.

## Consequências

- Novo arquivo de configuração versionado e novo módulo confinado ao pacote de scoring; uma
  extensão pequena e desligada por padrão em `engine_v03.py` e `config.py`; versão do motor
  sobe (proposta: 0.11.0) sem mudar nenhuma nota oficial.
- Testes novos: alvo por mediana, recomputação dos pares, renormalização com presença em
  reuniões ausente, hashes dos arquivos oficiais inalterados, e os valores de aceitação.
- Auditoria independente obrigatória ao fim (mudança de metodologia), com arquivos e evidências.
- Execução registrada em `docs/agents/MODEL_PERFORMANCE_LOG.md`, sem métricas inventadas.

## Alternativas consideradas

- **Acrescentar os cenários a `sensitivity_v03.csv`.** Rejeitada: alteraria um arquivo oficial
  e misturaria mudança de regra com fato hipotético.
- **Calcular numa planilha fora do motor.** Rejeitada: duplicaria a lógica de percentil, teto e
  renormalização, sem teste nem rastreabilidade.
- **Projetar a nota no tempo.** Rejeitada: é previsão, fora do pedido e sem base em dado.

## Pontos em que peço decisão do usuário

1. Aprovar o ADR como está, ou ajustar escopo e rótulos.
2. Onde gravar a saída: em `exports/ciclo2/` (como pedido), ao lado das oficiais, ou numa
   subpasta `exports/ciclo2/contrafactual/` para reduzir o risco de confusão. Recomendo a
   subpasta.
3. Se a seção do CFA deve depois citar o resultado (com o rótulo), ou se o módulo fica só como
   material interno.

## Adendo de implementação (2026-11-18)

Registra o que ficou diferente do texto aprovado e resolve os pontos em aberto. Auditoria
independente: `docs/audits/2026-11-18-auditoria-modulo-contrafactual.md`.

1. **Decisões do usuário (2026-11-18):** ADR aprovado; saída na subpasta
   `exports/<dir>/contrafactual/`; o resultado pode ser citado na seção do CFA, com o rótulo.
   Com isso, o risco 8 ("a seção do CFA não será alterada por este ADR") deixa de valer: a seção
   ganhou um parágrafo e o Exhibit [C].
2. **Versão do motor não subiu.** O texto propunha 0.11.0. Permanece `0.10.0`, porque um teste
   existente fixa a versão (`tests/test_scoring_v08.py`) e o pedido proíbe alterar testes
   existentes. O módulo tem versão própria (`counterfactual_module_version: 0.1.0`).
3. **`config.py` não foi alterado.** A extensão ficou em `engine_v03.py` (campo
   `Variant.value_overrides`, tratamento em `variant_res` e o auxiliar `technical_ties`, agora
   usado pela nota oficial, pela sensibilidade e pelo módulo), em `engine.py` (campo
   `ScoringResult.v03_sink`) e em `cli.py` (despacho do subcomando). Os modelos de configuração
   das alavancas ficam no próprio `counterfactual.py`.
4. **Manifesto oficial.** As notas oficiais reproduzem-se de forma idêntica com o código atual,
   mas `exports/ciclo2/manifest.json` grava os hashes de código do commit `e3178c0`, que não
   coincidem mais com `engine.py`, `engine_v03.py` e `cli.py`. O arquivo oficial **não foi
   regerado** (o módulo não pode alterar saída oficial). Regerar é decisão do usuário; muda só a
   data de geração e os hashes de código.
5. **Risco 3 (não aditividade).** Na v0.1 o ganho conjunto das cinco alavancas de governança é
   igual à soma dos ganhos isolados (14,17). A não aditividade é um risco geral, não um fato
   deste resultado; as condições estão em `docs/methodology/COUNTERFACTUAL_LEVERS.md` e o
   manifesto grava soma e ganho conjunto.
6. **Regras acrescentadas depois da auditoria:** o módulo recusa alavanca de rubrica sobre célula
   sem leitura (não cria nível onde não há evidência); as ressalvas do valor de hoje (limite,
   estimativa) vão para a saída e não acompanham o valor hipotético dentro do motor; a saída
   traz nível, confiança e os empates de valor criados pelo alvo.
7. **Meta climática.** O nível 2 da rubrica exige compromisso registrado na SBTi, além da meta
   quantificada. Foi acrescentado um cenário com o nível 1 (meta quantificada, sem SBTi).
8. **Referência do pedido.** Mantida a observação: a regra "sensibilidade de Ke fora da engine"
   vale por este ADR, não por `FINANCIAL_TRANSMISSION.md`.
