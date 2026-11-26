"""Pendências menores da ingestão (2026-11-16): --exclude, perímetro `global` e margem
publicada `adjusted`. Dados SINTÉTICOS."""

from __future__ import annotations

import json

from seib.pipeline.staging import read_staging
from seib.pipeline.validation import ADJUSTED_DERIVED_FLAG, PUBLISHED_DERIVED_BASES


def _write(root, entity, name, rec):
    p = root / entity / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(rec) + "\n", encoding="utf-8")


def test_exclude_patterns_skip_files_being_written(tmp_path):
    _write(tmp_path, "acme", "observations.jsonl", {"x": 1})
    _write(tmp_path, "acme", "observations.gap.jsonl", {"x": 2})
    _write(tmp_path, "beta", "observations.jsonl", {"x": 3})
    files = {r.file for r in read_staging(tmp_path)}
    assert files == {"acme/observations.jsonl", "acme/observations.gap.jsonl", "beta/observations.jsonl"}
    files = {r.file for r in read_staging(tmp_path, exclude=["*.gap.jsonl", "beta/observations.jsonl"])}
    assert files == {"acme/observations.jsonl"}


def test_global_perimeter_is_synonym_of_group_with_warning(tmp_path):
    _write(tmp_path, "acme", "observations.jsonl", {"entity_id": "acme", "perimeter": "Global"})
    row = read_staging(tmp_path)[0]
    assert row.data["perimeter"] == "group"
    assert any(w.startswith("perimetro_sinonimo") for w in row.warnings)
    assert json.loads(row.raw)["perimeter"] == "Global"  # linha bruta preservada


def test_adjusted_published_margin_is_accepted_and_flagged():
    assert PUBLISHED_DERIVED_BASES == ("as_reported", "adjusted")
    assert "adjusted" in ADJUSTED_DERIVED_FLAG
