"""Núcleo do método de scoring v0.3 (motor 0.8.0). PRELIMINAR — método v0.3, não auditado.

Especificação: docs/phase-3/01_ESPECIFICACAO_MOTOR_V08.md (passos 1–7); método:
docs/methodology/SCORING_METHOD_V0.3.md. Funções puras sobre valores já resolvidos (sem I/O):
o motor (`engine.py`) monta as unidades a partir da tabela harmonizada e de Silver e chama
`evaluate`; os testes chamam as mesmas funções com dados sintéticos.

Regras invioláveis implementadas aqui: ausência nunca vira zero (só nos cenários C05/C06, com
classe `penalized`/`imputed`); proxy só para quem não tem o dado direto, sem alterar a nota de
ninguém; exploratórias fora de pilar, ESG, ranking e estatísticas.
"""

from __future__ import annotations

import math
import statistics
from dataclasses import dataclass, field

from seib.scoring.config import MethodV03, ProxySubstitution
from seib.scoring.normalization import SCORED, apply_transform, interpolate, score_relative

TOL = 1e-12
# nível de publicação do indicador (indicator_scores.publication_level)
PUB_FULL, PUB_IND, PUB_DATA, PUB_WD, PUB_DESC = "full", "indicative", "data_only", "withdrawn", "descriptive"
RANKED = (PUB_FULL, PUB_IND)
# nível do pilar / ESG (CSV em português, como a especificação; JSON em inglês)
FULL, INDICATIVE, NONE = "plena", "indicativa", "sem_nota"
LEVEL_EN = {FULL: "full", INDICATIVE: "indicative", NONE: "none"}
CONF_HIGH, CONF_MED, CONF_LOW = "alto", "médio", "baixo"
CONF_EN = {CONF_HIGH: "high", CONF_MED: "medium", CONF_LOW: "low"}
_CONF_ORDER = (CONF_HIGH, CONF_MED, CONF_LOW)
# classes de suporte, da mais fraca para a mais forte (M§7)
SUPPORT_ORDER = ("proxy", "estimated", "provisional", "limit", "rubric", "calculated", "direct")
SHARE_CLASSES = ("direct", "calculated", "rubric", "limit", "provisional", "estimated", "proxy", "penalized", "imputed")
METHOD_LABEL = "PRELIMINAR — método v0.3, não auditado"


def ge(x: float, thr: float) -> bool:
    return x + TOL >= thr


def le(x: float, thr: float) -> bool:
    return x <= thr + TOL


# ----------------------------------------------------------------------------- estruturas
@dataclass(frozen=True)
class UnitSpec:
    unit_id: str
    indicator_id: str
    pillar: str
    theme: str
    kind: str  # quant_rank | rubric_level | fixed_map
    polarity: str
    forced_descriptive: bool = False
    forced_indicative: bool = False
    substitutions: tuple[ProxySubstitution, ...] = ()

    @property
    def is_rubric(self) -> bool:
        return self.kind == "rubric_level"


@dataclass
class CellIn:
    """Uma célula (unidade × entidade) depois dos passos 1–2."""

    entity_id: str
    score: float | None = None  # nota direta (quant/mapa) ou de rubrica; None = sem nota
    value: float | None = None  # valor transformado (quant), para a interpolação de proxy
    absence_category: str | None = None
    flags: tuple[str, ...] = ()
    nature: str | None = None
    ai_unverified: bool = False
    rubric_level: int | None = None
    provisional: bool = False  # rubrica nível >= 2 sem segunda leitura
    row: dict | None = None  # linha de indicator_scores a anotar (motor)


@dataclass
class UnitIn:
    spec: UnitSpec
    n_peers: int
    base: str  # scored | insufficient | withdrawn | mismatch
    cells: dict[str, CellIn]
    transform: object = None
    unit: str | None = None  # unidade (normalizada) dos valores diretos do conjunto de referência
    low_discrimination: bool = False


@dataclass(frozen=True)
class ProxyValue:
    value: float
    unit: str | None = None
    nature: str | None = None
    flags: tuple[str, ...] = ()
    version_ids: tuple[str, ...] = ()


@dataclass
class CellOut:
    entity_id: str
    score: float | None = None  # nota usada no pilar
    source: str | None = None  # direct | rubric | proxy | penalized | imputed | None
    support_class: str | None = None
    f: float = 0.0
    indicative: bool = False
    proxy: dict | None = None
    effective_weight: float = 0.0


