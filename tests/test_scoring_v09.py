"""Motor de scoring 0.9.0 — reauditoria da v0.8.1 (docs/audits/2026-11-18-reauditoria-v0.8.1-ciclo-3.md).

Cenários de leitura alternativa por unidade/célula (Z-3, Z-4), marcas desligadas por padrão (Z-6, Z-7) e a
configuração real pilot_v0.9 (arquivo novo; a v0.8 não foi editada, Z-9)."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from seib.scoring import rubrics
from seib.scoring.config import MethodV03, V03CellToggle, load_bundle
from seib.scoring.engine_v03 import Variant, _scenario_cell, scenario_variant

ROOT = Path(__file__).resolve().parents[1]


def _params(**sens) -> MethodV03:
    return MethodV03.model_validate({"enabled": True, "sensitivity": sens})


def test_marks_are_off_by_default():
    assert MethodV03().marks_v09 is False


def test_cell_toggle_needs_content_and_free_id():
    with pytest.raises(ValueError):
        V03CellToggle(scenario_id="C25", label="vazio")
    with pytest.raises(ValueError):
        V03CellToggle(scenario_id="C17", label="reservado", exclude_units=["S23"])


def test_cell_toggle_id_must_be_listed_and_unique():
    tg = {"scenario_id": "C25", "label": "sem S23", "exclude_units": ["S23"]}
    p = _params(scenarios=["C01", "C25"], cell_toggles=[tg])
    var = scenario_variant(p, "C25")
    assert var.exclude_units == ("S23",) and var.level_overrides == {} and var.params is p
    with pytest.raises(ValueError):
        _params(scenarios=["C25"])  # id sem toggle
    with pytest.raises(ValueError):
        _params(scenarios=["C25"], cell_toggles=[tg, tg])  # id repetido


def test_level_override_changes_only_the_named_cell():
    p = _params(
        scenarios=["C26"],
        cell_toggles=[
            {
                "scenario_id": "C26",
                "label": "leitura ampla",
                "level_overrides": [{"indicator_id": "G39", "entity_id": "basic-fit", "fiscal_year": 2025, "level": 2}],
            }
        ],
    )
    var = scenario_variant(p, "C26")
    cell = rubrics.RubricCell("G39", "basic-fit", 2025, level=1, provisional=True, status="rubric_level")
    out = _scenario_cell(var, None, cell, "basic-fit")
    assert out.level == 2 and out.provisional is False and "CENÁRIO C26" in out.notes[-1]
    assert cell.level == 1  # o oficial não muda (cópia)
    other = rubrics.RubricCell("G39", "smartfit", 2025, level=1, status="rubric_level")
    assert _scenario_cell(var, None, other, "smartfit") is other
    other_year = rubrics.RubricCell("G39", "basic-fit", 2024, level=1, status="rubric_level")
    assert _scenario_cell(var, None, other_year, "basic-fit") is other_year


def test_official_variant_has_no_overrides():
    assert Variant("C00", "Oficial", MethodV03()).level_overrides == {}


def test_real_pilot_v09_keeps_v08_rules_and_declares_pending_decisions():
    b9 = load_bundle(ROOT / "config/scoring/pilot_v0.9.yaml", ROOT, None)
    b8 = load_bundle(ROOT / "config/scoring/pilot_v0.8.yaml", ROOT, None)
    m9, m8 = b9.config.method_v03, b8.config.method_v03
    assert b9.config.version == "0.9.0" and b8.config.version == "0.8.0"
    assert m9.marks_v09 is True and m8.marks_v09 is False
    # nenhuma REGRA de método mudou: tudo igual, salvo as marcas, a lista de cenários e o arquivo de rubricas
    # (v0.5 = v0.4 + uma exclusão de critério, AD-17)
    d9, d8 = m9.model_dump(mode="python"), m8.model_dump(mode="python")
    for d in (d9, d8):
        d.pop("marks_v09")
        d.pop("sensitivity")
        d.pop("rubrics_file")
    assert d9 == d8
    assert m9.rubrics_file.endswith("rubrics_v0.5.yaml") and m8.rubrics_file.endswith("rubrics_v0.4.yaml")
    r5 = yaml.safe_load((ROOT / m9.rubrics_file).read_text(encoding="utf-8"))
    r4 = yaml.safe_load((ROOT / m8.rubrics_file).read_text(encoding="utf-8"))
    assert r5["rubrics"] == r4["rubrics"]  # mesmas regras de nível
    extra = [x for x in r5["criterion_exclusions"] if x not in r4["criterion_exclusions"]]
    assert [(x["indicator_id"], x["entity_id"], x["decision"]) for x in extra] == [("G27", "sats", "AD-17")]
    assert set(m9.sensitivity.scenarios) - set(m8.sensitivity.scenarios) == {"C25", "C26", "C27", "C28"}
    assert {t.scenario_id for t in m9.sensitivity.cell_toggles} == {"C25", "C26", "C27", "C28"}
    pend = " ".join(b9.config.publication_v04.pending_user_approval)
    for token in ("S08", "três pilares", "piso legal global", "S23", "G01"):
        assert token in pend
    # a v0.8 publicada não foi editada: continua só com o pendente original
    doc8 = yaml.safe_load((ROOT / "config/scoring/pilot_v0.8.yaml").read_text(encoding="utf-8"))
    assert len(doc8["publication_v04"]["pending_user_approval"]) == 1


def test_exclude_cells_drops_only_that_value_in_the_scenario():
    from dataclasses import dataclass, field, replace  # noqa: F401

    from seib.scoring.engine_v03 import variant_res

    @dataclass
    class R:
        usable: bool = True
        status: str = "use"
        exclusion_reason: str | None = None
        exclusion_stage: str | None = None
        flags: list = field(default_factory=list)

    p = _params(
        scenarios=["C28"],
        cell_toggles=[
            {
                "scenario_id": "C28",
                "label": "sem o valor",
                "exclude_cells": [{"indicator_id": "S02", "entity_id": "the-gym-group", "fiscal_year": 2025}],
            }
        ],
    )
    var = scenario_variant(p, "C28")
    res = {("S02", "the-gym-group", 2025): R(), ("S02", "sats", 2025): R(), ("S02", "the-gym-group", 2024): R()}
    out = variant_res(res, var)
    assert out[("S02", "the-gym-group", 2025)].status == "exclude"
    assert out[("S02", "sats", 2025)].status == "use" and out[("S02", "the-gym-group", 2024)].status == "use"
    assert res[("S02", "the-gym-group", 2025)].status == "use"  # o oficial não muda
    assert variant_res(res, Variant("C00", "Oficial", p)) is res


# ----------------------------------------------------------------------------- motor 0.10.0 (decisões do usuário)
def _cell(flags, nature="calculated"):
    from seib.scoring import v03

    return v03.CellIn(
        "x",
        score=50.0,
        value=1.0,
        absence_category=None,
        flags=tuple(flags),
        nature=nature,
        ai_unverified=False,
        row=None,
    )


def test_robust_limit_is_not_weak_only_when_marker_is_configured():
    from seib.scoring import v03

    robust = _cell(["LIMITE INFERIOR — posição robusta: extremos testados 228,6 e 304,8"])
    not_robust = _cell(["LIMITE SUPERIOR — posição NÃO demonstrada como robusta (auditoria X-02)"])
    plain = _cell(["LIMITE INFERIOR (W-1): 2 de 3 membros"])
    mixed = _cell(["LIMITE INFERIOR — posição robusta: extremos testados", "LIMITE SUPERIOR — teto do conceito"])
    old = MethodV03()  # sem marcadores: regra antiga
    assert old.confidence.robust_limit_markers == []
    assert {v03.support_class(c, old, "quant_rank") for c in (robust, not_robust, plain, mixed)} == {"limit"}
    new = MethodV03.model_validate({"confidence": {"robust_limit_markers": ["posição robusta"]}})
    assert v03.support_class(robust, new, "quant_rank") == "calculated"
    assert v03.support_class(not_robust, new, "quant_rank") == "limit"
    assert v03.support_class(plain, new, "quant_rank") == "limit"
    assert v03.support_class(mixed, new, "quant_rank") == "limit"  # basta um limite não robusto
    # estimativa continua fraca mesmo com limite robusto
    est = _cell(["ESTIMATIVA — faixa", "LIMITE INFERIOR — posição robusta: x"], nature="estimated")
    assert v03.support_class(est, new, "quant_rank") == "estimated"


def test_real_pilot_v010_changes_only_weights_and_robust_limit_rule():
    b10 = load_bundle(ROOT / "config/scoring/pilot_v0.10.yaml", ROOT, None)
    b9 = load_bundle(ROOT / "config/scoring/pilot_v0.9.yaml", ROOT, None)
    m10, m9 = b10.config.method_v03, b9.config.method_v03
    assert b10.config.version == "0.10.0"
    assert m10.esg.weights == {"E": 0.25, "S": 0.40, "G": 0.35} and m9.esg.weights == {"E": 0.30, "S": 0.35, "G": 0.35}
    assert abs(sum(m10.esg.weights.values()) - 1.0) < 1e-12
    assert m10.confidence.robust_limit_markers == ["posição robusta"] and m9.confidence.robust_limit_markers == []
    d10, d9 = m10.model_dump(mode="python"), m9.model_dump(mode="python")
    for d in (d10, d9):
        d["esg"].pop("weights")
        d.pop("marks_v010")  # só apresentação (auditoria da v0.9: V9-4, V9-5)
        d["confidence"].pop("robust_limit_markers")
        d["sensitivity"].pop("scenarios")
        d["sensitivity"].pop("cell_toggles")
    assert d10 == d9
    assert m10.marks_v010 is True and m9.marks_v010 is False
    assert set(m10.sensitivity.scenarios) - set(m9.sensitivity.scenarios) == {"C29", "C30", "C31"}
    # os cenários C29 e C30 devolvem as regras da v0.9
    assert scenario_variant(m10, "C29").params.esg.weights == m9.esg.weights
    assert scenario_variant(m10, "C30").params.confidence.robust_limit_markers == []


def test_real_pilot_v011_only_closes_pending_and_accepts_both_marker_spellings():
    b11 = load_bundle(ROOT / "config/scoring/pilot_v0.11.yaml", ROOT, None)
    b10 = load_bundle(ROOT / "config/scoring/pilot_v0.10.yaml", ROOT, None)
    m11, m10 = b11.config.method_v03, b10.config.method_v03
    assert b11.config.publication_v04.pending_user_approval == []
    assert len(b10.config.publication_v04.pending_user_approval) == 8
    assert m11.confidence.robust_limit_markers == ["posição robusta", "Posição robusta"]
    d11, d10 = m11.model_dump(mode="python"), m10.model_dump(mode="python")
    for d in (d11, d10):
        d["confidence"].pop("robust_limit_markers")
    assert d11 == d10  # nenhuma regra de nota mudou


@pytest.mark.parametrize(
    "rub,floors", [("rubrics_v0.6.yaml", "legal_floors_v0.2.yaml"), ("rubrics_v0.7.yaml", "legal_floors_v0.4.yaml")]
)
def test_real_rubrics_v06_v07_change_only_legal_floor_status(rub, floors):
    r6 = yaml.safe_load((ROOT / "config/scoring" / rub).read_text(encoding="utf-8"))
    r5 = yaml.safe_load((ROOT / "config/scoring/rubrics_v0.5.yaml").read_text(encoding="utf-8"))
    fl = yaml.safe_load((ROOT / "config/scoring" / floors).read_text(encoding="utf-8"))
    assert r6["criterion_exclusions"] == r5["criterion_exclusions"]

    def strip(doc):
        return [{k: v for k, v in r.items() if k != "legal_floor_by_jurisdiction"} for r in doc["rubrics"]]

    assert strip(r6) == strip(r5)  # mesmas regras de nível
    want = {}
    for c in fl["cells"]:
        want.setdefault(c["rubrica"], {})["NO" if c["jurisdicao"] in (False, "NO") else c["jurisdicao"]] = c["status"]
    got = {r["indicator_id"]: r["legal_floor_by_jurisdiction"]["legal_floor_status"] for r in r6["rubrics"]}
    assert got == want
    n = [s for m in got.values() for s in m.values()]
    assert (n.count("confirmed"), n.count("corrected"), n.count("unverified")) == (
        (27, 9, 6) if floors.endswith("v0.2.yaml") else (28, 9, 5)
    )
