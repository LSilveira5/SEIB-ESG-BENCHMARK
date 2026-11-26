"""Orquestração do motor de scoring preliminar.

Fluxo: configuração -> insumos harmonizados resolvidos (lidos de Silver, que o motor não
altera) -> derivações em Gold -> por grupo de comparação e exercício: notas por indicador
com estado de publicação (v0.3: ranked / descriptive / data_only), pilares, ESG
Performance (com sensibilidade) e rankings -> DDQ, painel de risco, cobertura, exclusões e
ausências (com categoria). Com `publication.closed_fiscal_years_only`, anos posteriores ao
último exercício encerrado saem de pilares/rankings e vão para
`in_progress_indicator_values`. Toda tabela leva o rótulo preliminar e a versão/SHA da
configuração; o conteúdo das tabelas é determinístico (sem carimbo de hora).
"""

from __future__ import annotations

import json
import statistics
from dataclasses import dataclass, field, replace
from pathlib import Path

import polars as pl

from seib.pipeline.coverage import build_matrix
from seib.pipeline.paths import Paths
from seib.pipeline.storage import SilverStore
from seib.pipeline.values import all_versions
from seib.registry.loader import Registry
from seib.scoring import ENGINE_VERSION, absence, derive, engine_v03
from seib.scoring.aggregate import (
    NOT_APPLICABLE,
    EsgResult,
    aggregate_pillar,
    esg_performance,
    pillar_units,
    unit_weights,
)
from seib.scoring.config import PILLARS, Bundle
from seib.scoring.ddq import ddq, ddq_common_components
from seib.scoring.inputs import DroppedUseRowsError, Resolved, resolve
from seib.scoring.normalization import (
    ALL_TIED,
    BASIS_MISMATCH,
    DROPPED_ALL_TIED,
    INSUFFICIENT,
    SCORED,
    UNIT_MISMATCH,
    apply_transform,
    score_fixed_map,
    score_relative,
    unit_ok_for_transform,
)
from seib.scoring.risk import controversy_counts, self_declared_rows

NOT_ASSESSED_STATE = "not_assessed"
OVERALL_RISK_STATE = "not_assessed — base de controvérsias externa não validada para comparação"
ROUND = 6


@dataclass
class GroupMembers:
    group_id: str
    description: str
    reference: list[str]
    positioned: list[str]
    pillars: tuple[str, ...]
    state: str  # ok | group_without_entities
    note: str | None = None


@dataclass
class ScoringResult:
    bundle: Bundle
    tables: dict[str, pl.DataFrame]
    warnings: list[str] = field(default_factory=list)
    derivations_created: list[dict] = field(default_factory=list)
    groups: list[GroupMembers] = field(default_factory=list)
    # motor 0.8, C-1: resumo de criterion_exclusions (declaradas, aplicadas, órfãs); None sem o bloco
    v03_exclusions: dict | None = None
    # ADR-0010: contexto do método v0.3 (ctx, res, grupos, exercícios) para análises em memória que reutilizam
    # o motor sem gravar nada; None quando o método v0.3 está desligado
    v03_sink: dict | None = None
    # cenários não oficiais: id -> (rótulo, tabelas); nunca substituem `tables`
    scenarios: dict[str, tuple[str, dict[str, pl.DataFrame]]] = field(default_factory=dict)
    groups_partial: dict[str, str] = field(default_factory=dict)  # grupo -> rótulo do pilar parcial
    # insumos para a matriz quantitativa (não gravados por report.write)
    resolved: list = field(default_factory=list)
    allv: pl.DataFrame | None = None
    coverage_matrix: pl.DataFrame | None = None
    group_resolved: dict[str, dict] = field(default_factory=dict)
    controversies_path: Path | None = None
    # V-14: observações marcadas como estimativa da própria empresa (critério explícito)
    company_estimates: list[dict] = field(default_factory=list)
    # V-9: (grupo) -> {(entidade, ano): marca} de tamanho de conselho divergente
    board_divergences: dict[str, dict] = field(default_factory=dict)


def _r(x: float | None) -> float | None:
    return None if x is None else round(float(x), ROUND)


def group_members(bundle: Bundle, registry: Registry) -> list[GroupMembers]:
    """Resolve as empresas de referência e as só posicionadas de cada grupo de comparação."""
    cfg = bundle.config
    out = []
    for gid, g in sorted(cfg.comparison_groups.items()):
        pillars = ("S", "G") if g.indicators == "governance_social_only" else PILLARS
        if g.reference_from == "universe":
            ref = list(cfg.universe.reference_set)
            pos = list(cfg.universe.positioned_only if g.positioned_only is None else g.positioned_only)
            out.append(GroupMembers(gid, g.description, ref, pos, pillars, "ok"))
            continue
        matched = sorted(e.entity_id for e in registry.entities if e.peer_group in g.reference_peer_groups)
        if not matched:
            out.append(
                GroupMembers(
                    gid,
                    g.description,
                    [],
                    [],
                    pillars,
                    "group_without_entities",
                    f"nenhuma entidade com peer_group em {g.reference_peer_groups}; "
                    f"o(s) focal(is) {g.include_focal} sozinho(s) não formam grupo",
                )
            )
            continue
        ref = sorted(set(matched) | set(g.include_focal))
        pos = [e for e in (g.positioned_only or []) if e not in ref]
        out.append(GroupMembers(gid, g.description, ref, pos, pillars, "ok"))
    return out


def _norm_unit(u: str | None) -> str:
    return (u or "<sem unidade>").strip().lower()


