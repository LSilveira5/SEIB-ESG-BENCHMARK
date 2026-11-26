# ADR-0001 — Repositório independente e local-first

- **Estado:** Aceito provisoriamente (aguarda ratificação do usuário, D-09) · **Data:** 2026-11-16

## Contexto

O SEIB precisa de infraestrutura de dados própria. O usuário determinou que ela não seja
incorporada ao LMF Quant nem dependa de sua infraestrutura. Há um analista, uma máquina
Windows, e parte dos dados terá restrição de licença.

## Decisão

Repositório git próprio (`seib-data-platform`), sem dependência de código, dados ou
serviços do LMF Quant. Arquitetura local-first: arquivos como unidade de persistência,
nenhum serviço de nuvem pressuposto, nenhum serviço sempre ligado na Fase 1.

## Alternativas consideradas

- Módulo dentro do LMF Quant — rejeitada por determinação do usuário e por acoplar
  ciclos de vida e licenças distintos.
- Plataforma em nuvem — rejeitada: dados com restrição de licença, usuário único, custo.

## Consequências

- O sistema multiagente é recriado aqui, inspirado no do LMF Quant, sem copiá-lo.
- Backup de `data/` é responsabilidade local (pendência D-06).
- O remoto do repositório (GitHub privado ou nenhum) e sua licença estão em aberto (D-07).
