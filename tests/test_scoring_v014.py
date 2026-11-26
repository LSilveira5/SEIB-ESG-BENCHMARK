"""Motor 0.11.0 / configuração v0.14: cenários com valor alternativo de célula e pesos ESG definidos na configuração.

Origem: retorno do grupo (2026-11-19), docs/phase-4/03_DECISOES_CICLO_4.md §11. A nota oficial não muda.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from pathlib import Path

import pytest
from pydantic import ValidationError

from seib.scoring import engine_v03
from seib.scoring.config import MethodV03, V03CellToggle, load_bundle

ROOT = Path(__file__).resolve().parents[1]


def test_cell_toggle_accepts_value_overrides_and_weights():
    t = V03CellToggle.model_validate(
        {
            "scenario_id": "C33",
            "label": "x",
            "value_overrides": [{"indicator_id": "E16", "entity_id": "a", "fiscal_year": 2025, "value": 15.27}],
        }
    )
    assert t.value_overrides[0].value == 15.27 and t.esg_weights is None
    w = V03CellToggle.model_validate(
        {"scenario_id": "C32", "label": "x", "esg_weights": {"E": 0.30, "S": 0.30, "G": 0.40}}
    )
    assert w.esg_weights == {"E": 0.30, "S": 0.30, "G": 0.40}


@pytest.mark.parametrize(
    "weights",
    [
        {"E": 0.5, "S": 0.5},
        {"E": 0.5, "S": 0.4, "G": 0.2},
        {"E": 1.2, "S": -0.2, "G": 0.0},
        {"E": 0.3, "S": 0.3, "G": 0.3, "X": 0.1},
    ],
)
def test_cell_toggle_rejects_bad_weights(weights):
    with pytest.raises(ValidationError):
        V03CellToggle.model_validate({"scenario_id": "C32", "label": "x", "esg_weights": weights})


def test_cell_toggle_still_rejects_empty_and_reserved_ids():
    with pytest.raises(ValidationError):
        V03CellToggle.model_validate({"scenario_id": "C32", "label": "x"})
    with pytest.raises(ValidationError):
        V03CellToggle.model_validate(
            {"scenario_id": "C29", "label": "x", "esg_weights": {"E": 0.3, "S": 0.3, "G": 0.4}}
        )


def _params(toggles):
    return MethodV03.model_validate(
        {"sensitivity": {"scenarios": [t["scenario_id"] for t in toggles], "cell_toggles": toggles}}
    )


def test_scenario_variant_carries_values_and_weights_without_touching_official():
    p = _params(
        [
            {"scenario_id": "C32", "label": "pesos", "esg_weights": {"E": 0.30, "S": 0.30, "G": 0.40}},
            {
                "scenario_id": "C33",
                "label": "valor",
                "value_overrides": [{"indicator_id": "E16", "entity_id": "a", "fiscal_year": 2025, "value": 15.27}],
            },
        ]
    )
    official = dict(p.esg.weights)
    v32, v33 = engine_v03.scenario_variant(p, "C32"), engine_v03.scenario_variant(p, "C33")
    assert v32.params.esg.weights == {"E": 0.30, "S": 0.30, "G": 0.40} and not v32.value_overrides
    assert v33.value_overrides == {("E16", "a", 2025): 15.27} and v33.params.esg.weights == official
    assert p.esg.weights == official  # parâmetros oficiais intactos


@dataclass
class _R:
    value: float
    flags: list = field(default_factory=list)
    usable: bool = True
    status: str = "use"
    exclusion_reason: str | None = None
    exclusion_stage: str | None = None


def test_alternative_value_is_flagged_as_scenario_not_as_counterfactual():
    res = {("E16", "a", 2025): _R(6.64, flags=["Escopo 1 de energia"]), ("E16", "b", 2025): _R(10.39)}
    p = _params(
        [
            {
                "scenario_id": "C33",
                "label": "valor",
                "value_overrides": [{"indicator_id": "E16", "entity_id": "a", "fiscal_year": 2025, "value": 15.27}],
            }
        ]
    )
    out = engine_v03.variant_res(res, engine_v03.scenario_variant(p, "C33"))
    assert out[("E16", "a", 2025)].value == 15.27 and out[("E16", "a", 2025)].flags == [
        "CENÁRIO C33: valor alternativo"
    ]
    assert out[("E16", "b", 2025)] is res[("E16", "b", 2025)]
    assert res[("E16", "a", 2025)].value == 6.64 and res[("E16", "a", 2025)].flags == ["Escopo 1 de energia"]
    # a marca vem do campo `hypothetical`, não do prefixo do identificador (auditoria V14-08)
    cf = replace(engine_v03.scenario_variant(p, "C33"), sid="X1", hypothetical=True)
    assert engine_v03.variant_res(res, cf)[("E16", "a", 2025)].flags == ["CONTRAFACTUAL X1: valor hipotético"]
    named_cf = replace(engine_v03.scenario_variant(p, "C33"), sid="CF-X")
    assert engine_v03.variant_res(res, named_cf)[("E16", "a", 2025)].flags == ["CENÁRIO CF-X: valor alternativo"]


def test_scenario_keeps_the_caveat_class_of_the_official_cell():
    """V14-08: o valor alternativo não apaga a classe de ressalva (limite, estimativa) da célula oficial; o
    contrafactual apaga, porque o valor é hipotético."""
    res = {
        ("E16", "a", 2025): _R(
            6.64,
            flags=["Escopo 1 de energia", "LIMITE SUPERIOR — denominador parcial; posição " "testada nos extremos"],
        )
    }
    p = _params(
        [
            {
                "scenario_id": "C33",
                "label": "valor",
                "value_overrides": [{"indicator_id": "E16", "entity_id": "a", "fiscal_year": 2025, "value": 15.27}],
            }
        ]
    )
    var = engine_v03.scenario_variant(p, "C33")
    flags = engine_v03.variant_res(res, var)[("E16", "a", 2025)].flags
    assert len(flags) == 2 and flags[0].startswith(
        "LIMITE SUPERIOR — ressalva da célula oficial mantida no cenário C33"
    )
    assert "testada nos extremos" not in flags[0] and flags[1] == "CENÁRIO C33: valor alternativo"
    hyp = engine_v03.variant_res(res, replace(var, hypothetical=True))[("E16", "a", 2025)].flags
    assert hyp == ["CONTRAFACTUAL C33: valor hipotético"]
    # V16-02: a marca de extração por IA também fica
    res_ai = {("E16", "a", 2025): _R(6.64, flags=[engine_v03.AI_FLAG])}
    assert engine_v03.variant_res(res_ai, var)[("E16", "a", 2025)].flags == [
        engine_v03.AI_FLAG,
        "CENÁRIO C33: valor alternativo",
    ]


def test_kept_limit_without_robust_marker_counts_as_weak_class():
    """V16-07: é este o mecanismo que muda a confiança de C33. A ressalva oficial com marca de posição robusta não
    é classe fraca; a ressalva mantida no cenário perde a marca e passa a ser limite fraco."""
    from seib.scoring import v03

    p = MethodV03.model_validate({"confidence": {"robust_limit_markers": ["Posição robusta"]}})
    official = ["LIMITE SUPERIOR — denominador parcial. Posição robusta: 3ª de 4 nos dois extremos"]
    var = engine_v03.Variant("C33", "x", p, value_overrides={("E16", "a", 2025): 15.27})
    kept = engine_v03.variant_res({("E16", "a", 2025): _R(6.64, flags=official)}, var)[("E16", "a", 2025)].flags

    @dataclass
    class _Cell:
        flags: list
        nature: str = "calculated"
        provisional: bool = False

    assert v03.support_class(_Cell(official), p, "quantitative") != "limit"
    assert v03.support_class(_Cell(kept), p, "quantitative") == "limit"


def test_override_report_tells_applied_from_orphan():
    """V14-08: valor alternativo sem célula utilizável vira aviso e fica registrado como não aplicado."""
    res = {("E16", "a", 2025): _R(6.64), ("G01", "a", 2025): _R(37.5, usable=False)}
    p = _params(
        [
            {
                "scenario_id": "C33",
                "label": "valor",
                "value_overrides": [
                    {"indicator_id": "E16", "entity_id": "a", "fiscal_year": 2025, "value": 15.27},
                    {"indicator_id": "G01", "entity_id": "a", "fiscal_year": 2025, "value": 44.4},
                    {"indicator_id": "E99", "entity_id": "a", "fiscal_year": 2025, "value": 1.0},
                ],
            }
        ]
    )
    rows, warn = engine_v03.override_report(res, p)
    assert [(r["indicator_id"], r["applied"], r["official_value"]) for r in rows] == [
        ("E16", True, 6.64),
        ("G01", False, None),
        ("E99", False, None),
    ]
    assert len(warn) == 2 and all(w.startswith("[cenário C33] valor alternativo sem célula utilizável") for w in warn)
    assert engine_v03.override_report(res, _params([]))[0] == []
    # V16-03: célula que existe, mas de entidade ou exercício que o método não pontua, não conta como aplicada
    rows, warn = engine_v03.override_report(res, p, scope={("a", 2024)})
    assert (rows[0]["cell_found"], rows[0]["in_scope"], rows[0]["applied"]) == (True, False, False)
    assert any("fora das entidades e exercícios pontuados: E16/a/2025" in w for w in warn)
    rows, warn = engine_v03.override_report(res, p, scope={("a", 2025)})
    assert rows[0]["applied"] and len(warn) == 2
    # entidade e exercício errados
    q = _params(
        [
            {
                "scenario_id": "C33",
                "label": "valor",
                "value_overrides": [
                    {"indicator_id": "E16", "entity_id": "A", "fiscal_year": 2025, "value": 1.0},
                    {"indicator_id": "E16", "entity_id": "a", "fiscal_year": 2019, "value": 1.0},
                ],
            }
        ]
    )
    rows, warn = engine_v03.override_report(res, q, scope={("a", 2025)})
    assert [r["applied"] for r in rows] == [False, False] and len(warn) == 2


def test_override_report_warns_about_toggle_left_out_of_the_scenario_list():
    p = MethodV03.model_validate(
        {
            "sensitivity": {
                "scenarios": [],
                "cell_toggles": [
                    {
                        "scenario_id": "C33",
                        "label": "valor",
                        "value_overrides": [
                            {"indicator_id": "E16", "entity_id": "a", "fiscal_year": 2025, "value": 1.0}
                        ],
                    }
                ],
            }
        }
    )
    rows, warn = engine_v03.override_report({}, p)
    assert rows == [] and len(warn) == 1 and "fora de sensitivity.scenarios" in warn[0]


HAS_DATA = (ROOT / "data" / "silver").is_dir()


@pytest.fixture(scope="module")
def real_run():
    if not HAS_DATA:
        pytest.skip("data/silver não existe nesta máquina (dados não são versionados)")
    from seib.pipeline.paths import Paths
    from seib.registry.loader import load_registry
    from seib.scoring import engine

    bundle = load_bundle(ROOT / "config/scoring/pilot_v0.14.yaml", ROOT, None)
    return engine.run(Paths.default(), load_registry(None), bundle)


def test_real_scenarios_c32_c33_c34_regression(real_run):
    """V14-08: números dos três cenários com a base local (auditados em 2026-11-19) e prova de que as trocas de
    valor foram aplicadas. Se a base mudar, este teste muda junto com o registro de decisões."""
    sens = real_run.tables["sensitivity_v03"]

    def score(sid, ent, m):
        row = sens.filter(
            (sens["group_id"] == "fitness_core")
            & (sens["fiscal_year"] == 2025)
            & (sens["scenario_id"] == sid)
            & (sens["entity_id"] == ent)
            & (sens["measure"] == m)
        )
        return row["score"][0], row["position"][0]

    def conf(sid):
        return sens.filter(
            (sens["group_id"] == "fitness_core")
            & (sens["fiscal_year"] == 2025)
            & (sens["measure"] == "E")
            & (sens["scenario_id"] == sid)
            & (sens["entity_id"] == "smartfit")
        )["confidence"][0]

    # efeito da regra de manter a classe de ressalva no cenário (registro de decisões, §13)
    assert (conf("C00"), conf("C33")) == ("alto", "médio")
    assert score("C00", "smartfit", "ESG") == (pytest.approx(23.72, abs=0.01), 4)
    assert score("C33", "smartfit", "E")[0] == pytest.approx(31.25, abs=0.01)
    assert score("C33", "smartfit", "ESG") == (pytest.approx(21.64, abs=0.01), 4)
    assert score("C33", "the-gym-group", "ESG")[0] == pytest.approx(53.27, abs=0.01)
    assert score("C34", "smartfit", "ESG") == (pytest.approx(23.72, abs=0.01), 4)
    ov = {(r["scenario_id"], r["indicator_id"]): r for r in real_run.v03_sink["ctx"].scenario_overrides}
    assert set(ov) == {("C33", "E16"), ("C34", "G01"), ("C34", "G03")}
    assert all(r["applied"] and r["cell_found"] and r["in_scope"] for r in ov.values())
    assert ov[("C33", "E16")]["official_value"] == pytest.approx(6.63968, abs=1e-4)
    assert (ov[("C34", "G01")]["official_value"], ov[("C34", "G03")]["official_value"]) == (37.5, 12.5)
    assert not [w for w in real_run.warnings if w.startswith("[cenário")]


def test_orphan_scenario_value_reaches_warnings_and_manifest(tmp_path):
    """V16-01: valor alternativo sem célula tem de chegar a `result.warnings` e ao manifest gravado."""
    if not HAS_DATA:
        pytest.skip("data/silver não existe nesta máquina (dados não são versionados)")
    import json

    from seib.pipeline.paths import Paths
    from seib.registry.loader import load_registry
    from seib.scoring import engine, report
    from seib.scoring.config import V03ValueOverride

    bundle = load_bundle(ROOT / "config/scoring/pilot_v0.14.yaml", ROOT, None)
    c33 = next(t for t in bundle.config.method_v03.sensitivity.cell_toggles if t.scenario_id == "C33")
    c33.value_overrides.append(V03ValueOverride(indicator_id="E16", entity_id="smart-fit", fiscal_year=2025, value=1.0))
    c33.value_overrides.append(V03ValueOverride(indicator_id="E16", entity_id="smartfit", fiscal_year=2019, value=1.0))
    result = engine.run(Paths.default(), load_registry(None), bundle)
    got = [w for w in result.warnings if w.startswith("[cenário C33]")]
    assert len(got) == 2 and "E16/smart-fit/2025" in got[0] and "E16/smartfit/2019" in got[1]
    out = report.write(result, tmp_path / "gold", tmp_path / "exports")
    man = json.loads((Path(out["export_dir"]) / "manifest.json").read_text(encoding="utf-8"))
    assert len([w for w in man["warnings"] if w.startswith("[cenário C33]")]) == 2
    rows = man["method_v03"]["scenario_value_overrides"]
    assert [r["applied"] for r in rows if r["scenario_id"] == "C33"] == [True, False, False]


def test_real_pilot_v014_changes_only_scenarios():
    b14 = load_bundle(ROOT / "config/scoring/pilot_v0.14.yaml", ROOT, None)
    b13 = load_bundle(ROOT / "config/scoring/pilot_v0.13.yaml", ROOT, None)
    m14, m13 = b14.config.method_v03, b13.config.method_v03
    assert b14.config.version == "0.14.0"
    assert m14.esg.weights == m13.esg.weights == {"E": 0.25, "S": 0.40, "G": 0.35}
    assert [s for s in m14.sensitivity.scenarios if s not in m13.sensitivity.scenarios] == ["C33", "C34"]
    by = {t.scenario_id: t for t in m14.sensitivity.cell_toggles}
    assert [(o.indicator_id, o.entity_id, o.fiscal_year) for o in by["C33"].value_overrides] == [
        ("E16", "smartfit", 2025)
    ]
    # Escopo 1 inteiro + Escopo 2 sobre a mesma base de alunos: (4.952,27 + 3,77 + 5.634,25 + 13.758,37) / 10.590,29 x 6,63968
    assert by["C33"].value_overrides[0].value == pytest.approx(24348.66 / 10590.29 * 6.6396802508, abs=1e-4)
    assert {o.indicator_id: round(o.value, 2) for o in by["C34"].value_overrides} == {"G01": 44.44, "G03": 11.11}
    d14, d13 = m14.model_dump(mode="python"), m13.model_dump(mode="python")
    for d in (d14, d13):
        d["sensitivity"].pop("scenarios")
        d["sensitivity"].pop("cell_toggles")
    assert d14 == d13
    for a in ("harmonized_inputs_file", "indicator_matrix_file", "proxy_metrics_file"):
        assert getattr(b14.config, a) == getattr(b13.config, a)
