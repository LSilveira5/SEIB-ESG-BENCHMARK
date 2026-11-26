"""Pipeline staging -> Silver -> Gold. Todos os dados são SINTÉTICOS e ficam em tmp_path."""

from __future__ import annotations

import copy
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import polars as pl
import pytest

from seib.pipeline import schemas
from seib.pipeline.calculate import CalculationConfig, calculate
from seib.pipeline.coverage import build_matrix
from seib.pipeline.ingest import ingest
from seib.pipeline.paths import Paths
from seib.pipeline.storage import COMMIT_LOG, SilverStore, StorageError
from seib.pipeline.validation import check_silver_integrity
from seib.pipeline.values import all_versions, current_values
from seib.pipeline.verification import VerificationError, record_verification, sample_for_audit
from seib.registry.catalog import Entity, Metric, load_dictionary_file
from seib.registry.loader import Registry
from seib.registry.models import RegistryEntry

from .conftest import ROOT, VALID_SOURCE

NOW = datetime(2026, 11, 16, 23, 0, tzinfo=timezone.utc)
_UNK = {"value": "unknown", "grade": "unknown"}


def _entity(eid: str) -> Entity:
    return Entity.model_validate(
        {
            "entity_id": eid,
            "display_name": eid.title(),
            "entity_type": "group",
            "peer_group": "core",
            "role": "teste",
            "as_of": "2026-11-16",
            **{
                k: _UNK
                for k in ("legal_name", "country_hq", "presentation_currency", "fiscal_year_end", "accounting_standard")
            },
        }
    )


def _source(sid: str, **kw) -> RegistryEntry:
    d = copy.deepcopy(VALID_SOURCE)
    d.update(
        {"id": sid, "category": "corporate_disclosure", "storage_permission": "allowed", "related_indicators": [], **kw}
    )
    return RegistryEntry.model_validate(d)


@pytest.fixture(scope="module")
def registry() -> Registry:
    _, indicators = load_dictionary_file(ROOT / "registry/indicators/dictionary/seib_data_dictionary_v1.0.yaml")
    metrics = [
        Metric(
            id="FIN-REVENUE",
            name="Receita",
            unit_kind="monetary",
            period_type="fiscal_year",
            collection="collected",
            version="1.0.0",
            status="candidate",
        ),
        Metric(
            id="FIN-EBITDA",
            name="EBITDA",
            unit_kind="monetary",
            period_type="fiscal_year",
            collection="collected",
            version="1.0.0",
            status="candidate",
        ),
        Metric(
            id="FIN-EBITDA-MARGIN",
            name="Margem",
            unit_kind="ratio",
            period_type="fiscal_year",
            collection="derived",
            derivation="cfg",
            version="1.0.0",
            status="candidate",
        ),
    ]
    return Registry(
        sources=(
            _source("acme-ri"),
            _source("fonte-proibida", storage_permission="prohibited", integration_status="blocked"),
        ),
        indicators=tuple(indicators),
        metrics=tuple(metrics),
        entities=(_entity("acme"), _entity("beta")),
    )


