"""Identificadores determinísticos, vocabulários e utilitários comuns do pipeline."""

from __future__ import annotations

import hashlib
import json
import math
import re
import uuid
from datetime import UTC, date, datetime

# Namespace fixo do SEIB para UUID v5. NUNCA altere: mudar este valor muda todos os ids.
SEIB_NAMESPACE = uuid.UUID("6f1c2b0e-5e1a-5b7c-9d3e-5e1b0a7c2d10")

NATURES = ("reported", "calculated", "estimated", "ai_extracted")
STAGING_NATURES = ("reported", "ai_extracted")  # coletores não calculam nem estimam
EXTRACTION_METHODS = ("manual_entry", "structured_import", "rule_based_parser", "ocr", "ai_extraction")
VERSION_REASONS = ("original", "restatement", "extraction_correction", "source_correction")
CALC_VERSION_REASONS = ("original", "recalculation")  # só para natureza calculated
PERIOD_TYPES = ("fiscal_year", "instant", "half_year", "quarter", "ltm")
ANNUAL_PERIOD_TYPES = ("fiscal_year", "instant")
BASES = ("post_ifrs16", "pre_ifrs16", "location_based", "market_based", "adjusted", "as_reported", "na")
SCALES = {"units": 1.0, "thousands": 1e3, "millions": 1e6, "billions": 1e9}
VALUE_TYPES = ("numeric", "boolean", "categorical", "text")
DOC_TYPES = (
    "annual_report",
    "sustainability_report",
    "financial_statements",
    "regulatory_filing",
    "structured_dataset",
    "ir_page",
    "proxy_statement",
    "other",
)
# Ordem crescente de restrição; derivados herdam o mais restritivo dos insumos.
RESTRICTION_LEVELS = ("open", "conditions", "internal", "restricted")
COVERAGE_NOTE_STATUSES = ("potential", "indirect", "not_available", "under_investigation")
COVERAGE_STATUSES = ("confirmed", "indirect", "potential", "not_available", "under_investigation")
VERIFICATION_OUTCOMES = ("confirmed", "rejected", "corrected", "inconclusive")
VERIFICATION_METHODS = ("human_vs_document", "cross_source", "automated_rule", "second_extraction")
PERIMETER_RE = re.compile(r"^(group|owned_ops|franchise_ops|unstated|country:[A-Z]{2}|segment:\S.*|partial:\S.*)$")
CURRENCY_RE = re.compile(r"^[A-Z]{3}$")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
# Fontes comerciais bloqueadas no piloto (contrato §6.9), além de storage_permission: prohibited.
BLOCKED_SOURCE_MARKERS = ("factset", "lseg", "refinitiv")


def uuid5(*parts: object) -> str:
    return str(uuid.uuid5(SEIB_NAMESPACE, "|".join("" if p is None else str(p) for p in parts)))


def canonical_json(obj: object) -> str:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"), default=str)


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def num_key(x: float | None) -> str | None:
    """Representação estável de um float para impressões digitais."""
    if x is None:
        return None
    if math.isnan(x) or math.isinf(x):
        return repr(x)
    return repr(float(x))


def observation_key(
    entity_id: str,
    perimeter: str,
    indicator_id: str,
    indicator_version: str,
    period_type: str,
    period_start: date,
    period_end: date,
    basis: str,
    nature: str,
    source_id: str,
) -> str:
    """`observation_id` = UUID v5 da chave natural completa (contrato §3)."""
    return uuid5(
        "observation",
        entity_id,
        perimeter,
        indicator_id,
        indicator_version,
        period_type,
        period_start.isoformat(),
        period_end.isoformat(),
        basis,
        nature,
        source_id,
    )


def utcnow() -> datetime:
    return datetime.now(UTC)


def to_utc(dt: datetime) -> datetime:
    """Datetime ingênuo é tratado como UTC (registrado como aviso pela ingestão)."""
    return dt.replace(tzinfo=UTC) if dt.tzinfo is None else dt.astimezone(UTC)


def most_restrictive(levels) -> str | None:
    known = [lv for lv in levels if lv in RESTRICTION_LEVELS]
    return max(known, key=RESTRICTION_LEVELS.index) if known else None


def new_run_id(kind: str) -> str:
    now = datetime.now(UTC)
    return f"{now:%Y%m%dT%H%M%S%fZ}-{kind}-{uuid.uuid4().hex[:6]}"
