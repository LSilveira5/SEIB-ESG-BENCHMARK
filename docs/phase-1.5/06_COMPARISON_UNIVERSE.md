# Proposta inicial do universo de comparação

**Proposta para decisão (D-04). Nada foi catalogado nem coletado.** Os fatos que a
sustentam estão em [`COMPARISON_UNIVERSE_FACTS.md`](COMPARISON_UNIVERSE_FACTS.md),
levantados pelo `research` em 2026-11-16; o julgamento abaixo é do Architect e ainda
não foi revisto pelo `financial-analyst` nem pelo `esg-specialist`.

## Aviso sobre a base factual

A pesquisa foi só de leitura e esbarrou em limites reais:

- Vários números do 3T26 vêm de **fonte secundária** (imprensa, agregadores).
- **Padrão contábil, moeda de apresentação, consolidação de franquias e segmentos** não
  foram verificados em fonte primária para quase nenhuma empresa.
- Relatórios anuais em PDF não foram lidos (tamanho, bloqueio ou regra de não baixar).
- A lista setorial da B3 não foi consultada: a ausência de outra operadora de academias
  listada **não está comprovada**.

Por isso a proposta define a **estrutura** do universo e o que falta verificar; não
fixa a lista final.

## Princípio

Pertencer ao setor de academias não torna uma empresa comparável. A comparabilidade é
avaliada **por indicador**, e cada empresa entra com as diferenças que condicionam a
leitura. Onde a diferença impede a comparação, o indicador fica fora do benchmark para
aquele par — não é ajustado por estimativa.

## Estrutura proposta: três conjuntos

| Conjunto | Para quê | Membros candidatos |
|---|---|---|
| **A. Operadores de academias** | Indicadores operacionais, ambientais e sociais ligados à operação de unidades; fundamentos financeiros do modelo | Basic-Fit, Planet Fitness, The Gym Group, SATS, Viva Leisure, Life Time |
| **B. Referência B3 ajustada por modelo de negócio** | Indicadores comparáveis entre companhias brasileiras de serviços recorrentes e redes multiunidade | A definir — as candidatas levantadas não foram verificadas |
| **C. Referência B3 geral** | Indicadores independentes de setor: governança, transparência, direitos dos acionistas | Companhias do mesmo segmento de listagem; critério a definir |

A Smart Fit é a única operadora de academias listada na B3 **identificada**; isso torna
os conjuntos B e C a única referência doméstica, e explica por que a metodologia
precisa dos dois tipos de benchmark.

## Conjunto A: o que se sabe e o que diferencia cada empresa

Todos os fatos abaixo estão no arquivo de fatos, com fonte; "nv" = não verificado.

| Empresa | Bolsa | Franquia | Geografia | Calendário | Divulgação ESG | Principal ressalva de comparabilidade |
|---|---|---|---|---|---|---|
| Smart Fit (alvo) | B3 | Existe; unidades próprias predominam nas aberturas (orientação da empresa) | 17 países (fonte secundária) | nv | GRI e SASB; asseguração em 2024; inventário de GEE só do Brasil | Perímetro do inventário de GEE menor que o da operação |
| Basic-Fit | Euronext Amsterdam | Em início (aquisição recente) | 6 países europeus | nv | Padrão europeu (ESRS), no relatório anual | Regime de divulgação obrigatório e distinto |
| Planet Fitness | NYSE | ~90% das unidades são de franqueados | EUA predominante | 31/dez | SASB e GRI | A companhia é sobretudo franqueadora: receita, emissões e quadro de pessoal não refletem a rede |
| The Gym Group | LSE | Nenhuma citada | Só Reino Unido | 31/dez (inferido) | GRI e SASB | Um único país; escala muito menor |
| SATS | Oslo | nv | nv | nv | Padrão europeu (fonte secundária) | Quase nada verificado; posicionamento a confirmar |
| Viva Leisure | ASX | Maioria dos membros em franquias | nv | 30/jun | nv | Exercício fiscal defasado em seis meses; franquia relevante |
| Life Time | NYSE | nv | EUA e Canadá | 31/dez | Relatório ESG | Poucos centros grandes, parte em imóveis próprios: modelo de ativos diferente |

O posicionamento de preço (baixo custo × premium) de cada operador **não foi
verificado** em fonte primária e não entra como fato nesta tabela.

## Diferenças que a metodologia precisa tratar

