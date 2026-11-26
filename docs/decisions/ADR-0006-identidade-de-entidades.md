# ADR-0006 — Identidade de entidades independente de ticker

- **Estado:** Proposto (Fase 3) · **Data:** 2026-11-16

## Contexto

O benchmark compara a Smart Fit com companhias da B3 e com operadores internacionais,
alguns não listados. Tickers mudam, são reutilizados, variam por bolsa e não existem
para empresas fechadas, subsidiárias e unidades.

## Decisão proposta

- Cada entidade recebe um `entity_id` interno, opaco e estável.
- Identificadores externos (ticker+bolsa, CNPJ, código CVM, CIK, LEI, ISIN, FIGI,
  identificadores de provedores) ficam em tabela própria, com tipo, valor, **vigência**
  e fonte.
- Hierarquia explícita: grupo → pessoa jurídica → estabelecimento/unidade.
- A resolução de entidades é registrada (regra aplicada, evidência, revisor); casos
  ambíguos não são resolvidos automaticamente.

## Alternativas consideradas

- Ticker como chave — rejeitada (regra do projeto).
- LEI como chave universal — rejeitada: cobertura incompleta para o universo-alvo
  (**hipótese não verificada**; a decisão não depende dela, pois o id interno é neutro).
- CNPJ como chave — rejeitada: não cobre entidades estrangeiras.

## Pendências

- Definir o universo de comparação (D-04) para dimensionar a tabela de identificadores.
- Revisão do `data-engineer` na Fase 3.
