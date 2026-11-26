"""Motor de scoring 0.8.0 — método v0.3 (docs/phase-3/01_ESPECIFICACAO_MOTOR_V08.md). Dados SINTÉTICOS.

Cobre: exemplo numérico da §5 como teste de aceitação (valores exatos, tolerância 1e-4); regras novas
isoladas; rubricas (uma regra por nível, conflito, #suppliers, legal_floor, sem passada, provisório);
proxy (nunca com dado direto, nunca altera terceiros, nunca cria unidade); ausência nunca vira zero
fora de C05/C06; classes de suporte por prefixo exato; tau-b de Kendall; cada cenário altera só o que
declara; integração com o motor (colunas novas só com o método ligado, B3 inalterado, regressão v0.7).
"""

from __future__ import annotations

import copy
import json

import polars as pl
import pytest
import yaml

from seib.registry.loader import Registry
from seib.scoring import report, rubrics, v03
from seib.scoring.config import MethodV03, ProxySubstitution, ScoringConfigError, load_bundle
from seib.scoring.engine_v03 import SCENARIOS, scenario_variant
from seib.scoring.normalization import ALL_TIED, INSUFFICIENT, SCORED, score_relative

from .conftest import ROOT
from .test_scoring import _entity, _ind, registry  # noqa: F401  (fixture)
from .test_scoring_v03 import SIX, Lab3

TOL = 1e-4
REF6 = ["A", "B", "C", "D", "E", "F"]
STRUCT = {"E": ["T1", "T2", "T3", "T4"], "S": [], "G": []}


# ============================================================================ helpers do núcleo
def _p(**over) -> MethodV03:
    base = MethodV03(enabled=True).model_dump(mode="python")
    for k, v in over.items():
        base[k] = {**base[k], **v} if isinstance(v, dict) and isinstance(base.get(k), dict) else v
    return MethodV03.model_validate(base)


def _quant(uid, theme, pol, values, *, cats=None, subs=(), forced_ind=False, pillar="E", unit="u"):
    spec = v03.UnitSpec(
        uid, uid, pillar, theme, "quant_rank", pol, forced_indicative=forced_ind, substitutions=tuple(subs)
    )
    norm = score_relative(values, {}, pol, min_peers=3, drop_if_all_tied=True)
    base = {SCORED: "scored", INSUFFICIENT: "insufficient", ALL_TIED: "withdrawn"}[norm.status]
    cells = {
        e: v03.CellIn(e, score=norm.scores.get(e), value=values.get(e), absence_category=(cats or {}).get(e))
        for e in REF6
    }
    return v03.UnitIn(spec, len(values), base, cells, unit=unit)


def _rubric(uid, theme, levels, *, cats=None, pillar="E", rank=False, p=None):
    spec = v03.UnitSpec(uid, uid, pillar, theme, "rubric_level", "higher_is_better")
    u = v03.rubric_unit(
        spec,
        {e: levels.get(e) for e in REF6},
        REF6,
        p or _p(),
        {0: 0.0, 1: 33.3, 2: 66.7, 3: 100.0},
        rank_mode=rank,
        extra={e: {"absence_category": (cats or {}).get(e)} for e in REF6},
    )
    return u


PX_Q4 = ProxySubstitution(
    original="Q4",
    priority=1,
    proxy_id="PX-Q4-X",
    mode="positioned",
    polarity="lower_is_better",
    weight_factor=0.5,
    nature="calculated",
)


def _example_units(*, with_rubrics=True):
    """Exemplo da §5: seis empresas A–F, pilar com quatro temas."""
    units = [
        _quant("Q1", "T1", "higher_is_better", dict(zip("ABCDEF", [10, 20, 30, 40, 50, 60]))),
        _quant(
            "Q2",
            "T1",
            "lower_is_better",
            {"A": 5, "B": 7, "C": 9},
            cats={"D": "not_disclosed", "E": "not_collected", "F": "not_collected"},
        ),
        _quant("Q3", "T3", "higher_is_better", {"A": 1, "B": 2}),
        _quant(
            "Q4",
            "T4",
            "lower_is_better",
            {"A": 100, "B": 200, "C": 300, "D": 400},
            cats={"E": "not_comparable", "F": "not_collected"},
            subs=[PX_Q4],
        ),
    ]
    if with_rubrics:
        units += [
            _rubric("R1", "T2", {"A": 3, "B": 1, "C": 1, "D": 0}, cats={"E": "not_disclosed", "F": "not_collected"}),
            _rubric("R2", "T2", {"A": 2, "B": 2, "C": 2, "D": 2}),
        ]
    return units


PROXIES = {"PX-Q4-X": {"E": v03.ProxyValue(250.0, unit="u")}}


def _eval(p=None, fill=None, units=None, proxies=PROXIES):
    return v03.evaluate(units or _example_units(), REF6, p or _p(), STRUCT, proxies, fill_mode=fill)


def _ue(ye, uid):
    return next(u for u in ye.units if u.unit.spec.unit_id == uid)


# ============================================================================ §5: aceitação
def test_acceptance_steps_1_2_states_and_scores():
    ye = _eval()
    assert _ue(ye, "Q1").pub == v03.PUB_FULL
    assert _ue(ye, "Q2").pub == v03.PUB_IND
    assert _ue(ye, "R1").pub == v03.PUB_FULL
    assert _ue(ye, "R2").pub == v03.PUB_WD
    assert _ue(ye, "Q3").pub == v03.PUB_DATA
    assert _ue(ye, "Q4").pub == v03.PUB_FULL
    q1 = {e: _ue(ye, "Q1").cells[e].score for e in REF6}
    assert q1 == pytest.approx({"A": 0, "B": 20, "C": 40, "D": 60, "E": 80, "F": 100}, abs=TOL)
    q2 = _ue(ye, "Q2").cells
    assert (q2["A"].score, q2["B"].score, q2["C"].score) == pytest.approx((100, 50, 0), abs=TOL)
    r1 = _ue(ye, "R1").cells
    assert [r1[e].score for e in "ABCD"] == pytest.approx([100, 33.3, 33.3, 0], abs=TOL)
    q4 = _ue(ye, "Q4").cells
    assert [q4[e].score for e in "ABCD"] == pytest.approx([100, 66.6667, 33.3333, 0], abs=TOL)


def test_acceptance_step_3_proxy_positioned():
    ye = _eval()
    e = _ue(ye, "Q4").cells["E"]
    assert e.source == "proxy" and e.score == pytest.approx(50.0, abs=TOL) and e.f == 0.5
    assert e.proxy["proxy_id"] == "PX-Q4-X" and e.support_class == "proxy"
    # as notas de A–D em Q4 não mudam
    no_px = _eval(proxies={})
    for x in "ABCD":
        assert _ue(ye, "Q4").cells[x].score == _ue(no_px, "Q4").cells[x].score
    assert _ue(ye, "Q4").unit.n_peers == _ue(no_px, "Q4").unit.n_peers == 4


def test_acceptance_step_4_weights():
    ye = _eval()
    w = {u.unit.spec.unit_id: u.w for u in ye.units}
    assert w["Q1"] == pytest.approx(1 / 6) and w["Q2"] == pytest.approx(1 / 6)
    assert w["R1"] == pytest.approx(1 / 3) and w["Q4"] == pytest.approx(1 / 3)
    assert w["R2"] == 0 and w["Q3"] == 0
    assert not ye.pillar_meta["E"]["cap_applied"] and ye.pillar_meta["E"]["t_star"] == ["T1", "T2", "T4"]
    ws = {u.unit.spec.unit_id: u.ws for u in ye.units}
    assert ws == pytest.approx({"Q1": 0.125, "Q2": 0.125, "R1": 0.125, "R2": 0.125, "Q3": 0.25, "Q4": 0.25})