@dataclass
class UnitEval:
    unit: UnitIn
    pub: str
    w: float = 0.0
    ws: float = 0.0
    theme_evaluated: bool = False
    cells: dict[str, CellOut] = field(default_factory=dict)


@dataclass
class PillarEval:
    entity_id: str
    pillar: str
    level: str
    level_reason: str
    score: float | None
    c: float
    cstar: float
    n_units: int
    themes_all: list[str]
    themes_own: list[str]
    iota: float
    pi: float
    phi: float
    shares: dict[str, float]
    share_ai_unverified: float
    min_peers_used: int | None
    rubric_cap_applied: bool
    rubric_only: bool
    unit_weights: dict[str, float]
    confidence: str | None
    confidence_reason: str | None
    scored_units: list[str]
    missing_units: list[str]
    withdrawn_units: list[str]
    pivotal_units: list[str]
    low_discrimination_units: list[str]
    evaluated_themes: list[str]
    not_evaluated_themes: list[str]


@dataclass
class EsgEval:
    entity_id: str
    state: str
    score: float | None
    level: str
    confidence: str | None
    pillars_used: list[str]
    renormalized: bool
    weights_used: dict[str, float]
    reason: str | None
    flags: list[str]


@dataclass
class YearEval:
    units: list[UnitEval]
    pillars: dict[tuple[str, str], PillarEval]  # (entidade, pilar)
    esg: dict[str, EsgEval]
    tie_range: dict[str, float]
    pillar_meta: dict[str, dict]


# ----------------------------------------------------------------------------- passo 1–2: estado
def classify(u: UnitIn, p: MethodV03) -> str:
    """Classifica a publicação de um indicador (pleno, indicativo, descritivo, retirado) pelo número de pares com dado."""
    ip = p.indicator_publication
    if u.spec.forced_descriptive:
        return PUB_DESC
    if u.base == "withdrawn":
        return PUB_WD
    if u.base == "mismatch":
        return PUB_DATA
    n = u.n_peers
    if n >= ip.full_min_peers and u.base == "scored":
        return PUB_IND if u.spec.forced_indicative else PUB_FULL
    if ip.indicative_min_peers is not None and n >= ip.indicative_min_peers and u.base == "scored":
        return PUB_IND
    if ip.indicative_min_peers is None and n == ip.full_min_peers - 1:
        return PUB_DESC  # C02: 3 pares voltam a descritivo (regra do Ciclo 2)
    return PUB_DATA


def rubric_unit(
    spec: UnitSpec,
    levels: dict[str, int | None],
    ref: list[str],
    p: MethodV03,
    fixed_map: dict[int, float],
    *,
    rank_mode: bool = False,
    extra: dict[str, dict] | None = None,
) -> UnitIn:
    """Unidade de rubrica: nota = mapa fixo do nível (C18: percentil de posto médio dos níveis)."""
    have = {e: lv for e, lv in levels.items() if e in ref and lv is not None}
    n = len(have)
    cells = {e: CellIn(e, rubric_level=levels.get(e), **(extra or {}).get(e, {})) for e in levels}
    min_peers = p.indicator_publication.indicative_min_peers or p.indicator_publication.full_min_peers
    base = "scored"
    if n < min_peers:
        base = "insufficient"
    elif len(set(have.values())) == 1:
        base = "withdrawn"
    low = n >= 2 and max(list(have.values()).count(v) for v in set(have.values())) == n - 1
    if base == "scored":
        if rank_mode:
            norm = score_relative(
                {e: float(v) for e, v in have.items()},
                {},
                "higher_is_better",
                min_peers=min_peers,
                drop_if_all_tied=True,
            )
            sc = norm.scores
        else:
            sc = {e: float(fixed_map[v]) for e, v in have.items()}
        for e, s in sc.items():
            cells[e].score = s
    return UnitIn(spec, n, base, cells, low_discrimination=low)


# ----------------------------------------------------------------------------- passo 3: proxy
def _is_estimated(v: ProxyValue) -> bool:
    return v.nature == "estimated" or any(str(f).startswith("ESTIMATIVA") for f in v.flags)


def _norm_unit(u: str | None) -> str:
    return (u or "<sem unidade>").strip().lower()


