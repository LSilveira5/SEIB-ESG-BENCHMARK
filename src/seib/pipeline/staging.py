"""Modelos Pydantic das fichas de staging e leitura tolerante dos JSONL.

Formato: docs/phase-2/02_COLLECTION_PROTOCOL.md §4 e §6. O formato NÃO é alterado aqui;
a leitura é tolerante:
* lê `documents*.jsonl`, `observations*.jsonl` e `coverage_notes*.jsonl` de cada
  `data/staging/<entity_id>/`;
* campos desconhecidos são ignorados e reportados como aviso (não rejeitam a linha);
* campos opcionais fora do protocolo aceitos: `version_reason`, `indicator_version`,
  `value_bool`, `value_text` (observação) e `assurance_level` (documento);
* linha que não é JSON válido, ou que falha no modelo, é REJEITADA com motivo — nunca
  descartada em silêncio.
"""

from __future__ import annotations

import fnmatch
import json
import math
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

from seib.pipeline import ids

PERIMETER_SYNONYMS = {"global": "group"}

# Decisão do architect (2026-11-16): proposed_metrics*.jsonl tem o formato de observação.
FILE_KINDS = {
    "documents": ("documents*.jsonl",),
    "observations": ("observations*.jsonl", "proposed_metrics*.jsonl"),
    "coverage_notes": ("coverage_notes*.jsonl",),
}


class _Row(BaseModel):
    model_config = ConfigDict(extra="ignore", str_strip_whitespace=False)


def _blank_to_none(v):
    return None if isinstance(v, str) and not v.strip() else v


class StagedDocument(_Row):
    document_id: str
    source_id: str = Field(min_length=1)
    origin_url: str = Field(min_length=1)
    title: str | None = None
    doc_type: Literal[ids.DOC_TYPES]  # type: ignore[valid-type]
    issuer_entity_id: str | None = None
    reference_period: str | None = None
    language: str | None = None
    published_at: date | None = None
    collected_at: datetime
    collected_by: str = Field(min_length=1)
    local_path: str = Field(min_length=1)
    bytes: int | None = Field(default=None, ge=0)
    restriction_level: Literal[ids.RESTRICTION_LEVELS]  # type: ignore[valid-type]
    assurance_level: Literal["audited", "reasonable_assurance", "limited_assurance", "none"] | None = None

    _blank = field_validator(
        "published_at", "issuer_entity_id", "reference_period", "language", "title", mode="before"
    )(_blank_to_none)

    @field_validator("document_id", mode="before")
    @classmethod
    def _sha(cls, v):
        v = str(v).strip().lower()
        if not ids.SHA256_RE.match(v):
            raise ValueError("document_id deve ser sha256 hexadecimal (64 caracteres)")
        return v

    @field_validator("origin_url")
    @classmethod
    def _url(cls, v):
        if not (v.startswith(("http://", "https://")) or v.startswith("user-provided:")):
            raise ValueError("origin_url deve ser http(s):// ou user-provided:<nome>")
        return v


class StagedObservation(_Row):
    entity_id: str
    perimeter: str
    indicator_id: str
    indicator_version: str | None = None
    period_type: Literal[ids.PERIOD_TYPES]  # type: ignore[valid-type]
    period_start: date
    period_end: date
    # Decisão do architect (2026-11-16): texto livre normalizado (minúsculas, sem espaços
    # nas pontas). ids.BASES é o vocabulário recomendado; fora dele vira alerta (C-04).
    basis: str = Field(min_length=1)
    nature: str
    value_type: Literal[ids.VALUE_TYPES]  # type: ignore[valid-type]
    value_raw: str | None = None
    value_num: float | None = None
    value_bool: bool | None = None
    value_text: str | None = None
    unit_reported: str | None = None
    scale_reported: str | None = None
    currency_reported: str | None = None
    source_id: str
    document_id: str
    page: int | None = Field(default=None, ge=1)
    section: str | None = None
    table_ref: str | None = None
    text_excerpt: str | None = None
    published_at: date | None = None
    collected_at: datetime
    extraction_method: str
    extractor: str = Field(min_length=1)
    comparability_flags: list[str] = Field(default_factory=list)
    notes: str | None = None
    version_reason: Literal[ids.VERSION_REASONS] | None = None  # type: ignore[valid-type]

    _blank = field_validator(
        "unit_reported",
        "scale_reported",
        "currency_reported",
        "section",
        "table_ref",
        "text_excerpt",
        "published_at",
        "notes",
        "value_text",
        "indicator_version",
        mode="before",
    )(_blank_to_none)

    @field_validator("basis", mode="before")
    @classmethod
    def _norm_basis(cls, v):
        return v.strip().lower() if isinstance(v, str) else v

    @field_validator("value_raw", mode="before")
    @classmethod
    def _raw_as_text(cls, v):
        # value_raw é texto como publicado; números JSON são aceitos e guardados como texto.
        if v is None:
            return None
        return v if isinstance(v, str) else json.dumps(v)

    @field_validator("value_num")
    @classmethod
    def _finite(cls, v):
        if v is not None and (math.isnan(v) or math.isinf(v)):
            raise ValueError("value_num deve ser finito")
        return v

    @field_validator("document_id", mode="before")
    @classmethod
    def _sha(cls, v):
        return str(v).strip().lower()

    @field_validator("comparability_flags", mode="before")
    @classmethod
    def _flags(cls, v):
        if v is None:
            return []
        return [v] if isinstance(v, str) else v


