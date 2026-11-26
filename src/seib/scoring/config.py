"""Carga e validação (Pydantic) da configuração do motor, dos papéis dos indicadores e
da tabela de insumos harmonizados.

Cada arquivo é lido como bytes e identificado por versão + SHA-256; essas identidades
são gravadas em todas as saídas (reprodutibilidade: mesma configuração e mesmos insumos
-> mesmo resultado; configuração diferente -> resultado diferente e rastreável).
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

import yaml
from pydantic import AliasChoices, BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator

PILLARS = ("E", "S", "G")


class ScoringConfigError(Exception):
    """Configuração, papéis ou tabela harmonizada inválidos."""


# ----------------------------------------------------------------------------- pilot config
class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Universe(_Strict):
    reference_set: list[str] = Field(min_length=1)
    positioned_only: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def _disjoint(self) -> Universe:
        both = set(self.reference_set) & set(self.positioned_only)
        if both:
            raise ValueError(f"entidades no conjunto de referência e em positioned_only: {sorted(both)}")
        return self


class BoardSnapshotRule(_Strict):
    max_months_after_fiscal_year_end: int = Field(ge=0, le=12)
    pick: Literal["latest_within_window"]


class ComparisonGroup(_Strict):
    description: str
    reference_from: Literal["universe"] | None = None
    reference_peer_groups: list[str] = Field(default_factory=list)
    include_focal: list[str] = Field(default_factory=list)
    positioned_only: list[str] | None = None
    indicators: Literal["all", "governance_social_only"] = "all"
    # B-1: composição de administradores (FRE seção 7) pela data de entrega da versão
    board_snapshot_rule: BoardSnapshotRule | None = None

    @model_validator(mode="after")
    def _one_source(self) -> ComparisonGroup:
        if self.reference_from is None and not self.reference_peer_groups:
            raise ValueError("grupo sem reference_from nem reference_peer_groups")
        return self


class Eligibility(_Strict):
    natures: list[Literal["reported", "ai_extracted", "calculated", "estimated"]]
    exclude_verification_outcomes: list[str] = Field(default_factory=list)
    require_verification: bool = False


class CapTransform(_Strict):
    cap: float
    unit: str | None = None


class Normalization(_Strict):
    method: Literal["mean_rank_percentile"]
    min_peers: int = Field(ge=2)
    drop_if_all_tied: bool = True
    # C-1: empate total também retira indicador de mapa fixo (booleano/categórico)
    drop_if_all_tied_applies_to_fixed_maps: bool = False
    transforms: dict[str, Literal["abs"] | CapTransform] = Field(default_factory=dict)
    fixed_maps: dict[str, dict[str, float]] = Field(default_factory=dict)


class Pillars(_Strict):
    weighting: Literal["equal_by_theme_then_unit"]
    min_weighted_coverage: float = Field(ge=0, le=1)
    min_scored_units: int = Field(ge=1)


def _check_weights(w: dict[str, float], what: str) -> None:
    if any(v < 0 for v in w.values()):
        raise ValueError(f"{what}: peso negativo")
    if abs(sum(w.values()) - 1.0) > 1e-3:
        raise ValueError(f"{what}: pesos somam {sum(w.values()):.4f}, não 1")


class EsgPerformance(_Strict):
    weights: dict[Literal["E", "S", "G"], float]
    missing_pillar_policy: Literal["no_consolidation", "renormalize_flagged"]
    sensitivity: list[dict[Literal["E", "S", "G"], float]] = Field(default_factory=list)

    @model_validator(mode="after")
    def _weights(self) -> EsgPerformance:
        _check_weights(self.weights, "esg_performance.weights")
        for i, s in enumerate(self.sensitivity):
            _check_weights(s, f"esg_performance.sensitivity[{i}]")
        return self


class DisclosureDataQuality(_Strict):
    weights: dict[Literal["R", "C", "A", "T", "K"], float]
    not_assessed: list[Literal["R", "C", "A", "T", "K"]] = Field(default_factory=list)
    traceability_verification_factor: dict[Literal["confirmed", "unverified"], float]
    coverage_priority_indicators: dict[Literal["E", "S", "G"], list[str]]
    timeliness_days: dict[Literal["full_score_until", "zero_score_from"], int]

    @model_validator(mode="after")
    def _weights(self) -> DisclosureDataQuality:
        _check_weights(self.weights, "disclosure_data_quality.weights")
        t = self.timeliness_days
        if t["zero_score_from"] <= t["full_score_until"]:
            raise ValueError("timeliness_days: zero_score_from deve ser maior que full_score_until")
        return self


class CriticalAlert(_Strict):
    indicator: str
    rule: Literal["gt_zero", "not_unmodified", "any_disclosed"]


class RiskControversy(_Strict):
    overall_state: Literal["not_assessed"]
    critical_alerts: list[CriticalAlert] = Field(default_factory=list)


class SnapshotAttribution(_Strict):
    max_months_after_fiscal_year_end: int = Field(ge=0, le=12)
    flag: str = Field(min_length=3)


class Comparability(_Strict):
    comparison_year: Literal["period_end_calendar_year"]
    # H6.3b: fotografia (instant) com data-base até N meses após o fim do exercício Y é
    # atribuída a Y (decidido na tabela harmonizada via comparison_year; o motor aceita e marca)
    instant_snapshot_attribution: SnapshotAttribution | None = None
    fiscal_offset_flag_months: int = Field(ge=0)
    fiscal_offset_exclude_months: int = Field(ge=0)
    exclude_perimeters: list[str] = Field(default_factory=list)
    require_same_basis: bool = True
    # só estes valores de `basis` são bases de MEDIÇÃO (bloqueiam a comparação quando
    # divergem); qualquer outro texto é discriminador de coleta e é neutro
    measurement_bases: list[str] = Field(
        default_factory=lambda: [
            "location_based",
            "market_based",
            "pre_ifrs16",
            "post_ifrs16",
            "adjusted",
            "as_reported",
        ]
    )
    monetary_indicators_comparable: bool = False


class Scenario(_Strict):
    label: str = Field(min_length=5)
    overrides: dict = Field(default_factory=dict)


ABSENCE_CATEGORIES = (
    "not_disclosed",
    "not_applicable",
    "not_collected",
    "not_comparable",
    "not_verifiable",
    "estimated",
    "in_conflict",
)


class Publication(_Strict):
    """Regras de publicação do Ciclo 2 (decisão do usuário, 2026-11-17)."""

    ranking_min_peers: int = Field(ge=2)
    descriptive_peers: int = Field(ge=1)
    pillar_min_weighted_coverage: float = Field(ge=0, le=1)
    closed_fiscal_years_only: bool = True
    last_closed_fiscal_year: int = Field(ge=1990, le=2100)
    primary_universe: list[str] = Field(min_length=1)
    complementary_reference: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def _order(self) -> Publication:
        if self.descriptive_peers >= self.ranking_min_peers:
            raise ValueError("publication: descriptive_peers deve ser menor que ranking_min_peers")
        return self


class DdqV03(_Strict):
    """R-8: DDQ só com componentes comuns ao grupo; R sem o fator de verificação do SEIB."""

    common_components_only: bool = True
    traceability_uses_seib_verification: bool = False


class PublicationV04(_Strict):
    """Decisões da auditoria da v0.3 (docs/phase-2/15_V03_AUDIT_RESPONSE.md)."""

    # V-2: indicadores em comparação descritiva mesmo com >= ranking_min_peers pares
    force_descriptive: list[str] = Field(default_factory=list)
    # V-5: cenários não geram pilares nem rankings
    scenarios_emit_pillars: bool = False
    scenarios_emit_rankings: bool = False
    # V-1: descartar uma linha `use` da tabela harmonizada é erro (exceto catálogo de risco)
    dropped_use_row_is_error: bool = True
    # V-6: DDQ sem nota agregada comparada; sem DDQ no grupo B3
    ddq_aggregate_comparison: bool = False
    ddq_for_b3: bool = False
    # V-12: itens pendentes de aprovação do usuário, exibidos em todas as saídas
    pending_user_approval: list[str] = Field(default_factory=list)


# ----------------------------------------------------------------------------- método v0.3 (motor 0.8)
class V03IndicatorPublication(_Strict):
    full_min_peers: int = Field(default=4, ge=2)
    indicative_min_peers: int | None = Field(default=3, ge=2)  # None = sem nota indicativa (C02)

    @model_validator(mode="after")
    def _order(self) -> V03IndicatorPublication:
        if self.indicative_min_peers is not None and self.indicative_min_peers >= self.full_min_peers:
            raise ValueError("indicator_publication: indicative_min_peers deve ser menor que full_min_peers")
        return self


class V03Weighting(_Strict):
    theme_redistribution: bool = True
    unranked_units_leave_base: bool = True
    rubric_weight_cap: float | None = Field(default=0.50, gt=0, le=1)


class V03Proxies(_Strict):
    enabled: bool = True
    weight_factor: float = Field(default=0.50, ge=0, le=1)


class V03PillarLevels(_Strict):
    indicative_min_coverage: float = Field(default=0.25, ge=0, le=1)
    full_min_coverage: float = Field(default=0.50, ge=0, le=1)
    min_scored_units: int = Field(default=2, ge=1)
    full_min_evaluated_themes_group: int = Field(default=2, ge=0)
    full_min_company_themes: int = Field(default=2, ge=0)
    full_max_indicative_plus_proxy_share: float = Field(default=0.50, ge=0, le=1)
    full_requires_non_rubric_unit: bool = True
    full_min_structural_coverage: float | None = Field(default=None, ge=0, le=1)
    publish_indicative: bool = True

    @model_validator(mode="after")
    def _order(self) -> V03PillarLevels:
        if self.indicative_min_coverage > self.full_min_coverage:
            raise ValueError("pillar_levels: indicative_min_coverage deve ser <= full_min_coverage")
        return self


class V03ConfidenceHigh(_Strict):
    min_coverage: float = 0.75
    min_structural_coverage: float = 0.50
    min_units: int = 3
    min_company_themes: int = 2
    max_weak_share: float = 0.25
    max_indicative_share: float = 0.0
    require_full_level: bool = True


class V03ConfidenceMedium(_Strict):
    min_coverage: float = 0.50
    min_units: int = 2
    max_weak_share: float = 0.50
    max_indicative_plus_proxy_share: float = 0.50


class V03Confidence(_Strict):
    high: V03ConfidenceHigh = Field(default_factory=V03ConfidenceHigh)
    medium: V03ConfidenceMedium = Field(default_factory=V03ConfidenceMedium)
    weak_classes: list[str] = Field(
        default_factory=lambda: ["proxy", "estimated", "provisional", "limit", "penalized", "imputed"]
    )
    flag_prefixes: dict[Literal["limit", "estimated", "provisional"], list[str]] = Field(
        default_factory=lambda: {
            "limit": ["LIMITE INFERIOR", "LIMITE SUPERIOR"],
            "estimated": ["ESTIMATIVA"],
            "provisional": ["PROVISÓRIO"],
        }
    )
    # motor 0.10.0 (decisão do usuário, 2026-11-18): flag de limite que contém um destes textos declara que a POSIÇÃO
    # da empresa foi testada nos extremos e não muda; esse limite não conta como classe fraca. Vazio = regra antiga.
    robust_limit_markers: list[str] = Field(default_factory=list)


class V03Esg(_Strict):
    weights: dict[Literal["E", "S", "G"], float] = Field(default_factory=lambda: {"E": 0.30, "S": 0.35, "G": 0.35})
    min_pillars: int = Field(default=2, ge=1, le=3)
    required_pillars: list[Literal["E", "S", "G"]] = Field(default_factory=lambda: ["G"])
    full_requires_all_pillars_full: bool = True
    # motor 0.8.1 (auditoria v0.8, Y-2): quem entra no ranking ESG PRINCIPAL. `any` (padrão = motor 0.8.0):
    # toda empresa com nota ESG (dois ou três pilares). `all_pillars`: só quem usa E, S e G; as demais saem do
    # ranking principal (posição nula) e vão para a tabela `esg_partial`, sem posição comum.
    ranking_scope: Literal["any", "all_pillars"] = "any"

    @model_validator(mode="after")
    def _weights(self) -> V03Esg:
        if set(self.weights) != {"E", "S", "G"} or any(v < 0 for v in self.weights.values()):
            raise ValueError("method_v03.esg.weights: exige E, S e G não negativos")
        if abs(sum(self.weights.values()) - 1.0) > 1e-6:
            raise ValueError(f"method_v03.esg.weights: pesos somam {sum(self.weights.values()):.6f}, não 1")
        return self


class V03Stats(_Strict):
    focal_entity: str | None = "smartfit"
    include_positioned: bool = False


# C01–C19 (motor 0.8.0); C20–C23 (motor 0.8.1, auditoria v0.8 Y-12). Lista padrão = C01–C19 (comportamento 0.8.0).
V03_SCENARIO_IDS = tuple(f"C{i:02d}" for i in range(1, 20))
V03_SCENARIO_IDS_081 = ("C20", "C21", "C21b", "C22", "C23")
V03_SCENARIO_IDS_010 = ("C29", "C30")  # motor 0.10.0: pesos 30/35/35 e "todo limite é fraco"
V03_FIXED_SCENARIO_IDS = V03_SCENARIO_IDS + V03_SCENARIO_IDS_081 + V03_SCENARIO_IDS_010


class V03ExclusionToggle(_Strict):
    """Cenário "sem a exclusão X" (motor 0.8.1, Y-12/Y-13): desliga UMA chave de `criterion_exclusions` do arquivo
    de rubricas (indicador, entidade, exercício e slug COMPLETO). Id próprio a partir de C24."""

    scenario_id: str = Field(pattern=r"^C\d{2}$")
    label: str = Field(min_length=1)
    indicator_id: str = Field(min_length=1)
    entity_id: str = Field(min_length=1)
    fiscal_year: int
    slug: str = Field(min_length=1)

    @field_validator("scenario_id")
    @classmethod
    def _free_id(cls, v: str) -> str:
        if v in V03_FIXED_SCENARIO_IDS:
            raise ValueError(f"{v}: id reservado aos cenários fixos C01–C23 e C21b (use C24 em diante)")
        return v

    def key(self) -> tuple[str, str, int, str]:
        return (self.indicator_id, self.entity_id, self.fiscal_year, self.slug)


class V03LevelOverride(_Strict):
    indicator_id: str = Field(min_length=1)
    entity_id: str = Field(min_length=1)
    fiscal_year: int
    level: int = Field(ge=0, le=3)


class V03CellRef(_Strict):
    indicator_id: str = Field(min_length=1)
    entity_id: str = Field(min_length=1)
    fiscal_year: int


class V03ValueOverride(_Strict):
    """Motor 0.11.0: valor quantitativo alternativo de UMA célula, só no cenário (o oficial não muda)."""

    indicator_id: str = Field(min_length=1)
    entity_id: str = Field(min_length=1)
    fiscal_year: int
    value: float


class V03CellToggle(_Strict):
    """Cenário de leitura alternativa (motor 0.9.0, reauditoria Z-3/Z-4): retira unidades do conjunto e/ou troca o
    nível de células de rubrica SÓ no cenário. Id próprio a partir de C24."""

    scenario_id: str = Field(pattern=r"^C\d{2}$")
    label: str = Field(min_length=1)
    exclude_units: list[str] = Field(default_factory=list)
    level_overrides: list[V03LevelOverride] = Field(default_factory=list)
    # valores quantitativos retirados só no cenário (a linha vira `exclude`)
    exclude_cells: list[V03CellRef] = Field(default_factory=list)
    # motor 0.11.0: valor alternativo de célula quantitativa e pesos ESG alternativos, só no cenário
    value_overrides: list[V03ValueOverride] = Field(default_factory=list)
    esg_weights: dict[str, float] | None = None

    @model_validator(mode="after")
    def _valid(self) -> V03CellToggle:
        if self.scenario_id in V03_FIXED_SCENARIO_IDS:
            raise ValueError(f"{self.scenario_id}: id reservado aos cenários fixos (use C24 a C28 ou C31 em diante)")
        if not (
            self.exclude_units or self.level_overrides or self.exclude_cells or self.value_overrides or self.esg_weights
        ):
            raise ValueError(
                f"cell_toggles {self.scenario_id}: sem exclude_units, level_overrides, exclude_cells, "
                "value_overrides nem esg_weights"
            )
        if self.esg_weights is not None:
            w = self.esg_weights
            if set(w) != {"E", "S", "G"} or abs(sum(w.values()) - 1.0) > 1e-9 or min(w.values()) < 0:
                raise ValueError(f"cell_toggles {self.scenario_id}: esg_weights exige E, S e G não negativos somando 1")
        return self


class V03Sensitivity(_Strict):
    enabled: bool = True
    scenarios: list[str] = Field(default_factory=lambda: list(V03_SCENARIO_IDS))
    stability_stable_max_range: int = 1
    stability_moderate_max_range: int = 2
    stability_min_ranked_share: float = 0.80
    # motor 0.8.1: cenários "sem a exclusão X", um por entrada (o id precisa constar de `scenarios` para rodar)
    exclusion_toggles: list[V03ExclusionToggle] = Field(default_factory=list)
    # motor 0.9.0: cenários de leitura alternativa por unidade/célula
    cell_toggles: list[V03CellToggle] = Field(default_factory=list)

    @model_validator(mode="after")
    def _known(self) -> V03Sensitivity:
        ids = [t.scenario_id for t in self.exclusion_toggles] + [t.scenario_id for t in self.cell_toggles]
        if len(set(ids)) != len(ids):
            raise ValueError(
                f"exclusion_toggles: scenario_id repetido: {sorted(i for i in set(ids) if ids.count(i) > 1)}"
            )
        keys = [t.key() for t in self.exclusion_toggles]
        if len(set(keys)) != len(keys):
            raise ValueError("exclusion_toggles: a mesma chave de exclusão aparece em dois cenários")
        bad = sorted(set(self.scenarios) - set(V03_FIXED_SCENARIO_IDS) - set(ids))
        if bad:
            raise ValueError(
                f"cenários desconhecidos (lista fechada C01–C23, C21b e os ids de exclusion_toggles): {bad}"
            )
        if len(set(self.scenarios)) != len(self.scenarios):
            raise ValueError("sensitivity.scenarios: id repetido")
        return self


class MethodV03(_Strict):
    """Método de scoring v0.3 (docs/methodology/SCORING_METHOD_V0.3.md; especificação do motor
    docs/phase-3/01_ESPECIFICACAO_MOTOR_V08.md). Ausente ou `enabled: false` = motor v0.7."""

    enabled: bool = False
    groups: list[str] = Field(default_factory=lambda: ["fitness_core"])
    scoring_set_file: str = "config/scoring/scoring_set_v0.3.yaml"
    rubrics_file: str = "config/scoring/rubrics_v0.2.yaml"
    rubric_passes_file: str = "config/scoring/rubric_passes_v0.1.yaml"
    proxy_substitution_file: str = "config/scoring/proxy_substitution_v0.1.yaml"
    # adendo do architect (Ciclo 3): indicadores com nota sempre INDICATIVA, mesmo com >= full_min_peers
    force_indicative: list[str] = Field(default_factory=list)
    indicator_publication: V03IndicatorPublication = Field(default_factory=V03IndicatorPublication)
    weighting: V03Weighting = Field(default_factory=V03Weighting)
    proxies: V03Proxies = Field(default_factory=V03Proxies)
    pillar_levels: V03PillarLevels = Field(default_factory=V03PillarLevels)
    confidence: V03Confidence = Field(default_factory=V03Confidence)
    esg: V03Esg = Field(default_factory=V03Esg)
    stats: V03Stats = Field(default_factory=V03Stats)
    sensitivity: V03Sensitivity = Field(default_factory=V03Sensitivity)
    # motor 0.8.1 (cenário C21): jurisdição de cada entidade do conjunto de referência. Fonte primária: o mapa
    # `jurisdictions` do arquivo de rubricas; este campo, se presente, precisa coincidir com ele (conferência).
    jurisdictions: dict[str, str] | None = None
    # motor 0.9.0 (reauditoria v0.8.1): marcas de piso legal não verificado e de nível 0 por declaração de ausência
    # nas células de rubrica, nota ESG condicional, empate técnico por cenário e estabilidade na mesma base.
    # False = saídas idênticas às do motor 0.8.1.
    marks_v09: bool = False
    # motor 0.10.0 (auditoria da v0.9): nota ESG condicional pelo piso GLOBAL e flag de estimativa no nível ESG
    marks_v010: bool = False


def version_tuple(v: str) -> tuple[int, ...]:
    """'0.3.0' -> (0, 3, 0); texto sem versão numérica no início -> (0,)."""
    m = re.match(r"^\s*(\d+(?:\.\d+)*)", str(v))
    return tuple(int(x) for x in m.group(1).split(".")) if m else (0,)


def deep_merge(base: dict, over: dict) -> dict:
    out = dict(base)
    for k, v in over.items():
        out[k] = deep_merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


class PilotConfig(_Strict):
    version: str = Field(pattern=r"^\d+\.\d+\.\d+$")
    status: Literal["preliminary"]
    label: str = Field(min_length=5)
    roles_file: str
    # v0.3: matriz de indicadores substitui os papéis da v0.1 quando presente
    indicator_matrix_file: str | None = None
    proxy_metrics_file: str | None = None
    b3_rules_file: str | None = None
    harmonized_inputs_file: str | None = None
    universe: Universe
    comparison_groups: dict[str, ComparisonGroup] = Field(min_length=1)
    eligibility: Eligibility
    normalization: Normalization
    pillars: Pillars
    esg_performance: EsgPerformance
    disclosure_data_quality: DisclosureDataQuality
    risk_controversy: RiskControversy
    comparability: Comparability
    not_assessed_outputs: list[str] = Field(default_factory=list)
    # cenários exibidos AO LADO do oficial (nunca no lugar dele); cada um sobrepõe chaves
    scenarios: dict[str, Scenario] = Field(default_factory=dict)
    # ---- Ciclo 2 (v0.3) ----
    publication: Publication | None = None
    absence_categories: list[str] = Field(default_factory=lambda: list(ABSENCE_CATEGORIES))
    disclosure_data_quality_v03: DdqV03 | None = None
    b3_board_label: str | None = None
    # ---- v0.4 (auditoria da v0.3) ----
    publication_v04: PublicationV04 | None = None
    # ---- motor 0.8: método v0.3 (ausente ou desligado = v0.7 byte a byte) ----
    method_v03: MethodV03 | None = None

    @property
    def v03_on(self) -> bool:
        return self.method_v03 is not None and self.method_v03.enabled

    @property
    def force_descriptive_v07(self) -> list[str]:
        """V-2 no caminho v0.7 (grupos fora do método v0.3, ou método desligado): `publication_v04.force_descriptive`
        mais `method_v03.force_indicative` — fora do método não existe nota indicativa, e o equivalente v0.7 de
        "indicativo forçado" é o descritivo forçado. Sem bloco method_v03, é a lista da v0.7 sem mudança."""
        fd = list(self.publication_v04.force_descriptive) if self.publication_v04 is not None else []
        if self.method_v03 is not None:
            fd += [x for x in self.method_v03.force_indicative if x not in fd]
        return fd

    @field_validator("absence_categories")
    @classmethod
    def _absence(cls, v: list[str]) -> list[str]:
        bad = sorted(set(v) - set(ABSENCE_CATEGORIES))
        if bad:
            raise ValueError(f"categorias de ausência desconhecidas: {bad}")
        return v

    @field_validator("comparison_groups")
    @classmethod
    def _group_ids(cls, v: dict) -> dict:
        for k in v:
            if not k.replace("_", "").replace("-", "").isalnum():
                raise ValueError(f"id de grupo inválido: {k}")
        return v


# ----------------------------------------------------------------------------- roles
class IndicatorRole(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str
    role: str
    polarity: Literal["higher_is_better", "lower_is_better", "conditional", "none"]
    value_kind: Literal["quantitative", "boolean", "categorical", "event_count", "qualitative_rubric"]
    pilot_use: Literal["pillar_score", "risk_score", "disclosure_score", "context_only", "excluded"]
    overlap_group: str | None = None
    preferred_in_group: bool = False
    comparability_prerequisites: str | None = None
    rationale: str | None = None


class RolesFile(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    version: str
    status: str
    source_dictionary_sha256: str | None = None
    roles: list[IndicatorRole]

    @model_validator(mode="after")
    def _unique(self) -> RolesFile:
        ids = [r.id for r in self.roles]
        dup = sorted({i for i in ids if ids.count(i) > 1})
        if dup:
            raise ValueError(f"papéis duplicados: {dup}")
        return self

    def by_id(self) -> dict[str, IndicatorRole]:
        return {r.id: r for r in self.roles}


# ----------------------------------------------------------------------------- indicator matrix (v0.3)
_POLARITY = {
    "higher_is_better": "higher_is_better",
    "lower_is_better": "lower_is_better",
    "binary": "higher_is_better",
    "optimal_range": "conditional",
}
_PILOT_USE = {
    "pillar_score": "pillar_score",
    "risk_panel": "risk_score",
    "disclosure_score": "disclosure_score",
    "context_only": "context_only",
    "materiality_input": "context_only",
    "not_scored": "context_only",
}
MATRIX_TRANSFORMS = {"cap_50": CapTransform(cap=50, unit="percent"), "abs": "abs"}


class MatrixNormalization(BaseModel):
    model_config = ConfigDict(extra="allow", frozen=True)
    form: str
    transform: str | None = None
    target_unit: str | None = None
    numerator: str | None = None
    denominator: str | None = None
    peer_method: str | None = None


class MatrixIndicator(BaseModel):
    """Uma linha de `indicator_matrix_v0.3.yaml` (campos interpretados pelo motor; demais aceitos)."""

    model_config = ConfigDict(extra="allow", frozen=True)

    id: str
    pillar: Literal["E", "S", "G"]
    theme: str
    class_: str = Field(alias="class")
    scoring_eligibility: Literal[
        "pillar_score", "context_only", "not_scored", "risk_panel", "materiality_input", "disclosure_score"
    ]
    comparison_type: Literal[
        "higher_is_better", "lower_is_better", "not_rankable", "structured_qualitative", "binary", "optimal_range"
    ]
    normalization: MatrixNormalization
    overlap_group: str | None = None
    preferred_in_group: bool = False
    applicability: dict = Field(default_factory=dict)

    @field_validator("normalization", mode="before")
    @classmethod
    def _norm(cls, v):
        return v or {"form": "absolute"}

    @property
    def transform(self):
        t = self.normalization.transform
        if t is None:
            return None
        if t not in MATRIX_TRANSFORMS:
            raise ValueError(f"{self.id}: normalization.transform desconhecida: {t}")
        return MATRIX_TRANSFORMS[t]

    def to_role(self) -> IndicatorRole:
        form = self.normalization.form
        if form == "binary_map":
            kind = "boolean"
        elif form == "categorical_map":
            kind = "categorical"
        elif self.class_ == "risk_event":
            kind = "event_count"
        elif self.comparison_type == "structured_qualitative":
            kind = "qualitative_rubric"
        else:
            kind = "quantitative"
        return IndicatorRole(
            id=self.id,
            role=self.class_,
            polarity=_POLARITY.get(self.comparison_type, "none"),
            value_kind=kind,
            pilot_use=_PILOT_USE[self.scoring_eligibility],
            overlap_group=self.overlap_group,
            preferred_in_group=self.preferred_in_group,
        )


class IndicatorMatrix(BaseModel):
    model_config = ConfigDict(extra="allow", frozen=True)

    version: str
    status: str
    source_dictionary_sha256: str | None = None
    indicators: list[MatrixIndicator]

    @model_validator(mode="after")
    def _unique(self) -> IndicatorMatrix:
        ids = [r.id for r in self.indicators]
        dup = sorted({i for i in ids if ids.count(i) > 1})
        if dup:
            raise ValueError(f"indicadores duplicados na matriz: {dup}")
        for r in self.indicators:
            _ = r.transform  # valida a transformação declarada
        return self

    def by_id(self) -> dict[str, MatrixIndicator]:
        return {r.id: r for r in self.indicators}

    def as_roles(self) -> RolesFile:
        return RolesFile(
            version=str(self.version),
            status=self.status,
            source_dictionary_sha256=self.source_dictionary_sha256,
            roles=[r.to_role() for r in self.indicators],
        )


class ProxyMetric(BaseModel):
    model_config = ConfigDict(extra="allow", frozen=True)

    id: str = Field(pattern=r"^PX-[A-Z]\d{2}-[A-Z0-9]+$")
    original_indicator: str
    definition: str
    why_not_original: str | None = None
    unit: str | None = None
    display: str | None = None
    notes: str | None = None


class ProxyFile(BaseModel):
    model_config = ConfigDict(extra="allow", frozen=True)

    version: str
    status: str
    proxies: list[ProxyMetric]

    def by_id(self) -> dict[str, ProxyMetric]:
        return {p.id: p for p in self.proxies}


# ----------------------------------------------------------------------------- harmonized inputs
DERIVATIONS = ("none", "ratio", "sum", "percent_of_count", "fixed_map")
DEFAULT_MULTIPLIER = {"none": 1.0, "ratio": 1.0, "sum": 1.0, "percent_of_count": 100.0, "fixed_map": 1.0}


class HarmonizedRow(BaseModel):
    """Uma linha da tabela harmonizada: indicador × entidade × exercício.

    Campos extras são aceitos (a tabela é mantida pelo `esg-specialist`) e listados como
    aviso; os campos abaixo são os que o motor interpreta.
    """

    model_config = ConfigDict(extra="allow", frozen=True, populate_by_name=True)

    indicator_id: str
    entity_id: str
    # exercício de comparação = ano-calendário do period_end (H6.3); aceita os dois nomes
    fiscal_year: int = Field(ge=1990, le=2100, validation_alias=AliasChoices("fiscal_year", "comparison_year"))
    status: Literal["use", "exclude", "missing"]
    derivation: Literal["none", "ratio", "sum", "percent_of_count", "fixed_map"] = "none"
    numerator_version_ids: list[str] = Field(default_factory=list)
    denominator_version_ids: list[str] = Field(default_factory=list)
    multiplier: float | None = None
    unit: str | None = None
    mapped_category: str | None = None
    flags: list[str] = Field(default_factory=list)
    exclusion_reason: str | None = None
    rationale: str | None = None
    # v0.3 (R-10): categoria de ausência, obrigatória quando status != use (tabela >= 0.3)
    absence_category: Literal[ABSENCE_CATEGORIES] | None = None  # type: ignore[valid-type]
    # v0.3: linha de proxy (indicator_id = PX-...); valor exibido só no bloco de proxies
    proxy_of: str | None = None
    # B3 v0.2 (R-3): composição completa sem ninguém na categoria do numerador = 0%
    numerator_absent_is_zero: bool = False

    @field_validator(
        "unit", "mapped_category", "exclusion_reason", "rationale", "absence_category", "proxy_of", mode="before"
    )
    @classmethod
    def _blank_to_none(cls, v):
        return None if isinstance(v, str) and not v.strip() else v

    @field_validator("numerator_version_ids", "denominator_version_ids", "flags", mode="before")
    @classmethod
    def _none_to_list(cls, v):
        if v is None:
            return []
        if isinstance(v, str):
            return [v]
        return v

    @model_validator(mode="after")
    def _shape(self) -> HarmonizedRow:
        if self.proxy_of is not None and not self.indicator_id.startswith(f"PX-{self.proxy_of}-"):
            raise ValueError(f"proxy_of {self.proxy_of} não corresponde ao id do proxy {self.indicator_id}")
        if self.status != "use":
            return self
        if self.absence_category is not None:
            raise ValueError("absence_category só se aplica a status exclude/missing")
        if self.numerator_absent_is_zero:
            if self.derivation != "percent_of_count" or not self.denominator_version_ids:
                raise ValueError("numerator_absent_is_zero exige percent_of_count com denominador")
            if self.numerator_version_ids:
                raise ValueError("numerator_absent_is_zero exige numerador vazio")
            return self
        if not self.numerator_version_ids:
            raise ValueError("status use exige numerator_version_ids")
        if self.derivation in ("ratio", "percent_of_count") and not self.denominator_version_ids:
            raise ValueError(f"derivation {self.derivation} exige denominator_version_ids")
        if self.derivation in ("none", "sum", "fixed_map") and self.denominator_version_ids:
            raise ValueError(f"derivation {self.derivation} não admite denominator_version_ids")
        # derivation none com vários version_id só é aceita para listas de eventos (risk_score);
        # a checagem depende do papel do indicador e é feita na resolução.
        if self.multiplier is not None and self.multiplier == 0:
            raise ValueError("multiplier zero")
        return self

    @property
    def key(self) -> tuple[str, str, int]:
        return (self.indicator_id, self.entity_id, self.fiscal_year)

    @property
    def effective_multiplier(self) -> float:
        return DEFAULT_MULTIPLIER[self.derivation] if self.multiplier is None else float(self.multiplier)


_ROW_KEYS = ("inputs", "rows", "entries", "harmonized_inputs")


class HarmonizedTable(BaseModel):
    model_config = ConfigDict(extra="allow", frozen=True)

    version: str
    status: str | None = None
    rows: list[HarmonizedRow]

    @model_validator(mode="after")
    def _unique(self) -> HarmonizedTable:
        seen: set = set()
        dup = []
        for r in self.rows:
            if r.key in seen:
                dup.append(r.key)
            seen.add(r.key)
        if dup:
            raise ValueError(f"linhas duplicadas (indicador, entidade, exercício): {dup[:10]}")
        if self.requires_absence_category:
            lacking = [r.key for r in self.rows if r.status != "use" and r.absence_category is None]
            if lacking:
                raise ValueError(f"tabela >= 0.3: absence_category obrigatória quando status != use: {lacking[:10]}")
        return self

    @property
    def requires_absence_category(self) -> bool:
        """Tabelas a partir da 0.3 trazem a categoria de ausência; a 0.2 é aceita sem ela."""
        return version_tuple(self.version) >= (0, 3)


# ----------------------------------------------------------------------------- bundle
@dataclass(frozen=True)
class FileId:
    path: str
    version: str
    sha256: str


# ---- arquivos do método v0.3 (lidos só com method_v03.enabled) ----
UNIT_KINDS = ("quant_rank", "rubric_level", "fixed_map")
# rubricas com regra de nível implementada em Python (seib.scoring.rubrics); o YAML é a especificação
IMPLEMENTED_RUBRICS = ("E19", "S23", "S38", "G13", "G24", "G27", "G39")


class ScoringSetUnit(BaseModel):
    model_config = ConfigDict(extra="allow", frozen=True)
    unit_id: str
    indicator_id: str
    pillar: Literal["E", "S", "G"]
    theme: str
    kind: Literal["quant_rank", "rubric_level", "fixed_map"]
    polarity: Literal["higher_is_better", "lower_is_better"]
    transform: str | None = None
    publication_override: Literal["force_descriptive"] | None = None
    proxy_substitution: list[str] = Field(default_factory=list)


class ScoringSet(BaseModel):
    model_config = ConfigDict(extra="allow", frozen=True)
    version: str
    reference_set: list[str] = Field(default_factory=list)
    pillar_structure: dict[str, list[str] | dict] = Field(default_factory=dict)
    units: list[ScoringSetUnit]

    @model_validator(mode="after")
    def _unique(self) -> ScoringSet:
        for attr in ("unit_id", "indicator_id"):
            ids = [getattr(u, attr) for u in self.units]
            dup = sorted({i for i in ids if ids.count(i) > 1})
            if dup:
                raise ValueError(f"scoring set: {attr} duplicado: {dup}")
        for u in self.units:
            if u.theme not in self.structure(u.pillar):
                raise ValueError(
                    f"scoring set: tema '{u.theme}' de {u.indicator_id} fora de pillar_structure.{u.pillar}"
                )
        return self

    def structure(self, pillar: str) -> list[str]:
        v = self.pillar_structure.get(pillar)
        return list(v) if isinstance(v, list) else []


class ProxySubstitution(BaseModel):
    model_config = ConfigDict(extra="allow", frozen=True)
    original: str
    priority: int = Field(ge=1)
    proxy_id: str
    mode: Literal["positioned", "own_ranking"]
    min_proxy_peers: int | None = Field(default=None, ge=2)
    polarity: Literal["higher_is_better", "lower_is_better"]
    weight_factor: float | None = Field(default=None, ge=0, le=1)
    nature: Literal["reported", "calculated", "estimated", "ai_extracted"] = "calculated"


class ProxySubstitutionFile(BaseModel):
    model_config = ConfigDict(extra="allow", frozen=True)
    version: str
    default_weight_factor: float = Field(default=0.5, ge=0, le=1)
    substitutions: list[ProxySubstitution] = Field(default_factory=list)


class RubricPass(BaseModel):
    model_config = ConfigDict(extra="allow", frozen=True)
    indicator_id: str
    fiscal_year: int = Field(ge=1990, le=2100)
    entities: list[str] = Field(min_length=1)
    sections_read: str | None = None
    batches: list[str] = Field(default_factory=list)
    completed_at: str | None = None

    @field_validator("completed_at", mode="before")
    @classmethod
    def _date_text(cls, v):
        return None if v is None else str(v)


class RubricPassesFile(BaseModel):
    model_config = ConfigDict(extra="allow", frozen=True)
    version: str
    passes: list[RubricPass] = Field(default_factory=list)


class CriterionExclusion(BaseModel):
    """Entrada de `criterion_exclusions` do arquivo de rubricas (v0.3, pedido C-1): observações de critério
    que NÃO contam para o nível. Casamento exato de indicador, entidade, exercício e slug COMPLETO."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    indicator_id: str = Field(min_length=1)
    entity_id: str = Field(min_length=1)
    fiscal_years: list[int] = Field(min_length=1)
    slug: str = Field(min_length=1)
    kind: Literal["legal_floor", "context", "partial_declaration"]
    decision: str = Field(min_length=1)
    reason: str = Field(min_length=1)
    effect: str | None = None

    @field_validator("decision", "reason", "indicator_id", "entity_id", mode="before")
    @classmethod
    def _text(cls, v):
        if v is None:
            raise ValueError("campo obrigatório")
        if not isinstance(v, str):
            raise ValueError("deve ser texto")
        if not v.strip():
            raise ValueError("não pode ser vazio")
        return v

    @field_validator("fiscal_years", mode="before")
    @classmethod
    def _years(cls, v):
        if not isinstance(v, list) or any(isinstance(y, bool) or not isinstance(y, int) for y in v):
            raise ValueError("deve ser lista de anos inteiros (ex.: [2024, 2025])")
        if any(y < 1990 or y > 2100 for y in v):
            raise ValueError("ano fora de 1990–2100")
        if len(set(v)) != len(v):
            raise ValueError("ano repetido")
        return v

    @field_validator("slug", mode="before")
    @classmethod
    def _slug(cls, v):
        if not isinstance(v, str):
            raise ValueError("deve ser texto")
        if v != v.strip() or any(ch.isspace() for ch in v):
            raise ValueError("slug com espaço")
        if v.startswith("rubric_criterion:"):
            raise ValueError("slug sem o prefixo 'rubric_criterion:'")
        if v.endswith("#") or v.startswith("#"):
            raise ValueError("slug com qualificador vazio")
        return v

    def keys(self) -> list[tuple[str, str, int, str]]:
        return [(self.indicator_id, self.entity_id, y, self.slug) for y in self.fiscal_years]