def score_indicator_year(
    ind: str,
    pillar: str,
    theme: str,
    unit_id: str,
    year: int,
    gm: GroupMembers,
    entities: list[str],
    res: dict[tuple, Resolved],
    bundle: Bundle,
    absence_ctx: AbsenceContext | None = None,
) -> tuple[list[dict], str]:
    """Notas de um indicador num exercício para um grupo. Devolve linhas e o estado do indicador.

    Com `publication` (v0.3), cada linha recebe o estado de publicação do indicador no
    exercício: `ranked` (>= ranking_min_peers pares e nota), `descriptive` (exatamente
    descriptive_peers: valores lado a lado e distância à mediana, sem nota nem posição),
    `data_only` (menos pares, ou indicador sem nota por unidade/base/empate) e, nos cenários
    com mínimo reduzido, `exploratory_inconclusive`. Toda célula sem valor utilizável recebe
    a categoria de ausência (R-10)."""
    cfg = bundle.config
    role = bundle.roles.by_id()[ind]
    transform = bundle.transform_for(ind)
    # mapa fixo dá a NOTA só para booleano/categórico (H1.5); para indicador quantitativo o
    # mapa converte a categoria em VALOR (resolvido em inputs) e o valor é relativizado
    fixed = cfg.normalization.fixed_maps.get(ind) if role.value_kind in ("boolean", "categorical") else None
    rows: dict[str, dict] = {}
    cand: dict[str, Resolved] = {}
    for e in entities:
        r = res.get((ind, e, year))
        member = "reference" if e in gm.reference else "positioned"
        row = {
            "group_id": gm.group_id,
            "fiscal_year": year,
            "pillar": pillar,
            "theme": theme,
            "unit_id": unit_id,
            "indicator_id": ind,
            "entity_id": e,
            "membership": member,
            "polarity": role.polarity,
            "transform": None
            if transform is None
            else (transform if isinstance(transform, str) else f"cap:{transform.cap:g}"),
            "harmonized_status": None if r is None else r.status,
            "status": None,
            "indicator_status": None,
            "raw_value": None,
            "value_num": None,
            "category": None,
            "unit": None,
            "transformed_value": None,
            "n_peers": None,
            "rank_mean": None,
            "position": None,
            "score": None,
            "best_value": None,
            "distance_to_best": None,
            "nature": None,
            "input_natures": None,
            "verification": None,
            "evidence_class": None,
            "restriction_level": None,
            "perimeter": None,
            "basis": None,
            "measurement_basis": None,
            "period_end": None,
            "derivation": None,
            "input_version_ids": None,
            "derived_version_id": None,
            "flags": None,
            "exclusion_reason": None,
            "exclusion_stage": None,
            "detail": None,
            "absence_category": None,
            "publication_state": None,
            "peer_median": None,
            "distance_to_median": None,
            "year_basis": "fiscal_year" if r is None else r.year_basis,
            "period_label": None if r is None else r.period_label,
            "positioned_rank_equivalent": None,
            "descriptive_note": None,
        }
        if r is None:
            row["status"] = "not_in_table"
            row["exclusion_reason"] = "sem linha na tabela harmonizada"
        else:
            row.update(
                raw_value=r.raw_display,
                value_num=r.value,
                category=r.category,
                unit=r.unit,
                nature=r.nature,
                input_natures=",".join(r.input_natures) or None,
                verification=r.verification,
                evidence_class=r.evidence_class,
                restriction_level=r.restriction_level,
                perimeter=r.perimeter,
                basis=r.basis,
                measurement_basis=r.measurement_basis,
                period_end=r.period_end,
                derivation=r.derivation,
                input_version_ids=",".join(r.input_version_ids) or None,
                derived_version_id=r.derived_version_id,
                flags=" | ".join(sorted(set(r.flags))) or None,
                exclusion_reason=r.exclusion_reason,
                exclusion_stage=r.exclusion_stage,
            )
            if r.status == "missing":
                row["status"] = "missing"
            elif r.status == "exclude":
                row["status"] = "excluded"
            elif fixed is not None:
                if r.category is None:
                    row.update(
                        status="excluded", exclusion_reason="categoria_ausente_para_mapa_fixo", exclusion_stage="engine"
                    )
                else:
                    cand[e] = r
            elif r.value is None:
                row.update(status="excluded", exclusion_reason="valor_nao_numerico", exclusion_stage="engine")
            elif not unit_ok_for_transform(r.unit, transform):
                row.update(
                    status="excluded",
                    exclusion_reason=f"unidade_incompativel_com_transformacao: {r.unit}",
                    exclusion_stage="engine",
                )
            else:
                cand[e] = r
        rows[e] = row

    ref_c = {e: r for e, r in cand.items() if e in gm.reference}
    pos_c = {e: r for e, r in cand.items() if e not in gm.reference}
    ind_status = None
    detail = None
    if fixed is None and ref_c:
        units = {_norm_unit(r.unit) for r in ref_c.values() if not r.value_from_map}
        if len(units) > 1:
            ind_status, detail = UNIT_MISMATCH, f"unidades divergentes no conjunto de referência: {sorted(units)}"
        elif units:
            ref_unit = next(iter(units))
            for e, r in list(pos_c.items()):
                if not r.value_from_map and _norm_unit(r.unit) != ref_unit:
                    rows[e].update(
                        status="excluded",
                        exclusion_stage="engine",
                        exclusion_reason=f"unidade_diferente_do_conjunto: {r.unit} vs {ref_unit}",
                    )
                    del pos_c[e]
        if ind_status is None and cfg.comparability.require_same_basis:
            # só bases de medição bloqueiam (comparability.measurement_bases); demais são neutras
            bases = {r.measurement_basis for r in ref_c.values() if r.measurement_basis}
            if len(bases) > 1:
                ind_status, detail = BASIS_MISMATCH, f"bases divergentes no conjunto de referência: {sorted(bases)}"
            elif bases:
                b = next(iter(bases))
                for e, r in list(pos_c.items()):
                    if r.measurement_basis and r.measurement_basis != b:
                        rows[e].update(
                            status="excluded",
                            exclusion_stage="engine",
                            exclusion_reason=f"base_diferente_do_conjunto: {r.measurement_basis} vs {b}",
                        )
                        del pos_c[e]

    if ind_status is None:
        if fixed is not None:
            norm, unmapped = score_fixed_map(
                {e: r.category for e, r in ref_c.items()},
                {e: r.category for e, r in pos_c.items()},
                fixed,
                min_peers=cfg.normalization.min_peers,
                drop_if_all_tied=cfg.normalization.drop_if_all_tied_applies_to_fixed_maps,
            )
            for e, c in unmapped.items():
                rows[e].update(
                    status="excluded", exclusion_stage="engine", exclusion_reason=f"categoria_sem_mapa_fixo: {c}"
                )
        else:
            norm = score_relative(
                {e: r.value for e, r in ref_c.items()},
                {e: r.value for e, r in pos_c.items()},
                role.polarity,
                min_peers=cfg.normalization.min_peers,
                drop_if_all_tied=cfg.normalization.drop_if_all_tied,
                transform=transform,
            )
        ind_status, detail = norm.status, norm.detail
        n_peers = norm.n_peers
        for e in cand:
            row = rows[e]
            if row["status"] is not None:
                continue
            row["transformed_value"] = _r(norm.transformed.get(e))
            if e in norm.scores:
                row["score"] = _r(norm.scores[e])
                row["status"] = "scored" if e in gm.reference else "positioned"
                if e in gm.reference:
                    row["rank_mean"] = norm.ranks.get(e)
                    row["position"] = norm.positions.get(e)
                else:
                    # V-14: rede posicionada não ocupa posição do universo principal; coluna própria
                    row["positioned_rank_equivalent"] = norm.positions.get(e)
                row["best_value"] = _r(norm.best_value)
                if norm.best_value is not None and e in norm.transformed:
                    row["distance_to_best"] = _r(abs(norm.best_value - norm.transformed[e]))
            else:
                row["status"] = f"value_shown_no_score: {norm.status}"
    else:
        n_peers = len(ref_c)
        for e in cand:
            if rows[e]["status"] is None:
                rows[e]["status"] = f"value_shown_no_score: {ind_status}"
    for row in rows.values():
        row["indicator_status"] = ind_status
        row["n_peers"] = n_peers
        row["detail"] = detail
    _publication(rows, ind_status, n_peers, ref_c, cand, fixed, transform, gm, cfg, ind)
    for e, row in rows.items():
        if row["status"] in ("missing", "not_in_table", "excluded"):
            r = res.get((ind, e, year))
            ctx = absence_ctx or AbsenceContext()
            row["absence_category"] = absence.categorize(
                harmonized_status=None if r is None else r.status,
                declared=None if r is None else r.absence_category,
                exclusion_reason=row["exclusion_reason"],
                coverage_status=ctx.coverage.get((ind, e, year)),
                silver_conflict=(ind, e, year) in ctx.conflicts,
            )
            if row["status"] == "excluded" and (r is None or r.status == "use"):
                # exclusão do motor numa linha `use`: a categoria vem do motivo, não da cobertura
                row["absence_category"] = absence.from_exclusion_reason(row["exclusion_reason"])
    return [rows[e] for e in entities], ind_status


@dataclass
class AbsenceContext:
    """Contexto para derivar a categoria de ausência: nota de cobertura e conflitos em Silver."""

    coverage: dict[tuple, str] = field(default_factory=dict)  # (ind, ent, ano) -> status da Coverage Matrix
    conflicts: set[tuple] = field(default_factory=set)  # (ind, ent, ano) com valor vigente em conflito


FORCED_DESCRIPTIVE_STATUS = "descriptive_forced_non_homogeneous_definitions"
FORCED_DESCRIPTIVE_LABEL = "comparação descritiva — definições não homogêneas (V-2)"
_NO_VALUE = ("excluded", "missing", "not_in_table")


def _publication(
    rows: dict[str, dict],
    ind_status: str,
    n_peers: int,
    ref_c: dict,
    cand: dict,
    fixed,
    transform,
    gm: GroupMembers,
    cfg,
    ind: str | None = None,
) -> None:
    """Estado de publicação do indicador no exercício (regras do Ciclo 2; V-2 da v0.4)."""
    pub = cfg.publication
    if pub is None:
        return
    v4 = cfg.publication_v04
    forced = v4 is not None and ind in cfg.force_descriptive_v07
    if forced and n_peers >= pub.descriptive_peers:
        # V-2: definições não homogêneas entre empresas -> descritivo mesmo com >= 4 pares
        state = "descriptive"
    elif ind_status == SCORED and n_peers >= pub.ranking_min_peers:
        state = "ranked"
    elif ind_status == SCORED:
        state = "exploratory_inconclusive"  # só ocorre em cenário com mínimo reduzido
    elif n_peers == pub.descriptive_peers and ind_status == INSUFFICIENT:
        state = "descriptive"
    else:
        state = "data_only"
    med = None
    if state == "descriptive":
        vals = (
            sorted(apply_transform(r.value, transform) for r in ref_c.values() if r.value is not None)
            if fixed is None
            else []
        )
        if vals:
            med = statistics.median(vals)
    for e, row in rows.items():
        row["publication_state"] = state
        if state in ("descriptive", "data_only"):
            row["score"] = None
            row["position"] = None
            row["rank_mean"] = None
            row["positioned_rank_equivalent"] = None
            row["distance_to_best"] = None
            row["best_value"] = None
        if forced:
            row["indicator_status"] = FORCED_DESCRIPTIVE_STATUS
            if row["status"] in ("scored", "positioned"):
                row["status"] = f"value_shown_no_score: {FORCED_DESCRIPTIVE_STATUS}"
        # V-14: distância à mediana só para valores que entram na comparação (nunca para excluídos)
        if med is not None and e in cand and cand[e].value is not None and row["status"] not in _NO_VALUE:
            row["peer_median"] = _r(med)
            row["distance_to_median"] = _r(apply_transform(cand[e].value, transform) - med)
        if state == "descriptive" and e in cand and row["status"] not in _NO_VALUE:
            r = cand[e]
            n_txt = f"{r.denominator_total:g}" if r.denominator_total is not None else "não informado"
            row["descriptive_note"] = (
                (FORCED_DESCRIPTIVE_LABEL + ". " if forced else "")
                + f"Definição (como publicada): perímetro {r.perimeter or '—'}; base {r.basis or '—'}"
                + (f"; {r.rationale.strip().rstrip('.')}" if r.rationale else "")
                + f". n (denominador) = {n_txt}. Pares com valor: {n_peers}."
            )


