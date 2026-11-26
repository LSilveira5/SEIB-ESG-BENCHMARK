"""Motor de scoring v0.4: correções da auditoria da v0.3 (V-1, V-2, V-5, V-6, V-7, V-8, V-9, V-12,
V-13, V-14). Dados SINTÉTICOS em tmp_path (laboratório da v0.3), mais um teste de regressão com o
caso real G03/smartfit/2024 (pulado quando Silver local ou a tabela v0.3 não estão disponíveis)."""

from __future__ import annotations

import json
from dataclasses import replace
from datetime import date

import polars as pl
import pytest

from seib.scoring import engine, matrix, report
from seib.scoring.inputs import DroppedUseRowsError, is_company_estimate, units_compatible
from seib.scoring.risk import _alert, _legacy_alert

from .conftest import ROOT
from .test_scoring import _ind, _pil, registry  # noqa: F401  (fixture)
from .test_scoring_v03 import SIX, Lab3

V04 = {
    "force_descriptive": ["S08"],
    "scenarios_emit_pillars": False,
    "scenarios_emit_rankings": False,
    "dropped_use_row_is_error": True,
    "ddq_aggregate_comparison": False,
    "ddq_for_b3": False,
    "pending_user_approval": ["S16->S17 como preferido do grupo safety_frequency"],
}


@pytest.fixture
def lab4(tmp_path, registry) -> Lab3:  # noqa: F811
    lab = Lab3(tmp_path, registry)
    lab.config["version"] = "0.4.0"
    lab.config["publication_v04"] = json.loads(json.dumps(V04))
    return lab


def _board(lab, e, women, men, *, year=2025, unit_w="conselheiras", unit_m="conselheiros"):
    w = lab.add(e, "G03", women, unit=unit_w, ptype="instant", basis="women_count", year=year)
    m = lab.add(e, "G03", men, unit=unit_m, ptype="instant", basis="men_count", year=year)
    lab.use("G03", e, w, dens=[w, m], derivation="percent_of_count", unit="% de assentos", year=year)


# ============================================================================ V-1
def test_v1_count_units_are_one_family():
    assert units_compatible({"conselheiras", "conselheiros"})
    assert units_compatible({"Members", "membros", "people", "Conselheiras"})
    assert not units_compatible({"conselheiras", "MWh"})
    assert not units_compatible({"MWh", "kWh"})


def test_v1_board_with_gendered_unit_labels_enters_ranking(lab4):
    for e, (w, m) in zip(SIX, [(1, 7), (3, 6), (4, 4), (1, 6), (3, 4), (1, 3)]):
        _board(
            lab4,
            e,
            w,
            m,
            unit_w="conselheiras" if e == "a" else "members",
            unit_m="conselheiros" if e == "a" else "people",
        )
    res = lab4.run()
    a = _ind(res, "G03", "a", group="core")
    assert a["status"] == "scored" and a["n_peers"] == 6 and a["value_num"] == pytest.approx(12.5)
    assert "família" in a["flags"]
    assert res.tables["dropped_rows"].height == 0


def test_v1_dropped_use_row_fails_with_full_list_before_writing(lab4, tmp_path):
    lab4.simple("E02", dict(zip("abcd", [10, 20, 30, 40])), unit="MWh/club")
    v = lab4.add("e", "E02", 5, unit="MWh/club", perimeter="unstated")  # perímetro excluído
    lab4.use("E02", "e", v, unit="MWh/club")
    v = lab4.add("f", "E02", 6, unit="MWh/club", nature="estimated")  # natureza inelegível
    lab4.use("E02", "f", v, unit="MWh/club")
    with pytest.raises(DroppedUseRowsError) as exc:
        lab4.run()
    probs = exc.value.problems
    assert len(probs) == 2 and any("E02/e/2025" in p and "perimetro_excluido" in p for p in probs)
    assert any("E02/f/2025" in p and "natureza_inelegivel" in p for p in probs)
    assert not (tmp_path / "exp").exists()
    lab4.config["publication_v04"]["dropped_use_row_is_error"] = False
    res = lab4.run()
    assert res.tables["dropped_rows"].filter(pl.col("severity") == "error").height == 2


