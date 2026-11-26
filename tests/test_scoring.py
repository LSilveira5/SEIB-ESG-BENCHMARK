"""Motor de scoring preliminar (src/seib/scoring). Todos os dados são SINTÉTICOS e ficam
em tmp_path; Silver é montado diretamente com o schema do pipeline."""

from __future__ import annotations

import copy
import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import polars as pl
import pytest
import yaml

from seib.pipeline import ids, normalize, schemas
from seib.pipeline.paths import Paths
from seib.pipeline.storage import SilverStore
from seib.pipeline.values import all_versions
from seib.registry.catalog import Entity, load_dictionary_file
from seib.registry.loader import Registry
from seib.scoring import engine, report
from seib.scoring.aggregate import Unit, aggregate_pillar, esg_performance, pillar_units, unit_weights
from seib.scoring.config import CapTransform, PilotConfig, RolesFile, ScoringConfigError, load_bundle, load_harmonized
from seib.scoring.inputs import HarmonizedInputError
from seib.scoring.normalization import (
    ALL_TIED,
    INSUFFICIENT,
    SCORED,
    interpolate,
    mean_ranks,
    score_fixed_map,
    score_relative,
)

from .conftest import ROOT

NOW = datetime(2026, 11, 16, 12, 0, tzinfo=timezone.utc)
_UNK = {"value": "unknown", "grade": "unknown"}
REF = ["a", "b", "c", "d", "e"]

ROLES = [
    # id, polarity, value_kind, pilot_use, overlap_group, preferred
    ("E02", "lower_is_better", "quantitative", "pillar_score", "energy_consumption", True),
    ("E03", "lower_is_better", "quantitative", "context_only", "energy_consumption", False),
    ("E05", "higher_is_better", "quantitative", "pillar_score", "renewable_energy", True),
    ("E16", "lower_is_better", "quantitative", "pillar_score", "ghg_emissions", True),
    ("E22", "lower_is_better", "quantitative", "pillar_score", "water_consumption", True),
    ("S02", "lower_is_better", "quantitative", "pillar_score", "workforce_turnover", True),
    ("S06", "lower_is_better", "quantitative", "pillar_score", None, False),
    ("S08", "higher_is_better", "quantitative", "pillar_score", "gender_workforce", True),
    ("S16", "lower_is_better", "quantitative", "pillar_score", "safety_frequency", True),
    ("G01", "higher_is_better", "quantitative", "pillar_score", None, False),
    ("G03", "higher_is_better", "quantitative", "pillar_score", "board_gender", True),
    ("G05", "higher_is_better", "quantitative", "pillar_score", None, False),
    ("G07", "higher_is_better", "boolean", "pillar_score", None, False),
    ("G19", "lower_is_better", "categorical", "risk_score", "audit_reporting", False),
    ("G21", "higher_is_better", "boolean", "disclosure_score", "esg_reporting", False),
    ("G22", "higher_is_better", "categorical", "disclosure_score", "esg_reporting", False),
    ("G23", "higher_is_better", "quantitative", "context_only", "esg_reporting", False),
    ("S15", "lower_is_better", "event_count", "risk_score", None, False),
    ("E11", "lower_is_better", "quantitative", "context_only", "ghg_emissions", False),
    ("S01", "none", "quantitative", "context_only", None, False),
]

BASE_CONFIG = {
    "version": "0.1.0",
    "status": "preliminary",
    "label": "Ranking ESG preliminar — TESTE, não validado",
    "roles_file": "roles.yaml",
    "universe": {"reference_set": REF, "positioned_only": ["p"]},
    "comparison_groups": {
        "core": {"description": "teste", "reference_from": "universe"},
        "b3_adjusted": {
            "description": "B3",
            "reference_peer_groups": ["b3_adjusted"],
            "include_focal": ["a"],
            "positioned_only": [],
            "indicators": "governance_social_only",
        },
    },
    "eligibility": {
        "natures": ["reported", "ai_extracted", "calculated"],
        "exclude_verification_outcomes": ["rejected"],
        "require_verification": False,
    },
    "normalization": {
        "method": "mean_rank_percentile",
        "min_peers": 4,
        "drop_if_all_tied": True,
        "transforms": {"S06": "abs", "S08": {"cap": 50, "unit": "percent"}, "G03": {"cap": 50, "unit": "percent"}},
        "fixed_maps": {"G07": {"separated": 100, "combined": 0}, "G22": {"none": 0, "limited": 50, "reasonable": 100}},
    },
    "pillars": {"weighting": "equal_by_theme_then_unit", "min_weighted_coverage": 0.5, "min_scored_units": 2},
    "esg_performance": {
        "weights": {"E": 0.30, "S": 0.35, "G": 0.35},
        "missing_pillar_policy": "no_consolidation",
        "sensitivity": [{"E": 0.3333, "S": 0.3333, "G": 0.3334}, {"E": 0.4, "S": 0.3, "G": 0.3}],
    },
    "disclosure_data_quality": {
        "weights": {"R": 0.30, "C": 0.25, "A": 0.20, "T": 0.15, "K": 0.10},
        "not_assessed": ["K"],
        "traceability_verification_factor": {"confirmed": 1.0, "unverified": 0.5},
        "coverage_priority_indicators": {"E": ["E02", "E05"], "S": ["S02"], "G": ["G01"]},
        "timeliness_days": {"full_score_until": 120, "zero_score_from": 365},
    },
    "risk_controversy": {
        "overall_state": "not_assessed",
        "critical_alerts": [{"indicator": "S15", "rule": "gt_zero"}, {"indicator": "G19", "rule": "not_unmodified"}],
    },
    "comparability": {
        "comparison_year": "period_end_calendar_year",
        "fiscal_offset_flag_months": 3,
        "fiscal_offset_exclude_months": 6,
        "exclude_perimeters": ["unstated"],
        "require_same_basis": True,
        "monetary_indicators_comparable": False,
    },
    "not_assessed_outputs": ["FMS", "IMS"],
}


def _entity(eid: str, peer_group: str = "core") -> Entity:
    return Entity.model_validate(
        {
            "entity_id": eid,
            "display_name": f"Ent {eid}",
            "entity_type": "group",
            "peer_group": peer_group,
            "role": "teste",
            "as_of": "2026-11-16",
            **{
                k: _UNK
                for k in ("legal_name", "country_hq", "presentation_currency", "fiscal_year_end", "accounting_standard")
            },
        }
    )


@pytest.fixture(scope="module")
def registry() -> Registry:
    _, indicators = load_dictionary_file(ROOT / "registry/indicators/dictionary/seib_data_dictionary_v1.0.yaml")
    return Registry(indicators=tuple(indicators), entities=tuple(_entity(e) for e in [*REF, "p", "q"]))


