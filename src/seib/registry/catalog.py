"""Indicator Registry (120 indicadores SEIB), catálogo FIN-*/CTX-* e entidades.

* `Indicator` preserva VERBATIM as 18 colunas do CSV oficial
  (`registry/indicators/original/SEIB_Data_Dictionary_v1.0.csv`). Nenhuma
  classificação interpretativa é feita aqui; papel no scoring é de outro arquivo.
* `Metric` cataloga as métricas financeiras e de contexto do protocolo de coleta
  (docs/phase-2/02_COLLECTION_PROTOCOL.md §2), fora dos 120.
* `Entity` segue o ADR-0006: `entity_id` interno e opaco; ticker é só um
  identificador externo, com grau de evidência.

Os textos do dicionário NÃO passam por `str_strip_whitespace`: o objetivo é ida e volta
idêntica ao CSV.
"""

from __future__ import annotations

import csv
import hashlib
from enum import StrEnum
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator

INDICATOR_ID_PATTERN = r"^[ESG](0[1-9]|[1-3][0-9]|40)$"
METRIC_ID_PATTERN = r"^(FIN|CTX)-[A-Z0-9]+(-[A-Z0-9]+)*$"
ENTITY_ID_PATTERN = r"^[a-z0-9]+(-[a-z0-9]+)*$"

DICTIONARY_VERSION = "1.0.0"

# Cabeçalho oficial (ordem do CSV) -> nome do campo no registry.
CSV_COLUMNS: dict[str, str] = {
    "ID": "id",
    "Pilar": "pillar",
    "Subcategoria": "subcategory",
    "Indicador (nomenclatura original)": "name_original",
    "Definição operacional proposta": "operational_definition",
    "Fórmula / critério de cálculo candidato": "formula",
    "Unidade": "unit",
    "Direção para avaliação": "direction",
    "Natureza da métrica": "metric_nature",
    "Granularidade preferencial": "preferred_granularity",
    "Periodicidade preferencial": "preferred_periodicity",
    "Uso proposto no modelo": "proposed_use",
    "Denominadores e variáveis de controle": "denominators_and_controls",
    "Regras de comparabilidade e interpretação": "comparability_rules",
    "Risco de sobreposição / dupla contagem": "double_counting_risk",
    "Fontes prioritárias a investigar": "sources_to_investigate",
    "Disponibilidade de dados": "data_availability",
    "Status da definição": "definition_status",
}
PILLAR_BY_PREFIX = {"E": "Environmental", "S": "Social", "G": "Governance"}


class _Verbatim(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=False, frozen=True)


class Indicator(_Verbatim):
    """Um dos 120 indicadores candidatos, com as 18 colunas originais verbatim."""

    id: str = Field(pattern=INDICATOR_ID_PATTERN)
    pillar: str
    subcategory: str
    name_original: str = Field(min_length=1)
    operational_definition: str
    formula: str
    unit: str
    direction: str
    metric_nature: str
    preferred_granularity: str
    preferred_periodicity: str
    proposed_use: str
    denominators_and_controls: str
    comparability_rules: str
    double_counting_risk: str
    sources_to_investigate: str
    data_availability: str
    definition_status: str
    # Metadados do registry (não fazem parte do CSV).
    version: str = Field(pattern=r"^\d+\.\d+\.\d+$")
    status: Literal["candidate", "approved", "retired"]
    source_file: str
    source_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    source_row: int = Field(ge=2, description="Linha no CSV (1 = cabeçalho).")

    @property
    def pillar_code(self) -> str:
        return self.id[0]

    @model_validator(mode="after")
    def _pillar_matches_prefix(self) -> Indicator:
        if PILLAR_BY_PREFIX[self.id[0]] != self.pillar:
            raise ValueError(f"pilar '{self.pillar}' não coincide com o prefixo de {self.id}")
        return self

    def csv_row(self) -> list[str]:
        return [getattr(self, field) for field in CSV_COLUMNS.values()]


class UnitKind(StrEnum):
    MONETARY = "monetary"
    COUNT = "count"
    AREA = "area"
    RATIO = "ratio"
    CATEGORICAL = "categorical"


