"""Derivações da tabela harmonizada — vivem em GOLD, junto das saídas do scoring (B-2 da
auditoria de 2026-11-17).

O motor NÃO escreve em Silver. Cada derivação (`ratio`, `sum`, `percent_of_count`, ou `none`
com multiplicador) recebe um identificador determinístico (UUID v5 do indicador, entidade,
exercício, derivação, insumos e multiplicador) e sai em duas tabelas de Gold:

    derivations        uma linha por derivação: valor, unidade, natureza `calculated`,
                       naturezas e pior verificação dos insumos, flags
    derivation_inputs  linhagem: derivação -> `version_id` de Silver, com papel

Derivações gravadas em Silver por versões anteriores do motor ficam preservadas (somente
acréscimo) e são ignoradas pela visão de valores e pela Coverage Matrix (`values.py`).
"""

from __future__ import annotations

import json

from seib.pipeline import ids
from seib.scoring.inputs import Resolved

DERIVATION_VERSION = "0.2.0"
CODE_VERSION = f"seib.scoring.derive@{DERIVATION_VERSION}"


def derivation_id(r: Resolved) -> str:
    return ids.uuid5(
        "score_derivation",
        DERIVATION_VERSION,
        r.indicator_id,
        r.entity_id,
        r.fiscal_year,
        r.derivation,
        ",".join(sorted(r.numerator_version_ids)),
        ",".join(sorted(r.denominator_version_ids)),
        ids.num_key(r.multiplier),
    )


def build(resolved: list[Resolved]) -> tuple[list[dict], list[dict]]:
    """Linhas de `derivations` e `derivation_inputs`; atribui `derived_version_id` (id Gold)."""
    ders, ins = [], []
    for r in sorted((x for x in resolved if x.needs_persisted_derivation), key=lambda x: x.key):
        did = derivation_id(r)
        r.derived_version_id = did
        ders.append(
            {
                "derivation_id": did,
                "indicator_id": r.indicator_id,
                "entity_id": r.entity_id,
                "fiscal_year": r.fiscal_year,
                "derivation": r.derivation,
                "multiplier": r.multiplier,
                "value": r.value,
                "unit": r.unit,
                "nature": "calculated",
                "input_natures": ",".join(r.input_natures),
                "verification": r.verification,
                "perimeter": r.perimeter,
                "basis": r.basis,
                "measurement_basis": r.measurement_basis,
                "period_end": r.period_end,
                "source_id": r.source_id,
                "restriction_level": r.restriction_level,
                "flags": " | ".join(sorted(set(r.flags))) or None,
                "code_version": CODE_VERSION,
                "input_values": json.dumps(
                    {x["version_id"]: x["value_normalized"] for x in r.input_rows}, sort_keys=True, default=str
                ),
            }
        )
        for v in sorted(set(r.numerator_version_ids)):
            ins.append({"derivation_id": did, "input_version_id": v, "role": "numerator"})
        # percent_of_count: o numerador também figura no total; cada insumo registrado uma vez
        for v in sorted(set(r.denominator_version_ids) - set(r.numerator_version_ids)):
            ins.append({"derivation_id": did, "input_version_id": v, "role": "denominator"})
    return ders, ins
