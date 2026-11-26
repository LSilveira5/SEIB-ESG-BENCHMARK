"""Disclosure & Data Quality (H4). Mede o que foi divulgado e com que confiabilidade.

NUNCA entra no desempenho nem o multiplica: é uma saída separada.

Componentes (pesos na configuração):
    R rastreabilidade  % de observações (reported/ai_extracted) com evidência localizada,
                       × fator de verificação (confirmada = 1; não verificada = 0,5)
    C cobertura        % dos indicadores prioritários com status `confirmed` na matriz
    A asseguração      mapa de G22 × fração assegurada (G23) quando divulgada
    T tempestividade   dias entre o fim do exercício e a publicação do relatório ESG (G21)
    K consistência     não avaliado na v0.1
Componente não avaliado tem o peso redistribuído entre os avaliados, com marca.

v0.3 (R-8, `disclosure_data_quality_v03`): a rastreabilidade não usa o fator de verificação
do próprio SEIB (o esforço de verificação do projeto não é qualidade de divulgação da
empresa); a nota agregada usa só os componentes disponíveis para TODAS as entidades do
conjunto de referência do grupo no exercício; com menos de dois componentes comuns o DDQ é
"não comparável" (componentes exibidos por entidade, sem nota agregada nem ranking). A
tempestividade usa a data de publicação de G21 ou, na falta dela, a de uma observação de
asseguração (G22/G23) que a traga, com marca.
"""

from __future__ import annotations

from datetime import date

from seib.scoring.config import PilotConfig
from seib.scoring.inputs import Resolved
from seib.scoring.normalization import is_percent_unit

FALSY = {"false", "no", "não", "nao", "0", "none", "sem relatório", "sem relatorio", "not_published"}
TRUTHY = {"true", "yes", "sim", "1", "published", "publicado"}
PANEL_INDICATORS = ("E09", "E18", "E25", "G23")


def traceability(rows: list[dict], cfg: PilotConfig) -> tuple[float | None, int]:
    f = cfg.disclosure_data_quality.traceability_verification_factor
    v3 = cfg.disclosure_data_quality_v03
    if v3 is not None and not v3.traceability_uses_seib_verification:
        f = {"confirmed": 1.0, "unverified": 1.0}
    obs = [r for r in rows if r["nature"] in ("reported", "ai_extracted")]
    if not obs:
        return None, 0
    total = sum(
        (f["confirmed"] if r["verification_status"] == "confirmed" else f["unverified"])
        if r["has_located_evidence"]
        else 0.0
        for r in obs
    )
    return 100.0 * total / len(obs), len(obs)


def coverage(matrix_rows: list[dict], cfg: PilotConfig) -> tuple[float, dict[str, str]]:
    prio = [i for p in ("E", "S", "G") for i in cfg.disclosure_data_quality.coverage_priority_indicators.get(p, [])]
    status = {r["indicator_id"]: r["status"] for r in matrix_rows}
    confirmed = [i for i in prio if status.get(i) == "confirmed"]
    by_pillar = {}
    for p in ("E", "S", "G"):
        lst = cfg.disclosure_data_quality.coverage_priority_indicators.get(p, [])
        n = sum(1 for i in lst if status.get(i) == "confirmed")
        by_pillar[p] = f"{n}/{len(lst)}"
    return (100.0 * len(confirmed) / len(prio) if prio else 0.0), by_pillar


def assurance(g22: Resolved | None, g23: Resolved | None, cfg: PilotConfig) -> tuple[float | None, list[str]]:
    flags: list[str] = []
    mapping = cfg.normalization.fixed_maps.get("G22")
    if g22 is None or not g22.usable or g22.category is None:
        return None, ["A não avaliado: G22 sem valor utilizável"]
    if not mapping or g22.category not in mapping:
        return None, [f"A não avaliado: categoria G22 '{g22.category}' sem mapa"]
    a = float(mapping[g22.category])
    if g23 is not None and g23.usable and g23.value is not None:
        unit = (g23.unit or "").strip().lower()
        if is_percent_unit(unit):
            frac = g23.value / 100.0
        elif unit in ("ratio", "fraction") and 0 <= g23.value <= 1:
            frac = g23.value
        else:
            frac = None
            flags.append(f"G23 com unidade '{g23.unit}' não interpretada; A sem escala")
        if frac is not None:
            a *= max(0.0, min(1.0, frac))
            flags.append("A escalado pela fração assegurada (G23)")
    return a, flags