def parse_criterion_exclusions(
    raw, *, rubric_ids: set[str], entities: set[str], path: str
) -> tuple[CriterionExclusion, ...]:
    """Valida o bloco `criterion_exclusions` (ausente -> nenhuma exclusão, comportamento da v0.2)."""
    if raw is None:
        return ()
    if not isinstance(raw, list):
        raise ScoringConfigError(f"{path}: criterion_exclusions deve ser uma lista de entradas")
    out, problems, seen = [], [], {}
    for i, item in enumerate(raw):
        where = f"criterion_exclusions[{i}]"
        if not isinstance(item, dict):
            problems.append(f"{where}: entrada deve ser um mapeamento")
            continue
        try:
            x = CriterionExclusion.model_validate(item)
        except ValidationError as exc:
            msgs = "; ".join(f"{'.'.join(str(p) for p in e['loc']) or '<entrada>'}: {e['msg']}" for e in exc.errors())
            problems.append(f"{where}: {msgs}")
            continue
        if x.indicator_id not in rubric_ids:
            problems.append(f"{where}: {x.indicator_id} não é rubrica adotada no scoring set/arquivo de rubricas")
        if x.entity_id not in entities:
            problems.append(f"{where}: entidade '{x.entity_id}' fora do universo do piloto")
        for k in x.keys():
            if k in seen:
                problems.append(f"{where}: chave {k} repetida (já em criterion_exclusions[{seen[k]}])")
            seen.setdefault(k, i)
        out.append(x)
    if problems:
        raise ScoringConfigError(f"{path}: criterion_exclusions malformado: " + "; ".join(problems))
    return tuple(out)


