"""Análise contrafactual de alavancas (ADR-0010; src/seib/scoring/counterfactual.py).

Os testes de unidade não dependem de dados. Os de aceitação usam o Silver local (data/ não é versionado) e são
pulados quando ele não existe; os valores esperados foram calculados FORA do motor pelo usuário (tolerância ±0,1).
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from pathlib import Path

import pytest
import yaml

from seib.scoring import counterfactual as cf
from seib.scoring import engine_v03
from seib.scoring.config import MethodV03

ROOT = Path(__file__).resolve().parents[1]
LEVERS = ROOT / "config/scoring/counterfactual_levers_v0.1.yaml"
OFFICIAL = ROOT / "exports/ciclo2"
HAS_DATA = (ROOT / "data/silver/_commits.jsonl").is_file()


# ----------------------------------------------------------------------------- unidade: configuração
def test_label_is_mandatory_and_exact():
    doc = yaml.safe_load(LEVERS.read_text(encoding="utf-8"))
    assert doc["label"] == cf.LABEL == "CONTRAFACTUAL — hipotético, não é previsão nem saída oficial"
    doc["label"] = "cenário"
    with pytest.raises(ValueError):
        cf.LeversFile.model_validate(doc)


def test_real_levers_file_declares_rules_not_typed_medians():
    spec, sha = cf.load_levers(LEVERS)
    assert len(sha) == 64 and spec.focal_entity == "smartfit" and spec.fiscal_year == 2025
    by = {x.id: x for x in spec.levers}
    # a mediana dos pares é REGRA: nenhum número digitado
    for i in ("L-G01", "L-G03"):
        assert by[i].target.rule == "peer_median" and by[i].target.value is None and by[i].target.level is None
    assert by["L-G09"].target.model_dump() == {"rule": "fixed_value", "value": 100.0, "level": None}
    assert (by["L-G27"].target.level, by["L-G39"].target.level, by["L-E19"].target.level) == (1, 2, 2)
    ids = [s.id for s in spec.scenarios]
    assert ids == ["CF-G01", "CF-G03", "CF-G09", "CF-G27", "CF-G39", "CF-GOV", "CF-GOV-E19", "CF-GOV-E19-L1"]
    assert by["L-E19-L1"].target.level == 1 and "SBTi" in by["L-E19"].description
    assert set(next(s for s in spec.scenarios if s.id == "CF-GOV").levers) == {
        "L-G01",
        "L-G03",
        "L-G09",
        "L-G27",
        "L-G39",
    }
    assert "L-E19" in next(s for s in spec.scenarios if s.id == "CF-GOV-E19").levers


@pytest.mark.parametrize(
    "target",
    [
        {"rule": "peer_median", "value": 80.0},
        {"rule": "fixed_value"},
        {"rule": "rubric_level", "value": 2.0},
        {"rule": "rubric_level", "level": 4},
        {"rule": "fixed_value", "value": 1.0, "level": 1},
    ],
)
def test_target_shape_is_validated(target):
    with pytest.raises(ValueError):
        cf.Target.model_validate(target)


def test_scenario_cannot_reference_unknown_lever_or_two_levers_on_one_indicator():
    doc = yaml.safe_load(LEVERS.read_text(encoding="utf-8"))
    bad = {**doc, "scenarios": [{"id": "X", "label": "x", "levers": ["L-NOPE"]}]}
    with pytest.raises(ValueError):
        cf.LeversFile.model_validate(bad)
    dup = {
        **doc,
        "levers": doc["levers"] + [{**doc["levers"][0], "id": "L-G01b"}],
        "scenarios": [{"id": "X", "label": "x", "levers": ["L-G01", "L-G01b"]}],
    }
    with pytest.raises(ValueError):
        cf.LeversFile.model_validate(dup)


# ----------------------------------------------------------------------------- unidade: alvo e efeito
@dataclass
class _R:
    value: float | None
    status: str = "use"
    flags: list = field(default_factory=list)

    @property
    def usable(self) -> bool:
        return self.status == "use"


@dataclass
class _Spec:
    indicator_id: str
    pillar: str = "G"
    kind: str = "quant_rank"
    polarity: str = "higher_is_better"


def _lever(ind="G01", rule="peer_median", **kw):
    return cf.Lever(
        id="L", indicator_id=ind, pillar=kw.pop("pillar", "G"), description="d", target=cf.Target(rule=rule, **kw)
    )


def test_peer_median_excludes_the_focal_company_and_unusable_peers():
    res = {
        ("G01", "focal", 2025): _R(10.0),
        ("G01", "a", 2025): _R(80.0),
        ("G01", "b", 2025): _R(50.0),
        ("G01", "c", 2025): _R(100.0),
        ("G01", "d", 2025): _R(999.0, status="exclude"),
        ("G01", "e", 2025): _R(None, status="missing"),
    }
    x = cf.resolve_lever(_lever(), _Spec("G01"), "focal", 2025, ["a", "b", "c", "d", "e"], res, [])
    assert x.target == 80.0 and x.peers_used == {"a": 80.0, "b": 50.0, "c": 100.0}  # mediana de 80, 50, 100
    assert "focal" not in x.peers_used and x.current == 10.0 and x.effective is True
    assert cf.peer_median({"a": 1.0, "b": 2.0, "c": 3.0, "d": 4.0}) == 2.5  # n par: média dos dois centrais
    with pytest.raises(cf.CounterfactualError):
        cf.peer_median({})


def test_lever_never_worsens_the_company():
    res = {("G01", "focal", 2025): _R(90.0), ("G01", "a", 2025): _R(80.0), ("G01", "b", 2025): _R(60.0)}
    x = cf.resolve_lever(_lever(), _Spec("G01"), "focal", 2025, ["a", "b"], res, [])
    assert x.target == 70.0 and x.effective is False and "sem efeito" in x.note
    low = _Spec("S02", pillar="S", polarity="lower_is_better")
    res2 = {("S02", "focal", 2025): _R(45.0), ("S02", "a", 2025): _R(40.0), ("S02", "b", 2025): _R(20.0)}
    y = cf.resolve_lever(_lever("S02", pillar="S"), low, "focal", 2025, ["a", "b"], res2, [])
    assert y.target == 30.0 and y.effective is True  # menor é melhor
    z = cf.resolve_lever(_lever("S02", "fixed_value", value=50.0, pillar="S"), low, "focal", 2025, ["a"], res2, [])
    assert z.effective is False


def test_module_does_not_create_data_where_the_company_discloses_nothing():
    res = {("G05", "focal", 2025): _R(None, status="missing"), ("G05", "a", 2025): _R(97.0)}
    with pytest.raises(cf.CounterfactualError, match="não cria dado"):
        cf.resolve_lever(_lever("G05"), _Spec("G05"), "focal", 2025, ["a"], res, [])


def test_rubric_lever_is_a_minimum_level_and_rules_must_match_unit_kind():
    from seib.scoring import rubrics

    spec = _Spec("G39", kind="rubric_level")
    rows = [{"entity_id": "focal", "_rubric": rubrics.RubricCell("G39", "focal", 2025, level=1)}]
    up = cf.resolve_lever(_lever("G39", "rubric_level", level=2), spec, "focal", 2025, [], {}, rows)
    assert (up.current, up.target, up.effective) == (1.0, 2.0, True)
    same = cf.resolve_lever(_lever("G39", "rubric_level", level=1), spec, "focal", 2025, [], {}, rows)
    assert same.effective is False
    # auditoria CF-06: sem leitura de rubrica na base, o módulo não cria nível
    for empty in ([], [{"entity_id": "focal", "_rubric": rubrics.RubricCell("G39", "focal", 2025, level=None)}]):
        with pytest.raises(cf.CounterfactualError, match="não cria leitura"):
            cf.resolve_lever(_lever("G39", "rubric_level", level=2), spec, "focal", 2025, [], {}, empty)
    with pytest.raises(cf.CounterfactualError):
        cf.resolve_lever(_lever("G39"), spec, "focal", 2025, [], {}, rows)  # mediana em rubrica
    with pytest.raises(cf.CounterfactualError):
        cf.resolve_lever(_lever("G01", "rubric_level", level=2), _Spec("G01"), "focal", 2025, [], {}, [])
    with pytest.raises(cf.CounterfactualError):
        cf.resolve_lever(_lever("G01", pillar="E"), _Spec("G01"), "focal", 2025, [], {}, [])  # pilar errado


def test_value_override_is_scenario_only_and_marks_the_cell():
    from dataclasses import dataclass as dc

    @dc
    class Res:
        value: float
        status: str = "use"
        flags: list = field(default_factory=list)

        @property
        def usable(self):
            return self.status == "use"

    res = {
        ("G01", "smartfit", 2025): Res(37.5, flags=["LIMITE INFERIOR (x)"]),
        ("G01", "sats", 2025): Res(100.0),
        ("G01", "smartfit", 2024): Res(44.4),
    }
    # motor 0.13.0 (V14-08): a marca contrafactual vem de `hypothetical`, como o módulo constrói a variante
    var = engine_v03.Variant(
        "CF-X", "x", MethodV03(), value_overrides={("G01", "smartfit", 2025): 80.0}, hypothetical=True
    )
    out = engine_v03.variant_res(res, var)
    assert out[("G01", "smartfit", 2025)].value == 80.0
    assert out[("G01", "smartfit", 2025)].flags == ["CONTRAFACTUAL CF-X: valor hipotético"]
    assert out[("G01", "sats", 2025)].value == 100.0 and out[("G01", "smartfit", 2024)].value == 44.4
    # original intacto; a ressalva do valor de hoje não acompanha o valor hipotético (auditoria CF-02)
    assert res[("G01", "smartfit", 2025)].value == 37.5 and res[("G01", "smartfit", 2025)].flags == [
        "LIMITE INFERIOR (x)"
    ]
    official = engine_v03.Variant("C00", "Oficial", MethodV03())
    assert official.value_overrides == {} and engine_v03.variant_res(res, official) is res


# ----------------------------------------------------------------------------- aceitação (Silver local)
def _hashes(d: Path) -> dict[str, str]:
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(d.iterdir()) if p.is_file()}


@pytest.fixture(scope="module")
def run():
    if not HAS_DATA:
        pytest.skip("data/silver não existe nesta máquina (dados não são versionados)")
    from seib.pipeline.paths import Paths
    from seib.registry.loader import load_registry
    from seib.scoring import cli, engine
    from seib.scoring.config import load_bundle

    paths = Paths.default()
    bundle = load_bundle(ROOT / cli.DEFAULT_CONFIG, ROOT, None)
    result = engine.run(paths, load_registry(None), bundle)
    spec, sha = cf.load_levers(LEVERS)
    before = {k: v.clone() for k, v in result.tables.items()}
    out = cf.compute(result, spec)
    return {"result": result, "spec": spec, "sha": sha, "out": out, "before": before, "paths": paths}


def _focal(run, sid):
    return next(r for r in run["out"]["rows"] if r["scenario_id"] == sid and r["is_focal"])


def _ent(run, sid, e):
    return next(r for r in run["out"]["rows"] if r["scenario_id"] == sid and r["entity_id"] == e)


TOL = 0.1


def test_acceptance_base_and_single_levers(run):
    b = _focal(run, "BASE")
    assert b["focal_G"] == pytest.approx(10.95, abs=TOL) and b["focal_ESG"] == pytest.approx(23.73, abs=TOL)
    for sid in ("CF-G01", "CF-G03", "CF-G09"):
        r = _focal(run, sid)
        assert r["focal_G"] == pytest.approx(18.1, abs=TOL) and r["focal_ESG"] == pytest.approx(26.2, abs=TOL), sid
    for sid in ("CF-G27", "CF-G39"):
        r = _focal(run, sid)
        assert r["focal_G"] == pytest.approx(20.5, abs=TOL) and r["focal_ESG"] == pytest.approx(27.1, abs=TOL), sid


def test_acceptance_combined_scenarios_and_peers(run):
    g = _focal(run, "CF-GOV")
    assert g["focal_G"] == pytest.approx(51.4, abs=TOL) and g["focal_ESG"] == pytest.approx(37.9, abs=TOL)
    assert _ent(run, "CF-GOV", "basic-fit")["ESG"] == pytest.approx(32.9, abs=TOL)
    assert _ent(run, "CF-GOV", "sats")["ESG"] == pytest.approx(51.7, abs=TOL)
    assert _ent(run, "CF-GOV", "the-gym-group")["ESG"] == pytest.approx(49.0, abs=TOL)
    e = _focal(run, "CF-GOV-E19")
    assert e["focal_E"] == pytest.approx(56.2, abs=TOL) and e["focal_ESG"] == pytest.approx(42.1, abs=TOL)


def test_targets_come_from_the_data(run):
    by = {x["lever_id"]: x for x in run["out"]["levers"]}
    assert by["L-G01"]["target"] == pytest.approx(80.0, abs=0.05) and len(by["L-G01"]["peers_used"]) == 5
    assert by["L-G03"]["target"] == pytest.approx(33.3, abs=0.05)
    assert "smartfit" not in by["L-G01"]["peers_used"]
    assert by["L-G01"]["current"] == pytest.approx(37.5) and all(x["effective"] for x in by.values())


def test_peer_scores_are_recomputed_but_peer_data_stays_frozen(run):
    # percentil é relativo: a nota dos pares muda no cenário, os dados deles não
    assert _ent(run, "CF-GOV", "basic-fit")["ESG_change_vs_base"] < 0
    assert _ent(run, "CF-GOV", "viva-leisure")["ESG_change_vs_base"] < 0
    assert _ent(run, "CF-GOV", "smartfit")["position"] == 3 and _ent(run, "CF-GOV", "basic-fit")["position"] == 4
    res = run["result"].v03_sink["res"]
    assert res[("G01", "smartfit", 2025)].value == pytest.approx(37.5)  # entrada da focal intacta
    assert res[("G01", "basic-fit", 2025)].value == pytest.approx(83.3, abs=0.05)
    assert not any("CONTRAFACTUAL" in f for r in res.values() for f in r.flags)


def test_missing_board_attendance_is_renormalized_not_imputed(run):
    # a Smart Fit não divulga presença em reuniões (G05): o peso do tema Conselho é renormalizado sobre o que
    # existe (0,875 em vez de 1). Com G01 no percentil 50: (G39 nível 1 x 0,25 + G09 10 x 0,125 + G01 50 x 0,125)
    # / 0,875. O nível 1 vale 33,3 no mapa fixo das rubricas (0 / 33,3 / 66,7 / 100), não 33,33.
    res = run["result"].v03_sink["res"]
    r = res.get(("G05", "smartfit", 2025))
    assert r is None or not r.usable
    l1 = run["result"].bundle.v03.rubric_maps["G39"][1]
    assert l1 == pytest.approx(33.3)
    expected = (l1 * 0.25 + 10 * 0.125 + 50 * 0.125) / 0.875
    assert _focal(run, "CF-G01")["focal_G"] == pytest.approx(expected, abs=1e-3)
    assert _focal(run, "BASE")["focal_G"] == pytest.approx((l1 * 0.25 + 10 * 0.125) / 0.875, abs=1e-3)


def test_official_tables_and_files_do_not_change(run, tmp_path):
    for name, df in run["before"].items():  # tabelas em memória
        assert df.equals(run["result"].tables[name]), name
    official_before = _hashes(OFFICIAL) if OFFICIAL.is_dir() else {}
    export = tmp_path / "exports"
    export.mkdir()
    for n in ("rankings.csv", "pillar_scores.csv", "esg_performance.csv", "sensitivity_v03.csv", "manifest.json"):
        (export / n).write_text(f"sentinela {n}\n", encoding="utf-8")
    before = _hashes(export)
    info = cf.write(run["out"], run["result"], run["spec"], LEVERS, run["sha"], export, run["paths"].silver)
    assert _hashes(export) == before  # nada fora da subpasta
    assert info["dir"] == export / "contrafactual"
    assert sorted(p.name for p in info["dir"].iterdir()) == [
        "counterfactual_levers.csv",
        "counterfactual_manifest.json",
    ]
    if official_before:
        assert _hashes(OFFICIAL) == official_before


def test_every_output_row_and_the_manifest_carry_label_versions_and_hashes(run, tmp_path):
    import csv
    import json

    info = cf.write(run["out"], run["result"], run["spec"], LEVERS, run["sha"], tmp_path, run["paths"].silver)
    rows = list(csv.DictReader(open(info["csv"], encoding="utf-8")))
    assert len(rows) == 9 * 6 and {r["label"] for r in rows} == {cf.LABEL}
    for col in ("config_version", "config_sha256", "engine_version", "levers_version", "levers_sha256"):
        assert all(r[col] for r in rows), col
    m = json.loads(info["manifest"].read_text(encoding="utf-8"))
    assert m["label"] == cf.LABEL and m["official_outputs_untouched"] is True
    assert m["levers_sha256"] == run["sha"] and len(m["config_sha256"]) == 64 and m["harmonized_sha256"]
    assert m["silver"]["head_run_id"] and {"rubrics", "scoring_set"} <= set(m["method_files"])
    assert m["peers_frozen_at"] == 2025 and len(m["levers"]) == 7 and len(m["scenarios"]) == 8


def test_cli_dispatch_keeps_the_plain_command_untouched():
    from seib.scoring import cli

    assert cli.build_parser().parse_args([]).config is None  # o parser do comando sem subcomando não mudou
    assert "counterfactual" not in cli.build_parser().format_help()
    assert cf.build_parser().prog == "seib-score counterfactual"


# ----------------------------------------------------------------------------- acréscimos da auditoria independente
def test_base_caveats_and_value_ties_are_reported():
    # CF-02: a ressalva do valor de hoje vai para a saída; CF-07: empate de valor criado pelo alvo
    res = {
        ("G09", "focal", 2025): _R(66.7, flags=["LIMITE INFERIOR (W-1): 2 de 3", "outra nota"]),
        ("G09", "a", 2025): _R(100.0),
        ("G09", "b", 2025): _R(66.7),
    }
    x = cf.resolve_lever(_lever("G09", "fixed_value", value=100.0), _Spec("G09"), "focal", 2025, ["a", "b"], res, [])
    assert x.base_caveats == ("LIMITE INFERIOR (W-1): 2 de 3",) and x.ties_created == ("a",)
    d = x.as_dict()
    assert d["base_caveats"] == ["LIMITE INFERIOR (W-1): 2 de 3"] and d["value_ties_created"] == ["a"]


def test_technical_tie_rule_is_shared_with_the_engine():
    ranked = {"a": 52.1, "b": 51.2, "c": 33.7}
    tie = {"a": 4.5, "b": 2.0, "c": 0.5}
    assert engine_v03.technical_ties(ranked, tie, "a") == ["b"] and engine_v03.technical_ties(ranked, tie, "c") == []
    assert engine_v03.technical_ties(ranked, None, "a") == [] and engine_v03.technical_ties(ranked, tie, "zz") == []


def test_peers_match_independent_recomputation(run):
    # valores recalculados de forma independente pelo auditor a partir de indicator_scores.csv (mapa fixo)
    expected = {
        "basic-fit": 32.8692,
        "sats": 51.6796,
        "the-gym-group": 49.0029,
        "planet-fitness": 26.95,
        "viva-leisure": 21.8096,
        "smartfit": 37.8892,
    }
    for e, v in expected.items():
        assert _ent(run, "CF-GOV", e)["ESG"] == pytest.approx(v, abs=1e-3), e
    assert [_ent(run, "CF-GOV", e)["position"] for e in ("sats", "the-gym-group", "smartfit", "basic-fit")] == [
        1,
        2,
        3,
        4,
    ]
    assert _ent(run, "CF-GOV", "planet-fitness")["position"] is None  # parcial: fora do ranking


def test_single_gains_add_up_here_and_the_output_says_so(run):
    meta = {m["scenario_id"]: m for m in run["out"]["scenarios"]}
    gov = meta["CF-GOV"]
    assert gov["joint_gain"] == pytest.approx(14.17, abs=1e-3)
    assert gov["sum_of_single_lever_gains"] == pytest.approx(gov["joint_gain"], abs=1e-3)
    assert "joint_gain" not in meta["CF-GOV-E19"]  # a alavanca ambiental não tem cenário isolado


def test_levels_confidence_caveats_and_ties_in_rows(run):
    g = _focal(run, "CF-GOV")
    assert g["G_level"] and g["G_confidence"] and g["ESG_level"] and g["ESG_confidence"]
    b = _focal(run, "BASE")
    assert (g["G_level"], g["ESG_level"], g["ESG_confidence"]) == (b["G_level"], b["ESG_level"], b["ESG_confidence"])
    assert "L-G09: LIMITE INFERIOR" in (_focal(run, "CF-G09")["base_caveats"] or "")
    assert _focal(run, "CF-G01")["base_caveats"] is None
    assert _focal(run, "CF-G01")["value_ties_created"] == "G01=planet-fitness"
    assert _focal(run, "CF-G03")["value_ties_created"] == "G03=basic-fit"
    assert (
        _focal(run, "CF-G09")["value_ties_created"].startswith("G09=")
        and _focal(run, "CF-G27")["value_ties_created"] is None
    )


def test_climate_lever_level_1_is_a_separate_scenario(run):
    l1, l2 = _focal(run, "CF-GOV-E19-L1"), _focal(run, "CF-GOV-E19")
    assert l1["focal_ESG"] == pytest.approx(39.97, abs=0.01) and l2["focal_ESG"] == pytest.approx(42.06, abs=0.01)
    assert l1["focal_G"] == l2["focal_G"] and l1["focal_E"] < l2["focal_E"]


def test_cli_end_to_end_writes_only_the_subfolder(tmp_path):
    if not HAS_DATA:
        pytest.skip("data/silver não existe nesta máquina (dados não são versionados)")
    import shutil

    from seib.scoring import cli

    export = tmp_path / "ciclo2"
    export.mkdir()
    names = (
        "rankings.csv",
        "pillar_scores.csv",
        "esg_performance.csv",
        "indicator_scores.csv",
        "sensitivity_v03.csv",
        "manifest.json",
    )
    for n in names:
        src = OFFICIAL / n
        if src.is_file():
            shutil.copy2(src, export / n)
        else:
            (export / n).write_text(f"sentinela {n}\n", encoding="utf-8")
    before = _hashes(export)
    official_before = _hashes(OFFICIAL) if OFFICIAL.is_dir() else {}
    assert cli.main(["counterfactual", "--export-dir", str(export)]) == 0
    assert _hashes(export) == before  # cópias dos arquivos oficiais intactas
    assert sorted(p.name for p in export.iterdir() if p.is_dir()) == ["contrafactual"]
    assert (export / "contrafactual" / "counterfactual_levers.csv").is_file()
    if official_before:  # a execução não escreveu no diretório oficial
        assert _hashes(OFFICIAL) == official_before
