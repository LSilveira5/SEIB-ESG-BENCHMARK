"""Motor de scoring 0.8.1 — mudanças da auditoria da v0.8 (docs/audits/2026-11-17-auditoria-v0.8-ciclo-3.md).
Dados SINTÉTICOS.

Cobre: cada parâmetro novo com o valor padrão reproduz a saída do 0.8.0; `ranking_scope: all_pillars` tira do
ranking principal quem tem dois pilares e o põe em `esg_partial` (Y-2); retirar um pilar fraco não eleva mais a
empresa no ranking principal (regressão do caso achado pela auditoria); cobertura estrutural abaixo do limiar
rebaixa a plena (Y-6); C15/C20 inversos; C20–C24 alteram só o que declaram; texto do RANKING com nível,
confiança e as duas coberturas ao lado de cada nota, empate técnico, posição relativa e oficial × C17 (Y-1,
Y-11); flag do S08 indicativo forçado; parcela das rubricas depois do teto; campos aditivos do dashboard.
"""

from __future__ import annotations

import types

import polars as pl
import pytest

from seib.scoring import matrix, report, rubrics, v03
from seib.scoring.config import MethodV03, ScoringConfigError
from seib.scoring.engine_v03 import (
    C15_INVERSE_LABEL,
    C20_INVERSE_LABEL,
    FORCED_INDICATIVE_FLAG,
    SCENARIOS,
    SCENARIOS_081,
    _scenario_cell,
    esg_main,
    scenario_variant,
)

from .test_scoring import _ind, registry  # noqa: F401  (fixture)
from .test_scoring_v03 import SIX
from .test_scoring_v08 import _GOOD_X, Lab8, _diff, _eval, _fill, _o, _p, _pe, _rubrics_doc, _strip
from .test_scoring_v08 import SIX as SIX8

assert SIX == SIX8
YEAR = 2025


# ============================================================================ padrões
def test_new_parameters_default_to_engine_080_behaviour():
    m = MethodV03(enabled=True)
    assert m.esg.ranking_scope == "any"
    assert m.pillar_levels.full_min_structural_coverage is None
    assert m.sensitivity.exclusion_toggles == [] and m.jurisdictions is None
    assert m.sensitivity.scenarios == [f"C{i:02d}" for i in range(1, 20)]  # C20+ só se listados


def _run(lab, **method):
    for k, v in method.items():
        lab.config["method_v03"][k] = {**lab.config["method_v03"].get(k, {}), **v} if isinstance(v, dict) else v
    _fill(lab)
    return lab.run()


def test_engine_explicit_defaults_equal_implicit_and_add_nothing(tmp_path, registry):  # noqa: F811
    a = _run(Lab8(tmp_path / "implicit", registry))
    b = _run(
        Lab8(tmp_path / "explicit", registry),
        esg={"ranking_scope": "any"},
        pillar_levels={"full_min_structural_coverage": None},
    )
    assert set(a.tables) == set(b.tables) and "esg_partial" not in a.tables
    for k in a.tables:
        assert _strip(a.tables[k]).equals(_strip(b.tables[k])), k
    assert "main_base" not in a.tables["group_stats"].columns
    assert "in_main_ranking" not in a.tables["rankings"].columns
    assert "in_main_ranking" not in a.tables["sensitivity_v03"].columns
    assert set(a.tables["group_stats"]["base"].unique()) == {"all", "full_only"}


# ============================================================================ Y-2: ranking principal
@pytest.fixture
def scoped(tmp_path, registry):  # noqa: F811
    return (
        _run(Lab8(tmp_path / "any", registry)),
        _run(Lab8(tmp_path / "all", registry), esg={"ranking_scope": "all_pillars"}),
    )


def _esg(res, y=YEAR):
    return {
        r["entity_id"]: r
        for r in res.tables["esg_performance"]
        .filter((pl.col("group_id") == "core") & (pl.col("fiscal_year") == y) & (pl.col("membership") == "reference"))
        .iter_rows(named=True)
    }


def _rank(res, y=YEAR, ranking="esg_performance"):
    return {
        r["entity_id"]: r
        for r in res.tables["rankings"]
        .filter((pl.col("group_id") == "core") & (pl.col("fiscal_year") == y) & (pl.col("ranking") == ranking))
        .iter_rows(named=True)
    }