@dataclass(frozen=True)
class V03Inputs:
    """Arquivos do método v0.3 já validados (só existem com method_v03.enabled)."""

    scoring_set: ScoringSet
    scoring_set_id: FileId
    rubric_maps: dict[str, dict[int, float]]  # indicador -> mapa fixo nível -> nota
    rubric_version: str
    rubrics_id: FileId
    passes: frozenset[tuple[str, int, str]]  # (indicador, exercício, entidade)
    passes_id: FileId
    substitutions: dict[str, tuple[ProxySubstitution, ...]]  # original -> por prioridade
    default_weight_factor: float
    proxy_substitution_id: FileId
    # C-1: exclusões de critério do arquivo de rubricas (vazio sem o bloco: comportamento da v0.2)
    criterion_exclusions: tuple[CriterionExclusion, ...] = ()
    # motor 0.8.1 (C21): entidade -> jurisdição e rubrica -> {jurisdição: legal_floor_status}, do arquivo de rubricas
    jurisdictions: dict[str, str] = field(default_factory=dict)
    legal_floor_status: dict[str, dict[str, str]] = field(default_factory=dict)

    def exclusions_for(
        self, indicator_id: str, entity_id: str, fiscal_year: int, disabled: tuple = ()
    ) -> dict[str, CriterionExclusion]:
        """Exclusões da célula, por slug completo. `disabled`: chaves (indicador, entidade, exercício, slug)
        desligadas por um cenário "sem a exclusão X" (motor 0.8.1)."""
        return {
            x.slug: x
            for x in self.criterion_exclusions
            if x.indicator_id == indicator_id
            and x.entity_id == entity_id
            and fiscal_year in x.fiscal_years
            and (indicator_id, entity_id, fiscal_year, x.slug) not in disabled
        }

    def floor_status(self, indicator_id: str, entity_id: str) -> str | None:
        """`legal_floor_status` da rubrica na jurisdição da entidade (None = sem jurisdição ou sem status)."""
        j = self.jurisdictions.get(entity_id)
        return None if j is None else self.legal_floor_status.get(indicator_id, {}).get(j)

    def file_ids(self) -> dict[str, FileId]:
        return {
            "scoring_set": self.scoring_set_id,
            "rubrics": self.rubrics_id,
            "rubric_passes": self.passes_id,
            "proxy_substitution": self.proxy_substitution_id,
        }


