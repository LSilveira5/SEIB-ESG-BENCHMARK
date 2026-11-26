"""Motor de scoring v0.3 (Ciclo 2): matriz de indicadores, regras de publicação, taxonomia de
ausência, proxies, exercícios encerrados, B3 v0.2, DDQ com componentes comuns, R-15, matriz
quantitativa e exportações. Dados SINTÉTICOS em tmp_path (mesmo laboratório de test_scoring)."""

from __future__ import annotations

import json
import subprocess
from datetime import date, datetime, timezone
from pathlib import Path

import polars as pl
import pytest
import yaml

from seib.pipeline import ids, schemas
from seib.pipeline.validation import check_silver_integrity
from seib.registry.loader import Registry
from seib.scoring import absence, engine, matrix, report
from seib.scoring.config import ScoringConfigError, load_bundle, load_harmonized

from .conftest import ROOT
from .test_scoring import REF, ROLES, Lab, _entity, _ind, _pil, registry  # noqa: F401  (fixture)

NOW = datetime(2026, 11, 17, 12, 0, tzinfo=timezone.utc)
SIX = ["a", "b", "c", "d", "e", "f"]
_USE = {
    "pillar_score": "pillar_score",
    "risk_score": "risk_panel",
    "disclosure_score": "disclosure_score",
    "context_only": "context_only",
}
_FORM = {"G07": "binary_map", "G21": "binary_map", "G22": "categorical_map"}
_TRANSFORM = {"S06": "abs", "S08": "cap_50", "G03": "cap_50"}


def _comparison(pol: str, use: str, ind: str) -> str:
    if ind in ("G07", "G21"):
        return "binary"
    if ind == "G22":
        return "structured_qualitative"
    if use != "pillar_score":
        return "not_rankable"
    return pol


class Lab3(Lab):
    """Laboratório com configuração v0.3 (matriz, proxies, publicação)."""

    def __init__(self, root: Path, registry: Registry):
        super().__init__(root, registry)
        subcat = {i.id: i.subcategory for i in registry.indicators}
        self.matrix = {
            "version": "0.3.0-test",
            "status": "preliminary",
            "indicators": [
                {
                    "id": i,
                    "pillar": i[0],
                    "theme": subcat[i],
                    "class": "risk_event"
                    if use == "risk_score"
                    else ("disclosure" if use == "disclosure_score" else "performance"),
                    "scoring_eligibility": _USE[use],
                    "comparison_type": _comparison(pol, use, i),
                    "normalization": {
                        "form": _FORM.get(i, "percentage"),
                        "transform": _TRANSFORM.get(i),
                        "target_unit": None,
                    },
                    "overlap_group": og,
                    "preferred_in_group": pref,
                }
                for i, pol, vk, use, og, pref in ROLES
            ],
        }
        self.proxies = {
            "version": "0.3.0-test",
            "status": "preliminary",
            "proxies": [
                {
                    "id": "PX-E05-ELEC",
                    "original_indicator": "E05",
                    "definition": "% renovável da eletricidade",
                    "unit": "% da eletricidade",
                }
            ],
        }
        c = self.config
        c["version"] = "0.3.0"
        c["universe"] = {"reference_set": SIX, "positioned_only": ["p", "q"]}
        c["normalization"]["transforms"] = {}  # vêm da matriz
        c["publication"] = {
            "ranking_min_peers": 4,
            "descriptive_peers": 3,
            "pillar_min_weighted_coverage": 0.5,
            "closed_fiscal_years_only": True,
            "last_closed_fiscal_year": 2025,
            "primary_universe": SIX,
            "complementary_reference": ["p"],
        }
        c["disclosure_data_quality_v03"] = {
            "common_components_only": True,
            "traceability_uses_seib_verification": False,
        }
        c["b3_board_label"] = "composição do conselho na última versão do FRE do ano-ref"
        self.registry = Registry(indicators=registry.indicators, entities=tuple(_entity(e) for e in [*SIX, "p", "q"]))
        self.notes: list[dict] = []
        self.table_version = "0.3.0-test"

    def note(self, entity, ind, status, year=2025):
        self.notes.append(
            {
                "note_id": ids.uuid5("note", entity, ind, status, year),
                "entity_id": entity,
                "indicator_id": ind,
                "period_end": date(year, 12, 31),
                "source_id": "src",
                "document_id": f"doc-{entity}",
                "status": status,
                "evidence_location": "p.1",
                "rationale": "lido",
                "collected_at": NOW,
                "collector": "t",
                "recorded_at": NOW,
                "run_id": "t",
            }
        )

    def commit(self):
        super().commit()
        if self.notes:
            with self.store.lock():
                self.store.commit(
                    ids.new_run_id("test"), "test", {"coverage_note": schemas.frame("coverage_note", self.notes)}
                )
            self.notes = []

    def write(self):
        (self.root / "matrix.yaml").write_text(yaml.safe_dump(self.matrix, allow_unicode=True), encoding="utf-8")
        (self.root / "proxies.yaml").write_text(yaml.safe_dump(self.proxies, allow_unicode=True), encoding="utf-8")
        self.config["indicator_matrix_file"] = (self.root / "matrix.yaml").as_posix()
        self.config["proxy_metrics_file"] = (self.root / "proxies.yaml").as_posix()
        super().write()
        (self.root / "harmonized.yaml").write_text(
            yaml.safe_dump(
                {"version": self.table_version, "status": "preliminary", "inputs": self.rows}, allow_unicode=True
            ),
            encoding="utf-8",
        )

    def run(self, persist=False, **kw):
        if self.ver or self.notes:
            self.commit()
        return engine.run(self.paths, self.registry, self.bundle(), controversies_path=self.root / "events.jsonl", **kw)


