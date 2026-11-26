"""Resolução dos insumos harmonizados.

A tabela harmonizada diz, por indicador × entidade × exercício, quais `version_id` de
Silver compõem o valor. Este módulo:

1. confere que todo `version_id` citado existe e é VIGENTE — senão falha (nada é
   calculado sobre insumo inexistente ou superado);
2. aplica as regras invioláveis de elegibilidade (H1.2): natureza `estimated` não entra,
   verificação `rejected` não entra, valor em conflito não entra;
3. aplica as guardas de comparabilidade da configuração (H6): perímetro excluído,
   perímetros divergentes entre numerador e denominador, exercício divergente ou
   defasado, bases misturadas, valor monetário sem conversão;
4. calcula o valor (none | ratio | sum | percent_of_count | fixed_map).

Uma exclusão nunca apaga nada: o valor bruto continua na base e a razão vai para a
tabela de exclusões. Ausente nunca vira zero; nada é imputado.
"""

from __future__ import annotations

import json
import re
import unicodedata
from dataclasses import dataclass, field
from datetime import date

import polars as pl

from seib.pipeline import normalize
from seib.registry.loader import Registry
from seib.scoring.config import Bundle, HarmonizedRow

# V-1 (auditoria da v0.3): unidades que são CONTAGENS DE PESSOAS formam uma única família. Rótulos
# como "conselheiras" (numerador: mulheres) e "conselheiros" (homens) contam pessoas do mesmo órgão
# e somam-se no denominador sem conversão. A identidade do órgão/população NÃO vem da unidade: ela
# é garantida pela checagem de perímetro (recorte igual em percent_of_count; perímetro igual entre
# numerador e denominador em ratio), que continua valendo. Lista mantida no código, não em config/,
# por ser regra de normalização de rótulo e não parâmetro metodológico. Comparação em minúsculas e
# sem acento; unidades fora da lista continuam exigindo igualdade literal.
COUNT_UNIT_FAMILY = frozenset(
    {
        "people",
        "persons",
        "person",
        "pessoas",
        "pessoa",
        "members",
        "member",
        "membros",
        "membro",
        "conselheiras",
        "conselheiros",
        "conselheira",
        "conselheiro",
        "directors",
        "director",
        "diretores",
        "diretoras",
        "diretor",
        "diretora",
        "women",
        "men",
        "mulheres",
        "homens",
        "headcount",
        "count of people",
        "number of people",
        "numero de pessoas",
    }
)

# V-14: critério EXPLÍCITO e conservador para "estimativa da própria empresa" (texto da flag de
# comparabilidade ou da base, minúsculo e sem acento). Não pega estimativa parcial de dados
# ("remainder estimated", "partially estimated") nem estimativa contábil.
COMPANY_ESTIMATE_PATTERNS = (
    re.compile(r"estimativa da (propria )?(empresa|companhia)"),
    re.compile(r"estimad[oa]s? pela (propria )?(empresa|companhia)"),
    re.compile(r"estimated[_ ]by[_ ](the[_ ])?company"),
)
COMPANY_ESTIMATE_FLAG = "estimativa da própria empresa (critério V-14): tratado como natureza `estimated`"
ESTIMATE_FLAG_PREFIX = "ESTIMATIVA"  # X-05: marca obrigatória na linha `use` apoiada em insumo `estimated`
RISK_UNSTATED_FLAG = "perímetro não declarado (unstated): aceito no catálogo de risco, com marca (V-1)"


def _fold(s: str | None) -> str:
    s = unicodedata.normalize("NFKD", (s or "").lower())
    return "".join(c for c in s if not unicodedata.combining(c)).strip()


def unit_family(u: str | None) -> str:
    """Chave de compatibilidade de unidade: 'count:people' para contagens de pessoas."""
    f = _fold(u)
    return "count:people" if f in COUNT_UNIT_FAMILY else (u or "")


def units_compatible(units) -> bool:
    return len({unit_family(u) for u in units}) <= 1


def is_company_estimate(r: dict) -> bool:
    """Observação cuja flag ou base declara estimativa da própria empresa (critério V-14)."""
    texts = [_fold(r.get("basis"))]
    raw = r.get("comparability_flags")
    try:
        texts += [_fold(str(x)) for x in json.loads(raw or "[]")]
    except (TypeError, ValueError):
        texts.append(_fold(str(raw)))
    return any(p.search(t) for t in texts for p in COMPANY_ESTIMATE_PATTERNS)