class Lab:
    """Ambiente sintético: data/raw, data/staging e Silver num diretório temporário."""

    def __init__(self, root: Path, registry: Registry):
        self.paths = Paths(project_root=root, data_root=root / "data")
        self.registry = registry
        self.store = SilverStore(self.paths.silver)

    def document(
        self, content: bytes, *, entity="acme", source="acme-ri", restricted=False, file="documents.jsonl", **kw
    ) -> str:
        sha = hashlib.sha256(content).hexdigest()
        base = self.paths.data_root / ("restricted/user-provided" if restricted else f"raw/{source}")
        path = base / sha[:2] / f"{sha}.pdf"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        rec = {
            "document_id": sha,
            "source_id": source,
            "origin_url": "user-provided:relatorio.pdf" if restricted else "https://example.org/ar.pdf",
            "title": "Relatório sintético",
            "doc_type": "annual_report",
            "issuer_entity_id": entity,
            "reference_period": "FY2025",
            "language": "pt",
            "published_at": "2026-03-01",
            "collected_at": "2026-11-16T10:00:00-03:00",
            "collected_by": "teste",
            "local_path": path.relative_to(self.paths.project_root).as_posix(),
            "bytes": len(content),
            "restriction_level": "restricted" if restricted else "internal",
        }
        rec.update(kw)
        self.append(entity, file, rec)
        return rec["document_id"]

    def observation(self, doc: str, *, entity="acme", file="observations.jsonl", **kw) -> dict:
        rec = {
            "entity_id": entity,
            "perimeter": "group",
            "indicator_id": "E11",
            "period_type": "fiscal_year",
            "period_start": "2025-01-01",
            "period_end": "2025-12-31",
            "basis": "na",
            "nature": "ai_extracted",
            "value_type": "numeric",
            "value_raw": "12,345",
            "value_num": 12345.0,
            "unit_reported": "tCO2e",
            "scale_reported": "units",
            "currency_reported": None,
            "source_id": "acme-ri",
            "document_id": doc,
            "page": 87,
            "section": "E1-6",
            "table_ref": "Table E1-6",
            "text_excerpt": "Scope 1 12,345",
            "published_at": "2026-03-01",
            "collected_at": "2026-11-16T10:05:00-03:00",
            "extraction_method": "ai_extraction",
            "extractor": "document-intelligence/teste",
            "comparability_flags": [],
            "notes": None,
        }
        rec.update(kw)
        self.append(entity, file, rec)
        return rec

    def note(self, *, entity="acme", **kw) -> dict:
        rec = {
            "entity_id": entity,
            "indicator_id": "E01",
            "period_end": "2025-12-31",
            "source_id": "acme-ri",
            "document_id": None,
            "status": "potential",
            "granularity_available": None,
            "evidence_location": None,
            "rationale": "a fonte publica esse tipo de dado",
            "gap": "não visto",
            "collected_at": "2026-11-16T10:00:00-03:00",
            "collector": "teste",
        }
        rec.update(kw)
        self.append(entity, "coverage_notes.jsonl", rec)
        return rec

    def append(self, entity: str, file: str, rec: dict | str) -> None:
        path = self.paths.staging / entity / file
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as fh:
            fh.write((rec if isinstance(rec, str) else json.dumps(rec, ensure_ascii=False)) + "\n")

    def ingest(self, **kw):
        return ingest(self.paths, self.registry, now=NOW, **kw)

    def table(self, name: str) -> pl.DataFrame:
        return self.store.read(name)

    def values(self) -> pl.DataFrame:
        return current_values(self.store, self.registry)


@pytest.fixture
def lab(tmp_path, registry) -> Lab:
    return Lab(tmp_path, registry)


def _codes(res) -> set[str]:
    return set(res.rejection_codes())


# --------------------------------------------------------------------- ingestão básica


def test_ingest_writes_silver_with_provenance(lab):
    doc = lab.document(b"%PDF-1 sintetico A")
    lab.observation(doc)
    res = lab.ingest()
    assert res.committed and not res.rejected
    assert lab.table("observation").height == 1
    v = lab.table("observation_version").row(0, named=True)
    assert v["version_reason"] == "original" and v["version_seq"] == 1 and v["value_raw"] == "12,345"
    ev = lab.table("evidence").row(0, named=True)
    assert ev["page"] == 87 and ev["document_id"] == doc and ev["located"] and ev["staging_line"] == 1
    assert lab.table("document").row(0, named=True)["document_id"] == doc
    assert check_silver_integrity(lab.store) == []


def test_reingest_is_idempotent(lab):
    doc = lab.document(b"%PDF-1 sintetico A")
    lab.observation(doc)
    lab.note()
    first = lab.ingest()
    sizes = {t: lab.table(t).height for t in schemas.SCHEMAS}
    commits = len(lab.store.commits())
    second = lab.ingest()
    assert first.committed and second.committed and not second.rejected
    assert {t: lab.table(t).height for t in schemas.SCHEMAS} == sizes
    assert len(lab.store.commits()) == commits  # nada novo -> nenhum commit
    assert all(v == 0 for k, v in second.counts.items() if k.startswith("new_"))


def test_observation_id_is_deterministic(lab, tmp_path, registry):
    doc = lab.document(b"%PDF-1 sintetico A")
    lab.observation(doc)
    lab.ingest()
    other = Lab(tmp_path / "outro", registry)
    doc2 = other.document(b"%PDF-1 sintetico A")
    other.observation(doc2)
    other.ingest()
    assert (
        lab.table("observation")["observation_id"].to_list() == other.table("observation")["observation_id"].to_list()
    )


