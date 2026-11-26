"""Indicator Registry (120 indicadores verbatim), catálogo FIN/CTX e entidades."""

from __future__ import annotations

import csv
import hashlib
import re

import pytest

from seib.registry.catalog import CSV_COLUMNS, Entity, EntityFact, load_dictionary_file
from seib.registry.cli import main
from seib.registry.loader import load_registry

from .conftest import ROOT

CSV_PATH = ROOT / "registry" / "indicators" / "original" / "SEIB_Data_Dictionary_v1.0.csv"
YAML_PATH = ROOT / "registry" / "indicators" / "dictionary" / "seib_data_dictionary_v1.0.yaml"


@pytest.fixture(scope="module")
def reg():
    return load_registry()


def test_round_trip_is_verbatim():
    with CSV_PATH.open(encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.reader(fh))
    assert rows[0] == list(CSV_COLUMNS) and len(CSV_COLUMNS) == 18
    source, indicators = load_dictionary_file(YAML_PATH)
    assert len(indicators) == 120 == len(rows) - 1
    for ind, row in zip(indicators, rows[1:], strict=True):
        assert ind.csv_row() == row  # 18 campos idênticos, caractere a caractere
        assert ind.version == "1.0.0" and ind.status == "candidate"
        assert ind.source_file == "registry/indicators/original/SEIB_Data_Dictionary_v1.0.csv"
    digest = hashlib.sha256(CSV_PATH.read_bytes()).hexdigest()
    assert source["sha256"] == digest and all(i.source_sha256 == digest for i in indicators)
    sums = (CSV_PATH.parent / "SHA256SUMS").read_text(encoding="utf-8")
    assert f"{digest} *SEIB_Data_Dictionary_v1.0.csv" in sums


def test_ids_and_pillars_intact():
    _, indicators = load_dictionary_file(YAML_PATH)
    expected = [f"{p}{n:02d}" for p in "ESG" for n in range(1, 41)]
    assert [i.id for i in indicators] == expected
    for code, name in (("E", "Environmental"), ("S", "Social"), ("G", "Governance")):
        group = [i for i in indicators if i.pillar_code == code]
        assert len(group) == 40 and all(i.pillar == name for i in group)


def test_yaml_is_deterministic_regeneration(capsys):
    assert main(["import-indicators", "--check"]) == 0
    assert "corresponde ao CSV oficial" in capsys.readouterr().out


def test_loader_keeps_themes_and_adds_catalogs(reg):
    assert len(reg.themes) == 28  # temas provisórios continuam existindo, sem conversão
    assert len(reg.indicators) == 120
    assert {"FIN-REVENUE", "FIN-EBITDA", "FIN-EBITDA-MARGIN", "FIN-ROIC", "CTX-CLUBS-TOTAL"} <= {
        m.id for m in reg.metrics
    }
    derived = {m.id for m in reg.metrics if m.collection == "derived"}
    # Ciclo 2.1: proxies ESG derivados pela plataforma (config/derivations_esg_v1.yaml) também são `derived`
    assert derived == {"FIN-EBITDA-MARGIN", "FIN-ROIC", "CTX-PX-E03-DENS", "CTX-PX-E16-PERCLUB", "CTX-PX-E16-MEMBEST"}
    assert not ({m.id for m in reg.metrics} & {i.id for i in reg.indicators})


def test_entities_universe(reg):
    groups = {e.entity_id: e.peer_group for e in reg.entities}
    assert groups["smartfit"] == "focal"
    assert {k for k, v in groups.items() if v == "core"} == {"basic-fit", "planet-fitness", "the-gym-group", "sats"}
    assert {k for k, v in groups.items() if v == "complementary"} == {"viva-leisure", "life-time"}
    assert {k for k, v in groups.items() if v == "extended"} == {
        "xponential-fitness",
        "leejam-sports",
        "fast-fitness-japan",
        "curves-holdings",
        "bluefit",
        "bodytech",
        "selfit",
    }
    for e in reg.entities:
        if e.peer_group == "extended":
            assert e.legal_name.value == "unknown" and e.presentation_currency.value == "unknown"
        # nenhum entity_id é um ticker com bolsa
        assert ":" not in e.entity_id


def test_entity_fact_rules():
    with pytest.raises(ValueError):
        EntityFact(value="USD", grade="unknown")
    with pytest.raises(ValueError):
        EntityFact(value="USD", grade="primary")  # primary exige fonte
    EntityFact(value="unknown", grade="unknown")
    with pytest.raises(ValueError):
        Entity.model_validate(
            {
                "entity_id": "SMFT3",
                "display_name": "x",
                "entity_type": "group",
                "peer_group": "focal",
                "role": "focal",
                "as_of": "2026-11-16",
                **{
                    k: {"value": "unknown", "grade": "unknown"}
                    for k in (
                        "legal_name",
                        "country_hq",
                        "presentation_currency",
                        "fiscal_year_end",
                        "accounting_standard",
                    )
                },
            }
        )


def test_validate_reports_new_catalogs(capsys):
    assert main(["validate"]) == 0
    out = capsys.readouterr().out
    assert "120 indicadores" in out
    # O universo de entidades cresce por desenho (ex.: universo B3 do piloto, ADR-0009):
    # exige-se piso de 14 (as de academias, protegidas em test_entities_universe), nao contagem fixa.
    m = re.search(r"(\d+) entidades", out)
    assert m and int(m.group(1)) >= 14
    from seib.registry.loader import load_registry

    assert (
        len(
            {
                e.entity_id
                for e in load_registry().entities
                if e.peer_group in ("focal", "core", "complementary", "extended")
            }
        )
        >= 14
    )