@pytest.fixture
def lab3(tmp_path, registry) -> Lab3:  # noqa: F811
    return Lab3(tmp_path, registry)


# ============================================================================ configuração v0.3
def test_real_v03_config_reads_roles_from_matrix_and_old_format_still_loads():
    b = load_bundle(ROOT / "config/scoring/pilot_v0.3.yaml", ROOT, ROOT / "config/scoring/harmonized_inputs_v0.2.yaml")
    assert b.matrix is not None and len(b.roles.roles) == 120
    assert b.roles_id.path.endswith("indicator_matrix_v0.3.yaml") and b.roles_id.version == "0.3.0"
    assert b.config.publication.last_closed_fiscal_year == 2025 and b.proxies is not None
    roles = b.roles.by_id()
    assert roles["G07"].value_kind == "boolean" and roles["S15"].pilot_use == "risk_score"
    assert roles["E01"].pilot_use == "context_only" and roles["E02"].pilot_use == "pillar_score"
    assert b.transform_for("S08").cap == 50 and b.transform_for("S06") == "abs"
    old = load_bundle(ROOT / "config/scoring/pilot_v0.2.yaml", ROOT, None)
    assert old.matrix is None and old.roles_id.path.endswith("indicator_roles_v0.1.yaml")


def test_matrix_transform_used_by_engine(lab3):
    for e, v in zip(SIX, [70, 60, 50, 40, 30, 20]):
        vid = lab3.add(e, "S08", v, unit="%")
        lab3.use("S08", e, vid, unit="%")
    res = lab3.run()
    a, b = _ind(res, "S08", "a", group="core"), _ind(res, "S08", "b", group="core")
    assert a["transform"] == "cap:50" and a["transformed_value"] == 50 and a["score"] == b["score"]  # teto empata


def test_v03_table_requires_absence_category_but_v02_does_not(tmp_path):
    rows = [{"indicator_id": "E02", "entity_id": "a", "fiscal_year": 2025, "status": "missing"}]
    p = tmp_path / "h.yaml"
    p.write_text(yaml.safe_dump({"version": "0.3.0", "inputs": rows}), encoding="utf-8")
    with pytest.raises(ScoringConfigError, match="absence_category"):
        load_harmonized(p)
    p.write_text(yaml.safe_dump({"version": "0.2.0", "inputs": rows}), encoding="utf-8")
    load_harmonized(p)
    rows[0]["absence_category"] = "não sei"
    p.write_text(yaml.safe_dump({"version": "0.3.0", "inputs": rows}), encoding="utf-8")
    with pytest.raises(ScoringConfigError):
        load_harmonized(p)


