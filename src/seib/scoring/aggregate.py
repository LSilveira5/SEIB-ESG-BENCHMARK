"""Agregação por pilar (H2) e ESG Performance (H3).

* Unidade de agregação: indicador `pillar_score`; um `overlap_group` conta uma vez (pelo
  preferido); membro não preferido não substitui o preferido ausente.
* Pesos: igual por tema (coluna "Subcategoria" do dicionário) dentro do pilar e, dentro do
  tema, igual por unidade.
* Renormalização só sobre as unidades com nota; cobertura ponderada = soma dos pesos
  originais disponíveis. Abaixo do limiar (cobertura e nº de unidades) -> "insuficiente",
  sem número.
* ESG Performance: média ponderada dos pilares; com pilar insuficiente, a política
  `no_consolidation` não consolida; `renormalize_flagged` renormaliza com marca.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from seib.registry.loader import Registry
from seib.scoring.config import IndicatorRole, PilotConfig

SCORED = "scored"
INSUFFICIENT = "insufficient"
NOT_APPLICABLE = "not_applicable"


@dataclass(frozen=True)
class Unit:
    unit_id: str  # overlap_group ou o próprio indicador
    indicator_id: str  # indicador que pontua a unidade
    pillar: str
    theme: str


def pillar_units(
    roles: dict[str, IndicatorRole], registry: Registry, pillars: tuple[str, ...], themes: dict[str, str] | None = None
) -> tuple[list[Unit], list[str]]:
    """Unidades pontuáveis por pilar; devolve também avisos de configuração. `themes`
    (matriz v0.3, cópia verbatim da Subcategoria) prevalece sobre o dicionário."""
    subcat = {i.id: i.subcategory for i in registry.indicators}
    if themes:
        subcat.update({k: v for k, v in themes.items() if k in subcat})
    units: dict[str, Unit] = {}
    warnings: list[str] = []
    for r in sorted(roles.values(), key=lambda x: x.id):
        if r.pilot_use != "pillar_score" or r.id[0] not in pillars:
            continue
        if r.id not in subcat:
            warnings.append(f"{r.id}: pillar_score sem entrada no dicionário; ignorado")
            continue
        if r.overlap_group and not r.preferred_in_group:
            warnings.append(f"{r.id}: pillar_score não preferido em {r.overlap_group}; não pontua (H2.1)")
            continue
        uid = r.overlap_group or r.id
        if uid in units:
            warnings.append(f"{r.id}: grupo {uid} já representado por {units[uid].indicator_id}; ignorado")
            continue
        units[uid] = Unit(uid, r.id, r.id[0], subcat[r.id])
    return sorted(units.values(), key=lambda u: (u.pillar, u.theme, u.indicator_id)), warnings


def unit_weights(units: list[Unit]) -> dict[str, float]:
    """Peso igual por tema e, dentro do tema, igual por unidade (soma 1 por pilar)."""
    w: dict[str, float] = {}
    for p in {u.pillar for u in units}:
        pu = [u for u in units if u.pillar == p]
        themes = sorted({u.theme for u in pu})
        for t in themes:
            tu = [u for u in pu if u.theme == t]
            for u in tu:
                w[u.indicator_id] = 1.0 / len(themes) / len(tu)
    return w


@dataclass
class PillarResult:
    pillar: str
    state: str
    score: float | None
    weighted_coverage: float
    n_units_total: int
    n_units_scored: int
    scored_units: list[str] = field(default_factory=list)
    missing_units: list[str] = field(default_factory=list)
    withdrawn_units: list[str] = field(default_factory=list)
    reason: str | None = None
    # diagnóstico de sensibilidade (não altera a nota): unidades com nota cuja ausência,
    # sozinha, deixaria o pilar insuficiente
    pivotal_units: list[str] = field(default_factory=list)


def aggregate_pillar(
    pillar: str, units: list[Unit], unit_scores: dict[str, float | None], withdrawn: set[str], cfg: PilotConfig
) -> PillarResult:
    """`unit_scores`: indicador -> nota (None = sem nota). `withdrawn`: indicadores retirados
    do exercício por empate total — não dão nota nem cobertura, mas o peso continua na base
    (C-1 da auditoria: o indicador que não discrimina não pode fechar o pilar)."""
    active = [u for u in units if u.pillar == pillar]
    withdrawn_here = sorted(u.indicator_id for u in units if u.pillar == pillar and u.indicator_id in withdrawn)
    if not active:
        return PillarResult(
            pillar,
            INSUFFICIENT,
            None,
            0.0,
            0,
            0,
            withdrawn_units=withdrawn_here,
            reason="nenhuma unidade pontuável no exercício",
        )
    w = unit_weights(active)
    scored = [u for u in active if unit_scores.get(u.indicator_id) is not None and u.indicator_id not in withdrawn]
    missing = sorted(u.indicator_id for u in active if u.indicator_id not in {x.indicator_id for x in scored})
    cov = sum(w[u.indicator_id] for u in scored)
    res = PillarResult(
        pillar,
        SCORED,
        None,
        round(cov, 10),
        len(active),
        len(scored),
        sorted(u.indicator_id for u in scored),
        missing,
        withdrawn_here,
    )
    pc = cfg.pillars
    if cov + 1e-12 < pc.min_weighted_coverage or len(scored) < pc.min_scored_units:
        res.state = INSUFFICIENT
        res.reason = (
            f"cobertura ponderada {cov:.0%} (mín. {pc.min_weighted_coverage:.0%}) e "
            f"{len(scored)} unidade(s) com nota (mín. {pc.min_scored_units})"
        )
        return res
    res.score = sum(w[u.indicator_id] * unit_scores[u.indicator_id] for u in scored) / cov
    res.pivotal_units = sorted(
        u.indicator_id
        for u in scored
        if cov - w[u.indicator_id] + 1e-12 < pc.min_weighted_coverage or len(scored) - 1 < pc.min_scored_units
    )
    return res


@dataclass
class EsgResult:
    state: str  # consolidated | consolidated_flagged | not_consolidated
    score: float | None
    weights_used: dict[str, float]
    reason: str | None = None
    flags: list[str] = field(default_factory=list)


def esg_performance(
    pillars: dict[str, PillarResult], weights: dict[str, float], policy: str, applicable: tuple[str, ...]
) -> EsgResult:
    """Consolida as notas de pilar na nota ESG com os pesos dados, renormalizando quando falta pilar."""
    w = {p: weights[p] for p in applicable}
    tot = sum(w.values())
    w = {p: v / tot for p, v in w.items()}
    flags = []
    if set(applicable) != {"E", "S", "G"}:
        flags.append(f"pilares aplicáveis ao grupo: {','.join(applicable)} (pesos renormalizados)")
    missing = [p for p in applicable if pillars[p].state != SCORED]
    if missing and policy == "no_consolidation":
        return EsgResult("not_consolidated", None, w, f"insuficiente — pilar {', '.join(missing)}", flags)
    avail = [p for p in applicable if pillars[p].state == SCORED]
    if not avail:
        return EsgResult("not_consolidated", None, w, "nenhum pilar com nota", flags)
    if missing:
        sub = sum(w[p] for p in avail)
        w = {p: w[p] / sub for p in avail}
        flags.append(f"renormalizado sem o(s) pilar(es) {', '.join(missing)} — significado da nota alterado")
        state = "consolidated_flagged"
    else:
        state = "consolidated"
    score = sum(w[p] * pillars[p].score for p in w)
    return EsgResult(state, score, w, None, flags)