@pytest.mark.parametrize(
    "ent,c,cstar,score,iota,pi,own,level,conf",
    [
        ("A", 1.0, 0.625, 83.3333, 1 / 6, 0, 3, v03.FULL, v03.CONF_MED),
        ("B", 1.0, 0.625, 4049 / 90, 1 / 6, 0, 3, v03.FULL, v03.CONF_MED),
        ("C", 1.0, 0.625, 2599 / 90, 1 / 6, 0, 3, v03.FULL, v03.CONF_MED),
        ("D", 5 / 6, 0.5, 12.0, 0, 0, 3, v03.FULL, v03.CONF_HIGH),
        ("E", 1 / 3, 0.25, 65.0, 0, 0.5, 1, v03.INDICATIVE, v03.CONF_LOW),
    ],
)
def test_acceptance_step_5_companies(ent, c, cstar, score, iota, pi, own, level, conf):
    pe = _eval().pillars[(ent, "E")]
    assert pe.c == pytest.approx(c, abs=TOL) and pe.cstar == pytest.approx(cstar, abs=TOL)
    assert pe.score == pytest.approx(score, abs=TOL)
    assert pe.iota == pytest.approx(iota, abs=TOL) and pe.pi == pytest.approx(pi, abs=TOL)
    assert len(pe.themes_own) == own and pe.level == level and pe.confidence == conf


def test_acceptance_step_5_f_has_no_score():
    pe = _eval().pillars[("F", "E")]
    assert pe.level == v03.NONE and pe.score is None and pe.confidence is None
    assert pe.n_units == 1 and pe.c == pytest.approx(1 / 6, abs=TOL)


def test_acceptance_step_6_ranking_and_stats():
    ye = _eval()
    sc = {e: ye.pillars[(e, "E")].score for e in REF6 if ye.pillars[(e, "E")].level != v03.NONE}
    lv = {e: ye.pillars[(e, "E")].level for e in REF6}
    assert v03.positions(sc) == {"A": 1, "E": 2, "B": 3, "C": 4, "D": 5}
    assert v03.positions({e: s for e, s in sc.items() if lv[e] == v03.FULL}) == {"A": 1, "B": 2, "C": 3, "D": 4}
    allb = v03.group_stats(sc, lv, "C")[0]
    assert allb["n"] == 5 and allb["mean"] == pytest.approx(46.84, abs=TOL)
    assert allb["median"] == pytest.approx(44.9889, abs=TOL)
    assert (allb["best_entity"], allb["worst_entity"]) == ("A", "D")
    assert allb["best"] == pytest.approx(83.3333, abs=TOL) and allb["worst"] == pytest.approx(12.0)
    assert allb["focal_minus_mean"] == pytest.approx(-17.9622, abs=TOL)
    assert allb["focal_minus_median"] == pytest.approx(-16.1111, abs=TOL)
    full = v03.group_stats(sc, lv, "C")[1]
    assert full["n"] == 4 and full["n_indicative"] == 0


def _pe(level, score, conf):
    return v03.PillarEval(
        "X",
        "E",
        level,
        "",
        score,
        1.0,
        1.0,
        3,
        [],
        [],
        0,
        0,
        0,
        {},
        0,
        4,
        False,
        False,
        {},
        conf,
        None,
        [],
        [],
        [],
        [],
        [],
        [],
        [],
    )


def test_acceptance_esg_cases():
    p = _p()
    r = v03.consolidate(
        {
            "E": _pe(v03.FULL, 83.3333, v03.CONF_HIGH),
            "S": _pe(v03.INDICATIVE, 50.0, v03.CONF_LOW),
            "G": _pe(v03.FULL, 70.0, v03.CONF_MED),
        },
        dict(p.esg.weights),
        p,
        "X",
    )
    assert r.score == pytest.approx(67.0, abs=TOL) and r.level == v03.INDICATIVE and r.confidence == v03.CONF_LOW
    assert not r.renormalized and r.state == "consolidated"
    r = v03.consolidate(
        {
            "E": _pe(v03.FULL, 60.0, v03.CONF_MED),
            "S": _pe(v03.NONE, None, None),
            "G": _pe(v03.INDICATIVE, 40.0, v03.CONF_MED),
        },
        dict(p.esg.weights),
        p,
        "X",
    )
    assert r.weights_used == pytest.approx({"E": 0.461538, "G": 0.538462}, abs=1e-6)
    assert r.score == pytest.approx(49.2308, abs=TOL) and r.level == v03.INDICATIVE and r.renormalized
    assert r.confidence == v03.CONF_LOW and r.state == "consolidated_flagged" and "renormalizado" in r.flags[0]
    r = v03.consolidate(
        {"E": _pe(v03.NONE, None, None), "S": _pe(v03.NONE, None, None), "G": _pe(v03.FULL, 70.0, v03.CONF_HIGH)},
        dict(p.esg.weights),
        p,
        "X",
    )
    assert r.score is None and r.state == "not_consolidated"
    r = v03.consolidate(
        {
            "E": _pe(v03.FULL, 70.0, v03.CONF_HIGH),
            "S": _pe(v03.FULL, 70.0, v03.CONF_HIGH),
            "G": _pe(v03.NONE, None, None),
        },
        dict(p.esg.weights),
        p,
        "X",
    )
    assert r.score is None and "G" in r.reason
    r = v03.consolidate({x: _pe(v03.FULL, 50.0, v03.CONF_HIGH) for x in "ESG"}, dict(p.esg.weights), p, "X")
    assert r.level == v03.FULL and r.confidence == v03.CONF_HIGH


def test_acceptance_rubric_cap():
    def u(i, theme, kind):
        spec = v03.UnitSpec(i, i, "G", theme, kind, "higher_is_better")
        return v03.UnitEval(v03.UnitIn(spec, 6, "scored", {}), v03.PUB_FULL)

    evals = [
        u("G01", "Conselho", "quant_rank"),
        u("G03", "Conselho", "quant_rank"),
        u("G05", "Conselho", "quant_rank"),
        u("G09", "Conselho", "quant_rank"),
        u("G24", "Transp", "rubric_level"),
        u("G27", "Transp", "rubric_level"),
        u("G39", "Ciber", "rubric_level"),
        u("G13", "Compliance", "rubric_level"),
    ]
    meta = v03.group_weights(evals, {"G": ["Conselho", "Compliance", "Transp", "Ciber"]}, _p())
    w = {x.unit.spec.unit_id: x.w for x in evals}
    assert meta["G"]["rho"] == pytest.approx(0.75) and meta["G"]["cap_applied"]
    assert [w[i] for i in ("G01", "G03", "G05", "G09")] == pytest.approx([1 / 8] * 4)
    assert (w["G24"], w["G27"]) == pytest.approx((1 / 12, 1 / 12))
    assert (w["G39"], w["G13"]) == pytest.approx((1 / 6, 1 / 6))
    assert sum(w.values()) == pytest.approx(1.0)
    # C16: sem teto -> pesos w0
    evals2 = copy.deepcopy(evals)
    v03.group_weights(
        evals2, {"G": ["Conselho", "Compliance", "Transp", "Ciber"]}, _p(weighting={"rubric_weight_cap": None})
    )
    assert {x.unit.spec.unit_id: x.w for x in evals2}["G39"] == pytest.approx(0.25)


def test_pillar_only_rubrics_is_indicative_and_flagged():
    units = [
        _rubric("R1", "T2", {"A": 3, "B": 1, "C": 1, "D": 0}),
        _rubric("R3", "T1", {"A": 0, "B": 1, "C": 2, "D": 3}),
    ]
    ye = v03.evaluate(units, REF6, _p(), STRUCT, {})
    pe = ye.pillars[("A", "E")]
    assert ye.pillar_meta["E"]["rubric_only"] and pe.rubric_only and pe.level == v03.INDICATIVE
    assert "só de gestão" in pe.level_reason


# ============================================================================ cenários da §5
def test_c05_penalization():
    ye = _eval(fill="penalize")
    d = ye.pillars[("D", "E")]
    assert d.c == pytest.approx(1.0) and d.score == pytest.approx(10.0, abs=TOL) and d.level == v03.FULL
    assert _ue(ye, "Q2").cells["D"].support_class == "penalized" and _ue(ye, "Q2").cells["D"].score == 0
    e = ye.pillars[("E", "E")]
    assert e.c == pytest.approx(2 / 3, abs=TOL) and e.score == pytest.approx(32.5, abs=TOL)
    assert _ue(ye, "Q2").cells["E"].source is None  # not_collected não é penalizado
    assert ye.pillars[("F", "E")].level == v03.NONE


def test_c06_imputation():
    ye = _eval(fill="impute")
    assert ye.pillars[("D", "E")].score == pytest.approx(18.3333, abs=TOL)
    e = ye.pillars[("E", "E")]
    assert e.c == pytest.approx(5 / 6, abs=TOL) and e.score == pytest.approx(49.32, abs=TOL)
    assert _ue(ye, "Q4").cells["E"].source == "proxy"  # célula com proxy não é imputada
    f = ye.pillars[("F", "E")]
    assert f.c == pytest.approx(1.0) and f.score == pytest.approx(52.7667, abs=TOL)
    assert _ue(ye, "R1").cells["F"].support_class == "imputed"


