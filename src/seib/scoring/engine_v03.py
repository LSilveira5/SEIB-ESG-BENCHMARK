"""Integração do método v0.3 ao motor (motor 0.8.1). PRELIMINAR — método v0.3, não auditado.

Só é usado com `method_v03.enabled: true` e para os grupos de `method_v03.groups`; o caminho
v0.7 do motor não passa por aqui. Monta as unidades do `scoring_set` (passo 1 com
`score_indicator_year`, sem mudança de elegibilidade nem de comparabilidade; passo 2 com as
observações de critério de Silver e o registro de passadas), chama o núcleo (`v03.evaluate`) e
devolve as linhas das tabelas oficiais e das tabelas novas. Também executa os cenários de
sensibilidade C01–C23 e "sem a exclusão X" (nunca gravados nas tabelas oficiais).

Motor 0.8.1 (auditoria v0.8): `esg.ranking_scope` (Y-2: ranking principal e tabela `esg_partial`; base
`all_pillars` em group_stats; estabilidade sobre o ranking principal de cada cenário), C15/C20 resolvidos
contra o oficial (inversos quando o oficial já adota a regra), C21–C23, cenários de `exclusion_toggles`,
`rubric_weight_share_capped` e a flag do indicativo forçado nas linhas pontuadas.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field, replace

import polars as pl

from seib.scoring import rubrics as rub
from seib.scoring import v03
from seib.scoring.config import PILLARS, Bundle, MethodV03, PilotConfig, deep_merge
from seib.scoring.normalization import ALL_TIED, DROPPED_ALL_TIED, INSUFFICIENT, SCORED

SCENARIOS: dict[str, tuple[str, dict]] = {
    "C01": ("Regras v0.7 (method_v03 desligado)", {"v07": True}),
    "C02": (
        "Sem notas indicativas",
        {
            "params": {
                "indicator_publication": {"indicative_min_peers": None},
                "pillar_levels": {"publish_indicative": False},
            }
        },
    ),
    "C03": ("Sem proxies (fator do proxy = 0)", {"params": {"proxies": {"weight_factor": 0.0}}}),
    "C04": ("Sem rubricas (unidades rubric_level fora do conjunto)", {"exclude_kinds": ["rubric_level"]}),
    "C05": ("Penalização por não divulgação (not_disclosed recebe a menor nota dos pares)", {"fill": "penalize"}),
    "C06": ("Imputação pela mediana dos pares", {"fill": "impute"}),
    "C07": ("Pesos iguais (1/3 cada)", {"params": {"esg": {"weights": {"E": 1 / 3, "S": 1 / 3, "G": 1 / 3}}}}),
    "C08": ("Pesos 40/30/30", {"params": {"esg": {"weights": {"E": 0.40, "S": 0.30, "G": 0.30}}}}),
    "C09": ("Pesos 20/40/40", {"params": {"esg": {"weights": {"E": 0.20, "S": 0.40, "G": 0.40}}}}),
    "C10": ("SATS G01 5 de 7 (71,43%)", {"data": "c10"}),
    "C11": ("Sem E05 da Smart Fit (linha excluída, X-02)", {"data": "c11"}),
    "C12": ("Sem G05 (unidade fora do conjunto)", {"exclude_units": ["G05"]}),
    "C13": ("Limiar da plena 25%", {"params": {"pillar_levels": {"full_min_coverage": 0.25}}}),
    "C14": ("Limiar da plena 33%", {"params": {"pillar_levels": {"full_min_coverage": 0.33}}}),
    "C15": (
        "Plena exige também cobertura estrutural >= 50%",
        {"params": {"pillar_levels": {"full_min_structural_coverage": 0.50}}},
    ),
    "C16": ("Sem teto de rubricas", {"params": {"weighting": {"rubric_weight_cap": None}}}),
    "C17": ("S08 só descritivo (inverso do adendo do architect)", {"s08_descriptive": True}),
    "C18": ("Rubricas por percentil de posto médio (em vez do mapa fixo)", {"rubric_rank": True}),
    "C19": ("Proxy sem desconto (fator 1,0)", {"params": {"proxies": {"weight_factor": 1.0}}}),
}
# motor 0.8.1 (auditoria v0.8, Y-12). C20 é resolvido contra o oficial (ver `scenario_variant`); C15 também.
SCENARIOS_081: dict[str, tuple[str, dict]] = {
    "C20": (
        "Ranking principal só com três pilares (ranking_scope: all_pillars)",
        {"params": {"esg": {"ranking_scope": "all_pillars"}}},
    ),
    # C21 (piso GLOBAL, rubricas v0.4): rubrica retirada para TODAS as empresas se QUALQUER das jurisdições do
    # conjunto de referência tem legal_floor_status unverified para ela. C21b: definição antiga (só as células da
    # empresa cuja própria jurisdição está unverified).
    "C21": (
        "Sem rubricas com piso legal não verificado em qualquer jurisdição (piso global: rubrica retirada para "
        "todas as empresas)",
        {"unverified_floor": "global"},
    ),
    "C21b": (
        "Sem as células de rubrica da empresa cuja própria jurisdição tem piso legal não verificado",
        {"unverified_floor": "own"},
    ),
    "C22": ("Níveis de rubrica provisórios >= 2 rebaixados a 1", {"provisional_to_1": True}),
    "C23": (
        "Declaração de ausência tratada como silêncio (nível 0 só por declares_no_* fica sem nível)",
        {"declaration_silence": True},
    ),
}
SCENARIOS_010: dict[str, tuple[str, dict]] = {
    "C29": ("Pesos 30/35/35 (oficial até a v0.9)", {"params": {"esg": {"weights": {"E": 0.30, "S": 0.35, "G": 0.35}}}}),
    "C30": (
        "Todo valor-limite conta como fraco na confiança (regra até a v0.9)",
        {"params": {"confidence": {"robust_limit_markers": []}}},
    ),
}
C15_INVERSE_LABEL = "Sem a exigência de cobertura estrutural para a plena (oficial: >= {thr:.0%})"
C20_INVERSE_LABEL = "Seis juntas: ranking principal com dois ou três pilares (ranking_scope: any)"
FLOOR_MARK = "PISO LEGAL NÃO VERIFICADO na jurisdição da empresa — nota de rubrica condicional " "(cenários C21 e C21b)"
DECLARATION_MARK = "NÍVEL 0 POR DECLARAÇÃO DE AUSÊNCIA — o silêncio ficaria sem nota (cenário C23)"
CONDITIONAL_ESG_FLAG = (
    "CONDICIONAL — a nota usa rubricas cujo piso legal não foi verificado na jurisdição da " "empresa (cenário C21b)"
)
# motor 0.10.0 (auditoria da v0.9, V9-4 e V9-5)
CONDITIONAL_GLOBAL_FLAG = (
    "CONDICIONAL — a nota usa rubricas com piso legal não verificado em alguma das jurisdições "
    "do conjunto (piso global; cenário C21)"
)
ESTIMATE_ESG_FLAG = "USA ESTIMATIVA"
C10_KEY, C10_VALUE = ("G01", "sats"), 100.0 * 5 / 7
C11_KEY = ("E05", "smartfit")
C17_INDICATOR = "S08"
AI_FLAG = "ai_extracted not human-verified"
# Y-11g: flag herdada da tabela harmonizada que descreve o S08 como descritivo; nas linhas pontuadas com o
# indicativo forçado ela é trocada por este texto (a tabela harmonizada não é editada pelo motor)
FORCED_INDICATIVE_OLD_TOKEN = "(force_descriptive"
FORCED_INDICATIVE_FLAG = "indicativo forçado (definições não homogêneas): definição e n exibidos ao lado do valor"


@dataclass
class Variant:
    """Uma execução dos passos 1–6: oficial (C00) ou um cenário com UMA alteração."""

    sid: str
    label: str
    params: MethodV03
    exclude_kinds: tuple[str, ...] = ()
    exclude_units: tuple[str, ...] = ()
    fill: str | None = None
    data: str | None = None
    rubric_rank: bool = False
    v07: bool = False
    s08_descriptive: bool = False
    # motor 0.8.1
    unverified_floor: str | None = None  # C21 "global" | C21b "own"
    provisional_to_1: bool = False  # C22
    declaration_silence: bool = False  # C23
    exclusion_off: tuple = ()  # C24+: chaves (indicador, entidade, exercício, slug) desligadas
    level_overrides: dict = field(default_factory=dict)  # 0.9.0: (indicador, entidade, exercício) -> nível
    exclude_cells: frozenset = frozenset()  # 0.9.0: (indicador, entidade, exercício) retirados
    # ADR-0010 (análise contrafactual): (indicador, entidade, exercício) -> valor hipotético. Vazio na variante
    # oficial. Preenchido pelo módulo counterfactual e, desde o motor 0.11.0, por cenários de sensibilidade com
    # `value_overrides` na configuração (valor alternativo documentado, não hipotético).
    value_overrides: dict = field(default_factory=dict)
    # 0.13.0 (auditoria V14-08): a marca do valor trocado vem deste campo, não do prefixo do identificador.
    # True só no módulo contrafactual (valor hipotético); False nos cenários (valor alternativo documentado).
    hypothetical: bool = False


def _toggle(params: MethodV03, sid: str):
    return next((t for t in params.sensitivity.exclusion_toggles if t.scenario_id == sid), None)


def scenario_variant(params: MethodV03, sid: str) -> Variant:
    """Configuração do cenário: cópia dos parâmetros oficiais com uma única alteração (M§9)."""
    tg = _toggle(params, sid)
    if tg is not None:
        return Variant(sid, tg.label, params, exclusion_off=(tg.key(),))
    ct = next((t for t in params.sensitivity.cell_toggles if t.scenario_id == sid), None)
    if ct is not None:
        p = params
        if ct.esg_weights is not None:  # 0.11.0: pesos ESG alternativos definidos na configuração
            p = MethodV03.model_validate(
                deep_merge(params.model_dump(mode="python"), {"esg": {"weights": dict(ct.esg_weights)}})
            )
        return Variant(
            sid,
            ct.label,
            p,
            exclude_units=tuple(ct.exclude_units),
            value_overrides={(o.indicator_id, o.entity_id, o.fiscal_year): o.value for o in ct.value_overrides},
            level_overrides={(o.indicator_id, o.entity_id, o.fiscal_year): o.level for o in ct.level_overrides},
            exclude_cells=frozenset((c.indicator_id, c.entity_id, c.fiscal_year) for c in ct.exclude_cells),
        )
    label, spec = (
        SCENARIOS[sid] if sid in SCENARIOS else SCENARIOS_081[sid] if sid in SCENARIOS_081 else SCENARIOS_010[sid]
    )
    # C15 e C20 são o INVERSO do oficial quando o oficial já adota a regra do cenário
    if sid == "C15" and params.pillar_levels.full_min_structural_coverage is not None:
        label = C15_INVERSE_LABEL.format(thr=params.pillar_levels.full_min_structural_coverage)
        spec = {"params": {"pillar_levels": {"full_min_structural_coverage": None}}}
    if sid == "C20" and params.esg.ranking_scope == "all_pillars":
        label, spec = C20_INVERSE_LABEL, {"params": {"esg": {"ranking_scope": "any"}}}
    p = params
    if "params" in spec:
        p = MethodV03.model_validate(deep_merge(params.model_dump(mode="python"), spec["params"]))
    if spec.get("s08_descriptive"):
        p = MethodV03.model_validate(
            {
                **params.model_dump(mode="python"),
                "force_indicative": [x for x in params.force_indicative if x != C17_INDICATOR],
            }
        )
    return Variant(
        sid,
        label,
        p,
        tuple(spec.get("exclude_kinds", ())),
        tuple(spec.get("exclude_units", ())),
        spec.get("fill"),
        spec.get("data"),
        bool(spec.get("rubric_rank")),
        bool(spec.get("v07")),
        bool(spec.get("s08_descriptive")),
        spec.get("unverified_floor"),
        bool(spec.get("provisional_to_1")),
        bool(spec.get("declaration_silence")),
    )


def scenario_label(params: MethodV03, sid: str) -> str:
    return scenario_variant(params, sid).label


# ----------------------------------------------------------------------------- contexto
@dataclass
class V03Context:
    bundle: Bundle
    registry: object
    crit: dict[tuple, list[dict]]  # (indicador, entidade, ano) -> observações de critério
    coverage: dict[tuple, str]
    actx: object
    warnings: list[str] = field(default_factory=list)
    # C-1: resumo das exclusões de critério (declaradas, aplicadas, órfãs) para manifest e dashboard
    exclusion_summary: dict | None = None
    # 0.13.0 (V14-08): valores alternativos de cenário, com o valor oficial e se a troca foi aplicada (manifest)
    scenario_overrides: list[dict] = field(default_factory=list)


def build_context(bundle: Bundle, registry, allv: pl.DataFrame, actx) -> V03Context:
    """Monta o contexto do método v0.3: valores vigentes de Silver, critérios de rubrica e tabela harmonizada."""
    rubric_ids = set(bundle.v03.rubric_maps)
    crit: dict[tuple, list[dict]] = {}
    silver_keys: set[tuple] = set()  # (indicador, entidade, ano, slug completo) vigentes em Silver
    if allv.height:
        cur = allv.filter(
            pl.col("is_current")
            & pl.col("fiscal_year").is_not_null()
            & pl.col("indicator_id").is_in(sorted(rubric_ids))
            & pl.col("basis").str.starts_with(rub.CRITERION_PREFIX)
        )
        for r in cur.iter_rows(named=True):
            silver_keys.add((r["indicator_id"], r["entity_id"], r["fiscal_year"], rub.slug(r)))
            if r["verification_status"] == "rejected" or r["in_conflict"]:
                continue
            crit.setdefault((r["indicator_id"], r["entity_id"], r["fiscal_year"]), []).append(r)
    ctx = V03Context(bundle, registry, crit, dict(actx.coverage), actx)
    ctx.exclusion_summary = _exclusion_summary(bundle, crit, silver_keys, ctx.warnings)
    return ctx


def _exclusion_summary(bundle: Bundle, crit: dict, silver_keys: set, warnings: list[str]) -> dict | None:
    """C-1: casa cada exclusão (por exercício) com as observações de critério vigentes em Silver. Exclusão
    sem nenhuma observação correspondente gera AVISO (não erro), listado no manifest."""
    excl = bundle.v03.criterion_exclusions
    if not excl:
        return None
    applied, orphans, ineffective = [], [], []
    for x in excl:
        for key in x.keys():
            ind, ent, year, s = key
            rows = [r for r in crit.get((ind, ent, year), []) if rub.slug(r) == s]
            tag = f"{ind}/{ent}/{year}/{s}"
            if rows:
                applied.append(
                    {
                        "indicator_id": ind,
                        "entity_id": ent,
                        "fiscal_year": year,
                        "slug": s,
                        "kind": x.kind,
                        "decision": x.decision,
                        "reason": x.reason,
                        "version_ids": sorted(r["version_id"] for r in rows),
                    }
                )
            elif key in silver_keys:
                ineffective.append(tag)
                warnings.append(
                    f"[criterion_exclusions] {tag}: casa só com observação rejeitada ou em conflito "
                    "(já fora da derivação); exclusão sem efeito"
                )
            else:
                orphans.append(tag)
                warnings.append(
                    f"[criterion_exclusions] exclusão órfã: {tag} não casa com nenhuma observação de "
                    "critério vigente em Silver"
                )
    return {
        "rubrics_file": bundle.v03.rubrics_id.path,
        "entries": len(excl),
        "cell_keys": sum(len(x.fiscal_years) for x in excl),
        "applied_keys": len(applied),
        "applied_observations": sum(len(a["version_ids"]) for a in applied),
        "applied": applied,
        "orphans": orphans,
        "matched_only_rejected_or_conflict": ineffective,
    }


def step1_bundle(bundle: Bundle, var: Variant) -> Bundle:
    """Configuração do passo 1: mínimo de pares = indicativo (ou pleno, sem indicativo) e descritivos
    forçados efetivos (scoring set + publication_v04 − force_indicative)."""
    cfg = bundle.config
    p = var.params
    forced = set(cfg.publication_v04.force_descriptive) if cfg.publication_v04 else set()
    forced |= {u.indicator_id for u in bundle.v03.scoring_set.units if u.publication_override == "force_descriptive"}
    forced -= set(p.force_indicative)
    if var.s08_descriptive:
        forced.add(C17_INDICATOR)
    ip = p.indicator_publication
    # force_indicative zerado na configuração do passo 1: o indicativo forçado é marcado pela UnitSpec, e
    # `force_descriptive_v07` (caminho v0.7) não pode torná-lo descritivo aqui
    over = {
        "normalization": {"min_peers": ip.indicative_min_peers or ip.full_min_peers},
        "method_v03": {"force_indicative": []},
    }
    if cfg.publication_v04 is not None:
        over["publication_v04"] = {"force_descriptive": sorted(forced)}
    merged = deep_merge(cfg.model_dump(mode="python"), over)
    # o dicionário _cache é compartilhado por `dataclasses.replace` entre bundles: a chave inclui a configuração
    key = (id(cfg), json.dumps(over, sort_keys=True))
    cache = bundle._cache.setdefault("v03_step1", {})
    if key not in cache:
        cache[key] = replace(bundle, config=PilotConfig.model_validate(merged), _cache={})
    return cache[key]


def unit_specs(bundle: Bundle, var: Variant) -> list[v03.UnitSpec]:
    b1 = step1_bundle(bundle, var)
    forced = set(b1.config.publication_v04.force_descriptive) if b1.config.publication_v04 else set()
    out = []
    drop = global_unverified_rubrics(bundle) if var.unverified_floor == "global" else set()
    for u in bundle.v03.scoring_set.units:
        if u.kind in var.exclude_kinds or u.indicator_id in var.exclude_units or u.indicator_id in drop:
            continue
        out.append(
            v03.UnitSpec(
                u.unit_id,
                u.indicator_id,
                u.pillar,
                u.theme,
                u.kind,
                u.polarity,
                forced_descriptive=u.indicator_id in forced,
                forced_indicative=u.indicator_id in var.params.force_indicative,
                substitutions=bundle.v03.substitutions.get(u.indicator_id, ()),
            )
        )
    return sorted(out, key=lambda s: (s.pillar, s.theme, s.indicator_id))


def global_unverified_rubrics(bundle: Bundle) -> set[str]:
    """C21 (piso global): rubricas com legal_floor_status unverified em QUALQUER jurisdição do conjunto de
    referência (as seis). Unidade retirada do conjunto para todas as empresas."""
    v = bundle.v03
    jur = {v.jurisdictions.get(e) for e in bundle.config.universe.reference_set}
    return {i for i, st in v.legal_floor_status.items() if any(st.get(j) == "unverified" for j in jur if j)}


def _override_flags(r, var: Variant) -> list[str]:
    """Marcas da célula com valor trocado. Contrafactual: as ressalvas do valor original (limite, estimativa) não
    descrevem o valor hipotético e saem. Cenário (0.13.0, V14-08): a classe de ressalva da célula oficial fica,
    sem o texto original (que pode declarar posição testada nos extremos, o que não foi refeito para o valor
    alternativo); assim um cenário nunca melhora a classe de suporte da célula."""
    if var.hypothetical:
        return [f"CONTRAFACTUAL {var.sid}: valor hipotético"]
    kept = []
    for px in (x for xs in var.params.confidence.flag_prefixes.values() for x in xs):
        if any(str(f).strip().startswith(px) for f in r.flags):
            kept.append(f"{px} — ressalva da célula oficial mantida no cenário {var.sid}, sem novo teste de posição")
    if AI_FLAG in r.flags:  # V16-02: a marca de extração por IA também é ressalva de suporte
        kept.append(AI_FLAG)
    return kept + [f"CENÁRIO {var.sid}: valor alternativo"]


def override_report(res: dict, params: MethodV03, scope: set | None = None) -> tuple[list[dict], list[str]]:
    """0.13.0 (V14-08, V16-03): para cada valor alternativo de cenário, o valor oficial, se há célula utilizável
    para trocar (`cell_found`) e se a entidade e o exercício estão entre os pontuados pelo método v0.3
    (`in_scope`; `scope` = pares (entidade, exercício); None = não conferido). `applied` = as duas coisas. Sem
    isso o cenário roda igual ao oficial nessa célula: vira AVISO, como a exclusão órfã. Um `cell_toggle` com
    valores alternativos que não está na lista de cenários também vira aviso."""
    rows, warnings = [], []
    for ct in params.sensitivity.cell_toggles:
        if ct.scenario_id not in params.sensitivity.scenarios:
            if ct.value_overrides:
                warnings.append(
                    f"[cenário {ct.scenario_id}] declarado em cell_toggles com valores alternativos, mas "
                    "fora de sensitivity.scenarios: não é executado"
                )
            continue
        for o in ct.value_overrides:
            key = (o.indicator_id, o.entity_id, o.fiscal_year)
            hit = [r for k, r in res.items() if k[:3] == key and r.usable]
            in_scope = None if scope is None else (o.entity_id, o.fiscal_year) in scope
            rows.append(
                {
                    "scenario_id": ct.scenario_id,
                    "indicator_id": o.indicator_id,
                    "entity_id": o.entity_id,
                    "fiscal_year": o.fiscal_year,
                    "official_value": hit[0].value if hit else None,
                    "scenario_value": o.value,
                    "cell_found": bool(hit),
                    "in_scope": in_scope,
                    "applied": bool(hit) and in_scope is not False,
                }
            )
            tag = f"{o.indicator_id}/{o.entity_id}/{o.fiscal_year}"
            if not hit:
                warnings.append(
                    f"[cenário {ct.scenario_id}] valor alternativo sem célula utilizável: {tag}; nessa "
                    "célula o cenário roda igual ao oficial"
                )
            elif in_scope is False:
                warnings.append(
                    f"[cenário {ct.scenario_id}] valor alternativo fora das entidades e exercícios "
                    f"pontuados: {tag}; a troca não afeta nenhuma nota"
                )
    return rows, warnings


def variant_res(res: dict, var: Variant) -> dict:
    """C10/C11: alteração de dado num cenário (cópia; o oficial não muda)."""
    if var.data is None and not var.exclude_cells and not var.value_overrides:
        return res
    out = dict(res)
    for key, r in res.items():
        if key[:3] in var.value_overrides and r.usable:
            out[key] = replace(r, value=float(var.value_overrides[key[:3]]), flags=_override_flags(r, var))
        if key[:3] in var.exclude_cells and r.usable:
            out[key] = replace(
                r,
                status="exclude",
                exclusion_reason=f"cenário {var.sid}: valor retirado",
                exclusion_stage="scenario",
                flags=list(r.flags),
            )
        if var.data == "c10" and key[:2] == C10_KEY and r.usable and r.value is not None:
            out[key] = replace(r, value=C10_VALUE, flags=list(r.flags) + ["CENÁRIO C10: 5 de 7 (71,43%)"])
        if var.data == "c11" and key[:2] == C11_KEY and r.usable:
            out[key] = replace(
                r,
                status="exclude",
                exclusion_reason="cenário C11: linha excluída (X-02)",
                exclusion_stage="scenario",
                flags=list(r.flags),
            )
    return out


def _split_flags(s: str | None) -> tuple[str, ...]:
    return tuple(x for x in (s or "").split(" | ") if x)


# ----------------------------------------------------------------------------- passos 1–2
def build_units(
    ctx: V03Context, var: Variant, gm, year: int, ents: list[str], res: dict
) -> tuple[list[v03.UnitIn], dict[str, list[dict]]]:
    from seib.scoring.engine import score_indicator_year

    b1 = step1_bundle(ctx.bundle, var)
    units, rows_by = [], {}
    ref = list(gm.reference)
    for spec in unit_specs(ctx.bundle, var):
        if spec.kind == "rubric_level":
            u, rows = _rubric_unit(ctx, var, spec, gm, year, ents)
        else:
            rows, st = score_indicator_year(
                spec.indicator_id, spec.pillar, spec.theme, spec.unit_id, year, gm, ents, res, b1, ctx.actx
            )
            base = {
                SCORED: "scored",
                INSUFFICIENT: "insufficient",
                ALL_TIED: "withdrawn",
                DROPPED_ALL_TIED: "withdrawn",
            }.get(st, "mismatch")
            n = rows[0]["n_peers"] if rows else 0
            cells = {}
            units_seen = set()
            for row in rows:
                e = row["entity_id"]
                r = res.get((spec.indicator_id, e, year))
                flags = tuple(r.flags) if r is not None else _split_flags(row["flags"])
                ok = row["status"] == "scored" and row["score"] is not None
                cells[e] = v03.CellIn(
                    e,
                    score=row["score"] if ok else None,
                    value=row["transformed_value"],
                    absence_category=row["absence_category"],
                    flags=flags,
                    nature=row["nature"],
                    ai_unverified=AI_FLAG in flags,
                    row=row,
                )
                if ok and e in ref:
                    units_seen.add((row["unit"] or "<sem unidade>").strip().lower())
            sc = {
                row["score"]
                for row in rows
                if row["entity_id"] in ref and row["status"] == "scored" and row["score"] is not None
            }
            u = v03.UnitIn(
                spec,
                n or 0,
                base,
                cells,
                transform=b1.transform_for(spec.indicator_id),
                unit=next(iter(units_seen)) if len(units_seen) == 1 else None,
                low_discrimination=0 < len(sc) <= 2,
            )
        units.append(u)
        rows_by[spec.indicator_id] = rows
    return units, rows_by


def _rubric_unit(ctx: V03Context, var: Variant, spec, gm, year, ents):
    v = ctx.bundle.v03
    cells, levels, extra = {}, {}, {}
    for e in ents:
        has_pass = (spec.indicator_id, year, e) in v.passes
        c = rub.derive_cell(
            spec.indicator_id,
            e,
            year,
            ctx.crit.get((spec.indicator_id, e, year), []),
            has_pass=has_pass,
            coverage_status=ctx.coverage.get((spec.indicator_id, e, year)),
            exclusions=v.exclusions_for(spec.indicator_id, e, year, var.exclusion_off),
            rubric_version=v.rubric_version,
        )
        c = _scenario_cell(var, v, c, e)
        cells[e] = c
        levels[e] = c.level
        extra[e] = {
            "absence_category": c.absence_category,
            "provisional": c.provisional,
            "flags": (rub.PROVISIONAL_FLAG,) if c.provisional else (),
            "nature": "calculated",
        }
    u = v03.rubric_unit(
        spec,
        levels,
        list(gm.reference),
        var.params,
        v.rubric_maps[spec.indicator_id],
        rank_mode=var.rubric_rank,
        extra=extra,
    )
    rows = []
    pub = v03.classify(u, var.params)
    have = {e: lv for e, lv in levels.items() if e in gm.reference and lv is not None}
    pos = v03.positions({e: float(lv) for e, lv in have.items()}) if pub in v03.RANKED else {}
    for e in ents:
        c = cells[e]
        cell = u.cells[e]
        member = "reference" if e in gm.reference else "positioned"
        status = (
            "scored"
            if cell.score is not None and pub in v03.RANKED
            else (f"value_shown_no_score: {u.base}" if c.level is not None else "missing")
        )
        marks = []
        if var.params.marks_v09 and c.level is not None:
            if v.floor_status(spec.indicator_id, e) == "unverified":
                marks.append(FLOOR_MARK)
            if c.level == 0 and c.level0_by_declaration:
                marks.append(DECLARATION_MARK)
        row = {k: None for k in _IND_KEYS}
        row.update(
            {
                "group_id": gm.group_id,
                "fiscal_year": year,
                "pillar": spec.pillar,
                "theme": spec.theme,
                "unit_id": spec.unit_id,
                "indicator_id": spec.indicator_id,
                "entity_id": e,
                "membership": member,
                "polarity": spec.polarity,
                "status": status,
                "indicator_status": {"scored": SCORED, "insufficient": INSUFFICIENT, "withdrawn": ALL_TIED}[u.base],
                "raw_value": None if c.level is None else f"nível {c.level}",
                "category": None if c.level is None else str(c.level),
                "transformed_value": None if c.level is None else float(c.level),
                "n_peers": u.n_peers,
                "score": cell.score if pub in v03.RANKED else None,
                "position": pos.get(e) if cell.score is not None and pub in v03.RANKED else None,
                "nature": "calculated",
                "derivation": "rubric",
                "input_version_ids": ",".join(c.input_version_ids) or None,
                "flags": " | ".join(([rub.PROVISIONAL_FLAG] if c.provisional else []) + marks + c.notes) or None,
                "absence_category": c.absence_category,
                "detail": c.status,
                "year_basis": "fiscal_year",
            }
        )
        row["_rubric"] = c
        cell.row = row
        rows.append(row)
    return u, rows


def _scenario_cell(var: Variant, v, c: rub.RubricCell, e: str) -> rub.RubricCell:
    """C21–C23 (motor 0.8.1): alteração da célula de rubrica só no cenário (cópia; o oficial não muda)."""
    ov = var.level_overrides.get((c.indicator_id, e, c.fiscal_year)) if var.level_overrides else None
    if ov is not None:
        return replace(
            c,
            level=ov,
            provisional=False,
            absence_category=None,
            status="rubric_level",
            level0_by_declaration=False,
            notes=list(c.notes) + [f"CENÁRIO {var.sid}: nível {ov} por leitura alternativa"],
        )
    if c.level is None:
        return c
    if var.unverified_floor == "own" and v.floor_status(c.indicator_id, e) == "unverified":
        return replace(
            c,
            level=None,
            rule_fired=None,
            provisional=False,
            absence_category="not_verifiable",
            status="rubric_no_level",
            notes=list(c.notes) + ["CENÁRIO C21b: piso legal não verificado na jurisdição da empresa"],
        )
    if var.provisional_to_1 and c.provisional and c.level >= 2:
        return replace(c, level=1, provisional=False, notes=list(c.notes) + ["CENÁRIO C22: provisório rebaixado a 1"])
    if var.declaration_silence and c.level == 0 and c.level0_by_declaration:
        return replace(
            c,
            level=None,
            rule_fired=None,
            absence_category="not_disclosed",
            status="rubric_no_criterion_observation",
            notes=list(c.notes) + ["CENÁRIO C23: declaração de ausência tratada como silêncio"],
        )
    return c


_IND_KEYS = (
    "group_id",
    "fiscal_year",
    "pillar",
    "theme",
    "unit_id",
    "indicator_id",
    "entity_id",
    "membership",
    "polarity",
    "transform",
    "harmonized_status",
    "status",
    "indicator_status",
    "raw_value",
    "value_num",
    "category",
    "unit",
    "transformed_value",
    "n_peers",
    "rank_mean",
    "position",
    "score",
    "best_value",
    "distance_to_best",
    "nature",
    "input_natures",
    "verification",
    "evidence_class",
    "restriction_level",
    "perimeter",
    "basis",
    "measurement_basis",
    "period_end",
    "derivation",
    "input_version_ids",
    "derived_version_id",
    "flags",
    "exclusion_reason",
    "exclusion_stage",
    "detail",
    "unit_weight",
    "absence_category",
    "publication_state",
    "peer_median",
    "distance_to_median",
    "year_basis",
    "period_label",
    "positioned_rank_equivalent",
    "descriptive_note",
)


def proxy_values(ctx: V03Context, res: dict, year: int, ref: list[str]) -> dict[str, dict[str, v03.ProxyValue]]:
    ids = {s.proxy_id for subs in ctx.bundle.v03.substitutions.values() for s in subs}
    out: dict[str, dict[str, v03.ProxyValue]] = {}
    for (ind, e, y), r in res.items():
        if ind in ids and y == year and e in ref and r.usable and r.value is not None:
            out.setdefault(ind, {})[e] = v03.ProxyValue(
                r.value, r.unit, r.nature, tuple(r.flags), tuple(r.input_version_ids)
            )
    return out


def structure(bundle: Bundle, var: Variant) -> dict[str, list[str]]:
    """Devolve, por pilar, as unidades de pontuação definidas no conjunto de pontuação."""
    ss = bundle.v03.scoring_set
    return {p: ss.structure(p) for p in PILLARS}


def evaluate_year(ctx: V03Context, var: Variant, gm, year: int, ents: list[str], res: dict):
    """Avalia um exercício de um grupo de comparação: monta as unidades e calcula indicadores, pilares e nota ESG."""
    r = variant_res(res, var)
    units, rows_by = build_units(ctx, var, gm, year, ents, r)
    ye = v03.evaluate(
        units,
        list(gm.reference),
        var.params,
        structure(ctx.bundle, var),
        proxy_values(ctx, r, year, list(gm.reference)),
        fill_mode=var.fill,
    )
    return ye, rows_by


# ----------------------------------------------------------------------------- linhas oficiais
_PUB_STATE = {
    v03.PUB_FULL: "ranked",
    v03.PUB_IND: "ranked_indicative",
    v03.PUB_DESC: "descriptive",
    v03.PUB_DATA: "data_only",
    v03.PUB_WD: "data_only",
}


def _rr(x):
    return None if x is None else round(float(x), 6)


def official_year(ctx: V03Context, gm, year: int, ents: list[str], res: dict, ytag: dict):
    """Passos 1–6 do oficial (C00) e as linhas de indicator_scores, pillar_scores, esg_performance,
    rankings, group_stats e theme_profile do grupo-ano."""
    params = ctx.bundle.config.method_v03
    var = Variant("C00", "Oficial v0.3", params)
    ye, rows_by = evaluate_year(ctx, var, gm, year, ents, res)
    ind_rows = []
    rv = ctx.bundle.v03.rubric_version
    for ue in ye.units:
        spec = ue.unit.spec
        for row in rows_by[spec.indicator_id]:
            e = row["entity_id"]
            co = ue.cells.get(e)
            rc = row.pop("_rubric", None)
            row["publication_state"] = _PUB_STATE[ue.pub]
            if ue.pub == v03.PUB_IND and spec.forced_indicative and row["status"] == "scored":
                # Y-11g: a flag herdada "comparação descritiva (force_descriptive ...)" contradiz a nota indicativa
                old = [
                    x if FORCED_INDICATIVE_OLD_TOKEN not in x else FORCED_INDICATIVE_FLAG
                    for x in _split_flags(row["flags"])
                ]
                row["flags"] = " | ".join(
                    x
                    for x in (
                        " | ".join(old),
                        "INDICATIVO FORÇADO — definições não homogêneas "
                        "(adendo do architect, method_v03.force_indicative)",
                    )
                    if x
                )
            row["unit_weight"] = None
            row.update(
                {
                    "unit_kind": spec.kind,
                    "publication_level": ue.pub,
                    "theme_evaluated": ue.theme_evaluated,
                    "unit_weight_v03": _rr(ue.w),
                    "effective_weight": _rr(co.effective_weight) if co else 0.0,
                    "score_source": co.source if co and e in gm.reference else None,
                    "support_class": co.support_class if co and e in gm.reference else None,
                    "unit_score_v03": _rr(co.score) if co and e in gm.reference and co.f > 0 else None,
                    "proxy_id": None,
                    "proxy_mode": None,
                    "proxy_value": None,
                    "proxy_unit": None,
                    "proxy_weight_factor": None,
                    "proxy_score": None,
                    "proxy_version_ids": None,
                    "rubric_level": rc.level if rc else None,
                    "rubric_rule_fired": rc.rule_fired if rc else None,
                    "rubric_version": rv if spec.kind == "rubric_level" else None,
                    # C-1: critérios retirados por criterion_exclusions (auditoria) e C-4: observações do nível
                    "rubric_excluded_version_ids": (",".join(str(x["version_id"]) for x in rc.excluded) or None)
                    if rc
                    else None,
                    "rubric_exclusions": rc.exclusions_json() if rc else None,
                    "rubric_support_version_ids": (",".join(rc.support_version_ids) or None) if rc else None,
                    "low_discrimination": bool(ue.unit.low_discrimination),
                    "method_label": v03.METHOD_LABEL,
                }
            )
            if co is not None and co.proxy is not None:
                px = co.proxy
                row.update(
                    {
                        "proxy_id": px["proxy_id"],
                        "proxy_mode": px["proxy_mode"],
                        "proxy_value": _rr(px["proxy_value"]),
                        "proxy_unit": px["proxy_unit"],
                        "proxy_weight_factor": px["proxy_weight_factor"],
                        "proxy_score": _rr(co.score),
                        "proxy_version_ids": px["proxy_version_ids"],
                    }
                )
                row["flags"] = " | ".join(x for x in (row["flags"], px["flag"]) if x)
            ind_rows.append(row)
    pil_rows, esg_rows = [], {}
    for e in ents:
        member = "reference" if e in gm.reference else "positioned"
        prs = {}
        for pil in PILLARS:
            if pil not in gm.pillars:
                continue
            pe = ye.pillars.get((e, pil)) if member == "reference" else None
            prs[pil] = pe
            pil_rows.append(_pillar_row(gm, year, e, member, pil, pe, ye))
        esg_rows[e] = _esg_row(ctx, gm, year, e, member, prs, ye, ytag)
        if params.marks_v09 and esg_rows[e].get("esg_score") is not None:
            mine = [
                r
                for r in ind_rows
                if r["entity_id"] == e and r["status"] == "scored" and (r.get("effective_weight") or 0) > 0
            ]
            add = []
            if params.marks_v010:
                glob = global_unverified_rubrics(ctx.bundle)
                if any(r["indicator_id"] in glob and r.get("unit_kind") == "rubric_level" for r in mine):
                    add.append(CONDITIONAL_GLOBAL_FLAG)
                est = sorted({r["indicator_id"] for r in mine if r.get("support_class") == "estimated"})
                if est:
                    add.append(f"{ESTIMATE_ESG_FLAG} ({', '.join(est)})")
            if any(FLOOR_MARK in (r["flags"] or "") for r in mine):
                add.append(CONDITIONAL_ESG_FLAG)
            if add:
                esg_rows[e]["esg_flags"] = " | ".join(x for x in (esg_rows[e]["esg_flags"], *add) if x)
    stats_rows, theme_rows = _stats(ctx, gm, year, ye), _themes(gm, year, ye)
    return ind_rows, pil_rows, esg_rows, ye, stats_rows, theme_rows


def _pillar_row(gm, year, e, member, pil, pe, ye) -> dict:
    base = {
        "group_id": gm.group_id,
        "fiscal_year": year,
        "entity_id": e,
        "membership": member,
        "pillar": pil,
        "pillar_label": None,
    }
    if pe is None:
        return {
            **base,
            "state": "not_computed",
            "score": None,
            "weighted_coverage": None,
            "n_units_total": None,
            "n_units_scored": None,
            "scored_units": None,
            "missing_units": None,
            "withdrawn_units": None,
            "reason": "rede posicionada (exploratória): fora de pilar, ESG, ranking e médias (método v0.3 §1)",
            "pivotal_units": None,
            "low_discrimination_units": None,
            "level": v03.NONE,
            "level_reason": "exploratória",
            "method_label": v03.METHOD_LABEL,
        }
    m = ye.pillar_meta.get(pil, {})
    n_total = sum(1 for ue in ye.units if ue.unit.spec.pillar == pil)
    return {
        **base,
        "state": "scored" if pe.level != v03.NONE else "insufficient",
        "score": _rr(pe.score),
        "weighted_coverage": _rr(pe.c),
        "n_units_total": n_total,
        "n_units_scored": pe.n_units,
        "scored_units": ",".join(pe.scored_units) or None,
        "missing_units": ",".join(pe.missing_units) or None,
        "withdrawn_units": ",".join(pe.withdrawn_units) or None,
        "reason": None if pe.level != v03.NONE else pe.level_reason,
        "pivotal_units": ",".join(pe.pivotal_units) or None,
        "low_discrimination_units": ",".join(pe.low_discrimination_units) or None if pe.level != v03.NONE else None,
        "level": pe.level,
        "level_reason": pe.level_reason,
        "evaluated_coverage": _rr(pe.c),
        "structural_coverage": _rr(pe.cstar),
        "evaluated_themes": ",".join(pe.evaluated_themes) or None,
        "not_evaluated_themes": ",".join(pe.not_evaluated_themes) or None,
        "n_themes_scored": len(pe.themes_all),
        "n_themes_own": len(pe.themes_own),
        "indicative_share": _rr(pe.iota),
        "proxy_share": _rr(pe.pi),
        "weak_share": _rr(pe.phi),
        **{f"share_{k}": _rr(pe.shares.get(k, 0.0)) for k in v03.SHARE_CLASSES},
        "share_ai_unverified": _rr(pe.share_ai_unverified),
        "min_peers_used": pe.min_peers_used,
        "rubric_cap_applied": pe.rubric_cap_applied,
        "pillar_rubric_only": pe.rubric_only,
        "unit_weights_json": json.dumps({k: round(v, 6) for k, v in sorted(pe.unit_weights.items())}),
        "confidence": pe.confidence,
        "confidence_reason": pe.confidence_reason,
        "rubric_weight_share": _rr(m.get("rho")),
        # Y-11f: `rubric_weight_share` é a parcela ANTES do teto; esta é a efetivamente usada (depois do teto)
        "rubric_weight_share_capped": _rr(m.get("rho_capped")),
        "method_label": v03.METHOD_LABEL,
    }


def _esg_row(ctx, gm, year, e, member, prs, ye, ytag) -> dict:
    cfg = ctx.bundle.config
    p = cfg.method_v03
    row = {"group_id": gm.group_id, "fiscal_year": year, "entity_id": e, "membership": member}
    for pil in PILLARS:
        pe = prs.get(pil)
        row[f"{pil}_state"] = (
            "not_applicable"
            if pil not in gm.pillars
            else ("not_computed" if pe is None else ("scored" if pe.level != v03.NONE else "insufficient"))
        )
        row[f"{pil}_score"] = None if pe is None else _rr(pe.score)
        row[f"{pil}_weighted_coverage"] = None if pe is None else _rr(pe.c)
    ee = ye.esg.get(e) if member == "reference" else None
    if ee is None:
        row.update(
            {
                "esg_state": "not_consolidated",
                "esg_score": None,
                "esg_reason": "rede posicionada (exploratória): fora do ESG (método v0.3 §1)",
                "esg_flags": None,
                "weights_used": None,
            }
        )
    else:
        row.update(
            {
                "esg_state": ee.state,
                "esg_score": _rr(ee.score),
                "esg_reason": ee.reason,
                "esg_flags": " | ".join(ee.flags) or None,
                "weights_used": ";".join(f"{k}:{v:.4f}" for k, v in sorted(ee.weights_used.items())) or None,
            }
        )
    vals = [ee.score] if ee is not None and ee.score is not None else []
    for i, s in enumerate(cfg.esg_performance.sensitivity):
        name = f"sens_{i + 1}_E{s['E']:.2f}_S{s['S']:.2f}_G{s['G']:.2f}"
        r = (
            v03.consolidate({x: pe for x, pe in prs.items() if pe is not None}, dict(s), p, e)
            if ee is not None
            else None
        )
        row[name] = None if r is None else _rr(r.score)
        if r is not None and r.score is not None:
            vals.append(r.score)
    row["sensitivity_range"] = _rr(max(vals) - min(vals)) if ee is not None and ee.score is not None and vals else None
    row["FMS_state"] = "not_assessed"
    row["IMS_state"] = "not_assessed"
    row["ddq_multiplies_performance"] = False
    row.update(ytag)
    row["board_size_flag"] = None
    row.update(
        {
            "esg_level": ee.level if ee else v03.NONE,
            "esg_confidence": ee.confidence if ee else None,
            "pillars_used": ",".join(ee.pillars_used) or None if ee else None,
            "renormalized": ee.renormalized if ee else False,
            **{
                f"{pil}_level": (prs[pil].level if prs.get(pil) is not None else v03.NONE)
                for pil in PILLARS
                if pil in gm.pillars
            },
            **{
                f"{pil}_confidence": (prs[pil].confidence if prs.get(pil) is not None else None)
                for pil in PILLARS
                if pil in gm.pillars
            },
            "esg_tie_range_c07_c09": _rr(ye.tie_range.get(e)) if ee is not None else None,
            "method_label": v03.METHOD_LABEL,
        }
    )
    return row


def ranking_rows(ctx, gm, year, esg_rows: dict[str, dict], ye, alerts: dict[str, list[str]]) -> list[dict]:
    """Rankings ESG e por pilar: plenas e indicativas juntas, com nível, confiança e posição só entre plenas."""
    cfg = ctx.bundle.config
    ref = [e for e in gm.reference if e in esg_rows]
    out = []
    names = [("esg_performance", "esg_score")] + [
        (
            f"esg_performance:sens_{i + 1}_E{s['E']:.2f}_S{s['S']:.2f}_G{s['G']:.2f}",
            f"sens_{i + 1}_E{s['E']:.2f}_S{s['S']:.2f}_G{s['G']:.2f}",
        )
        for i, s in enumerate(cfg.esg_performance.sensitivity)
    ]
    scope = cfg.method_v03.esg.ranking_scope
    # Y-2: com `all_pillars`, só quem usa E, S e G ocupa posição no ranking ESG principal (os pesos alternativos
    # seguem a mesma regra); os demais ficam com posição nula e vão para `esg_partial`
    main = {e for e in ref if v03.in_main_ranking(ye.esg[e], scope)} if scope == "all_pillars" else None
    for rk, col in names:
        scores = {e: esg_rows[e][col] for e in ref if esg_rows[e].get(col) is not None}
        lv = {e: ye.esg[e].level for e in scores}
        out.extend(
            _rank_block(
                gm,
                year,
                rk,
                scores,
                lv,
                {e: ye.esg[e].confidence for e in scores},
                esg_rows,
                alerts,
                tie=(ye.tie_range if rk == "esg_performance" else None),
                main=main,
            )
        )
    for pil in PILLARS:
        if pil not in gm.pillars:
            continue
        pes = {e: ye.pillars[(e, pil)] for e in ref if (e, pil) in ye.pillars}
        scores = {e: _rr(pe.score) for e, pe in pes.items() if pe.score is not None and pe.level != v03.NONE}
        out.extend(
            _rank_block(
                gm,
                year,
                f"pillar_{pil}",
                scores,
                {e: pes[e].level for e in scores},
                {e: pes[e].confidence for e in scores},
                esg_rows,
                alerts,
                tie=None,
            )
        )
    return out


def technical_ties(ranked: dict[str, float], tie: dict | None, e: str) -> list[str]:
    """Empresas em empate técnico com `e` no ranking `ranked`: diferença de nota menor ou igual à maior das duas
    faixas de pesos alternativos (C07–C09). Regra única, usada pela nota oficial, pela sensibilidade e pela
    análise contrafactual."""
    if tie is None or e not in ranked:
        return []
    return sorted(o for o in ranked if o != e and abs(ranked[o] - ranked[e]) <= max(tie.get(o, 0.0), tie.get(e, 0.0)))


def _rank_block(gm, year, ranking, scores, levels, confs, esg_rows, alerts, tie, main=None) -> list[dict]:
    """`main` (motor 0.8.1): None = todas as notas posicionadas (comportamento 0.8.0); conjunto = só essas
    entidades ocupam posição; as demais ficam na tabela com posição nula e `in_main_ranking = false`."""
    ranked = scores if main is None else {e: s for e, s in scores.items() if e in main}
    pos = v03.positions(ranked)
    full = {e: s for e, s in ranked.items() if levels[e] == v03.FULL}
    pos_full = v03.positions(full)
    out = []
    for e in sorted(scores, key=lambda x: (pos.get(x, 10**6), x)):
        ties = technical_ties(ranked, tie, e)
        row = {
            "group_id": gm.group_id,
            "fiscal_year": year,
            "ranking": ranking,
            "entity_id": e,
            "membership": "reference",
            "score": scores[e],
            "position": pos.get(e),
            "positioned_rank_equivalent": None,
            "n_ranked": len(ranked),
            "technical_tie_with": ",".join(ties) or None,
            "esg_state": esg_rows[e]["esg_state"],
            "critical_alerts": ",".join(sorted(set(alerts.get(e, [])))) or None,
            "level": levels[e],
            "confidence": confs.get(e),
            "position_full_only": pos_full.get(e),
            "n_ranked_full": len(full),
            "method_label": v03.METHOD_LABEL,
        }
        if main is not None:
            row["in_main_ranking"] = e in ranked
            row["ranking_scope"] = "all_pillars"
        out.append(row)
    return out


def esg_partial_rows(ctx, gm, year, esg_rows: dict[str, dict], ye) -> list[dict]:
    """Y-2 (motor 0.8.1): notas ESG fora do ranking principal (`ranking_scope: all_pillars`), sem posição comum.
    Vazio com `ranking_scope: any`."""
    if ctx.bundle.config.method_v03.esg.ranking_scope != "all_pillars":
        return []
    out = []
    for e in gm.reference:
        ee = ye.esg.get(e)
        if ee is None or ee.score is None or v03.in_main_ranking(ee, "all_pillars"):
            continue
        miss = [x for x in v03.ALL_PILLARS if x not in ee.pillars_used]
        out.append(
            {
                "group_id": gm.group_id,
                "fiscal_year": year,
                "entity_id": e,
                "pillars_used": ",".join(ee.pillars_used),
                "missing_pillars": ",".join(miss),
                "score": _rr(ee.score),
                "level": ee.level,
                "confidence": ee.confidence,
                "renormalized": ee.renormalized,
                "weights_used": ";".join(f"{k}:{v:.4f}" for k, v in sorted(ee.weights_used.items())) or None,
                "reason": (
                    f"ESG com {len(ee.pillars_used)} pilares (sem {', '.join(miss)}): fora do ranking "
                    "principal (ranking_scope: all_pillars); nota renormalizada, sem posição comum com as "
                    "empresas de três pilares"
                ),
                "method_label": v03.METHOD_LABEL,
            }
        )
    return out


def measure_scores(ye, ref: list[str]) -> dict[str, tuple[dict[str, float], dict[str, str], dict]]:
    """Notas por medida (E, S, G, ESG) do conjunto de referência com nota, níveis e coberturas/confiança."""
    out = {}
    for pil in PILLARS:
        pes = {e: ye.pillars[(e, pil)] for e in ref if (e, pil) in ye.pillars}
        sc = {e: pe.score for e, pe in pes.items() if pe.level != v03.NONE and pe.score is not None}
        out[pil] = (sc, {e: pes[e].level for e in pes}, {e: (pes[e].c, pes[e].confidence) for e in pes})
    sc = {e: ye.esg[e].score for e in ref if ye.esg[e].score is not None}
    out["ESG"] = (sc, {e: ye.esg[e].level for e in ref}, {e: (None, ye.esg[e].confidence) for e in ref})
    return out


def esg_main(ye, ref: list[str], scope: str) -> set[str]:
    """Entidades do ranking ESG principal no grupo-ano (motor 0.8.1, Y-2)."""
    return {e for e in ref if v03.in_main_ranking(ye.esg[e], scope)}


def esg_pillars(ye, ref: list[str]) -> dict[str, str | None]:
    """Lista, por empresa, os pilares usados na nota ESG (None se a empresa ficou sem nota)."""
    return {e: (",".join(ye.esg[e].pillars_used) or None) if ye.esg[e].score is not None else None for e in ref}


def _stats(ctx, gm, year, ye) -> list[dict]:
    p = ctx.bundle.config.method_v03
    focal = p.stats.focal_entity if p.stats.focal_entity in gm.reference else None
    ref = list(gm.reference)
    scope = p.esg.ranking_scope
    rows = []
    for m, (sc, lv, _) in measure_scores(ye, ref).items():
        # Y-2: com `all_pillars`, o ESG ganha a base `all_pillars` (= ranking principal); `all` segue com todas as notas
        extra = {"all_pillars": esg_main(ye, ref, "all_pillars")} if scope == "all_pillars" and m == "ESG" else None
        for r in v03.group_stats({e: round(s, 9) for e, s in sc.items()}, lv, focal, extra):
            row = {
                "group_id": gm.group_id,
                "fiscal_year": year,
                "measure": m,
                **{k: (_rr(v) if isinstance(v, float) else v) for k, v in r.items()},
                "method_label": v03.METHOD_LABEL,
            }
            if scope == "all_pillars":
                row["main_base"] = r["base"] == ("all_pillars" if m == "ESG" else "all")
            rows.append(row)
    return rows


def _themes(gm, year, ye) -> list[dict]:
    return [
        {
            "group_id": gm.group_id,
            "fiscal_year": year,
            **{k: (_rr(v) if isinstance(v, float) else v) for k, v in r.items()},
            "method_label": v03.METHOD_LABEL,
        }
        for r in v03.theme_profile(ye, list(gm.reference))
    ]


# ----------------------------------------------------------------------------- sensibilidade
def run_sensitivity(
    ctx: V03Context, groups, res: dict, years_by_group: dict[str, list[int]], official: dict[tuple, object]
) -> tuple[list[dict], list[dict]]:
    """Executa os cenários listados (C01–C23 e os de `exclusion_toggles`) e devolve `sensitivity_v03` e
    `ranking_stability`."""
    p = ctx.bundle.config.method_v03
    scope = {(e, y) for gm in groups for y in years_by_group.get(gm.group_id, []) for e in gm.reference}
    ctx.scenario_overrides, warn = override_report(res, p, scope)
    ctx.warnings.extend(warn)
    # motor 0.8.1: colunas de ranking principal nas linhas de sensibilidade só com o oficial `all_pillars`
    extended = p.esg.ranking_scope == "all_pillars"
    sens_rows, stab_rows = [], []
    for gm in groups:
        for year in years_by_group.get(gm.group_id, []):
            ents = list(gm.reference)
            ye0 = official[(gm.group_id, year)]
            per_scen_pos: dict[str, dict[str, int]] = {}
            per_scen_scores: dict[str, dict[str, float]] = {}
            ms0 = measure_scores(ye0, ents)
            main0 = esg_main(ye0, ents, p.esg.ranking_scope)
            marks = p.marks_v09
            sens_rows.extend(
                _sens_rows(
                    gm,
                    year,
                    "C00",
                    "Oficial v0.3",
                    ms0,
                    main0,
                    esg_pillars(ye0, ents) if extended else None,
                    p.esg.ranking_scope,
                    tie=ye0.tie_range,
                    marks=marks,
                )
            )
            per_scen_main: dict[str, frozenset] = {}
            # Y-2: posições e métricas de estabilidade sobre o ranking PRINCIPAL vigente em cada cenário
            off_esg = {e: s for e, s in ms0["ESG"][0].items() if e in main0}
            for sid in p.sensitivity.scenarios:
                var = scenario_variant(p, sid)
                if var.v07:
                    ms = _v07_measures(ctx, gm, year, ents, res)
                    main = set(ms["ESG"][0])  # v0.7: ESG só com os três pilares (no_consolidation)
                    pils = {e: ("E,S,G" if e in main else None) for e in ents}
                    scope = "v0.7"
                    tie_s = None
                else:
                    ye, _ = evaluate_year(ctx, var, gm, year, ents, res)
                    ms = measure_scores(ye, ents)
                    scope = var.params.esg.ranking_scope
                    main = esg_main(ye, ents, scope)
                    pils = esg_pillars(ye, ents)
                    tie_s = ye.tie_range
                per_scen_main[sid] = frozenset(main)
                sens_rows.extend(
                    _sens_rows(
                        gm, year, sid, var.label, ms, main, pils if extended else None, scope, tie=tie_s, marks=marks
                    )
                )
                esg_sc = {e: s for e, s in ms["ESG"][0].items() if e in main}
                per_scen_pos[sid] = v03.positions({e: round(s, 9) for e, s in esg_sc.items()})
                per_scen_scores[sid] = esg_sc
            off_pos = v03.positions({e: round(s, 9) for e, s in off_esg.items()})
            rows, grp = v03.stability(off_pos, per_scen_pos, per_scen_scores, p, ents)
            if marks:
                # Z-8e: faixa de posições só nos cenários com o MESMO conjunto de empresas do ranking principal oficial
                same = [sid for sid in per_scen_pos if per_scen_main[sid] == frozenset(main0)]
                for r in rows:
                    ps = [per_scen_pos[sid][r["entity_id"]] for sid in same if r["entity_id"] in per_scen_pos[sid]]
                    r.update(
                        {
                            "min_position_same_base": min(ps) if ps else None,
                            "max_position_same_base": max(ps) if ps else None,
                            "n_scenarios_same_base": len(same),
                        }
                    )
                grp.update(
                    {"min_position_same_base": None, "max_position_same_base": None, "n_scenarios_same_base": len(same)}
                )
            for r in rows:
                stab_rows.append(
                    {
                        "group_id": gm.group_id,
                        "fiscal_year": year,
                        **{k: (_rr(v) if isinstance(v, float) else v) for k, v in r.items()},
                        "method_label": v03.METHOD_LABEL,
                    }
                )
            stab_rows.append(
                {
                    "group_id": gm.group_id,
                    "fiscal_year": year,
                    "entity_id": "__group__",
                    **{k: (_rr(v) if isinstance(v, float) else v) for k, v in grp.items()},
                    "method_label": v03.METHOD_LABEL,
                }
            )
    return sens_rows, stab_rows


def _sens_rows(
    gm,
    year,
    sid,
    label,
    ms,
    main: set[str] | None = None,
    pillars: dict | None = None,
    scope: str | None = None,
    tie: dict | None = None,
    marks: bool = False,
) -> list[dict]:
    """Linhas de `sensitivity_v03`. No ESG, `position` é a posição no ranking PRINCIPAL do cenário (`main`;
    None = todas as notas). `pillars` (só com o oficial `all_pillars`): colunas aditivas `pillars_used`,
    `in_main_ranking` e `ranking_scope`."""
    out = []
    for m in ("E", "S", "G", "ESG"):
        sc, lv, extra = ms[m]
        ranked = sc if m != "ESG" or main is None else {e: s for e, s in sc.items() if e in main}
        pos = v03.positions({e: round(s, 9) for e, s in ranked.items()})
        for e in gm.reference:
            cov, conf = extra.get(e, (None, None))
            row = {
                "group_id": gm.group_id,
                "scenario_id": sid,
                "scenario_label": label,
                "fiscal_year": year,
                "entity_id": e,
                "measure": m,
                "level": lv.get(e, v03.NONE),
                "score": _rr(sc.get(e)),
                "position": pos.get(e),
                "coverage": _rr(cov),
                "confidence": conf,
                "method_label": v03.METHOD_LABEL + " | CENÁRIO NÃO OFICIAL" if sid != "C00" else v03.METHOD_LABEL,
            }
            if pillars is not None:
                row["pillars_used"] = pillars.get(e) if m == "ESG" else None
                row["in_main_ranking"] = (e in ranked) if m == "ESG" else None
                row["ranking_scope"] = scope if m == "ESG" else None
            if marks:
                # Z-13: empate técnico no ranking principal do cenário (mesma regra do oficial: faixa C07–C09)
                ties = technical_ties(ranked, tie, e) if m == "ESG" else []
                row["technical_tie_with"] = ",".join(ties) or None
                row["tie_range_c07_c09"] = _rr(tie.get(e)) if m == "ESG" and tie is not None and e in ranked else None
            out.append(row)
    return out


def side_by_side(sens: pl.DataFrame | None, params: MethodV03, scenario_id: str = "C17") -> dict:
    """Y-1 (motor 0.8.1): oficial × cenário (padrão C17, "S08 só descritivo") lado a lado, ESG por empresa e
    exercício: nota, nível e posição no ranking principal de cada um. Lido de `sensitivity_v03`."""
    out = {
        "scenario_id": scenario_id,
        "official_id": "C00",
        "rows": [],
        "label_official": "Oficial (método v0.3"
        + (f", {', '.join(params.force_indicative)} indicativo forçado)" if params.force_indicative else ")"),
        "label_scenario": None,
        "note": (
            "As duas versões são publicadas juntas (auditoria v0.8, Y-1): a escolha entre elas é decisão do "
            "usuário. Posição = ranking ESG principal de cada versão."
        ),
    }
    if sens is None or sens.height == 0 or scenario_id not in params.sensitivity.scenarios:
        out["note"] = (
            f"cenário {scenario_id} não executado (fora de method_v03.sensitivity.scenarios ou sensibilidade desligada)"
        )
        return out
    out["label_scenario"] = scenario_label(params, scenario_id)
    s = sens.filter((pl.col("measure") == "ESG") & pl.col("scenario_id").is_in(["C00", scenario_id]))
    has_p = "pillars_used" in s.columns
    idx = {(r["group_id"], r["fiscal_year"], r["entity_id"], r["scenario_id"]): r for r in s.iter_rows(named=True)}
    keys = sorted({k[:3] for k in idx}, key=lambda k: (k[0], -k[1], k[2]))
    for g, y, e in keys:
        a, b = idx.get((g, y, e, "C00"), {}), idx.get((g, y, e, scenario_id), {})
        out["rows"].append(
            {
                "group_id": g,
                "fiscal_year": y,
                "entity_id": e,
                "official_score": a.get("score"),
                "official_level": a.get("level"),
                "official_position": a.get("position"),
                "official_pillars_used": a.get("pillars_used") if has_p else None,
                "scenario_score": b.get("score"),
                "scenario_level": b.get("level"),
                "scenario_position": b.get("position"),
                "scenario_pillars_used": b.get("pillars_used") if has_p else None,
            }
        )
        if "technical_tie_with" in s.columns:
            out["rows"][-1].update(
                {"official_tie_with": a.get("technical_tie_with"), "scenario_tie_with": b.get("technical_tie_with")}
            )
    return out


def _v07_measures(ctx: V03Context, gm, year: int, ents: list[str], res: dict):
    """C01: regras v0.7 inteiras para o grupo-ano (matriz, mínimo 4, 3 = descritivo, limiar 50% sobre a
    estrutura, retirado na base, sem rubricas, sem proxies, sem consolidação com pilar faltante). Com o
    método desligado, o equivalente v0.7 de `force_indicative` é o descritivo forçado (V-2)."""
    from seib.scoring.aggregate import aggregate_pillar, esg_performance, pillar_units
    from seib.scoring.engine import score_indicator_year

    b = ctx.bundle
    cache = b._cache.setdefault("v07_bundle", {})
    ck = id(b.config)
    if ck not in cache:
        cfg = b.config.model_dump(mode="python")
        cfg["method_v03"] = None
        if cfg.get("publication_v04") is not None:
            fd = list(cfg["publication_v04"]["force_descriptive"])
            cfg["publication_v04"]["force_descriptive"] = fd + [
                x for x in b.config.method_v03.force_indicative if x not in fd
            ]
        cache[ck] = replace(b, config=PilotConfig.model_validate(cfg), v03=None, _cache={})
    b7 = cache[ck]
    cfg7 = b7.config
    themes = {m.id: m.theme for m in b7.matrix.indicators} if b7.matrix is not None else None
    units, _ = pillar_units(b7.roles.by_id(), ctx.registry, gm.pillars, themes)
    scores = {e: {} for e in ents}
    withdrawn = set()
    for u in units:
        rows, st = score_indicator_year(u.indicator_id, u.pillar, u.theme, u.unit_id, year, gm, ents, res, b7, ctx.actx)
        if st in (ALL_TIED, DROPPED_ALL_TIED):
            withdrawn.add(u.indicator_id)
        for row in rows:
            scores[row["entity_id"]][u.indicator_id] = row["score"]
    out = {}
    pres_all = {}
    for e in ents:
        pres_all[e] = {pil: aggregate_pillar(pil, units, scores[e], withdrawn, cfg7) for pil in gm.pillars}
    for pil in PILLARS:
        sc = {e: pres_all[e][pil].score for e in ents if pil in pres_all[e] and pres_all[e][pil].state == SCORED}
        lv = {e: (v03.FULL if pil in pres_all[e] and pres_all[e][pil].state == SCORED else v03.NONE) for e in ents}
        out[pil] = (
            sc,
            lv,
            {e: (pres_all[e][pil].weighted_coverage if pil in pres_all[e] else None, None) for e in ents},
        )
    esg = {
        e: esg_performance(
            pres_all[e], dict(cfg7.esg_performance.weights), cfg7.esg_performance.missing_pillar_policy, gm.pillars
        )
        for e in ents
    }
    sc = {e: r.score for e, r in esg.items() if r.score is not None}
    out["ESG"] = (
        sc,
        {e: (v03.FULL if esg[e].score is not None else v03.NONE) for e in ents},
        {e: (None, None) for e in ents},
    )
    return out
