# SEIB Data Dictionary v1.0

## Finalidade
Este arquivo consolida os 120 indicadores candidatos da proposta metodológica SEIB v1.0 em um dicionário operacional inicial para orientar a coleta de dados, a construção da matriz de cobertura e o futuro motor de scoring.

## Estrutura
- `SEIB_Data_Dictionary_v1.0.xlsx`: versão editável, com abas **Leia-me**, **Data Dictionary** e **Regras e ressalvas**.
- `SEIB_Data_Dictionary_v1.0.csv`: versão tabular para ingestão automatizada.
- IDs `E01-E40`, `S01-S40` e `G01-G40` mantêm a estrutura original do documento metodológico.

## O que foi preservado e o que foi acrescentado
Os nomes dos 120 indicadores e os agrupamentos temáticos foram mantidos conforme a seção 5 da proposta SEIB v1.0 fornecida. Foram acrescentadas definições operacionais, fórmulas candidatas, unidades, direções de avaliação, granularidade, frequência, uso sugerido no modelo e alertas de comparabilidade/dupla contagem.

Essas especificações são propostas metodológicas internas, não fatos externos nem padrões oficiais. Devem ser revisadas antes da implementação definitiva.

## Regras essenciais
1. Os 120 indicadores são candidatos, não obrigações de coleta nem pesos iguais.
2. Disponibilidade de dados não foi avaliada neste documento. Todos os itens estão marcados como **Não avaliada**.
3. Uma fonte só deve ser marcada como **Confirmada** quando houver evidência concreta de que disponibiliza o dado para a empresa, indicador, período e granularidade requeridos.
4. Ausência de informação não equivale a zero e não pode ser imputada silenciosamente.
5. Separar valores reportados, calculados, estimados, extraídos por IA e verificados independentemente.
6. Preservar diferenças entre operações próprias e franquias, países, períodos fiscais, moedas e perímetros.
7. Não somar indicadores correlacionados sem regra explícita contra dupla contagem.
8. Separar desempenho ESG, qualidade de divulgação/dados, exposição e controvérsias.
9. Os pesos do documento-base (E 30%, S 35%, G 35%) e demais fórmulas são hipóteses preliminares, não uma especificação final aprovada.
10. Indicadores absolutos de escala ou investimento não devem ser tratados automaticamente como "quanto maior, melhor" ou "quanto menor, melhor".

## Interpretação da coluna "Uso proposto no modelo"
- **Elegível ao score**: pode entrar no score após teste de qualidade, comparabilidade e materialidade.
- **Contexto/denominador**: informa porte ou serve para normalizar outros indicadores; não deve pontuar isoladamente.
- **DQS/disclosure/processo**: avalia qualidade de medição, divulgação ou controles, não desempenho ambiental/social direto.
- **Risk & Controversy**: evento adverso/exposição de risco, tratado em camada própria.
- **Contexto/FMS/IMS**: informa exposição ou transmissão financeira/impacto, não necessariamente performance.
- **Qualitativo**: exige rubrica com evidências observáveis e critérios consistentes.

## Próxima etapa recomendada
Usar este Data Dictionary como entrada da Fase 2 para:
- validar aplicabilidade por empresa, país, entidade e período;
- mapear fonte-indicador com estados Confirmado, Potencial, Indireto, Indisponível ou Em investigação;
- definir quais indicadores são materiais para Smart Fit;
- testar coleta e cálculo com um piloto de dados reais;
- só então aprovar normalização, pesos e ranking preliminar.

**Fonte-base:** documento SEIB "Proposta de metodologia quantitativa para avaliação ESG da Smart Fit", versão 1.0, seção 5.