def substitute_proxies(
    ue: UnitEval, ref: list[str], p: MethodV03, proxy_values: dict[str, dict[str, ProxyValue]]
) -> None:
    """Substitui o original SÓ para quem não tem valor direto; notas dos demais intocadas (R1–R3)."""
    u = ue.unit
    if ue.pub not in RANKED or not u.spec.substitutions or not p.proxies.enabled:
        return
    sign = 1.0 if u.spec.polarity == "higher_is_better" else -1.0
    direct = {e: c for e, c in u.cells.items() if e in ref and c.score is not None}
    ref_or = {e: sign * c.value for e, c in direct.items() if c.value is not None}
    ref_sc = {e: c.score for e, c in direct.items() if c.value is not None}
    for e in ref:
        if e in direct:
            continue  # R1: com valor direto, o proxy é ignorado
        for s in u.spec.substitutions:
            pv = proxy_values.get(s.proxy_id, {})
            v = pv.get(e)
            if v is None or (_is_estimated(v) and s.nature != "estimated"):
                continue
            indicative = ue.pub == PUB_IND
            if s.mode == "positioned":
                if u.spec.kind != "quant_rank" or not ref_or or _norm_unit(v.unit) != _norm_unit(u.unit):
                    continue
                score = interpolate(sign * apply_transform(v.value, u.transform), ref_or, ref_sc)
                n_p = None
            else:
                pool = {x: pv[x] for x in ref if x in pv and not (_is_estimated(pv[x]) and s.nature != "estimated")}
                if len({_norm_unit(x.unit) for x in pool.values()}) > 1 or e not in pool:
                    continue
                if len(pool) < (s.min_proxy_peers or p.indicator_publication.full_min_peers):
                    continue
                norm = score_relative(
                    {x: y.value for x, y in pool.items()},
                    {},
                    s.polarity,
                    min_peers=s.min_proxy_peers or 2,
                    drop_if_all_tied=True,
                )
                if norm.status != SCORED:
                    continue
                score = norm.scores[e]
                n_p = len(pool)
                indicative = indicative or n_p < p.indicator_publication.full_min_peers
            ue.cells[e] = CellOut(
                e,
                score=score,
                source="proxy",
                support_class="proxy",
                f=p.proxies.weight_factor,
                indicative=indicative,
                proxy={
                    "proxy_id": s.proxy_id,
                    "proxy_mode": s.mode,
                    "proxy_value": v.value,
                    "proxy_unit": v.unit,
                    "proxy_weight_factor": p.proxies.weight_factor,
                    "proxy_nature": "estimated" if _is_estimated(v) else (v.nature or s.nature),
                    "proxy_peers": n_p,
                    "proxy_version_ids": ",".join(v.version_ids) or None,
                    "flag": f"PROXY {s.proxy_id} — desconto ×{p.proxies.weight_factor:g}",
                },
            )
            break


# ----------------------------------------------------------------------------- classes de suporte
def support_class(c: CellIn, p: MethodV03, kind: str) -> str:
    """Classe mais fraca aplicável (M§7). Prefixos exatos, sensíveis a maiúsculas."""
    fp = p.confidence.flag_prefixes
    found = set()
    flags = [str(f).strip() for f in c.flags]

    def has(key: str) -> bool:
        return any(f.startswith(px) for f in flags for px in fp.get(key, []))

    if c.nature == "estimated" or has("estimated"):
        found.add("estimated")
    if has("provisional") or c.provisional:
        found.add("provisional")
    if has("limit"):
        # motor 0.10.0: limite cuja flag declara posição robusta (testada nos extremos) não é classe fraca
        mk = p.confidence.robust_limit_markers
        lim = [f for f in flags if any(f.startswith(px) for px in fp.get("limit", []))]
        if not mk or any(not any(m in f for m in mk) for f in lim):
            found.add("limit")
    if kind == "rubric_level":
        found.add("rubric")
    if c.nature == "calculated":
        found.add("calculated")
    for k in SUPPORT_ORDER:
        if k in found:
            return k
    return "direct"


