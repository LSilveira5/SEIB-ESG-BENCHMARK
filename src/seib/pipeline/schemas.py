"""Schemas físicos das tabelas de Silver (Polars) e validação Pandera na entrada.

`SCHEMAS` é a fonte única de colunas e tipos. `PANDERA` acrescenta regras de domínio
(vocabulários controlados, não-nulos). `PRIMARY_KEYS` sustenta a regra de somente-acréscimo:
uma chave já existente nunca é regravada (storage.SilverStore.commit).
"""

from __future__ import annotations

from datetime import UTC, datetime

import pandera.polars as pa
import polars as pl

from seib.pipeline import ids

# Timestamps em UTC, armazenados sem fuso (convenção do projeto): evita depender de base
# de fusos (tzdata) no Windows. `frame()` converte datetimes com fuso para UTC ingênuo.
TS = pl.Datetime("us")
S, F, I, B, D = pl.String, pl.Float64, pl.Int64, pl.Boolean, pl.Date

SCHEMAS: dict[str, dict[str, pl.DataType]] = {
    "observation": {
        "observation_id": S,
        "entity_id": S,
        "perimeter": S,
        "indicator_id": S,
        "indicator_version": S,
        "period_type": S,
        "period_start": D,
        "period_end": D,
        "basis": S,
        "nature": S,
        "source_id": S,
        "recorded_at": TS,
        "run_id": S,
    },
    "observation_version": {
        "version_id": S,
        "observation_id": S,
        "version_seq": I,
        "value_type": S,
        "value_raw": S,
        "value_num": F,
        "value_bool": B,
        "value_text": S,
        "unit_reported": S,
        "scale_reported": S,
        "currency_reported": S,
        "published_at": D,
        "collected_at": TS,
        "recorded_at": TS,
        "document_id": S,
        "extraction_method": S,
        "extractor": S,
        "transformation_id": S,
        "version_reason": S,
        "supersedes_version_id": S,
        "restriction_level": S,
        "comparability_flags": S,
        "notes": S,
        "value_fingerprint": S,
        "run_id": S,
    },
    "evidence": {
        "evidence_id": S,
        "version_id": S,
        "document_id": S,
        "page": I,
        "section": S,
        "table_ref": S,
        "text_excerpt": S,
        "role": S,
        "located": B,
        "staging_fingerprint": S,
        "staging_file": S,
        "staging_line": I,
        "recorded_at": TS,
        "run_id": S,
    },
    "document": {
        "document_id": S,
        "source_id": S,
        "origin_url": S,
        "title": S,
        "doc_type": S,
        "issuer_entity_id": S,
        "reference_period": S,
        "language": S,
        "published_at": D,
        "collected_at": TS,
        "collected_by": S,
        "local_path": S,
        "bytes": I,
        "restriction_level": S,
        "assurance_level": S,
        "recorded_at": TS,
        "run_id": S,
    },
    "verification_event": {
        "verification_id": S,
        "version_id": S,
        "outcome": S,
        "method": S,
        "verifier": S,
        "verifier_type": S,
        "verified_at": TS,
        "resulting_version_id": S,
        "notes": S,
        "recorded_at": TS,
        "run_id": S,
    },
    "transformation": {
        "transformation_id": S,
        "kind": S,
        "method": S,
        "parameters": S,
        "code_version": S,
        "transform_version": S,
        "run_at": TS,
        "run_id": S,
    },
    "transformation_input": {
        "transformation_id": S,
        "input_version_id": S,
        "role": S,
        "run_id": S,
    },
    "normalized_value": {
        "version_id": S,
        "transformation_id": S,
        "value_normalized": F,
        "unit_normalized": S,
        "currency_normalized": S,
        "recorded_at": TS,
        "run_id": S,
    },
    "conflict": {
        "conflict_id": S,
        "observation_id": S,
        "version_ids": S,
        "kind": S,
        "detail": S,
        "detected_at": TS,
        "run_id": S,
    },
    "coverage_note": {
        "note_id": S,
        "entity_id": S,
        "indicator_id": S,
        "period_end": D,
        "source_id": S,
        "document_id": S,
        "status": S,
        "granularity_available": S,
        "evidence_location": S,
        "rationale": S,
        "gap": S,
        "collected_at": TS,
        "collector": S,
        "staging_file": S,
        "staging_line": I,
        "recorded_at": TS,
        "run_id": S,
    },
}