def test_c03_without_proxies_and_c04_without_rubrics():
    ye = _eval(p=_p(proxies={"weight_factor": 0.0}))
    assert ye.pillars[("E", "E")].level == v03.NONE and ye.pillars[("E", "E")].n_units == 1
    ye = _eval(units=_example_units(with_rubrics=False))
    w = {u.unit.spec.unit_id: u.w for u in ye.units}
    assert (w["Q1"], w["Q2"], w["Q4"]) == pytest.approx((1 / 4, 1 / 4, 1 / 2))


# ============================================================================ regras novas isoladas
def test_publication_thresholds_and_force_indicative():
    p = _p()
    assert v03.classify(_quant("Q", "T1", "higher_is_better", dict(zip("ABCD", [1, 2, 3, 4]))), p) == v03.PUB_FULL
    assert v03.classify(_quant("Q", "T1", "higher_is_better", dict(zip("ABC", [1, 2, 3]))), p) == v03.PUB_IND
    assert v03.classify(_quant("Q", "T1", "higher_is_better", dict(zip("AB", [1, 2]))), p) == v03.PUB_DATA
    assert v03.classify(_quant("Q", "T1", "higher_is_better", dict(zip("ABCD", [1, 1, 1, 1]))), p) == v03.PUB_WD
    forced = _quant("S08", "T1", "higher_is_better", dict(zip("ABCDE", [1, 2, 3, 4, 5])), forced_ind=True)
    assert v03.classify(forced, p) == v03.PUB_IND
    # C02: sem nota indicativa, 3 pares voltam a descritivo
    p2 = _p(indicator_publication={"indicative_min_peers": None})
    assert v03.classify(_quant("Q", "T1", "higher_is_better", dict(zip("ABC", [1, 2, 3]))), p2) == v03.PUB_DESC


def test_force_indicative_scores_count_as_indicative_component():
    units = [
        _quant("S08", "T1", "higher_is_better", dict(zip("ABCDE", [1, 2, 3, 4, 5])), forced_ind=True),
        _quant("Q9", "T2", "higher_is_better", dict(zip("ABCDE", [5, 4, 3, 2, 1]))),
    ]
    ye = v03.evaluate(units, REF6, _p(), STRUCT, {})
    s08 = _ue(ye, "S08")
    assert s08.pub == v03.PUB_IND and s08.cells["E"].score == pytest.approx(100) and s08.cells["E"].indicative
    pe = ye.pillars[("A", "E")]
    assert pe.iota == pytest.approx(0.5) and pe.level == v03.INDICATIVE and pe.confidence != v03.CONF_HIGH


def test_withdrawn_leaves_base_and_theme_not_evaluated_if_only_unit():
    units = [
        _quant("Q1", "T1", "higher_is_better", dict(zip("ABCD", [1, 2, 3, 4]))),
        _quant("Q9", "T3", "higher_is_better", dict(zip("ABCD", [7, 7, 7, 7]))),
    ]
    ye = v03.evaluate(units, REF6, _p(), STRUCT, {})
    assert _ue(ye, "Q9").pub == v03.PUB_WD and _ue(ye, "Q9").w == 0 and not _ue(ye, "Q9").theme_evaluated
    assert ye.pillar_meta["E"]["t_star"] == ["T1"]
    assert ye.pillars[("A", "E")].withdrawn_units == ["Q9"]


def test_no_theme_evaluated_means_no_score():
    ye = v03.evaluate([_quant("Q3", "T3", "higher_is_better", {"A": 1, "B": 2})], REF6, _p(), STRUCT, {})
    assert all(ye.pillars[(e, "E")].level == v03.NONE for e in REF6)
    assert ye.pillars[("A", "E")].level_reason == "nenhum tema avaliado no grupo-ano"


def test_publish_indicative_false_turns_indicative_into_no_score():
    ye = _eval(p=_p(pillar_levels={"publish_indicative": False}))
    assert ye.pillars[("E", "E")].level == v03.NONE and ye.pillars[("A", "E")].level == v03.FULL


def test_c15_structural_threshold_and_c13_threshold():
    ye = _eval(p=_p(pillar_levels={"full_min_structural_coverage": 0.70}))
    assert ye.pillars[("A", "E")].level == v03.INDICATIVE and "estrutural" in ye.pillars[("A", "E")].level_reason
    ye = _eval(p=_p(pillar_levels={"full_min_coverage": 0.25}))
    assert ye.pillars[("E", "E")].level == v03.INDICATIVE  # ainda falha por 1 tema próprio


def test_absence_never_becomes_zero_in_official():
    ye = _eval()
    d = _ue(ye, "Q2").cells["D"]
    assert d.score is None and d.f == 0 and d.source is None
    assert ye.pillars[("D", "E")].score == pytest.approx(12.0)  # renormalizado, nunca com 0 em Q2
    for ue in ye.units:
        for co in ue.cells.values():
            assert co.source in (None, "direct", "rubric", "proxy")


def test_proxy_never_used_with_direct_value_and_never_creates_unit():
    px = {"PX-Q4-X": {"A": v03.ProxyValue(999.0, unit="u"), "E": v03.ProxyValue(250.0, unit="u")}}
    ye = _eval(proxies=px)
    assert _ue(ye, "Q4").cells["A"].source == "direct" and _ue(ye, "Q4").cells["A"].score == pytest.approx(100)
    # original com 2 pares: só dado -> nenhum proxy
    units = [
        _quant("Q4", "T4", "lower_is_better", {"A": 100, "B": 200}, subs=[PX_Q4]),
        _quant("Q1", "T1", "higher_is_better", dict(zip("ABCDEF", [10, 20, 30, 40, 50, 60]))),
    ]
    ye = v03.evaluate(units, REF6, _p(), STRUCT, px)
    assert _ue(ye, "Q4").pub == v03.PUB_DATA and _ue(ye, "Q4").cells["E"].source is None


def test_proxy_estimated_needs_estimated_substitution_and_own_ranking_peers():
    est = {"PX-Q4-X": {"E": v03.ProxyValue(250.0, unit="u", nature="estimated")}}
    assert _ue(_eval(proxies=est), "Q4").cells["E"].source is None
    flagged = {"PX-Q4-X": {"E": v03.ProxyValue(250.0, unit="u", flags=("ESTIMATIVA — robusta",))}}
    assert _ue(_eval(proxies=flagged), "Q4").cells["E"].source is None
    own = ProxySubstitution(
        original="Q4",
        priority=1,
        proxy_id="PX-Q4-Y",
        mode="own_ranking",
        min_proxy_peers=3,
        polarity="lower_is_better",
        nature="calculated",
    )
    units = _example_units()
    units[3] = _quant(
        "Q4",
        "T4",
        "lower_is_better",
        {"A": 100, "B": 200, "C": 300, "D": 400},
        cats={"E": "not_comparable"},
        subs=[own],
    )
    pv = {"PX-Q4-Y": {"A": v03.ProxyValue(1.0, "t"), "B": v03.ProxyValue(2.0, "t"), "E": v03.ProxyValue(9.0, "t")}}
    e = _ue(v03.evaluate(units, REF6, _p(), STRUCT, pv), "Q4").cells["E"]
    assert e.source == "proxy" and e.score == pytest.approx(0.0) and e.indicative  # 3 pares -> indicativa
    pv2 = {"PX-Q4-Y": {"A": v03.ProxyValue(1.0, "t"), "E": v03.ProxyValue(9.0, "t")}}
    assert _ue(v03.evaluate(units, REF6, _p(), STRUCT, pv2), "Q4").cells["E"].source is None