# ============================================================================ publicação (R-2 e regras do usuário)
def test_publication_ranked_descriptive_data_only(lab3):
    lab3.simple("E02", dict(zip("abcd", [10, 20, 30, 40])), unit="MWh/club")  # 4 -> ranked
    lab3.simple("E16", dict(zip("abc", [3.0, 2.0, 1.0])), unit="tCO2e/member")  # 3 -> descriptive
    lab3.simple("E22", dict(zip("ab", [1, 2])), unit="m3/club")  # 2 -> data_only
    res = lab3.run()
    assert _ind(res, "E02", "a", group="core")["publication_state"] == "ranked"
    d = _ind(res, "E16", "c", group="core")
    assert d["publication_state"] == "descriptive" and d["score"] is None and d["position"] is None
    assert d["peer_median"] == 2.0 and d["distance_to_median"] == -1.0
    assert _ind(res, "E22", "a", group="core")["publication_state"] == "data_only"
    e = _pil(res, "a", "E", group="core")
    assert "E16" not in (e["scored_units"] or "") and "E16" in e["missing_units"]  # descritivo não cobre o pilar


def test_exploratory_scenario_is_labeled_inconclusive(lab3):
    lab3.simple("E16", dict(zip("abc", [3.0, 2.0, 1.0])), unit="tCO2e/member")
    lab3.config["scenarios"] = {
        "exploratory_min3": {
            "label": "EXPLORATÓRIO — mínimo de 3 pares",
            "overrides": {"normalization": {"min_peers": 3}},
        }
    }
    res = lab3.run()
    assert _ind(res, "E16", "a", group="core")["score"] is None
    st = res.scenarios["exploratory_min3"][1]["indicator_scores"]
    row = st.filter(
        (pl.col("indicator_id") == "E16") & (pl.col("entity_id") == "a") & (pl.col("group_id") == "core")
    ).row(0, named=True)
    assert row["score"] is not None and row["publication_state"] == "exploratory_inconclusive"


def test_open_fiscal_year_goes_to_separate_table(lab3):
    lab3.simple("E02", dict(zip("abcd", [10, 20, 30, 40])), unit="MWh/club")
    lab3.simple("E02", dict(zip("abcd", [11, 21, 31, 41])), unit="MWh/club", year=2026)
    res = lab3.run()
    t = res.tables
    assert t["indicator_scores"]["fiscal_year"].max() == 2025
    prog = t["in_progress_indicator_values"].filter(pl.col("group_id") == "core")
    assert prog.height and set(prog["fiscal_year"]) == {2026} and prog["score"].null_count() == prog.height
    assert prog["year_status"][0].startswith("FOTOGRAFIA EM CURSO")
    for name in ("pillar_scores", "esg_performance", "rankings", "ddq"):
        if "fiscal_year" in t[name].columns:
            assert t[name]["fiscal_year"].max() <= 2025, name


# ============================================================================ taxonomia de ausência (R-10)
def test_absence_categories_never_zero(lab3):
    vid = lab3.add("a", "E02", 10, unit="MWh/club", nature="estimated")
    lab3.use("E02", "a", vid, unit="MWh/club")  # estimated
    lab3.row("E02", "b", "missing", absence_category="not_applicable")  # declarado
    lab3.note("c", "E02", "not_available")  # not_disclosed
    lab3.note("d", "E02", "potential")  # not_collected
    v1 = lab3.add("e", "E02", 5, unit="MWh/club")
    v2 = lab3.add("e", "E02", 6, unit="MWh/club", seq=2)
    lab3.conflict(v1, v2)  # in_conflict
    lab3.add("a", "S01", 1, unit="clubs")  # cria o exercício para f na matriz
    res = lab3.run()
    cat = {e: _ind(res, "E02", e, group="core")["absence_category"] for e in SIX}
    assert cat == {
        "a": "estimated",
        "b": "not_applicable",
        "c": "not_disclosed",
        "d": "not_collected",
        "e": "in_conflict",
        "f": "not_collected",
    }
    for e in SIX:
        assert _ind(res, "E02", e, group="core")["value_num"] is None or e == "a"
        assert _ind(res, "E02", e, group="core")["score"] is None


def test_absence_helper_mapping():
    assert absence.from_exclusion_reason("natureza_inelegivel: estimated") == "estimated"
    assert absence.from_exclusion_reason("valor_em_conflito") == "in_conflict"
    assert absence.from_exclusion_reason("linha_invalida_insumo_rejeitado") == "not_verifiable"
    assert absence.from_exclusion_reason("perimetro_excluido: unstated") == "not_comparable"
    assert (
        absence.categorize(
            harmonized_status=None,
            declared=None,
            exclusion_reason=None,
            coverage_status="indirect",
            silver_conflict=False,
        )
        == "not_collected"
    )


