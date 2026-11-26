"""Carga, integridade referencial, filtros e CLI (dados sintéticos)."""

from __future__ import annotations

import copy

import pytest

from seib.registry.cli import main
from seib.registry.loader import RegistryError, load_registry
from seib.registry.query import filter_coverage, filter_entries, stats


def _variant(base: dict, **changes) -> dict:
    out = copy.deepcopy(base)
    out.update(changes)
    return out


def test_loads_synthetic_registry(make_registry):
    reg = load_registry(make_registry())
    assert [e.id for e in reg.sources] == ["fonte-sintetica"]
    assert [e.id for e in reg.repositories] == ["lib-sintetica"]
    assert reg.get("lib-sintetica").code_license == "MIT"
    assert reg.origin["fonte-sintetica"] == "sources/a.yaml"


def test_missing_directory_is_an_error(tmp_path):
    with pytest.raises(RegistryError):
        load_registry(tmp_path / "nao-existe")


def test_duplicate_id_across_registries(make_registry, source, repo):
    repo["id"] = source["id"]
    with pytest.raises(RegistryError, match="duplicado"):
        load_registry(make_registry(sources=[source], repos=[repo], links=[]))


def test_entry_in_wrong_registry(make_registry, source, repo):
    with pytest.raises(RegistryError, match="pertence a repositories"):
        load_registry(make_registry(sources=[source, repo], repos=[]))


def test_unknown_indicator_reference(make_registry, source):
    source["related_indicators"] = ["E-NAO-EXISTE"]
    with pytest.raises(RegistryError, match="desconhecido"):
        load_registry(make_registry(sources=[source]))


def test_coverage_must_point_to_existing_source(make_registry, link):
    link["source_id"] = "fonte-fantasma"
    with pytest.raises(RegistryError, match="não existe no Source Registry"):
        load_registry(make_registry(links=[link]))


def test_coverage_cannot_point_to_a_repository(make_registry, link):
    link["source_id"] = "lib-sintetica"
    with pytest.raises(RegistryError, match="não existe no Source Registry"):
        load_registry(make_registry(links=[link]))


def test_duplicate_coverage_link(make_registry, link):
    with pytest.raises(RegistryError, match="relação duplicada"):
        load_registry(make_registry(links=[link, link]))


def test_all_errors_are_reported_together(make_registry, source, link):
    source["related_indicators"] = ["E-NAO-EXISTE"]
    link["source_id"] = "fonte-fantasma"
    with pytest.raises(RegistryError) as exc:
        load_registry(make_registry(sources=[source], links=[link]))
    assert len(exc.value.errors) == 2


def test_invalid_yaml_root_key(make_registry):
    root = make_registry()
    (root / "sources" / "b.yaml").write_text("itens: []\n", encoding="utf-8")
    with pytest.raises(RegistryError, match="única chave 'entries'"):
        load_registry(root)


@pytest.fixture
def mixed(make_registry, source, repo):
    paid = _variant(
        source,
        id="provedor-pago",
        name="Provedor Pago",
        entry_type="commercial_provider",
        category="esg_ratings",
        cost="paid",
        data_openness="proprietary",
        data_license="Contrato",
        storage_permission="internal_only",
        redistribution_permission="prohibited",
        priority="P2",
        integration_status="blocked",
        related_indicators=[],
    )
    apache = _variant(repo, id="lib-apache", code_license="Apache-2.0", priority="P0")
    return load_registry(make_registry(sources=[source, paid], repos=[repo, apache]))


@pytest.mark.parametrize(
    ("filters", "expected"),
    [
        ({}, {"fonte-sintetica", "provedor-pago", "lib-sintetica", "lib-apache"}),
        ({"category": "esg_ratings"}, {"provedor-pago"}),
        ({"cost": "paid"}, {"provedor-pago"}),
        ({"cost": "free"}, {"fonte-sintetica", "lib-sintetica", "lib-apache"}),
        ({"code_license": "apache"}, {"lib-apache"}),
        ({"code_openness": "open_source"}, {"lib-sintetica", "lib-apache"}),
        ({"data_openness": "proprietary"}, {"provedor-pago"}),
        ({"priority": "P0"}, {"lib-apache"}),
        ({"status": "blocked"}, {"provedor-pago"}),
        ({"entry_type": "library", "priority": "P1"}, {"lib-sintetica"}),
        ({"indicator": "x-fin"}, {"fonte-sintetica"}),
        ({"text": "PAGO"}, {"provedor-pago"}),
        ({"cost": "paid", "code_openness": "open_source"}, set()),
    ],
)
def test_filters(mixed, filters, expected):
    assert {e.id for e in filter_entries(mixed.entries, **filters)} == expected