def test_all_pillars_moves_two_pillar_companies_to_esg_partial(scoped):
    any_, all_ = scoped
    esg = _esg(all_)
    three = {e for e, r in esg.items() if r["esg_score"] is not None and r["pillars_used"] == "E,S,G"}
    two = {e for e, r in esg.items() if r["esg_score"] is not None and r["pillars_used"] != "E,S,G"}
    assert three and two, "dados sintéticos precisam ter empresas com três e com dois pilares"
    rk = _rank(all_)
    assert {e for e, r in rk.items() if r["position"] is not None} == three
    assert all(rk[e]["position"] is None and rk[e]["in_main_ranking"] is False for e in two)
    assert all(rk[e]["n_ranked"] == len(three) for e in rk)
    assert sorted(r["position"] for r in rk.values() if r["position"] is not None) == list(range(1, len(three) + 1))
    part = all_.tables["esg_partial"].filter((pl.col("group_id") == "core") & (pl.col("fiscal_year") == YEAR))
    assert set(part["entity_id"]) == two
    for r in part.iter_rows(named=True):
        assert (
            r["score"] == pytest.approx(esg[r["entity_id"]]["esg_score"]) and "fora do ranking principal" in r["reason"]
        )
        assert r["missing_pillars"] and r["level"] == esg[r["entity_id"]]["esg_level"]
    # notas idênticas; só a posição muda (o escopo não altera nenhuma nota)
    a = _esg(any_)
    assert {e: r["esg_score"] for e, r in a.items()} == {e: r["esg_score"] for e, r in esg.items()}
    # rankings de pilar intocados
    for pil in "ESG":
        assert {e: r["position"] for e, r in _rank(any_, ranking=f"pillar_{pil}").items()} == {
            e: r["position"] for e, r in _rank(all_, ranking=f"pillar_{pil}").items()
        }


def test_group_stats_two_bases_and_main_base(scoped):
    _, all_ = scoped
    gs = all_.tables["group_stats"].filter((pl.col("group_id") == "core") & (pl.col("fiscal_year") == YEAR))
    esg = gs.filter(pl.col("measure") == "ESG")
    assert set(esg["base"]) == {"all", "full_only", "all_pillars"}
    main = {r["base"]: r for r in esg.iter_rows(named=True)}
    n_three = sum(1 for r in _esg(all_).values() if r["esg_score"] is not None and r["pillars_used"] == "E,S,G")
    n_all = sum(1 for r in _esg(all_).values() if r["esg_score"] is not None)
    assert main["all_pillars"]["n"] == n_three and main["all"]["n"] == n_all
    assert main["all_pillars"]["main_base"] is True and main["all"]["main_base"] is False
    for m in "ESG":
        rows = {r["base"]: r for r in gs.filter(pl.col("measure") == m).iter_rows(named=True)}
        assert set(rows) == {"all", "full_only"} and rows["all"]["main_base"] is True


def test_stability_uses_main_ranking(scoped):
    _, all_ = scoped
    stab = all_.tables["ranking_stability"].filter(
        (pl.col("group_id") == "core") & (pl.col("fiscal_year") == YEAR) & (pl.col("entity_id") != "__group__")
    )
    rk = _rank(all_)
    for r in stab.iter_rows(named=True):
        assert r["official_position"] == (rk.get(r["entity_id"]) or {}).get("position")
    s = all_.tables["sensitivity_v03"].filter(
        (pl.col("scenario_id") == "C00") & (pl.col("measure") == "ESG") & (pl.col("fiscal_year") == YEAR)
    )
    for r in s.iter_rows(named=True):
        assert r["position"] == (rk.get(r["entity_id"]) or {}).get("position")
        assert r["in_main_ranking"] == (r["position"] is not None) and r["ranking_scope"] == "all_pillars"


def _three(e, s):
    return {
        "E": _pe(v03.FULL, e, v03.CONF_MED),
        "S": _pe(v03.FULL, s, v03.CONF_MED) if s is not None else _pe(v03.NONE, None, None),
        "G": _pe(v03.FULL, 50.0, v03.CONF_MED),
    }


