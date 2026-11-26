"""Ingestão idempotente e versionada: staging JSONL -> Silver.

Regras (contrato §3–§6, com os ajustes de docs/phase-2/03_CONTRACT_REVIEW.md):

* `observation_id` = UUID v5 da chave natural; `version_id`, `evidence_id` e `note_id`
  também são determinísticos -> reingerir o mesmo staging não grava nada.
* Mesmo valor que a versão vigente, vindo de outro documento/local -> só acrescenta
  evidência `corroborating` (sem nova versão).
* Valor diferente da versão vigente -> exige `version_reason` (restatement,
  extraction_correction, source_correction); sem ele a linha é REJEITADA e nada daquela
  observação é gravado. A versão original é preservada; a nova aponta para ela em
  `supersedes_version_id`.
* Toda linha rejeitada vai para `data/quarantine/ingest_<run_id>.jsonl` com os motivos.
* Um commit por execução (storage.SilverStore): ou todas as tabelas entram, ou nenhuma.
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path

from seib.pipeline import ids, normalize, schemas
from seib.pipeline.paths import Paths
from seib.pipeline.staging import StagedDocument, StagedObservation, StagedRow, read_staging
from seib.pipeline.storage import SilverStore
from seib.pipeline.validation import (
    ADJUSTED_DERIVED_FLAG,
    Context,
    check_document,
    check_note,
    check_observation,
    has_located_evidence,
)
from seib.registry.catalog import Metric
from seib.registry.loader import Registry, load_registry


@dataclass
class IngestResult:
    run_id: str
    committed: bool
    counts: dict = field(default_factory=dict)
    rejected: list[dict] = field(default_factory=list)
    warnings: list[dict] = field(default_factory=list)
    restatements: list[dict] = field(default_factory=list)
    conflicts: list[dict] = field(default_factory=list)
    quarantine_path: Path | None = None
    report_path: Path | None = None

    def rejection_codes(self) -> Counter:
        return Counter(r.split(":")[0] for rec in self.rejected for r in rec["reasons"])


def value_fingerprint(o: StagedObservation) -> str:
    return ids.sha256_text(
        ids.canonical_json(
            [
                o.value_type,
                ids.num_key(o.value_num),
                o.value_bool,
                o.value_text,
                o.unit_reported,
                o.scale_reported,
                o.currency_reported,
            ]
        )
    )


def evidence_id_for(version_id: str, o: StagedObservation) -> str:
    return ids.uuid5("evidence", version_id, o.document_id, o.page, o.section, o.table_ref, o.text_excerpt)


# storage_permission do Source Registry -> nível mínimo de restrição (contrato 1.5 §8).
_PERMISSION_LEVEL = {
    "allowed": "open",
    "allowed_with_conditions": "conditions",
    "internal_only": "internal",
    "unknown": "internal",
    "not_applicable": "open",
    "prohibited": "restricted",
}


def source_restriction(ctx: Context, source_id: str) -> str:
    src = ctx.sources.get(source_id)
    return _PERMISSION_LEVEL.get(src.storage_permission.value, "internal") if src else "internal"


def _doc_dict(model) -> dict:
    d = model.model_dump()
    d["collected_at"] = ids.to_utc(d["collected_at"])
    return d


def ingest(
    paths: Paths,
    registry: Registry | None = None,
    *,
    strict: bool = False,
    dry_run: bool = False,
    now: datetime | None = None,
    exclude: list[str] | tuple[str, ...] = (),
) -> IngestResult:
    """Valida o lote em staging e grava documentos, evidências e observações em Silver, só acrescentando."""
    registry = registry or load_registry()
    now = now or ids.utcnow()
    run_id = ids.new_run_id("ingest")
    ctx = Context(registry=registry, project_root=paths.project_root, data_root=paths.data_root, now=now)
    rows = read_staging(paths.staging, exclude=exclude)
    result = IngestResult(run_id=run_id, committed=False)
    store = SilverStore(paths.silver)

    def reject(row: StagedRow, reasons: list[str]):
        result.rejected.append(
            {
                "run_id": run_id,
                "kind": row.kind,
                "file": row.file,
                "line": row.line,
                "entity_dir": row.entity_dir,
                "reasons": reasons,
                "warnings": row.warnings,
                "raw": row.raw,
            }
        )

    def warn(row: StagedRow, msg: str):
        result.warnings.append({"file": row.file, "line": row.line, "warning": msg})

    with store.lock():
        ex_obs = store.read("observation")
        ex_ver = store.read("observation_version")
        ex_evi = store.read("evidence")
        ex_doc = store.read("document")
        ex_note = store.read("coverage_note")

        # ---------------------------------------------------------------- documentos
        silver_docs = {r["document_id"]: r for r in ex_doc.iter_rows(named=True)}
        valid_docs: dict[str, dict] = {}
        new_docs: dict[str, dict] = {}
        for row in (r for r in rows if r.kind == "documents"):
            for w in row.warnings:
                warn(row, w)
            if row.errors:
                reject(row, row.errors)
                continue
            doc = row.model
            errs = check_document(doc, ctx)
            if errs:
                reject(row, errs)
                continue
            d = _doc_dict(doc)
            known = silver_docs.get(doc.document_id) or new_docs.get(doc.document_id)
            if known is not None:
                diffs = [
                    k
                    for k in ("source_id", "origin_url", "doc_type", "restriction_level", "local_path")
                    if known.get(k) != d.get(k)
                ]
                if diffs:
                    warn(
                        row,
                        f"documento_metadados_divergentes: {doc.document_id[:12]}… ({', '.join(diffs)}); mantida a 1ª ficha",
                    )
                valid_docs.setdefault(doc.document_id, known)
                continue
            new_docs[doc.document_id] = d
            valid_docs[doc.document_id] = d

        # Documentos já em Silver referenciados nesta execução: reconferir o arquivo.
        referenced = {r.model.document_id for r in rows if r.kind == "observations" and r.model is not None}
        referenced |= {
            r.model.document_id
            for r in rows
            if r.kind == "coverage_notes" and r.model is not None and r.model.document_id
        }
        for doc_id in sorted(referenced - set(valid_docs)):
            if doc_id in silver_docs:
                sd = silver_docs[doc_id]
                model = StagedDocument.model_validate({k: v for k, v in sd.items() if k in StagedDocument.model_fields})
                errs = check_document(model, ctx)
                if errs:
                    result.warnings.append(
                        {
                            "file": "silver/document",
                            "line": 0,
                            "warning": f"alarme_integridade: {doc_id[:12]}… {'; '.join(errs)}",
                        }
                    )
                else:
                    valid_docs[doc_id] = sd

        # ---------------------------------------------------------------- observações
        versions_by_obs: dict[str, list[dict]] = defaultdict(list)
        for v in ex_ver.iter_rows(named=True):
            versions_by_obs[v["observation_id"]].append(v)
        known_obs = set(ex_obs["observation_id"].to_list())
        evidence_ids = set(ex_evi["evidence_id"].to_list())
        new_obs, new_ver, new_evi, new_conflicts = [], [], [], []

        def current(oid: str) -> dict | None:
            """Vigente de referência para comparar a nova linha: versão não substituída (versão
            `conflicting_value` não substitui) de publicação mais recente; empate -> maior seq."""
            vs = versions_by_obs.get(oid, [])
            superseded = {
                v["supersedes_version_id"]
                for v in vs
                if v["supersedes_version_id"] and v["version_reason"] != "conflicting_value"
            }
            cur = [v for v in vs if v["version_id"] not in superseded]
            if not cur:
                return None
            return max(cur, key=lambda v: (pub_of(v["document_id"], v["published_at"]) or date.min, v["version_seq"]))

        # Passo 1: valida e calcula a chave. Passo 2: aplica, com as linhas de cada
        # observação ordenadas pela data de publicação do documento (mais antigo primeiro),
        # para que a reapresentação automática preserve a ordem cronológica.
        staged: list[tuple] = []
        for row in (r for r in rows if r.kind == "observations"):
            for w in row.warnings:
                warn(row, w)
            if row.errors:
                reject(row, row.errors)
                continue
            o: StagedObservation = row.model
            errs = check_observation(o, row.entity_dir, ctx, valid_docs)
            if errs:
                reject(row, errs)
                continue
            if o.collected_at.tzinfo is None:
                warn(row, "collected_at_sem_fuso: tratado como UTC")
            if o.basis not in ids.BASES:
                warn(row, f"basis_fora_do_vocabulario: {o.basis}")
            item = ctx.catalog.get(o.indicator_id)
            if isinstance(item, Metric) and item.collection == "derived" and o.basis == "adjusted":
                warn(row, f"metrica_derivada_ajustada: {o.indicator_id} publicada com basis adjusted (marcada)")
                if ADJUSTED_DERIVED_FLAG not in o.comparability_flags:
                    o.comparability_flags.append(ADJUSTED_DERIVED_FLAG)
            ind_ver = ctx.indicator_version(o.indicator_id)
            oid = ids.observation_key(
                o.entity_id,
                o.perimeter,
                o.indicator_id,
                ind_ver,
                o.period_type,
                o.period_start,
                o.period_end,
                o.basis,
                o.nature,
                o.source_id,
            )
            staged.append((row, o, oid, ind_ver))
        first_seen: dict[str, int] = {}
        for i, (_, _, oid, _) in enumerate(staged):
            first_seen.setdefault(oid, i)

        def pub_of(doc_id: str | None, fallback=None):
            d = valid_docs.get(doc_id) or silver_docs.get(doc_id) or {}
            return d.get("published_at") or fallback

        staged.sort(
            key=lambda t: (
                first_seen[t[2]],
                pub_of(t[1].document_id, t[1].published_at) is None,
                pub_of(t[1].document_id, t[1].published_at) or date.min,
                t[0].file,
                t[0].line,
            )
        )

        for row, o, oid, ind_ver in staged:
            vfp = value_fingerprint(o)
            doc = valid_docs[o.document_id]
            located = has_located_evidence(o.page, o.table_ref, o.section, o.text_excerpt)

            def evidence_row(version_id: str, role: str) -> dict:
                return {
                    "evidence_id": evidence_id_for(version_id, o),
                    "version_id": version_id,
                    "document_id": o.document_id,
                    "page": o.page,
                    "section": o.section,
                    "table_ref": o.table_ref,
                    "text_excerpt": o.text_excerpt,
                    "role": role,
                    "located": located,
                    "staging_fingerprint": row.fingerprint,
                    "staging_file": row.file,
                    "staging_line": row.line,
                    "recorded_at": now,
                    "run_id": run_id,
                }

            # (a) releitura idêntica de qualquer versão já registrada -> nada a fazer
            if any(
                v["value_fingerprint"] == vfp and evidence_id_for(v["version_id"], o) in evidence_ids
                for v in versions_by_obs.get(oid, [])
            ):
                continue
            cur = current(oid)
            # (b) mesmo valor da vigente, outro local/documento -> evidência corroborante
            if cur is not None and cur["value_fingerprint"] == vfp:
                role = "primary" if cur["document_id"] == o.document_id else "corroborating"
                ev = evidence_row(cur["version_id"], role)
                if ev["evidence_id"] not in evidence_ids:
                    new_evi.append(ev)
                    evidence_ids.add(ev["evidence_id"])
                continue
            # (c) nova observação, versão justificada, reapresentação inferida ou conflito
            conflict_kind = None
            if cur is None:
                reason = o.version_reason or "original"
                if reason != "original":
                    warn(row, f"versao_sem_original: '{reason}' é a primeira versão registrada desta observação")
                supersedes, seq = None, 1
            else:
                seq = max(v["version_seq"] for v in versions_by_obs[oid]) + 1
                supersedes = cur["version_id"]
                cur_pub = pub_of(cur["document_id"], cur["published_at"])
                new_pub = pub_of(o.document_id, o.published_at)
                case = {
                    "observation_id": oid,
                    "entity_id": o.entity_id,
                    "indicator_id": o.indicator_id,
                    "period_end": str(o.period_end),
                    "perimeter": o.perimeter,
                    "basis": o.basis,
                    "previous_version_id": cur["version_id"],
                    "previous_value": cur["value_raw"],
                    "previous_document_id": cur["document_id"],
                    "previous_published_at": str(cur_pub),
                    "new_value": o.value_raw,
                    "new_document_id": o.document_id,
                    "new_published_at": str(new_pub),
                    "file": row.file,
                    "line": row.line,
                }
                if o.version_reason in ("restatement", "extraction_correction", "source_correction"):
                    reason = o.version_reason
                    result.restatements.append({**case, "reason": reason, "inferred": False})
                elif cur["document_id"] == o.document_id:
                    reason, conflict_kind = "conflicting_value", "same_document"
                elif cur_pub is not None and new_pub is not None and new_pub > cur_pub:
                    reason = "restatement"  # decisão do architect: documento mais recente vigora
                    result.restatements.append({**case, "reason": reason, "inferred": True})
                elif cur_pub is not None and new_pub is not None and new_pub < cur_pub:
                    # B-4: entra em Silver como versão HISTÓRICA (não substitui nem é substituída;
                    # a vigente é a de publicação mais recente — values._apply_current_rule)
                    reason, supersedes = "original", None
                    result.restatements.append(
                        {
                            **case,
                            "reason": "older_document_after_newer",
                            "inferred": True,
                            "stored_as": "historical_version",
                        }
                    )
                else:
                    reason, conflict_kind = "conflicting_value", "different_documents_same_or_unknown_date"
                if conflict_kind:
                    case["kind"] = conflict_kind
                    supersedes = None  # B-3: as duas versões ficam vigentes e marcadas em conflito
            version_id = ids.uuid5("version", oid, vfp, reason, o.document_id, supersedes)
            if conflict_kind:
                vids = sorted([cur["version_id"], version_id])
                new_conflicts.append(
                    {
                        "conflict_id": ids.uuid5("conflict", oid, *vids),
                        "observation_id": oid,
                        "version_ids": json.dumps(vids),
                        "kind": conflict_kind,
                        "detail": json.dumps(case, ensure_ascii=False, default=str),
                        "detected_at": now,
                        "run_id": run_id,
                    }
                )
            if oid not in known_obs:
                new_obs.append(
                    {
                        "observation_id": oid,
                        "entity_id": o.entity_id,
                        "perimeter": o.perimeter,
                        "indicator_id": o.indicator_id,
                        "indicator_version": ind_ver,
                        "period_type": o.period_type,
                        "period_start": o.period_start,
                        "period_end": o.period_end,
                        "basis": o.basis,
                        "nature": o.nature,
                        "source_id": o.source_id,
                        "recorded_at": now,
                        "run_id": run_id,
                    }
                )
                known_obs.add(oid)
            value_text = o.value_text
            if value_text is None and o.value_type in ("categorical", "text"):
                value_text = o.value_raw  # cópia verbatim; sem interpretação
            ver = {
                "version_id": version_id,
                "observation_id": oid,
                "version_seq": seq,
                "value_type": o.value_type,
                "value_raw": o.value_raw,
                "value_num": o.value_num,
                "value_bool": o.value_bool,
                "value_text": value_text,
                "unit_reported": o.unit_reported,
                "scale_reported": o.scale_reported,
                "currency_reported": o.currency_reported,
                "published_at": o.published_at,
                "collected_at": ids.to_utc(o.collected_at),
                "recorded_at": now,
                "document_id": o.document_id,
                "extraction_method": o.extraction_method,
                "extractor": o.extractor,
                "transformation_id": None,
                "version_reason": reason,
                "supersedes_version_id": supersedes,
                "restriction_level": ids.most_restrictive(
                    [doc["restriction_level"], source_restriction(ctx, o.source_id)]
                ),
                "comparability_flags": json.dumps(o.comparability_flags, ensure_ascii=False),
                "notes": o.notes,
                "value_fingerprint": vfp,
                "run_id": run_id,
            }
            new_ver.append(ver)
            versions_by_obs[oid].append(ver)
            ev = evidence_row(version_id, "primary")
            new_evi.append(ev)
            evidence_ids.add(ev["evidence_id"])

        # ---------------------------------------------------------------- notas
        note_ids = set(ex_note["note_id"].to_list())
        new_notes = []
        for row in (r for r in rows if r.kind == "coverage_notes"):
            for w in row.warnings:
                warn(row, w)
            if row.errors:
                reject(row, row.errors)
                continue
            n = row.model
            errs = check_note(n, row.entity_dir, ctx, valid_docs)
            if errs:
                reject(row, errs)
                continue
            nid = ids.uuid5("coverage_note", ids.canonical_json(n.model_dump(mode="json")))
            if nid in note_ids:
                continue
            note_ids.add(nid)
            new_notes.append(
                {
                    **n.model_dump(),
                    "note_id": nid,
                    "collected_at": ids.to_utc(n.collected_at),
                    "staging_file": row.file,
                    "staging_line": row.line,
                    "recorded_at": now,
                    "run_id": run_id,
                }
            )

        # ---------------------------------------------------------------- normalização + commit
        ver_df = schemas.frame("observation_version", new_ver)
        trans_rows, norm_rows = normalize.build(
            ver_df,
            store.read("normalized_value"),
            set(store.read("transformation")["transformation_id"].to_list()),
            run_id,
        )
        frames = {
            "document": schemas.frame(
                "document", [{**d, "recorded_at": now, "run_id": run_id} for d in new_docs.values()]
            ),
            "observation": schemas.frame("observation", new_obs),
            "observation_version": ver_df,
            "evidence": schemas.frame("evidence", new_evi),
            "coverage_note": schemas.frame("coverage_note", new_notes),
            "conflict": schemas.frame("conflict", new_conflicts),
            "transformation": schemas.frame("transformation", trans_rows),
            "normalized_value": schemas.frame("normalized_value", norm_rows),
        }
        result.conflicts = [json.loads(c["detail"]) for c in new_conflicts]
        result.counts = {
            "staging_rows": len(rows),
            "rejected": len(result.rejected),
            **{f"new_{t}": df.height for t, df in frames.items()},
        }
        if dry_run:
            result.counts["dry_run"] = True
        elif strict and result.rejected:
            result.counts["aborted_strict"] = True
        else:
            store.commit(run_id, "ingest", frames, summary=result.counts)
            result.committed = True

    _write_reports(paths, result, dry_run=dry_run)
    return result


def _write_reports(paths: Paths, result: IngestResult, *, dry_run: bool = False) -> None:
    """Simulação (B-8) não escreve em data/quarantine nem data/reports: usa subpastas `dry-run/`."""
    qdir = paths.quarantine / "dry-run" if dry_run else paths.quarantine
    rdir = paths.reports / "dry-run" if dry_run else paths.reports
    if result.rejected:
        qdir.mkdir(parents=True, exist_ok=True)
        q = qdir / f"ingest_{result.run_id}.jsonl"
        with q.open("w", encoding="utf-8", newline="\n") as fh:
            for rec in result.rejected:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        result.quarantine_path = q
    rdir.mkdir(parents=True, exist_ok=True)
    rp = rdir / f"ingest_{result.run_id}.json"
    rp.write_text(
        json.dumps(
            {
                "run_id": result.run_id,
                "committed": result.committed,
                "counts": result.counts,
                "rejection_codes": dict(result.rejection_codes()),
                "restatements": result.restatements,
                "conflicts": result.conflicts,
                "warnings": result.warnings,
                "quarantine": str(result.quarantine_path) if result.quarantine_path else None,
            },
            ensure_ascii=False,
            indent=2,
            default=str,
        ),
        encoding="utf-8",
    )
    result.report_path = rp
