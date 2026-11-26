"""Fixtures compartilhadas. Todos os dados aqui são SINTÉTICOS."""

from __future__ import annotations

import copy
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]

VALID_SOURCE = {
    "id": "fonte-sintetica",
    "name": "Fonte Sintética",
    "entry_type": "dataset",
    "category": "regulatory",
    "provider": "Órgão Fictício de Teste",
    "url": "https://example.org/dados",
    "repository": None,
    "code_openness": "not_applicable",
    "code_license": None,
    "data_openness": "open_with_conditions",
    "data_license": "CC-BY-4.0",
    "access_type": "public_download",
    "authentication": "none",
    "cost": "free",
    "geographic_coverage": "Brasil",
    "historical_coverage": "2010–presente",
    "update_frequency": "mensal",
    "related_indicators": ["X-FIN"],
    "storage_permission": "allowed_with_conditions",
    "redistribution_permission": "allowed_with_conditions",
    "repo_activity": "not_applicable",
    "repo_activity_note": None,
    "integration_status": "cataloged",
    "priority": "P1",
    "last_verified": "2026-11-16",
    "verification_status": "verified",
    "evidence": [{"url": "https://example.org/licenca", "note": "Licença sintética.", "accessed": "2026-11-16"}],
    "limitations": None,
    "notes": None,
}

VALID_REPO = {
    **VALID_SOURCE,
    "id": "lib-sintetica",
    "name": "Lib Sintética",
    "entry_type": "library",
    "category": "data_engineering",
    "repository": "https://github.com/example/lib",
    "code_openness": "open_source",
    "code_license": "MIT",
    "data_openness": "not_applicable",
    "data_license": None,
    "access_type": "local_library",
    "related_indicators": [],
    "storage_permission": "not_applicable",
    "redistribution_permission": "not_applicable",
    "repo_activity": "active",
    "repo_activity_note": "Último release v1.0 em 2026-10-01 (sintético).",
}

VALID_THEME = {
    "id": "X-FIN",
    "pillar": "X",
    "name": "Fundamentos financeiros",
    "description": "Tema sintético para testes.",
}

VALID_LINK = {
    "indicator_ref": "X-FIN",
    "source_id": "fonte-sintetica",
    "coverage": "potential",
    "rationale": "A fonte cobre o tema em geral.",
    "limitations": "Não verificado para o escopo.",
    "evidence": [],
    "last_verified": "2026-11-16",
}


@pytest.fixture
def source() -> dict:
    return copy.deepcopy(VALID_SOURCE)


@pytest.fixture
def repo() -> dict:
    return copy.deepcopy(VALID_REPO)


@pytest.fixture
def link() -> dict:
    return copy.deepcopy(VALID_LINK)


@pytest.fixture
def make_registry(tmp_path):
    """Cria um diretório de registry sintético e devolve o caminho."""

    def _make(sources=None, repos=None, themes=None, links=None) -> Path:
        root = tmp_path / "registry"
        payload = {
            "sources/a.yaml": {"entries": [VALID_SOURCE] if sources is None else sources},
            "repositories/a.yaml": {"entries": [VALID_REPO] if repos is None else repos},
            "indicators/a.yaml": {"themes": [VALID_THEME] if themes is None else themes},
            "coverage/a.yaml": {"links": [VALID_LINK] if links is None else links},
        }
        for rel, doc in payload.items():
            path = root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(yaml.safe_dump(doc, allow_unicode=True), encoding="utf-8")
        return root

    return _make