def test_reads_all_staging_file_variants(lab):
    doc = lab.document(b"%PDF-1 sintetico A", file="documents.opendb.jsonl")
    lab.observation(doc, file="observations.opendb.jsonl", indicator_id="E12")
    lab.observation(doc, indicator_id="E11")
    res = lab.ingest()
    assert not res.rejected and lab.table("observation").height == 2


# --------------------------------------------------------------------- versionamento


def test_conflict_within_same_document_keeps_both_and_is_excluded(lab):
    doc = lab.document(b"%PDF-1 sintetico A")
    lab.observation(doc)
    lab.observation(doc, value_raw="12,999", value_num=12999.0, page=88)
    res = lab.ingest()
    assert not res.rejected and len(res.conflicts) == 1 and res.conflicts[0]["kind"] == "same_document"
    vers = lab.table("observation_version").sort("version_seq")
    assert vers["value_num"].to_list() == [12345.0, 12999.0]  # ambas preservadas, nenhuma escolhida
    assert vers["version_reason"].to_list() == ["original", "conflicting_value"]
    assert lab.table("conflict").height == 1
    assert lab.values().height == 0  # fora da visão de valores
    cell = (
        build_matrix(lab.store, lab.registry)
        .filter((pl.col("indicator_id") == "E11") & (pl.col("entity_id") == "acme"))
        .row(0, named=True)
    )
    assert cell["status"] == "under_investigation" and "value conflict" in cell["comparability_alerts"]
    assert lab.ingest().counts["new_conflict"] == 0  # idempotente


def test_divergent_value_in_newer_document_is_inferred_restatement(lab):
    old = lab.document(b"%PDF-1 AR 2025", published_at="2026-03-01")
    new = lab.document(b"%PDF-1 AR 2026", published_at="2026-10-01")
    lab.observation(new, value_raw="12,500", value_num=12500.0)  # ordem do arquivo: o novo antes
    lab.observation(old)
    res = lab.ingest()
    assert not res.rejected and len(res.restatements) == 1 and res.restatements[0]["inferred"]
    vers = lab.table("observation_version").sort("version_seq")
    assert vers["value_num"].to_list() == [12345.0, 12500.0]
    assert vers["version_reason"].to_list() == ["original", "restatement"]
    assert lab.values()["value_normalized"].to_list() == [12500.0]


def test_older_document_after_newer_is_quarantined_and_reported(lab):
    # B-4 (auditoria 2026-11-17, decisão do architect): a reapresentação vinda de documento mais
    # antigo deixa de ir para a quarentena e entra em Silver como versão histórica não vigente.
    new = lab.document(b"%PDF-1 AR 2026", published_at="2026-10-01")
    lab.observation(new, value_raw="12,500", value_num=12500.0)
    lab.ingest()
    old = lab.document(b"%PDF-1 AR 2025", published_at="2026-03-01")
    lab.observation(old)
    res = lab.ingest()
    assert "reapresentacao_documento_anterior" not in _codes(res) and not res.rejected
    assert res.restatements[0]["reason"] == "older_document_after_newer"
    assert lab.table("observation_version").height == 2  # histórico preservado em Silver
    allv = all_versions(lab.store, lab.registry)
    assert allv.filter(pl.col("is_current"))["value_num"].to_list() == [12500.0]
    assert lab.values()["value_normalized"].to_list() == [12500.0]


def test_same_date_documents_with_divergent_values_are_conflict(lab):
    a = lab.document(b"%PDF-1 A", published_at="2026-03-01")
    b = lab.document(b"%PDF-1 B", published_at="2026-03-01")
    lab.observation(a)
    lab.observation(b, value_raw="1", value_num=1.0)
    res = lab.ingest()
    assert res.conflicts[0]["kind"] == "different_documents_same_or_unknown_date"
    assert lab.values().height == 0


def test_strict_mode_writes_nothing_on_any_rejection(lab):
    doc = lab.document(b"%PDF-1 sintetico A")
    lab.observation(doc)
    lab.observation(doc, indicator_id="E12", value_num=None)
    res = lab.ingest(strict=True)
    assert not res.committed and lab.table("observation").height == 0 and not lab.store.commits()


