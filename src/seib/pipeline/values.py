"""Visão de valores (todas as versões e as vigentes) sobre Silver, via DuckDB.

`current_values()` é a interface prevista para o motor de avaliação que virá depois:
uma linha por versão vigente e não rejeitada, com valor normalizado, natureza, estado de
verificação, perímetro, base, classe de evidência e nível de restrição.

Classe de evidência (metodologia §8; regra do piloto, documentada em
docs/phase-2/03_CONTRACT_REVIEW.md §4):
    A  documento da própria entidade marcado no manifesto como auditado/assegurado
       (`assurance_level` audited, reasonable_assurance ou limited_assurance)
    B  documento da própria entidade (issuer_entity_id = entity_id) de tipo formal
       (annual_report, sustainability_report, financial_statements, regulatory_filing,
       proxy_statement, structured_dataset), com evidência localizada
    C  documento de terceiro institucional: emissor diferente da entidade, ou emissor
       vazio com fonte de categoria institucional no Source Registry, ou emissor vazio em
       `structured_dataset` (lote regulatório compartilhado, ex.: CVM FRE/DFP)
    D  natureza `estimated` (estimativa própria documentada)
    E  demais casos: evidência não localizada, página de RI/outro, emissor desconhecido
    calculated: a PIOR classe entre os insumos (E se não houver insumo rastreável)
"""

from __future__ import annotations

import json
from datetime import date

import duckdb
import polars as pl

from seib.pipeline import normalize, schemas
from seib.pipeline.storage import SilverStore
from seib.registry.loader import Registry

FORMAL_DOC_TYPES = {
    "annual_report",
    "sustainability_report",
    "financial_statements",
    "regulatory_filing",
    "proxy_statement",
    "structured_dataset",
}
ASSURED = {"audited", "reasonable_assurance", "limited_assurance"}
INSTITUTIONAL_CATEGORIES = {
    "regulatory",
    "climate",
    "geospatial",
    "environmental",
    "macroeconomic",
    "social_labor",
    "controversies",
}

_DUCK_TYPES = {pl.String: "VARCHAR", pl.Float64: "DOUBLE", pl.Int64: "BIGINT", pl.Boolean: "BOOLEAN", pl.Date: "DATE"}


def connect(store: SilverStore, tables: list[str]) -> duckdb.DuckDBPyConnection:
    """Conexão DuckDB em memória com uma visão por tabela de Silver (só partes comprometidas)."""
    con = duckdb.connect()
    for t in tables:
        parts = [p.as_posix() for p in store.parts(t)]
        if parts:
            con.execute(f"CREATE VIEW {t} AS SELECT * FROM read_parquet({parts!r}, union_by_name=true)")
        else:
            cols = ", ".join(
                f"{c} {'TIMESTAMP' if isinstance(dt, pl.Datetime) else _DUCK_TYPES[dt]}"
                for c, dt in schemas.SCHEMAS[t].items()
            )
            con.execute(f"CREATE TABLE {t} ({cols})")
    return con


_SQL = """
WITH superseded AS (
    -- B-3: versão `conflicting_value` não substitui a outra (as duas ficam vigentes, em conflito)
    SELECT DISTINCT supersedes_version_id AS vid FROM observation_version
    WHERE supersedes_version_id IS NOT NULL AND coalesce(version_reason, '') <> 'conflicting_value'),
ver AS (
    SELECT version_id, outcome FROM (
        SELECT version_id, outcome, row_number() OVER (
            PARTITION BY version_id ORDER BY verified_at DESC, recorded_at DESC, verification_id) AS rn
        FROM verification_event) WHERE rn = 1),
nv AS (
    SELECT n.version_id, n.value_normalized, n.unit_normalized, n.currency_normalized
    FROM normalized_value n JOIN transformation t USING (transformation_id)
    WHERE t.transform_version = $tv),
ev AS (
    SELECT version_id,
           bool_or(located) AS has_located_evidence,
           count(*) AS n_evidence,
           arg_min(coalesce('p.' || CAST(page AS VARCHAR), table_ref, section), evidence_id)
               FILTER (WHERE role = 'primary') AS evidence_location
    FROM evidence GROUP BY version_id)
SELECT o.observation_id, o.entity_id, o.perimeter, o.indicator_id, o.indicator_version,
       o.period_type, o.period_start, o.period_end, o.basis, o.nature, o.source_id,
       v.version_id, v.version_seq, v.value_type, v.value_raw, v.value_num, v.value_bool, v.value_text,
       v.unit_reported, v.scale_reported, v.currency_reported, v.published_at, v.document_id,
       v.extraction_method, v.extractor, v.transformation_id, v.version_reason,
       v.supersedes_version_id, v.restriction_level, v.comparability_flags,
       (v.version_id NOT IN (SELECT vid FROM superseded)) AS is_current,
       coalesce(ver.outcome, 'unverified') AS verification_status,
       nv.value_normalized, nv.unit_normalized, nv.currency_normalized,
       coalesce(ev.has_located_evidence, false) AS has_located_evidence,
       coalesce(ev.n_evidence, 0) AS n_evidence, ev.evidence_location,
       d.doc_type, d.issuer_entity_id, d.assurance_level, d.published_at AS doc_published_at
FROM observation_version v
JOIN observation o USING (observation_id)
LEFT JOIN ver USING (version_id)
LEFT JOIN nv USING (version_id)
LEFT JOIN ev USING (version_id)
LEFT JOIN document d ON d.document_id = v.document_id
-- B-2: derivações do scoring gravadas em Silver antes da auditoria ficam preservadas
-- (somente acréscimo), mas não fazem parte da visão de valores nem da Coverage Matrix
WHERE coalesce(v.extractor, '') NOT LIKE 'seib.scoring.derive@%'
ORDER BY o.entity_id, o.indicator_id, o.period_end, o.perimeter, v.version_seq, v.version_id
"""