# ----------------------------------------------------------------------------- passo 4: pesos
def group_weights(evals: list[UnitEval], structure: dict[str, list[str]], p: MethodV03) -> dict[str, dict]:
    """Pesos de grupo (com teto de rubricas) e estruturais, por pilar. Devolve metadados do pilar."""
    meta = {}
    for pil in sorted({ue.unit.spec.pillar for ue in evals}):
        pu = [ue for ue in evals if ue.unit.spec.pillar == pil]
        R = [ue for ue in pu if ue.pub in RANKED]
        t_star = sorted({ue.unit.spec.theme for ue in R})
        all_themes = sorted({ue.unit.spec.theme for ue in pu})
        themes_base = t_star if p.weighting.theme_redistribution else all_themes
        for ue in pu:
            ue.theme_evaluated = ue.unit.spec.theme in t_star
            ue.w = 0.0
        for ue in R:
            t = ue.unit.spec.theme
            in_t = [x for x in (R if p.weighting.unranked_units_leave_base else pu) if x.unit.spec.theme == t]
            ue.w = 1.0 / len(themes_base) / len(in_t)
        rho = sum(ue.w for ue in R if ue.unit.spec.is_rubric)
        has_non_rubric = any(not ue.unit.spec.is_rubric for ue in R)
        cap = p.weighting.rubric_weight_cap
        cap_applied = False
        rubric_only = bool(R) and not has_non_rubric
        if cap is not None and rho > cap + TOL and has_non_rubric:
            tot = sum(ue.w for ue in R)
            for ue in R:
                ue.w = ue.w * (cap / rho) if ue.unit.spec.is_rubric else ue.w * (tot - cap) / (tot - rho)
            cap_applied = True
        struct = structure.get(pil) or all_themes
        for ue in pu:
            t = ue.unit.spec.theme
            n_t = sum(1 for x in pu if x.unit.spec.theme == t)
            ue.ws = (1.0 / len(struct) / n_t) if t in struct else 0.0
        # motor 0.8.1 (Y-11f): parcela das rubricas DEPOIS do teto (rho é a parcela antes do teto)
        rho_capped = sum(ue.w for ue in R if ue.unit.spec.is_rubric)
        meta[pil] = {
            "t_star": t_star,
            "not_evaluated": [t for t in struct if t not in t_star],
            "rho": rho,
            "rho_capped": rho_capped,
            "cap_applied": cap_applied,
            "rubric_only": rubric_only,
            "R": [ue.unit.spec.indicator_id for ue in R],
        }
    return meta


# ----------------------------------------------------------------------------- passos 3–6
def evaluate(
    units: list[UnitIn],
    ref: list[str],
    p: MethodV03,
    structure: dict[str, list[str]],
    proxy_values: dict[str, dict[str, ProxyValue]] | None = None,
    *,
    fill_mode: str | None = None,
    esg_weights: dict[str, float] | None = None,
) -> YearEval:
    """Passos 3–6 para um grupo-ano. `fill_mode`: None (oficial) | 'penalize' (C05) | 'impute' (C06)."""
    evals = []
    for u in units:
        ue = UnitEval(u, classify(u, p))
        for e, c in u.cells.items():
            co = CellOut(e)
            if c.score is not None and ue.pub in RANKED:
                co.score = c.score
                co.source = "rubric" if u.spec.is_rubric else "direct"
                co.support_class = support_class(c, p, u.spec.kind)
                co.f = 1.0
                co.indicative = ue.pub == PUB_IND
            ue.cells[e] = co
        substitute_proxies(ue, ref, p, proxy_values or {})
        evals.append(ue)
    if fill_mode:
        _fill(evals, ref, fill_mode)
    meta = group_weights(evals, structure, p)
    for ue in evals:
        for co in ue.cells.values():
            co.effective_weight = ue.w * co.f
    pillars = {}
    for pil, m in meta.items():
        pu = [ue for ue in evals if ue.unit.spec.pillar == pil]
        for e in ref:
            pillars[(e, pil)] = _pillar(e, pil, pu, m, p)
    esg = {
        e: consolidate(
            {x: pillars[(e, x)] for x in ("E", "S", "G") if (e, x) in pillars}, esg_weights or dict(p.esg.weights), p, e
        )
        for e in ref
    }
    tie = {}
    for e in ref:
        vals = [esg[e].score] if esg[e].score is not None else []
        for w in TIE_WEIGHTS:
            r = consolidate({x: pillars[(e, x)] for x in ("E", "S", "G") if (e, x) in pillars}, w, p, e)
            if r.score is not None:
                vals.append(r.score)
        tie[e] = (max(vals) - min(vals)) if esg[e].score is not None and vals else 0.0
    return YearEval(evals, pillars, esg, tie, meta)


TIE_WEIGHTS = (
    {"E": 1 / 3, "S": 1 / 3, "G": 1 / 3},
    {"E": 0.40, "S": 0.30, "G": 0.30},
    {"E": 0.20, "S": 0.40, "G": 0.40},
)  # C07–C09


