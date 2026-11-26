"""Derivações ESG explícitas (seib.pipeline.derive). Dados SINTÉTICOS em tmp_path, salvo o
teste que só carrega o arquivo de regras real e o roda contra um diretório de dados vazio."""

from __future__ import annotations

import ast
import copy

import polars as pl
import pytest
from pydantic import ValidationError

from seib.pipeline import derive as d
from seib.pipeline.validation import check_silver_integrity
from seib.pipeline.values import all_versions
from seib.pipeline.verification import record_verification

from .conftest import ROOT
from .test_pipeline import Lab, registry  # noqa: F401  (fixture de módulo reutilizada)

DERIV_FILE = ROOT / "config" / "derivations_esg_v1.yaml"


@pytest.fixture
def lab(tmp_path, registry) -> Lab:  # noqa: F811
    return Lab(tmp_path, registry)


def _key(ind: str, basis: str = "na", period_type: str = "fiscal_year", end: str = "2025-12-31", **kw) -> dict:
    return {
        "indicator_id": ind,
        "perimeter": "group",
        "basis": basis,
        "period_type": period_type,
        "period_end": end,
        **kw,
    }


def _rule(**kw) -> dict:
    base = {
        "id": "DRV-T",
        "rule_version": "1.0.0",
        "description": "teste",
        "decided_by": "architect",
        "decision_ref": "teste",
        "output": {
            "entity_id": "acme",
            "indicator_id": "E16",
            "perimeter": "group",
            "basis": "location_based",
            "period_type": "fiscal_year",
            "period_start": "2025-01-01",
            "period_end": "2025-12-31",
            "unit": "kgCO2e/aluno",
            "nature": "calculated",
            "comparability_flags": ["flag da regra"],
        },
        "formula": "(s1 + s2) / members * 1000",
        "inputs": {
            "s1": _key("E11", unit="tCO2e"),
            "s2": _key("E12", "location_based", unit="tCO2e"),
            "members": _key("S25", period_type="instant"),
        },
    }
    base.update(kw)
    return base


def _cfg(*rules: dict) -> d.DerivationConfig:
    return d.DerivationConfig.model_validate({"version": 1, "kind": "esg_derivations", "rules": list(rules)})


def _emissions(lab: Lab, doc: str, s1=1000.0, s2=3000.0, members=800_000.0) -> None:
    lab.observation(doc, indicator_id="E11", value_raw=str(s1), value_num=s1, comparability_flags=["s1 flag"])
    lab.observation(doc, indicator_id="E12", basis="location_based", value_raw=str(s2), value_num=s2)
    lab.observation(
        doc,
        indicator_id="S25",
        period_type="instant",
        period_start="2025-12-31",
        value_raw=str(members),
        value_num=members,
        unit_reported="members",
    )


def _derived(lab: Lab, ind: str = "E16") -> pl.DataFrame:
    return (
        all_versions(lab.store, lab.registry)
        .filter((pl.col("indicator_id") == ind) & pl.col("nature").is_in(["calculated", "estimated"]))
        .sort("version_seq")
    )


# ------------------------------------------------------------------ gramática da fórmula


@pytest.mark.parametrize(
    "bad",
    [
        "__import__('os')",
        "a.b",
        "a ** 2",
        "a if b else c",
        "a < b",
        "abs(a)",
        "[a]",
        "a; b",
        "lambda: 1",
        "'texto'",
        "True",
        "a // b",
        "a % b",
    ],
)
def test_formula_rejects_anything_outside_restricted_grammar(bad):
    with pytest.raises(d.FormulaError):
        d.parse_formula(bad)


def test_formula_evaluates_each_supported_shape():
    env = {"a": 6.0, "b": 2.0, "c": 4.0}
    cases = {
        "a + b - c": 4.0,  # linear (soma/subtração)
        "2 * a - 0.5 * c": 10.0,  # linear com coeficientes
        "(a + b) / (c - b)": 4.0,  # razão de somas
        "a / b * 100": 300.0,  # multiplicação por constante
        "100 - a": 94.0,  # complemento
        "a * b / c": 3.0,  # produto
        "-a + +b": -4.0,  # sinais unários
    }
    for expr, expected in cases.items():
        assert d.evaluate(d.parse_formula(expr), env) == pytest.approx(expected), expr
    with pytest.raises(ZeroDivisionError):
        d.evaluate(d.parse_formula("a / (b - 2)"), env)