@dataclass
class GroupInputs:
    """Insumos próprios de um grupo (ex.: B3 por regra do FRE) e modo de saída parcial."""

    resolved: dict[tuple, Resolved]
    indicators: tuple[str, ...]  # indicadores pontuados no grupo
    partial_pillar: str | None  # pilar parcial rotulado (sem ESG consolidado)
    partial_label: str | None
    partial_indicators: tuple[str, ...]
    source: str  # rótulo da origem dos insumos
    # V-9: (entidade, ano) -> marca de tamanho de conselho divergente entre 7.3 (G01) e 7.1D (G03)
    divergent: dict[tuple, str] = field(default_factory=dict)
    # regras B3 v0.3: linhas exibidas sem nota (tabela `b3_indicator_values`); vazio na v0.2
    data_only: list[dict] = field(default_factory=list)


BOARD_SIZE_FLAG = "tamanho_do_conselho_divergente_entre_secoes"


def board_size_divergences(resolved: list[Resolved]) -> dict[tuple, str]:
    """V-9: na mesma versão do FRE, tamanho do conselho pela seção 7.3 (denominador de G01) ≠
    pela 7.1D (denominador de G03). Marca a entidade-ano (não exclui)."""
    from seib.scoring.b3_rules import fre_reference

    by = {r.key: r for r in resolved if r.usable and r.denominator_total is not None}
    out: dict[tuple, str] = {}
    for (ind, e, y), g01 in by.items():
        if ind != "G01" or ("G03", e, y) not in by:
            continue
        g03 = by[("G03", e, y)]
        v01 = {fre_reference(x) for x in g01.input_rows}
        v03 = {fre_reference(x) for x in g03.input_rows}
        if len(v01) != 1 or v01 != v03 or None in next(iter(v01)):
            continue  # versões diferentes ou ilegíveis: não se compara
        if abs(g01.denominator_total - g03.denominator_total) > 1e-9:
            ref, ver = next(iter(v01))
            out[(e, y)] = (
                f"{BOARD_SIZE_FLAG}: seção 7.3 (G01) = {g01.denominator_total:g}; seção 7.1D (G03) = "
                f"{g03.denominator_total:g} (FRE ano-ref {ref} versão {ver}); não excluído"
            )
    return out


def b3_group_inputs(
    bundle: Bundle, registry: Registry, allv: pl.DataFrame, rules, rules_id, warnings: list[str]
) -> dict[str, GroupInputs]:
    """Linhas da B3 geradas pela regra do FRE e resolvidas como a tabela harmonizada."""
    from seib.scoring import b3_rules

    out: dict[str, GroupInputs] = {}
    gm = next((g for g in group_members(bundle, registry) if g.group_id == rules.group), None)
    if gm is None or gm.state != "ok":
        return out
    board_rule = bundle.config.comparison_groups[rules.group].board_snapshot_rule
    if board_rule is None and not b3_rules.is_v02(rules):
        warnings.append(
            f"[{rules.group}] board_snapshot_rule ausente na configuração: G01/G03/G07 pela regra "
            "do ano de referência (não corrigido B-1)"
        )
    rows, notes = b3_rules.build_rows(rules, gm.reference, allv, board_rule, bundle.config.b3_board_label)
    warnings.extend(notes)
    rb = replace(bundle, harmonized=b3_rules.as_table(rules, rows))
    resolved, w = resolve(rb, allv, registry)
    warnings.extend(f"[{rules.group}] {x}" for x in w)
    pp = rules.partial_pillar
    divergent = board_size_divergences(resolved)
    for r in resolved:
        if r.indicator_id in ("G01", "G03") and (r.entity_id, r.fiscal_year) in divergent:
            r.flags.append(divergent[(r.entity_id, r.fiscal_year)])
    pub = bundle.config.publication
    last = pub.last_closed_fiscal_year if pub is not None and pub.closed_fiscal_years_only else None
    data_only, do_notes = b3_rules.build_data_only(rules, gm.reference, allv, last)
    warnings.extend(f"[{rules.group}] {x}" for x in do_notes)
    out[rules.group] = GroupInputs(
        {r.key: r for r in resolved},
        tuple(sorted(rules.rules)),
        pp.pillar,
        pp.label,
        tuple(pp.indicators),
        f"b3_fre_rules {rules_id.version} ({rules_id.sha256[:12]})",
        divergent,
        data_only,
    )
    return out


def run(
    paths: Paths,
    registry: Registry,
    bundle: Bundle,
    *,
    persist_derivations: bool = False,
    controversies_path: Path | None = None,
    b3_rules=None,
) -> ScoringResult:
    """Executa o scoring. Não escreve em Silver (B-2); `persist_derivations` é mantido só por
    compatibilidade de assinatura e é ignorado."""
    store = SilverStore(paths.silver)
    allv = all_versions(store, registry)  # valores vigentes lidos DIRETO de Silver
    resolved, warnings = resolve(bundle, allv, registry)
    warnings = list(bundle.warnings) + warnings
    result = ScoringResult(bundle, {}, warnings)
    # B-2: o motor não escreve em Silver; derivações e linhagem vão para Gold
    ders, der_inputs = derive.build(resolved)
    result.derivations_created = ders
    matrix = build_matrix(store, registry)
    ctrl_path = controversies_path or (paths.staging / "_controversies" / "events.jsonl")
    group_inputs = b3_group_inputs(bundle, registry, allv, *b3_rules, warnings) if b3_rules else {}
    doc_pub = _document_dates(store)
    v03_sink: dict = {}
    result.tables, result.groups = _score(
        registry, bundle, resolved, allv, matrix, ctrl_path, warnings, group_inputs, doc_pub, v03_sink
    )
    if v03_sink:
        result.v03_exclusions = v03_sink["ctx"].exclusion_summary
        result.v03_sink = v03_sink
    if v03_sink and bundle.config.method_v03.sensitivity.enabled:
        # motor 0.8, passo 7: cenários C01–C23 e "sem a exclusão X" (nunca nas tabelas oficiais) e estabilidade
        sens, stab = engine_v03.run_sensitivity(
            v03_sink["ctx"],
            [g for g in v03_sink["groups"] if g.group_id in v03_sink["years"]],
            v03_sink["res"],
            v03_sink["years"],
            v03_sink["official"],
        )
        # 0.13.0 (V16-01): os avisos de cenário nascem depois da cópia feita em `_score`; sem isto não chegam ao manifest
        warnings.extend(w for w in v03_sink["ctx"].warnings if w.startswith("[cenário") and w not in warnings)
        prov_s = bundle.provenance()
        for name, rows in (("sensitivity_v03", sens), ("ranking_stability", stab)):
            df = _frame(rows, None)
            result.tables[name] = df.with_columns(
                *[pl.lit(v, dtype=pl.String).alias(c) for c, v in prov_s.items()],
                pl.lit(ENGINE_VERSION).alias("engine_version"),
                *([] if "scenario_id" in df.columns else [pl.lit("sensitivity").alias("scenario_id")]),
            )
    # V-1: linhas `use` da tabela harmonizada descartadas pelo motor -> erro (antes de gravar
    # qualquer saída), exceto catálogo de risco, que vira aviso e tabela `dropped_rows`
    dropped = dropped_use_rows(resolved, result.tables["indicator_scores_all_years"], group_inputs)
    result.tables.pop("indicator_scores_all_years")
    v4 = bundle.config.publication_v04
    if v4 is not None:
        errors = [d for d in dropped if d["severity"] == "error"]
        if errors and v4.dropped_use_row_is_error:
            raise DroppedUseRowsError(
                [
                    f"{d['indicator_id']}/{d['entity_id']}/{d['fiscal_year']} ({d['pilot_use']}; etapa {d['stage']}): "
                    f"{d['reason']}"
                    for d in errors
                ]
            )
        for d in dropped:
            if d["severity"] != "error":
                warnings.append(
                    f"[V-1] linha `use` do catálogo de risco descartada: {d['indicator_id']}/"
                    f"{d['entity_id']}/{d['fiscal_year']}: {d['reason']}"
                )
        prov = bundle.provenance()
        result.tables["dropped_rows"] = _frame(dropped, DROPPED_SCHEMA).with_columns(
            *[pl.lit(v, dtype=pl.String).alias(c) for c, v in prov.items()],
            pl.lit(ENGINE_VERSION).alias("engine_version"),
            pl.lit("official").alias("scenario_id"),
        )
        result.company_estimates = company_estimate_cells(allv, bundle)
    data_only = [r for gi in group_inputs.values() for r in gi.data_only]
    if data_only:
        # regras B3 v0.3: indicadores exibidos SEM nota (só existe quando as regras têm `data_only`)
        from seib.scoring.b3_rules import DATA_ONLY_SCHEMA

        prov0 = bundle.provenance()
        result.tables["b3_indicator_values"] = _frame(data_only, DATA_ONLY_SCHEMA).with_columns(
            *[pl.lit(v, dtype=pl.String).alias(c) for c, v in prov0.items()],
            pl.lit(ENGINE_VERSION).alias("engine_version"),
            pl.lit("official").alias("scenario_id"),
        )
    result.groups_partial = {g: gi.partial_pillar for g, gi in group_inputs.items()}
    result.resolved, result.allv, result.coverage_matrix = resolved, allv, matrix
    result.group_resolved = {g: gi.resolved for g, gi in group_inputs.items()}
    result.board_divergences = {g: gi.divergent for g, gi in group_inputs.items()}
    result.controversies_path = ctrl_path
    prov = bundle.provenance()
    for name, rows, schema in (
        ("derivations", ders, None),
        (
            "derivation_inputs",
            der_inputs,
            {"derivation_id": pl.String, "input_version_id": pl.String, "role": pl.String},
        ),
    ):
        df = _frame(rows, schema)
        result.tables[name] = df.with_columns(
            *[pl.lit(v, dtype=pl.String).alias(c) for c, v in prov.items()],
            pl.lit(ENGINE_VERSION).alias("engine_version"),
            pl.lit("official").alias("scenario_id"),
        )
    for sid, sc in sorted(bundle.config.scenarios.items()):
        sb = replace(bundle, config=bundle.scenario_config(sid))
        s_res, s_warn = resolve(sb, allv, registry)
        derive.build(s_res)
        s_gi = b3_group_inputs(sb, registry, allv, *b3_rules, []) if b3_rules else {}
        tables, _ = _score(registry, sb, s_res, allv, matrix, ctrl_path, [], s_gi, doc_pub)
        tables.pop("indicator_scores_all_years", None)
        if v4 is not None:
            tables = _scenario_tables_v04(tables, v4)
        label = f"{bundle.config.label} | CENÁRIO NÃO OFICIAL: {sc.label}"
        result.scenarios[sid] = (
            sc.label,
            {
                k: df.with_columns(
                    pl.lit(label).alias("label"),
                    pl.lit(sid).alias("scenario_id"),
                    pl.lit(sc.label).alias("scenario_label"),
                    pl.lit(json.dumps(sc.overrides, sort_keys=True)).alias("scenario_overrides"),
                )
                for k, df in tables.items()
            },
        )
    result.warnings = warnings
    return result