def test_open_code_and_open_data_are_filtered_independently(mixed):
    open_code = {e.id for e in filter_entries(mixed.entries, code_openness="open_source")}
    open_data = {e.id for e in filter_entries(mixed.entries, data_openness="open_with_conditions")}
    assert open_code.isdisjoint(open_data)


def test_coverage_filter_and_stats(mixed):
    assert len(filter_coverage(mixed.coverage, indicator="x-fin", level="potential")) == 1
    assert filter_coverage(mixed.coverage, level="confirmed") == []
    assert stats(mixed.entries)["cost"] == {"free": 3, "paid": 1}


def test_cli_validate_list_show_export(make_registry, capsys, tmp_path):
    root = str(make_registry())
    assert main(["--registry-dir", root, "validate"]) == 0
    assert "1 fontes, 1 repositórios" in capsys.readouterr().out

    assert main(["--registry-dir", root, "list", "--registry", "repositories"]) == 0
    out = capsys.readouterr().out
    assert "lib-sintetica" in out and "fonte-sintetica" not in out

    assert main(["--registry-dir", root, "show", "fonte-sintetica"]) == 0
    assert "X-FIN: potential" in capsys.readouterr().out
    assert main(["--registry-dir", root, "show", "inexistente"]) == 1
    capsys.readouterr()

    assert main(["--registry-dir", root, "coverage", "--gaps"]) == 0
    assert "1 de 1 tema(s)" in capsys.readouterr().out

    out_file = tmp_path / "out" / "r.csv"
    assert main(["--registry-dir", root, "export", "--out", str(out_file)]) == 0
    lines = out_file.read_text(encoding="utf-8").splitlines()
    assert lines[0].startswith("id,name,entry_type") and len(lines) == 3


def test_cli_reports_invalid_registry(make_registry, source, capsys):
    source["cost"] = "gratis"
    assert main(["--registry-dir", str(make_registry(sources=[source], links=[])), "validate"]) == 2
    assert "Registry inválido" in capsys.readouterr().err


# --- Regressões da revisão de engenharia (2026-11-16) -----------------------------------


def test_duplicate_yaml_key_is_rejected(make_registry):
    root = make_registry()
    path = root / "indicators" / "a.yaml"
    path.write_text(
        "themes:\n  - id: X-FIN\n    pillar: X\n    name: Primeiro\n    name: Segundo\n"
        "    description: Tema sintético.\n",
        encoding="utf-8",
    )
    with pytest.raises(RegistryError, match="chave duplicada 'name'"):
        load_registry(root)


@pytest.mark.parametrize("permission", ["unknown", "prohibited"])
def test_approval_requires_known_storage_permission(make_registry, source, permission):
    source.update(
        integration_status="approved",
        storage_permission=permission,
        verification_status="partially_verified",
    )
    with pytest.raises(RegistryError, match="exige permissão de armazenamento"):
        load_registry(make_registry(sources=[source]))


def test_evidence_cannot_be_newer_than_last_verified(make_registry, source):
    source["last_verified"] = "2026-11-10"
    with pytest.raises(RegistryError, match="posterior a 'last_verified'"):
        load_registry(make_registry(sources=[source]))


def test_related_indicators_must_be_unique(make_registry, source):
    source["related_indicators"] = ["X-FIN", "X-FIN"]
    with pytest.raises(RegistryError, match="itens repetidos"):
        load_registry(make_registry(sources=[source]))


def test_cli_gaps_refuses_other_filters(make_registry, capsys):
    root = str(make_registry())
    assert main(["--registry-dir", root, "coverage", "--gaps", "--indicator", "X-FIN"]) == 2
    assert "--gaps não pode ser combinado" in capsys.readouterr().err