def _fill(evals: list[UnitEval], ref: list[str], mode: str) -> None:
    """C05 (penalização de `not_disclosed`) e C06 (imputação pela mediana), só em unidades
    ranqueadas, só para o conjunto de referência, depois do proxy e antes dos pesos."""
    for ue in evals:
        if ue.pub not in RANKED:
            continue
        base = [co.score for e, co in ue.cells.items() if e in ref and co.source in ("direct", "rubric")]
        if not base:
            continue
        for e in ref:
            co = ue.cells.get(e) or CellOut(e)
            if co.source is not None:
                continue
            cin = ue.unit.cells.get(e)
            cat = cin.absence_category if cin else None
            if mode == "penalize" and cat == "not_disclosed":
                ue.cells[e] = CellOut(
                    e,
                    score=min(base),
                    source="penalized",
                    support_class="penalized",
                    f=1.0,
                    indicative=ue.pub == PUB_IND,
                )
            elif mode == "impute" and cat != "not_applicable":
                ue.cells[e] = CellOut(
                    e,
                    score=statistics.median(base),
                    source="imputed",
                    support_class="imputed",
                    f=1.0,
                    indicative=ue.pub == PUB_IND,
                )


def _pillar(e: str, pil: str, pu: list[UnitEval], m: dict, p: MethodV03) -> PillarEval:
    pl_ = p.pillar_levels
    R = [ue for ue in pu if ue.pub in RANKED]
    used = [(ue, ue.cells[e]) for ue in R if e in ue.cells and ue.cells[e].f > 0 and ue.cells[e].score is not None]
    c = sum(ue.w * co.f for ue, co in used)
    cstar = sum(ue.ws * co.f for ue, co in used)
    score = sum(ue.w * co.f * co.score for ue, co in used) / c if c > TOL else None
    n_units = len(used)
    themes_all = sorted({ue.unit.spec.theme for ue, _ in used})
    themes_own = sorted({ue.unit.spec.theme for ue, co in used if co.f >= 1.0 and co.source in ("direct", "rubric")})
    om = {ue.unit.spec.indicator_id: ue.w * co.f for ue, co in used}
    iota = sum(ue.w * co.f for ue, co in used if co.indicative) / c if c > TOL else 0.0
    pi = sum(ue.w * co.f for ue, co in used if co.source == "proxy") / c if c > TOL else 0.0
    weak = set(p.confidence.weak_classes)
    phi = sum(ue.w * co.f for ue, co in used if co.support_class in weak) / c if c > TOL else 0.0
    shares = {
        k: (sum(ue.w * co.f for ue, co in used if co.support_class == k) / c if c > TOL else 0.0) for k in SHARE_CLASSES
    }
    ai = (
        sum(
            ue.w * co.f
            for ue, co in used
            if ue.unit.cells.get(e) is not None and ue.unit.cells[e].ai_unverified and co.source == "direct"
        )
        / c
        if c > TOL
        else 0.0
    )
    peers = [ue.unit.n_peers for ue, _ in used]
    non_rubric = any(not ue.unit.spec.is_rubric for ue, _ in used)
    t_star = m["t_star"]
    if not t_star:
        level, reason = NONE, "nenhum tema avaliado no grupo-ano"
    elif n_units < pl_.min_scored_units:
        level, reason = NONE, f"{n_units} unidade(s) com nota (mín. {pl_.min_scored_units})"
    elif not ge(c, pl_.indicative_min_coverage):
        level, reason = NONE, f"cobertura avaliada {c:.4f} < {pl_.indicative_min_coverage:g}"
    else:
        fails = []
        if not ge(c, pl_.full_min_coverage):
            fails.append(f"cobertura avaliada {c:.4f} < {pl_.full_min_coverage:g}")
        if len(t_star) < pl_.full_min_evaluated_themes_group:
            fails.append(f"{len(t_star)} tema(s) avaliado(s) no grupo < {pl_.full_min_evaluated_themes_group}")
        if len(themes_own) < pl_.full_min_company_themes:
            fails.append(f"{len(themes_own)} tema(s) próprio(s) < {pl_.full_min_company_themes}")
        if not (iota + pi < pl_.full_max_indicative_plus_proxy_share - TOL):
            fails.append(f"parcela indicativa+proxy {iota + pi:.4f} >= {pl_.full_max_indicative_plus_proxy_share:g}")
        if pl_.full_requires_non_rubric_unit and not non_rubric:
            fails.append("nenhuma unidade não-rubrica com nota")
        if m["rubric_only"]:
            fails.append("pilar só de gestão (todas as unidades ranqueadas são rubricas)")
        if pl_.full_min_structural_coverage is not None and not ge(cstar, pl_.full_min_structural_coverage):
            fails.append(f"cobertura estrutural {cstar:.4f} < {pl_.full_min_structural_coverage:g}")
        if not fails:
            level, reason = FULL, "todas as condições da nota plena atendidas"
        elif pl_.publish_indicative:
            level, reason = INDICATIVE, "; ".join(fails)
        else:
            level, reason = NONE, "nota indicativa não publicada (" + "; ".join(fails) + ")"
    conf, creason = (
        (None, None) if level == NONE else confidence(level, c, cstar, n_units, len(themes_own), phi, iota, pi, p)
    )
    pivotal = (
        sorted(
            ue.unit.spec.indicator_id
            for ue, co in used
            if not ge(c - ue.w * co.f, pl_.indicative_min_coverage) or n_units - 1 < pl_.min_scored_units
        )
        if level != NONE
        else []
    )
    return PillarEval(
        e,
        pil,
        level,
        reason,
        score if level != NONE else None,
        c,
        cstar,
        n_units,
        themes_all,
        themes_own,
        iota,
        pi,
        phi,
        shares,
        ai,
        min(peers) if peers else None,
        m["cap_applied"],
        m["rubric_only"],
        {ue.unit.spec.indicator_id: ue.w for ue in R},
        conf,
        creason,
        sorted(ue.unit.spec.indicator_id for ue, _ in used),
        sorted(ue.unit.spec.indicator_id for ue in R if ue.unit.spec.indicator_id not in om),
        sorted(ue.unit.spec.indicator_id for ue in pu if ue.pub == PUB_WD),
        pivotal,
        sorted(ue.unit.spec.indicator_id for ue, _ in used if ue.unit.low_discrimination),
        list(t_star),
        list(m["not_evaluated"]),
    )