class HarmonizedInputError(Exception):
    def __init__(self, problems: list[str]):
        self.problems = problems
        super().__init__(f"{len(problems)} problema(s) na tabela harmonizada: " + "; ".join(problems[:10]))


class DroppedUseRowsError(HarmonizedInputError):
    """V-1: o motor descartou linha(s) `use` da tabela harmonizada (fora do catálogo de risco)."""

    def __init__(self, problems: list[str]):
        self.problems = problems
        Exception.__init__(
            self,
            f"{len(problems)} linha(s) `use` da tabela harmonizada descartada(s) pelo motor "
            "(publication_v04.dropped_use_row_is_error); nenhuma saída gravada",
        )


@dataclass
class Resolved:
    indicator_id: str
    entity_id: str
    fiscal_year: int
    status: str  # use | exclude | missing
    derivation: str = "none"
    value: float | None = None  # valor numérico (já multiplicado) quando houver
    category: str | None = None  # categoria mapeada / texto / booleano como texto
    unit: str | None = None
    input_version_ids: tuple[str, ...] = ()
    numerator_version_ids: tuple[str, ...] = ()
    denominator_version_ids: tuple[str, ...] = ()
    multiplier: float = 1.0
    nature: str | None = None
    input_natures: tuple[str, ...] = ()
    verification: str | None = None
    evidence_class: str | None = None
    restriction_level: str | None = None
    perimeter: str | None = None
    basis: str | None = None
    period_end: date | None = None
    source_id: str | None = None
    flags: list[str] = field(default_factory=list)
    exclusion_reason: str | None = None
    exclusion_stage: str | None = None  # harmonized_table | engine
    rationale: str | None = None
    derived_version_id: str | None = None
    input_rows: tuple[dict, ...] = ()
    # lista de eventos autodeclarados (risk_score): (valor, categoria, version_id); sem soma
    events: tuple[tuple[float | None, str | None, str], ...] = ()
    value_from_map: bool = False
    # base de MEDIÇÃO (comparability.measurement_bases) dos insumos; None = neutra
    measurement_basis: str | None = None
    # v0.3: categoria de ausência declarada na tabela; proxy de um indicador original
    absence_category: str | None = None
    proxy_of: str | None = None
    # base do ano: fiscal_year (exercício) | fre_reference_year (B3: ano-ref do FRE, R-1)
    year_basis: str = "fiscal_year"
    period_label: str | None = None
    # v0.4: status original na tabela (para detectar linha `use` descartada pelo motor, V-1),
    # total do denominador (n da comparação descritiva, V-2; tamanho do conselho, V-9)
    table_status: str | None = None
    denominator_total: float | None = None
    pilot_use: str | None = None

    @property
    def key(self) -> tuple[str, str, int]:
        return (self.indicator_id, self.entity_id, self.fiscal_year)

    @property
    def usable(self) -> bool:
        return self.status == "use"

    def exclude(self, reason: str) -> None:
        self.status = "exclude"
        self.exclusion_reason = reason
        self.exclusion_stage = "engine"

    @property
    def raw_display(self) -> str | None:
        if self.value is not None:
            return repr(round(self.value, 10))
        return self.category

    @property
    def needs_persisted_derivation(self) -> bool:
        return self.status == "use" and (
            self.derivation in ("ratio", "sum", "percent_of_count")
            or (self.derivation == "none" and self.multiplier != 1.0 and self.value is not None)
        )


def _flags(r: dict) -> list[str]:
    try:
        return list(json.loads(r.get("comparability_flags") or "[]"))
    except (TypeError, ValueError):
        return [str(r.get("comparability_flags"))]


def _numeric(r: dict) -> float | None:
    if r["value_type"] != "numeric":
        return None
    if r["value_normalized"] is not None:
        return float(r["value_normalized"])
    if r["value_num"] is not None and r.get("scale_reported") in (None, "units"):
        return float(r["value_num"])
    return None


def _stem(perimeter: str) -> str:
    return perimeter.split("|", 1)[0]


def res_kind(bundle: Bundle, indicator_id: str) -> str:
    return bundle.roles.by_id()[indicator_id].value_kind


def _one_year_before(d: date) -> date:
    try:
        return d.replace(year=d.year - 1)
    except ValueError:  # 29/02
        return d.replace(year=d.year - 1, day=28)


def _offset_months(period_end: date) -> int:
    """Meses entre o fim do exercício e 31/dez do mesmo ano (FY jun -> 6)."""
    return 12 - period_end.month