DROPPED_SCHEMA = {
    "severity": pl.String,
    "stage": pl.String,
    "group_id": pl.String,
    "indicator_id": pl.String,
    "entity_id": pl.String,
    "fiscal_year": pl.Int64,
    "pilot_use": pl.String,
    "reason": pl.String,
    "input_version_ids": pl.String,
}


def dropped_use_rows(
    resolved: list[Resolved], ind_all: pl.DataFrame, group_inputs: dict[str, GroupInputs]
) -> list[dict]:
    """V-1: toda linha `use` da tabela harmonizada que o motor descartou — na resolução
    (unidade, perímetro, período, base, natureza, rejeitada, conflito) ou na nota (unidade/base
    diferente do conjunto, transformação, mapa fixo). Catálogo de risco = aviso; resto = erro."""
    out: list[dict] = []
    seen: set[tuple] = set()
    for r in resolved:
        if r.table_status == "use" and r.status == "exclude":
            seen.add(r.key)
            out.append(
                {
                    "severity": "warning_risk_catalog" if r.pilot_use == "risk_score" else "error",
                    "stage": "resolution",
                    "group_id": None,
                    "indicator_id": r.indicator_id,
                    "entity_id": r.entity_id,
                    "fiscal_year": r.fiscal_year,
                    "pilot_use": r.pilot_use,
                    "reason": r.exclusion_reason,
                    "input_version_ids": ",".join(r.input_version_ids) or None,
                }
            )
    if ind_all.height:
        sub = ind_all.filter(
            ~pl.col("group_id").is_in(list(group_inputs))
            & (pl.col("status") == "excluded")
            & (pl.col("harmonized_status") == "use")
        )
        for x in sub.iter_rows(named=True):
            k = (x["indicator_id"], x["entity_id"], x["fiscal_year"])
            if k in seen:
                continue
            seen.add(k)
            out.append(
                {
                    "severity": "error",
                    "stage": "scoring",
                    "group_id": x["group_id"],
                    "indicator_id": x["indicator_id"],
                    "entity_id": x["entity_id"],
                    "fiscal_year": x["fiscal_year"],
                    "pilot_use": "pillar_score",
                    "reason": x["exclusion_reason"],
                    "input_version_ids": x["input_version_ids"],
                }
            )
    out.sort(key=lambda d: (d["severity"], d["indicator_id"], d["entity_id"], d["fiscal_year"]))
    return out


def _document_dates(store: SilverStore) -> dict[str, object]:
    """document_id -> data de publicação do documento (Silver), quando registrada."""
    try:
        d = store.read("document")
    except Exception:  # noqa: BLE001 — Silver sem tabela de documentos: sem datas
        return {}
    if d.height == 0 or "published_at" not in d.columns:
        return {}
    return {
        r["document_id"]: r["published_at"]
        for r in d.select("document_id", "published_at").iter_rows(named=True)
        if r["published_at"] is not None
    }


def company_estimate_cells(allv: pl.DataFrame, bundle: Bundle) -> list[dict]:
    """V-14: observações vigentes cuja flag/base declara estimativa da própria empresa."""
    from seib.scoring.inputs import is_company_estimate

    if allv.height == 0:
        return []
    cur = allv.filter(
        pl.col("is_current") & (pl.col("indicator_kind") == "dictionary") & pl.col("fiscal_year").is_not_null()
    )
    out = []
    for r in cur.iter_rows(named=True):
        if r["nature"] != "estimated" and is_company_estimate(r):
            out.append(
                {
                    "indicator_id": r["indicator_id"],
                    "entity_id": r["entity_id"],
                    "fiscal_year": r["fiscal_year"],
                    "version_id": r["version_id"],
                    "nature_silver": r["nature"],
                }
            )
    return sorted(out, key=lambda d: (d["indicator_id"], d["entity_id"], d["fiscal_year"], d["version_id"]))


SCENARIO_NOTE = (
    "CENÁRIO EXPLORATÓRIO — INCONCLUSIVO: só notas por indicador; sem pilares nem rankings "
    "(V-5 da auditoria da v0.3)"
)


def _scenario_tables_v04(tables: dict[str, pl.DataFrame], v4) -> dict[str, pl.DataFrame]:
    """V-5: cenário só com notas por indicador no estado `exploratory_inconclusive`."""
    out = {}
    ind = tables["indicator_scores"]
    if "publication_state" in ind.columns:
        ind = ind.filter(pl.col("publication_state") == "exploratory_inconclusive")
    out["indicator_scores"] = ind.with_columns(pl.lit(SCENARIO_NOTE).alias("scenario_note"))
    out["groups"] = tables["groups"]
    if v4.scenarios_emit_pillars:
        out["pillar_scores"] = tables["pillar_scores"]
        out["esg_performance"] = tables["esg_performance"]
    if v4.scenarios_emit_rankings:
        out["rankings"] = tables["rankings"]
    return out


def _year_tag(gi: GroupInputs | None, year: int, cfg) -> dict:
    """V-8: `year_basis` e `period_label` para linhas de pilar, ESG e ranking."""
    if gi is not None:
        bases = {r.year_basis for (i, _, y), r in gi.resolved.items() if y == year and i in gi.partial_indicators}
        if "fre_reference_year" in bases:
            return {
                "year_basis": "fre_reference_year",
                "period_label": f"FRE ano-ref {year} — {cfg.b3_board_label or 'composição do conselho no FRE'}",
            }
        return {
            "year_basis": "fiscal_year",
            "period_label": f"Ano {year} (sem indicador de conselho no ano; S08 pelo ano-ref do FRE − 1)",
        }
    return {"year_basis": "fiscal_year", "period_label": f"Exercício {year}"}