def test_input_roles_follow_division_structure():
    assert d.input_roles(d.parse_formula("(s1 + s2) / m * 1000")) == {
        "s1": "numerator",
        "s2": "numerator",
        "m": "denominator",
    }
    assert d.input_roles(d.parse_formula("p * e / t")) == {"p": "numerator", "e": "numerator", "t": "denominator"}
    assert d.input_roles(d.parse_formula("100 - x")) == {"x": "input"}
    assert d.input_roles(d.parse_formula("x / (x + y)"))["x"] == "input"


def test_eval_is_never_used():
    src = (ROOT / "src/seib/pipeline/derive.py").read_text(encoding="utf-8")
    calls = {n.func.id for n in ast.walk(ast.parse(src)) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}
    assert not calls & {"eval", "exec", "compile"}


# ------------------------------------------------------------------ validação da configuração


def test_pinned_version_requires_reason():
    r = _rule()
    r["inputs"]["s2"] = {"version_id": "abc"}
    with pytest.raises(ValidationError, match="reason"):
        _cfg(r)
    r["inputs"]["s2"] = {"version_id": "abc", "reason": "   "}
    with pytest.raises(ValidationError, match="reason"):
        _cfg(r)
    r["inputs"]["s2"] = {"version_id": "abc", "reason": "conflito decidido"}
    _cfg(r)


@pytest.mark.parametrize(
    "mutate, msg",
    [
        (lambda r: r["inputs"]["s1"].pop("perimeter"), "chave natural"),
        (lambda r: r.update(formula="(s1 + s2) / members * k"), "não declarados"),
        (lambda r: r.update(formula="s1 / members"), "não usados"),
        (lambda r: r["output"].update(nature="ai_extracted"), "nature"),
        (lambda r: r["output"].pop("nature"), "nature"),
        (lambda r: r["output"].update(perimeter="Brasil"), "perímetro"),
        (lambda r: r.update(enabled=False), "disabled_reason"),
        (lambda r: r.update(constants={"s1": {"value": 1, "unit": "x", "source": "doc"}}), "insumo e constante"),
        (lambda r: r.update(bounds={"lower": {}}), "Extra inputs"),
    ],
)
def test_invalid_rules_are_refused(mutate, msg):
    r = _rule()
    mutate(r)
    with pytest.raises(ValidationError, match=msg):
        _cfg(r)


def test_two_rules_cannot_write_the_same_observation():
    with pytest.raises(ValidationError, match="mesma observação"):
        _cfg(_rule(), _rule(id="DRV-T2"))
    disabled = _rule(id="DRV-T2", enabled=False, disabled_reason="esboço")
    _cfg(_rule(), disabled)


# ------------------------------------------------------------------ cálculo, natureza e linhagem


def test_ratio_of_sums_with_full_lineage_and_valid_silver(lab):
    doc = lab.document(b"%PDF-1 A")
    _emissions(lab, doc)
    lab.ingest()
    res = d.derive(lab.store, lab.registry, _cfg(_rule()))
    assert res.committed and len(res.created) == 1 and not res.skipped
    assert res.created[0]["value"] == pytest.approx((1000 + 3000) / 800_000 * 1000)
    out = _derived(lab).row(0, named=True)
    assert out["nature"] == "calculated" and out["version_reason"] == "original"
    assert out["document_id"] is None and out["extraction_method"] is None
    assert out["extractor"] == "seib.pipeline.derive:DRV-T@1.0.0"
    assert out["basis"] == "location_based" and out["source_id"] == "acme-ri"
    assert "flag da regra" in out["comparability_flags"] and "input s1: s1 flag" in out["comparability_flags"]
    assert out["evidence_class"] == "B"  # pior classe dos insumos
    tr = lab.table("transformation").filter(pl.col("transformation_id") == out["transformation_id"]).row(0, named=True)
    assert tr["kind"] == "calculation" and tr["method"] == "derivation:DRV-T"
    allv = all_versions(lab.store, lab.registry)
    inputs = dict(
        allv.filter(pl.col("indicator_id").is_in(["E11", "E12", "S25"]))
        .select("indicator_id", "version_id")
        .iter_rows()
    )
    ti = lab.table("transformation_input").filter(pl.col("transformation_id") == out["transformation_id"])
    assert dict(zip(ti["input_version_id"], ti["role"], strict=True)) == {
        inputs["E11"]: "numerator",
        inputs["E12"]: "numerator",
        inputs["S25"]: "denominator",
    }
    assert check_silver_integrity(lab.store) == []