def test_support_classes_by_exact_prefix():
    p = _p()
    assert v03.support_class(v03.CellIn("A", flags=("estimativa parcial da empresa",)), p, "quant_rank") == "direct"
    assert v03.support_class(v03.CellIn("A", flags=("ESTIMATIVA — robusta",)), p, "quant_rank") == "estimated"
    assert v03.support_class(v03.CellIn("A", flags=("LIMITE INFERIOR: só eletricidade",)), p, "quant_rank") == "limit"
    assert v03.support_class(v03.CellIn("A", flags=("LIMITE SUPERIOR",)), p, "quant_rank") == "limit"
    assert v03.support_class(v03.CellIn("A", flags=("PROVISÓRIO — decisão",)), p, "quant_rank") == "provisional"
    assert v03.support_class(v03.CellIn("A", flags=("limite inferior",)), p, "quant_rank") == "direct"
    assert v03.support_class(v03.CellIn("A", nature="calculated"), p, "quant_rank") == "calculated"
    assert v03.support_class(v03.CellIn("A"), p, "rubric_level") == "rubric"
    assert v03.support_class(v03.CellIn("A", provisional=True), p, "rubric_level") == "provisional"
    assert (
        v03.support_class(v03.CellIn("A", nature="estimated", flags=("LIMITE INFERIOR",)), p, "quant_rank")
        == "estimated"
    )


def test_kendall_tau_b_hand_values():
    assert v03.kendall_tau_b(dict(zip("abcd", [1, 2, 3, 4])), dict(zip("abcd", [1, 3, 2, 4]))) == pytest.approx(4 / 6)
    assert v03.kendall_tau_b(dict(zip("abcd", [1, 1, 2, 3])), dict(zip("abcd", [1, 2, 3, 3]))) == pytest.approx(0.8)
    assert v03.kendall_tau_b(dict(zip("abc", [1, 2, 3])), dict(zip("abc", [3, 2, 1]))) == pytest.approx(-1.0)
    assert v03.kendall_tau_b({"a": 1}, {"a": 1}) is None


def test_stability_classes():
    p = _p()
    off = {"a": 1, "b": 2, "c": 3}
    scen = {f"C{i:02d}": {"a": 1, "b": 2, "c": 3} for i in range(1, 11)}
    scen["C02"] = {"a": 2, "b": 1, "c": 3}
    scen["C03"] = {"a": 1, "b": 2, "c": 5}
    rows, grp = v03.stability(
        off, scen, {k: {e: 10.0 - v for e, v in x.items()} for k, x in scen.items()}, p, ["a", "b", "c", "d"]
    )
    cls = {r["entity_id"]: r["stability_class"] for r in rows}
    assert cls == {"a": "estavel", "b": "estavel", "c": "moderada", "d": "sem_posicao"}
    assert grp["top3_same_order"] == 9 and grp["top3_same_set"] == 10 and grp["n_scenarios_eligible"] == 10


# ============================================================================ cenários: uma alteração cada
def _diff(a, b, path=()):
    out = []
    for k in sorted(set(a) | set(b)):
        x, y = a.get(k), b.get(k)
        if isinstance(x, dict) and isinstance(y, dict):
            out += _diff(x, y, path + (k,))
        elif x != y:
            out.append(".".join(path + (k,)))
    return out


EXPECTED_CHANGES = {
    "C01": ([], "v07"),
    "C02": (["indicator_publication.indicative_min_peers", "pillar_levels.publish_indicative"], None),
    "C03": (["proxies.weight_factor"], None),
    "C04": ([], "exclude_kinds"),
    "C05": ([], "fill"),
    "C06": ([], "fill"),
    "C07": (["esg.weights.E", "esg.weights.G", "esg.weights.S"], None),
    "C08": (["esg.weights.E", "esg.weights.G", "esg.weights.S"], None),
    "C09": (["esg.weights.E", "esg.weights.G", "esg.weights.S"], None),
    "C10": ([], "data"),
    "C11": ([], "data"),
    "C12": ([], "exclude_units"),
    "C13": (["pillar_levels.full_min_coverage"], None),
    "C14": (["pillar_levels.full_min_coverage"], None),
    "C15": (["pillar_levels.full_min_structural_coverage"], None),
    "C16": (["weighting.rubric_weight_cap"], None),
    "C17": (["force_indicative"], "s08_descriptive"),
    "C18": ([], "rubric_rank"),
    "C19": (["proxies.weight_factor"], None),
}


@pytest.mark.parametrize("sid", sorted(SCENARIOS))
def test_each_scenario_changes_only_what_it_declares(sid):
    p = _p(force_indicative=["S08"])
    var = scenario_variant(p, sid)
    keys, hook = EXPECTED_CHANGES[sid]
    assert _diff(p.model_dump(mode="python"), var.params.model_dump(mode="python")) == keys
    hooks = {
        "exclude_kinds": bool(var.exclude_kinds),
        "exclude_units": bool(var.exclude_units),
        "fill": bool(var.fill),
        "data": bool(var.data),
        "rubric_rank": var.rubric_rank,
        "v07": var.v07,
        "s08_descriptive": var.s08_descriptive,
    }
    assert [k for k, v in hooks.items() if v] == ([hook] if hook else [])


def test_scenario_list_is_closed():
    assert sorted(SCENARIOS) == [f"C{i:02d}" for i in range(1, 20)]
    # motor 0.8.1: a lista fechada passou a C01–C23 e C21b (em SCENARIOS_081); C24+ só com exclusion_toggles
    from seib.scoring.engine_v03 import SCENARIOS_081

    assert sorted(SCENARIOS_081) == ["C20", "C21", "C21b", "C22", "C23"]
    for bad in ("C24", "C00", "C99", "X01"):
        with pytest.raises(ValueError):
            MethodV03(enabled=True, sensitivity={"scenarios": [bad]})


def test_method_validations():
    with pytest.raises(ValueError):
        MethodV03(enabled=True, indicator_publication={"full_min_peers": 3, "indicative_min_peers": 3})
    with pytest.raises(ValueError):
        MethodV03(enabled=True, pillar_levels={"indicative_min_coverage": 0.6, "full_min_coverage": 0.5})
    with pytest.raises(ValueError):
        MethodV03(enabled=True, esg={"weights": {"E": 0.3, "S": 0.3, "G": 0.3}})


# ============================================================================ rubricas
def _o(slug, *, b=True, num=None, text=None, conf="unverified", flags=(), perimeter="group", vid=None):
    return {
        "version_id": vid or f"v-{slug}-{b}-{num}-{text}",
        "basis": f"rubric_criterion:{slug}",
        "value_bool": None if num is not None or text is not None else b,
        "value_num": num,
        "value_text": text,
        "verification_status": conf,
        "comparability_flags": json.dumps(list(flags)),
        "perimeter": perimeter,
    }


def _lvl(ind, rows, has_pass=True, cov=None):
    return rubrics.derive_cell(ind, "a", 2025, rows, has_pass=has_pass, coverage_status=cov)


E19_L1 = [
    _o("ghg_target_quantified", num=42),
    _o("ghg_target_base_year", num=2019),
    _o("ghg_target_target_year", num=2030),
    _o("ghg_target_scope12_covered"),
]


@pytest.mark.parametrize(
    "ind,rows,level",
    [
        ("E19", [_o("declares_no_climate_target")], 0),
        ("E19", E19_L1, 1),
        ("E19", E19_L1 + [_o("sbti_committed_or_submitted")], 2),
        ("E19", E19_L1 + [_o("sbti_dashboard_status", text="Targets set")], 3),
        ("S23", [_o("whistleblowing_channel_described")], 0),
        ("S23", [_o("whistleblowing_third_party_operated")], 1),
        ("S23", [_o("whistleblowing_third_party_operated"), _o("whistleblowing_open_external#customers")], 2),
        (
            "S23",
            [
                _o("whistleblowing_third_party_operated"),
                _o("whistleblowing_open_external#customers"),
                _o("whistleblowing_outcome_statistics"),
            ],
            3,
        ),
        ("S38", [_o("declares_no_social_supplier_criteria")], 0),
        ("S38", [_o("supplier_social_requirements_in_contracts")], 0),
        ("S38", [_o("supplier_social_assessment_coverage_quantified", num=40)], 1),
        (
            "S38",
            [
                _o("supplier_social_assessment_coverage_quantified", num=40),
                _o("supplier_social_findings_remediation_disclosed#findings", num=3),
            ],
            2,
        ),
        (
            "S38",
            [
                _o("supplier_social_assessment_coverage_quantified", num=40),
                _o("supplier_social_findings_remediation_disclosed#findings", num=3),
                _o("supplier_social_findings_remediation_disclosed#remediation", num=2),
            ],
            3,
        ),
        ("G13", [_o("declares_no_ethics_training")], 0),
        ("G13", [_o("ethics_training_described")], 1),
        ("G13", [_o("ethics_training_coverage_quantified", num=80, perimeter="country:BR")], 2),
        ("G13", [_o("ethics_training_coverage_quantified", num=95), _o("ethics_training_periodicity_declared")], 3),
        ("G24", [_o("declares_no_esg_targets")], 0),
        ("G24", [_o("esg_target_outcome_baseline_deadline_perimeter#energy", num=10)], 1),
        (
            "G24",
            [
                _o("esg_target_outcome_baseline_deadline_perimeter#energy", num=10),
                _o("esg_target_outcome_baseline_deadline_perimeter#water", num=5),
            ],
            2,
        ),
        (
            "G24",
            [
                _o(f"esg_target_outcome_baseline_deadline_perimeter#{q}", num=1)
                for q in ("energy", "water", "waste", "workforce")
            ],
            3,
        ),
        ("G27", [_o("declares_no_esg_in_variable_pay")], 0),
        ("G27", [_o("esg_element_unmeasurable")], 1),
        ("G27", [_o("esg_metric_sti_weight_target#climate", num=10)], 2),
        ("G27", [_o("esg_metric_lti_weight_target#workforce", num=15)], 3),
        ("G39", [_o("declares_no_board_esg_responsibility")], 0),
        ("G39", [_o("board_esg_oversight_assigned")], 1),
        (
            "G39",
            [
                _o("board_esg_oversight_assigned"),
                _o("esg_reporting_frequency_defined"),
                _o("esg_reporting_executive_named"),
            ],
            2,
        ),
        (
            "G39",
            [
                _o("board_esg_oversight_assigned"),
                _o("esg_reporting_frequency_defined"),
                _o("esg_reporting_executive_named"),
                _o("esg_meetings_counted_or_dated", num=4),
                _o("esg_topic_or_decision_described"),
            ],
            3,
        ),
    ],
)
def test_rubric_level_rules(ind, rows, level):
    c = _lvl(ind, rows)
    assert c.level == level, (c.rule_fired, c.absence_category)
    assert c.status == "rubric_level" and c.input_version_ids


