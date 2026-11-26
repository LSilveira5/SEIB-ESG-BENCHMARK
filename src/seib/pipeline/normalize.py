"""Normalização de escala e unidade (sem conversão cambial; contrato §5).

* Escala: units/thousands/millions/billions -> unidades.
* Unidade: tabela explícita e versionada (`UNIT_CONVERSIONS`). Unidade desconhecida
  não é adivinhada: fica como reportada, só com a escala aplicada.
* Moeda: preservada (`currency_normalized` = `currency_reported`).
Mudar esta tabela exige subir `TRANSFORM_VERSION`; isso gera novos `normalized_value`
com outro `transformation_id`, sem criar versão da observação.
"""

from __future__ import annotations

import json

import polars as pl

from seib.pipeline import ids

TRANSFORM_VERSION = "1.0.0"
CODE_VERSION = "seib.pipeline.normalize@1.0.0"

# unidade reportada (forma canônica, ver _canon) -> (unidade normalizada, fator)
UNIT_CONVERSIONS: dict[str, tuple[str, float]] = {
    "Wh": ("MWh", 1e-6),
    "kWh": ("MWh", 1e-3),
    "MWh": ("MWh", 1.0),
    "GWh": ("MWh", 1e3),
    "GJ": ("MWh", 1 / 3.6),
    "TJ": ("MWh", 1000 / 3.6),
    "kgCO2e": ("tCO2e", 1e-3),
    "tCO2e": ("tCO2e", 1.0),
    "ktCO2e": ("tCO2e", 1e3),
    "m3": ("m3", 1.0),
    "ML": ("m3", 1e3),
    "megalitres": ("m3", 1e3),
    "megaliters": ("m3", 1e3),
    "kg": ("t", 1e-3),
    "t": ("t", 1.0),
    "tonnes": ("t", 1.0),
    "m2": ("m2", 1.0),
    "sqft": ("m2", 0.09290304),
    "sq ft": ("m2", 0.09290304),
}


def _canon(unit: str) -> str:
    return (
        unit.strip()
        .replace("₂", "2")
        .replace("³", "3")
        .replace("²", "2")
        .replace("CO2-e", "CO2e")
        .replace("CO2eq", "CO2e")
        .replace(" CO2e", "CO2e")
    )


def plan(unit_reported: str | None, scale_reported: str | None, currency: str | None) -> dict | None:
    """Parâmetros da normalização de um valor; None se não for normalizável."""
    if unit_reported is None or scale_reported not in ids.SCALES:
        return None
    scale = ids.SCALES[scale_reported]
    canon = _canon(unit_reported)
    if currency and ids.CURRENCY_RE.match(canon) and canon != currency:
        return None  # unidade monetária diverge da moeda declarada: não normaliza
    to_unit, factor = UNIT_CONVERSIONS.get(canon, (canon, 1.0))
    kind = "unit_conversion" if (to_unit != canon or factor != 1.0) else "scale"
    return {
        "kind": kind,
        "method": "scale" if kind == "scale" else "scale+unit_conversion",
        "parameters": {
            "scale_reported": scale_reported,
            "scale_factor": scale,
            "from_unit": unit_reported,
            "to_unit": to_unit,
            "unit_factor": factor,
        },
        "factor": scale * factor,
        "unit_normalized": to_unit,
    }


def transformation_id_for(p: dict) -> str:
    return ids.uuid5("transformation", p["kind"], p["method"], ids.canonical_json(p["parameters"]), TRANSFORM_VERSION)


def build(versions: pl.DataFrame, existing_norm: pl.DataFrame, existing_trans_ids: set[str], run_id: str):
    """Devolve (linhas de transformation, linhas de normalized_value) ainda inexistentes."""
    now = ids.utcnow()
    done = set(zip(existing_norm["version_id"].to_list(), existing_norm["transformation_id"].to_list(), strict=True))
    trans_rows: dict[str, dict] = {}
    norm_rows: list[dict] = []
    numeric = versions.filter((pl.col("value_type") == "numeric") & pl.col("value_num").is_not_null())
    for r in numeric.iter_rows(named=True):
        p = plan(r["unit_reported"], r["scale_reported"], r["currency_reported"])
        if p is None:
            continue
        tid = transformation_id_for(p)
        if (r["version_id"], tid) in done:
            continue
        if tid not in existing_trans_ids and tid not in trans_rows:
            trans_rows[tid] = {
                "transformation_id": tid,
                "kind": p["kind"],
                "method": p["method"],
                "parameters": json.dumps(p["parameters"], ensure_ascii=False, sort_keys=True),
                "code_version": CODE_VERSION,
                "transform_version": TRANSFORM_VERSION,
                "run_at": now,
                "run_id": run_id,
            }
        norm_rows.append(
            {
                "version_id": r["version_id"],
                "transformation_id": tid,
                "value_normalized": r["value_num"] * p["factor"],
                "unit_normalized": p["unit_normalized"],
                "currency_normalized": r["currency_reported"],
                "recorded_at": now,
                "run_id": run_id,
            }
        )
    return list(trans_rows.values()), norm_rows
