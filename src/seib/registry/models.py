"""Schema do Source & Repository Registry e da Coverage Matrix.

Princípios codificados aqui (ver registry/README.md e ADR-0003):

* Abertura do CÓDIGO (`code_openness`, `code_license`) e abertura dos DADOS
  (`data_openness`, `data_license`) são dimensões independentes.
* Toda entrada carrega ao menos uma evidência verificável e a data da verificação.
* Cobertura "confirmed" exige evidência; "potential" nunca é promovida implicitamente.
"""

from __future__ import annotations

import re
from datetime import date
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, model_validator

ID_PATTERN = r"^[a-z0-9]+(-[a-z0-9]+)*$"
URL_PATTERN = r"^https?://\S+$"
_ISO_DATE = re.compile(r"(?<!\d)20\d\d-\d\d-\d\d(?!\d)")
# Permissões de armazenamento que admitem coleta (portão da Fase 3).
_COLLECTABLE = {"allowed", "allowed_with_conditions", "internal_only", "not_applicable"}


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class EntryType(StrEnum):
    DATA_SOURCE = "data_source"
    API = "api"
    DATASET = "dataset"
    COMMERCIAL_PROVIDER = "commercial_provider"
    OFFICIAL_DOCUMENTATION = "official_documentation"
    REPOSITORY = "repository"
    LIBRARY = "library"


SOURCE_TYPES = frozenset(
    {
        EntryType.DATA_SOURCE,
        EntryType.API,
        EntryType.DATASET,
        EntryType.COMMERCIAL_PROVIDER,
        EntryType.OFFICIAL_DOCUMENTATION,
    }
)
REPOSITORY_TYPES = frozenset({EntryType.REPOSITORY, EntryType.LIBRARY})


class Category(StrEnum):
    FINANCIAL_MARKET = "financial_market"
    CORPORATE_DISCLOSURE = "corporate_disclosure"
    REGULATORY = "regulatory"
    ESG_RATINGS = "esg_ratings"
    ESG_FRAMEWORKS = "esg_frameworks"
    CONTROVERSIES = "controversies"
    CLIMATE = "climate"
    GEOSPATIAL = "geospatial"
    ENVIRONMENTAL = "environmental"
    SOCIAL_LABOR = "social_labor"
    GOVERNANCE = "governance"
    MACROECONOMIC = "macroeconomic"
    SECTOR_FITNESS = "sector_fitness"
    DOCUMENT_PROCESSING = "document_processing"
    DATA_ENGINEERING = "data_engineering"
    SUSTAINABLE_FINANCE = "sustainable_finance"
    FINANCIAL_TOOLING = "financial_tooling"


class AccessType(StrEnum):
    PUBLIC_DOWNLOAD = "public_download"
    PUBLIC_API = "public_api"
    REGISTRATION_REQUIRED = "registration_required"
    COMMERCIAL_API = "commercial_api"
    LICENSED_TERMINAL = "licensed_terminal"
    MANUAL_EXPORT = "manual_export"
    LOCAL_LIBRARY = "local_library"
    WEB_DOCUMENT = "web_document"
    UNKNOWN = "unknown"


class Authentication(StrEnum):
    NONE = "none"
    API_KEY = "api_key"
    OAUTH = "oauth"
    ACCOUNT_LOGIN = "account_login"
    LICENSE_ENTITLEMENT = "license_entitlement"
    UNKNOWN = "unknown"


class Cost(StrEnum):
    FREE = "free"
    FREEMIUM = "freemium"
    PAID = "paid"
    RESTRICTED = "restricted"  # acesso condicionado (programa acadêmico, convênio etc.)
    UNKNOWN = "unknown"


class CodeOpenness(StrEnum):
    OPEN_SOURCE = "open_source"
    SOURCE_AVAILABLE = "source_available"
    PROPRIETARY = "proprietary"
    NOT_APPLICABLE = "not_applicable"


class DataOpenness(StrEnum):
    OPEN = "open"
    OPEN_WITH_CONDITIONS = "open_with_conditions"
    RESTRICTED = "restricted"
    PROPRIETARY = "proprietary"
    NOT_APPLICABLE = "not_applicable"  # ferramenta que não distribui dados
    UNKNOWN = "unknown"