@dataclass(frozen=True)
class Bundle:
    config: PilotConfig
    config_id: FileId
    roles: RolesFile
    roles_id: FileId
    harmonized: HarmonizedTable | None
    harmonized_id: FileId | None
    warnings: tuple[str, ...] = ()
    # v0.3: matriz de indicadores (fonte dos papéis) e proxies; None = formato antigo (v0.2)
    matrix: IndicatorMatrix | None = None
    matrix_id: FileId | None = None
    proxies: ProxyFile | None = None
    proxies_id: FileId | None = None
    # motor 0.8: arquivos do método v0.3 (None com o método ausente/desligado)
    v03: V03Inputs | None = None
    _cache: dict = field(default_factory=dict, compare=False, repr=False)

    def transform_for(self, indicator_id: str):
        """Transformação prévia: matriz v0.3 (`normalization.transform`) com sobreposição da
        configuração (`normalization.transforms`); sem matriz, só a configuração."""
        cfg_t = self.config.normalization.transforms.get(indicator_id)
        if cfg_t is not None or self.matrix is None:
            return cfg_t
        m = self.matrix.by_id().get(indicator_id)
        return None if m is None else m.transform

    def meta(self, indicator_id: str) -> MatrixIndicator | None:
        if self.matrix is None:
            return None
        if "meta" not in self._cache:
            self._cache["meta"] = self.matrix.by_id()
        return self._cache["meta"].get(indicator_id)

    @property
    def publication(self) -> Publication | None:
        return self.config.publication

    def scenario_config(self, scenario_id: str) -> PilotConfig:
        """Configuração oficial com as sobreposições do cenário (sem cenários aninhados)."""
        sc = self.config.scenarios[scenario_id]
        if "scenarios" in sc.overrides or "label" in sc.overrides or "version" in sc.overrides:
            raise ScoringConfigError(f"cenário {scenario_id}: não pode sobrepor label/version/scenarios")
        merged = deep_merge(self.config.model_dump(mode="python"), sc.overrides)
        merged["scenarios"] = {}
        try:
            return PilotConfig.model_validate(merged)
        except ValidationError as exc:
            raise ScoringConfigError(f"cenário {scenario_id}: {exc}") from exc

    def provenance(self) -> dict[str, str | None]:
        """Colunas de proveniência gravadas em todas as saídas."""
        h = self.harmonized_id
        out = {
            "label": self.config.label,
            "config_version": self.config_id.version,
            "config_sha256": self.config_id.sha256,
            "roles_version": self.roles_id.version,
            "roles_sha256": self.roles_id.sha256,
            "harmonized_version": h.version if h else None,
            "harmonized_sha256": h.sha256 if h else None,
        }
        if self.matrix_id is not None:
            out["roles_source"] = self.matrix_id.path
        v4 = self.config.publication_v04
        if v4 is not None:
            # V-12: o pendente de aprovação acompanha toda tabela, o manifest e o JSON
            out["pending_user_approval"] = (
                "PENDENTE DE APROVAÇÃO DO USUÁRIO: " + "; ".join(v4.pending_user_approval)
                if v4.pending_user_approval
                else None
            )
        return out