| Dimensão | Por que importa | Tratamento proposto |
|---|---|---|
| Franquia | Em redes franqueadas, energia, emissões, empregados e acidentes das unidades ficam fora do perímetro da companhia | Registrar o perímetro de cada dado (`perimeter_id` no contrato de dados); não comparar intensidades por unidade entre operador próprio e franqueador |
| Consolidação | Não se sabe se franqueados ou joint ventures são consolidados em nenhuma das empresas | **Pré-requisito**: verificar nas notas explicativas antes de comparar qualquer dado financeiro |
| Padrão contábil | Tratamento de arrendamentos difere entre IFRS e US GAAP, e arrendamento é central no setor | Comparar só medidas na mesma base, declarada (`basis`); não converter por estimativa |
| Moeda e inflação | Seis moedas; operação em vários países | Preservar a moeda reportada; conversão como transformação registrada |
| Calendário fiscal | Um exercício encerra em junho | Alinhar por período de referência, nunca por "ano" nominal |
| Regime de divulgação ESG | Empresas europeias reportam sob norma obrigatória; as demais, voluntariamente | Ausência de divulgação não é desempenho ruim; registrar o regime por empresa |
| Estrutura de capital | Securitização, imóveis próprios, dívida bancária | Apenas contexto para a análise financeira; fora da comparação ESG |
| Escala | De ~200 a ~3.000 unidades | Indicadores em intensidade, com o denominador declarado |

## Benchmark B3: geral e ajustado

| | Geral (C) | Ajustado (B) |
|---|---|---|
| Pergunta que responde | A governança e a transparência da Smart Fit estão em linha com o mercado brasileiro? | Como a Smart Fit se compara a companhias com modelo de negócio parecido? |
| Indicadores típicos | Conselho, comitês, remuneração, estrutura de controle, aderência a códigos, qualidade da divulgação | Força de trabalho, clientes, rotatividade, dados por unidade |
| Critério de inclusão a decidir | Mesmo segmento de listagem; faixa de porte | Receita recorrente por assinatura ou mensalidade; rede multiunidade; presença de franquias |
| Candidatas | — | Educação e saúde foram citadas na pesquisa, **sem verificação** de ticker ou segmento |
| Fonte principal | Formulário de Referência da CVM (já catalogado) | Idem, mais relatórios das companhias |
| Risco | Comparar empresas de portes e setores muito diferentes | Presumir semelhança de modelo que não se sustenta |

Restrição a considerar: os termos do ISE B3 vedam usar seu conteúdo para criar
benchmarks sem autorização (D-14). O benchmark B3 deve ser desenhado sem depender dele.

## Recomendação

1. **Aprovar a estrutura de três conjuntos**, não ainda a lista.
2. **Conjunto A:** manter as seis empresas como candidatas, com a ressalva de cada uma
   registrada. Não excluir Planet Fitness nem Viva Leisure por serem franqueadoras:
   elas servem para os indicadores em que o perímetro não importa (governança,
   divulgação) e ficam de fora dos operacionais.
3. **Conjuntos B e C:** definir os critérios de inclusão antes de nomear empresas;
   depois aplicar os critérios à lista oficial da B3.
4. **Começar a Fase 2 só com a Smart Fit**; ampliar aos pares quando D-04 estiver
   decidida e os itens abaixo, verificados.

## O que falta verificar antes de fixar a lista

- Padrão contábil, moeda, fim do exercício e segmentos reportados de cada empresa, nos
  relatórios anuais.
- Tratamento contábil das franquias e de joint ventures.
- Posicionamento de preço de cada operador, em fonte primária.
- Lista setorial da B3: confirmar a ausência de outra operadora de academias e a
  situação de companhias fechadas do setor que já pediram registro.
- Tickers e segmentos das candidatas brasileiras.
- Fontes de dados ainda não catalogadas: reguladores e bases da Holanda, Noruega e
  Austrália e os sites de relações com investidores de cinco das seis empresas.

Várias dessas verificações exigem abrir relatórios em PDF, o que depende de D-08.

## Decisões pedidas ao usuário

1. A estrutura de três conjuntos é a desejada?
2. As seis empresas internacionais ficam todas como candidatas, com uso restrito por
   indicador, ou alguma sai de saída?
3. O benchmark B3 geral deve usar o segmento de listagem como recorte?
4. Autoriza a leitura dos relatórios anuais dos pares (com D-08)?