class Permission(StrEnum):
    ALLOWED = "allowed"
    ALLOWED_WITH_CONDITIONS = "allowed_with_conditions"
    INTERNAL_ONLY = "internal_only"
    PROHIBITED = "prohibited"
    UNKNOWN = "unknown"
    NOT_APPLICABLE = "not_applicable"


class RepoActivity(StrEnum):
    ACTIVE = "active"  # commits/releases nos últimos ~6 meses
    MAINTAINED = "maintained"  # atividade nos últimos ~18 meses
    LOW_ACTIVITY = "low_activity"
    ARCHIVED = "archived"
    UNKNOWN = "unknown"
    NOT_APPLICABLE = "not_applicable"


class IntegrationStatus(StrEnum):
    CATALOGED = "cataloged"
    UNDER_EVALUATION = "under_evaluation"
    APPROVED = "approved"
    INTEGRATED = "integrated"
    DEFERRED = "deferred"
    BLOCKED = "blocked"
    REJECTED = "rejected"


class Priority(StrEnum):
    P0 = "P0"  # indispensável para a Fase 2/3
    P1 = "P1"  # alta
    P2 = "P2"  # média
    P3 = "P3"  # baixa / observação


class VerificationStatus(StrEnum):
    VERIFIED = "verified"  # todos os campos conferidos em fonte primária
    PARTIALLY_VERIFIED = "partially_verified"  # há campos "unknown" ou de fonte secundária
    UNVERIFIED = "unverified"


class Evidence(_Strict):
    url: str = Field(pattern=URL_PATTERN)
    note: str = Field(min_length=3, description="O que esta URL comprova.")
    accessed: date


class RegistryEntry(_Strict):
    id: str = Field(pattern=ID_PATTERN)
    name: str = Field(min_length=2)
    entry_type: EntryType
    category: Category
    provider: str = Field(min_length=2)
    url: str = Field(pattern=URL_PATTERN)
    repository: str | None = Field(default=None, pattern=URL_PATTERN)

    code_openness: CodeOpenness
    code_license: str | None = Field(
        default=None, description="Identificador SPDX quando existir; texto livre caso contrário."
    )
    data_openness: DataOpenness
    data_license: str | None = None

    access_type: AccessType
    authentication: Authentication
    cost: Cost

    geographic_coverage: str = Field(min_length=2)
    historical_coverage: str = Field(min_length=2)
    update_frequency: str = Field(min_length=2)

    related_indicators: list[str] = Field(default_factory=list)

    storage_permission: Permission
    redistribution_permission: Permission

    repo_activity: RepoActivity
    repo_activity_note: str | None = None

    integration_status: IntegrationStatus
    priority: Priority
    last_verified: date
    verification_status: VerificationStatus

    evidence: list[Evidence] = Field(min_length=1)
    limitations: str | None = None
    notes: str | None = None

    @property
    def is_repository(self) -> bool:
        return self.entry_type in REPOSITORY_TYPES

    @model_validator(mode="after")
    def _check_consistency(self) -> RegistryEntry:
        errors: list[str] = []
        if self.is_repository:
            if not self.repository:
                errors.append("repository/library exige o campo 'repository'")
            if self.code_openness is CodeOpenness.NOT_APPLICABLE:
                errors.append("repository/library exige 'code_openness' aplicável")
            if self.repo_activity is RepoActivity.NOT_APPLICABLE or not self.repo_activity_note:
                errors.append(
                    "repository/library exige 'repo_activity' e 'repo_activity_note' "
                    "(data do último release/commit verificado)"
                )
            elif not _ISO_DATE.search(self.repo_activity_note):
                errors.append("'repo_activity_note' deve conter ao menos uma data AAAA-MM-DD")
        if self.code_openness is CodeOpenness.OPEN_SOURCE and not self.code_license:
            errors.append("'code_openness: open_source' exige 'code_license'")
        if self.entry_type is EntryType.COMMERCIAL_PROVIDER:
            if self.data_openness in (DataOpenness.OPEN, DataOpenness.NOT_APPLICABLE):
                errors.append("commercial_provider não pode ter data_openness open/not_applicable")
            if self.redistribution_permission is Permission.ALLOWED:
                errors.append(
                    "commercial_provider não pode ter redistribuição 'allowed' sem condições"
                )
        if self.data_openness in (DataOpenness.OPEN, DataOpenness.OPEN_WITH_CONDITIONS):
            if not self.data_license:
                errors.append("dados abertos exigem 'data_license' (licença ou termos de uso)")
        if self.verification_status is VerificationStatus.VERIFIED:
            unknowns = [
                name
                for name in (
                    "access_type",
                    "authentication",
                    "cost",
                    "data_openness",
                    "storage_permission",
                    "redistribution_permission",
                    "repo_activity",
                )
                if getattr(self, name).value == "unknown"
            ]
            unknowns += [
                name
                for name in ("geographic_coverage", "historical_coverage", "update_frequency")
                if getattr(self, name).strip().lower() in ("unknown", "desconhecido", "n/d")
            ]
            if unknowns:
                errors.append(
                    f"'verified' é incompatível com campos unknown: {', '.join(unknowns)}"
                )
        if (
            self.integration_status in (IntegrationStatus.APPROVED, IntegrationStatus.INTEGRATED)
            and self.storage_permission.value not in _COLLECTABLE
        ):
            errors.append(
                f"integration_status '{self.integration_status.value}' exige permissão de "
                f"armazenamento conhecida e não proibida (atual: {self.storage_permission.value})"
            )
        if len(set(self.related_indicators)) != len(self.related_indicators):
            errors.append("'related_indicators' contém itens repetidos")
        if any(e.accessed > self.last_verified for e in self.evidence):
            errors.append("'evidence.accessed' não pode ser posterior a 'last_verified'")
        if self.last_verified > date.today():
            errors.append("'last_verified' não pode estar no futuro")
        if any(e.accessed > date.today() for e in self.evidence):
            errors.append("'evidence.accessed' não pode estar no futuro")
        if errors:
            raise ValueError("; ".join(errors))
        return self