def test_v1_scoring_stage_drop_is_also_an_error(lab4):
    lab4.simple("S08", dict(zip("abcd", [10, 20, 30, 40])), unit="% da alta gestão")
    v = lab4.add("p", "S08", 25, unit="% da liderança")  # posicionada, outra unidade
    lab4.use("S08", "p", v, unit="% da liderança")
    with pytest.raises(DroppedUseRowsError, match="1 linha"):
        lab4.run()


def test_v1_risk_catalog_unstated_accepted_and_other_drops_are_warnings(lab4):
    lab4.simple("E02", dict(zip("abcd", [10, 20, 30, 40])), unit="MWh/club")
    v = lab4.add("a", "S15", 2, unit="count", perimeter="unstated")
    lab4.use("S15", "a", v, unit="count")
    v1 = lab4.add("b", "S15", 1, unit="count", perimeter="group")
    v2 = lab4.add("b", "S15", 1, unit="count", perimeter="country:BR", basis="x")
    lab4.use("S15", "b", [v1, v2], unit="count")  # perímetros divergentes
    res = lab4.run()
    s15a = next(r for r in res.resolved if r.key == ("S15", "a", 2025))
    assert s15a.usable and any("unstated" in f for f in s15a.flags)
    dr = res.tables["dropped_rows"]
    assert dr.height == 1 and dr["severity"][0] == "warning_risk_catalog" and dr["entity_id"][0] == "b"
    assert any("[V-1]" in w for w in res.warnings)
    assert "catálogo de risco" in report.markdown(res)


def test_v1_regression_real_g03_smartfit_2024():
    """Caso real da auditoria: com 6 pares, Basic-Fit 60, The Gym Group 20, SATS 80, Viva 40."""
    from seib.pipeline.paths import Paths
    from seib.pipeline.storage import SilverStore
    from seib.pipeline.values import all_versions
    from seib.registry.loader import load_registry
    from seib.scoring.config import HarmonizedTable, load_bundle
    from seib.scoring.inputs import resolve

    paths = Paths.default()
    table = ROOT / "config/scoring/harmonized_inputs_v0.3.yaml"
    if not table.is_file() or not (paths.silver / "observation_version").exists():
        pytest.skip("Silver local ou tabela v0.3 indisponível")
    reg = load_registry(None)
    b = load_bundle(ROOT / "config/scoring/pilot_v0.4.yaml", ROOT, table)
    six = ["smartfit", "basic-fit", "planet-fitness", "the-gym-group", "sats", "viva-leisure"]
    rows = [r for r in b.harmonized.rows if r.indicator_id == "G03" and r.fiscal_year == 2024 and r.entity_id in six]
    sub = replace(b, harmonized=HarmonizedTable(version="test-g03-2024", rows=rows))
    allv = all_versions(SilverStore(paths.silver), reg)
    cur = set(allv.filter(pl.col("is_current"))["version_id"].to_list())
    if any(v not in cur for r in rows for v in (*r.numerator_version_ids, *r.denominator_version_ids)):
        pytest.skip("tabela v0.3 superada por nova ingestão (version_id não vigente)")
    res, _ = resolve(sub, allv, reg)
    sf = next(r for r in res if r.entity_id == "smartfit")
    assert sf.usable and sf.value == pytest.approx(12.5)
    gm = next(g for g in engine.group_members(sub, reg) if g.group_id == "fitness_core")
    out, st = engine.score_indicator_year("G03", "G", "t", "G03", 2024, gm, six, {r.key: r for r in res}, sub)
    by = {r["entity_id"]: r for r in out}
    assert st == "scored" and by["smartfit"]["n_peers"] == 6
    assert {e: by[e]["score"] for e in ("basic-fit", "the-gym-group", "sats", "viva-leisure")} == {
        "basic-fit": 60.0,
        "the-gym-group": 20.0,
        "sats": 80.0,
        "viva-leisure": 40.0,
    }