class StagedCoverageNote(_Row):
    entity_id: str
    indicator_id: str
    period_end: date | None = None
    source_id: str | None = None
    document_id: str | None = None
    status: Literal[ids.COVERAGE_NOTE_STATUSES]  # type: ignore[valid-type]
    granularity_available: str | None = None
    evidence_location: str | None = None
    rationale: str = Field(min_length=3)
    gap: str | None = None
    collected_at: datetime
    collector: str = Field(min_length=1)

    _blank = field_validator(
        "period_end",
        "source_id",
        "document_id",
        "granularity_available",
        "evidence_location",
        "gap",
        mode="before",
    )(_blank_to_none)

    @field_validator("document_id", mode="before")
    @classmethod
    def _sha(cls, v):
        return None if v is None else str(v).strip().lower()


MODELS = {"documents": StagedDocument, "observations": StagedObservation, "coverage_notes": StagedCoverageNote}


@dataclass
class StagedRow:
    kind: str  # documents | observations | coverage_notes
    entity_dir: str
    file: str  # caminho relativo à raiz de staging
    line: int
    raw: str
    model: BaseModel | None = None
    data: dict = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def fingerprint(self) -> str:
        return ids.sha256_text(ids.canonical_json(self.data) if self.data else self.raw)


def _fmt(exc: ValidationError) -> str:
    return "; ".join(f"{'.'.join(map(str, e['loc'])) or '<linha>'}: {e['msg']}" for e in exc.errors())


def read_staging(staging_root: Path, exclude: list[str] | tuple[str, ...] = ()) -> list[StagedRow]:
    """Lê todas as fichas, em ordem determinística (entidade, arquivo, linha).

    `exclude`: padrões glob comparados ao caminho relativo `<entidade>/<arquivo>` e ao nome do
    arquivo (ex.: `*.gap.jsonl`, `lojas-renner/observations.jsonl`) — para não ingerir fichas
    que outros agentes ainda estão gravando.
    """
    staging_root = Path(staging_root)
    rows: list[StagedRow] = []
    if not staging_root.is_dir():
        return rows
    # Diretórios iniciados por "_" (ex.: _controversies) têm outro formato: ignorados.
    for entity_dir in sorted(p for p in staging_root.iterdir() if p.is_dir() and not p.name.startswith("_")):
        for kind, patterns in FILE_KINDS.items():
            for path in sorted({f for pattern in patterns for f in entity_dir.glob(pattern)}):
                rel = path.relative_to(staging_root).as_posix()
                if any(fnmatch.fnmatch(rel, pat) or fnmatch.fnmatch(path.name, pat) for pat in exclude):
                    continue
                # "replace": coletores podem estar gravando; linha parcial vira JSON inválido (rejeitada).
                text = path.read_text(encoding="utf-8-sig", errors="replace")
                for n, line in enumerate(text.splitlines(), start=1):
                    if not line.strip():
                        continue
                    row = StagedRow(kind=kind, entity_dir=entity_dir.name, file=rel, line=n, raw=line)
                    try:
                        data = json.loads(line)
                    except json.JSONDecodeError as exc:
                        row.errors.append(f"json_invalido: {exc.msg} (coluna {exc.colno})")
                        rows.append(row)
                        continue
                    if not isinstance(data, dict):
                        row.errors.append("json_invalido: a linha não é um objeto")
                        rows.append(row)
                        continue
                    if (
                        kind == "observations"
                        and isinstance(data.get("perimeter"), str)
                        and data["perimeter"].strip().lower() in PERIMETER_SYNONYMS
                    ):
                        # pendência 2026-11-16: `global` é sinônimo de `group` (com alerta); a linha
                        # bruta continua preservada no staging
                        original = data["perimeter"]
                        data["perimeter"] = PERIMETER_SYNONYMS[original.strip().lower()]
                        row.warnings.append(f"perimetro_sinonimo: {original!r} tratado como {data['perimeter']!r}")
                    row.data = data
                    model = MODELS[kind]
                    unknown = sorted(set(data) - set(model.model_fields))
                    if unknown:
                        row.warnings.append(f"campos_ignorados: {', '.join(unknown)}")
                    try:
                        row.model = model.model_validate(data)
                    except ValidationError as exc:
                        row.errors.append(f"schema: {_fmt(exc)}")
                    rows.append(row)
    return rows
