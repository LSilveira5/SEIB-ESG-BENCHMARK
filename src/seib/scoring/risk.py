"""Painel de Risk & Controversy (H5). Não há nota de risco na v0.1.

* Estado geral: `not_assessed` (configuração) — não existe base externa de controvérsias
  validada para comparação.
* Eventos AUTODECLARADOS dos indicadores `risk_score`, por categoria (`overlap_group`).
  Viés de autodeclaração: quem divulga mais parece pior; "zero divulgado" não é "zero
  ocorrido". A deduplicação por Event ID não é verificável com os dados atuais.
* Alertas críticos (configuração) acionam revisão humana; não são compensados por
  desempenho e não aplicam teto automático.
* Contagem de eventos de `data/staging/_controversies/events.jsonl` por entidade × tipo ×
  status de evidência — NÃO comparável entre empresas (viés de cobertura da busca).
"""

from __future__ import annotations

import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

from seib.scoring.config import IndicatorRole, PilotConfig
from seib.scoring.inputs import Resolved

# marcadores de opinião de auditoria sem modificação (comparação por substring, minúsculas)
UNMODIFIED = (
    "unmodified",
    "unqualified",
    "clean opinion",
    "sem modificação",
    "sem modificacao",
    "sem ressalva",
    "present fairly",
    "presents fairly",
    "true and fair",
    "adequadamente",
    "limpo",
    "sem_modificacao",
    # Ciclo 2: formas de opinião limpa encontradas nos textos coletados
    "without qualification",
    "não contém ressalva",
    "nao contem ressalva",
    "no modification",
    "in all material respects, effective internal control",
    "適正に表示",
)
MODIFIED = ("qualified", "adverse", "disclaimer", "com ressalva", "adversa", "abstenção", "abstencao", "modified")
NOT_DISCLOSED = {"false", "no", "não", "nao", "0", "none", "nenhum", "nenhuma"}
CONTROVERSY_LABEL = (
    "NÃO comparável entre empresas: contagem depende da cobertura da busca "
    "(viés de cobertura); não é medida de risco"
)


def _fold(s: str | None) -> str:
    s = unicodedata.normalize("NFKD", (s or "").lower())
    return " ".join("".join(c for c in s if not unicodedata.combining(c)).split())


# V-7 (auditoria da v0.3): G19 alerta só quando a CATEGORIA da opinião é modificada. Textos sobre
# controles internos sem modificação ("não foram identificadas deficiências significativas",
# "effective") não têm nenhum destes marcadores e, portanto, não disparam. Comparação sem acento.
MODIFIED_OPINION_PATTERNS = (
    re.compile(r"(?<!un)qualified (audit |auditor'?s? )?opinion"),
    re.compile(r"opinion (is|was) qualified"),
    re.compile(r"except for the (effects?|possible effects?)"),
    re.compile(r"(opiniao|relatorio) com ressalvas?"),
    re.compile(r"(?<!sem )(?<!nao contem )\bcom ressalvas?\b"),
    re.compile(r"\badverse opinion\b|\bopiniao adversa\b|\bopinion is adverse\b"),
    re.compile(r"disclaimer of opinion|abstencao de opiniao|do not express an opinion|nao expressamos (uma )?opiniao"),
    re.compile(r"(?<!un)\bmodified opinion\b|\bopiniao modificada\b"),
    re.compile(r"material uncertainty.{0,120}going concern|going concern.{0,120}material uncertainty"),
    re.compile(
        r"incerteza (relevante|significativa).{0,160}continuidade|continuidade operacional.{0,160}incerteza "
        r"(relevante|significativa)"
    ),
)
MODIFIED_CATEGORIES = {
    "qualified",
    "adverse",
    "disclaimer",
    "modified",
    "com_ressalva",
    "adversa",
    "abstencao",
    "going_concern_material_uncertainty",
}
# V-7: G20 (republicação/correção) só alerta com republicação DECLARADA material
RESTATEMENT = re.compile(
    r"restat|reapresent|republica|retifica|misstatement|distorc|correction of (previously issued|"
    r"prior)|previously issued financial statements|prior period (error|adjustment)"
)
IMMATERIAL = re.compile(
    r"\bimmaterial\b|\bnot material\b|\bnao (e |foi |foram )?materia(l|is)\b|\bnao relevante|"
    r"\bsem efeito relevante|\bnot significant\b"
)
MATERIAL = re.compile(r"\bmaterial(ly)?\b|\bmateriais\b|\brelevante\b|\bsignificativ")


def opinion_is_modified(category: str | None) -> bool:
    cat = _fold(category)
    if not cat:
        return False
    if cat.replace(" ", "_") in MODIFIED_CATEGORIES:
        return True
    # negações explícitas de incerteza não são incerteza
    cat = re.sub(
        r"\bno material uncertainty|\bnao (ha|existe|identificamos) incerteza (relevante|significativa)", " ", cat
    )
    return any(p.search(cat) for p in MODIFIED_OPINION_PATTERNS)


def material_restatement(value: float | None, category: str | None) -> bool:
    cat = _fold(category)
    if not cat:
        return False  # número sem declaração de materialidade não basta (V-7)
    if IMMATERIAL.search(cat):
        return False
    return bool(RESTATEMENT.search(cat)) and bool(MATERIAL.search(cat))


