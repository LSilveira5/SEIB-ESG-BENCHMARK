"""Indicator Coverage Matrix (Gold), contrato §7.

Uma linha por indicador × entidade × exercício. Exercício = ano de `period_end` das
observações `fiscal_year`/`instant` e das notas (FY de Viva encerrado em 2026-06-30 ->
2026). Estados, por precedência:

    confirmed            observação vigente, não rejeitada, `reported`/`ai_extracted`,
                         com evidência localizada. SÓ ASSIM.
    indirect             observação `calculated` vigente, ou nota `indirect`
    potential            nota `potential`
    not_available        nota `not_available` (documento lido; dado ausente)
    under_investigation  padrão: nada verificado

Nota sem `period_end` vale para todos os exercícios da entidade presentes na matriz.
`restriction_level` é o mais restritivo entre as observações e notas que sustentam a
célula (documentos `restricted` propagam até aqui).
"""

from __future__ import annotations

import json

import polars as pl

from seib.pipeline import ids
from seib.pipeline.storage import SilverStore
from seib.pipeline.values import current_values
from seib.registry.loader import Registry

COLUMNS = {
    "indicator_id": pl.String,
    "indicator_kind": pl.String,
    "pillar": pl.String,
    "entity_id": pl.String,
    "peer_group": pl.String,
    "fiscal_year": pl.Int64,
    "status": pl.String,
    "status_basis": pl.String,
    "n_observations": pl.Int64,
    "granularity_available": pl.String,
    "period_end": pl.String,
    "source_id": pl.String,
    "document_id": pl.String,
    "evidence_location": pl.String,
    "evidence_class": pl.String,
    "nature": pl.String,
    "extraction_method": pl.String,
    "verification_status": pl.String,
    "restriction_level": pl.String,
    "gap": pl.String,
    "rationale": pl.String,
    "comparability_alerts": pl.String,
}
_NOTE_PRECEDENCE = ("indirect", "potential", "not_available", "under_investigation")


def _obs_rank(r: dict):
    return (
        r["perimeter"] != "group",
        r["nature"] != "reported",
        r["verification_status"] != "confirmed",
        r["evidence_class"],
        r["version_id"],
    )