def _read_yaml(path: Path) -> tuple[dict, str]:
    try:
        raw = Path(path).read_bytes()
    except OSError as exc:
        raise ScoringConfigError(f"não foi possível ler {path}: {exc}") from exc
    try:
        doc = yaml.safe_load(raw.decode("utf-8"))
    except yaml.YAMLError as exc:
        raise ScoringConfigError(f"YAML inválido em {path}: {exc}") from exc
    if not isinstance(doc, dict):
        raise ScoringConfigError(f"{path}: raiz do YAML deve ser um mapeamento")
    return doc, hashlib.sha256(raw).hexdigest()


def _validate(model, doc: dict, path: Path):
    try:
        return model.model_validate(doc)
    except ValidationError as exc:
        msgs = "; ".join(f"{'.'.join(str(p) for p in e['loc'])}: {e['msg']}" for e in exc.errors()[:20])
        raise ScoringConfigError(f"{path}: {msgs}") from exc


def load_harmonized(path: Path) -> tuple[HarmonizedTable, FileId, list[str]]:
    """Lê e valida a tabela harmonizada de insumos; devolve a tabela, sua identificação (sha256) e avisos."""
    doc, sha = _read_yaml(path)
    key = next((k for k in _ROW_KEYS if k in doc), None)
    if key is None:
        raise ScoringConfigError(f"{path}: nenhuma lista de linhas ({' | '.join(_ROW_KEYS)})")
    payload = {k: v for k, v in doc.items() if k not in _ROW_KEYS}
    payload["rows"] = doc[key] or []
    table = _validate(HarmonizedTable, payload, path)
    warnings = []
    extras = sorted({k for r in table.rows for k in (r.model_extra or {})})
    if extras:
        warnings.append(f"tabela harmonizada: campos não interpretados pelo motor: {extras}")
    return table, FileId(Path(path).as_posix(), str(table.version), sha), warnings


