"""Regras de integridade do contrato de dados v1 (§6), aplicadas linha a linha.

Cada função devolve a lista de motivos de rejeição (vazia = aceita). Os motivos têm a
forma `codigo: detalhe` para permitir contagem por código no relatório de quarentena.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path

from seib.pipeline import ids
from seib.pipeline.staging import StagedCoverageNote, StagedDocument, StagedObservation
from seib.registry.catalog import Indicator, Metric, UnitKind, sha256_file
from seib.registry.loader import Registry
from seib.registry.models import Permission


@dataclass
class Context:
    registry: Registry
    project_root: Path
    data_root: Path
    now: datetime
    _hash_cache: dict[tuple[str, int, float], str] = field(default_factory=dict)

    def __post_init__(self):
        self.sources = {s.id: s for s in self.registry.sources}
        self.entity_ids = {e.entity_id for e in self.registry.entities}
        self.catalog: dict[str, Indicator | Metric] = {i.id: i for i in self.registry.indicators}
        self.catalog.update({m.id: m for m in self.registry.metrics})

    def indicator_version(self, indicator_id: str) -> str | None:
        item = self.catalog.get(indicator_id)
        return item.version if item else None

    def file_sha256(self, path: Path) -> str:
        st = path.stat()
        key = (str(path), st.st_size, st.st_mtime)
        if key not in self._hash_cache:
            self._hash_cache[key] = sha256_file(path)
        return self._hash_cache[key]


def check_source(source_id: str | None, ctx: Context) -> list[str]:
    if not source_id:
        return ["fonte_ausente: source_id vazio"]
    if any(m in source_id.lower() for m in ids.BLOCKED_SOURCE_MARKERS):
        return [f"fonte_bloqueada: {source_id} (FactSet/LSEG bloqueados no piloto)"]
    src = ctx.sources.get(source_id)
    if src is None:
        return [f"fonte_desconhecida: {source_id} não está no Source Registry"]
    if src.storage_permission is Permission.PROHIBITED:
        return [f"fonte_proibida: {source_id} tem storage_permission prohibited"]
    if any(m in src.provider.lower() for m in ids.BLOCKED_SOURCE_MARKERS):
        return [f"fonte_bloqueada: provedor de {source_id} bloqueado no piloto"]
    return []


def resolve_local_path(local_path: str, ctx: Context) -> Path | None:
    raw = Path(local_path)
    candidates = (
        [raw] if raw.is_absolute() else [ctx.project_root / raw, ctx.data_root / raw, ctx.data_root.parent / raw]
    )
    for c in candidates:
        if c.is_file():
            return c.resolve()
    return None


def check_document(doc: StagedDocument, ctx: Context) -> list[str]:
    errors = check_source(doc.source_id, ctx)
    if doc.issuer_entity_id and doc.issuer_entity_id not in ctx.entity_ids:
        errors.append(f"entidade_desconhecida: issuer_entity_id {doc.issuer_entity_id}")
    day = doc.collected_at.date()
    if is_future_day(day, ctx):
        errors.append("data_futura: dia de collected_at posterior a hoje")
    if doc.published_at and doc.published_at > day:
        errors.append("datas_incoerentes: published_at posterior a collected_at")
    path = resolve_local_path(doc.local_path, ctx)
    data_root = ctx.data_root.resolve()
    if path is None:
        errors.append(f"arquivo_ausente: {doc.local_path}")
    else:
        if not path.is_relative_to(data_root):
            errors.append(f"arquivo_fora_de_data: {path} (documentos ficam em data/raw ou data/restricted)")
        restricted_dir = data_root / "restricted"
        if path.is_relative_to(restricted_dir) and doc.restriction_level != "restricted":
            errors.append("restricao_incoerente: arquivo em data/restricted exige restriction_level restricted")
        digest = ctx.file_sha256(path)
        if digest != doc.document_id:
            errors.append(f"hash_divergente: arquivo {digest[:12]}… ≠ document_id {doc.document_id[:12]}…")
        if doc.bytes is not None and path.stat().st_size != doc.bytes:
            errors.append(f"tamanho_divergente: {path.stat().st_size} ≠ bytes {doc.bytes}")
    if doc.origin_url.startswith("user-provided:") and doc.restriction_level != "restricted":
        errors.append("restricao_incoerente: origin_url user-provided exige restriction_level restricted")
    return errors


def is_monetary(obs: StagedObservation, item) -> bool:
    if isinstance(item, Metric) and item.unit_kind is UnitKind.MONETARY:
        return True
    return bool(obs.unit_reported and ids.CURRENCY_RE.match(obs.unit_reported.strip()))


# Métrica derivada (ex.: margem) só entra quando PUBLICADA pela empresa. `adjusted` é aceito
# (pendência C-17, 2026-11-16) e marcado: o ajuste é definido pela empresa, não pela plataforma,
# e é observação distinta da `as_reported` (basis faz parte da chave; nada se funde).
PUBLISHED_DERIVED_BASES = ("as_reported", "adjusted")
ADJUSTED_DERIVED_FLAG = "published adjusted metric (company-defined adjustments; not comparable with as_reported)"


def has_located_evidence(page, table_ref, section, text_excerpt=None) -> bool:
    """Localizada = página do PDF, ou tabela/tag/arquivo-linha, ou seção (HTML/estruturado).

    Decisão do architect (2026-11-16): `page` nulo é válido com `section` ou `table_ref`.
    """
    return bool(page) or bool(table_ref) or bool(section)


def is_future_day(day, ctx: Context) -> bool:
    """Decisão do architect (2026-11-16): comparar por DATA, não por instante. O dia é o
    escrito pelo coletor (no fuso declarado); futuro = posterior ao dia corrente em
    qualquer fuso (UTC+14), para não depender do fuso da máquina."""
    return day > (ctx.now + timedelta(hours=14)).date()


def check_observation(obs: StagedObservation, entity_dir: str, ctx: Context, documents: dict[str, dict]) -> list[str]:
    e: list[str] = []
    # 1. referências
    if obs.entity_id not in ctx.entity_ids:
        e.append(f"entidade_desconhecida: {obs.entity_id}")
    if obs.entity_id != entity_dir:
        e.append(f"entidade_fora_da_pasta: {obs.entity_id} em staging/{entity_dir}")
    item = ctx.catalog.get(obs.indicator_id)
    if item is None:
        e.append(f"indicador_desconhecido: {obs.indicator_id}")
    elif isinstance(item, Metric) and item.collection == "derived" and obs.basis not in PUBLISHED_DERIVED_BASES:
        e.append(
            f"metrica_derivada: {obs.indicator_id} é calculada pela plataforma; só entra publicada, "
            f"com basis {' ou '.join(PUBLISHED_DERIVED_BASES)}"
        )
    if item is not None and obs.indicator_version and obs.indicator_version != item.version:
        e.append(f"versao_indicador: {obs.indicator_version} ≠ registry {item.version}")
    e += check_source(obs.source_id, ctx)
    doc = documents.get(obs.document_id)
    if doc is None:
        e.append(f"documento_invalido_ou_ausente: {obs.document_id[:12]}… (não está no manifesto válido)")
    elif doc["source_id"] != obs.source_id:
        e.append(f"fonte_documento_divergente: documento é de {doc['source_id']}, linha diz {obs.source_id}")
    # 2. vocabulário de identidade
    if not ids.PERIMETER_RE.match(obs.perimeter):
        e.append(f"perimetro_invalido: {obs.perimeter!r}")
    # 3. tempo
    if obs.period_start > obs.period_end:
        e.append("periodo_invertido: period_start > period_end")
    if obs.period_type == "instant" and obs.period_start != obs.period_end:
        e.append("periodo_instant: instant exige period_start = period_end")
    day = obs.collected_at.date()
    if is_future_day(obs.period_end, ctx):
        e.append("data_futura: period_end no futuro")
    if is_future_day(day, ctx):
        e.append("data_futura: dia de collected_at posterior a hoje")
    if obs.published_at and obs.published_at > day:
        e.append("datas_incoerentes: published_at posterior a collected_at")
    # 4. valor
    if obs.value_raw is None:
        e.append("valor_ausente: value_raw vazio (dado ausente vira nota de cobertura, nunca zero)")
    if obs.value_type == "numeric":
        if obs.value_num is None:
            e.append("valor_ausente: numeric sem value_num (dado ausente vira nota de cobertura, nunca zero)")
        if not obs.unit_reported:
            e.append("unidade_ausente: numeric exige unit_reported")
        if obs.scale_reported not in ids.SCALES:
            e.append(f"escala_invalida: {obs.scale_reported!r} (units/thousands/millions/billions)")
        if item is not None and is_monetary(obs, item):
            if not obs.currency_reported or not ids.CURRENCY_RE.match(obs.currency_reported):
                e.append("moeda_ausente: valor monetário exige currency_reported (ISO 4217)")
    elif obs.value_type == "boolean" and obs.value_bool is None:
        e.append("valor_ausente: boolean exige value_bool")
    # 5. evidência
    if not has_located_evidence(obs.page, obs.table_ref, obs.section, obs.text_excerpt):
        e.append("evidencia_nao_localizada: exige page, table_ref ou section")
    # 6/7. natureza × método
    if obs.nature not in ids.STAGING_NATURES:
        e.append(f"natureza_invalida_no_staging: {obs.nature} (coletores não calculam nem estimam)")
    if obs.extraction_method not in ids.EXTRACTION_METHODS:
        e.append(f"metodo_invalido: {obs.extraction_method}")
    if obs.nature == "ai_extracted" and obs.extraction_method != "ai_extraction":
        e.append("natureza_metodo_incompativeis: ai_extracted exige extraction_method ai_extraction")
    if obs.nature == "reported" and obs.extraction_method == "ai_extraction":
        e.append("natureza_metodo_incompativeis: reported é incompatível com ai_extraction")
    return e


def check_note(note: StagedCoverageNote, entity_dir: str, ctx: Context, documents: dict[str, dict]) -> list[str]:
    e: list[str] = []
    if note.entity_id not in ctx.entity_ids:
        e.append(f"entidade_desconhecida: {note.entity_id}")
    if note.entity_id != entity_dir:
        e.append(f"entidade_fora_da_pasta: {note.entity_id} em staging/{entity_dir}")
    if note.indicator_id not in ctx.catalog:
        e.append(f"indicador_desconhecido: {note.indicator_id}")
    if note.source_id:
        e += check_source(note.source_id, ctx)
    if note.document_id and note.document_id not in documents:
        e.append(f"documento_invalido_ou_ausente: {note.document_id[:12]}…")
    if note.status == "not_available" and not (note.document_id and note.evidence_location):
        e.append("not_available_sem_leitura: exige document_id e evidence_location (seção lida)")
    if is_future_day(note.collected_at.date(), ctx):
        e.append("data_futura: dia de collected_at posterior a hoje")
    return e


def check_silver_integrity(store) -> list[str]:
    """Invariantes de Silver: chaves únicas, versões encadeadas, uma vigente por observação
    (salvo históricas e conflitos registrados),
    evidência para não calculadas, insumos para calculadas."""
    import json

    import polars as pl

    from seib.pipeline import schemas

    problems: list[str] = []
    tables = {t: store.read(t) for t in schemas.SCHEMAS}
    for t, df in tables.items():
        keys = list(schemas.PRIMARY_KEYS[t])
        dup = df.group_by(keys).len().filter(pl.col("len") > 1)
        if dup.height:
            problems.append(f"{t}: {dup.height} chave(s) duplicada(s)")
    ver, obs = tables["observation_version"], tables["observation"]
    vids = set(ver["version_id"].to_list())
    orphan = ver.join(obs.select("observation_id"), on="observation_id", how="anti")
    if orphan.height:
        problems.append(f"observation_version: {orphan.height} versão(ões) sem observação")
    sup = [s for s in ver["supersedes_version_id"].drop_nulls().to_list() if s not in vids]
    if sup:
        problems.append(f"observation_version: {len(sup)} supersedes_version_id inexistente(s)")
    superseded = set(ver["supersedes_version_id"].drop_nulls().to_list())
    # Regra de vigência (B-3/B-4, notas 04 §18): vigente = não substituída E de publicação mais
    # recente entre as não substituídas; versões mais antigas não substituídas são HISTÓRICAS
    # (reapresentação de documento anterior) e não violam a invariante; empate só é aceito
    # quando todas as versões empatadas estão num registro de conflito.
    cur = ver.filter(~pl.col("version_id").is_in(list(superseded)))
    latest = cur.with_columns(pl.col("published_at").max().over("observation_id").alias("_max_pub")).filter(
        pl.col("_max_pub").is_null() | (pl.col("published_at") == pl.col("_max_pub")) | pl.col("published_at").is_null()
    )
    in_conflict = {v for s in tables["conflict"]["version_ids"].drop_nulls().to_list() for v in json.loads(s)}
    multi = (
        latest.with_columns(pl.col("version_id").is_in(list(in_conflict)).alias("_conf"))
        .group_by("observation_id")
        .agg(pl.len().alias("n"), pl.col("_conf").all().alias("all_conf"))
        .filter((pl.col("n") > 1) & ~pl.col("all_conf"))
    )
    if multi.height:
        problems.append(f"{multi.height} observação(ões) com mais de uma versão vigente")
    nat = ver.join(obs.select("observation_id", "nature"), on="observation_id", how="left")
    ev_v = set(tables["evidence"]["version_id"].to_list())
    no_ev = nat.filter(pl.col("nature").is_in(["reported", "ai_extracted"]) & ~pl.col("version_id").is_in(list(ev_v)))
    if no_ev.height:
        problems.append(f"{no_ev.height} versão(ões) reported/ai_extracted sem evidência")
    ti = set(tables["transformation_input"]["transformation_id"].to_list())
    calc = nat.filter(pl.col("nature").is_in(["calculated", "estimated"]))
    bad = calc.filter(pl.col("transformation_id").is_null() | ~pl.col("transformation_id").is_in(list(ti)))
    if bad.height:
        problems.append(f"{bad.height} versão(ões) calculated/estimated sem transformação com insumos")
    return problems
