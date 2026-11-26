"""Motor de scoring PRELIMINAR do SEIB (ADR-0009; regras do Ciclo 2 em
docs/methodology/SCORING_METHOD_V0.2.md; parâmetros em config/scoring/; notas de
implementação em docs/phase-2/04_SCORING_ENGINE_NOTES.md).

Todo o código de scoring vive neste pacote, separado da ingestão, normalização e
validação do pipeline. O motor:

* lê a tabela de insumos harmonizados (`config/scoring/harmonized_inputs_*.yaml`), que diz
  quais `version_id` de Silver compõem cada valor — o motor não escolhe observações;
* lê os papéis dos indicadores da matriz v0.3 (`indicator_matrix_file`) ou, no formato
  antigo, de `roles_file`;
* NÃO escreve em Silver (B-2): derivações, notas, pilares, ESG Performance, DDQ, painel de
  risco, cobertura, rankings e a matriz quantitativa vão para `data/gold/scoring/<versão>/`,
  `data/gold/matrix/<versão>/` e para o diretório de exportação (padrão `exports/ciclo2/`),
  sempre rotulados como preliminares e com a versão da configuração.

Motor 0.8.0 (Ciclo 3): com `method_v03.enabled` na configuração, o grupo indicado usa o método de
scoring v0.3 (docs/methodology/SCORING_METHOD_V0.3.md; especificação em
docs/phase-3/01_ESPECIFICACAO_MOTOR_V08.md; núcleo em `v03.py`, integração em `engine_v03.py`,
rubricas em `rubrics.py`). Sem o bloco, ou com `enabled: false`, o motor reproduz a v0.7.

Motor 0.8.1 (auditoria da v0.8): parâmetros `esg.ranking_scope` (Y-2) e
`pillar_levels.full_min_structural_coverage` ligável (Y-6), cenários C20–C23 e "sem a exclusão X"
(`sensitivity.exclusion_toggles`, Y-12/Y-13), tabela `esg_partial` e apresentação (Y-1, Y-11, Y-15, Y-16).
Com os valores padrão dos parâmetros novos, as notas, níveis e posições do 0.8.0 são reproduzidos.
"""

ENGINE_VERSION = "0.13.0"
