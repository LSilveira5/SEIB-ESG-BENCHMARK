# data/

**Nada aqui é versionado**, exceto este arquivo. Layout (ver
`docs/architecture/STORAGE_STRATEGY.md`):

```
data/raw/          documentos e arquivos originais públicos, imutáveis, por SHA-256
data/restricted/   exportações de provedores comerciais — nunca sai desta máquina
data/manifests/    manifestos de ingestão
data/bronze/       conteúdo tabular como recebido (Parquet)
data/silver/       observações normalizadas e bitemporais (Parquet)
data/gold/         tabelas prontas para análise (Parquet)
```

Antes de colocar qualquer arquivo de provedor comercial aqui, leia
`docs/architecture/COMMERCIAL_DATA_POLICY.md`.