def _ddq_components_only(rows: list[dict]) -> list[dict]:
    """V-6: sem nota agregada comparada entre entidades; só os componentes por entidade e ano."""
    out = []
    for r in rows:
        r = dict(r)
        r.update(ddq_score=None, ddq_state="components_only_not_compared", ddq_comparable=False, weights_used=None)
        r["flags"] = " | ".join(
            x
            for x in (
                r.get("flags"),
                "DDQ: componentes exibidos por entidade, sem nota "
                "agregada e sem ranking (profundidade de coleta desigual; V-6)",
            )
            if x
        )
        out.append(r)
    return out


def _score(
    registry: Registry,
    bundle: Bundle,
    resolved: list[Resolved],
    allv: pl.DataFrame,
    matrix: pl.DataFrame,
    ctrl_path: Path,
    warnings: list[str],
    group_inputs: dict[str, GroupInputs] | None = None,
    doc_pub: dict | None = None,
    v03_sink: dict | None = None,
):
    res = {r.key: r for r in resolved}
    group_inputs = group_inputs or {}
    current = allv.filter(
        pl.col("is_current") & (pl.col("indicator_kind") == "dictionary") & pl.col("fiscal_year").is_not_null()
    )
    cur_by_ey: dict[tuple, list[dict]] = {}
    for r in current.iter_rows(named=True):
        cur_by_ey.setdefault((r["entity_id"], r["fiscal_year"]), []).append(r)
    # visão sem rejeitadas e sem conflito, como current_values (para R e para o painel de risco)
    clean_by_ey = {
        k: [r for r in v if r["verification_status"] != "rejected" and not r["in_conflict"]]
        for k, v in cur_by_ey.items()
    }
    mat_by_ey: dict[tuple, list[dict]] = {}
    for r in matrix.filter(pl.col("indicator_kind") == "dictionary").iter_rows(named=True):
        mat_by_ey.setdefault((r["entity_id"], r["fiscal_year"]), []).append(r)

    roles = bundle.roles.by_id()
    groups = group_members(bundle, registry)
    themes = {m.id: m.theme for m in bundle.matrix.indicators} if bundle.matrix is not None else None
    actx = AbsenceContext(
        coverage={
            (r["indicator_id"], r["entity_id"], r["fiscal_year"]): r["status"]
            for r in matrix.select("indicator_id", "entity_id", "fiscal_year", "status").iter_rows(named=True)
        },
        conflicts={
            (r["indicator_id"], r["entity_id"], r["fiscal_year"])
            for r in current.filter(pl.col("in_conflict"))
            .select("indicator_id", "entity_id", "fiscal_year")
            .iter_rows(named=True)
        },
    )
    years_by_entity: dict[str, set[int]] = {}
    for r in resolved:
        years_by_entity.setdefault(r.entity_id, set()).add(r.fiscal_year)

    t_ind, t_pil, t_esg, t_rank, t_ddq, t_risk, t_cov, t_groups = [], [], [], [], [], [], [], []
    cfg = bundle.config
    # motor 0.8: método v0.3 (só com method_v03.enabled; senão nada muda)
    v3ctx = engine_v03.build_context(bundle, registry, allv, actx) if cfg.v03_on else None
    t_stats, t_theme, v03_official, v03_years = [], [], {}, {}
    t_partial: list[dict] = []  # motor 0.8.1 (Y-2): ESG fora do ranking principal (ranking_scope: all_pillars)
    scenarios = [("base", dict(cfg.esg_performance.weights))] + [
        (f"sens_{i + 1}_E{s['E']:.2f}_S{s['S']:.2f}_G{s['G']:.2f}", dict(s))
        for i, s in enumerate(cfg.esg_performance.sensitivity)
    ]

    for gm in groups:
        gi = group_inputs.get(gm.group_id)
        res_g = gi.resolved if gi else res
        yrs_g = years_by_entity
        if gi:
            yrs_g = {}
            for _, e, y in gi.resolved:
                yrs_g.setdefault(e, set()).add(y)
        members = gm.reference + gm.positioned
        years = sorted({y for e in members for y in yrs_g.get(e, ())})
        pub0 = cfg.publication
        # V-13: anos posteriores ao último exercício encerrado não são listados como anos do grupo
        shown_years = [
            y for y in years if pub0 is None or not pub0.closed_fiscal_years_only or y <= pub0.last_closed_fiscal_year
        ]
        t_groups.append(
            {
                "group_id": gm.group_id,
                "description": gm.description,
                "state": gm.state,
                "reference_set": ",".join(gm.reference) or None,
                "positioned_only": ",".join(gm.positioned) or None,
                "pillars": ",".join(gm.pillars),
                "fiscal_years": ",".join(map(str, shown_years)) or None,
                "note": gm.note,
                "inputs_source": gi.source if gi else "harmonized_table",
                "output_mode": f"partial: {gi.partial_label}; sem ESG Performance" if gi else "full",
            }
        )
        if gm.state != "ok":
            continue
        units, uwarn = pillar_units(roles, registry, gm.pillars, themes)
        warnings.extend(f"[{gm.group_id}] {w}" for w in uwarn)
        if gi:
            units = [u for u in units if u.indicator_id in gi.indicators]
        v03g = v3ctx is not None and gm.group_id in cfg.method_v03.groups and gi is None
        if v03g:
            v03_years[gm.group_id] = [
                y
                for y in years
                if pub0 is None or not pub0.closed_fiscal_years_only or y <= pub0.last_closed_fiscal_year
            ]
        w_units = unit_weights([u for u in units if not gi or u.indicator_id in gi.partial_indicators])
        for year in years:
            ents = list(gm.reference) + [e for e in gm.positioned if year in yrs_g.get(e, ())]
            # V-8: base do ano nas tabelas de pilar, ESG e ranking (B3: ano-ref do FRE)
            ytag = _year_tag(gi, year, cfg)
            pil_start = len(t_pil)
            v03_out = None
            if v03g:
                # motor 0.8 (método v0.3): passos 1–6 do grupo-ano (caminho v0.7 intocado no else)
                ind_rows, pil_rows, esg_by_entity, ye, st_rows, th_rows = engine_v03.official_year(
                    v3ctx, gm, year, ents, res_g, ytag
                )
                t_ind.extend(ind_rows)
                t_pil.extend(pil_rows)
                t_stats.extend(st_rows)
                t_theme.extend(th_rows)
                v03_official[(gm.group_id, year)] = ye
                v03_out = ye
            else:
                unit_scores: dict[str, dict[str, float | None]] = {e: {} for e in ents}
                withdrawn: set[str] = set()
                low_disc: set[str] = set()  # unidades cuja nota só assume até 2 valores entre os pares
                # grupo com insumos por regra (B3): indicador sem nenhuma linha no ano não gera linhas
                year_inds = {i for (i, _, y) in gi.resolved if y == year} if gi else None
                for u in units:
                    if year_inds is not None and u.indicator_id not in year_inds:
                        continue
                    rows, st = score_indicator_year(
                        u.indicator_id, u.pillar, u.theme, u.unit_id, year, gm, ents, res_g, bundle, actx
                    )
                    if st in (ALL_TIED, DROPPED_ALL_TIED):
                        withdrawn.add(u.indicator_id)
                    ref_scores = {
                        row["score"] for row in rows if row["entity_id"] in gm.reference and row["score"] is not None
                    }
                    if 0 < len(ref_scores) <= 2:
                        low_disc.add(u.indicator_id)
                    for row in rows:
                        unit_scores[row["entity_id"]][u.indicator_id] = row["score"]
                        row["unit_weight"] = _r(w_units.get(u.indicator_id))  # peso original no pilar
                    t_ind.extend(rows)
                esg_by_entity: dict[str, dict] = {}
                for e in ents:
                    member = "reference" if e in gm.reference else "positioned"
                    pres = {}
                    for p in PILLARS:
                        if p not in gm.pillars:
                            t_pil.append(
                                {
                                    "group_id": gm.group_id,
                                    "fiscal_year": year,
                                    "entity_id": e,
                                    "membership": member,
                                    "pillar": p,
                                    "state": NOT_APPLICABLE,
                                    "score": None,
                                    "weighted_coverage": None,
                                    "n_units_total": None,
                                    "n_units_scored": None,
                                    "scored_units": None,
                                    "missing_units": None,
                                    "withdrawn_units": None,
                                    "pivotal_units": None,
                                    "low_discrimination_units": None,
                                    "reason": "pilar fora do conjunto de indicadores do grupo",
                                }
                            )
                            continue
                        if gi and p != gi.partial_pillar:
                            t_pil.append(
                                {
                                    "group_id": gm.group_id,
                                    "fiscal_year": year,
                                    "entity_id": e,
                                    "membership": member,
                                    "pillar": p,
                                    "state": "not_computed",
                                    "score": None,
                                    "weighted_coverage": None,
                                    "n_units_total": None,
                                    "n_units_scored": None,
                                    "scored_units": None,
                                    "missing_units": None,
                                    "withdrawn_units": None,
                                    "pivotal_units": None,
                                    "low_discrimination_units": None,
                                    "reason": "grupo com insumos parciais: só notas por indicador neste pilar",
                                }
                            )
                            continue
                        if gi and not (year_inds & set(gi.partial_indicators)):
                            t_pil.append(
                                {
                                    "group_id": gm.group_id,
                                    "fiscal_year": year,
                                    "entity_id": e,
                                    "membership": member,
                                    "pillar": f"{p}_partial",
                                    "pillar_label": gi.partial_label,
                                    "state": "not_computed",
                                    "score": None,
                                    "weighted_coverage": None,
                                    "n_units_total": None,
                                    "n_units_scored": None,
                                    "scored_units": None,
                                    "missing_units": None,
                                    "withdrawn_units": None,
                                    "pivotal_units": None,
                                    "low_discrimination_units": None,
                                    "reason": "nenhum indicador do pilar parcial com dado neste ano",
                                }
                            )
                            continue
                        p_units = [u for u in units if not gi or u.indicator_id in gi.partial_indicators]
                        pr = aggregate_pillar(p, p_units, unit_scores[e], withdrawn, cfg)
                        pres[p] = pr
                        t_pil.append(
                            {
                                "group_id": gm.group_id,
                                "fiscal_year": year,
                                "entity_id": e,
                                "membership": member,
                                "pillar": p if not gi else f"{p}_partial",
                                "pillar_label": gi.partial_label if gi else None,
                                "state": pr.state,
                                "score": _r(pr.score),
                                "weighted_coverage": _r(pr.weighted_coverage),
                                "n_units_total": pr.n_units_total,
                                "n_units_scored": pr.n_units_scored,
                                "scored_units": ",".join(pr.scored_units) or None,
                                "missing_units": ",".join(pr.missing_units) or None,
                                "withdrawn_units": ",".join(pr.withdrawn_units) or None,
                                "reason": pr.reason,
                                "pivotal_units": ",".join(pr.pivotal_units) or None,
                                "low_discrimination_units": (",".join(sorted(set(pr.scored_units) & low_disc)) or None)
                                if pr.state == SCORED
                                else None,
                            }
                        )
                    scen = {}
                    for name, w in scenarios:
                        scen[name] = (
                            esg_performance(pres, w, cfg.esg_performance.missing_pillar_policy, gm.pillars)
                            if not gi
                            else EsgResult(
                                "not_computed", None, {}, f"grupo parcial ({gi.partial_label}): sem ESG Performance"
                            )
                        )
                    base = scen["base"]
                    vals = [s.score for s in scen.values() if s.score is not None]
                    row = {"group_id": gm.group_id, "fiscal_year": year, "entity_id": e, "membership": member}
                    for p in PILLARS:
                        pr = pres.get(p)
                        if gi is not None:
                            # C-4: pilar parcial da B3 em colunas próprias, rotuladas; pilar completo não calculado
                            row[f"{p}_state"] = "not_computed" if p in gm.pillars else NOT_APPLICABLE
                            row[f"{p}_score"] = None
                            row[f"{p}_weighted_coverage"] = None
                            continue
                        row[f"{p}_state"] = NOT_APPLICABLE if pr is None else pr.state
                        row[f"{p}_score"] = None if pr is None else _r(pr.score)
                        row[f"{p}_weighted_coverage"] = None if pr is None else _r(pr.weighted_coverage)
                    if gi is not None:
                        pr = pres.get(gi.partial_pillar)
                        pp = f"{gi.partial_pillar}_partial"
                        row[f"{pp}_label"] = gi.partial_label
                        row[f"{pp}_state"] = None if pr is None else pr.state
                        row[f"{pp}_score"] = None if pr is None else _r(pr.score)
                        row[f"{pp}_weighted_coverage"] = None if pr is None else _r(pr.weighted_coverage)
                    row.update(
                        {
                            "esg_state": base.state,
                            "esg_score": _r(base.score),
                            "esg_reason": base.reason,
                            "esg_flags": " | ".join(base.flags) or None,
                            "weights_used": ";".join(f"{k}:{v:.4f}" for k, v in sorted(base.weights_used.items())),
                        }
                    )
                    for name, s in scen.items():
                        if name != "base":
                            row[name] = _r(s.score)
                    row["sensitivity_range"] = _r(max(vals) - min(vals)) if base.score is not None and vals else None
                    row["FMS_state"] = NOT_ASSESSED_STATE
                    row["IMS_state"] = NOT_ASSESSED_STATE
                    row["ddq_multiplies_performance"] = False
                    row.update(ytag)
                    row["board_size_flag"] = gi.divergent.get((e, year)) if gi else None
                    esg_by_entity[e] = row
            for prow in t_pil[pil_start:]:
                prow.update(ytag)
                prow["flags"] = (
                    gi.divergent.get((prow["entity_id"], year))
                    if gi and str(prow["pillar"]).endswith("_partial")
                    else None
                )
            # ---- risco por entidade (antes do ranking, para exibir alertas) ----
            alerts_by_entity: dict[str, list[str]] = {}
            for e in ents:
                rr = self_declared_rows(e, year, roles, res, clean_by_ey.get((e, year), []), cfg)
                for x in rr:
                    x.update(
                        group_id=gm.group_id,
                        membership="reference" if e in gm.reference else "positioned",
                        overall_state=OVERALL_RISK_STATE,
                    )
                    if x["critical_alert"]:
                        alerts_by_entity.setdefault(e, []).append(f"{x['indicator_id']}({x['source']})")
                t_risk.extend(rr)
            for e, row in esg_by_entity.items():
                row["critical_alerts"] = ",".join(sorted(set(alerts_by_entity.get(e, [])))) or None
                t_esg.append(row)
            # ---- rankings ----
            rk_rows = (
                engine_v03.ranking_rows(v3ctx, gm, year, esg_by_entity, v03_out, alerts_by_entity)
                if v03g
                else _rankings(gm, year, esg_by_entity, scenarios, alerts_by_entity, gi.partial_pillar if gi else None)
            )
            if v03g:
                t_partial.extend(engine_v03.esg_partial_rows(v3ctx, gm, year, esg_by_entity, v03_out))
            for rk in rk_rows:
                rk.update(ytag)
                rk["board_size_flag"] = gi.divergent.get((rk["entity_id"], year)) if gi else None
                t_rank.append(rk)
            # ---- DDQ e cobertura ----
            v4 = cfg.publication_v04
            skip_ddq = gi is not None and v4 is not None and not v4.ddq_for_b3  # V-6: sem DDQ na B3
            for e in ents:
                member = "reference" if e in gm.reference else "positioned"
                if not skip_ddq:
                    d = ddq(
                        e, year, clean_by_ey.get((e, year), []), mat_by_ey.get((e, year), []), res, cfg, doc_pub or {}
                    )
                    t_ddq.append({"group_id": gm.group_id, "membership": member, **d})
                t_cov.extend(_coverage_rows(gm, year, e, member, mat_by_ey.get((e, year), []), roles, res))

    ctrl, cwarn = controversy_counts(ctrl_path)
    warnings.extend(cwarn)
    t_ctrl = []
    for gm in groups:
        mem = set(gm.reference + gm.positioned)
        for r in ctrl:
            if r["entity_id"] in mem:
                t_ctrl.append({"group_id": gm.group_id, **r})

    t_ddq = ddq_common_components(t_ddq, groups, cfg)
    if cfg.publication_v04 is not None and not cfg.publication_v04.ddq_aggregate_comparison:
        t_ddq = _ddq_components_only(t_ddq)
    ind_df = _frame(t_ind, {**IND_SCHEMA, **IND_SCHEMA_V03} if v3ctx is not None else IND_SCHEMA)
    ind_all_years = ind_df
    in_progress = ind_df.head(0)
    pub = cfg.publication
    if pub is not None and pub.closed_fiscal_years_only:
        # R-2: só exercícios encerrados em resumos, rankings e pilares; o resto vai para uma
        # tabela à parte, sem nota nem posição
        last = pub.last_closed_fiscal_year
        in_progress = ind_df.filter(pl.col("fiscal_year") > last).with_columns(
            pl.lit(None, dtype=pl.Float64).alias("score"),
            pl.lit(None, dtype=pl.Int64).alias("position"),
            pl.lit(None, dtype=pl.Float64).alias("rank_mean"),
            pl.lit(None, dtype=pl.Int64).alias("positioned_rank_equivalent"),
            pl.lit("in_progress_not_published").alias("publication_state"),
            pl.lit(
                f"FOTOGRAFIA EM CURSO — ano posterior ao último exercício encerrado ({last}); "
                "fora de resumos, rankings e pilares"
            ).alias("year_status"),
        )
        ind_df = ind_df.filter(pl.col("fiscal_year") <= last)
        t_pil = [r for r in t_pil if r["fiscal_year"] <= last]
        t_esg = [r for r in t_esg if r["fiscal_year"] <= last]
        t_rank = [r for r in t_rank if r["fiscal_year"] <= last]
        t_ddq = [r for r in t_ddq if r["fiscal_year"] <= last]
        t_stats = [r for r in t_stats if r["fiscal_year"] <= last]
        t_theme = [r for r in t_theme if r["fiscal_year"] <= last]
        t_partial = [r for r in t_partial if r["fiscal_year"] <= last]
    excl = _exclusions(ind_df, resolved, groups, roles)
    missing = ind_df.filter(
        (pl.col("membership") == "reference") & pl.col("status").is_in(["missing", "not_in_table"])
    ).select(
        "group_id",
        "fiscal_year",
        "pillar",
        "theme",
        "indicator_id",
        "entity_id",
        "status",
        "harmonized_status",
        "exclusion_reason",
        "indicator_status",
    )
    prov = bundle.provenance()
    tables = {
        "groups": pl.DataFrame(t_groups, infer_schema_length=None) if t_groups else pl.DataFrame(),
        "indicator_scores": ind_df,
        "in_progress_indicator_values": in_progress,
        "pillar_scores": _frame(t_pil, None),
        "esg_performance": _frame(t_esg, None),
        "rankings": _frame(t_rank, None),
        "ddq": _frame(t_ddq, None),
        "risk_panel": _frame(t_risk, None),
        "controversy_counts": _frame(t_ctrl, None),
        "coverage": _frame(t_cov, None),
        "exclusions": excl,
        "reference_missing": missing,
        "outputs_status": _outputs_status(t_pil, t_esg, t_ddq, t_cov, groups, group_inputs, cfg),
        # só para a checagem V-1 em run(); retirada antes de gravar
        "indicator_scores_all_years": ind_all_years,
    }
    if v3ctx is not None:
        # motor 0.8: tabelas novas do método v0.3 (só com o método ligado)
        tables["group_stats"] = _frame(t_stats, None)
        tables["theme_profile"] = _frame(t_theme, None)
        if cfg.method_v03.esg.ranking_scope == "all_pillars":
            # motor 0.8.1 (Y-2): tabela nova só com o ranking principal restrito a três pilares
            tables["esg_partial"] = _frame(t_partial, ESG_PARTIAL_SCHEMA)
        warnings.extend(v3ctx.warnings)
        if v03_sink is not None:
            v03_sink.update(ctx=v3ctx, official=v03_official, years=v03_years, res=res, groups=groups)
    for k, df in tables.items():
        tables[k] = df.with_columns(
            *[pl.lit(v, dtype=pl.String).alias(c) for c, v in prov.items()],
            pl.lit(ENGINE_VERSION).alias("engine_version"),
            pl.lit("official").alias("scenario_id"),
        )
    return tables, groups


