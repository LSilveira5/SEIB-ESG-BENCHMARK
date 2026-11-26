# ADR-0009 — Piloto de dados reais e scoring preliminar

- **Estado:** Aceito (instrução direta do usuário em 2026-11-16)
- **Substitui em parte:** a restrição "motor de scoring fora de escopo" do `CLAUDE.md` e
  do roteiro; o plano de entrada da Fase 2 de `docs/phase-1.5/08_PHASE2_ENTRY_PLAN.md`
  no que proibia coleta, extração de documentos e scoring.

## Contexto

Até a Fase 1.5 o projeto era documental. Em 2026-11-16 o usuário mudou a prioridade:
construir a base de dados real, a matriz de indicadores e os primeiros rankings para o
CFA Institute Research Challenge 2026–2027, em ciclos curtos e paralelos, sem esperar o
fim das pendências documentais.

## Decisão

1. **Escopo.** Passam a fazer parte do projeto: coleta de documentos públicos, ingestão,
   Indicator Registry dos 120 indicadores (IDs E01–E40, S01–S40, G01–G40 preservados),
   Indicator Coverage Matrix por indicador × empresa × exercício e um **motor de scoring
   preliminar**.
2. **Pilha do piloto.** Python, Polars, Parquet, DuckDB, Pandera e Pydantic (determinação
   do usuário). PostgreSQL e PostGIS ficam adiados até haver necessidade concreta.
3. **Contrato de dados.** Vale `docs/phase-2/01_DATA_CONTRACT_V1.md` com as alterações
   registradas em `docs/phase-2/03_CONTRACT_REVIEW.md`.
4. **Scoring.** Código só em `src/seib/scoring/`; parâmetros e papéis dos indicadores só
   em `config/scoring/`, versionados; regras em `docs/methodology/SCORING_PILOT_V0.1.md`.
   Todo resultado sai rotulado como preliminar, com cobertura e limitações visíveis.
   Dado ausente nunca é zero; nada é imputado; não há nota consolidada com cobertura
   insuficiente; FMS e IMS ficam separados e "não avaliados".
5. **Decisões metodológicas do usuário (2026-11-16):** valores `ai_extracted` não
   verificados entram no ranking preliminar, marcados; participação feminina (S08, G03)
   pontua como proporção até 50%; pesos E/S/G de 30/35/35 mantidos, com sensibilidade.
6. **Dados comerciais.** O usuário confirmou que os lotes entregues são exportações
   manuais do FactSet e liberou seu uso. Ficam em `data/restricted/`, nunca versionados
   nem redistribuídos. A Workstation continua sem automação nem raspagem; LSEG segue
   bloqueado. O ADR-0005 não muda.
7. **Universo.** Grupo de referência (6 redes), referência complementar (Life Time),
   universo estendido de academias e, a pedido do usuário, um universo B3 de varejo e
   setores correlatos, tratado como grupo de comparação separado.
8. **Teste de guarda.** `test_no_scoring_engine_exists` foi substituído por
   `test_scoring_code_is_confined_to_its_package`, que mantém a separação entre scoring
   e o restante do pipeline. A troca decorre da mudança de escopo, não de conveniência
   de implementação.

## Consequências

- Commits continuam dependendo de pedido explícito do usuário.
- A auditoria independente passa a auditar a árvore de trabalho (sem commit de
  congelamento), com os hashes dos arquivos auditados registrados no relatório.
- `data/staging/` e `data/silver/` guardam trabalho não recriável e seguem sem backup
  (D-05/D-06 abertas).
- README e roteiro precisam ser atualizados para refletir a Fase 2.