class Lab:
    """Silver sintético + configuração + tabela harmonizada num diretório temporário."""

    def __init__(self, root: Path, registry: Registry):
        self.root = root
        self.registry = registry
        self.paths = Paths(project_root=root, data_root=root / "data")
        self.store = SilverStore(self.paths.silver)
        self.obs, self.ver, self.ev, self.conf, self.verif = [], [], [], [], []
        self.docs: dict[str, dict] = {}
        self.known_obs: set[str] = set()
        self.rows: list[dict] = []
        self.config = copy.deepcopy(BASE_CONFIG)
        roles = [
            {
                "id": i,
                "role": "performance",
                "polarity": pol,
                "value_kind": vk,
                "pilot_use": use,
                "overlap_group": og,
                "preferred_in_group": pref,
            }
            for i, pol, vk, use, og, pref in ROLES
        ]
        self.roles = {"version": "0.1.0", "status": "preliminary", "roles": roles}

    # ---------------------------------------------------------------- Silver
    def add(
        self,
        entity,
        ind,
        value=None,
        *,
        year=2025,
        nature="reported",
        perimeter="group",
        basis="na",
        unit="MWh",
        vtype="numeric",
        vbool=None,
        vtext=None,
        ptype="fiscal_year",
        pend=None,
        published=None,
        located=True,
        source="src",
        supersedes=None,
        seq=1,
        currency=None,
        flags=(),
    ):
        pend = pend or date(year, 12, 31)
        pstart = pend if ptype == "instant" else date(pend.year - 1, pend.month, pend.day) + timedelta(days=1)
        oid = ids.observation_key(entity, perimeter, ind, "1.0.0", ptype, pstart, pend, basis, nature, source)
        vid = ids.uuid5("test-version", oid, value, vtext, vbool, seq)
        if oid not in self.known_obs:
            self.obs.append(
                {
                    "observation_id": oid,
                    "entity_id": entity,
                    "perimeter": perimeter,
                    "indicator_id": ind,
                    "indicator_version": "1.0.0",
                    "period_type": ptype,
                    "period_start": pstart,
                    "period_end": pend,
                    "basis": basis,
                    "nature": nature,
                    "source_id": source,
                    "recorded_at": NOW,
                    "run_id": "t",
                }
            )
            self.known_obs.add(oid)
        doc = f"doc-{entity}"
        self.docs.setdefault(
            doc,
            {
                "document_id": doc,
                "source_id": source,
                "origin_url": "https://example.org",
                "doc_type": "annual_report",
                "issuer_entity_id": entity,
                "published_at": date(year + 1, 3, 1),
                "collected_at": NOW,
                "collected_by": "t",
                "local_path": "data/raw/x.pdf",
                "restriction_level": "internal",
                "recorded_at": NOW,
                "run_id": "t",
            },
        )
        method = {"reported": "manual_entry", "ai_extracted": "ai_extraction"}.get(nature)
        self.ver.append(
            {
                "version_id": vid,
                "observation_id": oid,
                "version_seq": seq,
                "value_type": vtype,
                "value_raw": str(value if vtype == "numeric" else (vtext if vtext is not None else vbool)),
                "value_num": value if vtype == "numeric" else None,
                "value_bool": vbool,
                "value_text": vtext,
                "unit_reported": unit if vtype == "numeric" else None,
                "scale_reported": "units" if vtype == "numeric" else None,
                "currency_reported": currency,
                "published_at": published or date(pend.year + 1, 3, 1),
                "recorded_at": NOW,
                "document_id": doc,
                "extraction_method": method,
                "extractor": "t",
                "version_reason": "original" if supersedes is None else "restatement",
                "supersedes_version_id": supersedes,
                "restriction_level": "internal",
                "comparability_flags": json.dumps(list(flags), ensure_ascii=False),
                "value_fingerprint": vid,
                "run_id": "t",
            }
        )
        self.ev.append(
            {
                "evidence_id": ids.uuid5("ev", vid),
                "version_id": vid,
                "document_id": doc,
                "page": 1,
                "role": "primary",
                "located": located,
                "recorded_at": NOW,
                "run_id": "t",
            }
        )
        return vid

    def conflict(self, *vids):
        self.conf.append(
            {
                "conflict_id": ids.uuid5("c", *vids),
                "observation_id": "x",
                "version_ids": json.dumps(list(vids)),
                "kind": "same_document",
                "detected_at": NOW,
                "run_id": "t",
            }
        )

    def reject(self, vid):
        self.verif.append(
            {
                "verification_id": ids.uuid5("v", vid),
                "version_id": vid,
                "outcome": "rejected",
                "method": "human_vs_document",
                "verifier": "h",
                "verifier_type": "human",
                "verified_at": NOW,
                "recorded_at": NOW,
                "run_id": "t",
            }
        )

    def commit(self):
        run_id = ids.new_run_id("test")
        ver_df = schemas.frame("observation_version", self.ver)
        with self.store.lock():
            tr, nv = normalize.build(
                ver_df,
                self.store.read("normalized_value"),
                set(self.store.read("transformation")["transformation_id"].to_list()),
                run_id,
            )
            self.store.commit(
                run_id,
                "test",
                {
                    "observation": schemas.frame("observation", self.obs),
                    "observation_version": ver_df,
                    "evidence": schemas.frame("evidence", self.ev),
                    "document": schemas.frame("document", [d for d in self.docs.values() if not d.get("_done")]),
                    "conflict": schemas.frame("conflict", self.conf),
                    "verification_event": schemas.frame("verification_event", self.verif),
                    "transformation": schemas.frame("transformation", tr),
                    "normalized_value": schemas.frame("normalized_value", nv),
                },
            )
        for d in self.docs.values():
            d["_done"] = True
        self.obs, self.ver, self.ev, self.conf, self.verif = [], [], [], [], []

    # ---------------------------------------------------------------- harmonized + config
    def use(self, ind, entity, nums, *, year=2025, dens=(), derivation=None, **kw):
        nums = [nums] if isinstance(nums, str) else list(nums)
        der = derivation or ("ratio" if dens else "none")
        self.rows.append(
            {
                "indicator_id": ind,
                "entity_id": entity,
                "fiscal_year": year,
                "status": "use",
                "derivation": der,
                "numerator_version_ids": nums,
                "denominator_version_ids": list(dens),
                **kw,
            }
        )

    def row(self, ind, entity, status, *, year=2025, **kw):
        self.rows.append({"indicator_id": ind, "entity_id": entity, "fiscal_year": year, "status": status, **kw})

    def simple(self, ind, values: dict, *, year=2025, unit="MWh", **kw):
        """Valor reportado + linha `use` para cada entidade."""
        for e, v in values.items():
            vid = self.add(e, ind, v, year=year, unit=unit, **kw)
            self.use(ind, e, vid, year=year, unit=unit)

    def write(self):
        (self.root / "roles.yaml").write_text(yaml.safe_dump(self.roles, allow_unicode=True), encoding="utf-8")
        self.config["roles_file"] = (self.root / "roles.yaml").as_posix()
        (self.root / "pilot.yaml").write_text(yaml.safe_dump(self.config, allow_unicode=True), encoding="utf-8")
        (self.root / "harmonized.yaml").write_text(
            yaml.safe_dump({"version": "0.1.0-test", "status": "preliminary", "inputs": self.rows}, allow_unicode=True),
            encoding="utf-8",
        )

    def bundle(self):
        self.write()
        return load_bundle(self.root / "pilot.yaml", self.root, self.root / "harmonized.yaml")

    def run(self, persist=True, **kw):
        if self.ver:
            self.commit()
        return engine.run(
            self.paths,
            self.registry,
            self.bundle(),
            persist_derivations=persist,
            controversies_path=self.root / "events.jsonl",
            **kw,
        )


@pytest.fixture
def lab(tmp_path, registry) -> Lab:
    return Lab(tmp_path, registry)


def _ind(res, ind, entity, group="core", year=2025) -> dict:
    df = res.tables["indicator_scores"].filter(
        (pl.col("indicator_id") == ind)
        & (pl.col("entity_id") == entity)
        & (pl.col("group_id") == group)
        & (pl.col("fiscal_year") == year)
    )
    assert df.height == 1, df
    return df.row(0, named=True)


def _pil(res, entity, pillar, group="core", year=2025) -> dict:
    df = res.tables["pillar_scores"].filter(
        (pl.col("entity_id") == entity)
        & (pl.col("pillar") == pillar)
        & (pl.col("group_id") == group)
        & (pl.col("fiscal_year") == year)
    )
    assert df.height == 1
    return df.row(0, named=True)


def _esg(res, entity, group="core", year=2025) -> dict:
    df = res.tables["esg_performance"].filter(
        (pl.col("entity_id") == entity) & (pl.col("group_id") == group) & (pl.col("fiscal_year") == year)
    )
    assert df.height == 1
    return df.row(0, named=True)


def _full_dataset(lab: Lab, *, with_g=True):
    """Três pilares com nota para a..e (E: 4 temas; S: 2 temas; G: 1 tema)."""
    lab.simple("E02", dict(zip(REF, [10, 20, 30, 40, 50])), unit="MWh/club")
    lab.simple("E16", dict(zip(REF, [5, 4, 3, 2, 1])), unit="tCO2e/member")
    lab.simple("E22", dict(zip(REF, [1, 2, 3, 4, 5])), unit="m3/club")
    lab.simple("S02", dict(zip(REF, [30, 40, 50, 60, 70])), unit="%")
    lab.simple("S16", dict(zip(REF, [1.0, 2.0, 3.0, 4.0, 5.0])), unit="per million hours")
    if with_g:
        lab.simple("G01", dict(zip(REF, [20, 40, 60, 80, 100])), unit="%")
        lab.simple("G05", dict(zip(REF, [80, 85, 90, 95, 99])), unit="%")