def _main_positions(pillars: dict[str, dict], scope: str) -> dict[str, int]:
    p = _p(esg={"ranking_scope": scope})
    esg = {e: v03.consolidate(pp, dict(p.esg.weights), p, e) for e, pp in pillars.items()}
    ye = types.SimpleNamespace(esg=esg)
    main = esg_main(ye, list(pillars), scope)
    return v03.positions({e: esg[e].score for e in main})


def test_removing_weak_pillar_no_longer_raises_company_in_main_ranking():
    """Caso da auditoria (Y-2): retirar o S23 da The Gym Group a ELEVAVA de 2ª para 1ª (renormalização)."""
    base = {"top": _three(60.0, 60.0), "x": _three(90.0, 10.0), "low": _three(40.0, 40.0)}
    without = {**base, "x": _three(90.0, None)}  # mesmo X, sem o pilar S (fraco)
    # escopo antigo: a falha reproduzida (X sobe ao retirar o pilar fraco)
    assert _main_positions(base, "any")["x"] == 2 and _main_positions(without, "any")["x"] == 1
    # escopo novo: sem o pilar, X sai do ranking principal; nunca fica acima da posição com os três pilares
    assert _main_positions(base, "all_pillars")["x"] == 2
    assert "x" not in _main_positions(without, "all_pillars")
    assert _main_positions(without, "all_pillars") == {"top": 1, "low": 2}


# ============================================================================ Y-6: cobertura estrutural
def test_structural_coverage_below_threshold_demotes_full_to_indicative():
    off = _eval()
    assert off.pillars[("D", "E")].level == v03.FULL and off.pillars[("D", "E")].cstar == pytest.approx(0.5)
    at = _eval(p=_p(pillar_levels={"full_min_structural_coverage": 0.50}))
    assert at.pillars[("D", "E")].level == v03.FULL  # 0,50 >= 0,50: continua plena
    above = _eval(p=_p(pillar_levels={"full_min_structural_coverage": 0.60}))
    d, a = above.pillars[("D", "E")], above.pillars[("A", "E")]
    assert d.level == v03.INDICATIVE and "cobertura estrutural 0.5000 < 0.6" in d.level_reason
    assert d.score == pytest.approx(off.pillars[("D", "E")].score)  # nota não muda, só o rótulo
    assert a.level == v03.FULL  # A tem c* = 0,625


# ============================================================================ cenários
def test_c15_and_c20_are_inverse_when_official_already_adopts_the_rule():
    p0 = _p()
    assert scenario_variant(p0, "C15").params.pillar_levels.full_min_structural_coverage == 0.50
    assert scenario_variant(p0, "C15").label == SCENARIOS["C15"][0]
    assert scenario_variant(p0, "C20").params.esg.ranking_scope == "all_pillars"
    assert scenario_variant(p0, "C20").label == SCENARIOS_081["C20"][0]
    p1 = _p(esg={"ranking_scope": "all_pillars"}, pillar_levels={"full_min_structural_coverage": 0.50})
    v15, v20 = scenario_variant(p1, "C15"), scenario_variant(p1, "C20")
    assert v15.params.pillar_levels.full_min_structural_coverage is None
    assert v15.label == C15_INVERSE_LABEL.format(thr=0.5)
    assert v20.params.esg.ranking_scope == "any" and v20.label == C20_INVERSE_LABEL


_TOGGLE = {
    "scenario_id": "C24",
    "label": "sem a exclusão de teste",
    "indicator_id": "G39",
    "entity_id": "a",
    "fiscal_year": 2025,
    "slug": "board_esg_oversight_assigned",
}
EXPECTED_081 = {
    "C20": (["esg.ranking_scope"], None),
    "C21": ([], "unverified_floor"),
    "C21b": ([], "unverified_floor"),
    "C22": ([], "provisional_to_1"),
    "C23": ([], "declaration_silence"),
    "C24": ([], "exclusion_off"),
}