def confidence(
    level: str, c: float, cstar: float, n_units: int, n_own: int, phi: float, iota: float, pi: float, p: MethodV03
) -> tuple[str, str]:
    """Atribui o grau de confiança (alto, médio, baixo) de uma nota de pilar e devolve o motivo."""
    h, md = p.confidence.high, p.confidence.medium
    miss = []
    if h.require_full_level and level != FULL:
        miss.append("nível não é plena")
    if not ge(c, h.min_coverage):
        miss.append(f"c {c:.4f} < {h.min_coverage:g}")
    if not ge(cstar, h.min_structural_coverage):
        miss.append(f"c* {cstar:.4f} < {h.min_structural_coverage:g}")
    if n_units < h.min_units:
        miss.append(f"{n_units} unidade(s) < {h.min_units}")
    if n_own < h.min_company_themes:
        miss.append(f"{n_own} tema(s) próprio(s) < {h.min_company_themes}")
    if not le(phi, h.max_weak_share):
        miss.append(f"parcela fraca {phi:.4f} > {h.max_weak_share:g}")
    if not le(iota, h.max_indicative_share):
        miss.append(f"parcela indicativa {iota:.4f} > {h.max_indicative_share:g}")
    if not miss:
        return CONF_HIGH, "todas as condições do grau alto"
    mm = []
    if not ge(c, md.min_coverage):
        mm.append(f"c {c:.4f} < {md.min_coverage:g}")
    if n_units < md.min_units:
        mm.append(f"{n_units} unidade(s) < {md.min_units}")
    if not le(phi, md.max_weak_share):
        mm.append(f"parcela fraca {phi:.4f} > {md.max_weak_share:g}")
    if not le(iota + pi, md.max_indicative_plus_proxy_share):
        mm.append(f"parcela indicativa+proxy {iota + pi:.4f} > {md.max_indicative_plus_proxy_share:g}")
    if not mm:
        return CONF_MED, "não é alto: " + "; ".join(miss)
    return CONF_LOW, "não é médio: " + "; ".join(mm)


def _step_down(conf: str) -> str:
    return _CONF_ORDER[min(_CONF_ORDER.index(conf) + 1, len(_CONF_ORDER) - 1)]