def test_restatement_creates_version_and_preserves_original(lab):
    doc1 = lab.document(b"%PDF-1 relatorio 2025")
    lab.observation(doc1)
    lab.ingest()
    doc2 = lab.document(b"%PDF-1 relatorio 2026")
    lab.observation(
        doc2,
        value_raw="12,500",
        value_num=12500.0,
        version_reason="restatement",
        published_at="2026-10-01",
        notes="reapresentado no AR seguinte",
    )
    res = lab.ingest()
    assert not res.rejected
    vers = lab.table("observation_version").sort("version_seq")
    assert vers.height == 2
    v1, v2 = vers.row(0, named=True), vers.row(1, named=True)
    assert v1["value_num"] == 12345.0 and v1["version_reason"] == "original"  # original intacta
    assert v2["supersedes_version_id"] == v1["version_id"] and v2["version_reason"] == "restatement"
    assert lab.values()["value_normalized"].to_list() == [12500.0]
    assert lab.ingest().counts["new_observation_version"] == 0  # reingestão após reapresentação
    assert check_silver_integrity(lab.store) == []


def test_same_value_from_other_document_adds_corroborating_evidence(lab):
    doc1 = lab.document(b"%PDF-1 A")
    doc2 = lab.document(b"%PDF-1 B")
    lab.observation(doc1)
    lab.observation(doc2, value_raw="12.345", page=5)
    res = lab.ingest()
    assert not res.rejected
    assert lab.table("observation_version").height == 1
    assert sorted(lab.table("evidence")["role"].to_list()) == ["corroborating", "primary"]


# --------------------------------------------------------------------- integridade


def test_missing_value_never_becomes_zero(lab):
    doc = lab.document(b"%PDF-1 A")
    lab.observation(doc, value_num=None, value_raw=None)
    lab.observation(doc, indicator_id="E12", value_num=None, value_raw="n/d")
    res = lab.ingest()
    assert "valor_ausente" in _codes(res)
    assert lab.table("observation").height == 0
    m = build_matrix(lab.store, lab.registry, years=[2025]).filter(
        (pl.col("entity_id") == "acme") & pl.col("indicator_id").is_in(["E11", "E12"])
    )
    assert set(m["status"].to_list()) == {"under_investigation"}
    assert lab.values().height == 0


@pytest.mark.parametrize(
    ("nature", "method"),
    [
        ("ai_extracted", "structured_import"),
        ("reported", "ai_extraction"),
        ("calculated", "manual_entry"),
        ("estimated", "manual_entry"),
    ],
)
def test_incompatible_nature_and_method_rejected(lab, nature, method):
    doc = lab.document(b"%PDF-1 A")
    lab.observation(doc, nature=nature, extraction_method=method)
    res = lab.ingest()
    assert _codes(res) & {"natureza_metodo_incompativeis", "natureza_invalida_no_staging"}
    assert lab.table("observation").height == 0


def test_document_hash_mismatch_rejects_document_and_rows(lab):
    doc = lab.document(b"%PDF-1 A", document_id="0" * 64)
    lab.observation(doc)
    res = lab.ingest()
    assert {"hash_divergente", "documento_invalido_ou_ausente"} <= _codes(res)
    assert lab.table("document").height == 0 and lab.table("observation").height == 0


def test_tampered_file_raises_integrity_alarm_on_reingest(lab):
    doc = lab.document(b"%PDF-1 A")
    lab.observation(doc)
    lab.ingest()
    path = next((lab.paths.data_root / "raw").rglob("*.pdf"))
    path.write_bytes(b"alterado")
    lab.observation(doc, indicator_id="E12")
    res = lab.ingest()
    assert "hash_divergente" in _codes(res)
    assert lab.table("observation").height == 1  # nada novo sobre documento adulterado