# ============================================================================ V-2
def test_v2_forced_descriptive_even_with_six_peers(lab4, tmp_path):
    for e, (w, t) in zip(SIX, [(5, 26), (15, 39), (6, 10), (5, 13), (6, 10), (1, 5)]):
        n = lab4.add(e, "S08", w, unit="pessoas", ptype="instant", basis="women_top")
        d = lab4.add(e, "S08", t - w, unit="pessoas", ptype="instant", basis="men_top")
        lab4.use("S08", e, n, dens=[n, d], derivation="percent_of_count", unit="%")
    lab4.simple("E02", dict(zip("abcd", [10, 20, 30, 40])), unit="MWh/club")
    res = lab4.run()
    a = _ind(res, "S08", "a", group="core")
    assert a["publication_state"] == "descriptive" and a["n_peers"] == 6
    assert a["score"] is None and a["position"] is None and a["peer_median"] is not None
    assert a["indicator_status"] == engine.FORCED_DESCRIPTIVE_STATUS
    assert "definições não homogêneas" in a["descriptive_note"] and "n (denominador) = 26" in a["descriptive_note"]
    assert "S08" not in (_pil(res, "a", "S", group="core")["scored_units"] or "")
    md = report.markdown(res)
    assert "S08 (comparação descritiva — definições não homogêneas" in md
    tables, dash = matrix.build(res, lab4.paths, lab4.registry)
    cell = (
        tables["indicator_matrix_long"]
        .filter((pl.col("indicator_id") == "S08") & (pl.col("entity_id") == "a") & (pl.col("fiscal_year") == 2025))
        .row(0, named=True)
    )
    assert cell["publication_state"] == "descriptive" and cell["score"] is None
    assert dash["rules"]["force_descriptive"] == ["S08"]
    s = next(x for x in dash["indicator_scores"] if x["indicator_id"] == "S08" and x["entity_id"] == "a")
    assert s["publication_state"] == "descriptive" and s["descriptive_note"]


# ============================================================================ V-5
def test_v5_scenario_has_no_pillars_nor_rankings(lab4, tmp_path):
    lab4.simple("E16", dict(zip("abc", [3.0, 2.0, 1.0])), unit="tCO2e/member")
    lab4.simple("E02", dict(zip("abcd", [10, 20, 30, 40])), unit="MWh/club")
    lab4.config["scenarios"] = {
        "exploratory_min3": {
            "label": "EXPLORATÓRIO — mínimo de 3 pares",
            "overrides": {"normalization": {"min_peers": 3}},
        }
    }
    res = lab4.run()
    st = res.scenarios["exploratory_min3"][1]
    assert set(st) == {"indicator_scores", "groups"}
    assert set(st["indicator_scores"]["publication_state"].unique()) == {"exploratory_inconclusive"}
    assert "Sem pilares e sem rankings no cenário" in report.markdown(res)
    report.write(res, lab4.paths.gold, tmp_path / "exp")
    assert not (tmp_path / "exp" / "scenarios" / "exploratory_min3" / "rankings.csv").exists()


# ============================================================================ V-6
def test_v6_ddq_components_only_and_no_ddq_for_b3(lab4):
    for e in SIX:
        lab4.add(e, "E02", 1, unit="MWh/club")
        vid = lab4.add(e, "G22", vtype="categorical", vtext="limited")
        lab4.use("G22", e, vid, mapped_category="limited")
    res = lab4.run()
    d = res.tables["ddq"]
    assert d["ddq_score"].null_count() == d.height
    assert set(d["ddq_state"]) == {"components_only_not_compared"} and d["A_assurance"].drop_nulls().len() == 6
    assert set(d["group_id"]) == {"core"}  # sem DDQ na B3
    os_ = res.tables["outputs_status"].filter(pl.col("output") == "Disclosure & Data Quality")
    assert any("V-6" in s for s in os_["state"])


def test_v6_timeliness_uses_document_date():
    from seib.scoring.config import load_bundle
    from seib.scoring.ddq import timeliness

    b = load_bundle(ROOT / "config/scoring/pilot_v0.4.yaml", ROOT, ROOT / "config/scoring/harmonized_inputs_v0.2.yaml")
    rows = [{"indicator_id": "G21", "published_at": None, "document_id": "rs2025"}]
    t, days, flags = timeliness(None, 2025, b.config, [], rows, {"rs2025": date(2026, 5, 28)})
    assert days == 148 and t is not None and 0 < t < 100 and "documento" in flags[0]
    t, days, _ = timeliness(None, 2025, b.config, [], rows, {})
    assert t is None and days is None