def load_bundle(config_path: Path, project_root: Path, harmonized_path: Path | None) -> Bundle:
    """Lê a configuração do motor e todos os arquivos que ela referencia, validados e com sha256."""
    cdoc, csha = _read_yaml(config_path)
    config = _validate(PilotConfig, cdoc, config_path)

    def _abs(p: str) -> Path:
        q = Path(p)
        return q if q.is_absolute() else Path(project_root) / q

    matrix = mid = proxies = pid = None
    if config.indicator_matrix_file:
        # v0.3: papéis lidos da matriz; `roles_file` só é lido no formato antigo
        mpath = _abs(config.indicator_matrix_file)
        mdoc, msha = _read_yaml(mpath)
        matrix = _validate(IndicatorMatrix, mdoc, mpath)
        mid = FileId(mpath.as_posix(), str(matrix.version), msha)
        roles, roles_path, rsha = matrix.as_roles(), mpath, msha
    else:
        roles_path = _abs(config.roles_file)
        rdoc, rsha = _read_yaml(roles_path)
        roles = _validate(RolesFile, rdoc, roles_path)
    if config.proxy_metrics_file:
        ppath = _abs(config.proxy_metrics_file)
        pdoc, psha = _read_yaml(ppath)
        proxies = _validate(ProxyFile, pdoc, ppath)
        pid = FileId(ppath.as_posix(), str(proxies.version), psha)
    by_id = roles.by_id()
    unknown = [
        i
        for i in (
            *config.normalization.transforms,
            *config.normalization.fixed_maps,
            *(a.indicator for a in config.risk_controversy.critical_alerts),
            *(config.publication_v04.force_descriptive if config.publication_v04 else ()),
        )
        if i not in by_id
    ]
    if unknown:
        raise ScoringConfigError(f"configuração cita indicadores sem papel: {sorted(set(unknown))}")
    harmonized = hid = None
    warnings: list[str] = []
    if harmonized_path is None and config.harmonized_inputs_file:
        harmonized_path = Path(config.harmonized_inputs_file)
        if not harmonized_path.is_absolute():
            harmonized_path = Path(project_root) / harmonized_path
    if harmonized_path is not None and Path(harmonized_path).is_file():
        harmonized, hid, warnings = load_harmonized(Path(harmonized_path))
    if matrix is not None:
        for ind, t in config.normalization.transforms.items():
            m = matrix.by_id().get(ind)
            if m is not None and m.transform != t:
                warnings.append(
                    f"{ind}: transformação da configuração ({t}) difere da matriz ({m.transform}); "
                    "vale a configuração"
                )
    if harmonized is not None and proxies is not None:
        known = proxies.by_id()
        bad = sorted(
            {
                r.indicator_id
                for r in harmonized.rows
                if r.proxy_of is not None
                and (r.indicator_id not in known or known[r.indicator_id].original_indicator != r.proxy_of)
            }
        )
        if bad:
            raise ScoringConfigError(f"linhas de proxy sem definição coerente em {config.proxy_metrics_file}: {bad}")
    v03 = load_v03(config, _abs, roles, matrix, proxies) if config.v03_on else None
    return Bundle(
        config,
        FileId(Path(config_path).as_posix(), config.version, csha),
        roles,
        FileId(roles_path.as_posix(), str(roles.version), rsha),
        harmonized,
        hid,
        tuple(warnings),
        matrix,
        mid,
        proxies,
        pid,
        v03,
    )