def test_reference_integrity_rules(lab):
    doc = lab.document(b"%PDF-1 A")
    lab.observation(doc, indicator_id="E99")
    lab.observation(doc, entity_id="beta")  # fora da pasta da entidade
    lab.observation(doc, perimeter="consolidado")
    lab.observation(doc, period_start="2026-01-01", period_end="2025-12-31")
    lab.observation(doc, indicator_id="FIN-REVENUE", unit_reported="BRL", currency_reported=None)
    lab.observation(doc, indicator_id="FIN-EBITDA-MARGIN", basis="na", unit_reported="%")
    lab.observation(doc, scale_reported=None)
    lab.observation(doc, collected_at="2027-01-01T00:00:00Z")
    res = lab.ingest()
    assert {
        "indicador_desconhecido",
        "entidade_fora_da_pasta",
        "perimetro_invalido",
        "periodo_invertido",
        "moeda_ausente",
        "metrica_derivada",
        "escala_invalida",
        "data_futura",
    } <= _codes(res)
    assert lab.table("observation").height == 0


def test_prohibited_and_unknown_sources_rejected(lab):
    doc = lab.document(b"%PDF-1 A", source="fonte-proibida")
    lab.observation(doc, source_id="fonte-proibida")
    lab.observation(doc, source_id="factset-export")
    res = lab.ingest()
    assert {"fonte_proibida", "fonte_bloqueada"} <= _codes(res)


def test_invalid_json_line_is_quarantined_not_dropped(lab):
    doc = lab.document(b"%PDF-1 A")
    lab.observation(doc)
    lab.append("acme", "observations.jsonl", '{"entity_id": "acme", "trunc')
    res = lab.ingest()
    assert "json_invalido" in _codes(res) and lab.table("observation").height == 1


def test_confirmed_requires_located_evidence(lab):
    doc = lab.document(b"%PDF-1 A")
    lab.observation(doc, page=None, table_ref=None, section=None, text_excerpt=None)
    lab.note(indicator_id="E11", status="potential")
    res = lab.ingest()
    assert "evidencia_nao_localizada" in _codes(res)
    cell = (
        build_matrix(lab.store, lab.registry)
        .filter((pl.col("indicator_id") == "E11") & (pl.col("entity_id") == "acme"))
        .row(0, named=True)
    )
    assert cell["status"] == "potential"  # nunca promovida a confirmed sem evidência
    lab.observation(doc, page=12)
    lab.ingest()
    cell = (
        build_matrix(lab.store, lab.registry)
        .filter((pl.col("indicator_id") == "E11") & (pl.col("entity_id") == "acme"))
        .row(0, named=True)
    )
    assert cell["status"] == "confirmed" and cell["evidence_location"] == "p.12"
    assert cell["evidence_class"] == "B" and cell["document_id"] == doc


def test_not_available_note_requires_reading(lab):
    doc = lab.document(b"%PDF-1 A")
    lab.note(status="not_available")
    lab.note(status="not_available", indicator_id="E02", document_id=doc, evidence_location="seção E1, p. 80-95")
    res = lab.ingest()
    assert "not_available_sem_leitura" in _codes(res)
    assert lab.table("coverage_note").height == 1


# --------------------------------------------------------------------- verificação


def test_verification_does_not_change_version(lab):
    doc = lab.document(b"%PDF-1 A")
    lab.observation(doc)
    lab.ingest()
    before = lab.table("observation_version")
    vid = before["version_id"][0]
    with pytest.raises(VerificationError):
        record_verification(
            lab.store,
            version_id=vid,
            outcome="confirmed",
            method="second_extraction",
            verifier="document-intelligence/teste",
            verifier_type="agent",
        )
    record_verification(
        lab.store,
        version_id=vid,
        outcome="confirmed",
        method="second_extraction",
        verifier="independent-auditor",
        verifier_type="agent",
    )
    after = lab.table("observation_version")
    assert after.equals(before)
    row = lab.values().row(0, named=True)
    assert row["verification_status"] == "confirmed" and row["nature"] == "ai_extracted"
    record_verification(
        lab.store,
        version_id=vid,
        outcome="rejected",
        method="human_vs_document",
        verifier="analista",
        verifier_type="human",
    )
    assert lab.values().height == 0  # rejeitada sai da visão vigente
    assert lab.table("observation_version").equals(before)
    with pytest.raises(VerificationError):
        record_verification(
            lab.store,
            version_id=vid,
            outcome="corrected",
            method="human_vs_document",
            verifier="analista",
            verifier_type="human",
        )


