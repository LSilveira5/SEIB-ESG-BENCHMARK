# data/inbox/

Entrada de documentos fornecidos pelo usuário. Nada aqui é versionado (exceto este arquivo).

Uma pasta por lote: `AAAA-MM-DD_<descrição>/`, com `MANIFEST.jsonl` (um objeto por
arquivo): `file`, `entity_id`, `reference_period`, `doc_type`, `origin`, `sha256`,
`bytes`, `received_on`, `restriction_level`.

Para entregar documentos novos: crie a pasta do lote e, se quiser, subpastas por empresa.
Não renomeie os arquivos exportados (o nome original ajuda a rastrear a origem). O
manifesto é gerado na recepção. O coletor copia cada arquivo USADO para
`data/restricted/user-provided/<sha256[:2]>/<sha256>.<ext>` e o registra na ficha da
entidade; a caixa de entrada não é alterada.