def test_rubric_e19_conflict_and_s23_suppliers_and_g24_legal_floor():
    c = _lvl("E19", E19_L1 + [_o("declares_no_climate_target")])
    assert c.level is None and c.absence_category == "in_conflict" and c.rule_fired == "E19.conflict"
    c = _lvl("S23", [_o("whistleblowing_channel_described"), _o("whistleblowing_open_external#suppliers")])
    assert c.level == 0 and "atributos não mencionados" in c.notes  # #suppliers não conta (piso legal)
    c = _lvl(
        "G24",
        [
            _o(
                "esg_target_outcome_baseline_deadline_perimeter#workforce",
                num=40,
                flags=["legal_floor: cota de gênero"],
            ),
            _o("esg_target_outcome_baseline_deadline_perimeter#energy", num=10),
        ],
    )
    assert c.level == 1  # a meta de piso legal não conta
    c = _lvl("G27", [_o("esg_metric_sti_weight_target#employee_engagement", num=10)])
    assert c.level is None and c.absence_category == "not_verifiable"  # qualificador fora dos temas materiais


def test_rubric_without_pass_and_provisional_and_absences():
    c = _lvl("G39", [_o("board_esg_oversight_assigned")], has_pass=False)
    assert c.level is None and c.absence_category == "not_collected" and c.status == "rubric_pass_incomplete"
    rows = [
        _o("board_esg_oversight_assigned", conf="confirmed"),
        _o("esg_reporting_frequency_defined"),
        _o("esg_reporting_executive_named", conf="confirmed"),
    ]
    assert _lvl("G39", rows).provisional
    assert not _lvl("G39", [dict(r, verification_status="confirmed") for r in rows]).provisional
    assert not _lvl("G39", [_o("board_esg_oversight_assigned")]).provisional  # nível 1 não exige
    assert _lvl("G39", [], cov="not_available").absence_category == "not_disclosed"
    # C-5 (rubrics_v0.3 engine_readings_review n = 11): com passada registrada, silêncio é não divulgação
    assert _lvl("G39", []).absence_category == "not_disclosed"
    assert _lvl("G39", [_o("no_dedicated_esg_committee_declared")]).absence_category == "not_verifiable"


def test_rubric_unit_publication_withdrawn_and_low_discrimination():
    u = _rubric("R", "T2", {"A": 2, "B": 2, "C": 2, "D": 3})
    assert u.low_discrimination and u.base == "scored"
    assert _rubric("R", "T2", {"A": 2, "B": 2, "C": 2}).base == "withdrawn"
    assert _rubric("R", "T2", {"A": 2, "B": 1}).base == "insufficient"
    rk = _rubric("R", "T2", {"A": 0, "B": 1, "C": 3, "D": 3}, rank=True)  # C18
    assert [rk.cells[e].score for e in "ABCD"] == pytest.approx([0, 100 / 3, 250 / 3, 250 / 3])


# ---------------------------------------------------------------------------- C-1 a C-5 (rubricas v0.3)
def _x(kind="context", decision="AD-T", reason="motivo de teste"):
    return {"kind": kind, "decision": decision, "reason": reason}


def test_c1_exact_exclusion_removes_criterion_and_is_recorded():
    rows = [_o("board_esg_oversight_assigned#audit_committee", vid="v1")]
    assert _lvl("G39", rows).level == 1
    c = rubrics.derive_cell(
        "G39",
        "a",
        2025,
        rows,
        has_pass=True,
        coverage_status=None,
        exclusions={"board_esg_oversight_assigned#audit_committee": _x(decision="AD-2")},
    )
    assert c.level is None and c.absence_category == "not_verifiable"  # não é silêncio: houve observação
    assert c.excluded == [
        {
            "version_id": "v1",
            "slug": "board_esg_oversight_assigned#audit_committee",
            "kind": "context",
            "decision": "AD-2",
            "reason": "motivo de teste",
        }
    ]
    assert "v1" not in c.input_version_ids and any("criterion_exclusions (context)" in n for n in c.notes)
    assert json.loads(c.exclusions_json())[0]["decision"] == "AD-2"
    # exclusão também registrada numa célula sem passada (a auditoria vê o que foi tirado)
    c = rubrics.derive_cell(
        "G39",
        "a",
        2025,
        rows,
        has_pass=False,
        coverage_status=None,
        exclusions={"board_esg_oversight_assigned#audit_committee": _x()},
    )
    assert c.status == "rubric_pass_incomplete" and c.excluded and not c.input_version_ids


def test_c1_unqualified_slug_does_not_match_qualified_and_vice_versa():
    q = [_o("board_esg_oversight_assigned#audit_committee")]
    c = rubrics.derive_cell(
        "G39", "a", 2025, q, has_pass=True, coverage_status=None, exclusions={"board_esg_oversight_assigned": _x()}
    )
    assert c.level == 1 and not c.excluded
    u = [_o("board_esg_oversight_assigned")]
    c = rubrics.derive_cell(
        "G39",
        "a",
        2025,
        u,
        has_pass=True,
        coverage_status=None,
        exclusions={"board_esg_oversight_assigned#audit_committee": _x()},
    )
    assert c.level == 1 and not c.excluded


def test_c1_partial_declaration_does_not_create_conflict():
    rows = [_o("declares_no_ethics_training#insider_instruments", vid="d"), _o("ethics_training_described")]
    c = rubrics.derive_cell(
        "G13",
        "a",
        2025,
        rows,
        has_pass=True,
        coverage_status=None,
        exclusions={"declares_no_ethics_training#insider_instruments": _x(kind="partial_declaration")},
    )
    assert c.level == 1 and c.absence_category is None and c.excluded[0]["kind"] == "partial_declaration"


def test_c2_magnitude_zero_does_not_satisfy_positive_criterion():
    cov0 = _o("supplier_social_assessment_coverage_quantified", num=0)
    assert _lvl("S38", [cov0]).level is None  # 0% não é cobertura
    assert _lvl("S38", [cov0, _o("supplier_social_requirements_in_contracts")]).level == 0
    assert _lvl("G13", [_o("ethics_training_coverage_quantified", num=0, perimeter="group")]).level is None
    cov = dict(_o("supplier_social_assessment_coverage_quantified", num=72), document_id="docA")
    f0 = dict(_o("supplier_social_findings_remediation_disclosed#findings", num=0), document_id="docB")
    assert _lvl("S38", [cov, f0]).level == 1  # zero sem base na mesma fonte
    assert _lvl("S38", [cov, dict(f0, document_id="docA")]).level == 2  # zero com base declarada na fonte
    rem0 = _o("supplier_social_findings_remediation_disclosed#remediation", num=0)
    f3 = _o("supplier_social_findings_remediation_disclosed#findings", num=3)
    assert _lvl("S38", [cov, f3, rem0]).level == 2  # remediação 0 não sustenta o 3