def test_sample_for_audit_is_deterministic(lab):
    doc = lab.document(b"%PDF-1 A")
    for ind in ("E11", "E12", "E13", "E14", "E18"):
        lab.observation(doc, indicator_id=ind)
    lab.ingest()
    a = sample_for_audit(lab.store, lab.registry, n=3, seed=7)
    b = sample_for_audit(lab.store, lab.registry, n=3, seed=7)
    assert a.height == 3 and a["version_id"].to_list() == b["version_id"].to_list()


# --------------------------------------------------------------------- normalização, cálculo, restrição


def test_scale_and_unit_normalization(lab):
    doc = lab.document(b"%PDF-1 A")
    lab.observation(
        doc,
        indicator_id="FIN-REVENUE",
        value_raw="1.234,5",
        value_num=1234.5,
        unit_reported="BRL",
        scale_reported="thousands",
        currency_reported="BRL",
        basis="na",
    )
    lab.observation(doc, indicator_id="E01", value_raw="2.000", value_num=2000.0, unit_reported="kWh")
    lab.ingest()
    v = {r["indicator_id"]: r for r in lab.values().iter_rows(named=True)}
    assert v["FIN-REVENUE"]["value_normalized"] == pytest.approx(1_234_500.0)
    assert v["FIN-REVENUE"]["currency_normalized"] == "BRL"
    assert v["E01"]["value_normalized"] == pytest.approx(2.0) and v["E01"]["unit_normalized"] == "MWh"
    tr = lab.table("transformation")
    assert set(tr["kind"].to_list()) == {"scale", "unit_conversion"}


def _fin(lab, doc, ind, value, year, **kw):
    lab.observation(
        doc,
        indicator_id=ind,
        value_raw=str(value),
        value_num=float(value),
        unit_reported="BRL",
        scale_reported="millions",
        currency_reported="BRL",
        period_start=f"{year}-01-01",
        period_end=f"{year}-12-31",
        **kw,
    )


CFG = CalculationConfig.model_validate(
    {
        "version": 1,
        "rules": [
            {
                "id": "FIN-EBITDA-MARGIN",
                "rule_version": "1.0.0",
                "kind": "ratio",
                "output_indicator": "FIN-EBITDA-MARGIN",
                "numerator": "FIN-EBITDA",
                "denominator": "FIN-REVENUE",
                "denominator_neutral_bases": ["na", "as_reported"],
            }
        ],
    }
)


def test_ratio_calculation_with_lineage_and_no_imputation(lab):
    doc = lab.document(b"%PDF-1 A")
    _fin(lab, doc, "FIN-EBITDA", 300, 2025, basis="post_ifrs16")
    _fin(lab, doc, "FIN-REVENUE", 1000, 2025, basis="na")
    _fin(lab, doc, "FIN-EBITDA", 250, 2024, basis="post_ifrs16")  # sem receita em 2024
    lab.ingest()
    res = calculate(lab.store, lab.registry, CFG)
    assert len(res.created) == 1 and res.created[0]["value"] == pytest.approx(0.3)
    assert any(s["reason"].startswith("denominador_ausente") for s in res.skipped)
    allv = all_versions(lab.store, lab.registry)
    calc = allv.filter(pl.col("nature") == "calculated").row(0, named=True)
    assert calc["basis"] == "post_ifrs16" and calc["document_id"] is None
    ti = lab.table("transformation_input")
    inputs = set(
        allv.filter(pl.col("indicator_id").is_in(["FIN-EBITDA", "FIN-REVENUE"]) & (pl.col("fiscal_year") == 2025))[
            "version_id"
        ].to_list()
    )
    assert set(ti["input_version_id"].to_list()) == inputs
    assert allv.filter((pl.col("indicator_id") == "FIN-EBITDA-MARGIN") & (pl.col("fiscal_year") == 2024)).height == 0
    assert len(calculate(lab.store, lab.registry, CFG).created) == 0  # idempotente
    cell = (
        build_matrix(lab.store, lab.registry)
        .filter((pl.col("indicator_id") == "FIN-EBITDA-MARGIN") & (pl.col("fiscal_year") == 2025))
        .row(0, named=True)
    )
    assert cell["status"] == "indirect" and cell["evidence_class"] == "B"
    assert check_silver_integrity(lab.store) == []


