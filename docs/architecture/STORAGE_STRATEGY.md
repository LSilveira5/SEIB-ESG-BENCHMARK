# Estratégia de armazenamento

Estado: **proposta** para a Fase 3. Só o layout de `data/` e as regras de versionamento
estão em vigor hoje. Decisão formal: ADR-0004.

## 1. O que vai para onde

| Conteúdo | Local | Versionado no git? |
|---|---|---|
| Catálogo (registry) | `registry/*.yaml` | Sim |
| Código, testes, documentação, ADRs | `src/`, `tests/`, `docs/` | Sim |
| Documentos originais públicos | `data/raw/<source_id>/<sha256[:2]>/<sha256>.<ext>` | Não |
| Exportações comerciais | `data/restricted/<provedor>/…` | **Nunca** |
| Manifestos de ingestão | `data/manifests/` | Não *(ver D-05)* |
| Bronze / Silver / Gold | `data/bronze|silver|gold/` (Parquet) | Não |
| Banco DuckDB local | `data/seib.duckdb` | Não |
| Credenciais | `.env` (fora do git) | **Nunca** |

`data/` é ignorado por inteiro no `.gitignore`, exceto os `README.md`. Um teste verifica
que nenhum arquivo de dados está rastreado.

## 2. Landing / raw

- Arquivo gravado com o nome do seu SHA-256: imutável e deduplicado por construção.
- Um **manifesto** por arquivo registra: `document_id` (hash), `source_id` do registry,
  URL ou mecanismo de origem, data/hora da coleta, emissor, tipo de documento, período
  de referência, idioma, tamanho, `restriction_level` e quem coletou.
- Nada é coletado de fonte que não esteja no registry com `storage_permission`
  compatível.
- Reprocessar não altera o bruto: gera novos artefatos em Bronze.

## 3. Bronze, Silver, Gold

| Camada | Particionamento *(proposto)* | Escrita |
|---|---|---|
| Bronze | `source_id=…/ingestion_date=…/` | Somente acréscimo |
| Silver | `domain=…/fiscal_year=…/` | Acréscimo; reapresentação = nova linha com `supersedes` |
| Gold | por produto analítico | Recriável a partir de Silver |

Contrato mínimo de Silver: ver `ARCHITECTURE.md` §4.

## 4. Papel de cada tecnologia

| Tecnologia | Papel | Por quê |
|---|---|---|
| Parquet | Formato das camadas | Colunar, tipado, portátil, lido por DuckDB e Polars |
| DuckDB | Motor analítico embutido sobre Parquet | Sem servidor; adequado a uma máquina |
| PostgreSQL | Dados de referência com integridade relacional: entidades, identificadores, catálogo de documentos, verificação | Chaves estrangeiras, transações, edição concorrente |
| PostGIS | Unidades georreferenciadas e junções espaciais | Índices e operações espaciais maduros |

### Sequência recomendada (decisão D-03)

O pedido original lista PostgreSQL e PostGIS na Fase 3, e a arquitetura os preserva. A
recomendação é **introduzi-los por etapas**:

1. **Fase 3a** — Parquet + DuckDB + manifestos. Suficiente para Bronze/Silver/Gold de
   dados tabulares e para validar os contratos.
2. **Fase 3b** — PostgreSQL para dados de referência, quando o volume de entidades,
   documentos e verificações tornar a edição em arquivos frágil.
3. **Fase 4** — PostGIS, quando as unidades estiverem georreferenciadas.

Motivo: cada serviço adicional em Windows (instalação nativa ou Docker) é custo
operacional e de reprodutibilidade, e nada na Fase 3a exige servidor. Alternativa
considerada: subir PostgreSQL/PostGIS já no início da Fase 3 — mais fiel à lista
original, com custo de configuração antes de haver dado para armazenar. A escolha é do
usuário.

## 5. Temporalidade e histórico

- Duas linhas do tempo: **referência** (`period_start`/`period_end`) e **conhecimento**
  (`published_at`, `ingested_at`).
- Nenhuma atualização destrutiva em Bronze ou Silver.
- Consultas "como conhecido em D" filtram por `published_at <= D` e pela cadeia
  `supersedes`.

## 6. Backup e reprodutibilidade

- O git cobre código, catálogo e decisões.
- `data/raw/` e `data/restricted/` **não são recriáveis** de forma garantida (documentos
  somem da web; exportações dependem de licença): precisam de backup local definido pelo
  usuário *(D-06)*. Backup de dados restritos deve respeitar a licença.
- Bronze/Silver/Gold são recriáveis a partir de raw + código + `uv.lock`.