# ============================================================================ proxies
def test_proxy_rows_never_score_nor_cover(lab3):
    lab3.simple("E05", dict(zip("abcd", [10, 20, 30, 40])), unit="%")
    vid = lab3.add("e", "E05", 92, unit="%", basis="pct_electricity")
    lab3.use("PX-E05-ELEC", "e", vid, unit="%", proxy_of="E05")
    res = lab3.run()
    assert res.tables["indicator_scores"].filter(pl.col("indicator_id").str.starts_with("PX-")).height == 0
    e5 = _ind(res, "E05", "e", group="core")
    assert e5["value_num"] is None and e5["n_peers"] == 4  # proxy não vira valor do original
    proxy = [r for r in res.resolved if r.proxy_of == "E05"]
    assert len(proxy) == 1 and proxy[0].value == 92
    tables, dash = matrix.build(res, lab3.paths, lab3.registry)
    long = tables["indicator_matrix_long"]
    px = long.filter(
        (pl.col("indicator_id") == "PX-E05-ELEC") & (pl.col("entity_id") == "e") & (pl.col("fiscal_year") == 2025)
    ).row(0, named=True)
    assert px["is_proxy"] and px["proxy_of"] == "E05" and px["publication_state"] == "proxy_not_scored"
    assert px["score"] is None and px["coverage_status"] is None


def test_unknown_proxy_is_rejected(lab3):
    vid = lab3.add("e", "E05", 92, unit="%")
    lab3.use("PX-E05-OTHER", "e", vid, unit="%", proxy_of="E05")
    lab3.commit()
    with pytest.raises(ScoringConfigError, match="proxy"):
        lab3.bundle()


# ============================================================================ R-15
def test_instant_snapshot_before_year_end_is_flagged(lab3):
    v = lab3.add("a", "G03", 25, unit="%", ptype="instant", pend=date(2025, 6, 30))
    lab3.use("G03", "a", v, unit="%")
    res = lab3.run()
    assert (
        "fotografia defasada: data-base 2025-06-30 (6 mes(es) antes de 31/12/2025)"
        in _ind(res, "G03", "a", group="core")["flags"]
    )


# ============================================================================ DDQ (R-8)
def test_ddq_uses_only_common_components_and_no_seib_verification_factor(lab3):
    for e in SIX:
        lab3.add(e, "E02", 1, unit="MWh/club")
        if e != "f":  # f sem G22 -> A não é comum
            vid = lab3.add(e, "G22", vtype="categorical", vtext="limited")
            lab3.use("G22", e, vid, mapped_category="limited")
    res = lab3.run()
    d = res.tables["ddq"].filter(pl.col("group_id") == "core")
    a = d.filter(pl.col("entity_id") == "a").row(0, named=True)
    assert a["ddq_common_components"] == "R,C" and a["A_assurance"] == 50.0
    assert a["R_traceability"] == 100.0  # sem o fator 0,5 do SEIB para não verificadas
    assert a["ddq_state"] == "scored_common_components"
    lab3.config["disclosure_data_quality"]["coverage_priority_indicators"] = {}
    res = lab3.run()
    a = res.tables["ddq"].filter((pl.col("group_id") == "core") & (pl.col("entity_id") == "a")).row(0, named=True)
    assert a["ddq_state"] in ("scored_common_components", "not_comparable")


def test_ddq_not_comparable_with_fewer_than_two_common(lab3):
    lab3.config["disclosure_data_quality"]["not_assessed"] = ["K", "C"]
    lab3.simple("E02", {e: 1.0 for e in SIX}, unit="MWh/club")
    res = lab3.run()
    a = res.tables["ddq"].filter((pl.col("group_id") == "core") & (pl.col("entity_id") == "a")).row(0, named=True)
    assert a["ddq_state"] == "not_comparable" and a["ddq_score"] is None and a["R_traceability"] is not None


