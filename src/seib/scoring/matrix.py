"""Matriz quantitativa do Ciclo 2 (entregável principal) e `dashboard_data.json`.

Construída DEPOIS do scoring, a partir do mesmo resultado (`ScoringResult`): tabela
harmonizada resolvida, valores vigentes de Silver, Coverage Matrix e notas por indicador.
Nada é recalculado nem imputado aqui; o módulo só organiza e expõe a proveniência.

Tabelas (Parquet em `data/gold/matrix/<versão da configuração>/`; CSV, um único `.xlsx` e
o JSON no diretório de exportação, padrão `exports/ciclo2/`):

    indicator_matrix_long               indicador (120 + proxies) × entidade (universo principal
                                        + referência complementar) × exercício; uma linha por
                                        célula harmonizada ou por observação vigente publicada
                                        (`is_harmonized = false`), ou uma linha de ausência
    indicator_matrix_long_complementary o mesmo para as demais redes posicionadas
    indicator_matrix_long_b3            grupo B3 (nunca cruzado com o de academias)
    indicator_matrix_wide_<exercício>   indicadores × seis empresas (valor harmonizado ou
                                        categoria de ausência) + pares, publicação e unidade
    coverage_matrix_six                 cobertura (cinco estados) independente do desempenho
    evidence_index                      uma linha por `version_id` citado
    absence_summary / publication_summary   contagens

Schema do JSON: `docs/phase-2/12_MATRIX_AND_DASHBOARD_DATA.md`.
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

import polars as pl

from seib.pipeline.ids import utcnow
from seib.pipeline.paths import Paths
from seib.pipeline.storage import SilverStore, write_atomic_csv, write_atomic_parquet
from seib.registry.loader import Registry
from seib.scoring import ENGINE_VERSION, absence
from seib.scoring.inputs import COMPANY_ESTIMATE_FLAG, is_company_estimate

DASHBOARD_SCHEMA_VERSION = "1.3.0"  # 1.1: campos aditivos da v0.4 (v04, pending_user_approval, b3.pillars);
# 1.2: aditivos do Ciclo 2.1 em `b3` (entities, indicators, values);
# 1.3: aditivos do motor 0.8 (método v0.3): chave `method_v03` e campos de nível/cobertura/confiança em
# `pillars`. Só com method_v03 ligado; com o método desligado o JSON sai como 1.2.0, sem mudança.
DASHBOARD_SCHEMA_VERSION_V07 = "1.2.0"
N_YEARS = 5
SIX_LABEL = "universo principal"

LONG_COLUMNS = {
    "indicator_id": pl.String,
    "is_proxy": pl.Boolean,
    "proxy_of": pl.String,
    "entity_id": pl.String,
    "universe_role": pl.String,
    "fiscal_year": pl.Int64,
    "year_basis": pl.String,
    "period_label": pl.String,
    "year_status": pl.String,
    "pillar": pl.String,
    "theme": pl.String,
    "indicator_class": pl.String,
    "scoring_eligibility": pl.String,
    "comparison_type": pl.String,
    "normalization_form": pl.String,
    "is_harmonized": pl.Boolean,
    "harmonized_status": pl.String,
    "value_raw": pl.String,
    "unit_reported": pl.String,
    "scale_reported": pl.String,
    "currency_reported": pl.String,
    "value_normalized": pl.Float64,
    "value_category": pl.String,
    "unit_normalized": pl.String,
    "target_unit": pl.String,
    "nature": pl.String,
    "input_natures": pl.String,
    "verification_status": pl.String,
    "evidence_class": pl.String,
    "perimeter": pl.String,
    "basis": pl.String,
    "measurement_basis": pl.String,
    "period_end": pl.String,
    "comparability_flags": pl.String,
    "source_id": pl.String,
    "document_id": pl.String,
    "document_title": pl.String,
    "page": pl.String,
    "section_or_table": pl.String,
    "evidence_excerpt": pl.String,
    "version_ids": pl.String,
    "derivation": pl.String,
    "derivation_formula": pl.String,
    "derivation_inputs": pl.String,
    "derived_id": pl.String,
    "coverage_status": pl.String,
    "absence_category": pl.String,
    "absence_note": pl.String,
    "publication_state": pl.String,
    "n_peers": pl.Int64,
    "position": pl.Int64,
    "score": pl.Float64,
    "peer_median": pl.Float64,
    "distance_to_median": pl.Float64,
    "indicator_status": pl.String,
    "exclusion_reason": pl.String,
    "config_version": pl.String,
    "config_sha256": pl.String,
    "roles_version": pl.String,
    "harmonized_version": pl.String,
    "harmonized_sha256": pl.String,
    "engine_version": pl.String,
}

FORMULA = {
    "none": "valor publicado (normalizado) × multiplicador",
    "ratio": "Σ numeradores ÷ Σ denominadores × multiplicador",
    "sum": "Σ insumos × multiplicador",
    "percent_of_count": "numerador ÷ Σ categorias do total × 100",
    "fixed_map": "mapa fixo da configuração: categoria -> valor/nota",
}


def _s(v) -> str | None:
    return None if v is None else str(v)


def _join(vals) -> str | None:
    out = [str(v) for v in dict.fromkeys(v for v in vals if v not in (None, ""))]
    return " ; ".join(out) or None


class _Ctx:
    """Índices de Silver e do resultado usados na montagem."""

    def __init__(self, result, store: SilverStore, registry: Registry):
        b = result.bundle
        self.result = result
        self.bundle = b
        self.pub = b.config.publication
        self.v04 = b.config.publication_v04
        self.estimate_cells: set[tuple] = set()
        self.prov = b.provenance()
        last = self.pub.last_closed_fiscal_year
        self.years = list(range(last - N_YEARS + 1, last + 1))
        self.primary = list(self.pub.primary_universe)
        self.complementary = [e for e in self.pub.complementary_reference if e not in self.primary]
        self.others = [
            e for e in b.config.universe.positioned_only if e not in self.primary and e not in self.complementary
        ]
        self.names = {e.entity_id: e.display_name for e in registry.entities}
        self.entities = {e.entity_id: e for e in registry.entities}
        self.dict_ind = {i.id: i for i in registry.indicators}
        self.meta = b.matrix.by_id() if b.matrix is not None else {}
        self.proxies = b.proxies.by_id() if b.proxies is not None else {}
        self.res = {r.key: r for r in result.resolved}
        allv = result.allv if result.allv is not None else pl.DataFrame()
        self.by_vid = {r["version_id"]: r for r in allv.iter_rows(named=True)} if allv.height else {}
        self.cur: dict[tuple, list[dict]] = defaultdict(list)
        if allv.height:
            for r in allv.filter(pl.col("is_current") & pl.col("fiscal_year").is_not_null()).iter_rows(named=True):
                self.cur[(r["indicator_id"], r["entity_id"], r["fiscal_year"])].append(r)
        cov = result.coverage_matrix if result.coverage_matrix is not None else pl.DataFrame()
        self.cov = (
            {(r["indicator_id"], r["entity_id"], r["fiscal_year"]): r for r in cov.iter_rows(named=True)}
            if cov.height
            else {}
        )
        ev = store.read("evidence")
        self.evidence: dict[str, list[dict]] = defaultdict(list)
        for r in ev.sort("role", "evidence_id").iter_rows(named=True):
            self.evidence[r["version_id"]].append(r)
        self.docs = {r["document_id"]: r for r in store.read("document").iter_rows(named=True)}
        self.verif: dict[str, list[dict]] = defaultdict(list)
        for r in store.read("verification_event").sort("verified_at", "verification_id").iter_rows(named=True):
            self.verif[r["version_id"]].append(r)
        ov = store.read("observation_version")
        self.ov = {
            r["version_id"]: r
            for r in ov.select(
                "version_id",
                "collected_at",
                "recorded_at",
                "notes",
                "extractor",
                "extraction_method",
                "version_reason",
                "supersedes_version_id",
            ).iter_rows(named=True)
        }
        ind = result.tables.get("indicator_scores")
        self.scores: dict[tuple, dict] = {}
        self.scores_b3: dict[tuple, dict] = {}
        # grupo principal = o que usa a tabela harmonizada com o universo (reference_from: universe)
        self.main_group = next(
            (g for g, c in sorted(b.config.comparison_groups.items()) if c.reference_from == "universe"), "fitness_core"
        )
        self.b3_group = next(iter(sorted(result.group_resolved)), "b3_adjusted")
        if ind is not None and ind.height:
            for r in ind.iter_rows(named=True):
                k = (r["indicator_id"], r["entity_id"], r["fiscal_year"])
                if r["group_id"] == self.main_group:
                    self.scores.setdefault(k, r)
                elif r["group_id"] == self.b3_group:
                    self.scores_b3.setdefault(k, r)
        prog = result.tables.get("in_progress_indicator_values")
        self.in_progress = prog if prog is not None else pl.DataFrame()

    # ------------------------------------------------------------------ evidence
    def evidence_cols(self, vids: list[str]) -> dict:
        evs = [e for v in vids for e in self.evidence.get(v, [])[:1]]
        docs = [self.docs.get(e["document_id"]) for e in evs]
        vrows = [self.by_vid.get(v) for v in vids]
        return {
            "source_id": _join(r["source_id"] for r in vrows if r),
            "document_id": _join(e["document_id"] for e in evs) or _join(r["document_id"] for r in vrows if r),
            "document_title": _join(d.get("title") for d in docs if d),
            "page": _join(e["page"] for e in evs),
            "section_or_table": _join(
                " / ".join(x for x in (e.get("section"), e.get("table_ref")) if x) or None for e in evs
            ),
            "evidence_excerpt": _join(e.get("text_excerpt") for e in evs),
        }

    def meta_cols(self, ind: str) -> dict:
        m = self.meta.get(ind)
        p = self.proxies.get(ind)
        if p is not None:
            om = self.meta.get(p.original_indicator)
            return {
                "is_proxy": True,
                "proxy_of": p.original_indicator,
                "pillar": ind[3],
                "theme": om.theme if om else None,
                "indicator_class": "proxy",
                "scoring_eligibility": "proxy_not_scored",
                "comparison_type": "not_rankable",
                "normalization_form": None,
                "target_unit": p.unit,
            }
        if m is None:
            d = self.dict_ind.get(ind)
            return {
                "is_proxy": False,
                "proxy_of": None,
                "pillar": ind[0],
                "theme": d.subcategory if d else None,
                "indicator_class": None,
                "scoring_eligibility": None,
                "comparison_type": None,
                "normalization_form": None,
                "target_unit": None,
            }
        return {
            "is_proxy": False,
            "proxy_of": None,
            "pillar": m.pillar,
            "theme": m.theme,
            "indicator_class": m.class_,
            "scoring_eligibility": m.scoring_eligibility,
            "comparison_type": m.comparison_type,
            "normalization_form": m.normalization.form,
            "target_unit": m.normalization.target_unit,
        }

    def base(self, ind: str, ent: str, year: int, role: str) -> dict:
        row = {c: None for c in LONG_COLUMNS}
        row.update(self.meta_cols(ind))
        row.update(
            indicator_id=ind,
            entity_id=ent,
            fiscal_year=year,
            universe_role=role,
            year_basis="fiscal_year",
            year_status="closed",
            config_version=self.prov["config_version"],
            config_sha256=self.prov["config_sha256"],
            roles_version=self.prov["roles_version"],
            harmonized_version=self.prov["harmonized_version"],
            harmonized_sha256=self.prov["harmonized_sha256"],
            engine_version=ENGINE_VERSION,
        )
        cov = self.cov.get((ind, ent, year))
        if not row["is_proxy"]:
            row["coverage_status"] = cov["status"] if cov else "under_investigation"
        return row


def _harmonized_row(ctx: _Ctx, row: dict, r, score: dict | None) -> dict:
    vids = list(r.input_version_ids)
    ins = [ctx.by_vid[v] for v in vids if v in ctx.by_vid]
    row.update(
        is_harmonized=True,
        harmonized_status=r.status,
        year_basis=r.year_basis,
        period_label=r.period_label,
        version_ids=",".join(vids) or None,
        derivation=r.derivation,
        derivation_formula=FORMULA.get(r.derivation) if r.status == "use" else None,
        derived_id=r.derived_version_id,
        exclusion_reason=r.exclusion_reason,
    )
    if ins:
        row.update(
            value_raw=" | ".join(
                f"{x['value_raw']}" + (f" [{x['unit_reported']}]" if x["unit_reported"] else "") for x in ins
            ),
            unit_reported=_join(x["unit_reported"] for x in ins),
            scale_reported=_join(x["scale_reported"] for x in ins),
            currency_reported=_join(x["currency_reported"] for x in ins),
            derivation_inputs=json.dumps(
                {
                    x["version_id"]: {
                        "value_normalized": x["value_normalized"],
                        "unit": x["unit_normalized"],
                        "role": "numerator" if x["version_id"] in r.numerator_version_ids else "denominator",
                    }
                    for x in ins
                },
                ensure_ascii=False,
                default=str,
            ),
        )
        row.update(ctx.evidence_cols(vids))
    if COMPANY_ESTIMATE_FLAG in r.flags:
        ctx.estimate_cells.add((r.indicator_id, r.entity_id, r.fiscal_year))
        row["nature"] = "estimated"
    if r.status == "use":
        row.update(
            value_normalized=r.value,
            value_category=r.category,
            unit_normalized=r.unit,
            nature=r.nature,
            input_natures=",".join(r.input_natures) or None,
            verification_status=r.verification,
            evidence_class=r.evidence_class,
            perimeter=r.perimeter,
            basis=r.basis,
            measurement_basis=r.measurement_basis,
            period_end=_s(r.period_end),
            comparability_flags=" | ".join(sorted(set(r.flags))) or None,
        )
    else:
        row["comparability_flags"] = " | ".join(sorted(set(r.flags))) or None
    if score is not None:
        row.update(
            publication_state=score["publication_state"],
            n_peers=score["n_peers"],
            position=score["position"],
            score=score["score"],
            peer_median=score["peer_median"],
            distance_to_median=score["distance_to_median"],
            indicator_status=score["indicator_status"],
        )
        if score["status"] in ("excluded", "missing", "not_in_table") or r.status != "use":
            row["absence_category"] = score["absence_category"]
        if score["status"] == "excluded" and r.status == "use":
            row["exclusion_reason"] = score["exclusion_reason"]
    elif r.status == "use":
        row["publication_state"] = "proxy_not_scored" if row["is_proxy"] else "not_scored"
    if r.status != "use" and row["absence_category"] is None and not row["is_proxy"]:
        row["absence_category"] = absence.categorize(
            harmonized_status=r.status,
            declared=r.absence_category,
            exclusion_reason=r.exclusion_reason,
            coverage_status=row["coverage_status"],
            silver_conflict=False,
        )
    if r.status != "use" and row["publication_state"] is None:
        row["publication_state"] = "not_scored"
    return row


def _observation_rows(ctx: _Ctx, row: dict, obs: list[dict], score: dict | None) -> list[dict]:
    out = []
    for o in sorted(obs, key=lambda x: (x["perimeter"], x["basis"], x["version_id"])):
        x = dict(row)
        x.update(
            is_harmonized=False,
            value_raw=o["value_raw"],
            unit_reported=o["unit_reported"],
            scale_reported=o["scale_reported"],
            currency_reported=o["currency_reported"],
            value_normalized=o["value_normalized"],
            value_category=o["value_text"]
            if o["value_type"] in ("text", "categorical")
            else (None if o["value_bool"] is None else str(o["value_bool"]).lower()),
            unit_normalized=o["unit_normalized"],
            nature=o["nature"],
            verification_status=o["verification_status"],
            evidence_class=o["evidence_class"],
            perimeter=o["perimeter"],
            basis=o["basis"],
            period_end=_s(o["period_end"]),
            comparability_flags=" | ".join(json.loads(o["comparability_flags"] or "[]")) or None,
            version_ids=o["version_id"],
            derivation="none (observação publicada, não harmonizada)",
            publication_state="not_scored",
        )
        x.update(ctx.evidence_cols([o["version_id"]]))
        if ctx.v04 and o["nature"] != "estimated" and is_company_estimate(o):
            # V-14: estimativa da própria empresa (critério explícito) exibida como `estimated`
            x["nature"] = "estimated"
            x["comparability_flags"] = " | ".join(f for f in (x["comparability_flags"], COMPANY_ESTIMATE_FLAG) if f)
            ctx.estimate_cells.add((row["indicator_id"], row["entity_id"], row["fiscal_year"]))
        if o["in_conflict"]:
            x["absence_category"] = absence.IN_CONFLICT
        elif o["verification_status"] == "rejected":
            x["absence_category"] = absence.NOT_VERIFIABLE
            # reauditoria v0.8.1 (Z-12): a linha de uma observação REJEITADA não herda a cobertura da célula
            x["coverage_status"] = "rejected_observation"
        elif x["nature"] == "estimated":
            x["absence_category"] = absence.ESTIMATED
        if score is not None:
            # indicador pontuável sem linha harmonizada: a célula fica sem valor utilizável
            x.update(
                publication_state=score["publication_state"],
                n_peers=score["n_peers"],
                indicator_status=score["indicator_status"],
            )
            x["absence_category"] = x["absence_category"] or score["absence_category"]
            x["absence_note"] = "valor publicado sem linha na tabela harmonizada (não entra na nota)"
        out.append(x)
    return out


def _cell_rows(ctx: _Ctx, ind: str, ent: str, year: int, role: str) -> list[dict]:
    row = ctx.base(ind, ent, year, role)
    key = (ind, ent, year)
    score = ctx.scores.get(key)
    r = ctx.res.get(key)
    if r is not None:
        return [_harmonized_row(ctx, row, r, score)]
    if row["is_proxy"]:
        p = ctx.proxies[ind]
        listed = [
            o
            for o in (p.model_extra or {}).get("observations", []) or []
            if o.get("entity") == ent and o.get("year") == year
        ]
        row.update(
            is_harmonized=False,
            publication_state="proxy_not_scored",
            absence_note=(
                "sem linha de proxy na tabela harmonizada"
                + (f"; listado no arquivo de proxies: {json.dumps(listed, ensure_ascii=False)}" if listed else "")
            ),
        )
        return [row]
    obs = [o for o in ctx.cur.get(key, []) if o["indicator_kind"] == "dictionary"]
    if obs:
        return _observation_rows(ctx, row, obs, score)
    row["is_harmonized"] = False
    row["publication_state"] = score["publication_state"] if score else "not_scored"
    if score is not None:
        row.update(n_peers=score["n_peers"], indicator_status=score["indicator_status"])
    row["absence_category"] = (score or {}).get("absence_category") or absence.categorize(
        harmonized_status=None,
        declared=None,
        exclusion_reason=None,
        coverage_status=row["coverage_status"],
        silver_conflict=False,
    )
    cov = ctx.cov.get(key)
    if cov is not None:
        row.update(
            source_id=cov["source_id"],
            document_id=cov["document_id"],
            document_title=(ctx.docs.get(cov["document_id"]) or {}).get("title") if cov["document_id"] else None,
            page=cov["evidence_location"],
            absence_note=cov["rationale"] or cov["gap"],
        )
    return [row]


def long_table(ctx: _Ctx, entities: list[tuple[str, str]]) -> pl.DataFrame:
    inds = sorted(ctx.meta) or sorted(ctx.dict_ind)
    inds = inds + sorted(ctx.proxies)
    rows = [x for ind in inds for ent, role in entities for y in ctx.years for x in _cell_rows(ctx, ind, ent, y, role)]
    return pl.DataFrame({c: [r[c] for r in rows] for c in LONG_COLUMNS}, schema=LONG_COLUMNS)


def b3_long_table(ctx: _Ctx) -> pl.DataFrame:
    gr = ctx.result.group_resolved.get(ctx.b3_group, {})
    rows = []
    for key in sorted(gr):
        ind, ent, y = key
        r = gr[key]
        row = ctx.base(ind, ent, y, ctx.b3_group)
        row["coverage_status"] = None
        score = ctx.scores_b3.get(key)
        row = _harmonized_row(ctx, row, r, score)
        if ctx.pub is not None and y > ctx.pub.last_closed_fiscal_year:
            row.update(
                year_status="in_progress", score=None, position=None, publication_state="in_progress_not_published"
            )
        if r.year_basis == "fre_reference_year":
            row["period_label"] = r.period_label or f"FRE ano-ref {y}"
        rows.append(row)
    return pl.DataFrame({c: [r[c] for r in rows] for c in LONG_COLUMNS}, schema=LONG_COLUMNS)


def _display(row: dict) -> str | None:
    if row["is_harmonized"] and row["harmonized_status"] == "use":
        if row["value_normalized"] is not None:
            return f"{row['value_normalized']:.6g}"
        return row["value_category"]
    if row["absence_category"]:
        return row["absence_category"]
    if row["is_proxy"]:
        return None
    return "não harmonizado (valor publicado)"


def wide_tables(ctx: _Ctx, long: pl.DataFrame) -> dict[str, pl.DataFrame]:
    out = {}
    six = ctx.primary
    cells: dict[tuple, list[dict]] = defaultdict(list)
    for r in long.filter(pl.col("entity_id").is_in(six)).iter_rows(named=True):
        cells[(r["indicator_id"], r["fiscal_year"], r["entity_id"])].append(r)
    inds = list(dict.fromkeys(long["indicator_id"].to_list()))
    for y in ctx.years:
        rows = []
        for ind in inds:
            first = next((cells[(ind, y, e)][0] for e in six if cells.get((ind, y, e))), None)
            if first is None:
                continue
            rec = {
                "indicator_id": ind,
                "is_proxy": first["is_proxy"],
                "pillar": first["pillar"],
                "theme": first["theme"],
                "scoring_eligibility": first["scoring_eligibility"],
            }
            units, states, peers = set(), set(), set()
            for e in six:
                rs = cells.get((ind, y, e), [])
                h = [r for r in rs if r["is_harmonized"]]
                rec[e] = _display(h[0] if h else rs[0]) if rs else None
                for r in rs:
                    if r["is_harmonized"] and r["unit_normalized"]:
                        units.add(r["unit_normalized"])
                    if r["publication_state"]:
                        states.add(r["publication_state"])
                    if r["n_peers"] is not None:
                        peers.add(r["n_peers"])
            rec["unit"] = " ; ".join(sorted(units)) or first["target_unit"]
            rec["n_peers"] = max(peers) if peers else None
            rec["publication_state"] = " ; ".join(sorted(states)) or None
            rows.append(rec)
        schema = {
            "indicator_id": pl.String,
            "is_proxy": pl.Boolean,
            "pillar": pl.String,
            "theme": pl.String,
            "scoring_eligibility": pl.String,
            **{e: pl.String for e in six},
            "unit": pl.String,
            "n_peers": pl.Int64,
            "publication_state": pl.String,
        }
        out[f"indicator_matrix_wide_{y}"] = pl.DataFrame({c: [r[c] for r in rows] for c in schema}, schema=schema)
    return out


def coverage_six(ctx: _Ctx) -> pl.DataFrame:
    rows = []
    inds = sorted(ctx.meta) or sorted(ctx.dict_ind)
    for ind in inds:
        for e in ctx.primary:
            for y in ctx.years:
                c = ctx.cov.get((ind, e, y))
                doc = (ctx.docs.get(c["document_id"]) or {}) if c and c["document_id"] else {}
                rows.append(
                    {
                        "indicator_id": ind,
                        "pillar": ind[0],
                        "entity_id": e,
                        "fiscal_year": y,
                        "coverage_status": c["status"] if c else "under_investigation",
                        "status_basis": c["status_basis"] if c else "default (sem linha na Coverage Matrix)",
                        "n_observations": c["n_observations"] if c else 0,
                        "source_id": c["source_id"] if c else None,
                        "document_id": c["document_id"] if c else None,
                        "document_title": doc.get("title"),
                        "evidence_location": c["evidence_location"] if c else None,
                        "nature": c["nature"] if c else None,
                        "verification_status": c["verification_status"] if c else None,
                        "rationale": c["rationale"] if c else None,
                        "gap": c["gap"] if c else None,
                        "comparability_alerts": c["comparability_alerts"] if c else None,
                    }
                )
    schema = {
        "indicator_id": pl.String,
        "pillar": pl.String,
        "entity_id": pl.String,
        "fiscal_year": pl.Int64,
        "coverage_status": pl.String,
        "status_basis": pl.String,
        "n_observations": pl.Int64,
        "source_id": pl.String,
        "document_id": pl.String,
        "document_title": pl.String,
        "evidence_location": pl.String,
        "nature": pl.String,
        "verification_status": pl.String,
        "rationale": pl.String,
        "gap": pl.String,
        "comparability_alerts": pl.String,
    }
    return pl.DataFrame({c: [r[c] for r in rows] for c in schema}, schema=schema)


def evidence_index(ctx: _Ctx, longs: list[pl.DataFrame]) -> pl.DataFrame:
    vids = sorted({v for df in longs for s in df["version_ids"].drop_nulls().to_list() for v in s.split(",") if v})
    rows = []
    for v in vids:
        o = ctx.by_vid.get(v, {})
        ov = ctx.ov.get(v, {})
        ev = (ctx.evidence.get(v) or [{}])[0]
        doc = ctx.docs.get(ev.get("document_id") or o.get("document_id")) or {}
        last = (ctx.verif.get(v) or [None])[-1]
        rows.append(
            {
                "version_id": v,
                "entity_id": o.get("entity_id"),
                "indicator_id": o.get("indicator_id"),
                "fiscal_year": o.get("fiscal_year"),
                "is_current": o.get("is_current"),
                "document_id": doc.get("document_id") or o.get("document_id"),
                "document_title": doc.get("title"),
                "doc_type": doc.get("doc_type"),
                "origin_url": doc.get("origin_url"),
                "source_id": o.get("source_id"),
                "page": _s(ev.get("page")),
                "section": ev.get("section"),
                "table_ref": ev.get("table_ref"),
                "text_excerpt": ev.get("text_excerpt"),
                "evidence_located": ev.get("located"),
                "extraction_method": o.get("extraction_method"),
                "collector": ov.get("extractor") or o.get("extractor"),
                "document_published_at": _s(doc.get("published_at")),
                "version_published_at": _s(o.get("published_at")),
                "collected_at": _s(ov.get("collected_at")),
                "recorded_at": _s(ov.get("recorded_at")),
                "version_reason": ov.get("version_reason"),
                "nature": o.get("nature"),
                "verification_status": o.get("verification_status"),
                "verification_outcome": last["outcome"] if last else None,
                "verification_method": last["method"] if last else None,
                "verifier": last["verifier"] if last else None,
                "verified_at": _s(last["verified_at"]) if last else None,
                "n_verification_events": len(ctx.verif.get(v, [])),
                "restriction_level": o.get("restriction_level"),
                "notes": ov.get("notes"),
            }
        )
    cols = [
        "version_id",
        "entity_id",
        "indicator_id",
        "fiscal_year",
        "is_current",
        "document_id",
        "document_title",
        "doc_type",
        "origin_url",
        "source_id",
        "page",
        "section",
        "table_ref",
        "text_excerpt",
        "evidence_located",
        "extraction_method",
        "collector",
        "document_published_at",
        "version_published_at",
        "collected_at",
        "recorded_at",
        "version_reason",
        "nature",
        "verification_status",
        "verification_outcome",
        "verification_method",
        "verifier",
        "verified_at",
        "n_verification_events",
        "restriction_level",
        "notes",
    ]
    types = {
        "fiscal_year": pl.Int64,
        "is_current": pl.Boolean,
        "evidence_located": pl.Boolean,
        "n_verification_events": pl.Int64,
    }
    schema = {c: types.get(c, pl.String) for c in cols}
    return pl.DataFrame({c: [r[c] for r in rows] for c in cols}, schema=schema)


def _cell_level(long: pl.DataFrame) -> pl.DataFrame:
    """Uma linha por célula (indicador × entidade × exercício): a harmonizada ou a primeira."""
    return long.sort("indicator_id", "entity_id", "fiscal_year", pl.col("is_harmonized").not_()).unique(
        subset=["indicator_id", "entity_id", "fiscal_year"], keep="first", maintain_order=True
    )


def summaries(long: pl.DataFrame, primary: list[str]) -> tuple[pl.DataFrame, pl.DataFrame]:
    cells = _cell_level(long.filter(~pl.col("is_proxy") & pl.col("entity_id").is_in(primary)))
    absn = (
        cells.with_columns(pl.col("absence_category").fill_null("— (com valor)"))
        .group_by("fiscal_year", "absence_category")
        .len("n_cells")
        .sort("fiscal_year", "absence_category")
    )
    pub = (
        long.filter(
            ~pl.col("is_proxy")
            & pl.col("entity_id").is_in(primary)
            & pl.col("publication_state").is_in(["ranked", "ranked_indicative", "descriptive", "data_only"])
        )
        .select("fiscal_year", "indicator_id", "publication_state", "n_peers")
        .unique()
        .sort("fiscal_year", "publication_state", "indicator_id")
    )
    return absn, pub


def build(result, paths: Paths, registry: Registry) -> tuple[dict[str, pl.DataFrame], dict]:
    """Monta as tabelas da matriz e o conteúdo do `dashboard_data.json`."""
    if result.bundle.config.publication is None:
        raise ValueError("matriz quantitativa exige `publication` na configuração (v0.3)")
    ctx = _Ctx(result, SilverStore(paths.silver), registry)
    main = long_table(
        ctx, [(e, SIX_LABEL) for e in ctx.primary] + [(e, "referência complementar") for e in ctx.complementary]
    )
    comp = long_table(ctx, [(e, "análise complementar") for e in ctx.others])
    b3 = b3_long_table(ctx)
    tables = {
        "indicator_matrix_long": main,
        "indicator_matrix_long_complementary": comp,
        "indicator_matrix_long_b3": b3,
        **wide_tables(ctx, main),
        "coverage_matrix_six": coverage_six(ctx),
        "evidence_index": evidence_index(ctx, [main, comp, b3]),
    }
    tables["absence_summary"], tables["publication_summary"] = summaries(main, ctx.primary)
    pend = ctx.prov.get("pending_user_approval")
    if pend:
        # V-12: o pendente de aprovação acompanha toda tabela da matriz (CSV, Parquet, Excel)
        tables = {
            k: v.with_columns(pl.lit(pend, dtype=pl.String).alias("pending_user_approval")) for k, v in tables.items()
        }
    return tables, dashboard(ctx, tables)


PROVENANCE_COLS = (
    "config_version",
    "config_sha256",
    "roles_version",
    "harmonized_version",
    "harmonized_sha256",
    "engine_version",
)


def _records(df: pl.DataFrame) -> list[dict]:
    """Linhas como dicionários, sem as colunas de proveniência repetidas (estão em `provenance`)."""
    return [{k: v for k, v in r.items() if k not in PROVENANCE_COLS} for r in df.iter_rows(named=True)]


def _events(path: Path | None) -> tuple[list[dict], list[str]]:
    if path is None or not Path(path).is_file():
        return [], [f"{path}: inexistente"]
    out, warn = [], []
    for i, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            warn.append(f"events.jsonl linha {i}: JSON inválido")
            continue
        out.append(
            {
                k: ev.get(k)
                for k in (
                    "event_id",
                    "entity_id",
                    "legal_entity_or_unit",
                    "country",
                    "occurred_on",
                    "published_on",
                    "event_type",
                    "related_indicators",
                    "summary_pt",
                    "evidence_status",
                    "legal_status",
                    "severity_facts",
                    "scope",
                    "resolution_status",
                    "financial_exposure",
                    "company_response",
                )
            }
            | {
                "sources": [
                    {k: s.get(k) for k in ("url", "publisher", "published_on", "title")}
                    for s in ev.get("sources") or []
                    if isinstance(s, dict)
                ]
            }
        )
    return out, warn


# Grupo B3 (Ciclo 2.1): origem e regra dos 4 indicadores pontuados por `b3_fre_rules` (G01, G03, G07, S08)
B3_SCORED_SOURCES = {
    "G01": (
        "FRE item 7.3 — fre_cia_aberta_administrador_membro_conselho_fiscal (Cargo_Eletivo_Ocupado)",
        "Conselheiros com código de cargo 'Independente' ÷ conselheiros efetivos (sem suplentes e sem códigos 29/39).",
    ),
    "G03": (
        "FRE item 7.1D — fre_cia_aberta_administrador_declaracao_genero (CA efetivos)",
        "Feminino ÷ (todas as categorias − 'Sem resposta') × 100; teto de 50 na nota.",
    ),
    "G07": (
        "FRE item 7.3 — texto de separação entre diretor-presidente e presidente do conselho",
        "Mapa fixo: 'pessoas distintas' = separado; sem observação = ausente (nunca 'acumula').",
    ),
    "S08": (
        "FRE item 10.1 — fre_cia_aberta_empregado_posicao_declaracao_genero (Liderança)",
        "Feminino ÷ (todas − 'Sem resposta') × 100 na posição 'Liderança'; ano = ano-ref − 1.",
    ),
}
_B3_DIRECTION = {
    "higher_is_better": "higher_is_better",
    "lower_is_better": "lower_is_better",
    "binary": "higher_is_better",
}


def b3_meta(ctx: _Ctx) -> dict:
    """Campos ADITIVOS da chave `b3` do dashboard: entidades (nome e subsetor), indicadores (nome,
    unidade, direção, origem, regra) e valores exibidos sem nota (`b3_indicator_values`)."""
    gm = next((g for g in (ctx.result.groups or []) if g.group_id == ctx.b3_group), None)
    ents = []
    for e in (list(gm.reference) + list(gm.positioned)) if gm else []:
        ent = ctx.entities.get(e)
        role = (ent.role or "") if ent else ""
        sub = (
            role.split(":", 1)[1].strip() if ":" in role else ("Academias (empresa focal)" if e == "smartfit" else None)
        )
        ents.append({"entity_id": e, "display_name": ctx.names.get(e, e), "subsector": sub})
    inds = []
    t = ctx.result.tables
    scored = sorted({k[0] for k in ctx.result.group_resolved.get(ctx.b3_group, {})})
    v4 = ctx.v04
    for i in scored:
        m = ctx.meta.get(i)
        d = ctx.dict_ind.get(i)
        res_units = {r.unit for k, r in ctx.result.group_resolved.get(ctx.b3_group, {}).items() if k[0] == i and r.unit}
        src, note = B3_SCORED_SOURCES.get(i, (None, None))
        direction = _B3_DIRECTION.get(m.comparison_type, "none") if m is not None else "none"
        if v4 is not None and i in ctx.bundle.config.force_descriptive_v07:  # B3: caminho v0.7
            note = (note or "") + " Comparação descritiva, sem nota nem posição (V-2)."
        inds.append(
            {
                "indicator_id": i,
                "kind": "indicator",
                "of_indicator": i,
                "name": d.name_original if d else i,
                "unit": next(iter(sorted(res_units)), None),
                "direction": direction,
                "scored": True,
                "source_table": src,
                "rule_note": note,
            }
        )
    vals = t.get("b3_indicator_values")
    values: list[dict] = []
    if vals is not None and vals.height:
        for r in (
            vals.unique("indicator_id", keep="first", maintain_order=True).sort("indicator_id").iter_rows(named=True)
        ):
            inds.append(
                {
                    "indicator_id": r["indicator_id"],
                    "kind": r["kind"],
                    "of_indicator": r["of_indicator"],
                    "name": r["name"],
                    "unit": r["unit"],
                    "direction": r["direction"],
                    "scored": False,
                    "source_table": r["source_table"],
                    "rule_note": r["rule_note"],
                }
            )
        values = _records(
            vals.select(
                "indicator_id",
                "entity_id",
                "fiscal_year",
                "year_basis",
                "period_label",
                "status",
                "value_num",
                "value_text",
                "unit",
                "publication_state",
                "n_with_value",
                "n_entities",
                "group_median",
                "group_min",
                "group_max",
                "group_distribution",
                "order_desc",
                "order_note",
                "flags",
                "exclusion_reason",
            )
        )
    return {"entities": ents, "indicators": inds, "values": values}


def dashboard(ctx: _Ctx, tables: dict[str, pl.DataFrame]) -> dict:
    res = ctx.result
    t = res.tables
    main = tables["indicator_matrix_long"]
    ents_in = ctx.primary + ctx.complementary

    def _entity(e: str, role: str) -> dict:
        x = ctx.entities.get(e)
        return {
            "entity_id": e,
            "display_name": ctx.names.get(e, e),
            "universe_role": role,
            "peer_group": x.peer_group if x else None,
            "country_hq": x.country_hq.value if x else None,
            "fiscal_year_end": x.fiscal_year_end.value if x else None,
        }

    indicators = []
    for ind, m in sorted(ctx.meta.items()):
        d = ctx.dict_ind.get(ind)
        indicators.append(
            {
                "indicator_id": ind,
                "name": d.name_original if d else None,
                "pillar": m.pillar,
                "theme": m.theme,
                "class": m.class_,
                "scoring_eligibility": m.scoring_eligibility,
                "comparison_type": m.comparison_type,
                "normalization_form": m.normalization.form,
                "transform": m.normalization.transform,
                "target_unit": m.normalization.target_unit,
                "overlap_group": m.overlap_group,
                "preferred_in_group": m.preferred_in_group,
                "dictionary_unit": d.unit if d else None,
                "definition": d.operational_definition if d else None,
                "proxies": sorted(p for p, x in ctx.proxies.items() if x.original_indicator == ind),
            }
        )
    proxies = [
        {
            "proxy_id": p.id,
            "original_indicator": p.original_indicator,
            "definition": p.definition,
            "why_not_original": p.why_not_original,
            "unit": p.unit,
        }
        for p in ctx.proxies.values()
    ]
    cells = _records(main.filter(pl.col("entity_id").is_in(ents_in)))
    ind = t["indicator_scores"].filter(pl.col("group_id") == ctx.main_group)
    scores = _records(
        ind.select(
            [
                c
                for c in (
                    "indicator_id",
                    "entity_id",
                    "membership",
                    "fiscal_year",
                    "value_num",
                    "category",
                    "unit",
                    "transformed_value",
                    "publication_state",
                    "n_peers",
                    "position",
                    "positioned_rank_equivalent",
                    "score",
                    "peer_median",
                    "distance_to_median",
                    "indicator_status",
                    "status",
                    "absence_category",
                    "flags",
                    "descriptive_note",
                )
                if c in ind.columns
            ]
        )
    )
    pil = (
        t["pillar_scores"].filter(pl.col("group_id") == ctx.main_group)
        if "group_id" in t["pillar_scores"].columns
        else t["pillar_scores"]
    )
    pillars = _records(
        pil.select(
            [
                c
                for c in (
                    "entity_id",
                    "membership",
                    "fiscal_year",
                    "pillar",
                    "state",
                    "score",
                    "weighted_coverage",
                    "n_units_total",
                    "n_units_scored",
                    "scored_units",
                    "missing_units",
                    "withdrawn_units",
                    "reason",
                    "pivotal_units",
                    "low_discrimination_units",
                )
                if c in pil.columns
            ]
        )
    )
    ddq_t = t["ddq"].filter(pl.col("group_id") == ctx.main_group) if "group_id" in t["ddq"].columns else t["ddq"]
    ddq_rows = _records(
        ddq_t.select(
            [
                c
                for c in (
                    "entity_id",
                    "membership",
                    "fiscal_year",
                    "ddq_state",
                    "ddq_score",
                    "ddq_common_components",
                    "ddq_comparable",
                    "R_traceability",
                    "C_coverage",
                    "A_assurance",
                    "T_timeliness",
                    "K_state",
                    "timeliness_days",
                    "n_observations_R",
                    "coverage_priority_by_pillar",
                    "weights_used",
                    "evidence_class_distribution",
                    "flags",
                )
                if c in ddq_t.columns
            ]
        )
    )
    events, ev_warn = _events(res.controversies_path)
    series: dict[str, dict[str, list]] = defaultdict(lambda: defaultdict(list))
    for r in (
        _cell_level(main.filter(pl.col("entity_id").is_in(ents_in)))
        .sort("indicator_id", "entity_id", "fiscal_year")
        .iter_rows(named=True)
    ):
        series[r["indicator_id"]][r["entity_id"]].append(
            {
                "fiscal_year": r["fiscal_year"],
                "value": r["value_normalized"] if r["is_harmonized"] and r["harmonized_status"] == "use" else None,
                "category": r["value_category"] if r["is_harmonized"] and r["harmonized_status"] == "use" else None,
                "unit": r["unit_normalized"],
                "is_harmonized": r["is_harmonized"],
                "absence_category": r["absence_category"],
                "publication_state": r["publication_state"],
                "score": r["score"],
                "position": r["position"],
            }
        )
    b3 = tables["indicator_matrix_long_b3"]
    b3_scores = t["indicator_scores"].filter(pl.col("group_id") == ctx.b3_group)
    absn = tables["absence_summary"]
    v4 = ctx.v04
    b3_pil = (
        t["pillar_scores"].filter(pl.col("group_id") == ctx.b3_group)
        if "group_id" in t["pillar_scores"].columns
        else t["pillar_scores"].head(0)
    )
    b3_pillars = (
        _records(
            b3_pil.select(
                [
                    c
                    for c in (
                        "entity_id",
                        "fiscal_year",
                        "year_basis",
                        "period_label",
                        "pillar",
                        "pillar_label",
                        "state",
                        "score",
                        "weighted_coverage",
                        "flags",
                    )
                    if c in b3_pil.columns
                ]
            )
        )
        if b3_pil.height
        else []
    )
    div = res.board_divergences.get(ctx.b3_group, {})
    # com o método v0.3 ligado, o grupo de academias não tem descritivo forçado por V-2 além da lista crua; com o
    # método desligado/ausente vale a lista do caminho v0.7 (igual à v0.7 quando não há bloco method_v03)
    cfg0 = res.bundle.config
    fd_list = [] if v4 is None else (list(v4.force_descriptive) if cfg0.v03_on else list(cfg0.force_descriptive_v07))
    v04_block = (
        None
        if v4 is None
        else {
            "force_descriptive": fd_list,
            "force_descriptive_label": "comparação descritiva — definições não homogêneas",
            "scenarios_emit_pillars": v4.scenarios_emit_pillars,
            "scenarios_emit_rankings": v4.scenarios_emit_rankings,
            "ddq_aggregate_comparison": v4.ddq_aggregate_comparison,
            "ddq_for_b3": v4.ddq_for_b3,
            "pending_user_approval": list(v4.pending_user_approval),
            "company_estimate_cells": len(ctx.estimate_cells),
            "board_size_divergences": [
                {"entity_id": e, "fiscal_year": y, "flag": m} for (e, y), m in sorted(div.items())
            ],
        }
    )
    v03_on = res.bundle.config.v03_on
    if v03_on:
        _v03_pillar_fields(pillars, pil)
    out = {
        "schema_version": DASHBOARD_SCHEMA_VERSION if v03_on else DASHBOARD_SCHEMA_VERSION_V07,
        "generated_at": utcnow().isoformat(),
        "label": res.bundle.config.label,
        "scope": "exclusivamente ESG; preliminar, não validado; uso interno",
        "provenance": {
            **ctx.prov,
            "engine_version": ENGINE_VERSION,
            "matrix_version": res.bundle.matrix_id.version if res.bundle.matrix_id else None,
            "matrix_sha256": res.bundle.matrix_id.sha256 if res.bundle.matrix_id else None,
            "proxies_version": res.bundle.proxies_id.version if res.bundle.proxies_id else None,
            "proxies_sha256": res.bundle.proxies_id.sha256 if res.bundle.proxies_id else None,
        },
        "rules": {
            "ranking_min_peers": ctx.pub.ranking_min_peers,
            "descriptive_peers": ctx.pub.descriptive_peers,
            "pillar_min_weighted_coverage": ctx.pub.pillar_min_weighted_coverage,
            "last_closed_fiscal_year": ctx.pub.last_closed_fiscal_year,
            "absence_categories": list(res.bundle.config.absence_categories),
            "years": ctx.years,
            "force_descriptive": fd_list,
            "ddq_aggregate_comparison": v4.ddq_aggregate_comparison if v4 else True,
        },
        "pending_user_approval": ctx.prov.get("pending_user_approval"),
        "v04": v04_block,
        "entities": [_entity(e, SIX_LABEL) for e in ctx.primary]
        + [_entity(e, "referência complementar") for e in ctx.complementary],
        "indicators": indicators,
        "proxies": proxies,
        "cells": cells,
        "indicator_scores": scores,
        "pillars": pillars,
        "ddq": ddq_rows,
        "controversies": {
            "comparability": "NÃO comparável entre empresas: contagem depende da cobertura da busca",
            "events": events,
            "warnings": ev_warn,
        },
        "series": {k: dict(v) for k, v in series.items()},
        "absence_summary": _records(absn),
        "b3": {
            "label": res.bundle.config.b3_board_label,
            "note": "grupo B3 separado; nunca cruzado com o grupo de academias",
            "cells": _records(b3),
            "indicator_scores": _records(
                b3_scores.select(
                    "indicator_id",
                    "entity_id",
                    "fiscal_year",
                    "year_basis",
                    "period_label",
                    "value_num",
                    "unit",
                    "publication_state",
                    "n_peers",
                    "position",
                    "score",
                    "status",
                    "flags",
                )
            ),
            "pillars": b3_pillars,
            "board_size_divergences": v04_block["board_size_divergences"] if v04_block else [],
            **b3_meta(ctx),
        },
        "in_progress": _records(ctx.in_progress) if ctx.in_progress.height else [],
    }
    if v03_on:
        out["method_v03"] = method_v03_block(ctx)
    return out


# ----------------------------------------------------------------------------- motor 0.8 (método v0.3)
_LEVEL_EN = {"plena": "full", "indicativa": "indicative", "sem_nota": "none", None: "none"}
_CONF_EN = {"alto": "high", "médio": "medium", "baixo": "low", None: None}
_SUPPORT_KEYS = ("direct", "calculated", "proxy", "estimated", "limit", "provisional", "rubric", "penalized", "imputed")


def _support(r: dict) -> dict:
    return {k: r.get(f"share_{k}") for k in _SUPPORT_KEYS}


def _v03_pillar_fields(records: list[dict], pil: pl.DataFrame) -> None:
    """Campos ADITIVOS em `pillars` (nível, coberturas, confiança, composição do peso por tipo de apoio)."""
    if "level" not in pil.columns:
        return
    full = {(r["entity_id"], r["fiscal_year"], r["pillar"]): r for r in pil.iter_rows(named=True)}
    for rec in records:
        r = full.get((rec.get("entity_id"), rec.get("fiscal_year"), rec.get("pillar")))
        if r is None:
            continue
        rec.update(
            {
                "level": _LEVEL_EN.get(r.get("level"), "none"),
                "level_pt": r.get("level"),
                "level_reason": r.get("level_reason"),
                "evaluated_coverage": r.get("evaluated_coverage"),
                "structural_coverage": r.get("structural_coverage"),
                "confidence": _CONF_EN.get(r.get("confidence")),
                "confidence_pt": r.get("confidence"),
                "confidence_reason": r.get("confidence_reason"),
                "support_shares": _support(r),
                "share_ai_unverified": r.get("share_ai_unverified"),
                "indicative_share": r.get("indicative_share"),
                "proxy_share": r.get("proxy_share"),
                "weak_share": r.get("weak_share"),
                "evaluated_themes": r.get("evaluated_themes"),
                "not_evaluated_themes": r.get("not_evaluated_themes"),
                "min_peers_used": r.get("min_peers_used"),
                "unit_weights": json.loads(r["unit_weights_json"]) if r.get("unit_weights_json") else None,
            }
        )


def method_v03_block(ctx: _Ctx) -> dict:
    """Chave `method_v03` do dashboard (schema 1.3.0). Notas PRELIMINARES — método v0.3, não auditado."""
    res = ctx.result
    t = res.tables
    p = res.bundle.config.method_v03
    groups = list(p.groups)
    pil = t["pillar_scores"].filter(pl.col("group_id").is_in(groups) & (pl.col("membership") == "reference"))
    esg = t["esg_performance"].filter(pl.col("group_id").is_in(groups) & (pl.col("membership") == "reference"))
    last = ctx.pub.last_closed_fiscal_year
    pmap = {(r["entity_id"], r["fiscal_year"], r["pillar"]): r for r in pil.iter_rows(named=True)}
    pillars, esg_rows = [], []
    for r in pil.sort("fiscal_year", "entity_id", "pillar").iter_rows(named=True):
        pillars.append(
            {
                "group_id": r["group_id"],
                "fiscal_year": r["fiscal_year"],
                "entity_id": r["entity_id"],
                "pillar": r["pillar"],
                "score": r["score"],
                "level": _LEVEL_EN.get(r.get("level"), "none"),
                "evaluated_coverage": r.get("evaluated_coverage"),
                "structural_coverage": r.get("structural_coverage"),
                "confidence": _CONF_EN.get(r.get("confidence")),
                "support_shares": _support(r),
                "share_ai_unverified": r.get("share_ai_unverified"),
                "n_units": r.get("n_units_scored"),
                "n_themes_own": r.get("n_themes_own"),
                "level_reason": r.get("level_reason"),
                "confidence_reason": r.get("confidence_reason"),
                # motor 0.8.1 (aditivo, Y-11f): parcela das rubricas antes e DEPOIS do teto
                "rubric_weight_share": r.get("rubric_weight_share"),
                "rubric_weight_share_capped": r.get("rubric_weight_share_capped"),
            }
        )
    for r in esg.sort("fiscal_year", "entity_id").iter_rows(named=True):
        w = {k: float(v) for k, v in (x.split(":") for x in (r.get("weights_used") or "").split(";") if x)}
        # coberturas e composição do ESG: médias dos pilares USADOS ponderadas pelos pesos efetivos (descritivo;
        # não decide nível nem nota). Cobertura estrutural: pilares sem nota contam 0 (peso oficial W).
        ev = (
            sum(
                wt * (pmap.get((r["entity_id"], r["fiscal_year"], k), {}).get("evaluated_coverage") or 0.0)
                for k, wt in w.items()
            )
            if w
            else None
        )
        stc = (
            sum(
                p.esg.weights[k]
                * (pmap.get((r["entity_id"], r["fiscal_year"], k), {}).get("structural_coverage") or 0.0)
                for k in w
            )
            if w
            else None
        )
        sup = (
            {
                s: sum(
                    wt * (pmap.get((r["entity_id"], r["fiscal_year"], k), {}).get(f"share_{s}") or 0.0)
                    for k, wt in w.items()
                )
                for s in _SUPPORT_KEYS
            }
            if w
            else {s: None for s in _SUPPORT_KEYS}
        )
        ev = None if ev is None else round(ev, 6)
        stc = None if stc is None else round(stc, 6)
        sup = {k: (None if v is None else round(v, 6)) for k, v in sup.items()}
        esg_rows.append(
            {
                "group_id": r["group_id"],
                "fiscal_year": r["fiscal_year"],
                "entity_id": r["entity_id"],
                "score": r["esg_score"],
                "state": r["esg_state"],
                "level": _LEVEL_EN.get(r.get("esg_level"), "none"),
                "confidence": _CONF_EN.get(r.get("esg_confidence")),
                "pillars_used": r.get("pillars_used"),
                "renormalized": r.get("renormalized"),
                "weights_used": w or None,
                "evaluated_coverage": ev,
                "structural_coverage": stc,
                "support_shares": sup,
                "reason": r.get("esg_reason"),
                "flags": r.get("esg_flags"),
                **{f"{k}_level": _LEVEL_EN.get(r.get(f"{k}_level"), "none") for k in ("E", "S", "G")},
                **{f"{k}_confidence": _CONF_EN.get(r.get(f"{k}_confidence")) for k in ("E", "S", "G")},
            }
        )
    rk = t["rankings"].filter(pl.col("group_id").is_in(groups) & (pl.col("ranking") == "esg_performance"))
    ranking = [
        {
            "group_id": r["group_id"],
            "fiscal_year": r["fiscal_year"],
            "position": r["position"],
            "entity_id": r["entity_id"],
            "score": r["score"],
            "level": _LEVEL_EN.get(r.get("level"), "none"),
            "confidence": _CONF_EN.get(r.get("confidence")),
            "position_full_only": r.get("position_full_only"),
            "n_ranked": r["n_ranked"],
            "n_ranked_full": r.get("n_ranked_full"),
            "technical_tie_with": r["technical_tie_with"],
            # motor 0.8.1 (aditivo, Y-2): fora do ranking principal -> position null e in_main_ranking false
            "in_main_ranking": r.get("in_main_ranking", True),
        }
        for r in rk.sort("fiscal_year", "position", "entity_id", nulls_last=True).iter_rows(named=True)
    ]
    pillar_rk = [
        {
            "group_id": r["group_id"],
            "fiscal_year": r["fiscal_year"],
            "ranking": r["ranking"],
            "position": r["position"],
            "entity_id": r["entity_id"],
            "score": r["score"],
            "level": _LEVEL_EN.get(r.get("level"), "none"),
            "confidence": _CONF_EN.get(r.get("confidence")),
            "position_full_only": r.get("position_full_only"),
        }
        for r in t["rankings"]
        .filter(pl.col("group_id").is_in(groups) & pl.col("ranking").str.starts_with("pillar_"))
        .sort("fiscal_year", "ranking", "position", "entity_id")
        .iter_rows(named=True)
    ]

    def _clean(df) -> list[dict]:
        if df is None or df.height == 0:
            return []
        drop = [
            c
            for c in df.columns
            if c in PROVENANCE_COLS
            or c in ("label", "roles_sha256", "roles_source", "pending_user_approval", "method_label")
        ]
        return [
            {
                k: (
                    _CONF_EN.get(v, v)
                    if k in ("confidence", "focal_confidence")
                    else (_LEVEL_EN.get(v, v) if k in ("level", "focal_level", "pillar_level") else v)
                )
                for k, v in r.items()
            }
            for r in df.drop(drop).iter_rows(named=True)
        ]

    sens = t.get("sensitivity_v03")
    stab = t.get("ranking_stability")
    from seib.scoring.engine_v03 import scenario_label, side_by_side

    scope = p.esg.ranking_scope
    partial = t.get("esg_partial")
    partial_rows = _clean(partial) if partial is not None else []  # _clean já traduz level/confidence
    sbs = side_by_side(sens, p)
    for r in sbs["rows"]:
        for k in ("official_level", "scenario_level"):
            r[k] = _LEVEL_EN.get(r[k], r[k])
    return {
        "label": "PRELIMINAR — método v0.3",
        "note": (
            "Notas indicativas dependem de regras de método (3 pares, redistribuição de temas, proxy com "
            "desconto, rubricas, renormalização sem pilar). Exiba sempre nível e confiança ao lado da nota."
        ),
        "groups": groups,
        "last_closed_fiscal_year": last,
        "params": p.model_dump(mode="json"),
        "files": {
            k: {"path": f.path, "version": f.version, "sha256": f.sha256} for k, f in res.bundle.v03.file_ids().items()
        },
        "pillars": pillars,
        "esg": esg_rows,
        "esg_ranking": ranking,
        "pillar_rankings": pillar_rk,
        "group_stats": _clean(t.get("group_stats")),
        "theme_profile": _clean(t.get("theme_profile")),
        # C-1 (aditivo): exclusões de critério aplicadas e órfãs; None sem o bloco no arquivo de rubricas
        "criterion_exclusions": getattr(res, "v03_exclusions", None),
        # motor 0.8.1 (aditivos, Y-1/Y-2): escopo do ranking principal, ESG parcial (fora do ranking principal),
        # bases de group_stats e comparação oficial × C17 lado a lado
        "ranking_scope": scope,
        "esg_partial": partial_rows,
        "group_stats_bases": {
            "ESG": {
                "main": "all_pillars" if scope == "all_pillars" else "all",
                "bases": {
                    "all": "todas as empresas com nota ESG (dois ou três pilares)",
                    "full_only": "só notas ESG plenas",
                    **(
                        {"all_pillars": "só empresas com E, S e G (= ranking principal)"}
                        if scope == "all_pillars"
                        else {}
                    ),
                },
            },
            "E": {"main": "all"},
            "S": {"main": "all"},
            "G": {"main": "all"},
        },
        "side_by_side": sbs,
        # auditoria da v0.10 (V10-1): oficial × pesos anteriores (C29); None se o cenário não roda
        "side_by_side_weights": (side_by_side(sens, p, "C29") if "C29" in p.sensitivity.scenarios else None),
        "sensitivity": {
            "scenarios": [{"scenario_id": "C00", "label": "Oficial v0.3"}]
            + [{"scenario_id": s, "label": scenario_label(p, s)} for s in p.sensitivity.scenarios],
            "rows": _clean(sens.drop("scenario_label") if sens is not None and sens.height else None),
            "stability": _clean(
                stab.filter(pl.col("entity_id") != "__group__") if stab is not None and stab.height else None
            ),
            "group": _clean(
                stab.filter(pl.col("entity_id") == "__group__") if stab is not None and stab.height else None
            ),
        },
    }


def write(
    result,
    paths: Paths,
    registry: Registry,
    export_dir: Path,
    subdir: str | None = None,
    gold_subdir: str | None = None,
) -> dict:
    """Grava a matriz (Parquet em Gold; CSV, `.xlsx` e JSON no diretório de exportação)."""
    tables, dash = build(result, paths, registry)
    version = result.bundle.config_id.version
    gsub = gold_subdir if gold_subdir is not None else subdir
    gold_dir = Path(paths.gold) / "matrix" / (Path(gsub) / version if gsub else version)
    exp = Path(export_dir) / subdir if subdir else Path(export_dir)
    for name, df in tables.items():
        write_atomic_parquet(df, gold_dir / f"{name}.parquet")
        write_atomic_csv(df, exp / f"{name}.csv")
    xlsx = exp / "SEIB_matriz_quantitativa_ciclo2.xlsx"
    write_excel(tables, xlsx)
    dpath = exp / "dashboard_data.json"
    tmp = dpath.with_name(f".{dpath.name}.tmp")
    tmp.write_text(json.dumps(dash, ensure_ascii=False, separators=(",", ":"), default=str), encoding="utf-8")
    tmp.replace(dpath)
    out = {
        "gold_dir": gold_dir.as_posix(),
        "xlsx": xlsx.as_posix(),
        "dashboard": dpath.as_posix(),
        "tables": {k: v.height for k, v in tables.items()},
    }
    if dash.get("v04"):
        out["company_estimate_cells_changed"] = dash["v04"]["company_estimate_cells"]
    return out


def write_excel(tables: dict[str, pl.DataFrame], path: Path) -> None:
    """Um único `.xlsx`: uma aba por tabela, autofiltro e primeira linha congelada."""
    import xlsxwriter

    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.stem}.tmp.xlsx")
    wb = xlsxwriter.Workbook(tmp.as_posix(), {"strings_to_urls": False, "nan_inf_to_errors": True})
    try:
        for name, df in tables.items():
            sheet = name.replace("indicator_", "")[:31]
            out = df.with_columns(pl.col(pl.String).str.slice(0, 32000)) if df.height else df
            out.write_excel(
                workbook=wb, worksheet=sheet, autofilter=True, freeze_panes=(1, 0), table_style=None, autofit=False
            )
    finally:
        wb.close()
    tmp.replace(path)