def test_recalculation_after_restatement_creates_new_version(lab):
    doc = lab.document(b"%PDF-1 A")
    _fin(lab, doc, "FIN-EBITDA", 300, 2025, basis="post_ifrs16")
    _fin(lab, doc, "FIN-REVENUE", 1000, 2025, basis="na")
    lab.ingest()
    calculate(lab.store, lab.registry, CFG)
    doc2 = lab.document(b"%PDF-1 B")
    _fin(lab, doc2, "FIN-REVENUE", 1200, 2025, basis="na", version_reason="restatement")
    lab.ingest()
    res = calculate(lab.store, lab.registry, CFG)
    assert res.created[0]["value"] == pytest.approx(0.25)
    margin = (
        all_versions(lab.store, lab.registry).filter(pl.col("indicator_id") == "FIN-EBITDA-MARGIN").sort("version_seq")
    )
    assert margin["version_reason"].to_list() == ["original", "recalculation"]
    assert margin["is_current"].to_list() == [False, True]


def test_currency_mismatch_blocks_calculation(lab):
    doc = lab.document(b"%PDF-1 A")
    _fin(lab, doc, "FIN-EBITDA", 300, 2025, basis="post_ifrs16")
    lab.observation(
        doc,
        indicator_id="FIN-REVENUE",
        value_raw="1000",
        value_num=1000.0,
        unit_reported="USD",
        scale_reported="millions",
        currency_reported="USD",
        basis="na",
    )
    lab.ingest()
    res = calculate(lab.store, lab.registry, CFG)
    assert not res.created and res.skipped[0]["reason"] == "moeda_ou_unidade_divergente"


def test_restricted_documents_propagate_restriction(lab):
    doc = lab.document(b"%PDF-1 fornecido", restricted=True)
    lab.observation(doc)
    bad = lab.document(b"%PDF-1 outro", restricted=True, restriction_level="internal")
    lab.observation(bad, indicator_id="E12")
    res = lab.ingest()
    assert "restricao_incoerente" in _codes(res)
    assert lab.values()["restriction_level"].to_list() == ["restricted"]
    cell = (
        build_matrix(lab.store, lab.registry)
        .filter((pl.col("indicator_id") == "E11") & (pl.col("entity_id") == "acme"))
        .row(0, named=True)
    )
    assert cell["restriction_level"] == "restricted"


# --------------------------------------------------------------------- armazenamento


def test_uncommitted_parts_and_torn_commit_lines_are_ignored(lab):
    doc = lab.document(b"%PDF-1 A")
    lab.observation(doc)
    lab.ingest()
    orphan = lab.paths.silver / "observation" / "part-orfa.parquet"
    lab.table("observation").write_parquet(orphan)  # parte sem commit (queda simulada)
    with (lab.paths.silver / COMMIT_LOG).open("a", encoding="utf-8") as fh:
        fh.write('{"run_id": "x", "parts": {"observation": "observation/part-or')  # linha truncada
    assert lab.table("observation").height == 1


def test_commit_refuses_existing_keys_and_invalid_frames(lab):
    doc = lab.document(b"%PDF-1 A")
    lab.observation(doc)
    lab.ingest()
    obs = lab.table("observation")
    with lab.store.lock():
        with pytest.raises(StorageError):
            lab.store.commit("run-dup", "test", {"observation": obs})
        bad = obs.with_columns(pl.lit("x" * 8).alias("observation_id"), pl.lit("inventada").alias("nature"))
        with pytest.raises(Exception):
            lab.store.commit("run-bad", "test", {"observation": bad})
    assert lab.table("observation").height == 1
    assert not (lab.paths.silver / "observation" / "part-run-bad.parquet").exists()


def test_writer_lock_is_exclusive(lab):
    with lab.store.lock():
        with pytest.raises(StorageError):
            with SilverStore(lab.paths.silver).lock():
                pass