@pytest.mark.parametrize("official", ["any", "all_pillars"])
@pytest.mark.parametrize("sid", sorted(EXPECTED_081))
def test_new_scenarios_change_only_what_they_declare(sid, official):
    p = _p(force_indicative=["S08"], esg={"ranking_scope": official}, sensitivity={"exclusion_toggles": [_TOGGLE]})
    var = scenario_variant(p, sid)
    keys, hook = EXPECTED_081[sid]
    assert _diff(p.model_dump(mode="python"), var.params.model_dump(mode="python")) == keys
    hooks = {
        "exclude_kinds": bool(var.exclude_kinds),
        "exclude_units": bool(var.exclude_units),
        "fill": bool(var.fill),
        "data": bool(var.data),
        "rubric_rank": var.rubric_rank,
        "v07": var.v07,
        "s08_descriptive": var.s08_descriptive,
        "unverified_floor": bool(var.unverified_floor),
        "provisional_to_1": var.provisional_to_1,
        "declaration_silence": var.declaration_silence,
        "exclusion_off": bool(var.exclusion_off),
    }
    assert [k for k, v in hooks.items() if v] == ([hook] if hook else [])
    if sid in ("C21", "C21b"):
        assert var.unverified_floor == {"C21": "global", "C21b": "own"}[sid]
    if sid == "C24":
        assert var.exclusion_off == (("G39", "a", 2025, "board_esg_oversight_assigned"),)
        assert var.label == "sem a exclusão de teste"


def test_old_scenarios_still_change_only_what_they_declare_new_hooks_off():
    p = _p(force_indicative=["S08"])
    for sid in SCENARIOS:
        var = scenario_variant(p, sid)
        assert not (var.unverified_floor or var.provisional_to_1 or var.declaration_silence or var.exclusion_off), sid


def test_toggle_validation():
    with pytest.raises(ValueError, match="reservado"):
        MethodV03(enabled=True, sensitivity={"exclusion_toggles": [{**_TOGGLE, "scenario_id": "C21"}]})
    with pytest.raises(ValueError, match="repetido"):
        MethodV03(enabled=True, sensitivity={"exclusion_toggles": [_TOGGLE, {**_TOGGLE, "slug": "x"}]})
    with pytest.raises(ValueError, match="desconhecidos"):
        MethodV03(enabled=True, sensitivity={"scenarios": ["C25"], "exclusion_toggles": [_TOGGLE]})
    m = MethodV03(enabled=True, sensitivity={"scenarios": ["C20", "C24"], "exclusion_toggles": [_TOGGLE]})
    assert m.sensitivity.scenarios == ["C20", "C24"]


def _cell(ind, rows, e="a"):
    return rubrics.derive_cell(ind, e, YEAR, rows, has_pass=True, coverage_status=None)


class _V:
    """Imitação mínima de V03Inputs para C21 (status de piso por rubrica × entidade)."""

    def __init__(self, status):
        self.status = status

    def floor_status(self, ind, e):
        return self.status.get((ind, e))


def test_c21_c22_c23_cell_rules_and_only_what_they_declare():
    p = _p()
    lv2 = _cell(
        "G39",
        [
            _o("board_esg_oversight_assigned"),
            _o("esg_reporting_frequency_defined"),
            _o("esg_reporting_executive_named"),
        ],
    )
    lv1 = _cell("G39", [_o("board_esg_oversight_assigned", conf="confirmed")])
    decl = _cell("G39", [_o("declares_no_board_esg_responsibility")])
    listed = _cell("G27", [_o("metrics_listed_no_esg")])  # nível 0 sem declaração de ausência
    assert (lv2.level, lv2.provisional, lv1.level, decl.level, listed.level) == (2, True, 1, 0, 0)
    assert decl.level0_by_declaration and not listed.level0_by_declaration
    v = _V({("G39", "a"): "unverified", ("G39", "b"): "confirmed"})
    assert _scenario_cell(scenario_variant(p, "C21"), v, lv1, "a") is lv1  # C21 global age na unidade, não na célula
    c21 = scenario_variant(p, "C21b")
    assert _scenario_cell(c21, v, lv1, "a").level is None
    assert _scenario_cell(c21, v, lv1, "a").absence_category == "not_verifiable"
    assert _scenario_cell(c21, v, lv1, "b") is lv1  # confirmed: intocada
    c22 = scenario_variant(p, "C22")
    d = _scenario_cell(c22, v, lv2, "b")
    assert d.level == 1 and not d.provisional
    assert _scenario_cell(c22, v, lv1, "b") is lv1  # nível 1: intocado
    c23 = scenario_variant(p, "C23")
    s = _scenario_cell(c23, v, decl, "b")
    assert s.level is None and s.absence_category == "not_disclosed"
    assert _scenario_cell(c23, v, listed, "b") is listed  # nível 0 sem declaração: intocado
    assert _scenario_cell(c23, v, lv2, "b") is lv2
    off = scenario_variant(p, "C07")
    assert all(_scenario_cell(off, v, c, "a") is c for c in (lv2, lv1, decl, listed))