# ============================================================================ V-7
def test_v7_g19_only_modified_opinion_and_g20_only_material():
    assert not _alert(
        "not_unmodified",
        None,
        "Sem deficiencias significativas de controles internos apontadas pelo " "auditor (FY2025)",
    )
    assert not _alert("not_unmodified", None, "não foram identificadas deficiências significativas")
    assert not _alert("not_unmodified", None, "effective")
    assert _legacy_alert("not_unmodified", None, "effective")  # alertava na v0.3
    assert _alert("not_unmodified", None, "opinião com ressalva")
    assert _alert("not_unmodified", None, "abstenção de opinião")
    assert _alert(
        "not_unmodified",
        None,
        "opinião sem modificação, com parágrafo de incerteza relevante sobre " "continuidade operacional",
    )
    assert not _alert("not_unmodified", None, "sem ênfase ou incerteza de continuidade localizadas")
    assert not _alert("any_disclosed", None, "Prior year amounts restated for an immaterial misstatement")
    assert _legacy_alert("any_disclosed", None, "Prior year amounts restated for an immaterial misstatement")
    assert _alert(
        "any_disclosed", None, "Correction of previously issued financial statements - errors material " "in aggregate"
    )
    assert not _alert("any_disclosed", 1.0, None)  # sem declaração de materialidade


def test_v7_report_lists_cases_that_stopped_alerting(lab4):
    lab4.simple("E02", dict(zip("abcd", [10, 20, 30, 40])), unit="MWh/club")
    v = lab4.add("a", "G19", vtype="categorical", vtext="não foram identificadas deficiências significativas")
    lab4.use("G19", "a", v)
    res = lab4.run()
    r = (
        res.tables["risk_panel"]
        .filter((pl.col("entity_id") == "a") & (pl.col("indicator_id") == "G19") & (pl.col("group_id") == "core"))
        .row(0, named=True)
    )
    assert not r["critical_alert"] and r["legacy_alert_v03"] and "deixou de alertar" in r["note"]
    assert "Casos que deixaram de alertar: 1" in report.markdown(res)


# ============================================================================ V-8 e V-9 (B3)
def _b3(lab4, tmp_path, sizes):
    from seib.scoring.b3_rules import load_rules

    from .test_scoring_v03 import _b3_lab

    b3 = _b3_lab(lab4)
    for e in ["a", *b3]:
        d = date(2026, 5, 15)
        fl = [f"FRE ano-ref 2025 versão 7 recebida em {d}"]
        g01_total, g03_total = sizes.get(e, (6, 6))
        for g, n in (("Feminino", 2), ("Masculino", g03_total - 2)):
            lab4.add(
                e,
                "G03",
                n,
                unit="membros",
                ptype="instant",
                pend=d,
                source="cvm-fre",
                flags=fl,
                perimeter=f"partial:Conselho de Administração - Efetivos|genero={g}",
            )
        for c, n in (
            ("22 - Conselho de Administração (Efetivo)", g01_total - 2),
            ("27 - Conselho de Adm. Independente (Efetivo)", 2),
        ):
            lab4.add(
                e,
                "G01",
                n,
                unit="membros",
                ptype="instant",
                pend=d,
                source="cvm-fre",
                flags=fl,
                perimeter=f"partial:Conselho de Administração|cargo={c}",
            )
    lab4.commit()
    rules, rid = load_rules(ROOT / "config/scoring/b3_fre_rules_v0.2.yaml")
    return engine.run(
        lab4.paths, lab4.registry, lab4.bundle(), controversies_path=tmp_path / "x.jsonl", b3_rules=(rules, rid)
    )