def test_cli_smoke(tmp_path, capsys):
    """CLI sobre o registry real e um diretório de dados sintético vazio."""
    from seib.pipeline.cli import main

    data = str(tmp_path / "data")
    assert main(["--data-dir", data, "ingest"]) == 0
    assert main(["--data-dir", data, "status"]) == 0
    assert main(["--data-dir", data, "coverage", "--years", "2025"]) == 0
    assert (tmp_path / "data" / "gold" / "coverage_matrix.parquet").is_file()
    m = pl.read_parquet(tmp_path / "data" / "gold" / "coverage_matrix.parquet")
    from seib.registry.loader import load_registry

    reg = load_registry()
    assert m.height == len(reg.entities) * (len(reg.indicators) + len(reg.metrics)) and set(m["status"].to_list()) == {
        "under_investigation"
    }
    assert main(["--data-dir", data, "export", "--what", "values", "--out", str(tmp_path / "v.csv")]) == 0
    assert main(["--data-dir", data, "validate"]) == 0


def test_nonstandard_basis_is_tolerated_with_warning_but_not_merged(lab):
    doc = lab.document(b"%PDF-1 A")
    lab.observation(doc, basis="incl_leases")
    lab.observation(doc, basis="excl_leases", value_raw="1", value_num=1.0)
    lab.observation(doc, basis="  Adjusted_Pre_IFRS16 ", value_raw="2", value_num=2.0)
    lab.observation(doc, basis="   ")
    res = lab.ingest()
    assert _codes(res) == {"schema"}
    assert lab.table("observation").height == 3  # bases distintas -> observações distintas
    assert "adjusted_pre_ifrs16" in lab.table("observation")["basis"].to_list()
    assert any("basis_fora_do_vocabulario" in w["warning"] for w in res.warnings)
    cell = build_matrix(lab.store, lab.registry).filter(pl.col("indicator_id") == "E11").row(0, named=True)
    assert "nonstandard basis: incl_leases" in cell["comparability_alerts"]


def test_future_check_is_by_day_and_page_optional_with_section(lab):
    doc = lab.document(b"%PDF-1 A", collected_at="2026-11-16T23:59:00-03:00")  # instante > NOW, mesmo dia
    lab.observation(doc, collected_at="2026-11-16T23:59:00-03:00", page=None, table_ref=None, section="Highlights")
    lab.observation(doc, indicator_id="E12", collected_at="2026-11-18T00:00:00-03:00")
    res = lab.ingest()
    assert _codes(res) == {"data_futura"}
    assert lab.table("observation").height == 1


def test_proposed_metrics_files_and_underscore_dirs(lab, registry):
    doc = lab.document(b"%PDF-1 A")
    lab.observation(doc, file="proposed_metrics.opendb-research.jsonl", indicator_id="E13")
    lab.append("_controversies", "observations.jsonl", '{"formato": "outro"}')
    res = lab.ingest()
    assert not res.rejected and lab.table("observation").height == 1


def test_intensity_ratio_with_end_of_period_denominator(lab):
    doc = lab.document(b"%PDF-1 A")
    lab.observation(doc, indicator_id="E01", value_raw="5000", value_num=5000.0, unit_reported="MWh")
    lab.observation(
        doc,
        indicator_id="E02",
        period_type="instant",
        period_start="2025-12-31",
        period_end="2025-12-31",
        value_raw="50",
        value_num=50.0,
        unit_reported="clubs",
    )  # denominador sintético
    lab.ingest()
    cfg = CalculationConfig.model_validate(
        {
            "version": 1,
            "rules": [
                {
                    "id": "T",
                    "rule_version": "1.0.0",
                    "kind": "ratio",
                    "output_indicator": "FIN-EBITDA-MARGIN",
                    "numerator": "E01",
                    "denominator": "E02",
                    "denominator_period": "instant_at_period_end",
                    "require_same_unit": False,
                }
            ],
        }
    )
    res = calculate(lab.store, lab.registry, cfg)
    assert len(res.created) == 1 and res.created[0]["value"] == pytest.approx(100.0)
    calc = all_versions(lab.store, lab.registry).filter(pl.col("nature") == "calculated").row(0, named=True)
    assert "end-of-period" in calc["comparability_flags"]
    strict = CalculationConfig.model_validate(
        {"version": 1, "rules": [{**cfg.rules[0].model_dump(), "require_same_unit": True, "rule_version": "1.0.1"}]}
    )
    assert calculate(lab.store, lab.registry, strict).skipped[0]["reason"] == "moeda_ou_unidade_divergente"