def test_c3_conflict_only_for_unscoped_declarations():
    # qualificador de escopo: nem conflito nem nível 0 (sem precisar de criterion_exclusions)
    c = _lvl("G27", [_o("declares_no_esg_in_variable_pay#climate"), _o("esg_element_unmeasurable")])
    assert c.level == 1 and c.absence_category is None
    assert _lvl("G13", [_o("declares_no_ethics_training#insider_instruments")]).absence_category == "not_verifiable"
    # sem qualificador: conflito com nível >= 1
    c = _lvl("G27", [_o("declares_no_esg_in_variable_pay"), _o("esg_element_unmeasurable")])
    assert c.level is None and c.absence_category == "in_conflict"
    # G24: qualificador de conteúdo do nível 0 (not_excluded_on_purpose) mantém nível 0 e conflito
    assert _lvl("G24", [_o("declares_no_esg_targets#activity_only")]).level == 0
    assert _lvl("G24", [_o("declares_no_esg_targets#energy_activity", num=270)]).level == 0
    c = _lvl(
        "G24",
        [
            _o("declares_no_esg_targets#non_quantified_targets_only"),
            _o("esg_target_outcome_baseline_deadline_perimeter#energy", num=10),
        ],
    )
    assert c.absence_category == "in_conflict"
    # E19: a regra explícita do YAML continua valendo
    assert _lvl("E19", E19_L1 + [_o("declares_no_climate_target")]).absence_category == "in_conflict"


def test_c4_provisional_only_from_supporting_observations():
    sup = [
        _o(s, conf="confirmed")
        for s in ("board_esg_oversight_assigned", "esg_reporting_frequency_defined", "esg_reporting_executive_named")
    ]
    ctx = _o("ctx_committee_meets_quarterly")  # não confirmada, não sustenta o nível
    c = _lvl("G39", sup + [ctx])
    assert c.level == 2 and not c.provisional
    assert ctx["version_id"] not in c.support_version_ids
    assert set(c.support_version_ids) == {r["version_id"] for r in sup}
    c = _lvl("G39", sup[:2] + [_o("esg_reporting_executive_named")])
    assert c.level == 2 and c.provisional


def test_c5_pass_without_observation_is_not_disclosed():
    assert _lvl("G39", []).absence_category == "not_disclosed"
    assert _lvl("G39", [], cov="potential").absence_category == "not_disclosed"
    assert _lvl("G39", [], has_pass=False).absence_category == "not_collected"


# ============================================================================ integração com o motor
def _scoring_set(lab, extra_units=()):
    subcat = {i["id"]: i["theme"] for i in lab.matrix["indicators"]}
    units = [
        {"unit_id": "E02", "indicator_id": "E02", "pillar": "E", "kind": "quant_rank", "polarity": "lower_is_better"},
        {
            "unit_id": "E16",
            "indicator_id": "E16",
            "pillar": "E",
            "kind": "quant_rank",
            "polarity": "lower_is_better",
            "proxy_substitution": ["PX-E16-MEMB"],
        },
        {"unit_id": "S02", "indicator_id": "S02", "pillar": "S", "kind": "quant_rank", "polarity": "lower_is_better"},
        {
            "unit_id": "S08",
            "indicator_id": "S08",
            "pillar": "S",
            "kind": "quant_rank",
            "polarity": "higher_is_better",
            "publication_override": "force_descriptive",
        },
        {"unit_id": "G01", "indicator_id": "G01", "pillar": "G", "kind": "quant_rank", "polarity": "higher_is_better"},
        {"unit_id": "G05", "indicator_id": "G05", "pillar": "G", "kind": "quant_rank", "polarity": "higher_is_better"},
        {
            "unit_id": "G39",
            "indicator_id": "G39",
            "pillar": "G",
            "kind": "rubric_level",
            "polarity": "higher_is_better",
        },
        *extra_units,
    ]
    for u in units:
        u["theme"] = subcat[u["indicator_id"]]
    struct = {p: sorted({u["theme"] for u in units if u["pillar"] == p}) for p in "ESG"}
    return {"version": "0.3.0-test", "reference_set": SIX, "pillar_structure": struct, "units": units}


class Lab8(Lab3):
    def __init__(self, root, registry, *, method=True):
        root.mkdir(parents=True, exist_ok=True)
        super().__init__(root, registry)
        subcat = {i.id: i.subcategory for i in registry.indicators}
        self.matrix["indicators"].append(
            {
                "id": "G39",
                "pillar": "G",
                "theme": subcat["G39"],
                "class": "management",
                "scoring_eligibility": "not_scored",
                "comparison_type": "structured_qualitative",
                "normalization": {"form": "categorical_map"},
                "overlap_group": None,
                "preferred_in_group": False,
            }
        )
        self.proxies["proxies"].append(
            {
                "id": "PX-E16-MEMB",
                "original_indicator": "E16",
                "definition": "kgCO2e/aluno estimado",
                "unit": "tCO2e/member",
            }
        )
        self.config["version"] = "0.8.0"
        self.config["publication_v04"] = {
            "force_descriptive": [],
            "scenarios_emit_pillars": False,
            "scenarios_emit_rankings": False,
            "dropped_use_row_is_error": True,
            "ddq_aggregate_comparison": False,
            "ddq_for_b3": False,
            "pending_user_approval": [],
        }
        self.passes = []
        self.subs = [
            {
                "original": "E16",
                "priority": 1,
                "proxy_id": "PX-E16-MEMB",
                "mode": "positioned",
                "polarity": "lower_is_better",
                "weight_factor": 0.5,
                "nature": "calculated",
            }
        ]
        self.extra_units = []
        self.rubrics_doc = None  # None = rubrics_v0.2.yaml (sem criterion_exclusions)
        if method:
            self.config["method_v03"] = {
                "enabled": True,
                "groups": ["core"],
                "force_indicative": ["S08"],
                "stats": {"focal_entity": "a"},
            }

    def write(self):
        super().write()
        m = self.config.get("method_v03")
        if m is None:
            return
        (self.root / "sset.yaml").write_text(
            yaml.safe_dump(_scoring_set(self, self.extra_units), allow_unicode=True), encoding="utf-8"
        )
        (self.root / "passes.yaml").write_text(
            yaml.safe_dump({"version": "0.1.0-test", "passes": self.passes}), encoding="utf-8"
        )
        (self.root / "subs.yaml").write_text(
            yaml.safe_dump({"version": "0.1.0-test", "default_weight_factor": 0.5, "substitutions": self.subs}),
            encoding="utf-8",
        )
        rubrics = ROOT / "config/scoring/rubrics_v0.2.yaml"
        if self.rubrics_doc is not None:
            rubrics = self.root / "rubrics.yaml"
            rubrics.write_text(yaml.safe_dump(self.rubrics_doc, allow_unicode=True), encoding="utf-8")
        m.update(
            scoring_set_file=(self.root / "sset.yaml").as_posix(),
            rubrics_file=rubrics.as_posix(),
            rubric_passes_file=(self.root / "passes.yaml").as_posix(),
            proxy_substitution_file=(self.root / "subs.yaml").as_posix(),
        )
        (self.root / "pilot.yaml").write_text(yaml.safe_dump(self.config, allow_unicode=True), encoding="utf-8")


def _fill(lab, *, b3=False):
    lab.simple("E02", dict(zip(SIX[:5], [10, 20, 30, 40, 50])), unit="MWh/club")
    lab.simple("E16", dict(zip("abcd", [4.0, 3.0, 2.0, 1.0])), unit="tCO2e/member")
    lab.simple("S02", dict(zip("abc", [30, 40, 50])), unit="%")
    lab.simple("S08", dict(zip("abcde", [10, 20, 30, 40, 45])), unit="%")
    lab.simple("G01", dict(zip(SIX, [20, 40, 60, 80, 90, 100])), unit="%", flags=())
    lab.simple("G05", dict(zip("abcd", [80, 85, 90, 95])), unit="%")
    v = lab.add("e", "PX-E16-MEMB", 2.5, unit="tCO2e/member")
    lab.rows.append(
        {
            "indicator_id": "PX-E16-MEMB",
            "entity_id": "e",
            "fiscal_year": 2025,
            "status": "use",
            "derivation": "none",
            "numerator_version_ids": [v],
            "proxy_of": "E16",
            "unit": "tCO2e/member",
        }
    )
    for e, slugs in {
        "a": ["board_esg_oversight_assigned"],
        "b": ["board_esg_oversight_assigned", "esg_reporting_frequency_defined", "esg_reporting_executive_named"],
        "c": ["declares_no_board_esg_responsibility"],
        "d": ["board_esg_oversight_assigned"],
    }.items():
        for s in slugs:
            lab.add(e, "G39", None, vtype="boolean", vbool=True, basis=f"rubric_criterion:{s}", unit=None)
    if b3:
        lab.simple("G01", {f"r{i}": 10.0 * i for i in range(4)}, unit="%")


