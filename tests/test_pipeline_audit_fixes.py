"""Correções pós-auditoria de 2026-11-17 no pipeline (B-2, B-3, B-4, B-8). Dados SINTÉTICOS."""

from __future__ import annotations

import polars as pl

from seib.pipeline import ids, schemas
from seib.pipeline.coverage import build_matrix
from seib.pipeline.ingest import ingest
from seib.pipeline.values import all_versions, current_values
from seib.pipeline.verification import record_verification

from .test_pipeline import lab, registry  # noqa: F401  (fixtures)


def _two_conflicting(lab):
    doc = lab.document(b"%PDF-1 conflito")
    lab.observation(doc)
    lab.observation(doc, value_raw="12,999", value_num=12999.0, page=88)
    lab.ingest()
    return lab.table("observation_version").sort("version_seq")


def test_b3_conflict_has_no_supersedes_and_both_versions_are_current(lab):
    vers = _two_conflicting(lab)
    assert vers["supersedes_version_id"].null_count() == 2
    allv = all_versions(lab.store, lab.registry)
    assert allv.filter(pl.col("is_current") & pl.col("in_conflict")).height == 2
    assert current_values(lab.store, lab.registry).height == 0


def test_b3_conflict_resolved_by_confirmed_plus_rejected(lab):
    vers = _two_conflicting(lab)
    a, b = vers["version_id"].to_list()
    record_verification(
        lab.store,
        version_id=a,
        outcome="confirmed",
        method="human_vs_document",
        verifier="revisor-humano",
        verifier_type="human",
    )
    assert current_values(lab.store, lab.registry).height == 0  # só confirmar uma não basta
    record_verification(
        lab.store,
        version_id=b,
        outcome="rejected",
        method="human_vs_document",
        verifier="revisor-humano",
        verifier_type="human",
    )
    vals = current_values(lab.store, lab.registry)
    assert vals["version_id"].to_list() == [a] and vals["verification_status"].to_list() == ["confirmed"]
    cell = (
        build_matrix(lab.store, lab.registry)
        .filter((pl.col("indicator_id") == "E11") & (pl.col("entity_id") == "acme"))
        .row(0, named=True)
    )
    assert cell["status"] == "confirmed"


def test_b4_older_document_kept_as_historical_version_in_any_order(lab):
    new = lab.document(b"%PDF-1 AR 2026", published_at="2026-10-01")
    old = lab.document(b"%PDF-1 AR 2025", published_at="2026-03-01")
    lab.observation(new, value_raw="12,500", value_num=12500.0)
    lab.ingest()
    lab.observation(old)
    lab.ingest()
    allv = all_versions(lab.store, lab.registry)
    assert allv.height == 2
    assert allv.filter(pl.col("is_current"))["value_num"].to_list() == [12500.0]
    assert allv.filter(~pl.col("is_current"))["value_num"].to_list() == [12345.0]


def test_b8_verify_is_idempotent(lab):
    doc = lab.document(b"%PDF-1 verif")
    lab.observation(doc)
    lab.ingest()
    vid = lab.table("observation_version")["version_id"][0]
    for _ in range(3):
        record_verification(
            lab.store,
            version_id=vid,
            outcome="confirmed",
            method="second_extraction",
            verifier="segundo-extrator",
            verifier_type="agent",
        )
    assert lab.table("verification_event").height == 1
    record_verification(
        lab.store,
        version_id=vid,
        outcome="rejected",
        method="second_extraction",
        verifier="segundo-extrator",
        verifier_type="agent",
    )
    assert lab.table("verification_event").height == 2  # resultado diferente gera evento


def test_b8_validate_writes_nothing_in_quarantine_or_reports(lab):
    lab.append("acme", "observations.jsonl", "{json invalido")
    res = ingest(lab.paths, lab.registry, dry_run=True)
    assert res.rejected and not res.committed
    assert res.quarantine_path.parent.name == "dry-run" and res.report_path.parent.name == "dry-run"
    assert not list(lab.paths.quarantine.glob("*.jsonl")) and not list(lab.paths.reports.glob("*.json"))


def test_b2_scoring_derivations_left_in_silver_are_ignored(lab):
    doc = lab.document(b"%PDF-1 base")
    lab.observation(doc)
    lab.ingest()
    base = lab.table("observation_version").row(0, named=True)
    oid = ids.uuid5("obs-calc")
    obs = lab.table("observation").row(0, named=True) | {
        "observation_id": oid,
        "nature": "calculated",
        "indicator_id": "E16",
        "run_id": "old",
    }
    ver = base | {
        "version_id": ids.uuid5("v-calc"),
        "observation_id": oid,
        "document_id": None,
        "extraction_method": None,
        "extractor": "seib.scoring.derive@0.1.0:harmonized_inputs",
        "run_id": "old",
        "value_fingerprint": "x",
    }
    with lab.store.lock():
        lab.store.commit(
            "old-score-derivation",
            "score_derivation",
            {
                "observation": schemas.frame("observation", [obs]),
                "observation_version": schemas.frame("observation_version", [ver]),
            },
        )
    assert "E16" not in set(current_values(lab.store, lab.registry)["indicator_id"].to_list())
    assert lab.table("observation_version").height == 2  # nada apagado de Silver