TABLES = [
    "observation",
    "observation_version",
    "verification_event",
    "normalized_value",
    "transformation",
    "transformation_input",
    "evidence",
    "document",
    "conflict",
]


def _base_class(r: dict, categories: dict[str, str]) -> str:
    if r["nature"] == "estimated":
        return "D"
    if not r["has_located_evidence"] or r["doc_type"] in (None, "ir_page", "other"):
        return "E"
    issuer = r["issuer_entity_id"]
    if issuer is not None and issuer != r["entity_id"]:
        return "C"
    if issuer is None:
        # Lote anual compartilhado de fonte regulatória estruturada (ex.: zip CVM FRE/DFP com
        # todas as companhias): sem emissor único por construção; não é rebaixado (architect,
        # 2026-11-16) — classe de fonte institucional/regulatória.
        if r["doc_type"] == "structured_dataset":
            return "C"
        return "C" if categories.get(r["source_id"]) in INSTITUTIONAL_CATEGORIES else "E"
    if r["doc_type"] not in FORMAL_DOC_TYPES:
        return "E"
    return "A" if r["assurance_level"] in ASSURED else "B"


def _apply_current_rule(recs: list[dict]) -> None:
    """Vigente = versão não substituída E de publicação mais recente entre as não substituídas da
    mesma observação (B-4: reapresentação de documento mais antigo entra como versão histórica
    não vigente). Empate (mesmo documento, datas iguais ou desconhecidas) -> todas vigentes."""
    heads: dict[str, list[dict]] = {}
    for r in recs:
        if r["is_current"]:
            heads.setdefault(r["observation_id"], []).append(r)
    for hs in heads.values():
        if len(hs) < 2:
            continue
        pubs = [h["doc_published_at"] or h["published_at"] for h in hs]
        known = [x for x in pubs if x is not None]
        if not known:
            continue
        top = max(known)
        for h, pub in zip(hs, pubs, strict=True):
            h["is_current"] = pub == top


def _unresolved_conflicts(groups: list[list[str]], by_vid: dict[str, dict]) -> set[str]:
    """Conflito se resolve quando UMA versão tem última verificação `confirmed` e todas as
    outras `rejected` (B-3); senão todas as versões do grupo seguem em conflito."""
    out: set[str] = set()
    for vids in groups:
        st = {v: (by_vid[v]["verification_status"] if v in by_vid else None) for v in vids}
        confirmed = [v for v, s in st.items() if s == "confirmed"]
        if len(confirmed) == 1 and all(s == "rejected" for v, s in st.items() if v != confirmed[0]):
            continue
        out.update(vids)
    return out