def test_timeliness_from_assurance_date(lab3):
    for e in SIX:
        vid = lab3.add(e, "G22", vtype="categorical", vtext="limited", published=date(2026, 3, 1))
        lab3.use("G22", e, vid, mapped_category="limited")
    res = lab3.run()
    a = res.tables["ddq"].filter((pl.col("group_id") == "core") & (pl.col("entity_id") == "a")).row(0, named=True)
    assert a["T_timeliness"] == 100.0 and "asseguração" in a["flags"]


# ============================================================================ B3 v0.2 (R-1, R-3, R-13)
def _b3_lab(lab3) -> list[str]:
    b3 = [f"r{i}" for i in range(4)]
    lab3.registry = Registry(
        indicators=lab3.registry.indicators,
        entities=tuple([_entity(e) for e in [*SIX, "p", "q"]] + [_entity(e, "b3_adjusted") for e in b3]),
    )
    lab3.config["comparison_groups"]["b3_adjusted"]["include_focal"] = ["a"]
    lab3.config["comparison_groups"]["b3_adjusted"]["board_snapshot_rule"] = {
        "max_months_after_fiscal_year_end": 6,
        "pick": "latest_within_window",
    }
    return b3


def test_b3_v02_board_by_reference_year_label_zero_and_no_answer(lab3, tmp_path):
    from seib.scoring.b3_rules import load_rules

    b3 = _b3_lab(lab3)
    for i, e in enumerate(["a", *b3]):
        for ver, d, fem in ((3, date(2025, 9, 10), 1), (7, date(2026, 5, 15), 2 + i)):
            sr = 5 if e == "r2" else 0
            for g, n in (("Feminino", fem), ("Masculino", 5), ("Sem resposta", sr)):
                lab3.add(
                    e,
                    "G03",
                    n,
                    unit="membros",
                    ptype="instant",
                    pend=d,
                    source="cvm-fre",
                    perimeter=f"partial:Conselho de Administração - Efetivos|genero={g}",
                    flags=[f"FRE ano-ref 2025 versão {ver} recebida em {d}"],
                )
            cats = [("22 - Conselho de Administração (Efetivo)", 5), ("29 - Outros Conselheiros", 1)]
            if e != "r3":  # r3: nenhum independente -> 0% (R-3)
                cats.append(("27 - Conselho de Adm. Independente (Efetivo)", 2))
            for c, n in cats:
                lab3.add(
                    e,
                    "G01",
                    n,
                    unit="membros",
                    ptype="instant",
                    pend=d,
                    source="cvm-fre",
                    perimeter=f"partial:Conselho de Administração|cargo={c}",
                    flags=[f"FRE ano-ref 2025 versão {ver} recebida em {d}"],
                )
    lab3.commit()
    rules, rid = load_rules(ROOT / "config/scoring/b3_fre_rules_v0.2.yaml")
    res = engine.run(
        lab3.paths, lab3.registry, lab3.bundle(), controversies_path=tmp_path / "x.jsonl", b3_rules=(rules, rid)
    )
    g = "b3_adjusted"
    r1 = _ind(res, "G03", "r1", group=g, year=2025)  # ano-ref 2025, versão 7 (última)
    assert r1["value_num"] == pytest.approx(100 * 4 / 9) and r1["year_basis"] == "fre_reference_year"
    assert r1["period_label"].startswith("FRE ano-ref 2025 (versão 7") and "exercício" not in r1["period_label"]
    r2 = _ind(res, "G03", "r2", group=g, year=2025)  # "Sem resposta" fora do denominador, com marca
    assert r2["value_num"] == pytest.approx(100 * 5 / 10) and "ENTIDADE MARCADA" in r2["flags"]
    r3 = _ind(res, "G01", "r3", group=g, year=2025)
    assert r3["value_num"] == 0.0 and r3["status"] == "scored" and "R-3" in r3["flags"]
    assert "códigos genéricos 29/39" in _ind(res, "G01", "r0", group=g, year=2025)["flags"]
    assert _ind(res, "G01", "r0", group=g, year=2025)["value_num"] == pytest.approx(100 * 2 / 7)
    assert any("board_snapshot_rule da configuração ignorada" in w for w in res.warnings)
    md = report.markdown(res)
    assert "FRE ano-ref 2025" in md and "Exercício 2025" not in md.split("### Grupo B3")[1].split("###")[0]