def load_v03(
    config: PilotConfig, _abs, roles: RolesFile, matrix: IndicatorMatrix | None, proxies: ProxyFile | None
) -> V03Inputs:
    """Lê e valida os arquivos do método v0.3 (especificação §2.1)."""
    m = config.method_v03
    by_role = roles.by_id()
    meta = matrix.by_id() if matrix is not None else {}

    def _load(rel: str, model):
        p = _abs(rel)
        if not p.is_file():
            raise ScoringConfigError(f"method_v03: arquivo inexistente: {rel}")
        doc, sha = _read_yaml(p)
        obj = _validate(model, doc, p)
        return obj, FileId(p.as_posix(), str(obj.version), sha), doc

    sset, sid, _ = _load(m.scoring_set_file, ScoringSet)
    problems = []
    for u in sset.units:
        role = by_role.get(u.indicator_id)
        if role is None:
            problems.append(f"{u.indicator_id}: indicador sem papel/dicionário")
            continue
        mi = meta.get(u.indicator_id)
        if mi is not None and mi.theme != u.theme:
            problems.append(f"{u.indicator_id}: tema '{u.theme}' difere da matriz ('{mi.theme}')")
        if mi is not None and mi.pillar != u.pillar:
            problems.append(f"{u.indicator_id}: pilar {u.pillar} difere da matriz ({mi.pillar})")
        if u.kind == "quant_rank" and role.polarity != u.polarity:
            problems.append(f"{u.indicator_id}: polaridade {u.polarity} difere do papel ({role.polarity})")
        if u.kind == "rubric_level" and u.indicator_id not in IMPLEMENTED_RUBRICS:
            problems.append(f"{u.indicator_id}: rubrica sem regra de nível implementada no motor")
        if u.kind == "fixed_map" and u.indicator_id not in config.normalization.fixed_maps:
            problems.append(f"{u.indicator_id}: fixed_map sem mapa em normalization.fixed_maps")
    unknown_fi = sorted(set(m.force_indicative) - {u.indicator_id for u in sset.units})
    if unknown_fi:
        problems.append(f"force_indicative cita indicadores fora do scoring set: {unknown_fi}")
    rdoc_obj, rid, rdoc = _load(m.rubrics_file, _RubricsFile)
    fmap = {int(k): float(v) for k, v in ((rdoc.get("scale") or {}).get("fixed_map") or {}).items()}
    if sorted(fmap) != [0, 1, 2, 3]:
        problems.append("rubricas: scale.fixed_map deve ter os níveis 0, 1, 2 e 3")
    rub_ids = {r.get("indicator_id") for r in rdoc.get("rubrics") or []}
    rubric_maps = {}
    for u in sset.units:
        if u.kind == "rubric_level":
            if u.indicator_id not in rub_ids:
                problems.append(f"{u.indicator_id}: unidade de rubrica sem entrada em {m.rubrics_file}")
            rubric_maps[u.indicator_id] = fmap
    # C-1: bloco `criterion_exclusions` (rubricas v0.3); malformado -> erro de carga com mensagem clara
    exclusions = parse_criterion_exclusions(
        rdoc.get("criterion_exclusions"),
        rubric_ids=set(rubric_maps) & rub_ids,
        entities=set(config.universe.reference_set) | set(config.universe.positioned_only),
        path=m.rubrics_file,
    )
    # motor 0.8.1: jurisdições e pisos legais (cenário C21) e cenários "sem a exclusão X"
    jur, floors = _jurisdictions_and_floors(rdoc, m, config, set(rubric_maps), problems)
    known_keys = {k for x in exclusions for k in x.keys()}
    for t in m.sensitivity.exclusion_toggles:
        if t.key() not in known_keys:
            problems.append(
                f"sensitivity.exclusion_toggles {t.scenario_id}: chave {t.key()} não está em "
                f"criterion_exclusions de {m.rubrics_file} (cenário sem efeito)"
            )
    passes, pid_, _ = _load(m.rubric_passes_file, RubricPassesFile)
    cells = set()
    for ps in passes.passes:
        if ps.indicator_id not in rubric_maps:
            problems.append(f"rubric_passes: {ps.indicator_id} não é rubrica do scoring set")
        for e in ps.entities:
            cells.add((ps.indicator_id, ps.fiscal_year, e))
    subs_file, xid, _ = _load(m.proxy_substitution_file, ProxySubstitutionFile)
    units = {u.indicator_id: u for u in sset.units}
    known_px = proxies.by_id() if proxies is not None else {}
    subs: dict[str, list[ProxySubstitution]] = {}
    for s in subs_file.substitutions:
        if s.original not in units:
            problems.append(f"proxy_substitution: original {s.original} fora do scoring set")
            continue
        if known_px and s.proxy_id not in known_px:
            problems.append(f"proxy_substitution: {s.proxy_id} sem definição em proxy_metrics_file")
        if s.mode == "own_ranking" and s.min_proxy_peers is None:
            problems.append(f"proxy_substitution: {s.proxy_id} own_ranking exige min_proxy_peers")
        subs.setdefault(s.original, []).append(s)
    for u in sset.units:
        listed = [s.proxy_id for s in subs.get(u.indicator_id, [])]
        if u.proxy_substitution and sorted(u.proxy_substitution) != sorted(listed):
            problems.append(
                f"{u.indicator_id}: proxy_substitution do scoring set {u.proxy_substitution} difere de "
                f"{m.proxy_substitution_file} {listed}"
            )
    for orig, lst in subs.items():
        prios = [s.priority for s in lst]
        if len(set(prios)) != len(prios):
            problems.append(f"proxy_substitution: prioridades repetidas em {orig}")
    if problems:
        raise ScoringConfigError("method_v03: " + "; ".join(problems))
    return V03Inputs(
        sset,
        sid,
        rubric_maps,
        str(rdoc_obj.version),
        rid,
        frozenset(cells),
        pid_,
        {k: tuple(sorted(v, key=lambda s: s.priority)) for k, v in subs.items()},
        subs_file.default_weight_factor,
        xid,
        exclusions,
        jur,
        floors,
    )