def test_linear_complement(lab):
    doc = lab.document(b"%PDF-1 A")
    lab.observation(
        doc, indicator_id="S06", basis="ratio_women_to_men_pct", value_raw="95,7%", value_num=95.7, unit_reported="%"
    )
    lab.ingest()
    rule = _rule(
        output={**_rule()["output"], "indicator_id": "S06", "basis": "gap_pct", "unit": "%"},
        formula="100 - ratio",
        inputs={"ratio": _key("S06", "ratio_women_to_men_pct", unit="%")},
    )
    res = d.derive(lab.store, lab.registry, _cfg(rule))
    assert res.created[0]["value"] == pytest.approx(4.3)
    ti = lab.table("transformation_input")
    assert ti["role"].to_list() == ["input"]
    assert check_silver_integrity(lab.store) == []


def test_estimated_nature_is_preserved_and_kept_separate(lab):
    doc = lab.document(b"%PDF-1 A")
    lab.observation(doc, indicator_id="E05", value_raw="92", value_num=92.0, unit_reported="% of electricity")
    lab.observation(
        doc,
        indicator_id="E01",
        basis="electricity_only",
        value_raw="44542501",
        value_num=44542501.0,
        unit_reported="kWh",
    )
    lab.observation(doc, indicator_id="E01", value_raw="53798928", value_num=53798928.0, unit_reported="kWh")
    lab.ingest()
    rule = _rule(
        output={**_rule()["output"], "indicator_id": "E05", "basis": "na", "unit": "%", "nature": "estimated"},
        formula="share * elec / total",
        inputs={
            "share": _key("E05", unit="% of electricity"),
            "elec": _key("E01", "electricity_only", unit="MWh"),
            "total": _key("E01", unit="MWh"),
        },
    )
    cfg = _cfg(rule)
    res = d.derive(lab.store, lab.registry, cfg)
    assert res.created[0]["value"] == pytest.approx(92 * 44542501 / 53798928)
    e05 = all_versions(lab.store, lab.registry).filter(pl.col("indicator_id") == "E05")
    assert sorted(e05["nature"].to_list()) == ["ai_extracted", "estimated"]  # observações distintas, nada fundido
    est = e05.filter(pl.col("nature") == "estimated").row(0, named=True)
    assert est["evidence_class"] == "D"
    tr = lab.table("transformation").filter(pl.col("transformation_id") == est["transformation_id"])
    assert tr["kind"].to_list() == ["estimation"]
    # a saída tem a mesma chave do insumo exceto a natureza: não vira insumo dela mesma
    again = d.derive(lab.store, lab.registry, cfg)
    assert not again.skipped and len(again.unchanged) == 1 and not again.committed
    assert check_silver_integrity(lab.store) == []


# ------------------------------------------------------------------ não calcula, não imputa


def test_missing_input_skips_and_writes_nothing(lab):
    doc = lab.document(b"%PDF-1 A")
    lab.observation(doc, indicator_id="E11", value_raw="1000", value_num=1000.0)
    lab.ingest()
    n_commits = len(lab.store.commits())
    res = d.derive(lab.store, lab.registry, _cfg(_rule()))
    assert not res.created and res.skipped[0]["reason"] == "insumo_ausente"
    assert res.skipped[0]["insumo"]["input"] == "s2" and res.skipped[0]["insumo"]["indicator_id"] == "E12"
    assert len(lab.store.commits()) == n_commits and _derived(lab).height == 0


def test_ambiguous_input_skips(lab):
    doc = lab.document(b"%PDF-1 A")
    _emissions(lab, doc)
    lab.observation(
        doc, indicator_id="E11", value_raw="1000", value_num=1000.0, nature="reported", extraction_method="manual_entry"
    )
    lab.ingest()
    res = d.derive(lab.store, lab.registry, _cfg(_rule()))
    assert res.skipped[0]["reason"].startswith("insumo_ambiguo") and len(res.skipped[0]["candidatos"]) == 2
    rule = _rule()
    rule["inputs"]["s1"]["nature"] = "reported"  # desambiguação explícita
    assert len(d.derive(lab.store, lab.registry, _cfg(rule)).created) == 1