ESG_PARTIAL_SCHEMA = {
    "group_id": pl.String,
    "fiscal_year": pl.Int64,
    "entity_id": pl.String,
    "pillars_used": pl.String,
    "missing_pillars": pl.String,
    "score": pl.Float64,
    "level": pl.String,
    "confidence": pl.String,
    "renormalized": pl.Boolean,
    "weights_used": pl.String,
    "reason": pl.String,
    "method_label": pl.String,
}


IND_SCHEMA = {
    "group_id": pl.String,
    "fiscal_year": pl.Int64,
    "pillar": pl.String,
    "theme": pl.String,
    "unit_id": pl.String,
    "indicator_id": pl.String,
    "entity_id": pl.String,
    "membership": pl.String,
    "polarity": pl.String,
    "transform": pl.String,
    "harmonized_status": pl.String,
    "status": pl.String,
    "indicator_status": pl.String,
    "raw_value": pl.String,
    "value_num": pl.Float64,
    "category": pl.String,
    "unit": pl.String,
    "transformed_value": pl.Float64,
    "n_peers": pl.Int64,
    "rank_mean": pl.Float64,
    "position": pl.Int64,
    "score": pl.Float64,
    "best_value": pl.Float64,
    "distance_to_best": pl.Float64,
    "nature": pl.String,
    "input_natures": pl.String,
    "verification": pl.String,
    "evidence_class": pl.String,
    "restriction_level": pl.String,
    "perimeter": pl.String,
    "basis": pl.String,
    "measurement_basis": pl.String,
    "period_end": pl.Date,
    "derivation": pl.String,
    "input_version_ids": pl.String,
    "derived_version_id": pl.String,
    "flags": pl.String,
    "exclusion_reason": pl.String,
    "exclusion_stage": pl.String,
    "detail": pl.String,
    "unit_weight": pl.Float64,
    "absence_category": pl.String,
    "publication_state": pl.String,
    "peer_median": pl.Float64,
    "distance_to_median": pl.Float64,
    "year_basis": pl.String,
    "period_label": pl.String,
    "positioned_rank_equivalent": pl.Int64,
    "descriptive_note": pl.String,
}