def consolidate(pillars: dict[str, PillarEval], weights: dict[str, float], p: MethodV03, entity: str) -> EsgEval:
    """Passo 6: ESG com >= min_pillars e os obrigatórios; pesos renormalizados e marca."""
    used = [x for x in ("E", "S", "G") if x in pillars and pillars[x].level in (FULL, INDICATIVE)]
    missing = [x for x in ("E", "S", "G") if x not in used]
    req = [x for x in p.esg.required_pillars if x not in used]
    if len(used) < p.esg.min_pillars or req:
        why = []
        if len(used) < p.esg.min_pillars:
            why.append(f"{len(used)} pilar(es) com nota (mín. {p.esg.min_pillars})")
        if req:
            why.append(f"pilar obrigatório sem nota: {', '.join(req)}")
        return EsgEval(entity, "not_consolidated", None, NONE, None, used, False, {}, "; ".join(why), [])
    tot = sum(weights[x] for x in used)
    w = {x: weights[x] / tot for x in used}
    score = sum(w[x] * pillars[x].score for x in used)
    all_full = all(pillars[x].level == FULL for x in used)
    full = all_full and (len(used) == 3 or not p.esg.full_requires_all_pillars_full)
    level = FULL if full else INDICATIVE
    conf = max((pillars[x].confidence for x in used), key=_CONF_ORDER.index)
    renorm = len(used) < 3
    flags = []
    if renorm:
        conf = _step_down(conf)
        flags.append(f"renormalizado sem o(s) pilar(es) {', '.join(missing)} — significado da nota alterado")
    if level == INDICATIVE and conf == CONF_HIGH:
        conf = CONF_MED
    state = "consolidated_flagged" if renorm else "consolidated"
    return EsgEval(entity, state, score, level, conf, used, renorm, w, None, flags)


# ----------------------------------------------------------------------------- rankings e estatísticas
def positions(scores: dict[str, float]) -> dict[str, int]:
    """Converte notas em posições (1 = maior nota); empates recebem a mesma posição."""
    return {e: 1 + sum(1 for w in scores.values() if round(w, 9) > round(s, 9)) for e, s in scores.items()}


ALL_PILLARS = ("E", "S", "G")


def in_main_ranking(esg: EsgEval, scope: str) -> bool:
    """Motor 0.8.1 (Y-2): a nota ESG entra no ranking principal? `any`: toda nota; `all_pillars`: só E, S e G."""
    if esg.score is None:
        return False
    return scope == "any" or set(esg.pillars_used) == set(ALL_PILLARS)


def group_stats(
    scores: dict[str, float], levels: dict[str, str], focal: str | None, extra_bases: dict[str, set[str]] | None = None
) -> list[dict]:
    """Estatísticas por base (all, full_only e, se pedidas, bases extras = subconjunto nomeado), só com notas
    do conjunto de referência."""
    out = []
    extra_bases = extra_bases or {}
    for base in ("all", "full_only", *extra_bases):
        sc = {
            e: s
            for e, s in scores.items()
            if (
                base == "all"
                or (base == "full_only" and levels.get(e) == FULL)
                or (base in extra_bases and e in extra_bases[base])
            )
        }
        pos = positions(sc)
        row = {
            "base": base,
            "n": len(sc),
            "n_full": sum(1 for e in sc if levels.get(e) == FULL),
            "n_indicative": sum(1 for e in sc if levels.get(e) == INDICATIVE),
            "mean": None,
            "median": None,
            "best": None,
            "best_entity": None,
            "worst": None,
            "worst_entity": None,
            "focal_entity": focal,
            "focal_score": None,
            "focal_level": levels.get(focal) if focal else None,
            "focal_position": None,
            "focal_minus_mean": None,
            "focal_minus_median": None,
        }
        if sc:
            vals = list(sc.values())
            row["mean"] = statistics.fmean(vals)
            row["median"] = statistics.median(vals)
            row["best"], row["worst"] = max(vals), min(vals)
            row["best_entity"] = ",".join(sorted(e for e, s in sc.items() if round(s, 9) == round(row["best"], 9)))
            row["worst_entity"] = ",".join(sorted(e for e, s in sc.items() if round(s, 9) == round(row["worst"], 9)))
            if focal in sc:
                row["focal_score"] = sc[focal]
                row["focal_position"] = pos[focal]
                row["focal_minus_mean"] = sc[focal] - row["mean"]
                row["focal_minus_median"] = sc[focal] - row["median"]
        out.append(row)
    return out