def test_v8_v9_b3_year_basis_and_board_size_divergence(lab4, tmp_path):
    res = _b3(lab4, tmp_path, {"a": (9, 8), "r1": (6, 3)})
    g = "b3_adjusted"
    for name in ("pillar_scores", "rankings", "esg_performance"):
        t = res.tables[name].filter(pl.col("group_id") == g)
        assert {"year_basis", "period_label"} <= set(t.columns), name
        assert set(t["year_basis"]) == {"fre_reference_year"}, name
        assert t["period_label"][0].startswith("FRE ano-ref 2025")
    a01 = _ind(res, "G01", "a", group=g)
    a03 = _ind(res, "G03", "a", group=g)
    for x in (a01, a03):
        assert "tamanho_do_conselho_divergente_entre_secoes: seção 7.3 (G01) = 9; seção 7.1D (G03) = 8" in x["flags"]
        assert x["status"] == "scored"  # marcado, não excluído
    p = (
        res.tables["pillar_scores"]
        .filter((pl.col("group_id") == g) & (pl.col("entity_id") == "a") & (pl.col("pillar") == "G_partial"))
        .row(0, named=True)
    )
    assert "tamanho_do_conselho_divergente" in p["flags"]
    assert "tamanho_do_conselho_divergente" not in (_ind(res, "G01", "r0", group=g)["flags"] or "")
    assert len(res.board_divergences[g]) == 2
    assert "`tamanho_do_conselho_divergente_entre_secoes`" in report.markdown(res)
    d = res.tables["ddq"]
    assert "group_id" not in d.columns or g not in d["group_id"].to_list()  # V-6: sem DDQ na B3


# ============================================================================ V-12
def test_v12_pending_approval_in_every_output(lab4, tmp_path):
    lab4.simple("E02", dict(zip("abcd", [10, 20, 30, 40])), unit="MWh/club")
    res = lab4.run()
    for name, df in res.tables.items():
        assert "pending_user_approval" in df.columns, name
        if df.height:
            assert df["pending_user_approval"][0].startswith("PENDENTE DE APROVAÇÃO DO USUÁRIO"), name
    assert "S16->S17" in report.markdown(res).split("## RESUMO")[0]
    report.write(res, lab4.paths.gold, tmp_path / "exp")
    m = matrix.write(res, lab4.paths, lab4.registry, tmp_path / "exp")
    man = json.loads((tmp_path / "exp" / "manifest.json").read_text(encoding="utf-8"))
    assert "S16->S17" in man["pending_user_approval"]
    dash = json.loads((tmp_path / "exp" / "dashboard_data.json").read_text(encoding="utf-8"))
    assert "S16->S17" in dash["pending_user_approval"] and dash["v04"]["pending_user_approval"]
    long = pl.read_parquet(f"{m['gold_dir']}/indicator_matrix_long.parquet")
    assert long["pending_user_approval"].null_count() == 0


# ============================================================================ V-13 / V-14
def test_v13_texts_and_closed_years_only_in_groups(lab4):
    lab4.simple("E02", dict(zip("abcd", [10, 20, 30, 40])), unit="MWh/club")
    lab4.simple("E02", dict(zip("abcd", [11, 21, 31, 41])), unit="MWh/club", year=2026)
    res = lab4.run()
    yrs = res.tables["groups"].filter(pl.col("group_id") == "core")["fiscal_years"][0]
    assert "2026" not in yrs and "2025" in yrs
    md = report.markdown(res)
    assert "derivações em Gold" in md and "derivações gravadas em Silver" not in md


def test_v14_positioned_rank_column_and_no_median_distance_for_excluded(lab4):
    lab4.simple("E16", dict(zip("abc", [3.0, 2.0, 1.0])), unit="tCO2e/member")  # descritivo
    lab4.simple("E02", dict(zip("abcd", [10, 20, 30, 40])), unit="MWh/club")
    v = lab4.add("p", "E02", 25, unit="MWh/club")
    lab4.use("E02", "p", v, unit="MWh/club")
    lab4.config["publication_v04"]["dropped_use_row_is_error"] = False
    v = lab4.add("p", "E16", 2.5, unit="kgCO2e/member")  # unidade diferente: excluído
    lab4.use("E16", "p", v, unit="kgCO2e/member")
    res = lab4.run()
    p = _ind(res, "E02", "p", group="core")
    assert p["position"] is None and p["positioned_rank_equivalent"] == 3 and p["score"] is not None
    assert _ind(res, "E02", "c", group="core")["position"] == 3  # universo principal intacto
    pe = _ind(res, "E16", "p", group="core")
    assert pe["status"] == "excluded" and pe["distance_to_median"] is None and pe["peer_median"] is None