@pytest.fixture
def lab8(tmp_path, registry):  # noqa: F811
    return Lab8(tmp_path / "on", registry)


def _b3_registry(lab):
    lab.config["comparison_groups"]["b3_adjusted"]["reference_peer_groups"] = ["extended"]
    lab.registry = Registry(
        indicators=lab.registry.indicators,
        entities=tuple([_entity(e) for e in [*SIX, "p", "q"]] + [_entity(f"r{i}", "extended") for i in range(4)]),
    )


def test_engine_method_on_columns_tables_and_rubric_without_pass(lab8):
    _fill(lab8)
    res = lab8.run()
    ind = res.tables["indicator_scores"]
    for c in (
        "unit_kind",
        "publication_level",
        "theme_evaluated",
        "unit_weight_v03",
        "effective_weight",
        "score_source",
        "support_class",
        "proxy_id",
        "rubric_level",
        "rubric_rule_fired",
        "low_discrimination",
    ):
        assert c in ind.columns, c
    for name in ("group_stats", "theme_profile", "sensitivity_v03", "ranking_stability"):
        assert name in res.tables and res.tables[name].height, name
    g39 = _ind(res, "G39", "a")
    assert g39["rubric_level"] is None and g39["absence_category"] == "not_collected"
    assert g39["detail"] == "rubric_pass_incomplete" and g39["publication_level"] == "data_only"
    s02 = _ind(res, "S02", "a")
    assert s02["publication_state"] == "ranked_indicative" and s02["score"] == pytest.approx(100.0)
    s08 = _ind(res, "S08", "a")  # force_indicative prevalece sobre o force_descriptive do scoring set
    assert (
        s08["publication_level"] == "indicative" and s08["score"] is not None and "INDICATIVO FORÇADO" in s08["flags"]
    )
    e16 = _ind(res, "E16", "e")
    assert e16["score_source"] == "proxy" and e16["proxy_id"] == "PX-E16-MEMB" and e16["score"] is None
    assert e16["proxy_score"] == pytest.approx(50.0) and e16["effective_weight"] > 0
    pil = res.tables["pillar_scores"].filter((pl.col("group_id") == "core") & (pl.col("fiscal_year") == 2025))
    assert {"level", "evaluated_coverage", "structural_coverage", "confidence", "share_proxy"} <= set(pil.columns)
    rk = res.tables["rankings"].filter((pl.col("group_id") == "core") & (pl.col("ranking") == "esg_performance"))
    assert {"level", "confidence", "position_full_only", "n_ranked_full"} <= set(rk.columns)
    sens = res.tables["sensitivity_v03"]
    assert set(sens["scenario_id"].unique()) == {"C00", *SCENARIOS}
    # cenários nunca nas tabelas oficiais
    assert "C05" not in set(res.tables["rankings"]["scenario_id"].unique())
    # C07 (pesos) não altera pilares; C03 (sem proxy) só altera a empresa substituída (e) no E
    key = ["fiscal_year", "entity_id", "measure"]

    def sc(sid, m):
        return (
            sens.filter((pl.col("scenario_id") == sid) & pl.col("measure").is_in(m))
            .sort(key)
            .select(*key, "level", "score")
        )

    assert sc("C07", ["E", "S", "G"]).equals(sc("C00", ["E", "S", "G"]))
    d = (
        sc("C03", ["E"])
        .join(sc("C00", ["E"]), on=key, suffix="_0")
        .filter(
            (pl.col("score").fill_null(-1) != pl.col("score_0").fill_null(-1)) | (pl.col("level") != pl.col("level_0"))
        )
    )
    assert set(d["entity_id"]) <= {"e"}
    md = report.markdown(res)
    assert "Nota ESG, ranking e médias" in md and "Notas indicativas dependem de regras de método" in md


def test_engine_rubric_with_pass_scores_and_is_provisional(lab8):
    _fill(lab8)
    lab8.passes = [{"indicator_id": "G39", "fiscal_year": 2025, "entities": SIX}]
    res = lab8.run()
    lv = {e: _ind(res, "G39", e)["rubric_level"] for e in "abcd"}
    assert lv == {"a": 1, "b": 2, "c": 0, "d": 1}
    b = _ind(res, "G39", "b")
    assert b["publication_level"] == "full" and b["score"] == pytest.approx(66.7) and "PROVISÓRIO" in b["flags"]
    assert b["support_class"] == "provisional" and b["rubric_version"] == "0.2.0"
    assert _ind(res, "G39", "e")["absence_category"] == "not_disclosed"  # C-5: passada registrada, sem observação
    assert _ind(res, "G39", "f")["absence_category"] == "not_disclosed"


def _rubrics_doc(exclusions):
    return {
        "version": "0.3.0-test",
        "scale": {"fixed_map": {0: 0.0, 1: 33.3, 2: 66.7, 3: 100.0}},
        "rubrics": [{"indicator_id": "G39"}],
        "criterion_exclusions": exclusions,
    }


def test_engine_c1_exclusion_applied_recorded_and_orphan_warning(lab8):
    _fill(lab8)
    lab8.passes = [{"indicator_id": "G39", "fiscal_year": 2025, "entities": SIX}]
    lab8.rubrics_doc = _rubrics_doc(
        [
            {
                "indicator_id": "G39",
                "entity_id": "a",
                "fiscal_years": [2025],
                "slug": "board_esg_oversight_assigned",
                "kind": "context",
                "decision": "AD-T",
                "reason": "mandato genérico",
                "effect": "a: 1 -> sem nível",
            },
            {
                "indicator_id": "G39",
                "entity_id": "e",
                "fiscal_years": [2025],
                "slug": "board_esg_oversight_assigned",
                "kind": "legal_floor",
                "decision": "piso T",
                "reason": "sem observação: órfã",
            },
        ]
    )
    res = lab8.run()
    a = _ind(res, "G39", "a")
    assert a["rubric_level"] is None and a["absence_category"] == "not_verifiable"
    ex = json.loads(a["rubric_exclusions"])
    assert [(x["slug"], x["kind"], x["decision"], x["reason"]) for x in ex] == [
        ("board_esg_oversight_assigned", "context", "AD-T", "mandato genérico")
    ]
    assert a["rubric_excluded_version_ids"] == ex[0]["version_id"]
    d = _ind(res, "G39", "d")
    assert d["rubric_level"] == 1 and d["rubric_exclusions"] is None
    assert any("exclusão órfã: G39/e/2025/board_esg_oversight_assigned" in w for w in res.warnings)
    assert res.v03_exclusions["orphans"] == ["G39/e/2025/board_esg_oversight_assigned"]
    assert res.v03_exclusions["applied_observations"] == 1
    assert _ind(res, "G39", "b")["rubric_version"] == "0.3.0-test"


def test_engine_without_exclusions_block_keeps_behaviour(lab8):
    _fill(lab8)
    assert lab8.bundle().v03.criterion_exclusions == ()  # rubrics_v0.2.yaml: sem o bloco
    lab8.passes = [{"indicator_id": "G39", "fiscal_year": 2025, "entities": SIX}]
    res = lab8.run()
    assert res.v03_exclusions is None and _ind(res, "G39", "a")["rubric_level"] == 1


_GOOD_X = {
    "indicator_id": "G39",
    "entity_id": "a",
    "fiscal_years": [2025],
    "slug": "board_esg_oversight_assigned",
    "kind": "context",
    "decision": "AD-T",
    "reason": "r",
}


