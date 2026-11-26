"""Pipeline do piloto (contrato de dados v1): staging -> Silver -> Gold.

Módulos:
    staging       modelos Pydantic das fichas JSONL e leitura tolerante
    validation    regras de integridade do contrato (§6) contra registry e arquivos
    ingest        orquestra a ingestão idempotente e versionada para Silver
    storage       Silver somente-acréscimo em Parquet (partes + log de commits)
    schemas       schemas Pandera validados na entrada de Silver
    normalize     normalização de escala/unidade (sem câmbio)
    calculate     métricas derivadas do tipo razão, dirigidas por config/calculations.yaml
    verification  eventos de verificação independentes da versão
    values        visão de valores vigentes (insumo do futuro motor de avaliação)
    coverage      Coverage Matrix (Gold)
    cli           `seib-data`

Ver docs/phase-2/01_DATA_CONTRACT_V1.md e docs/phase-2/03_CONTRACT_REVIEW.md.
"""