def build_matrix(store: SilverStore, registry: Registry, years: list[int] | None = None) -> pl.DataFrame:
    """Gera a matriz de cobertura indicador × empresa × exercício a partir dos valores vigentes em Silver."""
    values = current_values(store, registry).filter(pl.col("fiscal_year").is_not_null())
    conflicted = current_values(store, registry, include_conflicts=True).filter(
        pl.col("in_conflict") & pl.col("fiscal_year").is_not_null()
    )
    conflict_cells = {
        (r[0], r[1], r[2]) for r in conflicted.select("indicator_id", "entity_id", "fiscal_year").iter_rows()
    }
    notes = store.read("coverage_note")
    docs = {r["document_id"]: r for r in store.read("document").iter_rows(named=True)}
    catalog = [(i.id, "dictionary", i.pillar_code) for i in registry.indicators]
    catalog += [(m.id, "metric", "X") for m in registry.metrics]
    peer = {e.entity_id: e.peer_group for e in registry.entities}

    years_by_entity: dict[str, set[int]] = {}
    for r in values.select("entity_id", "fiscal_year").iter_rows():
        years_by_entity.setdefault(r[0], set()).add(r[1])
    for r in notes.filter(pl.col("period_end").is_not_null()).select("entity_id", "period_end").iter_rows():
        years_by_entity.setdefault(r[0], set()).add(r[1].year)
    for r in conflicted.select("entity_id", "fiscal_year").iter_rows():
        years_by_entity.setdefault(r[0], set()).add(r[1])
    if years:
        for e in peer:
            years_by_entity.setdefault(e, set()).update(years)

    obs_cells: dict[tuple, list[dict]] = {}
    for r in values.iter_rows(named=True):
        obs_cells.setdefault((r["indicator_id"], r["entity_id"], r["fiscal_year"]), []).append(r)
    note_cells: dict[tuple, list[dict]] = {}
    for n in notes.iter_rows(named=True):
        yrs = [n["period_end"].year] if n["period_end"] else sorted(years_by_entity.get(n["entity_id"], ()))
        for y in yrs:
            note_cells.setdefault((n["indicator_id"], n["entity_id"], y), []).append(n)

    out = []
    for entity_id in sorted(years_by_entity):
        for year in sorted(years_by_entity[entity_id]):
            for ind_id, kind, pillar in catalog:
                key = (ind_id, entity_id, year)
                obs = obs_cells.get(key, [])
                nts = note_cells.get(key, [])
                row = {c: None for c in COLUMNS}
                row.update(
                    indicator_id=ind_id,
                    indicator_kind=kind,
                    pillar=pillar,
                    entity_id=entity_id,
                    peer_group=peer.get(entity_id),
                    fiscal_year=year,
                    n_observations=len(obs),
                )
                # X-09 (auditoria da v0.7): observação de REGRA de política (basis `policy_rule…`) não confirma
                # indicador de resultado; conta como cobertura indireta, com alerta
                policy = [o for o in obs if str(o["basis"]).startswith("policy_rule")]
                confirmed = [
                    o
                    for o in obs
                    if o["nature"] in ("reported", "ai_extracted")
                    and o["has_located_evidence"]
                    and not str(o["basis"]).startswith("policy_rule")
                ]
                calculated = [o for o in obs if o["nature"] in ("calculated", "estimated")]
                alerts = set()
                for o in obs:
                    alerts.update(json.loads(o["comparability_flags"] or "[]"))
                    if o["perimeter_unstated"]:
                        alerts.add("perimeter unstated")
                    if o["basis"] not in ids.BASES:
                        alerts.add(f"nonstandard basis: {o['basis']}")
                if len({o["period_end"] for o in obs}) > 1:
                    alerts.add("multiple period_end in fiscal year")
                levels = [o["restriction_level"] for o in obs]
                levels += [docs[n["document_id"]]["restriction_level"] for n in nts if n["document_id"] in docs]
                row["restriction_level"] = ids.most_restrictive(levels)
                row["granularity_available"] = ";".join(sorted({o["perimeter"] for o in obs})) or None
                row["period_end"] = ";".join(sorted({str(o["period_end"]) for o in obs})) or None
                rep = None
                if confirmed:
                    row["status"], row["status_basis"] = "confirmed", "observation"
                    rep = sorted(confirmed, key=_obs_rank)[0]
                elif calculated or policy or any(n["status"] == "indirect" for n in nts):
                    row["status"] = "indirect"
                    if policy and not calculated:
                        alerts.add("regra de política, não resultado")
                        row["status_basis"] = "policy_rule"
                        rep = sorted(policy, key=_obs_rank)[0]
                    elif calculated:
                        row["status_basis"] = "calculated"
                        rep = sorted(calculated, key=_obs_rank)[0]
                    else:
                        row["status_basis"] = "note"
                else:
                    status = next((s for s in _NOTE_PRECEDENCE if any(n["status"] == s for n in nts)), None)
                    row["status"] = status or "under_investigation"
                    row["status_basis"] = "note" if status else "default"
                if rep is not None:
                    row.update(
                        source_id=rep["source_id"],
                        document_id=rep["document_id"],
                        evidence_location=rep["evidence_location"],
                        evidence_class=rep["evidence_class"],
                        nature=rep["nature"],
                        extraction_method=rep["extraction_method"],
                        verification_status=rep["verification_status"],
                    )
                else:
                    match = [n for n in nts if n["status"] == row["status"]]
                    if match:
                        n = sorted(match, key=lambda x: (x["collected_at"], x["note_id"]))[-1]
                        row.update(
                            source_id=n["source_id"],
                            document_id=n["document_id"],
                            evidence_location=n["evidence_location"],
                            rationale=n["rationale"],
                            gap=n["gap"],
                        )
                        if n["granularity_available"]:
                            row["granularity_available"] = n["granularity_available"]
                if row["gap"] is None and nts:
                    gaps = sorted({n["gap"] for n in nts if n["gap"]})
                    row["gap"] = " | ".join(gaps) or None
                if key in conflict_cells:
                    alerts.add("value conflict excluded (see conflict table)")
                row["comparability_alerts"] = ";".join(sorted(alerts)) or None
                out.append(row)
    if not out:
        return pl.DataFrame(schema=COLUMNS)
    return pl.DataFrame({c: [r[c] for r in out] for c in COLUMNS}, schema=COLUMNS)