# C-5: o derivado herda o PIOR estado de verificação dos insumos
_VERIF_ORDER = ("confirmed", "unverified", "inconclusive", "corrected", "rejected")


def _verification(statuses: list[str]) -> str:
    if not statuses:
        return "unverified"
    return max(statuses, key=lambda s: _VERIF_ORDER.index(s) if s in _VERIF_ORDER else 1)


def resolve(bundle: Bundle, allv: pl.DataFrame, registry: Registry) -> tuple[list[Resolved], list[str]]:
    """Resolve todas as linhas da tabela harmonizada. Falha se algum `version_id` citado
    não existir ou não for vigente."""
    if bundle.harmonized is None:
        return [], ["tabela harmonizada ausente: nenhum insumo resolvido"]
    roles = bundle.roles.by_id()
    known_indicators = {i.id for i in registry.indicators}
    known_entities = {e.entity_id for e in registry.entities}
    by_vid = {r["version_id"]: r for r in allv.iter_rows(named=True)}
    problems: list[str] = []
    warnings: list[str] = []
    out: list[Resolved] = []

    proxies = bundle.proxies.by_id() if bundle.proxies is not None else {}
    for row in bundle.harmonized.rows:
        where = f"{row.indicator_id}/{row.entity_id}/{row.fiscal_year}"
        if row.proxy_of is not None:
            # proxy: valida contra o arquivo de proxies; usa o papel do original só para a conta
            if row.indicator_id not in proxies or row.proxy_of not in roles:
                problems.append(f"{where}: proxy sem definição no arquivo de proxies ou original sem papel")
                continue
        elif row.indicator_id not in known_indicators or row.indicator_id not in roles:
            problems.append(f"{where}: indicador desconhecido no dicionário ou sem papel")
            continue
        if row.entity_id not in known_entities:
            warnings.append(f"{where}: entidade fora do registry de entidades")
        res = Resolved(
            row.indicator_id,
            row.entity_id,
            row.fiscal_year,
            row.status,
            row.derivation,
            unit=row.unit,
            multiplier=row.effective_multiplier,
            flags=list(row.flags),
            rationale=row.rationale,
            category=row.mapped_category,
            numerator_version_ids=tuple(row.numerator_version_ids),
            denominator_version_ids=tuple(row.denominator_version_ids),
            input_version_ids=tuple(row.numerator_version_ids) + tuple(row.denominator_version_ids),
            absence_category=row.absence_category,
            proxy_of=row.proxy_of,
            table_status=row.status,
        )
        res.pilot_use = "proxy" if row.proxy_of is not None else roles[row.indicator_id].pilot_use
        extra = row.model_extra or {}
        if extra.get("year_basis"):
            res.year_basis = str(extra["year_basis"])
        if extra.get("period_label"):
            res.period_label = str(extra["period_label"])
        if row.status != "use":
            res.exclusion_reason = row.exclusion_reason or ("ausente" if row.status == "missing" else "não informado")
            res.exclusion_stage = "harmonized_table"
            out.append(res)
            continue
        missing = [v for v in res.input_version_ids if v not in by_vid]
        stale = [v for v in res.input_version_ids if v in by_vid and not by_vid[v]["is_current"]]
        if missing:
            problems.append(f"{where}: version_id inexistente em Silver: {missing}")
        if stale:
            problems.append(f"{where}: version_id não vigente (superado por nova versão): {stale}")
        if missing or stale:
            continue
        use = "proxy" if row.proxy_of is not None else roles[row.indicator_id].pilot_use
        _resolve_use(res, row, by_vid, bundle, warnings, use)
        out.append(res)

    if problems:
        raise HarmonizedInputError(problems)
    out.sort(key=lambda r: r.key)
    return out, warnings


def _event(r: dict) -> tuple[float | None, str | None, str]:
    if r["value_type"] == "numeric":
        return (_numeric(r), None, r["version_id"])
    if r["value_type"] == "boolean":
        return (None, None if r["value_bool"] is None else ("true" if r["value_bool"] else "false"), r["version_id"])
    return (None, r["value_text"] or r["value_raw"], r["version_id"])