def test_conflicting_input_skips_until_pinned_with_reason(lab):
    doc = lab.document(b"%PDF-1 A")
    _emissions(lab, doc)
    lab.observation(doc, indicator_id="E12", basis="location_based", value_raw="3100", value_num=3100.0, page=99)
    lab.ingest()
    assert lab.table("conflict").height == 1
    res = d.derive(lab.store, lab.registry, _cfg(_rule()))
    assert res.skipped[0]["reason"].startswith("insumo_em_conflito") and len(res.skipped[0]["version_ids"]) == 2
    pinned_vid = lab.table("observation_version").filter(pl.col("value_num") == 3000.0)["version_id"][0]
    rule = _rule()
    rule["inputs"]["s2"] = {
        "version_id": pinned_vid,
        "reason": "tabela oficial fecha com o total",
        "indicator_id": "E12",
        "basis": "location_based",
    }
    res = d.derive(lab.store, lab.registry, _cfg(rule))
    assert res.created[0]["value"] == pytest.approx(4000 / 800_000 * 1000)
    tr = lab.table("transformation").filter(pl.col("method") == "derivation:DRV-T")
    assert "tabela oficial fecha com o total" in tr["parameters"][0]
    # asserção de chave divergente na versão fixada -> não calcula
    rule["inputs"]["s2"]["basis"] = "market_based"
    rule["rule_version"] = "1.0.1"
    assert d.derive(lab.store, lab.registry, _cfg(rule)).skipped[0]["reason"] == "insumo_fixado_diverge_da_chave"
    assert check_silver_integrity(lab.store) == []


def test_rejected_input_and_unit_mismatch_and_zero_division(lab):
    doc = lab.document(b"%PDF-1 A")
    _emissions(lab, doc, members=0.0)
    lab.ingest()
    assert d.derive(lab.store, lab.registry, _cfg(_rule())).skipped[0]["reason"] == "divisao_por_zero"
    rule = _rule()
    rule["inputs"]["s1"]["unit"] = "kgCO2e"
    assert d.derive(lab.store, lab.registry, _cfg(rule)).skipped[0]["reason"] == "unidade_divergente"
    s1 = lab.table("observation_version").filter(pl.col("value_num") == 1000.0)["version_id"][0]
    record_verification(
        lab.store, version_id=s1, outcome="rejected", method="human_vs_document", verifier="qa", verifier_type="human"
    )
    assert d.derive(lab.store, lab.registry, _cfg(_rule())).skipped[0]["reason"] == "insumo_rejeitado"
    assert _derived(lab).height == 0


# ------------------------------------------------------------------ idempotência e recálculo


def test_idempotent_second_run_creates_nothing(lab):
    doc = lab.document(b"%PDF-1 A")
    _emissions(lab, doc)
    lab.ingest()
    cfg = _cfg(_rule())
    d.derive(lab.store, lab.registry, cfg)
    sizes = {
        t: lab.table(t).height
        for t in ("observation", "observation_version", "transformation", "transformation_input", "normalized_value")
    }
    n_commits = len(lab.store.commits())
    res = d.derive(lab.store, lab.registry, cfg)
    assert not res.created and len(res.unchanged) == 1 and not res.committed
    assert {t: lab.table(t).height for t in sizes} == sizes and len(lab.store.commits()) == n_commits


def test_new_input_version_triggers_recalculation_and_preserves_previous(lab):
    doc = lab.document(b"%PDF-1 A")
    _emissions(lab, doc)
    lab.ingest()
    cfg = _cfg(_rule())
    d.derive(lab.store, lab.registry, cfg)
    doc2 = lab.document(b"%PDF-1 B", published_at="2026-10-01")
    lab.observation(
        doc2,
        indicator_id="S25",
        period_type="instant",
        period_start="2025-12-31",
        value_raw="1000000",
        value_num=1_000_000.0,
        unit_reported="members",
        version_reason="restatement",
        published_at="2026-10-01",
    )
    lab.ingest()
    res = d.derive(lab.store, lab.registry, cfg)
    assert res.created[0]["version_reason"] == "recalculation"
    assert res.created[0]["value"] == pytest.approx(4.0)
    out = _derived(lab)
    assert out["version_reason"].to_list() == ["original", "recalculation"]
    assert out["is_current"].to_list() == [False, True]
    assert out["supersedes_version_id"][1] == out["version_id"][0]
    new_s25 = all_versions(lab.store, lab.registry).filter((pl.col("indicator_id") == "S25") & pl.col("is_current"))[
        "version_id"
    ][0]
    ti = lab.table("transformation_input").filter(pl.col("transformation_id") == out["transformation_id"][1])
    assert new_s25 in ti["input_version_id"].to_list() and ti.height == 3
    assert check_silver_integrity(lab.store) == []


def test_rule_version_change_triggers_recalculation(lab):
    doc = lab.document(b"%PDF-1 A")
    _emissions(lab, doc)
    lab.ingest()
    d.derive(lab.store, lab.registry, _cfg(_rule()))
    res = d.derive(lab.store, lab.registry, _cfg(_rule(rule_version="1.1.0", formula="(s1 + s2) / members * 1000.0")))
    assert res.created[0]["version_reason"] == "recalculation"
    assert _derived(lab)["version_reason"].to_list() == ["original", "recalculation"]