# ============================================================================ integridade de Silver (R-11)
def test_historical_versions_do_not_break_integrity(lab3):
    lab3.add("a", "E02", 10, unit="MWh/club", published=date(2026, 3, 1))
    lab3.add("a", "E02", 11, unit="MWh/club", published=date(2025, 3, 1), seq=2)  # reapresentação antiga
    lab3.commit()
    assert check_silver_integrity(lab3.store) == []
    lab3.add("b", "E02", 10, unit="MWh/club", published=date(2026, 3, 1))
    lab3.add("b", "E02", 12, unit="MWh/club", published=date(2026, 3, 1), seq=2)  # empate sem conflito
    lab3.commit()
    assert any("mais de uma versão vigente" in p for p in check_silver_integrity(lab3.store))


# ============================================================================ matriz quantitativa e exportações
def test_matrix_tables_and_exports(lab3, tmp_path):
    lab3.simple("E02", dict(zip("abcd", [10, 20, 30, 40])), unit="MWh/club")
    lab3.simple("E16", dict(zip("abc", [3.0, 2.0, 1.0])), unit="tCO2e/member")
    lab3.add("e", "S01", 100, unit="employees")  # observação não harmonizada (contexto)
    lab3.note("f", "E02", "not_available")
    res = lab3.run()
    out = report.write(res, lab3.paths.gold, tmp_path / "exp")
    m = matrix.write(res, lab3.paths, lab3.registry, tmp_path / "exp")
    gold = Path(m["gold_dir"])
    for name in ("indicator_matrix_long", "indicator_matrix_wide_2025", "coverage_matrix_six", "evidence_index"):
        assert (gold / f"{name}.parquet").is_file() and (tmp_path / "exp" / f"{name}.csv").is_file()
    assert Path(m["xlsx"]).is_file() and Path(out["markdown"]).is_file()
    long = pl.read_parquet(gold / "indicator_matrix_long.parquet")
    n_ind = len(lab3.matrix["indicators"]) + len(lab3.proxies["proxies"])
    cells = long.unique(subset=["indicator_id", "entity_id", "fiscal_year"])
    assert cells.height == n_ind * 7 * 5  # 6 + referência complementar, 2021–2025
    e02a = long.filter(
        (pl.col("indicator_id") == "E02") & (pl.col("entity_id") == "a") & (pl.col("fiscal_year") == 2025)
    ).row(0, named=True)
    assert e02a["is_harmonized"] and e02a["publication_state"] == "ranked" and e02a["position"] == 1
    assert e02a["version_ids"] and e02a["document_id"] == "doc-a" and e02a["page"] == "1"
    s01 = long.filter(
        (pl.col("indicator_id") == "S01") & (pl.col("entity_id") == "e") & (pl.col("fiscal_year") == 2025)
    ).row(0, named=True)
    assert not s01["is_harmonized"] and s01["value_normalized"] == 100 and s01["absence_category"] is None
    f = long.filter(
        (pl.col("indicator_id") == "E02") & (pl.col("entity_id") == "f") & (pl.col("fiscal_year") == 2025)
    ).row(0, named=True)
    assert f["absence_category"] == "not_disclosed" and f["value_normalized"] is None
    absent = long.filter(~pl.col("is_proxy") & pl.col("absence_category").is_not_null())
    assert absent["value_normalized"].null_count() == absent.height  # ausência nunca vira valor
    wide = pl.read_parquet(gold / "indicator_matrix_wide_2025.parquet")
    row = wide.filter(pl.col("indicator_id") == "E02").row(0, named=True)
    assert row["a"] == "10" and row["f"] == "not_disclosed" and row["publication_state"] == "ranked"
    assert set(SIX) <= set(wide.columns) and "p" not in wide.columns
    cov = pl.read_parquet(gold / "coverage_matrix_six.parquet")
    assert set(cov["coverage_status"]) <= {"confirmed", "indirect", "potential", "not_available", "under_investigation"}
    ev = pl.read_parquet(gold / "evidence_index.parquet")
    assert set(e02a["version_ids"].split(",")) <= set(ev["version_id"])
    dash = json.loads((tmp_path / "exp" / "dashboard_data.json").read_text(encoding="utf-8"))
    for k in (
        "schema_version",
        "provenance",
        "entities",
        "indicators",
        "cells",
        "indicator_scores",
        "pillars",
        "ddq",
        "controversies",
        "series",
        "b3",
    ):
        assert k in dash, k
    assert {e["entity_id"] for e in dash["entities"]} == set(SIX) | {"p"}
    assert "config_sha256" not in dash["cells"][0] and dash["provenance"]["config_sha256"]