def _toggle_lab(tmp_path, registry, name, scenarios):  # noqa: F811
    lab = Lab8(tmp_path / name, registry)
    _fill(lab)
    lab.passes = [{"indicator_id": "G39", "fiscal_year": 2025, "entities": SIX}]
    lab.rubrics_doc = _rubrics_doc([_GOOD_X])
    lab.config["method_v03"]["sensitivity"] = {"scenarios": scenarios, "exclusion_toggles": [_TOGGLE]}
    return lab


def test_c24_exclusion_toggle_changes_only_that_cell(tmp_path, registry):  # noqa: F811
    res = _toggle_lab(tmp_path, registry, "t", ["C07", "C24"]).run()
    assert _ind(res, "G39", "a")["rubric_level"] is None  # oficial: exclusão aplicada
    s = res.tables["sensitivity_v03"].filter((pl.col("fiscal_year") == YEAR) & (pl.col("measure") == "G"))
    k = ["entity_id"]
    j = (
        s.filter(pl.col("scenario_id") == "C24")
        .select(*k, "score")
        .join(s.filter(pl.col("scenario_id") == "C00").select(*k, "score"), on=k, suffix="_0")
    )
    changed = set(j.filter(pl.col("score").fill_null(-1) != pl.col("score_0").fill_null(-1))["entity_id"])
    assert changed == {"a"}


def test_toggle_with_unknown_exclusion_key_fails_on_load(tmp_path, registry):  # noqa: F811
    lab = _toggle_lab(tmp_path, registry, "bad", ["C24"])
    lab.config["method_v03"]["sensitivity"]["exclusion_toggles"] = [{**_TOGGLE, "entity_id": "b"}]
    with pytest.raises(ScoringConfigError, match="não está em criterion_exclusions"):
        lab.bundle()


def test_jurisdictions_from_rubrics_file_and_conference(tmp_path, registry):  # noqa: F811
    lab = Lab8(tmp_path / "j", registry)
    _fill(lab)
    doc = _rubrics_doc([])
    doc["jurisdictions"] = {e: "BR" for e in SIX}
    doc["rubrics"] = [
        {"indicator_id": "G39", "legal_floor_by_jurisdiction": {"legal_floor_status": {"BR": "unverified"}}}
    ]
    lab.rubrics_doc = doc
    lab.config["method_v03"]["sensitivity"] = {"scenarios": ["C21"]}
    b = lab.bundle()
    assert b.v03.floor_status("G39", "a") == "unverified" and b.v03.jurisdictions["f"] == "BR"
    lab.config["method_v03"]["jurisdictions"] = {"a": "US"}
    with pytest.raises(ScoringConfigError, match="diverge"):
        lab.bundle()
    lab.config["method_v03"].pop("jurisdictions")
    doc["jurisdictions"] = {e: "BR" for e in SIX[:-1]}
    with pytest.raises(ScoringConfigError, match="sem jurisdição"):
        lab.bundle()


# ============================================================================ apresentação
def test_ranking_text_has_level_confidence_and_both_coverages_next_to_every_note(scoped):
    _, res = scoped
    md = report.markdown(res)
    block = md.split("## Nota ESG, ranking e médias")[1].split("## RESUMO")[0]
    table = [
        ln
        for ln in block.splitlines()
        if ln.startswith("| ") and not ln.startswith("| Posição") and not ln.startswith("| Empresa")
    ]
    assert table
    esg = _esg(res)
    for ln in table:
        cells = [c.strip() for c in ln.strip("|").split("|")]
        if cells[1] not in esg:
            continue
        for c in [cells[2], *cells[4:7]]:
            if c == "sem nota":
                continue
            assert "confiança" in c and "cob. temas avaliados" in c and "cob. estrutural" in c, c
            assert any(x in c for x in ("plena", "indicativa")), c
    assert "ESG parcial — fora do ranking principal" in block
    assert "ESG — base principal (só três pilares = ranking principal)" in block
    assert "ESG — todas as empresas com nota" in block
    assert "Oficial × C17 lado a lado" in block


