"""Derivação determinística dos níveis de rubrica (motor 0.8, método v0.3 §3).

Especificação normativa: `level_rules` do arquivo de rubricas apontado por `method_v03.rubrics_file`
(hoje `config/scoring/rubrics_v0.3.yaml`). Aqui cada rubrica tem uma função Python explícita — o texto
do YAML NÃO é interpretado em tempo de execução (especificação do motor §3, Passo 2). Entrada: as
observações de critério vigentes em Silver (`basis = "rubric_criterion:<slug>"`), já sem rejeitadas e
sem conflito. Saída por célula (indicador × entidade × exercício): nível 0–3 ou nenhum, regra
disparada, observações usadas, observações excluídas, marca de provisório e categoria de ausência. O
coletor nunca atribui nível; o motor também não lê nível de arquivo editado à mão.

Leituras adotadas das `level_rules` (numeração de `rubrics_v0.3.yaml: engine_readings_review`):

1. nível = MAIOR N cuja regra `level_N` é satisfeita; as regras já incorporam por extenso os níveis
   anteriores quando a rubrica os exige (`level_1 AND ...`). Nível 0 só com a regra `level_0` e nenhum
   nível >= 1 (silêncio não é nível);
2. "presente" = observação com `value_bool = true` ou com `value_num`; `value_bool = false` é ausência
   DECLARADA e nunca satisfaz um critério positivo. C-2 (v0.3): nos slugs de MAGNITUDE
   (`MAGNITUDE_SLUGS`) um `value_num` só conta se for > 0; exceção única: `#findings = 0` conta como
   achado medido se a MESMA fonte (`document_id`) declarar a base avaliada (cobertura com value_num > 0);
3. observação com `comparability_flags` contendo `legal_floor:` cobre piso legal e não conta;
4. C-3 (v0.3): conflito só para (a) a regra explícita do E19 e (b) `declares_no_*` SEM qualificador (ou
   com qualificador de conteúdo do nível 0 listado em `LEVEL0_CONTENT_QUALIFIERS`) junto com nível >= 1.
   Declaração com outro qualificador restringe o escopo: não dispara nível 0 nem conflito;
5. C-4 (v0.3): nível >= 2 sai PROVISÓRIO se alguma observação que SUSTENTA os critérios do nível
   disparado não tiver `verification_status = confirmed` (não mais qualquer observação da célula);
11. C-5 (v0.3): célula com passada registrada e sem observação de critério -> `not_disclosed` (com
   passada, as seções foram lidas: silêncio é não divulgação). Célula cujas observações foram TODAS
   retiradas por `criterion_exclusions` não é silêncio: sai `not_verifiable` (efeito declarado no YAML).

C-1 (v0.3): antes da derivação, as observações cuja chave (indicador, entidade, exercício, slug
COMPLETO) está em `criterion_exclusions` são retiradas e registradas em `RubricCell.excluded` (com
`kind`, `decision` e `reason`), para a auditoria ver o que foi tirado e por quê.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Mapping

CRITERION_PREFIX = "rubric_criterion:"
LEGAL_FLOOR_TOKEN = "legal_floor:"
PROVISIONAL_FLAG = "PROVISÓRIO — nível de rubrica >= 2 sem segunda leitura (observações não confirmadas)"
G24_QUALIFIERS = (
    "energy",
    "water",
    "waste",
    "workforce",
    "health_safety_rights",
    "customers_social_impact",
    "suppliers_communities",
)
# G27: a métrica precisa ser de tema material do SEIB (temas do G24 + clima). Token de clima fixado como
# `climate` (engine_readings_review n = 6).
G27_QUALIFIERS = G24_QUALIFIERS + ("climate",)
# C-2: critérios positivos de MAGNITUDE (slug-base): value_num = 0 não satisfaz o critério
MAGNITUDE_SLUGS = frozenset(
    {
        "supplier_social_assessment_coverage_quantified",
        "supplier_social_findings_remediation_disclosed",  # todos os qualificadores (#findings, #remediation)
        "supplier_social_capacity_programme_coverage",
        "ethics_training_coverage_quantified",
    }
)
FINDINGS_SLUG = "supplier_social_findings_remediation_disclosed#findings"
S38_COVERAGE_SLUG = "supplier_social_assessment_coverage_quantified"
# C-3: qualificadores de `declares_no_*` que descrevem exatamente o conteúdo do nível 0 da rubrica (não são
# declaração de escopo parcial). Fonte: rubrics_v0.3.yaml `not_excluded_on_purpose` (G24: "só metas não
# quantificadas ou de atividade"). O YAML não traz esta lista em campo legível por máquina.
LEVEL0_CONTENT_QUALIFIERS: dict[str, frozenset[str]] = {
    "G24": frozenset({"activity_only", "energy_activity", "water_activity", "non_quantified_targets_only"}),
}
EXCLUSION_KINDS = ("legal_floor", "context", "partial_declaration")


@dataclass
class RubricCell:
    indicator_id: str
    entity_id: str
    fiscal_year: int
    level: int | None = None
    rule_fired: str | None = None
    input_version_ids: tuple[str, ...] = ()
    provisional: bool = False
    absence_category: str | None = None
    status: str | None = None  # rubric_level | rubric_pass_incomplete | rubric_no_level | rubric_in_conflict
    notes: list[str] = field(default_factory=list)
    # C-1: observações retiradas por criterion_exclusions: {version_id, slug, kind, decision, reason}
    excluded: list[dict] = field(default_factory=list)
    # C-4: observações que sustentam o nível disparado
    support_version_ids: tuple[str, ...] = ()
    # motor 0.8.1 (cenário C23): nível 0 sustentado SÓ por declarações `declares_no_*`
    level0_by_declaration: bool = False

    def exclusions_json(self) -> str | None:
        return json.dumps(self.excluded, ensure_ascii=False, sort_keys=True) if self.excluded else None


def slug(r: dict) -> str:
    b = r.get("basis") or ""
    return b[len(CRITERION_PREFIX) :].strip() if b.startswith(CRITERION_PREFIX) else b


def _base(s: str) -> str:
    return s.split("#", 1)[0]


def _qual_of(s: str) -> str | None:
    return s.split("#", 1)[1] if "#" in s else None


def _num(r: dict) -> float | None:
    v = r.get("value_num")
    if v is None:
        v = r.get("value_normalized")
    return None if v is None else float(v)


def _norm_text(t: str) -> str:
    return t.strip().lower().replace(" ", "_").replace("-", "_")


def _flags(r: dict) -> list[str]:
    raw = r.get("comparability_flags")
    if isinstance(raw, (list, tuple)):
        return [str(x) for x in raw]
    try:
        return [str(x) for x in json.loads(raw or "[]")]
    except (TypeError, ValueError):
        return [str(raw)]


def _legal_floor(r: dict) -> bool:
    return any(LEGAL_FLOOR_TOKEN in f for f in _flags(r))


class Obs:
    """Observações de critério de uma célula, indexadas por slug (completo e base antes do '#').

    Os métodos devolvem as LINHAS que satisfazem o critério (lista vazia = não satisfeito), para que cada
    regra saiba quais observações sustentam cada nível (C-4)."""

    def __init__(self, rows: list[dict], indicator_id: str = "", v04: bool = False):
        self.indicator_id = indicator_id
        # motor 0.8.1: regras de nível do arquivo de rubricas v0.4+ (R-1 a R-3); False = regras v0.2/v0.3
        self.v04 = v04
        self.rows = [r for r in rows if not _legal_floor(r)]
        self.ignored_legal_floor = [r for r in rows if _legal_floor(r)]
        self.by_full: dict[str, list[dict]] = {}
        self.by_base: dict[str, list[dict]] = {}
        for r in self.rows:
            full = slug(r)
            self.by_full.setdefault(full, []).append(r)
            self.by_base.setdefault(_base(full), []).append(r)

    # -- presença (leitura 2 + C-2)
    def _present(self, r: dict) -> bool:
        if r.get("value_bool") is True:
            return True
        v = _num(r)
        if v is None:
            return False
        if _base(slug(r)) in MAGNITUDE_SLUGS:
            return v > 0 or (v == 0 and self._zero_findings_with_base(r))
        return True

    def _num_ok(self, r: dict) -> bool:
        v = _num(r)
        if v is None:
            return False
        if _base(slug(r)) in MAGNITUDE_SLUGS:
            return v > 0 or (v == 0 and self._zero_findings_with_base(r))
        return True

    def _zero_findings_with_base(self, r: dict) -> bool:
        """C-2: `#findings = 0` só é achado medido com a base avaliada declarada pela MESMA fonte."""
        if slug(r) != FINDINGS_SLUG or not r.get("document_id"):
            return False
        return any(
            c.get("document_id") == r.get("document_id") and (_num(c) or 0) > 0
            for c in self.by_base.get(S38_COVERAGE_SLUG, [])
        )

    def true(self, s: str) -> list[dict]:
        """Critério presente (slug-base, qualquer qualificador)."""
        return [r for r in self.by_base.get(s, []) if self._present(r)]

    def true_full(self, full: str) -> list[dict]:
        return [r for r in self.by_full.get(full, []) if self._present(r)]

    def num(self, s: str, *, full: bool = False) -> list[dict]:
        src = self.by_full if full else self.by_base
        return [r for r in src.get(s, []) if self._num_ok(r)]

    def text(self, s: str) -> list[dict]:
        return [r for r in self.by_base.get(s, []) if (r.get("value_text") or "").strip()]

    def qualifiers(self, s: str, allowed: tuple[str, ...]) -> dict[str, list[dict]]:
        """Qualificadores (#q) do slug com critério presente, restritos à lista admitida."""
        out: dict[str, list[dict]] = {}
        for r in self.by_base.get(s, []):
            q = _qual_of(slug(r))
            if q in allowed and self._present(r):
                out.setdefault(q, []).append(r)
        return out

    # -- declarações de ausência (C-3)
    def declares(self, s: str) -> list[dict]:
        """`declares_no_*` de escopo integral: sem qualificador ou com qualificador de conteúdo do nível 0."""
        allowed = LEVEL0_CONTENT_QUALIFIERS.get(self.indicator_id, frozenset())
        return [r for r in self.true(s) if _qual_of(slug(r)) is None or _qual_of(slug(r)) in allowed]

    def all_declarations(self) -> list[dict]:
        out = []
        for s in self.by_base:
            if s.startswith("declares_no_"):
                out.extend(self.declares(s))
        return out


def _texts(rows: list[dict]) -> set[str]:
    return {_norm_text(r["value_text"]) for r in rows}


# ----------------------------------------------------------------------------- regras por rubrica
# Cada função devolve (níveis satisfeitos {N: (nome da regra, linhas que sustentam o nível)},
# linhas da regra de nível 0 (vazia = não satisfeita), conflito explícito?)


def _e19(o: Obs):
    lv = {}
    l0 = o.declares("declares_no_climate_target")
    q, by, ty, sc = (
        o.true("ghg_target_quantified"),
        o.true("ghg_target_base_year"),
        o.true("ghg_target_target_year"),
        o.true("ghg_target_scope12_covered"),
    )
    l1 = bool(q and by and ty and sc)
    st = o.text("sbti_dashboard_status")
    if l1:
        s1 = q + by + ty + sc
        lv[1] = ("E19.level_1", s1)
        l2 = o.true("sbti_committed_or_submitted") + [
            r for r in st if _norm_text(r["value_text"]) in ("committed", "targets_set")
        ]
        if l2:
            lv[2] = ("E19.level_2", s1 + l2)
        l3 = o.true("sbti_near_term_validated") + [r for r in st if _norm_text(r["value_text"]) == "targets_set"]
        if l3 and sc:
            lv[3] = ("E19.level_3", s1 + l3)
    # regra explícita do YAML (`declares_no_climate_target = true` e level_1): o slug-base, com ou sem
    # qualificador (leitura conservadora: conflito = sem nível)
    conflict = bool(o.true("declares_no_climate_target")) and l1
    return lv, l0, conflict


def _s23(o: Obs):
    lv = {}
    a = o.true("whistleblowing_third_party_operated")
    # v0.4 (R-1, piso global P1): abertura a externos/clientes é piso legal (BR, NM art. 31) para as seis -> não
    # conta; níveis 2 e 3 sem caminho. v0.2/v0.3: #customers conta (#suppliers nunca, piso legal)
    b = [] if o.v04 else o.true_full("whistleblowing_open_external#customers")
    if a or b:
        lv[1] = ("S23.level_1", a + b)
    if a and b:
        lv[2] = ("S23.level_2", a + b)
        st = o.true("whistleblowing_outcome_statistics")
        if st:
            lv[3] = ("S23.level_3", a + b + st)
    ch = o.true("whistleblowing_channel_described")
    l0 = ch if ch and not a and not b else []
    return lv, l0, False


def _s38(o: Obs):
    lv = {}
    cov = o.num("supplier_social_assessment_coverage_quantified")
    contracts = o.true("supplier_social_requirements_in_contracts")
    l0 = o.declares("declares_no_social_supplier_criteria") + (contracts if not cov else [])
    if cov:
        lv[1] = ("S38.level_1", cov)
        findings = o.num(FINDINGS_SLUG, full=True)
        # transitório (YAML): sem os qualificadores, o slug sem '#' COM value_num sustenta no máximo o nível 2
        transitional = o.num("supplier_social_findings_remediation_disclosed", full=True)
        if findings or transitional:
            lv[2] = ("S38.level_2" if findings else "S38.level_2_transitional", cov + (findings or transitional))
            l3 = o.num("supplier_social_findings_remediation_disclosed#remediation", full=True) + o.num(
                "supplier_social_capacity_programme_coverage"
            )
            if findings and l3:
                lv[3] = ("S38.level_3", cov + findings + l3)
    return lv, l0, False


def _g13(o: Obs):
    lv = {}
    l0 = o.declares("declares_no_ethics_training")
    q = o.num("ethics_training_coverage_quantified")
    if o.v04:
        return _g13_v04(o, l0, q)
    l1 = o.true("ethics_training_described") + o.true("ethics_training_coverage_quantified")
    if l1:
        lv[1] = ("G13.level_1", l1)
    declared = [r for r in q if (r.get("perimeter") or "").strip() not in ("", "unstated")]
    if declared:
        lv[2] = ("G13.level_2", declared)
        # nível 3: >= 90% com perímetro do grupo (a variante "nota de cobertura >= 90% do quadro total" do YAML
        # não tem campo definido e não é lida: leitura conservadora, engine_readings_review n = 7)
        top = [r for r in declared if _num(r) >= 90 and (r.get("perimeter") or "") == "group"]
        per = o.true("ethics_training_periodicity_declared")
        if top and per:
            lv[3] = ("G13.level_3", top + per)
    return lv, l0, False


G13_SHARE_SLUG = "ethics_training_perimeter_workforce_share"


def _g13_v04(o: Obs, l0: list[dict], q: list[dict]):
    """G13 nas rubricas v0.4+: R-1 (nível 1 = execução quantificada, `ethics_training_described` não conta),
    R-2 (nível 2 só com perímetro do grupo ou parcela do quadro > 50%, slug `ethics_training_perimeter_workforce_
    share` numérico na célula) e R-3 (nível 3 = >= 90% com perímetro do grupo, sem periodicidade)."""
    lv = {}
    if q:  # o.num já exige value_num > 0 (slug de magnitude, C-2)
        lv[1] = ("G13.level_1", q)
    share = [r for r in o.num(G13_SHARE_SLUG) if _num(r) > 50]
    group = [r for r in q if (r.get("perimeter") or "").strip() == "group"]
    if group or (q and share):
        lv[2] = ("G13.level_2", (group or q) + ([] if group else share))
    top = [r for r in group if _num(r) >= 90]
    if top:
        lv[3] = ("G13.level_3", top)
    return lv, l0, False


def _g24(o: Obs):
    qs = o.qualifiers("esg_target_outcome_baseline_deadline_perimeter", G24_QUALIFIERS)
    k = len(qs)
    sup = [r for rows in qs.values() for r in rows]
    lv = {}
    if k >= 1:
        lv[1] = ("G24.level_1", sup)
    if k >= 2:
        lv[2] = ("G24.level_2", sup)
    if k >= 4:
        lv[3] = ("G24.level_3", sup)
    l0 = o.declares("declares_no_esg_targets") if k == 0 else []
    return lv, l0, False


def _g27(o: Obs):
    lv = {}
    # métrica com qualificador fora dos temas materiais (ou sem qualificador) é rejeitada (nota do YAML)
    sti = [r for r in o.num("esg_metric_sti_weight_target") if _num(r) > 0 and _qual(r) in G27_QUALIFIERS]
    lti = [r for r in o.num("esg_metric_lti_weight_target") if _num(r) > 0 and _qual(r) in G27_QUALIFIERS]
    l1 = o.true("esg_element_unmeasurable") + o.true("esg_metric_lti_weight_only")
    if l1:
        lv[1] = ("G27.level_1", l1)
    if sti or lti:
        lv[2] = ("G27.level_2", sti + lti)
    if lti:
        lv[3] = ("G27.level_3", lti)
    l0 = (o.declares("declares_no_esg_in_variable_pay") + o.true("metrics_listed_no_esg")) if not lv else []
    return lv, l0, False


def _g39(o: Obs):
    lv = {}
    l0 = o.declares("declares_no_board_esg_responsibility")
    a = o.true("board_esg_oversight_assigned")
    if a:
        lv[1] = ("G39.level_1", a)
        f, x = o.true("esg_reporting_frequency_defined"), o.true("esg_reporting_executive_named")
        if f and x:
            lv[2] = ("G39.level_2", a + f + x)
            m, t = o.true("esg_meetings_counted_or_dated"), o.true("esg_topic_or_decision_described")
            if m and t:
                lv[3] = ("G39.level_3", a + f + x + m + t)
    return lv, l0, False


def _qual(r: dict) -> str | None:
    return _qual_of(slug(r))


RULES = {"E19": _e19, "S23": _s23, "S38": _s38, "G13": _g13, "G24": _g24, "G27": _g27, "G39": _g39}


def _attr(x: Any, name: str):
    return x.get(name) if isinstance(x, Mapping) else getattr(x, name)


def apply_exclusions(rows: list[dict], exclusions: Mapping[str, Any] | None) -> tuple[list[dict], list[dict]]:
    """C-1: separa as observações cujo slug COMPLETO está nas exclusões da célula (slug -> exclusão com
    `kind`, `decision`, `reason`). Casamento exato: slug sem qualificador não casa com slug qualificado."""
    if not exclusions:
        return list(rows), []
    keep, out = [], []
    for r in rows:
        x = exclusions.get(slug(r))
        if x is None:
            keep.append(r)
            continue
        out.append(
            {
                "version_id": r.get("version_id"),
                "slug": slug(r),
                "kind": _attr(x, "kind"),
                "decision": _attr(x, "decision"),
                "reason": _attr(x, "reason"),
            }
        )
    return keep, sorted(out, key=lambda d: (d["slug"], str(d["version_id"])))


def rules_v04(rubric_version: str | None) -> bool:
    """Regras de nível v0.4 (R-1 a R-3) para arquivo de rubricas com versão >= 0.4.0."""
    import re

    m = re.match(r"^\s*(\d+)\.(\d+)", str(rubric_version or ""))
    return bool(m) and (int(m.group(1)), int(m.group(2))) >= (0, 4)


def derive_cell(
    indicator_id: str,
    entity_id: str,
    fiscal_year: int,
    rows: list[dict],
    *,
    has_pass: bool,
    coverage_status: str | None,
    exclusions: Mapping[str, Any] | None = None,
    rubric_version: str | None = None,
) -> RubricCell:
    """Nível de uma célula. `rows`: observações de critério vigentes, não rejeitadas, sem conflito.
    `exclusions`: exclusões de critério da célula (slug completo -> exclusão), de `criterion_exclusions`."""
    c = RubricCell(indicator_id, entity_id, fiscal_year)
    rows, c.excluded = apply_exclusions(rows, exclusions)
    if c.excluded:
        kinds = sorted({str(x["kind"]) for x in c.excluded})
        c.notes.append(f"{len(c.excluded)} observação(ões) excluída(s) por criterion_exclusions ({', '.join(kinds)})")
    if not has_pass:
        # sem passada uniforme registrada (W-1): nenhum nível, mesmo com observações
        c.absence_category, c.status = "not_collected", "rubric_pass_incomplete"
        c.input_version_ids = tuple(sorted(r["version_id"] for r in rows))
        return c
    o = Obs(rows, indicator_id, v04=rules_v04(rubric_version))
    if o.ignored_legal_floor:
        c.notes.append(f"{len(o.ignored_legal_floor)} observação(ões) de piso legal ignorada(s) ({LEGAL_FLOOR_TOKEN})")
    if not o.rows:
        # C-5: com passada registrada, silêncio é não divulgação; observações todas retiradas por
        # exclusão (ou piso legal) não são silêncio: não verificável
        c.absence_category = "not_verifiable" if (c.excluded or o.ignored_legal_floor) else "not_disclosed"
        c.status = "rubric_no_criterion_observation"
        return c
    levels, l0, conflict = RULES[indicator_id](o)
    c.input_version_ids = tuple(sorted(r["version_id"] for r in o.rows))
    if conflict or (o.all_declarations() and levels):
        c.absence_category, c.status = "in_conflict", "rubric_in_conflict"
        c.rule_fired = f"{indicator_id}.conflict"
        return c
    if levels:
        n = max(levels)
        rule, support = levels[n]
        c.level, c.rule_fired, c.status = n, rule, "rubric_level"
    elif l0:
        c.level, c.rule_fired, c.status = 0, f"{indicator_id}.level_0", "rubric_level"
        support = l0
        c.level0_by_declaration = all(_base(slug(r)).startswith("declares_no_") for r in l0)
        if indicator_id == "S23" and not o.true("whistleblowing_channel_operator_internal"):
            c.notes.append("atributos não mencionados")
    else:
        c.absence_category, c.status = "not_verifiable", "rubric_no_level"
        return c
    c.support_version_ids = tuple(sorted({r["version_id"] for r in support}))
    if c.level >= 2:
        # C-4: só as observações que sustentam os critérios do nível disparado
        c.provisional = any(r.get("verification_status") != "confirmed" for r in support)
    return c