class Metric(BaseModel):
    """Métrica financeira ou de contexto (FIN-*/CTX-*), fora dos 120 indicadores."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, frozen=True)

    id: str = Field(pattern=METRIC_ID_PATTERN)
    name: str = Field(min_length=2)
    unit_kind: UnitKind
    period_type: Literal["fiscal_year", "instant"]
    collection: Literal["collected", "derived"]
    derivation: str | None = Field(
        default=None, description="Para 'derived': regra em config/calculations.yaml ou 'pending'."
    )
    version: str = Field(pattern=r"^\d+\.\d+\.\d+$")
    status: Literal["candidate", "approved", "retired"]
    notes: str | None = None

    @model_validator(mode="after")
    def _derived_needs_derivation(self) -> Metric:
        if self.collection == "derived" and not self.derivation:
            raise ValueError("métrica 'derived' exige 'derivation'")
        return self


class EvidenceGrade(StrEnum):
    PRIMARY = "primary"
    SECONDARY = "secondary"
    INFERRED = "inferred"
    UNKNOWN = "unknown"


class EntityFact(BaseModel):
    """Um atributo de entidade com grau de evidência; desconhecido é `unknown`."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, frozen=True)

    value: str = Field(min_length=1)
    grade: EvidenceGrade
    source: str | None = None
    note: str | None = None

    @model_validator(mode="after")
    def _unknown_consistency(self) -> EntityFact:
        if (self.value == "unknown") != (self.grade is EvidenceGrade.UNKNOWN):
            raise ValueError("value 'unknown' se e somente se grade 'unknown'")
        if self.grade in (EvidenceGrade.PRIMARY, EvidenceGrade.SECONDARY) and not self.source:
            raise ValueError("fato primary/secondary exige 'source'")
        return self


class ExternalIdentifier(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, frozen=True)

    type: Literal["ticker", "cik", "cnpj", "cvm_code", "lei", "isin", "company_number"]
    value: str = Field(min_length=1)
    grade: EvidenceGrade
    source: str | None = None
    note: str | None = None


class Entity(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, frozen=True)

    entity_id: str = Field(pattern=ENTITY_ID_PATTERN)
    display_name: str = Field(min_length=2)
    entity_type: Literal["group", "legal_entity", "establishment"]
    parent_entity_id: str | None = None
    # b3_adjusted: universo B3 ajustado (grupo de comparação separado; ADR-0009 §7)
    peer_group: Literal["focal", "core", "complementary", "extended", "b3_adjusted"]
    role: str = Field(min_length=3)
    legal_name: EntityFact
    country_hq: EntityFact
    presentation_currency: EntityFact
    fiscal_year_end: EntityFact
    accounting_standard: EntityFact
    identifiers: list[ExternalIdentifier] = Field(default_factory=list)
    as_of: str
    notes: str | None = None
    # Nota: `sats` coincide textualmente com o ticker SATS, mas é um id interno opaco
    # fixado pelo protocolo; identidade nunca é resolvida pelo ticker (ADR-0006).


# --------------------------------------------------------------------------- importador


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_dictionary_csv(csv_path: Path) -> list[list[str]]:
    """Lê o CSV oficial (UTF-8 com BOM) e confere o cabeçalho exato."""
    with Path(csv_path).open(encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.reader(fh))
    if not rows or rows[0] != list(CSV_COLUMNS):
        raise ValueError("cabeçalho do CSV difere das 18 colunas oficiais")
    bad = [i + 1 for i, r in enumerate(rows) if len(r) != len(CSV_COLUMNS)]
    if bad:
        raise ValueError(f"linhas com número de colunas diferente de 18: {bad}")
    return rows


def build_dictionary(csv_path: Path, repo_root: Path) -> dict:
    """Converte o CSV oficial em documento YAML determinístico (sem interpretação)."""
    csv_path = Path(csv_path)
    rows = read_dictionary_csv(csv_path)
    digest = sha256_file(csv_path)
    rel = csv_path.resolve().relative_to(Path(repo_root).resolve()).as_posix()
    indicators = []
    for line_no, row in enumerate(rows[1:], start=2):
        rec = dict(zip(CSV_COLUMNS.values(), row, strict=True))
        rec.update(
            version=DICTIONARY_VERSION,
            status="candidate",
            source_file=rel,
            source_sha256=digest,
            source_row=line_no,
        )
        indicators.append(Indicator.model_validate(rec).model_dump(mode="json"))
    return {
        "source": {
            "file": rel,
            "sha256": digest,
            "dictionary_version": DICTIONARY_VERSION,
            "columns": dict(CSV_COLUMNS),
            "note": (
                "Gerado por `seib-registry import-indicators`. Não edite à mão: os 18 "
                "campos são cópia verbatim do CSV oficial."
            ),
        },
        "indicators": indicators,
    }


def dump_dictionary(doc: dict) -> str:
    return yaml.safe_dump(doc, allow_unicode=True, sort_keys=False, width=10**9)


def load_dictionary_file(path: Path) -> tuple[dict, list[Indicator]]:
    doc = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    if not isinstance(doc, dict) or set(doc) != {"source", "indicators"}:
        raise ValueError(f"{Path(path).name}: esperado mapeamento com chaves 'source' e 'indicators'")
    return doc["source"], [Indicator.model_validate(r) for r in doc["indicators"] or []]