def test_ranking_text_technical_tie_and_low_score_note(tmp_path, registry):  # noqa: F811
    res = _run(Lab8(tmp_path / "tie", registry))
    md = report.markdown(res)
    rk = _rank(res)
    if any(r["technical_tie_with"] for r in rk.values()):
        assert "**Empate técnico**" in md
    pil = res.tables["pillar_scores"].filter(
        (pl.col("group_id") == "core")
        & (pl.col("fiscal_year") == YEAR)
        & (pl.col("level") != v03.NONE)
        & (pl.col("score") <= 1e-9)
    )
    for r in pil.iter_rows(named=True):
        if (r["share_rubric"] or 0) < 1:
            assert (
                f"{r['entity_id']}, pilar {r['pillar']} = 0.0: posição relativa: último entre os pares nos "
                "indicadores avaliados; não é nível absoluto"
            ) in md


def test_low_score_note_unit():
    gi = pl.DataFrame(
        {
            "entity_id": ["x"],
            "pillar": ["E"],
            "score_source": ["proxy"],
            "proxy_id": ["PX-E16-PERCLUB"],
            "indicator_id": ["E16"],
            "proxy_weight_factor": [0.5],
        }
    )
    b = types.SimpleNamespace(proxies=None)
    x = {
        "E_score": 0.0,
        "E_level": "indicativa",
        "S_score": 8.3,
        "S_level": "indicativa",
        "G_score": 50.0,
        "G_level": "plena",
    }
    lines = report._low_notes("x", YEAR, x, {}, gi, b)
    assert len(lines) == 2
    assert report.LOW_ZERO_TXT in lines[0] and "PX-E16-PERCLUB" in lines[0]
    assert report.LOW_SOME_TXT in lines[1]


def test_summary_v03_does_not_contradict_method_block(scoped):
    _, res = scoped
    md = report.markdown(res)
    assert "## RESUMO — Ciclo 2" not in md
    assert "nota INDICATIVA (só 0/50/100)" in md


def test_s08_forced_indicative_flag_replaces_obsolete_descriptive_flag(tmp_path, registry):  # noqa: F811
    lab = Lab8(tmp_path / "s08", registry)
    orig = lab.simple

    def simple(ind, values, **kw):  # a flag herdada da tabela harmonizada chega nas observações do S08
        if ind == "S08":
            kw["flags"] = (
                "S08 é comparação descritiva (force_descriptive, V-2): definição e n exibidos ao lado " "do valor",
            )
        return orig(ind, values, **kw)

    lab.simple = simple
    _fill(lab)
    res = lab.run()
    f = _ind(res, "S08", "a")["flags"]
    assert FORCED_INDICATIVE_FLAG in f and "(force_descriptive" not in f and "INDICATIVO FORÇADO" in f


def test_rubric_weight_share_capped_is_after_cap():
    def u(i, theme, kind):
        spec = v03.UnitSpec(i, i, "G", theme, kind, "higher_is_better")
        return v03.UnitEval(v03.UnitIn(spec, 6, "scored", {}), v03.PUB_FULL)

    evals = [
        u("G01", "Conselho", "quant_rank"),
        u("G13", "Ética", "rubric_level"),
        u("G27", "Remuneração", "rubric_level"),
        u("G39", "Supervisão", "rubric_level"),
    ]
    meta = v03.group_weights(evals, {"G": []}, _p())["G"]
    assert meta["rho"] == pytest.approx(0.75) and meta["cap_applied"]
    assert meta["rho_capped"] == pytest.approx(0.50)
    no_cap = v03.group_weights(evals, {"G": []}, _p(weighting={"rubric_weight_cap": None}))["G"]
    assert no_cap["rho_capped"] == pytest.approx(no_cap["rho"])