def test_excel_has_one_sheet_per_table_with_filters_and_frozen_header(lab3, tmp_path):
    import zipfile

    lab3.simple("E02", dict(zip("abcd", [10, 20, 30, 40])), unit="MWh/club")
    res = lab3.run()
    m = matrix.write(res, lab3.paths, lab3.registry, tmp_path / "exp")
    z = zipfile.ZipFile(m["xlsx"])
    sheets = [n for n in z.namelist() if n.startswith("xl/worksheets/sheet")]
    assert len(sheets) == len(m["tables"])
    s1 = z.read("xl/worksheets/sheet1.xml").decode()
    assert 'state="frozen"' in s1 and "tableParts" in s1
    assert "autoFilter" in z.read("xl/tables/table1.xml").decode()


def test_exports_dir_is_ignored_by_git():
    rc = subprocess.run(["git", "check-ignore", "-q", "exports/ciclo2/indicator_matrix_long.csv"], cwd=ROOT)
    assert rc.returncode == 0
    tracked = subprocess.run(["git", "ls-files", "exports"], cwd=ROOT, capture_output=True, text=True)
    assert tracked.stdout.strip() == ""


def test_cli_v03_writes_matrix(lab3, tmp_path, capsys):
    from seib.scoring import cli

    lab3.simple("E02", dict(zip("abcd", [10, 20, 30, 40])), unit="MWh/club")
    lab3.commit()
    lab3.write()
    rc = cli.main(
        [
            "--config",
            str(lab3.root / "pilot.yaml"),
            "--harmonized",
            str(lab3.root / "harmonized.yaml"),
            "--data-dir",
            str(lab3.paths.data_root),
            "--export-dir",
            str(tmp_path / "exp"),
            "--b3-rules",
            str(tmp_path / "none.yaml"),
        ]
    )
    out = capsys.readouterr()
    assert rc == 0, out.err
    assert (tmp_path / "exp" / "dashboard_data.json").is_file() and "matriz:" in out.out
    md = (tmp_path / "exp" / "RANKING_PRELIMINAR.md").read_text(encoding="utf-8")
    assert "## RESUMO — Ciclo 2" in md and "E02 (ranking)" in md


# ============================================================================ R-6: denominador médio
def test_average_denominator_accepts_opening_count(lab3):
    for e, (num, d0, d1) in zip("abcd", [(100, 9, 11), (200, 9, 11), (300, 9, 11), (400, 9, 11)]):
        n = lab3.add(e, "E01", num, unit="MWh")
        o = lab3.add(e, "S01", d0, unit="clubs", ptype="instant", pend=date(2024, 12, 31))
        c = lab3.add(e, "S01", d1, unit="clubs", ptype="instant", pend=date(2025, 12, 31))
        lab3.use("E02", e, n, dens=[o, c], multiplier=2, unit="MWh/club")
    old = lab3.add("e", "S01", 9, unit="clubs", ptype="instant", pend=date(2023, 12, 31))
    n = lab3.add("e", "E01", 100, unit="MWh")
    lab3.use("E02", "e", n, dens=[old], unit="MWh/club")  # só uma contagem antiga: continua excluído
    res = lab3.run()
    a = _ind(res, "E02", "a", group="core")
    assert a["value_num"] == pytest.approx(100 / 10) and "denominador médio" in a["flags"]
    assert a["publication_state"] == "ranked"
    assert _ind(res, "E02", "e", group="core")["exclusion_reason"].startswith("exercicio_divergente")


def test_g19_clean_opinion_markers_found_in_collected_texts():
    from seib.scoring.risk import _alert

    for txt in (
        "Opinion on the financial statements without qualification",
        "não contém ressalva ou ênfase",
        "maintained, in all material respects, effective internal control over financial reporting",
        "適正に表示しているもの",
        "no modification stated",
    ):
        assert not _alert("not_unmodified", None, txt), txt
    assert _alert("not_unmodified", None, "qualified opinion")
    assert _alert("not_unmodified", None, "adverse opinion on internal control")