# motor 0.8: colunas novas de indicator_scores (só com method_v03 ligado; especificação §4.1)
IND_SCHEMA_V03 = {
    "unit_kind": pl.String,
    "publication_level": pl.String,
    "theme_evaluated": pl.Boolean,
    "unit_weight_v03": pl.Float64,
    "effective_weight": pl.Float64,
    "score_source": pl.String,
    "support_class": pl.String,
    "unit_score_v03": pl.Float64,
    "proxy_id": pl.String,
    "proxy_mode": pl.String,
    "proxy_value": pl.Float64,
    "proxy_unit": pl.String,
    "proxy_weight_factor": pl.Float64,
    "proxy_score": pl.Float64,
    "proxy_version_ids": pl.String,
    "rubric_level": pl.Int64,
    "rubric_rule_fired": pl.String,
    "rubric_version": pl.String,
    "low_discrimination": pl.Boolean,
    "method_label": pl.String,
    # C-1 / C-4 (aditivas): critérios excluídos por criterion_exclusions e observações que sustentam o nível
    "rubric_excluded_version_ids": pl.String,
    "rubric_exclusions": pl.String,
    "rubric_support_version_ids": pl.String,
}


def _outputs_status(t_pil, t_esg, t_ddq, t_cov, groups, group_inputs, cfg) -> pl.DataFrame:
    """C-4: "computed" só quando há pelo menos uma nota; senão diz por quê."""
    rows = []
    for gm in groups:
        gid = gm.group_id
        if gm.state != "ok":
            rows.append({"group_id": gid, "output": "todas", "state": gm.state, "n_scores": 0})
            continue
        gi = group_inputs.get(gid)
        for p, name in (("E", "Environmental"), ("S", "Social"), ("G", "Governance")):
            if gi is not None:
                n = sum(
                    1
                    for r in t_pil
                    if r["group_id"] == gid and r["pillar"] == f"{p}_partial" and r["state"] == "scored"
                )
                rows.append(
                    {
                        "group_id": gid,
                        "output": name,
                        "state": "not_computed (grupo com insumos parciais)",
                        "n_scores": 0,
                    }
                )
                if p == gi.partial_pillar:
                    rows.append(
                        {
                            "group_id": gid,
                            "output": gi.partial_label,
                            "state": "computed (PARCIAL)" if n else "no_score",
                            "n_scores": n,
                        }
                    )
                continue
            n = sum(1 for r in t_pil if r["group_id"] == gid and r["pillar"] == p and r["state"] == "scored")
            rows.append(
                {
                    "group_id": gid,
                    "output": name,
                    "n_scores": n,
                    "state": "computed" if n else "no_score (nenhuma entidade atingiu o limiar do pilar)",
                }
            )
        n = sum(1 for r in t_esg if r["group_id"] == gid and str(r["esg_state"]).startswith("consolidated"))
        rows.append(
            {
                "group_id": gid,
                "output": "ESG Performance",
                "n_scores": n,
                "state": "computed"
                if n
                else ("not_computed (grupo parcial)" if gi else "no_score (sem consolidação: pilar insuficiente)"),
            }
        )
        n = sum(1 for r in t_ddq if r["group_id"] == gid and r.get("ddq_score") is not None)
        v4 = cfg.publication_v04
        if v4 is not None and gi is not None and not v4.ddq_for_b3:
            ddq_state = "not_computed (sem DDQ no grupo B3; V-6)"
        elif v4 is not None and not v4.ddq_aggregate_comparison:
            ddq_state = "components_only (sem nota agregada nem ranking; V-6)"
        else:
            ddq_state = "computed (separado; nunca multiplica o desempenho)" if n else "no_score"
        rows.append({"group_id": gid, "output": "Disclosure & Data Quality", "n_scores": n, "state": ddq_state})
        rows.append({"group_id": gid, "output": "Risk & Controversy", "state": OVERALL_RISK_STATE, "n_scores": 0})
        n = sum(1 for r in t_cov if r["group_id"] == gid)
        rows.append(
            {"group_id": gid, "output": "Indicator Coverage", "state": "computed" if n else "no_data", "n_scores": n}
        )
        for o in cfg.not_assessed_outputs:
            rows.append({"group_id": gid, "output": o, "state": NOT_ASSESSED_STATE, "n_scores": 0})
    return _frame(rows, {"group_id": pl.String, "output": pl.String, "state": pl.String, "n_scores": pl.Int64})