def _resolve_use(
    res: Resolved, row: HarmonizedRow, by_vid: dict, bundle: Bundle, warnings: list[str], pilot_use: str
) -> None:
    cfg = bundle.config
    nums = [by_vid[v] for v in row.numerator_version_ids]
    dens = [by_vid[v] for v in row.denominator_version_ids]
    ins = nums + dens
    # R-3 (B3 v0.2): composição completa sem ninguém na categoria do numerador -> 0%;
    # perímetro, período e fonte vêm do total (denominador)
    ref = nums or dens
    res.input_rows = tuple(ins)
    res.input_natures = tuple(sorted({r["nature"] for r in ins}))
    passthrough = row.derivation == "fixed_map" or (row.derivation == "none" and res.multiplier == 1.0)
    res.nature = ins[0]["nature"] if passthrough else "calculated"
    res.verification = _verification([r["verification_status"] for r in ins])
    res.evidence_class = max((r["evidence_class"] or "E") for r in ins)
    levels = [r["restriction_level"] for r in ins if r["restriction_level"]]
    order = ("open", "conditions", "internal", "restricted")
    res.restriction_level = max(levels, key=lambda x: order.index(x) if x in order else -1) if levels else None
    res.perimeter = ref[0]["perimeter"]
    res.basis = ref[0]["basis"]
    res.period_end = ref[0]["period_end"]
    srcs = sorted({r["source_id"] for r in ref})
    res.source_id = srcs[0]
    for r in ins:
        res.flags.extend(_flags(r))
    if len({r["source_id"] for r in ins}) > 1:
        res.flags.append("cross-source inputs: " + ",".join(sorted({r["source_id"] for r in ins})))
    if "ai_extracted" in res.input_natures and res.verification != "confirmed":
        res.flags.append("ai_extracted not human-verified")

    # ---- elegibilidade (H1.2) -------------------------------------------------------
    v04 = cfg.publication_v04 is not None
    if v04 and any(is_company_estimate(r) for r in ins):
        # V-14: estimativa da própria empresa vale como natureza `estimated` (Silver não muda)
        res.flags.append(COMPANY_ESTIMATE_FLAG)
        res.nature = "estimated"
        # X-05 (auditoria da v0.7): V-14 fica sempre fora, mesmo quando a configuração aceita `estimated`
        return res.exclude("natureza_inelegivel: estimated (estimativa da própria empresa, critério V-14)")
    if any(r["nature"] == "estimated" for r in ins) and "estimated" in cfg.eligibility.natures:
        # X-05: estimativa da plataforma só entra se a linha da tabela declarar o teste de robustez
        if not any(str(f).startswith(ESTIMATE_FLAG_PREFIX) for f in row.flags):
            return res.exclude(
                f"estimativa_sem_marca: linha `use` com insumo `estimated` exige flag "
                f"iniciada por '{ESTIMATE_FLAG_PREFIX}' (teste de robustez declarado)"
            )
    bad_nature = sorted({r["nature"] for r in ins if r["nature"] not in cfg.eligibility.natures})
    if bad_nature:
        return res.exclude(f"natureza_inelegivel: {','.join(bad_nature)}")
    rejected = [
        r["version_id"] for r in ins if r["verification_status"] in cfg.eligibility.exclude_verification_outcomes
    ]
    if rejected:
        warnings.append(
            f"{res.indicator_id}/{res.entity_id}/{res.fiscal_year}: linha inválida — a tabela cita "
            f"insumo(s) com verificação rejeitada: {rejected}"
        )
        return res.exclude("linha_invalida_insumo_rejeitado")
    if any(r["in_conflict"] for r in ins):
        return res.exclude("valor_em_conflito")
    if cfg.eligibility.require_verification and res.verification != "confirmed":
        return res.exclude("verificacao_exigida_ausente")

    # ---- comparabilidade (H6) --------------------------------------------------------
    comp = cfg.comparability
    perims = {r["perimeter"] for r in ins}
    bad_perims = perims & set(comp.exclude_perimeters)
    if v04 and pilot_use == "risk_score" and bad_perims == {"unstated"}:
        # V-1: catálogo de risco (lista de eventos, sem soma nem nota) aceita perímetro não declarado
        res.flags.append(RISK_UNSTATED_FLAG)
        bad_perims = set()
    if bad_perims:
        return res.exclude(f"perimetro_excluido: {','.join(sorted(bad_perims))}")
    if row.derivation == "percent_of_count":
        # contagem por categoria (ex.: FRE 'partial:Liderança|genero=Feminino'): numerador e
        # total são categorias do MESMO recorte; compara-se o recorte (antes de '|')
        stems = {_stem(r["perimeter"]) for r in ins}
        if len(stems) > 1:
            return res.exclude(f"recortes_divergentes_na_contagem: {sorted(stems)}")
        res.perimeter = stems.pop()
    else:
        if len({r["perimeter"] for r in ref}) > 1:
            return res.exclude("perimetros_divergentes_entre_numeradores")
        if dens and {r["perimeter"] for r in dens} != {res.perimeter}:
            return res.exclude("perimetro_numerador_difere_do_denominador")
    # só bases de MEDIÇÃO contam; discriminadores de coleta (count, pct, component:*, ...)
    # são neutros e podem ser somados entre si
    m_bases = {r["basis"] for r in ins if r["basis"] in comp.measurement_bases}
    if len(m_bases) > 1:
        warnings.append(
            f"{res.indicator_id}/{res.entity_id}/{res.fiscal_year}: linha inválida — insumos com "
            f"bases de medição diferentes {sorted(m_bases)}"
        )
        return res.exclude(f"linha_invalida_bases_de_medicao_divergentes: {','.join(sorted(m_bases))}")
    res.measurement_basis = next(iter(m_bases)) if m_bases else None
    by_doc_year = (row.model_extra or {}).get("year_attribution") in (
        "document_reference_year",
        "board_delivery_window",
    )
    # R-6 (denominador médio): numa razão, um denominador instantâneo exatamente um ano antes de
    # outro denominador instantâneo do exercício é a contagem de ABERTURA do exercício
    closing = {
        r["period_end"]
        for r in dens
        if r["period_type"] == "instant" and r["period_end"] is not None and r["period_end"].year == row.fiscal_year
    }
    opening = {_one_year_before(pe) for pe in closing}
    for r in ins:
        pe = r["period_end"]
        if pe is None or r["period_type"] not in ("fiscal_year", "instant"):
            return res.exclude(f"periodo_nao_anual: {r['period_type']}")
        if pe.year != row.fiscal_year and by_doc_year and r["period_type"] == "instant":
            continue  # exercício atribuído pelo ano de referência do documento (flag na linha)
        if row.derivation == "ratio" and r["period_type"] == "instant" and pe in opening and any(r is d for d in dens):
            flag = f"denominador médio: contagem de abertura {pe} e de fechamento {max(closing)}"
            if flag not in res.flags:
                res.flags.append(flag)
            continue
        if pe.year != row.fiscal_year:
            snap = comp.instant_snapshot_attribution
            if (
                snap is not None
                and r["period_type"] == "instant"
                and pe.year == row.fiscal_year + 1
                and pe.month <= snap.max_months_after_fiscal_year_end
            ):
                flag = f"{snap.flag}: data-base {pe} atribuída a {row.fiscal_year}"
                if flag not in res.flags:
                    res.flags.append(flag)
                continue
            return res.exclude(f"exercicio_divergente: period_end {pe} fora de {row.fiscal_year}")
    # R-15: fotografia (instant) do próprio ano com data-base antes de 31/12 (ex.: 30/06 da
    # Viva) é comparada com fotografias de fim de ano: marca de defasagem, sem exclusão
    # (denominadores de razão ficam fora: a defasagem do exercício já é marcada no numerador)
    for r in nums if row.derivation == "ratio" else ins:
        pe = r["period_end"]
        if (
            r["period_type"] == "instant"
            and pe.year == row.fiscal_year
            and (pe.month, pe.day) != (12, 31)
            and not by_doc_year
        ):
            flag = f"fotografia defasada: data-base {pe} ({12 - pe.month} mes(es) antes de 31/12/" f"{row.fiscal_year})"
            if flag not in res.flags:
                res.flags.append(flag)
    # defasagem de exercício só se aplica a exercícios (fiscal_year); saldos/instantâneos
    # (ex.: composição do conselho na data do proxy) ficam no ano do instantâneo
    if ref[0]["period_type"] == "fiscal_year":
        off = _offset_months(res.period_end)
        if off > comp.fiscal_offset_exclude_months:
            return res.exclude(f"exercicio_defasado_excluido: {off} meses")
        if off > comp.fiscal_offset_flag_months:
            res.flags.append(f"exercicio defasado: {off} meses")

    # ---- lista de eventos (risk_score): sem soma nem nota (H5) -------------------------
    if pilot_use == "risk_score" and row.derivation == "none":
        res.events = tuple(sorted((_event(r) for r in nums), key=lambda x: x[2]))
        if len(nums) == 1:
            res.value, res.category = res.events[0][0], row.mapped_category or res.events[0][1]
        return None
    if row.derivation == "none" and len(nums) != 1:
        return res.exclude("derivation_none_com_varios_insumos_fora_de_risk_score")

    # ---- valor ----------------------------------------------------------------------
    if row.derivation == "fixed_map":
        if not row.mapped_category:
            return res.exclude("categoria_mapeada_ausente")
        res.category = row.mapped_category
        res.value = None
        fmap = cfg.normalization.fixed_maps.get(row.indicator_id)
        if res_kind(bundle, row.indicator_id) == "quantitative" and fmap is not None:
            if row.mapped_category not in fmap:
                return res.exclude(f"categoria_sem_mapa_fixo: {row.mapped_category}")
            res.value = float(fmap[row.mapped_category])
            res.value_from_map = True
            res.flags.append(f"valor de mapa fixo: {row.mapped_category} = {fmap[row.mapped_category]:g}")
        return None
    if row.derivation == "none":
        r = nums[0]
        if r["value_type"] == "numeric":
            v = _numeric(r)
            if v is None:
                return res.exclude("valor_sem_normalizacao")
            res.value = v * res.multiplier
            res.unit = row.unit or r["unit_normalized"]
        elif r["value_type"] == "boolean":
            if r["value_bool"] is None:
                return res.exclude("booleano_sem_valor")
            res.category = row.mapped_category or ("true" if r["value_bool"] else "false")
            res.value = None
        else:
            res.category = row.mapped_category or r["value_text"] or r["value_raw"]
            res.value = None
        if res.value is not None and r["currency_normalized"] and not comp.monetary_indicators_comparable:
            return res.exclude("valor_monetario_sem_conversao")
        if res.value is not None and res.multiplier != 1.0:
            return _check_declared_unit(res)
        return None

    if row.numerator_absent_is_zero:
        res.flags.append("composição completa no documento e nenhuma pessoa na categoria do numerador: 0% (R-3)")
    vals_n = [_numeric(r) for r in nums]
    vals_d = [_numeric(r) for r in dens]
    if any(v is None for v in vals_n + vals_d):
        return res.exclude("insumo_nao_numerico_ou_sem_normalizacao")
    # V-1: contagens de pessoas com rótulos diferentes ("conselheiras", "conselheiros",
    # "members"...) são uma única família de unidade (COUNT_UNIT_FAMILY)
    units_n = {r["unit_normalized"] for r in ref}
    if not units_compatible(units_n):
        return res.exclude(f"unidades_divergentes_entre_numeradores: {sorted(map(str, units_n))}")
    units_d = {r["unit_normalized"] for r in dens}
    if dens and not units_compatible(units_d):
        return res.exclude(f"unidades_divergentes_entre_denominadores: {sorted(map(str, units_d))}")
    if len(units_n) > 1 or len(units_d) > 1:
        res.flags.append(
            "unidades de contagem de pessoas com rótulos diferentes tratadas como uma família: "
            + ", ".join(sorted(map(str, units_n | units_d)))
        )
    cur_n = {r["currency_normalized"] for r in ref}
    cur_d = {r["currency_normalized"] for r in dens}
    if len(cur_n) > 1 or len(cur_d) > 1:
        return res.exclude("moedas_divergentes_entre_insumos")
    monetary = next(iter(cur_n)) is not None and (not dens or next(iter(cur_d)) is None)
    if dens and next(iter(cur_n)) and next(iter(cur_d)) and cur_n != cur_d:
        return res.exclude("moedas_divergentes_numerador_denominador")
    if monetary and not comp.monetary_indicators_comparable:
        return res.exclude("valor_monetario_sem_conversao")
    total_n = sum(vals_n)
    if row.derivation == "sum":
        res.value = total_n * res.multiplier
    else:
        total_d = sum(vals_d)
        res.denominator_total = total_d
        if total_d == 0:
            return res.exclude("denominador_zero")
        res.value = total_n / total_d * res.multiplier
    if res.unit is None:
        warnings.append(f"{res.indicator_id}/{res.entity_id}/{res.fiscal_year}: derivação sem unidade declarada")
    return _check_declared_unit(res)


def _check_declared_unit(res: Resolved) -> None:
    """O valor derivado é calculado sobre valores JÁ normalizados; a unidade declarada não
    pode ser uma unidade que a normalização converteria de novo (ex.: kWh -> MWh)."""
    if res.unit is None:
        return None
    p = normalize.plan(res.unit, "units", None)
    if p is not None and p["factor"] != 1.0:
        return res.exclude(f"unidade_declarada_nao_canonica: {res.unit} (use {p['unit_normalized']})")
    return None