def all_versions(store: SilverStore, registry: Registry) -> pl.DataFrame:
    con = connect(store, TABLES)
    try:
        cur = con.execute(_SQL, {"tv": normalize.TRANSFORM_VERSION})
        cols = [c[0] for c in cur.description]
        rows = cur.fetchall()
        inputs = con.execute("SELECT transformation_id, input_version_id FROM transformation_input").fetchall()
        conflict_groups = [json.loads(j) for (j,) in con.execute("SELECT version_ids FROM conflict").fetchall()]
    finally:
        con.close()
    recs = [dict(zip(cols, r, strict=True)) for r in rows]
    _apply_current_rule(recs)
    conflict_vids = _unresolved_conflicts(conflict_groups, {r["version_id"]: r for r in recs})
    categories = {s.id: s.category.value for s in registry.sources}
    by_tid: dict[str, list[str]] = {}
    for tid, vid in inputs:
        by_tid.setdefault(tid, []).append(vid)
    cls: dict[str, str] = {}
    for r in recs:
        if r["nature"] != "calculated":
            cls[r["version_id"]] = _base_class(r, categories)
    # calculados (possivelmente encadeados): pior classe dos insumos, em passes sucessivos
    pending = [r for r in recs if r["nature"] == "calculated"]
    for _ in range(len(pending) + 1):
        left = []
        for r in pending:
            ins = by_tid.get(r["transformation_id"], [])
            if all(i in cls for i in ins):
                cls[r["version_id"]] = max((cls[i] for i in ins), default="E")
            else:
                left.append(r)
        if not left or len(left) == len(pending):
            break
        pending = left
    pillar = {i.id: i.pillar_code for i in registry.indicators}
    for r in recs:
        r["evidence_class"] = cls.get(r["version_id"], "E")
        r["indicator_kind"] = "dictionary" if r["indicator_id"] in pillar else "metric"
        r["pillar"] = pillar.get(r["indicator_id"], "X")
        annual = r["period_type"] in ("fiscal_year", "instant")
        r["fiscal_year"] = r["period_end"].year if annual and isinstance(r["period_end"], date) else None
        r["perimeter_unstated"] = r["perimeter"] == "unstated"
        r["in_conflict"] = r["version_id"] in conflict_vids
    schema = {
        "observation_id": pl.String,
        "entity_id": pl.String,
        "perimeter": pl.String,
        "indicator_id": pl.String,
        "indicator_version": pl.String,
        "period_type": pl.String,
        "period_start": pl.Date,
        "period_end": pl.Date,
        "basis": pl.String,
        "nature": pl.String,
        "source_id": pl.String,
        "version_id": pl.String,
        "version_seq": pl.Int64,
        "value_type": pl.String,
        "value_raw": pl.String,
        "value_num": pl.Float64,
        "value_bool": pl.Boolean,
        "value_text": pl.String,
        "unit_reported": pl.String,
        "scale_reported": pl.String,
        "currency_reported": pl.String,
        "published_at": pl.Date,
        "document_id": pl.String,
        "extraction_method": pl.String,
        "extractor": pl.String,
        "transformation_id": pl.String,
        "version_reason": pl.String,
        "supersedes_version_id": pl.String,
        "restriction_level": pl.String,
        "comparability_flags": pl.String,
        "is_current": pl.Boolean,
        "verification_status": pl.String,
        "value_normalized": pl.Float64,
        "unit_normalized": pl.String,
        "currency_normalized": pl.String,
        "has_located_evidence": pl.Boolean,
        "n_evidence": pl.Int64,
        "evidence_location": pl.String,
        "doc_type": pl.String,
        "issuer_entity_id": pl.String,
        "assurance_level": pl.String,
        "evidence_class": pl.String,
        "indicator_kind": pl.String,
        "pillar": pl.String,
        "fiscal_year": pl.Int64,
        "perimeter_unstated": pl.Boolean,
        "in_conflict": pl.Boolean,
    }
    if not recs:
        return pl.DataFrame(schema=schema)
    return pl.DataFrame({k: [r[k] for r in recs] for k in schema}, schema=schema)


VALUE_COLUMNS = [
    "entity_id",
    "indicator_id",
    "indicator_kind",
    "pillar",
    "fiscal_year",
    "period_type",
    "period_start",
    "period_end",
    "perimeter",
    "basis",
    "nature",
    "source_id",
    "value_type",
    "value_normalized",
    "unit_normalized",
    "currency_normalized",
    "value_bool",
    "value_text",
    "verification_status",
    "evidence_class",
    "restriction_level",
    "perimeter_unstated",
    "in_conflict",
    "comparability_flags",
    "has_located_evidence",
    "evidence_location",
    "document_id",
    "extraction_method",
    "observation_id",
    "version_id",
    "version_seq",
]


def current_values(
    store: SilverStore, registry: Registry, *, include_rejected: bool = False, include_conflicts: bool = False
) -> pl.DataFrame:
    """Valores vigentes por indicador × entidade × período (insumo do motor de avaliação).

    Exclui versões cuja última verificação é `rejected` (salvo `include_rejected`) e versões
    em `conflict` não resolvido (valores divergentes sem critério de escolha).
    Não converte moeda, não imputa e não agrega: dado ausente simplesmente não aparece.
    """
    df = all_versions(store, registry).filter(pl.col("is_current"))
    if not include_rejected:
        df = df.filter(pl.col("verification_status") != "rejected")
    if not include_conflicts:
        df = df.filter(~pl.col("in_conflict"))
    return df.select(VALUE_COLUMNS)