@pytest.mark.parametrize(
    "bad,msg",
    [
        ({"reason": None}, "reason"),
        ({"kind": "boundary"}, "kind"),
        ({"indicator_id": "E02"}, "não é rubrica adotada"),
        ({"entity_id": "zz"}, "fora do universo"),
        ({"fiscal_years": 2025}, "fiscal_years"),
        ({"slug": "rubric_criterion:board_esg_oversight_assigned"}, "prefixo"),
        ({"extra_field": 1}, "extra_field"),
    ],
)
def test_engine_malformed_exclusions_block_fails_on_load(lab8, bad, msg):
    _fill(lab8)
    x = {**_GOOD_X, **bad}
    lab8.rubrics_doc = _rubrics_doc([{k: v for k, v in x.items() if v is not None}])
    with pytest.raises(ScoringConfigError, match=f"criterion_exclusions malformado.*{msg}"):
        lab8.bundle()


def test_engine_exclusions_block_must_be_list_and_without_duplicates(lab8):
    _fill(lab8)
    lab8.rubrics_doc = _rubrics_doc({"G39": "x"})
    with pytest.raises(ScoringConfigError, match="criterion_exclusions deve ser uma lista"):
        lab8.bundle()
    lab8.rubrics_doc = _rubrics_doc([_GOOD_X, dict(_GOOD_X, kind="legal_floor")])
    with pytest.raises(ScoringConfigError, match="repetida"):
        lab8.bundle()


def test_engine_proxy_does_not_change_others(lab8, tmp_path, registry):  # noqa: F811
    _fill(lab8)
    res = lab8.run()
    other = Lab8(tmp_path / "nopx", registry)
    _fill(other)
    other.rows = [r for r in other.rows if r["indicator_id"] != "PX-E16-MEMB"]
    res2 = other.run()
    for e in "abcd":
        a, b = _ind(res, "E16", e), _ind(res2, "E16", e)
        assert (a["score"], a["position"], a["n_peers"]) == (b["score"], b["position"], b["n_peers"])
    assert _ind(res2, "E16", "e")["score_source"] is None


def _strip(df: pl.DataFrame) -> pl.DataFrame:
    # proveniência da configuração e caminhos dos diretórios temporários (únicas diferenças admitidas, §8.3)
    drop = [
        c for c in df.columns if c in ("label", "config_version", "config_sha256", "engine_version", "roles_source")
    ]
    return df.drop(drop)


def test_regression_method_absent_or_disabled_equals_v07_and_no_new_columns(tmp_path, registry):  # noqa: F811
    """§8: method_v03 ausente = caminho v0.7 (sem colunas/tabelas novas); enabled: false = idem."""
    outs = []
    for name, method in (("absent", None), ("off", {"enabled": False, "groups": ["core"]})):
        lab = Lab8(tmp_path / name, registry, method=False)
        lab.config["publication_v04"]["force_descriptive"] = ["S08"]
        if method is not None:
            lab.config["method_v03"] = method
        _b3_registry(lab)
        _fill(lab, b3=True)
        outs.append(lab.run())
    a, b = outs
    assert set(a.tables) == set(b.tables)
    assert not {"group_stats", "theme_profile", "sensitivity_v03", "ranking_stability"} & set(a.tables)
    assert "unit_kind" not in a.tables["indicator_scores"].columns and "level" not in a.tables["pillar_scores"].columns
    for k in a.tables:
        assert _strip(a.tables[k]).equals(_strip(b.tables[k])), k


def test_b3_unchanged_with_method_on(tmp_path, registry):  # noqa: F811
    outs = []
    for name, on in (("off", False), ("on", True)):
        lab = Lab8(tmp_path / name, registry, method=on)
        if not on:
            # equivalente v0.7 do pilot 0.8: S08 descritivo forçado (no ligado, vem de force_indicative)
            lab.config["publication_v04"]["force_descriptive"] = ["S08"]
        _b3_registry(lab)
        _fill(lab, b3=True)
        lab.simple("S08", {f"r{i}": 10.0 + i for i in range(4)}, unit="%")
        outs.append(lab.run())
    off, on = outs
    s08 = on.tables["indicator_scores"].filter(
        (pl.col("group_id") == "b3_adjusted") & (pl.col("indicator_id") == "S08")
    )
    assert s08.height and set(s08["publication_state"].drop_nulls()) == {"descriptive"}
    for t in ("indicator_scores", "pillar_scores", "esg_performance", "rankings"):
        cols = [
            c for c in off.tables[t].columns if c not in ("label", "config_version", "config_sha256", "roles_source")
        ]
        x = off.tables[t].filter(pl.col("group_id") == "b3_adjusted").select(cols)
        y = on.tables[t].filter(pl.col("group_id") == "b3_adjusted").select(cols)
        assert x.equals(y), t
        assert x.height or t == "rankings", t


def test_estimate_guard_x05_still_blocks_with_method_on(lab8):
    from seib.scoring.inputs import DroppedUseRowsError

    _fill(lab8)
    lab8.config["eligibility"]["natures"] = ["reported", "ai_extracted", "calculated", "estimated"]
    v = lab8.add("f", "E02", 60, unit="MWh/club", nature="estimated")
    lab8.use("E02", "f", v, unit="MWh/club")  # sem a marca ESTIMATIVA
    with pytest.raises(DroppedUseRowsError, match="1 linha"):
        lab8.run()


def test_marks_still_in_ranking_text_with_method_on(lab8):
    _fill(lab8)
    v = lab8.add("a", "S02", 20, unit="%", basis="lim", flags=())
    lab8.rows = [r for r in lab8.rows if not (r["indicator_id"] == "S02" and r["entity_id"] == "a")]
    lab8.use("S02", "a", v, unit="%", flags=["LIMITE SUPERIOR: só clubes próprios"])
    res = lab8.run()
    md = report.markdown(res)
    assert "S02 (ranking)" in md and "[LIMITE SUPERIOR]" in md
    assert _ind(res, "S02", "a")["support_class"] == "limit"


def test_scoring_set_validation_errors(lab8):
    _fill(lab8)
    lab8.extra_units = [
        {"unit_id": "X", "indicator_id": "E22", "pillar": "E", "kind": "quant_rank", "polarity": "higher_is_better"}
    ]  # polaridade diferente do papel
    with pytest.raises(ScoringConfigError, match="polaridade"):
        lab8.bundle()


def test_real_pilot_v08_loads_and_v07_default_unchanged():
    b = load_bundle(ROOT / "config/scoring/pilot_v0.8.yaml", ROOT, None)
    m = b.config.method_v03
    assert b.config.v03_on and m.groups == ["fitness_core"] and m.force_indicative == ["S08"]
    assert "S08" not in b.config.publication_v04.force_descriptive
    assert b.v03 is not None and len(b.v03.scoring_set.units) == 25
    # registro de passadas preenchido (decisão do architect, Ciclo 3): as células carregadas são exatamente
    # as do arquivo (contadas dele, sem número fixo), todas de rubricas do scoring set e de entidades do universo
    pdoc = yaml.safe_load((ROOT / m.rubric_passes_file).read_text(encoding="utf-8"))
    expected = {(p["indicator_id"], int(p["fiscal_year"]), e) for p in pdoc["passes"] for e in p["entities"]}
    assert expected and b.v03.passes == frozenset(expected)
    assert {i for i, _, _ in b.v03.passes} <= set(b.v03.rubric_maps)
    assert {e for _, _, e in b.v03.passes} <= set(b.config.universe.reference_set)
    # C-1: o bloco criterion_exclusions do arquivo de rubricas apontado é carregado inteiro
    rdoc = yaml.safe_load((ROOT / m.rubrics_file).read_text(encoding="utf-8"))
    assert len(b.v03.criterion_exclusions) == len(rdoc.get("criterion_exclusions") or [])
    assert m.indicator_publication.full_min_peers == 4 and m.proxies.weight_factor == 0.5
    from seib.scoring import ENGINE_VERSION, cli

    # motor 0.8.1 (auditoria v0.8). Em 2026-11-18 o architect promoveu a v0.8 a configuração padrão do CLI,
    # depois das correções pós-auditoria; a v0.7 continua carregável e sem método v0.3 (linhas abaixo)
    # Ciclo 4 (reauditoria v0.8.1): motor 0.9.0 e pilot_v0.9 como padrão; a v0.8 segue carregável (este teste)
    assert ENGINE_VERSION == "0.13.0" and cli.DEFAULT_CONFIG.name == "pilot_v0.14.yaml"
    b7 = load_bundle(ROOT / "config/scoring/pilot_v0.7.yaml", ROOT, None)
    assert b7.config.method_v03 is None and b7.v03 is None