def test_v14_company_estimate_criterion_is_explicit_and_conservative(lab4):
    yes = [
        {"basis": "na", "comparability_flags": json.dumps(["valor estimado pela propria empresa (nao medido)"])},
        {"basis": "estimated_by_company", "comparability_flags": "[]"},
        {"basis": "na", "comparability_flags": json.dumps(["Estimativa da empresa"])},
    ]
    no = [
        {"basis": "na", "comparability_flags": json.dumps(["remainder estimated by median per m2"])},
        {"basis": "na", "comparability_flags": json.dumps(["France 2025 partially estimated"])},
        {"basis": "na", "comparability_flags": json.dumps(["estimativa contábil de depreciação"])},
    ]
    assert all(is_company_estimate(r) for r in yes) and not any(is_company_estimate(r) for r in no)
    lab4.simple("E02", dict(zip("abcd", [10, 20, 30, 40])), unit="MWh/club")
    lab4.add(
        "a", "S01", 120, unit="clubs", flags=["valor estimado pela propria empresa (nao medido)"], nature="ai_extracted"
    )
    res = lab4.run()
    assert len(res.company_estimates) == 1
    tables, dash = matrix.build(res, lab4.paths, lab4.registry)
    c = (
        tables["indicator_matrix_long"]
        .filter((pl.col("indicator_id") == "S01") & (pl.col("entity_id") == "a") & (pl.col("fiscal_year") == 2025))
        .row(0, named=True)
    )
    assert c["nature"] == "estimated" and c["absence_category"] == "estimated"
    assert dash["v04"]["company_estimate_cells"] == 1


# ============================================================================ dashboard (JSON 1.1.0)
def test_dashboard_template_handles_v04_fields_and_module_entry_point(tmp_path):
    import subprocess
    import sys

    from seib.dashboard import build as dashboard

    from .test_dashboard import _minimal_data

    data = _minimal_data()
    data["schema_version"] = "1.1.0"
    data["rules"].update(force_descriptive=["S08"], ddq_aggregate_comparison=False)
    data["pending_user_approval"] = "PENDENTE DE APROVAÇÃO DO USUÁRIO: S16->S17"
    data["v04"] = {"force_descriptive": ["S08"], "company_estimate_cells": 0, "board_size_divergences": []}
    data["b3"].update(
        pillars=[],
        board_size_divergences=[
            {"entity_id": "smartfit", "fiscal_year": 2025, "flag": "tamanho_do_conselho_divergente_entre_secoes: 9 x 8"}
        ],
    )
    src = tmp_path / "d.json"
    src.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    rc = subprocess.run(
        [
            sys.executable,
            "-m",
            "seib.dashboard.build",
            "--data",
            str(src),
            "--out",
            str(tmp_path / "out"),
            "--no-extras",
        ],
        capture_output=True,
        text=True,
        cwd=ROOT,
    )
    assert rc.returncode == 0, rc.stderr
    js = (tmp_path / "out" / "dashboard_data.js").read_text(encoding="utf-8")
    assert "board_size_divergences" in js and "S16->S17" in js
    app = (dashboard.TEMPLATE_DIR / "app.js").read_text(encoding="utf-8")
    for needle in (
        "definições não homogêneas",
        "sem nota agregada",
        "tamanho do conselho divergente",
        "pending_user_approval",
    ):
        assert needle in app, needle


def test_pillar_sensitivity_flags_units_that_close_the_pillar():
    """Decisão do usuário (2026-11-17): a nota de pilar no limite de cobertura é mantida, com
    ressalva visível. O diagnóstico não altera a nota."""
    from types import SimpleNamespace

    from seib.scoring.aggregate import Unit, aggregate_pillar

    cfg = SimpleNamespace(pillars=SimpleNamespace(min_weighted_coverage=0.5, min_scored_units=2))
    units = [Unit(i, i, "G", "Conselho") for i in ("G01", "G03", "G05", "G07", "G09")]
    at_limit = aggregate_pillar("G", units, {"G01": 0.0, "G03": 0.0, "G09": 0.0}, {"G07"}, cfg)
    assert at_limit.state == "scored" and at_limit.score == 0.0
    assert at_limit.pivotal_units == ["G01", "G03", "G09"]
    slack = aggregate_pillar("G", units, {"G01": 10.0, "G03": 20.0, "G05": 30.0, "G09": 40.0}, set(), cfg)
    assert slack.state == "scored" and slack.pivotal_units == []
    short = aggregate_pillar("G", units, {"G01": 10.0, "G03": 20.0}, set(), cfg)
    assert short.state == "insufficient" and short.pivotal_units == []