def test_superseded_pinned_version_is_not_used(lab):
    doc = lab.document(b"%PDF-1 A")
    _emissions(lab, doc)
    lab.ingest()
    old = lab.table("observation_version").filter(pl.col("value_num") == 3000.0)["version_id"][0]
    doc2 = lab.document(b"%PDF-1 B", published_at="2026-10-01")
    lab.observation(
        doc2,
        indicator_id="E12",
        basis="location_based",
        value_raw="3200",
        value_num=3200.0,
        version_reason="restatement",
        published_at="2026-10-01",
    )
    lab.ingest()
    rule = _rule()
    rule["inputs"]["s2"] = {"version_id": old, "reason": "decisão antiga"}
    res = d.derive(lab.store, lab.registry, _cfg(rule))
    assert res.skipped[0]["reason"].startswith("insumo_fixado_substituido")


def test_disabled_rule_and_unknown_output_indicator_are_reported(lab):
    doc = lab.document(b"%PDF-1 A")
    _emissions(lab, doc)
    lab.ingest()
    off = _rule(id="DRV-OFF", enabled=False, disabled_reason="proxy não cadastrado")
    unknown = _rule(id="DRV-UNK", output={**_rule()["output"], "indicator_id": "PX-INEXISTENTE"})
    res = d.derive(lab.store, lab.registry, _cfg(off, unknown))
    reasons = {s["rule"]: s["reason"] for s in res.skipped}
    assert reasons["DRV-OFF"] == "regra_desabilitada"
    assert reasons["DRV-UNK"].startswith("indicador_saida_desconhecido")
    assert not res.created


def test_dry_run_writes_nothing(lab):
    doc = lab.document(b"%PDF-1 A")
    _emissions(lab, doc)
    lab.ingest()
    n = len(lab.store.commits())
    res = d.derive(lab.store, lab.registry, _cfg(_rule()), dry_run=True)
    assert len(res.created) == 1 and not res.committed and len(lab.store.commits()) == n


# ------------------------------------------------------------------ arquivo real e CLI


def test_real_rules_file_is_valid_and_references_registry():
    from seib.registry.loader import load_registry

    reg = load_registry()
    cfg = d.load_config(DERIV_FILE)
    ids_ = {r.id for r in cfg.rules}
    assert len(ids_) == len(cfg.rules) >= 9
    sources = {s.id for s in reg.sources}
    entities = {e.entity_id for e in reg.entities}
    for r in cfg.rules:
        if not r.enabled:
            continue
        assert reg.indicator_or_metric(r.output.indicator_id) is not None, r.id
        assert r.output.entity_id in entities, r.id
        if r.output.source_id:
            assert r.output.source_id in sources, r.id
        for ref in r.inputs.values():
            assert ref.source_id is None or ref.source_id in sources, r.id
    pinned = [ref for r in cfg.rules for ref in r.inputs.values() if ref.version_id]
    assert pinned and all(ref.reason for ref in pinned)
    assert {r.output.nature for r in cfg.rules} == {"calculated", "estimated"}


def test_cli_calc_detects_derivation_file_and_keeps_ratio_behaviour(tmp_path, capsys):
    from seib.pipeline.cli import main

    data = str(tmp_path / "data")
    assert main(["--data-dir", data, "calc", "--config", str(DERIV_FILE), "--dry-run"]) == 0
    out = capsys.readouterr().out
    assert "SIMULAÇÃO" in out and "insumo_ausente" in out and "regra_desabilitada" in out
    assert main(["--data-dir", data, "calc", "--config", str(DERIV_FILE)]) == 0
    assert main(["--data-dir", data, "calc"]) == 0  # config/calculations.yaml (ratio), comportamento atual
    assert "criadas: 0" in capsys.readouterr().out
    assert main(["--data-dir", data, "calc", "--dry-run"]) == 2  # dry-run não se aplica a ratio
    bad = tmp_path / "bad.yaml"
    raw = copy.deepcopy(d.yaml.safe_load(DERIV_FILE.read_text(encoding="utf-8")))
    raw["rules"][0]["formula"] = "__import__('os')"
    bad.write_text(d.yaml.safe_dump(raw, allow_unicode=True), encoding="utf-8")
    assert main(["--data-dir", data, "calc", "--config", str(bad)]) == 2
    assert main(["--data-dir", data, "validate"]) == 0