def test_engine_pillar_scores_have_capped_rubric_share(scoped):
    _, res = scoped
    pil = res.tables["pillar_scores"].filter(pl.col("group_id") == "core")
    assert {"rubric_weight_share", "rubric_weight_share_capped"} <= set(pil.columns)


def test_dashboard_method_block_additive_keys(tmp_path, registry):  # noqa: F811
    lab = Lab8(tmp_path / "dash", registry)
    res = _run(lab, esg={"ranking_scope": "all_pillars"})
    _, dash = matrix.build(res, lab.paths, lab.registry)
    m = dash["method_v03"]
    for k in ("label", "pillars", "esg", "esg_ranking", "pillar_rankings", "group_stats", "sensitivity"):
        assert k in m, k  # chaves antigas mantidas
    assert m["ranking_scope"] == "all_pillars"
    assert m["group_stats_bases"]["ESG"]["main"] == "all_pillars"
    assert {r["entity_id"] for r in m["esg_partial"] if r["fiscal_year"] == YEAR} == {
        e for e, r in _rank(res).items() if r["position"] is None
    }
    assert all(r["level"] in ("full", "indicative") for r in m["esg_partial"])
    assert {"in_main_ranking"} <= set(m["esg_ranking"][0])
    sb = m["side_by_side"]
    assert sb["scenario_id"] == "C17" and sb["rows"]
    assert {
        "official_score",
        "official_level",
        "official_position",
        "scenario_score",
        "scenario_level",
        "scenario_position",
    } <= set(sb["rows"][0])
    assert {"rubric_weight_share", "rubric_weight_share_capped"} <= set(m["pillars"][0])


# ============================================================================ regras de nível v0.4 (R-1 a R-3)
def _lv4(ind, rows, version):
    return rubrics.derive_cell(ind, "a", YEAR, rows, has_pass=True, coverage_status=None, rubric_version=version)


@pytest.mark.parametrize(
    "version,expected",
    [(None, True), ("0.2.0", True), ("0.3.0", True), ("0.4.0", False), ("0.10.1", False), ("1.0.0", False)],
)
def test_rules_version_switch(version, expected):
    assert rubrics.rules_v04(version) is (not expected)


def test_r1_s23_customers_opening_no_longer_counts_with_v04():
    rows = [_o("whistleblowing_open_external#customers"), _o("whistleblowing_channel_described")]
    assert _lv4("S23", rows, "0.3.0").level == 1  # v0.3: atributo (b) conta
    c = _lv4("S23", rows, "0.4.0")
    assert c.level == 0 and c.rule_fired == "S23.level_0"  # v0.4: canal descrito sem (a) -> 0
    both = [
        _o("whistleblowing_third_party_operated"),
        _o("whistleblowing_open_external#customers"),
        _o("whistleblowing_outcome_statistics"),
    ]
    assert _lv4("S23", both, "0.3.0").level == 3
    assert _lv4("S23", both, "0.4.0").level == 1  # níveis 2 e 3 sem caminho
    assert _lv4("S23", [_o("whistleblowing_open_external#customers")], "0.4.0").level is None


def test_r1_g13_described_no_longer_sustains_level_1_with_v04():
    rows = [_o("ethics_training_described")]
    assert _lv4("G13", rows, "0.3.0").level == 1
    c = _lv4("G13", rows, "0.4.0")
    assert c.level is None and c.absence_category == "not_verifiable"
    assert _lv4("G13", [_o("ethics_training_coverage_quantified", b=None, num=0)], "0.4.0").level is None
    assert (
        _lv4("G13", [_o("ethics_training_coverage_quantified", b=None, num=40, perimeter="country:BR")], "0.4.0").level
        == 1
    )