FLOOR_STATUSES = ("confirmed", "corrected", "unverified")


def _jurisdictions_and_floors(
    rdoc: dict, m: MethodV03, config: PilotConfig, rubric_ids: set[str], problems: list[str]
) -> tuple[dict[str, str], dict[str, dict[str, str]]]:
    """Lê `jurisdictions` (entidade -> jurisdição) e `rubrics[].legal_floor_status` do arquivo de rubricas.
    `method_v03.jurisdictions`, se presente, é conferência: divergência é erro. Com C21 na lista de cenários,
    toda entidade de referência precisa de jurisdição e toda rubrica do scoring set de status nela."""
    raw = rdoc.get("jurisdictions")
    jur: dict[str, str] = {}
    if raw is not None:
        if not isinstance(raw, dict) or any(not isinstance(v, str) for v in raw.values()):
            # rubricas v0.2: `sats: NO` sem aspas vira booleano no YAML 1.1. Só é erro se o mapa for usado
            # (C21 na lista ou conferência com method_v03.jurisdictions); senão é ignorado (comportamento 0.8.0)
            if {"C21", "C21b"} & set(m.sensitivity.scenarios) or m.jurisdictions is not None:
                problems.append(f'{m.rubrics_file}: jurisdictions deve mapear entidade -> texto (ex.: sats: "NO")')
        else:
            jur = {str(k): v for k, v in raw.items()}
    if m.jurisdictions is not None:
        if jur:
            diff = sorted(
                e
                for e in set(jur) | set(m.jurisdictions)
                if e in jur and e in m.jurisdictions and jur[e] != m.jurisdictions[e]
            )
            if diff:
                problems.append(
                    f"method_v03.jurisdictions diverge de {m.rubrics_file}: "
                    + ", ".join(f"{e} ({m.jurisdictions[e]} × {jur[e]})" for e in diff)
                )
            for e, j in m.jurisdictions.items():
                jur.setdefault(e, j)
        else:
            jur = dict(m.jurisdictions)
    floors: dict[str, dict[str, str]] = {}
    for r in rdoc.get("rubrics") or []:
        ind = r.get("indicator_id")
        # rubricas v0.3: `legal_floor_status` dentro de `legal_floor_by_jurisdiction` (aceita também no nível da rubrica)
        st = r.get("legal_floor_status")
        if st is None and isinstance(r.get("legal_floor_by_jurisdiction"), dict):
            st = r["legal_floor_by_jurisdiction"].get("legal_floor_status")
        if ind not in rubric_ids or st is None:
            continue
        if not isinstance(st, dict):
            problems.append(f"{m.rubrics_file}: {ind}.legal_floor_status deve ser mapeamento jurisdição -> status")
            continue
        bad = sorted(f"{k}={v}" for k, v in st.items() if v not in FLOOR_STATUSES)
        if bad:
            problems.append(f"{m.rubrics_file}: {ind}.legal_floor_status com status fora de {FLOOR_STATUSES}: {bad}")
        floors[ind] = {str(k): str(v) for k, v in st.items()}
    if {"C21", "C21b"} & set(m.sensitivity.scenarios):
        ref = list(config.universe.reference_set)
        no_j = [e for e in ref if e not in jur]
        if no_j:
            problems.append(f"cenários C21/C21b: entidades de referência sem jurisdição: {no_j}")
        miss = sorted(f"{i}/{jur[e]}" for i in rubric_ids for e in ref if e in jur and jur[e] not in floors.get(i, {}))
        if miss:
            problems.append(f"cenários C21/C21b: rubricas sem legal_floor_status na jurisdição: {miss}")
    return jur, floors


class _RubricsFile(BaseModel):
    model_config = ConfigDict(extra="allow", frozen=True)
    version: str