def _alert(rule: str, value: float | None, category: str | None) -> bool:
    """Regra de alerta crítico (v0.4). `not_unmodified`: categoria de opinião modificada
    (ressalva, adversa, abstenção, incerteza relevante sobre continuidade). `any_disclosed`
    (usada só para G20): republicação declarada material."""
    if rule == "not_unmodified":
        return opinion_is_modified(category)
    if rule == "any_disclosed":
        return material_restatement(value, category)
    return _legacy_alert(rule, value, category)


def _legacy_alert(rule: str, value: float | None, category: str | None) -> bool:
    """Regra da v0.3 (mantida só para listar os casos que deixaram de alertar)."""
    cat = (category or "").strip().lower()
    if rule == "gt_zero":
        if value is not None:
            return value > 0
        return cat in ("true", "yes", "sim")
    if rule == "not_unmodified":
        if not cat:
            return False
        if any(m in cat for m in UNMODIFIED) and not any(
            m in cat.replace("unqualified", "").replace("unmodified", "") for m in MODIFIED
        ):
            return False
        return True  # texto sem marcador de opinião limpa: revisão humana
    if rule == "any_disclosed":
        if value is not None:
            return value != 0
        return bool(cat) and cat not in NOT_DISCLOSED
    raise ValueError(rule)


def self_declared_rows(
    entity: str,
    year: int,
    roles: dict[str, IndicatorRole],
    resolved: dict[tuple, Resolved],
    silver_rows: list[dict],
    cfg: PilotConfig,
) -> list[dict]:
    rules = {a.indicator: a.rule for a in cfg.risk_controversy.critical_alerts}
    out = []
    for r in sorted(roles.values(), key=lambda x: x.id):
        if r.pilot_use != "risk_score" and r.id not in rules:
            continue
        base = {
            "entity_id": entity,
            "fiscal_year": year,
            "indicator_id": r.id,
            "category": r.overlap_group or r.id,
            "alert_rule": rules.get(r.id),
        }
        res = resolved.get((r.id, entity, year))
        values: list[tuple[str, float | None, str | None, str | None]] = []
        if res is not None:
            if res.usable and res.events:
                values.extend(
                    ("harmonized", v, res.category if len(res.events) == 1 and res.category else c, vid)
                    for v, c, vid in res.events
                )
            elif res.usable:
                values.append(("harmonized", res.value, res.category, ",".join(res.input_version_ids)))
            else:
                out.append(
                    {
                        **base,
                        "source": f"harmonized_{res.status}",
                        "value_display": None,
                        "critical_alert": False,
                        "legacy_alert_v03": False,
                        "version_ids": None,
                        "note": res.exclusion_reason,
                    }
                )
                continue
        else:
            for s in silver_rows:
                if s["indicator_id"] != r.id:
                    continue
                v = s["value_normalized"] if s["value_type"] == "numeric" else None
                c = (
                    s["value_text"]
                    if s["value_type"] in ("categorical", "text")
                    else (None if s["value_bool"] is None else ("true" if s["value_bool"] else "false"))
                )
                values.append(("silver_current_unharmonized", v, c, s["version_id"]))
        if not values:
            out.append(
                {
                    **base,
                    "source": "absent",
                    "value_display": None,
                    "critical_alert": False,
                    "legacy_alert_v03": False,
                    "version_ids": None,
                    "note": "não divulgado/não coletado — não é 'zero ocorrido'",
                }
            )
            continue
        for src, v, c, vids in sorted(values, key=lambda x: (x[0], str(x[1]), str(x[2]), str(x[3]))):
            alert = rules.get(r.id) is not None and _alert(rules[r.id], v, c)
            legacy = rules.get(r.id) is not None and _legacy_alert(rules[r.id], v, c)
            note = "autodeclarado" + ("; alerta crítico: revisão humana obrigatória" if alert else "")
            if legacy and not alert:
                note += (
                    "; deixou de alertar na v0.4 (V-7: G19 só com opinião modificada; G20 só com "
                    "republicação declarada material)"
                )
            out.append(
                {
                    **base,
                    "source": src,
                    "value_display": repr(v) if v is not None else c,
                    "critical_alert": alert,
                    "legacy_alert_v03": legacy,
                    "version_ids": vids,
                    "note": note,
                }
            )
    return out


def controversy_counts(path: Path) -> tuple[list[dict], list[str]]:
    if not path.is_file():
        return [], [f"{path.as_posix()} inexistente: sem contagem de eventos"]
    counts: Counter = Counter()
    warnings = []
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            warnings.append(f"events.jsonl linha {i}: JSON inválido (ignorada na contagem)")
            continue
        counts[
            (
                str(ev.get("entity_id")),
                str(ev.get("event_type") or "unknown"),
                str(ev.get("evidence_status") or "unknown"),
            )
        ] += 1
    rows = [
        {"entity_id": e, "event_type": t, "evidence_status": s, "n_events": n, "comparability": CONTROVERSY_LABEL}
        for (e, t, s), n in sorted(counts.items())
    ]
    return rows, warnings