def theme_profile(ye: YearEval, ref: list[str]) -> list[dict]:
    """Nota da empresa por tema (média ponderada por ω) contra a mediana dos pares no tema."""
    by: dict[tuple, dict[str, tuple[float, int]]] = {}
    for ue in ye.units:
        if ue.pub not in RANKED:
            continue
        key = (ue.unit.spec.pillar, ue.unit.spec.theme)
        for e in ref:
            co = ue.cells.get(e)
            if co is None or co.score is None or co.f <= 0:
                continue
            num, den, n = by.setdefault(key, {}).get(e, (0.0, 0.0, 0))
            by[key][e] = (num + ue.w * co.f * co.score, den + ue.w * co.f, n + 1)
    out = []
    for (pil, theme), ents in sorted(by.items()):
        ts = {e: num / den for e, (num, den, _) in ents.items() if den > TOL}
        for e in sorted(ts):
            peers = [v for x, v in ts.items() if x != e]
            med = statistics.median(peers) if peers else None
            pe = ye.pillars.get((e, pil))
            out.append(
                {
                    "entity_id": e,
                    "pillar": pil,
                    "theme": theme,
                    "theme_score": ts[e],
                    "peer_median_theme": med,
                    "difference": None if med is None else ts[e] - med,
                    "n_units": ents[e][2],
                    "pillar_level": pe.level if pe else None,
                }
            )
    return out


# ----------------------------------------------------------------------------- estabilidade (passo 7)
def kendall_tau_b(x: dict[str, float], y: dict[str, float]) -> float | None:
    """tau-b de Kendall entre duas ordenações (mesmas chaves), com correção de empates. Sem dependência."""
    keys = sorted(set(x) & set(y))
    n = len(keys)
    if n < 2:
        return None
    nc = nd = tx = ty = 0
    for i in range(n):
        for j in range(i + 1, n):
            dx = x[keys[i]] - x[keys[j]]
            dy = y[keys[i]] - y[keys[j]]
            if dx == 0 and dy == 0:
                continue
            if dx == 0:
                tx += 1
            elif dy == 0:
                ty += 1
            elif (dx > 0) == (dy > 0):
                nc += 1
            else:
                nd += 1
    den = math.sqrt((nc + nd + tx) * (nc + nd + ty))
    return None if den == 0 else (nc - nd) / den


def stability(
    official: dict[str, int],
    scen_pos: dict[str, dict[str, int]],
    scen_scores: dict[str, dict[str, float]],
    p: MethodV03,
    entities: list[str],
) -> tuple[list[dict], dict]:
    """Por empresa e por grupo (M§9). `scen_pos`: cenário -> entidade -> posição ESG (só ranqueadas)."""
    sp = p.sensitivity
    n_total = len(scen_pos)
    rows = []
    for e in entities:
        ps = [pos[e] for pos in scen_pos.values() if e in pos]
        dist = []
        for sid, sc in scen_scores.items():
            if e in sc and len(sc) >= 1:
                dist.append(sc[e] - statistics.median(sc.values()))
        row = {
            "entity_id": e,
            "official_position": official.get(e),
            "min_position": min(ps) if ps else None,
            "max_position": max(ps) if ps else None,
            "range": (max(ps) - min(ps)) if ps else None,
            "n_scenarios_ranked": len(ps),
            "n_scenarios_total": n_total,
            "modal_position": min(set(ps), key=lambda v: (-ps.count(v), v)) if ps else None,
            "n_same_as_official": sum(1 for v in ps if official.get(e) is not None and v == official[e]),
            "distance_to_median_min": min(dist) if dist else None,
            "distance_to_median_max": max(dist) if dist else None,
        }
        share = len(ps) / n_total if n_total else 0.0
        if not ps:
            cls = "sem_posicao"
        elif share + TOL < sp.stability_min_ranked_share or row["range"] > sp.stability_moderate_max_range:
            cls = "instavel"
        elif row["range"] > sp.stability_stable_max_range:
            cls = "moderada"
        else:
            cls = "estavel"
        row["stability_class"] = cls
        rows.append(row)
    top3 = [e for e, _ in sorted(official.items(), key=lambda kv: (kv[1], kv[0]))][:3]
    same_order = same_set = eligible = 0
    taus = []
    for sid, pos in scen_pos.items():
        if len(pos) >= 3:
            eligible += 1
            t3 = [e for e, _ in sorted(pos.items(), key=lambda kv: (kv[1], kv[0]))][:3]
            same_order += int(t3 == top3 and len(top3) == 3)
            same_set += int(set(t3) == set(top3) and len(top3) == 3)
        tau = kendall_tau_b({e: -v for e, v in official.items()}, {e: -v for e, v in pos.items()})
        if tau is not None:
            taus.append(tau)
    grp = {
        "top3_same_order": same_order,
        "top3_same_set": same_set,
        "kendall_tau_median": statistics.median(taus) if taus else None,
        "n_scenarios_eligible": eligible,
        "n_scenarios_total": n_total,
    }
    return rows, grp