def _pub_date(r: dict, doc_pub: dict) -> date | None:
    """Data de publicação de uma observação: a própria (`published_at`) ou, na falta dela, a do
    documento-fonte registrada em Silver (v0.4, V-6)."""
    if r.get("published_at") is not None:
        return r["published_at"]
    return doc_pub.get(r.get("document_id")) if doc_pub else None


def _assurance_dates(
    assurance: list[Resolved | None], value_rows: list[dict], doc_pub: dict | None = None
) -> list[date]:
    """Datas de publicação de observações de asseguração (G22/G23): harmonizadas ou vigentes."""
    doc_pub = doc_pub or {}
    out = [
        d
        for a in assurance
        if a is not None and a.usable
        for r in a.input_rows
        if (d := _pub_date(r, doc_pub)) is not None
    ]
    if not out:
        out = [
            d for r in value_rows if r["indicator_id"] in ("G22", "G23") and (d := _pub_date(r, doc_pub)) is not None
        ]
    return out


def timeliness(
    g21: Resolved | None,
    year: int,
    cfg: PilotConfig,
    assurance: list[Resolved | None] = (),
    value_rows: list[dict] = (),
    doc_pub: dict | None = None,
) -> tuple[float | None, int | None, list[str]]:
    td = cfg.disclosure_data_quality.timeliness_days
    v3 = cfg.disclosure_data_quality_v03 is not None
    flags: list[str] = []
    if g21 is not None and g21.usable:
        cat = (g21.category or "").strip().lower()
        if cat in FALSY:
            return 0.0, None, ["T = 0: sem relatório ESG (G21)"]
        if cat and cat not in TRUTHY:
            return None, None, [f"T não avaliado: G21 '{g21.category}' não interpretado"]
        pubs = [d for r in g21.input_rows if (d := _pub_date(r, doc_pub or {})) is not None]
        end = g21.period_end or date(year, 12, 31)
    elif not v3:
        return None, None, ["T não avaliado: G21 sem valor utilizável"]
    else:
        pubs, end = [], date(year, 12, 31)
    if not pubs and v3 and doc_pub:
        # v0.4: G21 vigente não harmonizado do exercício (data própria ou do documento)
        pubs = [d for r in value_rows if r["indicator_id"] == "G21" and (d := _pub_date(r, doc_pub)) is not None]
        if pubs:
            flags.append("T pela data de publicação da observação G21 vigente (não harmonizada) ou do seu documento")
    if not pubs and v3:
        pubs = _assurance_dates(list(assurance), list(value_rows), doc_pub)
        if pubs:
            flags.append("T pela data de publicação da observação de asseguração (G22/G23)")
    if not pubs:
        return (
            None,
            None,
            [
                "T não avaliado: data de publicação do relatório ESG desconhecida"
                if g21 is not None and g21.usable
                else "T não avaliado: G21 sem valor utilizável"
            ],
        )
    days = (min(pubs) - end).days
    full, zero = td["full_score_until"], td["zero_score_from"]
    if days <= full:
        t = 100.0
    elif days >= zero:
        t = 0.0
    else:
        t = 100.0 * (zero - days) / (zero - full)
    return t, days, flags


def evidence_distribution(rows: list[dict]) -> str:
    counts = {c: 0 for c in "ABCDE"}
    for r in rows:
        c = r.get("evidence_class") or "E"
        counts[c] = counts.get(c, 0) + 1
    return ";".join(f"{k}:{v}" for k, v in counts.items())


def panel(rows: list[dict]) -> str | None:
    parts = []
    for ind in PANEL_INDICATORS:
        vals = sorted(
            {
                (
                    r["perimeter"] or "",
                    r["value_normalized"]
                    if r["value_normalized"] is not None
                    else (r["value_text"] if r["value_text"] is not None else r["value_bool"]),
                )
                for r in rows
                if r["indicator_id"] == ind
            },
            key=str,
        )
        if vals:
            parts.append(f"{ind}=" + ",".join(f"{v}[{p}]" for p, v in vals))
    return "; ".join(parts) or None