class Pillar(StrEnum):
    ENVIRONMENTAL = "E"
    SOCIAL = "S"
    GOVERNANCE = "G"
    CROSS = "X"  # transversal: ratings, controvérsias, benchmark, financeiro


class IndicatorTheme(_Strict):
    """Tema de indicador PROVISÓRIO.

    Substitui temporariamente os 120 indicadores candidatos do SEIB, que ainda não
    foram importados (Fase 2). Não é a lista oficial de indicadores.
    """

    id: str = Field(pattern=r"^[ESGX]-[A-Z0-9]+(-[A-Z0-9]+)*$")
    pillar: Pillar
    name: str = Field(min_length=2)
    description: str = Field(min_length=5)

    @model_validator(mode="after")
    def _check_prefix(self) -> IndicatorTheme:
        if not self.id.startswith(f"{self.pillar.value}-"):
            raise ValueError("o prefixo do id deve coincidir com o pilar")
        return self


class CoverageLevel(StrEnum):
    CONFIRMED = "confirmed"
    POTENTIAL = "potential"
    INDIRECT = "indirect"
    NOT_AVAILABLE = "not_available"
    UNDER_INVESTIGATION = "under_investigation"


class CoverageLink(_Strict):
    indicator_ref: str
    source_id: str = Field(pattern=ID_PATTERN)
    coverage: CoverageLevel
    rationale: str = Field(min_length=10)
    limitations: str = Field(min_length=5)
    evidence: list[Evidence] = Field(default_factory=list)
    last_verified: date

    @model_validator(mode="after")
    def _confirmed_needs_evidence(self) -> CoverageLink:
        if self.coverage is CoverageLevel.CONFIRMED and not self.evidence:
            raise ValueError("cobertura 'confirmed' exige ao menos uma evidência")
        if self.last_verified > date.today():
            raise ValueError("'last_verified' não pode estar no futuro")
        return self