def test_r2_g13_level_2_requires_group_perimeter_or_majority_workforce_share():
    part = _o("ethics_training_coverage_quantified", b=None, num=65, perimeter="country:BR")
    assert _lv4("G13", [part], "0.3.0").level == 2  # v0.3: qualquer perímetro declarado
    assert _lv4("G13", [part], "0.4.0").level == 1  # v0.4: parcial sem parcela -> no máximo 1
    low = _o("ethics_training_perimeter_workforce_share", b=None, num=40)
    high = _o("ethics_training_perimeter_workforce_share", b=None, num=60)
    assert _lv4("G13", [part, low], "0.4.0").level == 1
    c = _lv4("G13", [part, high], "0.4.0")
    assert c.level == 2 and set(c.support_version_ids) == {part["version_id"], high["version_id"]}
    grp = _o("ethics_training_coverage_quantified", b=None, num=70, perimeter="group")
    assert _lv4("G13", [grp], "0.4.0").level == 2
    assert _lv4("G13", [high], "0.4.0").level is None  # parcela sem cobertura não sustenta nada


def test_r3_g13_level_3_without_periodicity_with_v04():
    top = _o("ethics_training_coverage_quantified", b=None, num=95, perimeter="group")
    assert _lv4("G13", [top], "0.3.0").level == 2  # v0.3 exige periodicidade
    assert _lv4("G13", [top, _o("ethics_training_periodicity_declared")], "0.3.0").level == 3
    assert _lv4("G13", [top], "0.4.0").level == 3
    part = _o("ethics_training_coverage_quantified", b=None, num=95, perimeter="country:BR")
    high = _o("ethics_training_perimeter_workforce_share", b=None, num=80)
    assert _lv4("G13", [part, high], "0.4.0").level == 2  # nível 3 só com perímetro do grupo


def test_other_rubrics_unchanged_by_v04_switch():
    cases = [
        (
            "G39",
            [
                _o("board_esg_oversight_assigned"),
                _o("esg_reporting_frequency_defined"),
                _o("esg_reporting_executive_named"),
            ],
        ),
        ("G27", [_o("metrics_listed_no_esg")]),
        ("G39", [_o("declares_no_board_esg_responsibility")]),
    ]
    for ind, rows in cases:
        a, b = _lv4(ind, rows, "0.3.0"), _lv4(ind, rows, "0.4.0")
        assert (a.level, a.rule_fired, a.provisional) == (b.level, b.rule_fired, b.provisional), ind


def test_c21_global_drops_rubric_for_all_and_c21b_only_own_cells(tmp_path, registry):  # noqa: F811
    from seib.scoring.engine_v03 import global_unverified_rubrics, unit_specs

    lab = Lab8(tmp_path / "c21", registry)
    _fill(lab)
    lab.passes = [{"indicator_id": "G39", "fiscal_year": 2025, "entities": SIX}]
    doc = _rubrics_doc([])
    doc["jurisdictions"] = {"a": "BR", "b": "NL", "c": "US", "d": "UK", "e": "NO", "f": "AU"}
    doc["rubrics"] = [
        {
            "indicator_id": "G39",
            "legal_floor_by_jurisdiction": {
                "legal_floor_status": {
                    "BR": "unverified",
                    "NL": "confirmed",
                    "US": "confirmed",
                    "UK": "confirmed",
                    "NO": "confirmed",
                    "AU": "confirmed",
                }
            },
        }
    ]
    lab.rubrics_doc = doc
    lab.config["method_v03"]["sensitivity"] = {"scenarios": ["C21", "C21b"]}
    b = lab.bundle()
    assert global_unverified_rubrics(b) == {"G39"}
    p = b.config.method_v03
    ids = {s.indicator_id for s in unit_specs(b, scenario_variant(p, "C21"))}
    assert "G39" not in ids and {"G01", "G05", "E02"} <= ids  # só a rubrica sai, para todas
    assert "G39" in {s.indicator_id for s in unit_specs(b, scenario_variant(p, "C21b"))}
    res = lab.run()
    s = res.tables["sensitivity_v03"].filter((pl.col("fiscal_year") == YEAR) & (pl.col("measure") == "G"))

    def g(sid):
        return {r["entity_id"]: r["score"] for r in s.filter(pl.col("scenario_id") == sid).iter_rows(named=True)}

    off, c21b = g("C00"), g("C21b")
    # C21b: só a célula de "a" (BR) sai; G39 de b, c, d continua (a nota de G de b/c/d pode mudar só se a
    # unidade mudar de estado; aqui 3 níveis seguem -> mesma nota para eles)
    assert {e for e in off if off[e] != c21b[e]} == {"a"}