PRIMARY_KEYS: dict[str, tuple[str, ...]] = {
    "observation": ("observation_id",),
    "observation_version": ("version_id",),
    "evidence": ("evidence_id",),
    "document": ("document_id",),
    "verification_event": ("verification_id",),
    "transformation": ("transformation_id",),
    "transformation_input": ("transformation_id", "input_version_id"),
    "normalized_value": ("version_id", "transformation_id"),
    "coverage_note": ("note_id",),
    "conflict": ("conflict_id",),
}

# Colunas obrigatórias (não nulas) e vocabulários por tabela.
_REQUIRED: dict[str, tuple[str, ...]] = {
    "observation": tuple(c for c in SCHEMAS["observation"]),
    "observation_version": (
        "version_id",
        "observation_id",
        "version_seq",
        "value_type",
        "value_raw",
        "recorded_at",
        "extractor",
        "version_reason",
        "value_fingerprint",
        "run_id",
    ),
    "evidence": ("evidence_id", "version_id", "document_id", "role", "located", "recorded_at", "run_id"),
    "document": (
        "document_id",
        "source_id",
        "origin_url",
        "doc_type",
        "collected_at",
        "collected_by",
        "local_path",
        "restriction_level",
        "recorded_at",
        "run_id",
    ),
    "verification_event": (
        "verification_id",
        "version_id",
        "outcome",
        "method",
        "verifier",
        "verifier_type",
        "verified_at",
        "recorded_at",
        "run_id",
    ),
    "transformation": tuple(SCHEMAS["transformation"]),
    "transformation_input": tuple(SCHEMAS["transformation_input"]),
    "normalized_value": (
        "version_id",
        "transformation_id",
        "value_normalized",
        "unit_normalized",
        "recorded_at",
        "run_id",
    ),
    "coverage_note": ("note_id", "entity_id", "indicator_id", "status", "rationale", "recorded_at", "run_id"),
    "conflict": ("conflict_id", "observation_id", "version_ids", "kind", "detected_at", "run_id"),
}
_VOCAB: dict[str, dict[str, tuple[str, ...]]] = {
    "observation": {"nature": ids.NATURES, "period_type": ids.PERIOD_TYPES},
    "observation_version": {
        "value_type": ids.VALUE_TYPES,
        "version_reason": ids.VERSION_REASONS + ("recalculation", "conflicting_value"),
        "restriction_level": ids.RESTRICTION_LEVELS,
        "extraction_method": ids.EXTRACTION_METHODS,
        "scale_reported": tuple(ids.SCALES),
    },
    "evidence": {"role": ("primary", "corroborating")},
    "document": {"doc_type": ids.DOC_TYPES, "restriction_level": ids.RESTRICTION_LEVELS},
    "verification_event": {
        "outcome": ids.VERIFICATION_OUTCOMES,
        "method": ids.VERIFICATION_METHODS,
        "verifier_type": ("human", "agent"),
    },
    "transformation": {"kind": ("unit_conversion", "currency_conversion", "scale", "calculation", "estimation")},
    "transformation_input": {"role": ("numerator", "denominator", "input")},
    "coverage_note": {"status": ids.COVERAGE_NOTE_STATUSES},
    "conflict": {"kind": ("same_document", "different_documents_same_or_unknown_date")},
}


def _pandera_schema(table: str) -> pa.DataFrameSchema:
    required = set(_REQUIRED[table])
    vocab = _VOCAB.get(table, {})
    columns = {}
    for name, dtype in SCHEMAS[table].items():
        checks = [pa.Check.isin(list(vocab[name]))] if name in vocab else []
        columns[name] = pa.Column(dtype, checks=checks, nullable=name not in required)
    return pa.DataFrameSchema(columns, strict=True, unique=list(PRIMARY_KEYS[table]), name=table)


PANDERA: dict[str, pa.DataFrameSchema] = {t: _pandera_schema(t) for t in SCHEMAS}


def _naive_utc(v):
    if isinstance(v, datetime) and v.tzinfo is not None:
        return v.astimezone(UTC).replace(tzinfo=None)
    return v


def empty(table: str) -> pl.DataFrame:
    return pl.DataFrame(schema=SCHEMAS[table])


def frame(table: str, rows: list[dict]) -> pl.DataFrame:
    """Cria um DataFrame com o schema exato da tabela (colunas ausentes viram nulas)."""
    cols = SCHEMAS[table]
    if not rows:
        return empty(table)
    data = {c: [_naive_utc(r.get(c)) for r in rows] for c in cols}
    return pl.DataFrame(data, schema=cols)


def validate(table: str, df: pl.DataFrame) -> pl.DataFrame:
    """Valida com Pandera; levanta pandera.errors.SchemaError(s) em caso de violação."""
    return PANDERA[table].validate(df, lazy=True)