def ddq(
    entity: str,
    year: int,
    value_rows: list[dict],
    matrix_rows: list[dict],
    resolved: dict[tuple, Resolved],
    cfg: PilotConfig,
    doc_pub: dict | None = None,
) -> dict:
    """Calcula o índice de qualidade da divulgação de uma empresa num exercício (rastreabilidade, cobertura, asseguração, tempestividade)."""
    d = cfg.disclosure_data_quality
    r_score, n_obs = traceability(value_rows, cfg)
    c_score, c_by_pillar = coverage(matrix_rows, cfg)
    a_score, a_flags = assurance(resolved.get(("G22", entity, year)), resolved.get(("G23", entity, year)), cfg)
    t_score, t_days, t_flags = timeliness(
        resolved.get(("G21", entity, year)),
        year,
        cfg,
        [resolved.get(("G22", entity, year)), resolved.get(("G23", entity, year))],
        value_rows,
        doc_pub if cfg.publication_v04 is not None else None,
    )
    comps = {"R": r_score, "C": c_score, "A": a_score, "T": t_score, "K": None}
    for k in d.not_assessed:
        comps[k] = None
    flags = list(a_flags) + list(t_flags)
    if r_score is None:
        flags.append("R não avaliado: nenhuma observação reported/ai_extracted")
    assessed = {k: v for k, v in comps.items() if v is not None}
    not_assessed = sorted(k for k in comps if comps[k] is None)
    if not_assessed:
        flags.append(
            f"não avaliado(s): {','.join(not_assessed)} — peso redistribuído entre {','.join(sorted(assessed)) or '—'}"
        )
    if assessed:
        wsum = sum(d.weights[k] for k in assessed)
        score = sum(d.weights[k] * v for k, v in assessed.items()) / wsum if wsum > 0 else None
        weights_used = {k: d.weights[k] / wsum for k in assessed} if wsum > 0 else {}
    else:
        score, weights_used = None, {}
    return {
        "entity_id": entity,
        "fiscal_year": year,
        "ddq_score": score,
        "ddq_state": "scored" if score is not None else "not_assessed",
        "R_traceability": r_score,
        "C_coverage": c_score,
        "A_assurance": a_score,
        "T_timeliness": t_score,
        "K_consistency": None,
        "K_state": "not_assessed",
        "timeliness_days": t_days,
        "n_observations_R": n_obs,
        "coverage_priority_by_pillar": ";".join(f"{k}:{v}" for k, v in c_by_pillar.items()),
        "weights_used": ";".join(f"{k}:{v:.4f}" for k, v in sorted(weights_used.items())),
        "evidence_class_distribution": evidence_distribution(value_rows),
        "panel_indicators_no_weight": panel(value_rows),
        "flags": " | ".join(flags) or None,
        "multiplies_performance": False,
    }


COMPONENTS = {"R": "R_traceability", "C": "C_coverage", "A": "A_assurance", "T": "T_timeliness"}


def ddq_common_components(rows: list[dict], groups, cfg: PilotConfig) -> list[dict]:
    """R-8: recalcula a nota só com os componentes disponíveis para todas as entidades do
    conjunto de referência do grupo no exercício. Menos de dois comuns -> `not_comparable`."""
    v3 = cfg.disclosure_data_quality_v03
    if v3 is None or not v3.common_components_only:
        return rows
    w = cfg.disclosure_data_quality.weights
    by_key: dict[tuple, list[dict]] = {}
    for r in rows:
        by_key.setdefault((r["group_id"], r["fiscal_year"]), []).append(r)
    out = []
    for (gid, year), rs in sorted(by_key.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        ref = [r for r in rs if r["membership"] == "reference"] or rs
        common = [
            k
            for k, col in COMPONENTS.items()
            if k not in cfg.disclosure_data_quality.not_assessed and all(r[col] is not None for r in ref)
        ]
        for r in rs:
            r = dict(r)
            r["ddq_common_components"] = ",".join(common) or None
            if len(common) < 2:
                r.update(ddq_score=None, ddq_state="not_comparable", ddq_comparable=False, weights_used=None)
                r["flags"] = " | ".join(
                    x
                    for x in (
                        r["flags"],
                        f"DDQ não comparável: {len(common)} componente(s) "
                        "comum(ns) ao grupo (< 2); componentes exibidos sem nota agregada",
                    )
                    if x
                )
            elif any(r[COMPONENTS[k]] is None for k in common):
                r.update(ddq_score=None, ddq_state="not_comparable", ddq_comparable=False, weights_used=None)
            else:
                ws = sum(w[k] for k in common)
                r["ddq_score"] = sum(w[k] * r[COMPONENTS[k]] for k in common) / ws
                r["weights_used"] = ";".join(f"{k}:{w[k] / ws:.4f}" for k in sorted(common))
                r["ddq_state"] = "scored_common_components"
                r["ddq_comparable"] = True
            out.append(r)
    return out
