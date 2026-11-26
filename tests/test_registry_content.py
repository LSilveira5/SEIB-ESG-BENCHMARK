"""Integridade do registry REAL versionado.

Estes testes verificam estrutura e regras do projeto. NÃO verificam a veracidade das
informações catalogadas — isso é trabalho de revisão (research / independent-auditor).
"""

from __future__ import annotations

from datetime import date

import pytest

from seib.registry.loader import load_registry

REQUESTED_REPOSITORIES = [
    "wilsonfreitas/brasa",
    "wilsonfreitas/brasa-templates",
    "dgunning/edgartools",
    "factset/enterprise-sdk",
    "OpenBB-finance/OpenBB",
    "docling-project/docling",
    "camelot-dev/camelot",
    "datalab-to/marker",
    "pymupdf/PyMuPDF",
    "Unstructured-IO/unstructured",
    "duckdb/duckdb",
    "pola-rs/polars",
    "unionai-oss/pandera",
    "dagster-io/dagster",
    "dbt-labs/dbt-core",
    "dlt-hub/dlt",
    "geopandas/geopandas",
    "gboeing/osmnx",
    "CLIMADA-project/climada_python",
    "postgis/postgis",
    "shapely/shapely",
    "rasterio/rasterio",
    "open-risk/awesome-sustainable-finance",
    "r2dii/r2dii.analysis",
]


@pytest.fixture(scope="module")
def reg():
    return load_registry()


def test_registry_loads_and_is_not_empty(reg):
    assert reg.sources and reg.repositories and reg.themes and reg.coverage


def test_no_connector_is_claimed_as_integrated(reg):
    """Não existe conector implementado: 'integrated' seria um conector fictício."""
    assert [e.id for e in reg.entries if e.integration_status == "integrated"] == []


def test_nothing_is_approved_without_a_recorded_decision(reg):
    assert [e.id for e in reg.entries if e.integration_status == "approved"] == []


@pytest.mark.parametrize("slug", REQUESTED_REPOSITORIES)
def test_every_requested_repository_was_investigated(reg, slug):
    haystack = " ".join(
        f"{e.repository} {e.notes or ''} {e.repo_activity_note or ''}" for e in reg.repositories
    ).lower()
    assert f"github.com/{slug}".lower() in haystack or slug.lower() in haystack


def test_factset_integrations_are_blocked(reg):
    """Acesso a APIs FactSet não está confirmado (ADR-0005)."""
    factset_code = [e for e in reg.entries if "factset" in e.id and e.entry_type in ("api", "library", "repository")]
    assert factset_code, "SDK/APIs FactSet devem estar catalogados"
    assert all(e.integration_status == "blocked" for e in factset_code)


def test_factset_data_is_never_open_or_redistributable(reg):
    factset = [e for e in reg.entries if "factset" in e.id]
    assert all(e.data_openness in ("proprietary", "restricted") for e in factset)
    assert all(e.redistribution_permission != "allowed" for e in factset)


def test_code_and_data_openness_are_actually_distinguished(reg):
    """O catálogo deve conter código aberto cujo dado NÃO é aberto."""
    assert any(
        e.code_openness == "open_source" and e.data_openness in ("proprietary", "restricted") for e in reg.entries
    )


def test_pure_tools_do_not_claim_data_permissions(reg):
    for e in reg.entries:
        if e.data_openness == "not_applicable":
            assert e.storage_permission == "not_applicable", e.id
            assert e.redistribution_permission == "not_applicable", e.id


def test_sources_are_not_marked_as_code(reg):
    for e in reg.sources:
        assert e.repo_activity in ("not_applicable", "unknown") or e.repository, e.id


def test_every_theme_has_at_least_one_coverage_link(reg):
    linked = {link.indicator_ref for link in reg.coverage}
    assert sorted(t.id for t in reg.themes if t.id not in linked) == []


def test_coverage_links_agree_with_related_indicators(reg):
    """Uma relação de cobertura positiva deve estar refletida na entrada da fonte."""
    declared = {e.id: set(e.related_indicators) for e in reg.sources}
    missing = [
        (link.source_id, link.indicator_ref)
        for link in reg.coverage
        if link.coverage in ("confirmed", "potential", "indirect")
        and link.indicator_ref not in declared[link.source_id]
    ]
    assert missing == []


def test_verification_dates_are_plausible(reg):
    floor = date(2026, 11, 1)  # o catálogo começou em novembro de 2026
    assert all(floor <= e.last_verified <= date.today() for e in reg.entries)
    assert all(floor <= link.last_verified <= date.today() for link in reg.coverage)


def test_evidence_does_not_point_to_placeholder_domains(reg):
    bad = [
        (e.id, ev.url)
        for e in reg.entries
        for ev in e.evidence
        if any(host in ev.url for host in ("example.org", "example.com", "exemplo.gov.br"))
    ]
    assert bad == []
