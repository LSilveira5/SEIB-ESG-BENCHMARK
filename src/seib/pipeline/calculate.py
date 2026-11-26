"""Cálculo genérico de métricas derivadas do tipo razão, dirigido por configuração.

O resultado é uma observação comum de natureza `calculated`, cuja versão aponta para
uma `transformation` (kind `calculation`) com os insumos exatos em
`transformation_input`. Nunca calcula com insumo ausente, zero no denominador, moeda ou
unidade divergentes; nunca imputa. Cada caso não calculado entra no relatório.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

import polars as pl
import yaml
from pydantic import BaseModel, ConfigDict, Field

from seib.pipeline import ids, normalize, schemas
from seib.pipeline.storage import SilverStore
from seib.pipeline.values import all_versions
from seib.registry.catalog import Metric
from seib.registry.loader import Registry

_NATURE_RANK = {"reported": 0, "ai_extracted": 1, "calculated": 2, "estimated": 3}
_VERIF_RANK = {"confirmed": 0, "unverified": 1, "inconclusive": 2, "corrected": 3}
GROUP = ("entity_id", "perimeter", "period_type", "period_start", "period_end", "source_id")


class RatioRule(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str
    rule_version: str = Field(pattern=r"^\d+\.\d+\.\d+$")
    kind: Literal["ratio"]
    output_indicator: str
    numerator: str
    denominator: str
    multiplier: float = 1.0
    output_unit: str = "ratio"
    denominator_neutral_bases: list[str] = Field(default_factory=list)
    # "same": mesmo tipo/início/fim de período. "instant_at_period_end": denominador é um
    # saldo/contagem `instant` na data de fim do período do numerador (ex.: unidades no fim
    # do exercício) — definição diferente de média do período; vira alerta de comparabilidade.
    denominator_period: Literal["same", "instant_at_period_end"] = "same"
    # Razões entre grandezas diferentes (MWh/unidade) não exigem mesma unidade; moeda só é
    # exigida quando ambos os insumos têm moeda.
    require_same_unit: bool = True


class CalculationConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    version: int
    rules: list[RatioRule]


def load_config(path: Path) -> CalculationConfig:
    return CalculationConfig.model_validate(yaml.safe_load(Path(path).read_text(encoding="utf-8")))


@dataclass
class CalcResult:
    run_id: str
    committed: bool = False
    created: list[dict] = field(default_factory=list)
    skipped: list[dict] = field(default_factory=list)


def _rank(r: dict):
    return (_NATURE_RANK.get(r["nature"], 9), _VERIF_RANK.get(r["verification_status"], 9), r["version_id"])


def calculate(store: SilverStore, registry: Registry, config: CalculationConfig) -> CalcResult:
    """Calcula razões entre observações de Silver e grava os resultados como valores calculados, com linhagem."""
    run_id = ids.new_run_id("calc")
    result = CalcResult(run_id=run_id)
    now = ids.utcnow()
    with store.lock():
        allv = all_versions(store, registry)
        usable = allv.filter(
            pl.col("is_current")
            & (pl.col("verification_status") != "rejected")
            & ~pl.col("in_conflict")
            & (pl.col("value_type") == "numeric")
        )
        cur_by_obs = {r["observation_id"]: r for r in allv.filter(pl.col("is_current")).iter_rows(named=True)}
        seq_by_obs: dict[str, int] = {}
        for r in allv.iter_rows(named=True):
            seq_by_obs[r["observation_id"]] = max(seq_by_obs.get(r["observation_id"], 0), r["version_seq"])
        known_obs = set(store.read("observation")["observation_id"].to_list())
        new_obs, new_ver, new_tr, new_ti = [], [], [], []

        for rule in config.rules:
            out_item = registry.indicator_or_metric(rule.output_indicator)
            if not isinstance(out_item, Metric) or out_item.collection != "derived":
                result.skipped.append({"rule": rule.id, "reason": "indicador_saida_nao_derivado_no_registry"})
                continue
            nums = [r for r in usable.iter_rows(named=True) if r["indicator_id"] == rule.numerator]
            dens = [r for r in usable.iter_rows(named=True) if r["indicator_id"] == rule.denominator]
            dens_by_group: dict[tuple, list[dict]] = {}

            def dkey(r: dict, numerator: bool) -> tuple:
                if rule.denominator_period == "same":
                    return tuple(r[k] for k in GROUP)
                return (r["entity_id"], r["perimeter"], r["period_end"], r["source_id"])

            for d in dens:
                if rule.denominator_period == "instant_at_period_end" and d["period_type"] != "instant":
                    continue
                dens_by_group.setdefault(dkey(d, False), []).append(d)
            chosen: dict[tuple, tuple[dict, dict]] = {}
            for n in sorted(nums, key=_rank):
                g = tuple(n[k] for k in GROUP)
                ctx = {
                    "rule": rule.id,
                    "entity_id": n["entity_id"],
                    "perimeter": n["perimeter"],
                    "period_end": str(n["period_end"]),
                    "source_id": n["source_id"],
                    "basis": n["basis"],
                    "numerator_version_id": n["version_id"],
                }
                if n["value_normalized"] is None:
                    result.skipped.append({**ctx, "reason": "numerador_sem_valor_normalizado"})
                    continue
                cands = [
                    d
                    for d in dens_by_group.get(dkey(n, True), [])
                    if d["basis"] == n["basis"] or d["basis"] in rule.denominator_neutral_bases
                ]
                if not cands:
                    result.skipped.append(
                        {**ctx, "reason": "denominador_ausente (mesma entidade/perímetro/período/fonte/base)"}
                    )
                    continue
                cands = [
                    d
                    for d in cands
                    if d["value_normalized"] is not None
                    and (
                        d["currency_normalized"] == n["currency_normalized"]
                        or not (d["currency_normalized"] and n["currency_normalized"])
                        and not rule.require_same_unit
                    )
                    and (d["unit_normalized"] == n["unit_normalized"] or not rule.require_same_unit)
                ]
                if not cands:
                    result.skipped.append({**ctx, "reason": "moeda_ou_unidade_divergente"})
                    continue
                cands.sort(key=lambda d: (d["basis"] != n["basis"], *_rank(d)))
                d = cands[0]
                if d["value_normalized"] == 0:
                    result.skipped.append({**ctx, "reason": "denominador_zero"})
                    continue
                out_key = (*g, n["basis"])
                if out_key in chosen:
                    result.skipped.append(
                        {**ctx, "reason": "insumo_alternativo_preterido (precedência reported > ai_extracted)"}
                    )
                    continue
                chosen[out_key] = (n, d)

            for (ent, per, ptype, pstart, pend, src, basis), (n, d) in sorted(
                chosen.items(), key=lambda kv: str(kv[0])
            ):
                tid = ids.uuid5("calculation", rule.id, rule.rule_version, n["version_id"], d["version_id"])
                oid = ids.observation_key(
                    ent, per, rule.output_indicator, out_item.version, ptype, pstart, pend, basis, "calculated", src
                )
                cur = cur_by_obs.get(oid)
                if cur is not None and cur["transformation_id"] == tid:
                    continue  # idempotente
                value = n["value_normalized"] / d["value_normalized"] * rule.multiplier
                reason = "original" if cur is None else "recalculation"
                supersedes = None if cur is None else cur["version_id"]
                seq = seq_by_obs.get(oid, 0) + 1
                vfp = ids.sha256_text(
                    ids.canonical_json(["numeric", ids.num_key(value), None, None, rule.output_unit, "units", None])
                )
                vid = ids.uuid5("version", oid, vfp, reason, tid, supersedes)
                flags = set(json.loads(n["comparability_flags"] or "[]")) | set(
                    json.loads(d["comparability_flags"] or "[]")
                )
                if rule.denominator_period == "instant_at_period_end":
                    flags.add("denominator: end-of-period instant (not period average)")
                flags = sorted(flags)
                if oid not in known_obs:
                    new_obs.append(
                        {
                            "observation_id": oid,
                            "entity_id": ent,
                            "perimeter": per,
                            "indicator_id": rule.output_indicator,
                            "indicator_version": out_item.version,
                            "period_type": ptype,
                            "period_start": pstart,
                            "period_end": pend,
                            "basis": basis,
                            "nature": "calculated",
                            "source_id": src,
                            "recorded_at": now,
                            "run_id": run_id,
                        }
                    )
                    known_obs.add(oid)
                pubs = [x for x in (n["published_at"], d["published_at"]) if x is not None]
                new_ver.append(
                    {
                        "version_id": vid,
                        "observation_id": oid,
                        "version_seq": seq,
                        "value_type": "numeric",
                        "value_raw": repr(value),
                        "value_num": value,
                        "unit_reported": rule.output_unit,
                        "scale_reported": "units",
                        "currency_reported": None,
                        "published_at": max(pubs) if pubs else None,
                        "collected_at": None,
                        "recorded_at": now,
                        "document_id": None,
                        "extraction_method": None,
                        "extractor": f"seib.pipeline.calculate:{rule.id}@{rule.rule_version}",
                        "transformation_id": tid,
                        "version_reason": reason,
                        "supersedes_version_id": supersedes,
                        "restriction_level": ids.most_restrictive([n["restriction_level"], d["restriction_level"]]),
                        "comparability_flags": json.dumps(flags, ensure_ascii=False),
                        "notes": None,
                        "value_fingerprint": vfp,
                        "run_id": run_id,
                    }
                )
                seq_by_obs[oid] = seq
                new_tr.append(
                    {
                        "transformation_id": tid,
                        "kind": "calculation",
                        "method": f"ratio:{rule.id}",
                        "parameters": json.dumps(
                            {
                                "rule_id": rule.id,
                                "numerator": rule.numerator,
                                "denominator": rule.denominator,
                                "multiplier": rule.multiplier,
                                "numerator_value": n["value_normalized"],
                                "denominator_value": d["value_normalized"],
                                "currency": n["currency_normalized"],
                                "denominator_basis": d["basis"],
                            },
                            ensure_ascii=False,
                            sort_keys=True,
                        ),
                        "code_version": "seib.pipeline.calculate@1.0.0",
                        "transform_version": rule.rule_version,
                        "run_at": now,
                        "run_id": run_id,
                    }
                )
                new_ti += [
                    {
                        "transformation_id": tid,
                        "input_version_id": n["version_id"],
                        "role": "numerator",
                        "run_id": run_id,
                    },
                    {
                        "transformation_id": tid,
                        "input_version_id": d["version_id"],
                        "role": "denominator",
                        "run_id": run_id,
                    },
                ]
                result.created.append(
                    {
                        "rule": rule.id,
                        "entity_id": ent,
                        "perimeter": per,
                        "period_end": str(pend),
                        "basis": basis,
                        "source_id": src,
                        "value": value,
                        "version_id": vid,
                    }
                )

        ver_df = schemas.frame("observation_version", new_ver)
        existing_tids = set(store.read("transformation")["transformation_id"].to_list())
        n_tr, n_nv = normalize.build(
            ver_df, store.read("normalized_value"), existing_tids | {t["transformation_id"] for t in new_tr}, run_id
        )
        frames = {
            "observation": schemas.frame("observation", new_obs),
            "observation_version": ver_df,
            "transformation": schemas.frame("transformation", new_tr + n_tr),
            "transformation_input": schemas.frame("transformation_input", new_ti),
            "normalized_value": schemas.frame("normalized_value", n_nv),
        }
        store.commit(run_id, "calc", frames, summary={"created": len(result.created), "skipped": len(result.skipped)})
        result.committed = True
    return result