# ============================================================================ configuração
def test_real_config_and_roles_validate():
    b = load_bundle(ROOT / "config/scoring/pilot_v0.1.yaml", ROOT, None)
    assert b.config.status == "preliminary"
    assert "fitness_core" in b.config.comparison_groups and "b3_adjusted" in b.config.comparison_groups
    assert len(b.roles.roles) == 120
    assert b.config_id.sha256 and b.roles_id.sha256
    harmonized = ROOT / "config/scoring/harmonized_inputs_v0.1.yaml"
    if harmonized.is_file():
        load_harmonized(harmonized)  # se existir, o schema tem de bater


def test_config_rejects_invalid_weights_and_overlapping_universe():
    bad = copy.deepcopy(BASE_CONFIG)
    bad["esg_performance"]["weights"] = {"E": 0.5, "S": 0.5, "G": 0.5}
    with pytest.raises(Exception):
        PilotConfig.model_validate(bad)
    bad = copy.deepcopy(BASE_CONFIG)
    bad["universe"]["positioned_only"] = ["a"]
    with pytest.raises(Exception):
        PilotConfig.model_validate(bad)


def test_harmonized_shape_rules(tmp_path):
    p = tmp_path / "h.yaml"
    p.write_text(
        yaml.safe_dump(
            {
                "version": "1",
                "inputs": [
                    {
                        "indicator_id": "E02",
                        "entity_id": "a",
                        "fiscal_year": 2025,
                        "status": "use",
                        "derivation": "ratio",
                        "numerator_version_ids": ["x"],
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    with pytest.raises(ScoringConfigError, match="denominator"):
        load_harmonized(p)
    p.write_text(
        yaml.safe_dump(
            {
                "version": "1",
                "inputs": [
                    {"indicator_id": "E02", "entity_id": "a", "fiscal_year": 2025, "status": "missing"},
                    {"indicator_id": "E02", "entity_id": "a", "fiscal_year": 2025, "status": "missing"},
                ],
            }
        ),
        encoding="utf-8",
    )
    with pytest.raises(ScoringConfigError, match="duplicadas"):
        load_harmonized(p)


# ============================================================================ normalização (puro)
def test_mean_rank_formula_and_ties():
    r = mean_ranks({"a": 1.0, "b": 2.0, "c": 2.0, "d": 5.0})
    assert r == {"a": 1.0, "b": 2.5, "c": 2.5, "d": 4.0}
    n = score_relative({"a": 1, "b": 2, "c": 2, "d": 5}, {}, "higher_is_better", min_peers=4, drop_if_all_tied=True)
    assert n.status == SCORED
    assert n.scores == {"a": 0.0, "b": 50.0, "c": 50.0, "d": 100.0}
    low = score_relative({"a": 1, "b": 2, "c": 3, "d": 4}, {}, "lower_is_better", min_peers=4, drop_if_all_tied=True)
    assert low.scores["a"] == 100.0 and low.scores["d"] == 0.0
    assert low.positions["a"] == 1 and low.positions["d"] == 4


def test_all_tied_is_withdrawn_and_min_peers():
    n = score_relative({e: 7.0 for e in "abcd"}, {}, "higher_is_better", min_peers=4, drop_if_all_tied=True)
    assert n.status == ALL_TIED and n.scores == {}
    n = score_relative({"a": 1, "b": 2, "c": 3}, {"p": 2}, "higher_is_better", min_peers=4, drop_if_all_tied=True)
    assert n.status == INSUFFICIENT and n.scores == {}
    assert n.transformed == {"a": 1, "b": 2, "c": 3, "p": 2}  # valores brutos continuam disponíveis


def test_transforms_abs_and_cap():
    n = score_relative(
        {"a": -5, "b": 3, "c": 1, "d": -2}, {}, "lower_is_better", min_peers=4, drop_if_all_tied=True, transform="abs"
    )
    assert n.scores["c"] == 100.0 and n.scores["a"] == 0.0
    cap = CapTransform(cap=50, unit="percent")
    n = score_relative(
        {"a": 20, "b": 40, "c": 55, "d": 70}, {}, "higher_is_better", min_peers=4, drop_if_all_tied=True, transform=cap
    )
    assert n.scores["c"] == n.scores["d"]  # acima da paridade não acrescenta nota
    assert n.transformed["d"] == 50


def test_interpolation_is_bounded_and_does_not_change_reference():
    ref = {"a": 10.0, "b": 20.0, "c": 30.0, "d": 40.0}
    base = score_relative(ref, {}, "higher_is_better", min_peers=4, drop_if_all_tied=True)
    withp = score_relative(
        ref, {"p": 25.0, "q": 1000.0, "r": -5.0}, "higher_is_better", min_peers=4, drop_if_all_tied=True
    )
    for e in ref:
        assert withp.scores[e] == base.scores[e]
    assert withp.scores["p"] == pytest.approx(50.0)
    assert withp.scores["q"] == 100.0 and withp.scores["r"] == 0.0
    assert interpolate(10.0, {"a": 10.0, "b": 20.0}, {"a": 0.0, "b": 100.0}) == 0.0


def test_fixed_map_is_not_relativized():
    n, unmapped = score_fixed_map(
        {"a": "separated", "b": "combined", "c": "separated", "d": "separated"},
        {"p": "weird"},
        {"separated": 100, "combined": 0},
        min_peers=4,
    )
    assert n.scores == {"a": 100.0, "b": 0.0, "c": 100.0, "d": 100.0}
    assert unmapped == {"p": "weird"}


# ============================================================================ agregação (puro)
def test_weights_equal_by_theme_then_unit_and_overlap_counts_once(registry):
    roles = RolesFile.model_validate(
        {
            "version": "x",
            "status": "x",
            "roles": [
                {
                    "id": i,
                    "role": "r",
                    "polarity": pol,
                    "value_kind": vk,
                    "pilot_use": use,
                    "overlap_group": og,
                    "preferred_in_group": pref,
                }
                for i, pol, vk, use, og, pref in ROLES
            ]
            + [
                {
                    "id": "E04",
                    "role": "r",
                    "polarity": "lower_is_better",
                    "value_kind": "quantitative",
                    "pilot_use": "pillar_score",
                    "overlap_group": "energy_consumption",
                    "preferred_in_group": False,
                }
            ],
        }
    )
    units, warnings = pillar_units(roles.by_id(), registry, ("E", "S", "G"))
    ids_ = [u.indicator_id for u in units]
    assert "E04" not in ids_ and "E03" not in ids_  # membro não preferido não pontua
    assert any("E04" in w for w in warnings)
    w = unit_weights(units)
    # E: temas Energia (E02, E05), Clima (E16), Água (E22) -> 1/3 cada; dentro de Energia, 1/6 por unidade
    assert w["E02"] == pytest.approx(1 / 6) and w["E05"] == pytest.approx(1 / 6) and w["E16"] == pytest.approx(1 / 3)
    for p in "ESG":
        assert sum(v for k, v in w.items() if k[0] == p) == pytest.approx(1.0)


def test_pillar_threshold_and_renormalization():
    cfg = PilotConfig.model_validate(BASE_CONFIG)
    units = [Unit("u1", "X1", "E", "t1"), Unit("u2", "X2", "E", "t1"), Unit("u3", "X3", "E", "t2")]
    # pesos: X1 .25, X2 .25, X3 .5
    r = aggregate_pillar("E", units, {"X1": 80.0, "X2": None, "X3": 40.0}, set(), cfg)
    assert r.state == "scored" and r.weighted_coverage == pytest.approx(0.75)
    assert r.score == pytest.approx((0.25 * 80 + 0.5 * 40) / 0.75)
    assert r.missing_units == ["X2"]
    r = aggregate_pillar("E", units, {"X1": 80.0, "X2": 60.0, "X3": None}, set(), cfg)
    assert r.state == "scored" and r.weighted_coverage == pytest.approx(0.5)  # limiar inclusivo
    r = aggregate_pillar("E", units, {"X1": None, "X2": None, "X3": 70.0}, set(), cfg)
    assert r.state == "insufficient" and r.score is None  # 50% mas só 1 unidade
    r = aggregate_pillar("E", units, {"X1": 80.0, "X2": None, "X3": None}, set(), cfg)
    assert r.state == "insufficient" and r.score is None


def test_esg_policies():
    cfg = PilotConfig.model_validate(BASE_CONFIG)
    from seib.scoring.aggregate import PillarResult

    ok = {p: PillarResult(p, "scored", s, 1.0, 2, 2) for p, s in zip("ESG", [60.0, 40.0, 80.0])}
    r = esg_performance(ok, cfg.esg_performance.weights, "no_consolidation", ("E", "S", "G"))
    assert r.state == "consolidated" and r.score == pytest.approx(0.3 * 60 + 0.35 * 40 + 0.35 * 80)
    miss = dict(ok)
    miss["S"] = PillarResult("S", "insufficient", None, 0.2, 2, 1)
    r = esg_performance(miss, cfg.esg_performance.weights, "no_consolidation", ("E", "S", "G"))
    assert r.score is None and "pilar S" in r.reason
    r = esg_performance(miss, cfg.esg_performance.weights, "renormalize_flagged", ("E", "S", "G"))
    assert r.state == "consolidated_flagged" and r.flags
    assert r.score == pytest.approx((0.3 * 60 + 0.35 * 80) / 0.65)


# ============================================================================ motor (Silver sintético)
def test_end_to_end_scores_pillars_and_ranking(lab):
    _full_dataset(lab)
    res = lab.run()
    assert _ind(res, "E02", "a")["score"] == 100.0 and _ind(res, "E02", "e")["score"] == 0.0
    assert _ind(res, "E02", "a")["n_peers"] == 5
    assert _pil(res, "a", "E")["state"] == "scored"
    # E: temas Energia (E02, E05), Clima, Água; E05 sem linha -> cobertura = 1 - 1/6
    assert _pil(res, "a", "E")["weighted_coverage"] == pytest.approx(1 - 1 / 6)
    esg = _esg(res, "a")
    assert esg["esg_state"] == "consolidated" and esg["esg_score"] is not None
    rk = res.tables["rankings"].filter(pl.col("ranking") == "esg_performance")
    assert rk.height == 5 and sorted(rk["position"].to_list())[0] == 1
    assert any(c.startswith("sens_") for c in res.tables["esg_performance"].columns)


def test_missing_never_becomes_zero(lab):
    _full_dataset(lab)
    lab.row("E16", "e", "missing", exclusion_reason="não divulgado")
    # remove a linha use de E16/e criada por _full_dataset
    lab.rows = [
        r for r in lab.rows if not (r["indicator_id"] == "E16" and r["entity_id"] == "e" and r["status"] == "use")
    ]
    res = lab.run()
    row = _ind(res, "E16", "e")
    assert row["status"] == "missing" and row["score"] is None and row["value_num"] is None
    assert _pil(res, "e", "E")["missing_units"].count("E16") == 1
    # nenhum zero inventado: nota 0 só existe para quem tem valor
    zeros = res.tables["indicator_scores"].filter(pl.col("score") == 0.0)
    assert zeros["value_num"].null_count() == 0
    miss = res.tables["reference_missing"]
    assert miss.filter((pl.col("indicator_id") == "E16") & (pl.col("entity_id") == "e")).height == 1


def test_estimated_conflict_and_rejected_values_do_not_enter(lab):
    vals = dict(zip(REF, [10, 20, 30, 40, 50]))
    vids = {e: lab.add(e, "E02", v, unit="MWh/club") for e, v in vals.items() if e in "abc"}
    vids["d"] = lab.add("d", "E02", 40, unit="MWh/club", nature="estimated")
    vids["e"] = lab.add("e", "E02", 50, unit="MWh/club")
    other = lab.add("e", "E02", 55, unit="MWh/club", source="src2")
    lab.conflict(vids["e"], other)
    rej = lab.add("c", "E05", 30, unit="%")
    lab.reject(rej)
    for e, v in vids.items():
        lab.use("E02", e, v, unit="MWh/club")
    lab.use("E05", "c", rej, unit="%")
    res = lab.run()
    assert _ind(res, "E02", "d")["status"] == "excluded"
    assert "estimated" in _ind(res, "E02", "d")["exclusion_reason"]
    assert _ind(res, "E02", "e")["exclusion_reason"] == "valor_em_conflito"
    assert _ind(res, "E05", "c")["exclusion_reason"] == "linha_invalida_insumo_rejeitado"
    assert any("verificação rejeitada" in w for w in res.warnings)  # C-5: linha reportada como inválida
    # só 3 pares elegíveis < 4: ninguém recebe nota, mas o valor bruto é exibido
    a = _ind(res, "E02", "a")
    assert a["indicator_status"] == "insufficient_peers" and a["score"] is None and a["value_num"] == 10
    assert a["status"].startswith("value_shown_no_score")
    excl = res.tables["exclusions"]
    assert excl.filter(pl.col("indicator_id") == "E02").height == 2


def test_nonexistent_or_superseded_version_fails(lab):
    old = lab.add("a", "E02", 10, unit="MWh/club")
    lab.commit()
    lab.add("a", "E02", 11, unit="MWh/club", supersedes=old, seq=2)
    lab.use("E02", "a", old, unit="MWh/club")
    with pytest.raises(HarmonizedInputError, match="não vigente"):
        lab.run()
    lab.rows = []
    lab.use("E02", "a", "00000000-0000-0000-0000-000000000000")
    with pytest.raises(HarmonizedInputError, match="inexistente"):
        lab.run()


def test_positioned_entities_never_change_reference_scores(lab, tmp_path, registry):
    _full_dataset(lab)
    base = lab.run(persist=False)
    lab2 = Lab(tmp_path / "two", registry)
    _full_dataset(lab2)
    lab2.simple("E02", {"p": 25}, unit="MWh/club")
    lab2.simple("S02", {"p": 99}, unit="%")
    res = lab2.run(persist=False)
    for e in REF:
        assert _ind(res, "E02", e)["score"] == _ind(base, "E02", e)["score"]
    p = _ind(res, "E02", "p")
    assert p["membership"] == "positioned" and p["status"] == "positioned"
    assert p["score"] == pytest.approx(62.5)
    assert _ind(res, "S02", "p")["score"] == 0.0  # pior que todos: limitado a 0


def test_all_tied_indicator_withdrawn_from_exercise(lab):
    _full_dataset(lab)
    lab.simple("E05", {e: 100.0 for e in REF}, unit="%")
    res = lab.run(persist=False)
    assert _ind(res, "E05", "a")["indicator_status"] == "withdrawn_all_tied"
    pil = _pil(res, "a", "E")
    assert pil["withdrawn_units"] == "E05"
    # C-1 (auditoria): o retirado não dá nota nem cobertura, mas o peso continua na base
    assert pil["weighted_coverage"] == pytest.approx(1 - 1 / 6)


def test_transforms_and_fixed_map_in_engine(lab):
    _full_dataset(lab)
    lab.simple("S06", dict(zip(REF, [-5.0, 3.0, 1.0, -2.0, 10.0])), unit="%")
    lab.simple("S08", dict(zip(REF, [20.0, 40.0, 55.0, 70.0, 10.0])), unit="%")
    for e, cat in zip(REF, ["separated", "combined", "separated", "separated", "separated"]):
        vid = lab.add(e, "G07", vtype="boolean", vbool=cat == "separated")
        lab.use("G07", e, vid, derivation="fixed_map", mapped_category=cat)
    res = lab.run(persist=False)
    assert _ind(res, "S06", "c")["score"] == 100.0 and _ind(res, "S06", "c")["transform"] == "abs"
    assert _ind(res, "S08", "c")["score"] == _ind(res, "S08", "d")["score"]
    assert _ind(res, "G07", "b")["score"] == 0.0 and _ind(res, "G07", "a")["score"] == 100.0


def test_cap_requires_percent_unit(lab):
    lab.simple("S08", dict(zip(REF, [0.2, 0.4, 0.5, 0.6, 0.1])), unit="ratio")
    res = lab.run(persist=False)
    assert _ind(res, "S08", "a")["status"] == "excluded"
    assert "unidade_incompativel" in _ind(res, "S08", "a")["exclusion_reason"]


def test_pillar_below_threshold_is_insufficient_without_number(lab):
    _full_dataset(lab, with_g=False)
    lab.simple("G01", dict(zip(REF, [20, 40, 60, 80, 100])), unit="%")  # 1 unidade de 4 em G
    res = lab.run(persist=False)
    g = _pil(res, "a", "G")
    assert g["state"] == "insufficient" and g["score"] is None
    esg = _esg(res, "a")
    assert esg["esg_state"] == "not_consolidated" and esg["esg_score"] is None
    assert "pilar G" in esg["esg_reason"]
    assert res.tables["rankings"].filter(pl.col("ranking") == "esg_performance").height == 0
    # o pilar com nota continua no seu ranking próprio
    assert res.tables["rankings"].filter(pl.col("ranking") == "pillar_E").height == 5


def test_missing_pillar_policy_is_configurable(lab):
    _full_dataset(lab, with_g=False)
    lab.config["esg_performance"]["missing_pillar_policy"] = "renormalize_flagged"
    res = lab.run(persist=False)
    esg = _esg(res, "a")
    assert esg["esg_state"] == "consolidated_flagged" and "renormalizado" in esg["esg_flags"]


def test_ddq_is_separate_and_never_multiplies_performance(lab, tmp_path, registry):
    _full_dataset(lab)
    base = lab.run(persist=False)
    lab2 = Lab(tmp_path / "ddq", registry)
    _full_dataset(lab2)
    for e in REF:
        vid = lab2.add(e, "G22", vtype="categorical", vtext="limited")
        lab2.use("G22", e, vid, mapped_category="none" if e == "a" else "reasonable")
        vid = lab2.add(e, "G21", vtype="boolean", vbool=True, published=date(2026, 3, 1))
        lab2.use("G21", e, vid)
    res = lab2.run(persist=False)
    for e in REF:
        assert _esg(res, e)["esg_score"] == _esg(base, e)["esg_score"]
        assert _esg(res, e)["ddq_multiplies_performance"] is False
    d = res.tables["ddq"].filter(pl.col("entity_id") == "a").row(0, named=True)
    assert d["A_assurance"] == 0.0 and d["T_timeliness"] == 100.0  # 60 dias após o fim do exercício
    assert d["K_state"] == "not_assessed" and "K" in d["flags"] and d["ddq_score"] is not None
    assert "multiplies_performance" in res.tables["ddq"].columns
    assert d["evidence_class_distribution"].startswith("A:0;B:")


def test_fms_ims_not_assessed_and_label_and_version_everywhere(lab):
    _full_dataset(lab)
    res = lab.run(persist=False)
    esg = _esg(res, "a")
    assert esg["FMS_state"] == "not_assessed" and esg["IMS_state"] == "not_assessed"
    st = res.tables["outputs_status"]
    assert st.filter(pl.col("output").is_in(["FMS", "IMS"]))["state"].to_list() == ["not_assessed"] * 2
    for name, df in res.tables.items():
        assert {"label", "config_version", "config_sha256", "harmonized_sha256"} <= set(df.columns), name
        if df.height:
            assert df["label"].unique().to_list() == [BASE_CONFIG["label"]], name


def test_deterministic_and_config_change_is_reproducible(lab):
    _full_dataset(lab)
    r1 = lab.run(persist=False)
    r2 = lab.run(persist=False)
    for name in r1.tables:
        assert r1.tables[name].equals(r2.tables[name]), name
    lab.config["esg_performance"]["weights"] = {"E": 0.6, "S": 0.2, "G": 0.2}
    lab.config["version"] = "0.1.1"
    r3 = lab.run(persist=False)
    assert _esg(r3, "a")["esg_score"] != _esg(r1, "a")["esg_score"]
    assert _esg(r3, "a")["config_sha256"] != _esg(r1, "a")["config_sha256"]
    r4 = lab.run(persist=False)
    assert r3.tables["esg_performance"].equals(r4.tables["esg_performance"])


def test_comparison_groups_and_empty_b3_group(lab):
    _full_dataset(lab)
    res = lab.run(persist=False)
    g = res.tables["groups"]
    b3 = g.filter(pl.col("group_id") == "b3_adjusted").row(0, named=True)
    assert b3["state"] == "group_without_entities"
    assert res.tables["indicator_scores"].filter(pl.col("group_id") == "b3_adjusted").height == 0
    assert set(res.tables["indicator_scores"]["group_id"].unique()) == {"core"}


def test_b3_group_with_entities_uses_only_social_and_governance(lab, tmp_path):
    lab.config["comparison_groups"]["b3_adjusted"]["reference_peer_groups"] = ["extended"]
    lab.registry = Registry(
        indicators=lab.registry.indicators,
        entities=tuple([_entity(e) for e in [*REF, "p"]] + [_entity(f"r{i}", "extended") for i in range(4)]),
    )
    _full_dataset(lab)
    lab.simple("G01", {f"r{i}": 10.0 * i for i in range(4)}, unit="%")
    res = lab.run(persist=False)
    b3 = res.tables["indicator_scores"].filter(pl.col("group_id") == "b3_adjusted")
    assert b3.height and set(b3["pillar"].unique()) <= {"S", "G"}
    # notas de um grupo não se misturam com as do outro
    assert _ind(res, "G01", "a", group="b3_adjusted")["n_peers"] == 5
    assert _ind(res, "G01", "a", group="core")["n_peers"] == 5
    assert _pil(res, "a", "E", group="b3_adjusted")["state"] == "not_applicable"


def test_comparability_guards(lab):
    # perímetro unstated, perímetros divergentes num/den, exercício defasado (flag e exclusão), unidade divergente
    e1 = lab.add("a", "E01", 100, unit="MWh", perimeter="unstated")
    c1 = lab.add("a", "S01", 10, unit="clubs", perimeter="unstated", ptype="instant")
    lab.use("E02", "a", e1, dens=[c1], unit="MWh/club")
    e2 = lab.add("b", "E01", 100, unit="MWh", perimeter="owned_ops")
    c2 = lab.add("b", "S01", 10, unit="clubs", perimeter="group", ptype="instant")
    lab.use("E02", "b", e2, dens=[c2], unit="MWh/club")
    v = lab.add("c", "E02", 7, unit="MWh/club", pend=date(2025, 6, 30))
    lab.use("E02", "c", v, unit="MWh/club")
    v = lab.add("d", "E02", 7, unit="MWh/club", pend=date(2025, 3, 31))
    lab.use("E02", "d", v, unit="MWh/club")
    res = lab.run(persist=False)
    assert _ind(res, "E02", "a")["exclusion_reason"].startswith("perimetro_excluido")
    assert _ind(res, "E02", "b")["exclusion_reason"] == "perimetro_numerador_difere_do_denominador"
    assert "exercicio defasado: 6 meses" in _ind(res, "E02", "c")["flags"]
    assert _ind(res, "E02", "d")["exclusion_reason"].startswith("exercicio_defasado_excluido")


def test_unit_mismatch_blocks_indicator(lab):
    lab.simple("E22", {"a": 1, "b": 2}, unit="m3/club")
    lab.simple("E22", {"c": 3, "d": 4, "e": 5}, unit="m3/member")
    res = lab.run(persist=False)
    a = _ind(res, "E22", "a")
    assert a["indicator_status"] == "inconsistent_units" and a["score"] is None
    assert res.tables["exclusions"].filter(pl.col("stage") == "engine_indicator_level").height == 5


def test_derivations_live_in_gold_with_lineage_and_never_in_silver(lab):
    # B-2 (auditoria 2026-11-17): derivações da tabela harmonizada vivem em Gold, não em Silver
    for e, (num, den) in zip(REF, [(100, 10), (200, 10), (300, 10), (400, 10), (500, 10)]):
        n = lab.add(e, "E01", num, unit="MWh")
        d = lab.add(e, "S01", den, unit="clubs", ptype="instant")
        lab.use("E02", e, n, dens=[d], unit="MWh/club")
    lab.commit()
    commits_before = len(lab.store.commits())
    res = lab.run()
    assert len(lab.store.commits()) == commits_before  # nada gravado em Silver
    a = _ind(res, "E02", "a")
    assert a["value_num"] == pytest.approx(10.0) and a["nature"] == "calculated"
    ders = res.tables["derivations"]
    assert ders.height == 5 and sorted(ders["value"].to_list()) == pytest.approx([10, 20, 30, 40, 50])
    assert a["derived_version_id"] in set(ders["derivation_id"].to_list())
    lin = res.tables["derivation_inputs"]
    assert lin.height == 10 and set(lin["role"]) == {"numerator", "denominator"}
    allv = all_versions(lab.store, lab.registry)
    assert set(lin["input_version_id"]) <= set(allv["version_id"])
    res2 = lab.run()
    assert res2.tables["derivations"].equals(res.tables["derivations"])  # determinístico
    assert all_versions(lab.store, lab.registry).filter(pl.col("nature") == "calculated").height == 0


def test_derived_inherits_worst_verification(lab):
    from seib.pipeline.verification import record_verification

    for e in REF:
        n = lab.add(e, "E01", 100, unit="MWh")
        d = lab.add(e, "S01", 10, unit="clubs", ptype="instant")
        lab.use("E02", e, n, dens=[d], unit="MWh/club")
    lab.commit()
    rows = {r["entity_id"]: r for r in lab.rows}
    record_verification(
        lab.store,
        version_id=rows["a"]["numerator_version_ids"][0],
        outcome="confirmed",
        method="human_vs_document",
        verifier="revisor",
        verifier_type="human",
    )
    for v in (rows["b"]["numerator_version_ids"][0], rows["b"]["denominator_version_ids"][0]):
        record_verification(
            lab.store,
            version_id=v,
            outcome="confirmed",
            method="human_vs_document",
            verifier="revisor",
            verifier_type="human",
        )
    res = lab.run()
    assert _ind(res, "E02", "a")["verification"] == "unverified"  # 1 confirmado + 1 não verificado
    assert _ind(res, "E02", "b")["verification"] == "confirmed"


def test_declared_unit_must_be_canonical(lab):
    n = lab.add("a", "E11", 100, unit="tCO2e")
    lab.use("E16", "a", n, derivation="sum", unit="kgCO2e")  # a normalização converteria de novo
    res = lab.run(persist=False)
    excl = res.tables["exclusions"]
    assert excl.filter(pl.col("reason").str.starts_with("unidade_declarada_nao_canonica")).height == 1


def test_risk_panel_alerts_and_controversy_counts(lab):
    _full_dataset(lab)
    v = lab.add("a", "S15", 1, unit="count")
    lab.use("S15", "a", v, unit="count")
    v = lab.add("b", "G19", vtype="categorical", vtext="qualified opinion")
    lab.use("G19", "b", v)
    lab.add("c", "S15", 0, unit="count")  # sem linha harmonizada: exibido como não harmonizado
    (lab.root / "events.jsonl").write_text(
        "\n".join(
            json.dumps(x)
            for x in [
                {"event_id": "1", "entity_id": "a", "event_type": "consumer", "evidence_status": "confirmed"},
                {"event_id": "2", "entity_id": "a", "event_type": "consumer", "evidence_status": "confirmed"},
                {"event_id": "3", "entity_id": "b", "event_type": "labor", "evidence_status": "alleged"},
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    res = lab.run(persist=False)
    risk = res.tables["risk_panel"]
    assert set(risk["overall_state"].unique().to_list()) == {engine.OVERALL_RISK_STATE}
    a = risk.filter((pl.col("entity_id") == "a") & (pl.col("indicator_id") == "S15")).row(0, named=True)
    assert a["critical_alert"] and a["source"] == "harmonized"
    assert risk.filter((pl.col("entity_id") == "b") & (pl.col("indicator_id") == "G19"))[
        "critical_alert"
    ].to_list() == [True]
    c = risk.filter((pl.col("entity_id") == "c") & (pl.col("indicator_id") == "S15")).row(0, named=True)
    assert c["source"] == "silver_current_unharmonized" and not c["critical_alert"]
    assert "S15" in _esg(res, "a")["critical_alerts"]
    cc = res.tables["controversy_counts"]
    row = cc.filter((pl.col("entity_id") == "a") & (pl.col("group_id") == "core")).row(0, named=True)
    assert row["n_events"] == 2 and "NÃO comparável" in row["comparability"]


def test_outputs_written_with_label_caveat_and_csv(lab, tmp_path):
    _full_dataset(lab)
    res = lab.run(persist=False)
    out = report.write(res, lab.paths.gold, tmp_path / "exports")
    gold = Path(out["gold_dir"])
    assert gold.name == "0.1.0" and (gold / "indicator_scores.parquet").is_file()
    for name in (
        "indicator_scores",
        "pillar_scores",
        "esg_performance",
        "rankings",
        "ddq",
        "risk_panel",
        "coverage",
        "exclusions",
        "reference_missing",
    ):
        assert (tmp_path / "exports" / f"{name}.csv").is_file()
    md = (tmp_path / "exports" / "RANKING_PRELIMINAR.md").read_text(encoding="utf-8")
    assert md.startswith(f"# {BASE_CONFIG['label']}")
    assert "não é nível absoluto" in md and "## Limitações" in md
    assert md.index("Limitações") < md.index("Grupo `core`")
    assert "Grupo sem entidades" in md


def test_cli_smoke(lab, tmp_path, capsys, monkeypatch):
    from seib.scoring import cli

    _full_dataset(lab)
    lab.commit()
    lab.write()
    rc = cli.main(
        [
            "--config",
            str(lab.root / "pilot.yaml"),
            "--harmonized",
            str(lab.root / "harmonized.yaml"),
            "--data-dir",
            str(lab.paths.data_root),
            "--export-dir",
            str(tmp_path / "exp"),
        ]
    )
    out = capsys.readouterr()
    assert rc == 0, out.err
    assert (tmp_path / "exp" / "RANKING_PRELIMINAR.md").is_file()
    rc = cli.main(
        [
            "--config",
            str(lab.root / "pilot.yaml"),
            "--harmonized",
            str(tmp_path / "nao-existe.yaml"),
            "--data-dir",
            str(lab.paths.data_root),
            "--export-dir",
            str(tmp_path / "exp"),
        ]
    )
    assert rc == 2


# ============================================================================ adendos do architect
def test_scenarios_run_beside_official_and_never_replace_it(lab, tmp_path):
    lab.simple("E02", dict(zip("abc", [10, 20, 30])), unit="MWh/club")  # 3 pares < 4
    lab.config["scenarios"] = {
        "exploratory_min3": {
            "label": "EXPLORATÓRIO — mínimo de 3 pares",
            "overrides": {"normalization": {"min_peers": 3}},
        }
    }
    res = lab.run(persist=False)
    assert _ind(res, "E02", "a")["score"] is None  # oficial intacto
    label, st = res.scenarios["exploratory_min3"]
    row = (
        st["indicator_scores"]
        .filter((pl.col("indicator_id") == "E02") & (pl.col("entity_id") == "a") & (pl.col("group_id") == "core"))
        .row(0, named=True)
    )
    assert row["score"] == 100.0 and row["scenario_id"] == "exploratory_min3"
    assert "CENÁRIO NÃO OFICIAL" in row["label"] and set(res.tables["indicator_scores"]["scenario_id"]) == {"official"}
    out = report.write(res, lab.paths.gold, tmp_path / "exp")
    assert (Path(out["gold_dir"]) / "scenarios" / "exploratory_min3" / "indicator_scores.parquet").is_file()
    md = (tmp_path / "exp" / "RANKING_PRELIMINAR.md").read_text(encoding="utf-8")
    assert md.index("## Grupo `core`") < md.index("CENÁRIO NÃO OFICIAL")


def test_instant_snapshot_attributed_to_previous_year_with_flag(lab):
    lab.config["comparability"]["instant_snapshot_attribution"] = {
        "max_months_after_fiscal_year_end": 6,
        "flag": "data-base posterior ao exercício",
    }
    v = lab.add("a", "G01", 60, unit="%", ptype="instant", pend=date(2026, 4, 30))
    lab.use("G01", "a", v, year=2025, unit="%")
    v = lab.add("b", "G01", 60, unit="%", ptype="instant", pend=date(2026, 9, 30))
    lab.use("G01", "b", v, year=2025, unit="%")
    res = lab.run(persist=False)
    assert "data-base posterior ao exercício" in _ind(res, "G01", "a")["flags"]
    assert _ind(res, "G01", "b")["exclusion_reason"].startswith("exercicio_divergente")


def test_fixed_map_on_quantitative_indicator_becomes_value(lab):
    lab.config["normalization"]["fixed_maps"]["G05"] = {"full_attendance": 100}
    lab.simple("G05", dict(zip("abc", [80.0, 90.0, 95.0])), unit="%")
    v = lab.add("d", "G05", vtype="text", vtext="todos presentes")
    lab.use("G05", "d", v, derivation="fixed_map", mapped_category="full_attendance")
    res = lab.run(persist=False)
    d = _ind(res, "G05", "d")
    assert d["value_num"] == 100.0 and d["score"] == 100.0 and "mapa fixo" in d["flags"]
    assert _ind(res, "G05", "a")["indicator_status"] == "scored"


def test_percent_of_count_with_numerator_inside_total(lab):
    for e in REF:
        f = lab.add(e, "S07", 30, unit="headcount", perimeter="partial:lider|f", ptype="instant")
        m = lab.add(e, "S07", 70, unit="headcount", perimeter="partial:lider|m", ptype="instant")
        lab.use("S08", e, [f], dens=[f, m], derivation="percent_of_count", unit="%")
    res = lab.run()
    a = _ind(res, "S08", "a")
    assert a["value_num"] == pytest.approx(30.0) and a["perimeter"] == "partial:lider"
    assert res.tables["derivation_inputs"].height == 10  # numerador registrado uma vez
    f = lab.add("a", "S07", 1, unit="headcount", perimeter="partial:conselho|f", ptype="instant", seq=9)
    lab.rows = [r for r in lab.rows if r["entity_id"] != "a"]
    lab.use(
        "S08", "a", [f], dens=[f, lab.rows[0]["denominator_version_ids"][1]], derivation="percent_of_count", unit="%"
    )
    res = lab.run(persist=False)
    assert _ind(res, "S08", "a")["exclusion_reason"].startswith("recortes_divergentes")


def test_b3_group_from_fre_rules_partial_governance_without_esg(lab, tmp_path):
    from seib.scoring.b3_rules import load_rules

    b3 = [f"r{i}" for i in range(4)]
    lab.registry = Registry(
        indicators=lab.registry.indicators,
        entities=tuple([_entity(e) for e in [*REF, "p"]] + [_entity(e, "b3_adjusted") for e in b3]),
    )
    lab.config["comparison_groups"]["b3_adjusted"]["include_focal"] = ["a"]
    lab.config["comparability"]["instant_snapshot_attribution"] = {
        "max_months_after_fiscal_year_end": 6,
        "flag": "data-base posterior ao exercício",
    }
    snap = date(2026, 5, 10)  # fotografia do FRE -> exercício 2025
    for i, e in enumerate(["a", *b3]):
        for g, n in (("Feminino", i + 1), ("Masculino", 6 - i)):
            lab.add(
                e,
                "G03",
                n,
                unit="membros",
                ptype="instant",
                pend=snap,
                source="cvm-fre",
                perimeter=f"partial:Conselho de Administração - Efetivos|genero={g}",
            )
        for c, n in (
            ("27 - Conselho de Adm. Independente (Efetivo)", i + 1),
            ("22 - Conselho de Administração (Efetivo)", 4),
            ("23 - Conselho de Administração (Suplente)", 3),
        ):
            lab.add(
                e,
                "G01",
                n,
                unit="membros",
                ptype="instant",
                pend=snap,
                source="cvm-fre",
                perimeter=f"partial:Conselho de Administração|cargo={c}",
            )
        sr = 90 if e == "r3" else 1
        for g, n in (("Feminino", 10 + i), ("Masculino", 10), ("Sem resposta", sr)):
            lab.add(
                e,
                "S08",
                n,
                unit="headcount",
                ptype="instant",
                pend=date(2025, 12, 31),
                source="cvm-fre",
                perimeter=f"partial:Liderança|genero={g}",
            )
        if e != "r0":
            lab.add(
                e,
                "G07",
                vtype="categorical",
                vtext="Presidente do CA e Diretor Presidente são pessoas distintas",
                ptype="instant",
                pend=snap,
                source="cvm-fre",
            )
    _full_dataset(lab)
    rules, rid = load_rules(ROOT / "config/scoring/b3_fre_rules_v0.1.yaml")
    if lab.ver:
        lab.commit()
    res = engine.run(
        lab.paths,
        lab.registry,
        lab.bundle(),
        persist_derivations=False,
        controversies_path=tmp_path / "none.jsonl",
        b3_rules=(rules, rid),
    )
    g = "b3_adjusted"
    r0 = _ind(res, "G01", "r0", group=g)
    assert r0["value_num"] == pytest.approx(100 * 2 / 6)  # 2 independentes / 6 efetivos (suplentes fora)
    assert _ind(res, "G03", "r1", group=g)["value_num"] == pytest.approx(100 * 3 / 7)
    s8 = _ind(res, "S08", "r3", group=g)
    assert s8["value_num"] == pytest.approx(100 * 14 / 24) and "ENTIDADE MARCADA" in s8["flags"]
    assert _ind(res, "G07", "r0", group=g)["status"] == "missing"  # ausência não vira 'combined'
    assert "data-base posterior" in r0["flags"]
    pil = res.tables["pillar_scores"].filter(pl.col("group_id") == g)
    assert set(pil.filter(pl.col("entity_id") == "r1")["pillar"]) == {"E", "S", "G_partial"}
    assert pil.filter(pl.col("pillar") == "G_partial")["state"].to_list().count("scored") == 5
    esg = _esg(res, "r1", group=g)
    assert esg["esg_state"] == "not_computed" and esg["esg_score"] is None
    rk = res.tables["rankings"].filter(pl.col("group_id") == g)
    assert set(rk["ranking"]) == {"pillar_G_partial"}
    # Smart Fit-equivalente ('a') no grupo core continua usando a tabela oficial
    assert _ind(res, "G01", "a", group="core")["value_num"] == 20


# ============================================================================ ciclo de correção (bases, FRE, dry-run)
def test_neutral_collection_bases_compare(lab):
    for e, v, b in zip(REF, [30, 40, 50, 60, 70], ["count", "pct", "independent_directors_count", "na", "component:x"]):
        vid = lab.add(e, "S02", v, unit="%", basis=b)
        lab.use("S02", e, vid, unit="%")
    res = lab.run(persist=False)
    assert _ind(res, "S02", "a")["indicator_status"] == "scored" and _ind(res, "S02", "a")["measurement_basis"] is None


def test_location_vs_market_based_do_not_compare(lab):
    for e, v, b in zip(REF, [5, 4, 3, 2, 1], ["location_based"] * 2 + ["market_based"] * 3):
        vid = lab.add(e, "E16", v, unit="tCO2e/member", basis=b)
        lab.use("E16", e, vid, unit="tCO2e/member")
    res = lab.run(persist=False)
    a = _ind(res, "E16", "a")
    assert a["indicator_status"] == "incompatible_basis" and a["score"] is None
    assert a["measurement_basis"] == "location_based"


def test_sum_of_categories_with_distinct_neutral_bases(lab):
    for e in REF:
        s1 = lab.add(e, "E11", 10, unit="tCO2e", basis="component:scope1")
        s2 = lab.add(e, "E11", 5, unit="tCO2e", basis="component:scope2_location")
        lab.use("E16", e, [s1, s2], derivation="sum", unit="tCO2e")
    bad1 = lab.add("p", "E11", 10, unit="tCO2e", basis="location_based")
    bad2 = lab.add("p", "E11", 5, unit="tCO2e", basis="market_based")
    lab.use("E16", "p", [bad1, bad2], derivation="sum", unit="tCO2e")
    res = lab.run(persist=False)
    assert _ind(res, "E16", "a")["value_num"] == pytest.approx(15.0)
    assert _ind(res, "E16", "p")["exclusion_reason"].startswith("linha_invalida_bases_de_medicao_divergentes")
    assert any("linha inválida" in w for w in res.warnings)


def test_b3_year_from_fre_reference_year_latest_version_wins(lab, tmp_path):
    from seib.scoring.b3_rules import load_rules

    b3 = [f"r{i}" for i in range(4)]
    lab.registry = Registry(
        indicators=lab.registry.indicators,
        entities=tuple([_entity(e) for e in [*REF, "p"]] + [_entity(e, "b3_adjusted") for e in b3]),
    )
    for i, e in enumerate(["a", *b3]):
        for ver, pe, fem in ((3, date(2025, 5, 20), 1), (5, date(2025, 10, 2), 2 + i)):
            for g, n in (("Feminino", fem), ("Masculino", 5)):
                lab.add(
                    e,
                    "G03",
                    n,
                    unit="membros",
                    ptype="instant",
                    pend=pe,
                    source="cvm-fre",
                    perimeter=f"partial:Conselho de Administração - Efetivos|genero={g}",
                    flags=[f"FRE ano-ref 2025 versão {ver} recebida em {pe}"],
                )
    _full_dataset(lab)
    rules, rid = load_rules(ROOT / "config/scoring/b3_fre_rules_v0.1.yaml")
    lab.commit()
    res = engine.run(
        lab.paths,
        lab.registry,
        lab.bundle(),
        persist_derivations=False,
        controversies_path=tmp_path / "none.jsonl",
        b3_rules=(rules, rid),
    )
    row = _ind(res, "G03", "r1", group="b3_adjusted", year=2024)  # ano-ref 2025 -> exercício 2024
    assert row["value_num"] == pytest.approx(100 * 4 / 9)  # versão 5 (mais recente)
    assert "ano de referência do FRE (2025, versão 5)" in row["flags"]
    assert row["status"] == "scored"


def test_no_silver_dry_run_subfolder(lab, tmp_path):
    _full_dataset(lab)
    res = lab.run(persist=False)
    out = report.write(res, lab.paths.gold, tmp_path / "exp", subdir="dry-run")
    assert Path(out["gold_dir"]).parent.name == "dry-run"
    assert (tmp_path / "exp" / "dry-run" / "RANKING_PRELIMINAR.md").is_file()
    assert not (tmp_path / "exp" / "RANKING_PRELIMINAR.md").exists()


def test_markdown_opens_with_one_page_summary(lab, tmp_path):
    _full_dataset(lab)
    res = lab.run(persist=False)
    report.write(res, lab.paths.gold, tmp_path / "exp")
    md = (tmp_path / "exp" / "RANKING_PRELIMINAR.md").read_text(encoding="utf-8")
    assert md.index("## RESUMO") < md.index("## Limitações")
    assert "Exercício mais recente com dados: **2025**" in md
    assert "O que falta para cada pilar fechar" in md and "Consolidação ESG Performance: sim" in md


# ============================================================================ pós-auditoria (C-1, B-1, C-4)
def test_c1_fixed_map_all_tied_is_dropped_and_not_counted(lab):
    lab.config["normalization"]["drop_if_all_tied_applies_to_fixed_maps"] = True
    _full_dataset(lab, with_g=False)
    lab.simple("G01", dict(zip(REF, [20, 40, 60, 80, 100])), unit="%")
    for e in REF[:4]:
        vid = lab.add(e, "G07", vtype="boolean", vbool=True)
        lab.use("G07", e, vid, derivation="fixed_map", mapped_category="separated")
    res = lab.run()
    g7 = _ind(res, "G07", "a")
    assert g7["indicator_status"] == "dropped_all_tied" and g7["score"] is None and g7["category"] == "separated"
    g = _pil(res, "a", "G")
    assert g["withdrawn_units"] == "G07" and g["state"] == "insufficient"  # só G01 sobra (1 unidade)
    lab.config["normalization"]["drop_if_all_tied_applies_to_fixed_maps"] = False
    assert _ind(lab.run(), "G07", "a")["score"] == 100.0  # comportamento anterior só com a chave desligada


def test_b1_board_by_delivery_window_and_s08_by_reference_year(lab, tmp_path):
    from seib.scoring.b3_rules import load_rules

    b3 = [f"r{i}" for i in range(4)]
    lab.registry = Registry(
        indicators=lab.registry.indicators,
        entities=tuple([_entity(e) for e in [*REF, "p"]] + [_entity(e, "b3_adjusted") for e in b3]),
    )
    lab.config["comparison_groups"]["b3_adjusted"]["board_snapshot_rule"] = {
        "max_months_after_fiscal_year_end": 6,
        "pick": "latest_within_window",
    }
    for i, e in enumerate(["a", *b3]):
        # ano-ref 2025: entrega em mai/2025 (-> 2024), set/2025 e mai/2026 (-> 2025; vale a de mai/2026)
        for d, fem in ((date(2025, 5, 20), 1), (date(2025, 9, 10), 2), (date(2026, 5, 15), 3 + i)):
            for g, n in (("Feminino", fem), ("Masculino", 5)):
                lab.add(
                    e,
                    "G03",
                    n,
                    unit="membros",
                    ptype="instant",
                    pend=d,
                    source="cvm-fre",
                    perimeter=f"partial:Conselho de Administração - Efetivos|genero={g}",
                    flags=[f"FRE ano-ref 2025 versão {d.month} recebida em {d}"],
                )
        if e != "r3":
            for g, n in (("Feminino", 10 + i), ("Masculino", 10)):
                lab.add(
                    e,
                    "S08",
                    n,
                    unit="headcount",
                    ptype="instant",
                    pend=date(2024, 12, 31),
                    source="cvm-fre",
                    perimeter=f"partial:Liderança|genero={g}",
                    flags=["FRE ano-ref 2025 versão 3 recebida em 2025-05-20"],
                )
    # sem data de entrega -> sem valor, com aviso
    lab.add(
        "r3",
        "G01",
        2,
        unit="membros",
        ptype="instant",
        pend=date(2026, 5, 1),
        source="cvm-fre",
        perimeter="partial:Conselho de Administração|cargo=27 - Conselho de Adm. Independente (Efetivo)",
    )
    _full_dataset(lab)
    lab.commit()
    rules, rid = load_rules(ROOT / "config/scoring/b3_fre_rules_v0.1.yaml")
    res = engine.run(
        lab.paths, lab.registry, lab.bundle(), controversies_path=tmp_path / "x.jsonl", b3_rules=(rules, rid)
    )
    g = "b3_adjusted"
    assert _ind(res, "G03", "r1", group=g, year=2025)["value_num"] == pytest.approx(100 * 5 / 10)  # r1 = índice 2
    assert _ind(res, "G03", "r1", group=g, year=2024)["value_num"] == pytest.approx(100 * 1 / 6)
    assert "entregue em 2026-05-15" in _ind(res, "G03", "r1", group=g, year=2025)["flags"]
    assert _ind(res, "S08", "r1", group=g, year=2024)["value_num"] == pytest.approx(100 * 12 / 22)
    assert any("data de entrega do FRE indisponível" in w for w in res.warnings)
    esg = _esg(res, "r1", group=g, year=2025)
    assert esg["G_state"] == "not_computed" and esg["G_score"] is None
    assert esg["G_partial_label"] == "Governança (conselho) — parcial"


def test_c4_outputs_status_only_computed_with_scores(lab):
    lab.simple("E02", dict(zip(REF, [10, 20, 30, 40, 50])), unit="MWh/club")  # 1 unidade: E insuficiente
    res = lab.run()
    st = {(r["group_id"], r["output"]): r for r in res.tables["outputs_status"].iter_rows(named=True)}
    assert st[("core", "Environmental")]["state"].startswith("no_score")
    assert st[("core", "ESG Performance")]["state"].startswith("no_score")
    assert st[("core", "FMS")]["state"] == "not_assessed"
    assert st[("b3_adjusted", "todas")]["state"] == "group_without_entities"