def _frame(rows: list[dict], schema: dict | None) -> pl.DataFrame:
    if schema is not None:
        if not rows:
            return pl.DataFrame(schema=schema)
        return pl.DataFrame({c: [r.get(c) for r in rows] for c in schema}, schema=schema)
    if not rows:
        return pl.DataFrame({"empty": []}, schema={"empty": pl.String})
    cols = list(dict.fromkeys(c for r in rows for c in r))
    return pl.DataFrame({c: [r.get(c) for r in rows] for c in cols}, infer_schema_length=None, strict=False)


def _positions(scores: dict[str, float], ref: set[str] | None = None) -> dict[str, int]:
    """Posição = 1 + nº de entidades de REFERÊNCIA com nota maior (V-14: posicionadas não deslocam
    a posição do universo principal; a delas vai para `positioned_rank_equivalent`)."""
    pool = scores if ref is None else {e: s for e, s in scores.items() if e in ref}
    return {e: 1 + sum(1 for w in pool.values() if round(w, 9) > round(s, 9)) for e, s in scores.items()}


def _rank_cols(e: str, pos: dict[str, int], esg: dict[str, dict]) -> dict:
    if esg[e]["membership"] == "reference":
        return {"position": pos[e], "positioned_rank_equivalent": None}
    return {"position": None, "positioned_rank_equivalent": pos[e]}


def _rankings(
    gm: GroupMembers,
    year: int,
    esg: dict[str, dict],
    scenarios,
    alerts: dict[str, list[str]],
    partial: str | None = None,
) -> list[dict]:
    out = []
    ref = set(gm.reference)
    base = {e: r["esg_score"] for e, r in esg.items() if r["esg_score"] is not None}
    rng = {e: esg[e]["sensitivity_range"] or 0.0 for e in base}
    for name, _ in scenarios:
        col = "esg_score" if name == "base" else name
        scores = {e: r[col] for e, r in esg.items() if r.get(col) is not None}
        pos = _positions(scores, ref)
        for e in sorted(scores, key=lambda x: (pos[x], esg[x]["membership"] != "reference", x)):
            ties = (
                sorted(o for o in base if o != e and e in base and abs(base[o] - base[e]) <= max(rng[o], rng[e]))
                if name == "base"
                else []
            )
            out.append(
                {
                    "group_id": gm.group_id,
                    "fiscal_year": year,
                    "ranking": "esg_performance" if name == "base" else f"esg_performance:{name}",
                    "entity_id": e,
                    "membership": esg[e]["membership"],
                    "score": scores[e],
                    **_rank_cols(e, pos, esg),
                    "n_ranked": sum(1 for x in scores if x in ref),
                    "technical_tie_with": ",".join(ties) or None,
                    "esg_state": esg[e]["esg_state"],
                    "critical_alerts": ",".join(sorted(set(alerts.get(e, [])))) or None,
                }
            )
    for p in PILLARS:
        col = f"{p}_partial_score" if partial == p else f"{p}_score"
        scores = {e: r[col] for e, r in esg.items() if r.get(col) is not None}
        pos = _positions(scores, ref)
        for e in sorted(scores, key=lambda x: (pos[x], esg[x]["membership"] != "reference", x)):
            out.append(
                {
                    "group_id": gm.group_id,
                    "fiscal_year": year,
                    "ranking": f"pillar_{p}_partial" if partial == p else f"pillar_{p}",
                    "entity_id": e,
                    "membership": esg[e]["membership"],
                    "score": scores[e],
                    **_rank_cols(e, pos, esg),
                    "n_ranked": sum(1 for x in scores if x in ref),
                    "technical_tie_with": None,
                    "esg_state": esg[e]["esg_state"],
                    "critical_alerts": ",".join(sorted(set(alerts.get(e, [])))) or None,
                }
            )
    return out


def _coverage_rows(gm, year, e, member, mrows, roles, res) -> list[dict]:
    out = []
    for p in PILLARS:
        rows = [r for r in mrows if r["pillar"] == p]
        counts = {
            s: sum(1 for r in rows if r["status"] == s)
            for s in ("confirmed", "indirect", "potential", "not_available", "under_investigation")
        }
        ps = [i for i, r in roles.items() if r.pilot_use == "pillar_score" and i[0] == p]
        usable = sum(1 for i in ps if (i, e, year) in res and res[(i, e, year)].usable)
        out.append(
            {
                "group_id": gm.group_id,
                "fiscal_year": year,
                "entity_id": e,
                "membership": member,
                "pillar": p,
                "n_indicators_in_matrix": len(rows),
                **{f"n_{k}": v for k, v in counts.items()},
                "n_pillar_score_indicators": len(ps),
                "n_pillar_score_usable_harmonized": usable,
                "matrix_present": bool(rows),
            }
        )
    return out


def _exclusions(ind_df: pl.DataFrame, resolved: list[Resolved], groups: list[GroupMembers], roles) -> pl.DataFrame:
    rows = [
        {
            "group_id": r["group_id"],
            "fiscal_year": r["fiscal_year"],
            "indicator_id": r["indicator_id"],
            "entity_id": r["entity_id"],
            "membership": r["membership"],
            "pilot_use": "pillar_score",
            "stage": r["exclusion_stage"],
            "reason": r["exclusion_reason"],
            "raw_value": r["raw_value"],
            "unit": r["unit"],
            "input_version_ids": r["input_version_ids"],
        }
        for r in ind_df.filter(pl.col("status") == "excluded").iter_rows(named=True)
    ]
    # indicadores-problema no nível do indicador (unidades/bases divergentes)
    for r in ind_df.filter(
        pl.col("indicator_status").is_in([UNIT_MISMATCH, BASIS_MISMATCH])
        & pl.col("status").str.starts_with("value_shown")
    ).iter_rows(named=True):
        rows.append(
            {
                "group_id": r["group_id"],
                "fiscal_year": r["fiscal_year"],
                "indicator_id": r["indicator_id"],
                "entity_id": r["entity_id"],
                "membership": r["membership"],
                "pilot_use": "pillar_score",
                "stage": "engine_indicator_level",
                "reason": f"{r['indicator_status']}: {r['detail']}",
                "raw_value": r["raw_value"],
                "unit": r["unit"],
                "input_version_ids": r["input_version_ids"],
            }
        )
    for gm in groups:
        mem = set(gm.reference + gm.positioned)
        for r in resolved:
            use = "proxy" if r.proxy_of is not None else roles[r.indicator_id].pilot_use
            if r.status != "exclude" or r.entity_id not in mem or use == "pillar_score":
                continue
            rows.append(
                {
                    "group_id": gm.group_id,
                    "fiscal_year": r.fiscal_year,
                    "indicator_id": r.indicator_id,
                    "entity_id": r.entity_id,
                    "membership": "reference" if r.entity_id in gm.reference else "positioned",
                    "pilot_use": use,
                    "stage": r.exclusion_stage,
                    "reason": r.exclusion_reason,
                    "raw_value": r.raw_display,
                    "unit": r.unit,
                    "input_version_ids": ",".join(r.input_version_ids) or None,
                }
            )
    schema = {
        "group_id": pl.String,
        "fiscal_year": pl.Int64,
        "indicator_id": pl.String,
        "entity_id": pl.String,
        "membership": pl.String,
        "pilot_use": pl.String,
        "stage": pl.String,
        "reason": pl.String,
        "raw_value": pl.String,
        "unit": pl.String,
        "input_version_ids": pl.String,
    }
    rows.sort(key=lambda x: (x["group_id"], x["fiscal_year"], x["indicator_id"], x["entity_id"]))
    return _frame(rows, schema)
