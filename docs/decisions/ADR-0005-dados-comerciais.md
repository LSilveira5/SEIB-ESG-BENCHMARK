# ADR-0005 — Dados comerciais: importação manual controlada

- **Estado:** Aceito provisoriamente (aguarda ratificação do usuário, D-09) · **Data:** 2026-11-16

## Contexto

O usuário acessa a FactSet Workstation pelo CFA Research Challenge. Acesso ao Developer
Portal e às APIs não está confirmado. Os termos exatos de uso não são conhecidos pelo
projeto.

## Decisão

- Nenhuma integração que dependa de credenciais ou APIs não confirmadas. SDK e APIs
  FactSet ficam no registry como `blocked`.
- Nenhuma automação ou scraping da Workstation.
- Único caminho de entrada: arquivo exportado manualmente por mecanismo autorizado,
  colocado em `data/restricted/` com manifesto de origem e restrições.
- Dados comerciais e credenciais nunca são versionados (`.gitignore` + teste).
- `restriction_level` acompanha a observação e se propaga aos derivados.
- Arquitetura modular por conector, para integração futura sem refatoração.

Regras operacionais em
[`../architecture/COMMERCIAL_DATA_POLICY.md`](../architecture/COMMERCIAL_DATA_POLICY.md).

## Alternativas consideradas

- Conector FactSet "preparado" com credenciais fictícias — rejeitada: viola a regra de
  não criar conectores fictícios.
- Tratar exportações como dado comum — rejeitada: risco de redistribuição indevida.

## Consequências

- O importador só é implementado após o usuário confirmar os termos (D-02).
- Análises que usem dado restrito não são compartilháveis sem checagem de licença.
