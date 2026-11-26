"""Eventos de verificação independentes da versão (contrato §5).

Verificar NUNCA cria nem altera versão, e nunca muda a natureza: `ai_extracted`
verificado continua `ai_extracted`, com estado de verificação `confirmed`.
`corrected` exige que a versão corrigida já exista e substitua a verificada
(`supersedes_version_id`). O verificador não pode ser o extrator da versão
(ninguém audita o próprio trabalho).
"""

from __future__ import annotations

import random
from datetime import datetime

import polars as pl

from seib.pipeline import ids, schemas
from seib.pipeline.storage import SilverStore
from seib.pipeline.values import current_values
from seib.registry.loader import Registry


class VerificationError(ValueError):
    pass


def record_verification(
    store: SilverStore,
    *,
    version_id: str,
    outcome: str,
    method: str,
    verifier: str,
    verifier_type: str,
    verified_at: datetime | None = None,
    resulting_version_id: str | None = None,
    notes: str | None = None,
) -> dict:
    if outcome not in ids.VERIFICATION_OUTCOMES:
        raise VerificationError(f"outcome inválido: {outcome}")
    if method not in ids.VERIFICATION_METHODS:
        raise VerificationError(f"method inválido: {method}")
    if verifier_type not in ("human", "agent"):
        raise VerificationError("verifier_type deve ser human ou agent")
    if not verifier or not verifier.strip():
        raise VerificationError("verifier obrigatório")
    now = ids.utcnow()
    verified_at = ids.to_utc(verified_at) if verified_at else now
    if verified_at > now:
        raise VerificationError("verified_at no futuro")
    run_id = ids.new_run_id("verify")
    with store.lock():
        versions = store.read("observation_version")
        target = versions.filter(pl.col("version_id") == version_id)
        if target.height == 0:
            raise VerificationError(f"version_id inexistente: {version_id}")
        t = target.row(0, named=True)
        if t["extractor"] and t["extractor"].strip().lower() == verifier.strip().lower():
            raise VerificationError("o verificador não pode ser o extrator da versão")
        if outcome == "corrected":
            if not resulting_version_id:
                raise VerificationError("outcome corrected exige resulting_version_id")
            res = versions.filter(pl.col("version_id") == resulting_version_id)
            if res.height == 0:
                raise VerificationError(f"resulting_version_id inexistente: {resulting_version_id}")
            r = res.row(0, named=True)
            if r["observation_id"] != t["observation_id"] or r["supersedes_version_id"] != version_id:
                raise VerificationError(
                    "resulting_version_id deve ser da mesma observação e substituir a versão verificada"
                )
        elif resulting_version_id:
            raise VerificationError("resulting_version_id só se aplica a outcome corrected")
        row = {
            "verification_id": ids.uuid5(
                "verification", version_id, outcome, method, verifier, verified_at.isoformat()
            ),
            "version_id": version_id,
            "outcome": outcome,
            "method": method,
            "verifier": verifier,
            "verifier_type": verifier_type,
            "verified_at": verified_at,
            "resulting_version_id": resulting_version_id,
            "notes": notes,
            "recorded_at": now,
            "run_id": run_id,
        }
        existing = store.read("verification_event")
        if row["verification_id"] in set(existing["verification_id"].to_list()):
            return row  # idempotente
        # B-8: mesmo verificador, versão e método com o MESMO resultado do seu último evento
        # não gera novo evento (repetir o comando não duplica); resultado diferente gera
        mine = existing.filter(
            (pl.col("version_id") == version_id) & (pl.col("verifier") == verifier) & (pl.col("method") == method)
        ).sort("verified_at", "recorded_at")
        if mine.height and mine.row(-1, named=True)["outcome"] == outcome:
            return mine.row(-1, named=True)
        store.commit(run_id, "verify", {"verification_event": schemas.frame("verification_event", [row])})
    return row


def sample_for_audit(
    store: SilverStore,
    registry: Registry,
    *,
    n: int,
    seed: int,
    nature: str | None = "ai_extracted",
    entity_id: str | None = None,
) -> pl.DataFrame:
    """Amostra determinística (semente) de versões vigentes para segunda extração."""
    df = current_values(store, registry)
    if nature:
        df = df.filter(pl.col("nature") == nature)
    if entity_id:
        df = df.filter(pl.col("entity_id") == entity_id)
    df = df.sort("version_id")
    idx = sorted(random.Random(seed).sample(range(df.height), min(n, df.height)))
    return df[idx] if idx else df.head(0)
