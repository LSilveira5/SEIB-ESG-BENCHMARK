"""Regras do schema do registry (dados sintéticos)."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from seib.registry.models import CoverageLink, IndicatorTheme, RegistryEntry


def test_valid_source_and_repo(source, repo):
    assert RegistryEntry.model_validate(source).is_repository is False
    assert RegistryEntry.model_validate(repo).is_repository is True


def test_unknown_field_is_rejected(source):
    source["campo_inventado"] = "x"
    with pytest.raises(ValidationError):
        RegistryEntry.model_validate(source)


@pytest.mark.parametrize("bad_id", ["Maiuscula", "com espaco", "-inicio", "fim-", "a__b"])
def test_id_must_be_slug(source, bad_id):
    source["id"] = bad_id
    with pytest.raises(ValidationError):
        RegistryEntry.model_validate(source)


def test_evidence_is_mandatory(source):
    source["evidence"] = []
    with pytest.raises(ValidationError):
        RegistryEntry.model_validate(source)


def test_evidence_url_must_be_http(source):
    source["evidence"][0]["url"] = "ftp://example.org/x"
    with pytest.raises(ValidationError):
        RegistryEntry.model_validate(source)


def test_future_dates_are_rejected(source):
    source["last_verified"] = "2999-01-01"
    with pytest.raises(ValidationError, match="futuro"):
        RegistryEntry.model_validate(source)


def test_repository_requires_repo_url_and_activity(repo):
    repo["repository"] = None
    with pytest.raises(ValidationError, match="repository"):
        RegistryEntry.model_validate(repo)


def test_repository_requires_activity_note(repo):
    repo["repo_activity_note"] = None
    with pytest.raises(ValidationError, match="repo_activity"):
        RegistryEntry.model_validate(repo)


def test_open_source_requires_license(repo):
    repo["code_license"] = None
    with pytest.raises(ValidationError, match="code_license"):
        RegistryEntry.model_validate(repo)


def test_open_code_does_not_imply_open_data(repo):
    """Código aberto com dados proprietários é uma combinação válida e distinta."""
    repo.update(
        data_openness="proprietary",
        data_license="Contrato comercial",
        storage_permission="internal_only",
        redistribution_permission="prohibited",
    )
    entry = RegistryEntry.model_validate(repo)
    assert entry.code_openness == "open_source"
    assert entry.data_openness == "proprietary"


def test_open_data_requires_data_license(source):
    source["data_license"] = None
    with pytest.raises(ValidationError, match="data_license"):
        RegistryEntry.model_validate(source)


def test_commercial_provider_cannot_be_open_or_freely_redistributable(source):
    source.update(entry_type="commercial_provider", data_openness="open")
    with pytest.raises(ValidationError, match="commercial_provider"):
        RegistryEntry.model_validate(source)
    source.update(data_openness="proprietary", redistribution_permission="allowed")
    with pytest.raises(ValidationError, match="redistribuição"):
        RegistryEntry.model_validate(source)


def test_verified_is_incompatible_with_unknown(source):
    source["storage_permission"] = "unknown"
    with pytest.raises(ValidationError, match="unknown"):
        RegistryEntry.model_validate(source)
    source["verification_status"] = "partially_verified"
    assert RegistryEntry.model_validate(source).storage_permission == "unknown"


def test_theme_prefix_must_match_pillar():
    with pytest.raises(ValidationError):
        IndicatorTheme.model_validate(
            {"id": "E-GHG", "pillar": "S", "name": "Emissões", "description": "Tema sintético."}
        )


def test_confirmed_coverage_requires_evidence(link):
    link["coverage"] = "confirmed"
    with pytest.raises(ValidationError, match="evidência"):
        CoverageLink.model_validate(link)
    link["evidence"] = [{"url": "https://example.org/doc", "note": "Comprova.", "accessed": "2026-11-16"}]
    assert CoverageLink.model_validate(link).coverage == "confirmed"


def test_coverage_requires_rationale_and_limitations(link):
    link["limitations"] = ""
    with pytest.raises(ValidationError):
        CoverageLink.model_validate(link)


def test_coverage_level_is_closed_set(link):
    link["coverage"] = "provavel"
    with pytest.raises(ValidationError):
        CoverageLink.model_validate(link)
