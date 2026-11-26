"""Insumos do grupo `b3_adjusted` por regra determinística sobre o FRE estruturado (CVM).

Enquanto não houver tabela harmonizada para a B3, o grupo usa SÓ estas regras
(`config/scoring/b3_fre_rules_*.yaml`), aplicadas igualmente a todas as entidades do grupo
(48 companhias + Smart Fit). As regras geram linhas no MESMO formato da tabela harmonizada,
que passam pela mesma resolução (elegibilidade, comparabilidade, conta). As derivações da
B3 não são gravadas em Silver: só existem no resultado do grupo (evita que a mesma
observação calculada da Smart Fit alterne entre a regra B3 e a tabela oficial).

Ausente nunca vira zero: categoria do numerador ausente -> linha `missing`; G07 sem a
observação de separação -> `missing` (nunca "combined").

Semântica das regras v0.2 (`version >= 0.2.0`; reauditoria R-1, R-3, R-13):

* G01/G03/G07 (FRE seção 7): última versão de cada ANO-REF do formulário (em geral entregue
  em abril–maio do ano seguinte, depois da AGO). A linha é identificada por "FRE ano-ref Y"
  (`year_basis = fre_reference_year`; a coluna de ano guarda Y) e pelo rótulo
  `b3_board_label` da configuração; nunca é chamada de exercício. A `board_snapshot_rule`
  (janela por data de entrega) é ignorada, com aviso. S08 (seção 10): ano-ref − 1.
* R-3: órgão com composição completa no FRE (total do denominador > 0) e nenhuma pessoa na
  categoria do numerador -> 0%, não ausente (`numerator_absent_is_zero`).
* R-13: "Sem resposta" fica fora do denominador de G03 e de S08 (padrão para toda regra
  com `category_key: genero`), com marca quando passa de 20% do total.
* Códigos de cargo em G01: numerador = cargos com "Independente" (24, 25, 27); 20
  (Presidente do CA) e 21/22/31/33/34 contam no denominador como não independentes — o FRE
  tem código próprio (24) para presidente independente; suplentes (23, 28, 36) e os códigos
  genéricos 29 ("Outros Conselheiros") e 39 ("Outros Conselheiros / Diretores") ficam fora
  do denominador — não distinguem efetivo de suplente nem conselho de diretoria —, com marca
  e contagem na linha quando aparecem.
"""

from __future__ import annotations

import json
import re
from collections import defaultdict
from datetime import date
from pathlib import Path
from typing import Literal

import polars as pl
from pydantic import BaseModel, ConfigDict, Field, model_validator

from seib.scoring.config import FileId, HarmonizedRow, HarmonizedTable, _read_yaml, _validate, version_tuple


class FreRule(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    derivation: Literal["percent_of_count", "fixed_map"]
    observation_indicator: str
    perimeter_stem: str | None = None
    category_key: str | None = None
    numerator_regex: str | None = None
    denominator_exclude_regex: str | None = None
    flag_if_excluded_share_above: float | None = None
    text_contains: str | None = None
    mapped_category: str | None = None
    unit: str | None = None
    flags: list[str] = Field(default_factory=list)


class PartialPillar(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    pillar: Literal["E", "S", "G"]
    label: str
    indicators: list[str]


class YearAttribution(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    instant_max_months_after_year_end: int = Field(ge=0, le=12)
    pick: Literal["latest_period_end"]


class CrossCheck(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    observation_indicator: str
    perimeter_stems: list[str]
    category_key: str


DATA_ONLY_METHODS = (
    "share_of_counts",
    "sum_of_counts",
    "mean_years_since_category_date",
    "value",
    "share_of_fields",
    "category",
    "share_of_answers",
)


class DataOnlyRule(BaseModel):
    """v0.3: indicador/proxy/contexto EXIBIDO por entidade e ano, sem nota nem agregado."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    kind: Literal["indicator", "proxy", "context"]
    name: str = Field(min_length=3)
    of_indicator: str | None = None
    method: Literal[DATA_ONLY_METHODS]  # type: ignore[valid-type]
    source_id: str | None = None  # padrão: source_id do arquivo
    observation_indicator: str
    perimeter_stems: list[str] = Field(min_length=1)
    category_key: str | None = None
    numerator_regex: str | None = None
    denominator_exclude_regex: str | None = None
    denominator_regex: str | None = None  # share_of_answers
    flag_if_excluded_share_above: float | None = None
    numerator_fields: list[str] = Field(default_factory=list)  # share_of_fields
    denominator_field: str | None = None
    zero_is_missing: bool = False
    cross_check: CrossCheck | None = None
    year_basis: Literal["fre_reference_year", "fre_reference_year_minus_1", "period_end_year"]
    unit: str
    direction: Literal["none"] = "none"  # sem direção defensável: só dado (nunca nota)
    dictionary_direction: str | None = None
    source_table: str
    rule_note: str
    flags: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def _shape(self) -> DataOnlyRule:
        m = self.method
        if (
            m
            in (
                "share_of_counts",
                "sum_of_counts",
                "mean_years_since_category_date",
                "share_of_fields",
                "share_of_answers",
            )
            and not self.category_key
        ):
            raise ValueError(f"{m} exige category_key")
        if m in ("share_of_counts", "share_of_answers") and not self.numerator_regex:
            raise ValueError(f"{m} exige numerator_regex")
        if m == "share_of_answers" and not self.denominator_regex:
            raise ValueError("share_of_answers exige denominator_regex")
        if m == "share_of_fields" and not (self.numerator_fields and self.denominator_field):
            raise ValueError("share_of_fields exige numerator_fields e denominator_field")
        if m in ("value", "category") and len(self.perimeter_stems) != 1:
            raise ValueError(f"{m} exige exatamente um perímetro (exato)")
        if self.kind == "proxy" and not self.of_indicator:
            raise ValueError("proxy exige of_indicator")
        return self


class B3Rules(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    version: str
    status: Literal["preliminary"]
    group: str
    source_id: str
    basis: str
    year_attribution: YearAttribution
    partial_pillar: PartialPillar
    rules: dict[str, FreRule]
    # v0.3 (Ciclo 2.1): exibidos sem nota; ausente na v0.2 -> comportamento da v0.2 inalterado
    data_only: dict[str, DataOnlyRule] = Field(default_factory=dict)
    # v0.4 (motor 0.12.0): G01 e G03 do mesmo conselho. Quando o total da tabela de gênero (7.1D) difere do total
    # da lista de membros (7.3) no mesmo ano-ref, usa a 7.1D do ano-ref seguinte se ela tiver o mesmo total; se
    # não, G03 fica fora (sem valor) para a entidade-ano. Ausente/false = comportamento da v0.3.
    single_board_date: bool = False

    @model_validator(mode="after")
    def _ids(self) -> B3Rules:
        clash = sorted(set(self.data_only) & set(self.rules))
        if clash:
            raise ValueError(f"indicador em `rules` e em `data_only` ao mesmo tempo: {clash}")
        for k, r in self.data_only.items():
            if r.kind == "proxy" and not re.match(r"^PX-[A-Z]\d{2}-[A-Z0-9]+$", k):
                raise ValueError(f"{k}: proxy deve ter id PX-<indicador>-<sufixo>")
            if r.kind == "proxy" and not k.startswith(f"PX-{r.of_indicator}-"):
                raise ValueError(f"{k}: id não corresponde a of_indicator {r.of_indicator}")
            if r.kind == "context" and not k.startswith("CTX-"):
                raise ValueError(f"{k}: contexto deve ter id CTX-...")
            if r.kind == "indicator" and not re.match(r"^[ESG]\d{2}$", k):
                raise ValueError(f"{k}: indicador do dicionário deve ter id E/S/G + 2 dígitos")
        return self


def load_rules(path: Path) -> tuple[B3Rules, FileId]:
    doc, sha = _read_yaml(path)
    rules = _validate(B3Rules, doc, path)
    return rules, FileId(Path(path).as_posix(), rules.version, sha)


def comparison_year(pe: date, period_type: str, max_months: int) -> tuple[int, str | None]:
    if period_type == "instant" and pe.month <= max_months and not (pe.month == 12 and pe.day == 31):
        return pe.year - 1, f"data-base posterior ao exercício: {pe} atribuída a {pe.year - 1}"
    return pe.year, None


_DELIVERY_RE = re.compile(r"recebida em (\d{4})-(\d{2})-(\d{2})")
BOARD_INDICATORS = ("G01", "G03", "G07")  # FRE seção 7 (administradores)


def delivery_date(r: dict) -> date | None:
    """Data de entrega da versão do FRE ('... recebida em AAAA-MM-DD' na flag do importador)."""
    try:
        flags = json.loads(r.get("comparability_flags") or "[]")
    except ValueError:
        return None
    for f in flags:
        m = _DELIVERY_RE.search(str(f))
        if m:
            return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    return None


def board_year(d: date, max_months: int) -> int:
    """Exercício Y cuja janela (30/jun de Y, 31/12/Y + max_months] contém a entrega d."""
    return d.year - 1 if d.month <= max_months else d.year


_FLAG_RE = re.compile(r"FRE ano-ref (\d{4}) vers[aã]o (\d+)")
_FILE_RE = re.compile(r"fre_cia_aberta_[A-Za-z0-9_]+?_(\d{4})\.csv")


def fre_reference(r: dict) -> tuple[int | None, int | None]:
    """(ano de referência do FRE, versão) lidos dos metadados da observação: flag do importador
    ('FRE ano-ref Y versão N ...') ou nome do arquivo no `table_ref`. None se ilegível."""
    try:
        flags = json.loads(r.get("comparability_flags") or "[]")
    except ValueError:
        flags = []
    for f in flags:
        m = _FLAG_RE.search(str(f))
        if m:
            return int(m.group(1)), int(m.group(2))
    m = _FILE_RE.search(r.get("evidence_location") or "")
    return (int(m.group(1)), None) if m else (None, None)


GENDER_NO_ANSWER_REGEX = "^Sem resposta$"  # R-13 (v0.2): fora do denominador de gênero
GENDER_NO_ANSWER_FLAG_SHARE = 0.20
GENERIC_CODES_RE = re.compile(r"^(29|39) ")  # códigos genéricos excluídos de G01 (marca)


def is_v02(rules: B3Rules) -> bool:
    return version_tuple(rules.version) >= (0, 2)


def build_rows(
    rules: B3Rules, entities: list[str], allv: pl.DataFrame, board_rule=None, board_label: str | None = None
) -> tuple[list[HarmonizedRow], list[str]]:
    usable = allv.filter(
        pl.col("is_current")
        & (pl.col("verification_status") != "rejected")
        & ~pl.col("in_conflict")
        & (pl.col("source_id") == rules.source_id)
        & (pl.col("basis") == rules.basis)
        & pl.col("entity_id").is_in(entities)
    )
    rows: dict[tuple, HarmonizedRow] = {}
    notes: list[str] = []
    years_by_ind: dict[str, set[int]] = defaultdict(set)
    g01_size: dict[tuple[str, int], float] = {}  # v0.4: total de membros usado no G01 (regras em ordem: G01 < G03)
    v02 = is_v02(rules)
    if v02 and board_rule is not None:
        notes.append(
            f"regras B3 {rules.version}: board_snapshot_rule da configuração ignorada — G01/G03/G07 pela "
            "última versão de cada ano-ref do FRE (R-1, opção a)"
        )
        board_rule = None
    label = board_label or "composição do conselho na última versão do FRE do ano-ref"
    for ind, rule in sorted(rules.rules.items()):
        sub = [r for r in usable.filter(pl.col("indicator_id") == rule.observation_indicator).iter_rows(named=True)]
        for ent in entities:
            mine = [r for r in sub if r["entity_id"] == ent]
            if rule.derivation == "fixed_map":
                mine = [r for r in mine if rule.text_contains and rule.text_contains in (r["value_text"] or "")]
                snaps = {r["period_end"]: [r] for r in mine}
            else:
                prefix = f"{rule.perimeter_stem}|{rule.category_key}="
                mine = [r for r in mine if r["perimeter"].startswith(prefix)]
                snaps = defaultdict(list)
                for r in mine:
                    snaps[r["period_end"]].append(r)
            # Exercício = ANO DE REFERÊNCIA do FRE − 1 (convenção do importador: FRE ano-ref Y
            # retrata o exercício Y−1); versão mais recente do mesmo ano-ref substitui as anteriores.
            # Sem metadado legível: regra da data-base (H6.3b), com aviso explícito.
            by_year: dict[int, list[tuple[tuple, date, list[dict], str | None, bool]]] = defaultdict(list)
            for pe, rs in snaps.items():
                if v02 and ind in BOARD_INDICATORS:
                    ref, ver = fre_reference(rs[0])
                    if ref is None:
                        notes.append(f"{ind}/{ent}/{pe}: ano-ref do FRE ilegível — sem valor")
                        continue
                    d = delivery_date(rs[0])
                    flag = f"FRE ano-ref {ref} (versão {ver}" + (f", recebida em {d}" if d else "") + f") — {label}"
                    by_year[ref].append(((ver or 0, pe), pe, rs, flag, True))
                    continue
                if board_rule is not None and ind in BOARD_INDICATORS:
                    # B-1: composição de administradores retrata a data da versão; vale para Y a
                    # versão mais recente entregue na janela (30/jun de Y, 31/12/Y + N meses]
                    d = delivery_date(rs[0])
                    if d is None:
                        notes.append(f"{ind}/{ent}/{pe}: data de entrega do FRE indisponível — sem valor")
                        continue
                    y = board_year(d, board_rule.max_months_after_fiscal_year_end)
                    flag = f"composição do conselho: versão do FRE entregue em {d}, atribuída a {y} (B-1)"
                    by_year[y].append(((d, pe), pe, rs, flag, True))
                    continue
                ref, ver = fre_reference(rs[0])
                if ref is not None:
                    y, flag, by_ref = (
                        ref - 1,
                        f"exercício {ref - 1} pelo ano de referência do FRE ({ref}, versão {ver})",
                        True,
                    )
                else:
                    y, flag = comparison_year(
                        pe, rs[0]["period_type"], rules.year_attribution.instant_max_months_after_year_end
                    )
                    flag = (
                        flag + "; " if flag else ""
                    ) + "ANO DE REFERÊNCIA DO FRE ILEGÍVEL: regra da data-base aplicada"
                    by_ref = False
                    notes.append(f"{ind}/{ent}/{pe}: ano de referência do FRE ilegível; usada a data-base")
                by_year[y].append(((ver or 0, pe), pe, rs, flag, by_ref))
            for y, cands in by_year.items():
                cands.sort(key=lambda c: c[0])
                _, pe, rs, flag, by_ref = cands[-1]
                flags = list(rule.flags) + [f"regra B3 {rules.version}: {ind} a partir do FRE estruturado"]
                if flag:
                    flags.append(flag)
                if len(cands) > 1:
                    flags.append(f"{len(cands)} versões/fotografias no exercício; usada a mais recente ({pe})")
                years_by_ind[ind].add(y)
                base = {"indicator_id": ind, "entity_id": ent, "fiscal_year": y, "unit": rule.unit}
                if by_ref:
                    base["year_attribution"] = "document_reference_year"
                if v02 and ind in BOARD_INDICATORS:
                    base["year_basis"] = "fre_reference_year"
                    base["period_label"] = flag
                elif v02 and by_ref:
                    base["period_label"] = flag
                if rule.derivation == "fixed_map":
                    rows[(ind, ent, y)] = HarmonizedRow(
                        **base,
                        status="use",
                        derivation="fixed_map",
                        numerator_version_ids=[rs[0]["version_id"]],
                        mapped_category=rule.mapped_category,
                        flags=flags,
                        rationale="regra B3: texto do FRE indica separação",
                    )
                    continue
                prefix = f"{rule.perimeter_stem}|{rule.category_key}="
                if rules.single_board_date and ind == "G03" and (ent, y) in g01_size:
                    size = g01_size[(ent, y)]
                    own = sum(r["value_normalized"] or 0.0 for r in rs)
                    if own != size:
                        nxt = sorted(by_year.get(y + 1, []), key=lambda c: c[0])
                        alt = nxt[-1] if nxt else None
                        alt_total = sum(r["value_normalized"] or 0.0 for r in alt[2]) if alt else None
                        if alt is not None and alt_total == size:
                            rs = alt[2]
                            flags.append(
                                f"DATA ÚNICA (regras B3 {rules.version}): tabela de gênero do {alt[3]}, com o "
                                f"mesmo total de {size:g} membros da lista do item 7.3 usada no G01; a tabela "
                                f"do ano-ref {y} tinha {own:g}"
                            )
                        else:
                            rows[(ind, ent, y)] = HarmonizedRow(
                                **base,
                                status="exclude",
                                flags=flags
                                + [
                                    f"DATA ÚNICA (regras B3 {rules.version}): tabela de gênero com {own:g} membros e lista "
                                    f"do item 7.3 com {size:g}; ano-ref seguinte "
                                    + ("sem tabela" if alt is None else f"com {alt_total:g}")
                                ],
                                exclusion_reason="G03 e G01 não retratam o mesmo conselho (datas diferentes)",
                            )
                            continue
                cat = {r["version_id"]: r["perimeter"][len(prefix) :] for r in rs}
                num = sorted(v for v, c in cat.items() if re.search(rule.numerator_regex or "$^", c))
                excl_rx = rule.denominator_exclude_regex
                share = rule.flag_if_excluded_share_above
                if v02 and rule.category_key == "genero":
                    excl_rx = excl_rx or GENDER_NO_ANSWER_REGEX
                    share = share if share is not None else GENDER_NO_ANSWER_FLAG_SHARE
                excl = re.compile(excl_rx) if excl_rx else None
                den = sorted(v for v, c in cat.items() if not (excl and excl.search(c)))
                vals0 = {r["version_id"]: r["value_normalized"] for r in rs}
                if ind == "G01":
                    g01_size[(ent, y)] = sum(vals0[v] or 0.0 for v in den)
                if v02 and ind == "G01":
                    gen = [c for c in cat.values() if GENERIC_CODES_RE.search(c)]
                    if gen:
                        flags.append(f"códigos genéricos 29/39 fora do denominador: {len(gen)} categoria(s)")
                if not num:
                    den_total = sum(vals0[v] or 0.0 for v in den)
                    if v02 and den and den_total > 0:
                        rows[(ind, ent, y)] = HarmonizedRow(
                            **base,
                            status="use",
                            derivation="percent_of_count",
                            numerator_version_ids=[],
                            denominator_version_ids=den,
                            multiplier=100.0,
                            flags=flags,
                            numerator_absent_is_zero=True,
                            rationale="regra B3 v0.2 (R-3): composição completa, "
                            "nenhuma pessoa na categoria do numerador",
                        )
                        continue
                    rows[(ind, ent, y)] = HarmonizedRow(
                        **base, status="missing", flags=flags, exclusion_reason="categoria do numerador ausente no FRE"
                    )
                    continue
                if excl is not None and share is not None:
                    vals = {r["version_id"]: r["value_normalized"] or 0.0 for r in rs}
                    tot = sum(vals.values())
                    ex = sum(vals[v] for v, c in cat.items() if excl.search(c))
                    if tot > 0 and ex / tot > share:
                        flags.append(f"'Sem resposta' = {ex / tot:.0%} do total (> " f"{share:.0%}): ENTIDADE MARCADA")
                rows[(ind, ent, y)] = HarmonizedRow(
                    **base,
                    status="use",
                    derivation="percent_of_count",
                    numerator_version_ids=num,
                    denominator_version_ids=den,
                    multiplier=100.0,
                    flags=flags,
                    rationale="regra B3: contagens por categoria do FRE",
                )
    for ind, years in years_by_ind.items():
        for ent in entities:
            for y in years:
                if (ind, ent, y) not in rows:
                    extra = (
                        {"year_basis": "fre_reference_year", "period_label": f"FRE ano-ref {y} — {label}"}
                        if v02 and ind in BOARD_INDICATORS
                        else {}
                    )
                    rows[(ind, ent, y)] = HarmonizedRow(
                        **extra,
                        indicator_id=ind,
                        entity_id=ent,
                        fiscal_year=y,
                        status="missing",
                        exclusion_reason=(
                            "sem observação de separação no FRE (não inferido 'combined')"
                            if rules.rules[ind].derivation == "fixed_map"
                            else "sem dado no FRE estruturado para o exercício"
                        ),
                    )
    out = [rows[k] for k in sorted(rows)]
    return out, notes


def as_table(rules: B3Rules, rows: list[HarmonizedRow]) -> HarmonizedTable:
    return HarmonizedTable(version=f"b3-fre-rules-{rules.version}", status="preliminary", rows=rows)


# ============================================================================ v0.3: só dados
DATA_ONLY_STATE = "data_only_no_score"
IN_PROGRESS_STATE = "in_progress_not_published"
ORDER_NOTE = (
    "ordem DESCRITIVA do maior para o menor valor (1 = maior); não é posição de desempenho: "
    "indicador sem direção, sem nota"
)
DAYS_PER_YEAR = 365.25


def _num(r: dict) -> float | None:
    v = r.get("value_normalized")
    if v is None:
        v = r.get("value_num")
    return None if v is None else float(v)


def _text(r: dict) -> str | None:
    return r.get("value_text") or r.get("value_raw")


def _year_and_version(r: dict, basis: str) -> tuple[int | None, tuple, str]:
    """(ano, chave de versão — maior = mais recente —, rótulo) de uma observação."""
    if basis == "period_end_year":
        pe = r["period_end"]
        pub = r.get("published_at") or date.min
        return pe.year, (pub, pe, r.get("document_id") or ""), f"Exercício {pe.year}"
    ref, ver = fre_reference(r)
    if ref is None:
        return None, (), ""
    d = delivery_date(r)
    vtxt = f"versão {ver}" + (f", recebida em {d}" if d else "")
    if basis == "fre_reference_year":
        return ref, (ver or 0, r["period_end"]), f"FRE ano-ref {ref} ({vtxt})"
    return ref - 1, (ver or 0, r["period_end"]), f"Exercício {ref - 1} pelo FRE ano-ref {ref} ({vtxt})"


def _select(rule: DataOnlyRule, rows: list[dict]) -> list[dict]:
    if rule.method in ("value", "category"):
        return [r for r in rows if r["perimeter"] == rule.perimeter_stems[0]]
    stems = tuple(f"{s}|{rule.category_key}=" for s in rule.perimeter_stems)
    return [r for r in rows if r["perimeter"].startswith(stems)]


def _cat(r: dict, key: str) -> str:
    return r["perimeter"].split(f"|{key}=", 1)[1]


def _compute(rule: DataOnlyRule, rs: list[dict]) -> dict:
    """Valor de uma entidade-ano a partir das observações da versão escolhida."""
    m = rule.method
    out: dict = {
        "flags": [],
        "value_num": None,
        "value_text": None,
        "numerator": None,
        "denominator": None,
        "reason": None,
    }
    if m == "category":
        if len(rs) != 1:
            out["reason"] = f"{len(rs)} observações para o item (esperada 1)"
            return out
        out["value_text"] = _text(rs[0])
        return out
    if m == "value":
        if len(rs) != 1:
            out["reason"] = f"{len(rs)} observações para o campo (esperada 1)"
            return out
        v = _num(rs[0])
        if v is None:
            out["reason"] = "valor não numérico ou sem normalização"
        elif v == 0 and rule.zero_is_missing:
            out["reason"] = "zero declarado tratado como ausente (regra do indicador)"
        else:
            out["value_num"] = v
        return out
    key = rule.category_key or ""
    if m == "share_of_answers":
        cnt: dict[str, int] = defaultdict(int)
        for r in rs:
            cnt[_text(r) or ""] += 1
        num = sum(n for a, n in cnt.items() if re.search(rule.numerator_regex or "$^", a))
        den = sum(n for a, n in cnt.items() if re.search(rule.denominator_regex or "$^", a))
        out["flags"].append("respostas: " + "; ".join(f"{a}={n}" for a, n in sorted(cnt.items())))
        out["numerator"], out["denominator"] = float(num), float(den)
        if den == 0:
            out["reason"] = "nenhuma prática aplicável respondida"
        else:
            out["value_num"] = 100.0 * num / den
        return out
    # pares (categoria, valor) por PERÍMETRO: recortes diferentes (ex.: Liderança e Não-liderança)
    # têm as mesmas categorias e são somados, nunca sobrescritos
    perims = [r["perimeter"] for r in rs]
    if len(perims) != len(set(perims)):
        out["reason"] = "perímetro repetido na mesma versão"
        return out
    pairs = [(_cat(r, key), _num(r)) for r in rs]
    if any(v is None for _, v in pairs):
        out["reason"] = "contagem não numérica ou sem normalização"
        return out
    vals: dict[str, float] = defaultdict(float)
    for c, v in pairs:
        vals[c] += v
    if m == "share_of_fields":
        missing = [f for f in [*rule.numerator_fields, rule.denominator_field] if f not in vals]
        if missing:
            out["reason"] = f"campo(s) ausente(s) no documento: {', '.join(missing)}"
            return out
        num = sum(vals[f] for f in rule.numerator_fields)
        den = vals[rule.denominator_field]
        out["numerator"], out["denominator"] = num, den
        if den == 0:
            out["reason"] = "total do órgão = 0 (sem remuneração declarada)"
        else:
            out["value_num"] = 100.0 * num / den
        return out
    if m == "sum_of_counts":
        tot = sum(vals.values())
        out["denominator"] = tot
        if tot == 0 and rule.zero_is_missing:
            out["reason"] = "todas as contagens zeradas no documento (não preenchido ou sem empregados próprios)"
        else:
            out["value_num"] = tot
        return out
    if m == "mean_years_since_category_date":
        pe = {r["period_end"] for r in rs}
        if len(pe) != 1:
            out["reason"] = "datas de referência divergentes na mesma versão"
            return out
        ref_d = pe.pop()
        acc = w = 0.0
        unknown = 0.0
        for c, n in vals.items():
            try:
                d0 = date.fromisoformat(c)
            except ValueError:
                unknown += n
                continue
            acc += n * (ref_d - d0).days / DAYS_PER_YEAR
            w += n
        if unknown:
            out["flags"].append(f"{unknown:g} conselheiro(s) sem data de início do primeiro mandato: fora da média")
        out["numerator"], out["denominator"] = acc, w
        if w == 0:
            out["reason"] = "nenhum conselheiro efetivo com data de início do primeiro mandato"
        else:
            out["value_num"] = acc / w
            out["flags"].append(f"data de referência = entrega da versão ({ref_d}); n = {w:g}")
        return out
    # share_of_counts
    excl = re.compile(rule.denominator_exclude_regex) if rule.denominator_exclude_regex else None
    tot = sum(vals.values())
    ex = sum(v for c, v in vals.items() if excl and excl.search(c))
    num = sum(v for c, v in vals.items() if re.search(rule.numerator_regex or "$^", c))
    den = tot - ex
    out["numerator"], out["denominator"] = num, den
    if den <= 0:
        out["reason"] = "total do recorte = 0 no documento (ou só 'Sem resposta')"
        return out
    out["value_num"] = 100.0 * num / den
    if rule.flag_if_excluded_share_above is not None and tot > 0 and ex / tot > rule.flag_if_excluded_share_above:
        out["flags"].append(
            f"'Sem resposta' = {ex / tot:.0%} do total (> {rule.flag_if_excluded_share_above:.0%}): " "ENTIDADE MARCADA"
        )
    return out


def build_data_only(
    rules: B3Rules, entities: list[str], allv: pl.DataFrame, last_closed_year: int | None = None
) -> tuple[list[dict], list[str]]:
    """Linhas da tabela `b3_indicator_values` (v0.3): valor por entidade e ano, sem nota.

    Mesma filtragem de `build_rows` (vigente, não rejeitada, fora de conflito, base `na`); fonte
    da regra (ou do arquivo). Em cada ano, a versão mais recente (`_year_and_version`). Entidade do
    grupo sem valor num ano em que alguma tem valor -> linha `missing` com o motivo (nunca zero).
    Estatísticas descritivas (n, mediana, mín., máx., ordem descritiva) só para anos encerrados."""
    out: list[dict] = []
    notes: list[str] = []
    if not rules.data_only:
        return out, notes
    base = allv.filter(
        pl.col("is_current")
        & (pl.col("verification_status") != "rejected")
        & ~pl.col("in_conflict")
        & (pl.col("basis") == rules.basis)
        & pl.col("entity_id").is_in(entities)
    )
    ents = set(entities)
    for ind, rule in sorted(rules.data_only.items()):
        src = rule.source_id or rules.source_id
        cand = _select(
            rule,
            list(
                base.filter(
                    (pl.col("source_id") == src) & (pl.col("indicator_id") == rule.observation_indicator)
                ).iter_rows(named=True)
            ),
        )
        cross = None
        if rule.cross_check is not None:
            cc = rule.cross_check
            cross = DataOnlyRule(
                kind="context",
                name="cross-check",
                method="sum_of_counts",
                source_id=src,
                observation_indicator=cc.observation_indicator,
                perimeter_stems=cc.perimeter_stems,
                category_key=cc.category_key,
                year_basis=rule.year_basis,
                unit="-",
                source_table="-",
                rule_note="-",
            )
            cross_rows = _select(
                cross,
                list(
                    base.filter(
                        (pl.col("source_id") == src) & (pl.col("indicator_id") == cc.observation_indicator)
                    ).iter_rows(named=True)
                ),
            )
        by_ey: dict[tuple[str, int], dict[tuple, list[dict]]] = defaultdict(lambda: defaultdict(list))
        labels: dict[tuple, str] = {}
        for r in cand:
            y, vkey, lab = _year_and_version(r, rule.year_basis)
            if y is None:
                notes.append(f"{ind}/{r['entity_id']}/{r['period_end']}: ano-ref do FRE ilegível — sem valor")
                continue
            by_ey[(r["entity_id"], y)][vkey].append(r)
            labels[(r["entity_id"], y, vkey)] = lab
        years = sorted({y for (_, y) in by_ey})
        rows_ind: list[dict] = []
        for y in years:
            for e in sorted(ents):
                row = {
                    "group_id": rules.group,
                    "indicator_id": ind,
                    "kind": rule.kind,
                    "of_indicator": rule.of_indicator or (ind if rule.kind == "indicator" else None),
                    "name": rule.name,
                    "entity_id": e,
                    "fiscal_year": y,
                    "year_basis": rule.year_basis,
                    "unit": rule.unit,
                    "direction": rule.direction,
                    "method": rule.method,
                    "source_table": rule.source_table,
                    "rule_note": rule.rule_note,
                    "rules_version": rules.version,
                }
                versions = by_ey.get((e, y))
                if not versions:
                    row.update(
                        status="missing",
                        period_label=None,
                        value_num=None,
                        value_text=None,
                        numerator=None,
                        denominator=None,
                        input_version_ids=None,
                        flags=None,
                        exclusion_reason="sem observação no ano para esta entidade (ausente; não é zero)",
                    )
                    rows_ind.append(row)
                    continue
                vkey = max(versions)
                rs = versions[vkey]
                res = _compute(rule, rs)
                flags = list(rule.flags) + res["flags"]
                if len(versions) > 1:
                    flags.append(f"{len(versions)} versões no ano; usada a mais recente")
                if cross is not None and res["value_num"] is not None:
                    alt = [x for x in cross_rows if x["entity_id"] == e]
                    alt_v = defaultdict(list)
                    for x in alt:
                        yy, kk, _ = _year_and_version(x, rule.year_basis)
                        if yy == y:
                            alt_v[kk].append(x)
                    if alt_v:
                        tot = _compute(cross, alt_v[max(alt_v)])["value_num"]
                        if tot is not None and abs(tot - res["value_num"]) > 1e-9:
                            flags.append(
                                f"total diverge entre tabelas da mesma seção: {res['value_num']:g} "
                                f"({rule.observation_indicator}) × {tot:g} ({rule.cross_check.observation_indicator})"
                            )
                row.update(
                    status="value" if res["reason"] is None else "missing",
                    period_label=labels[(e, y, vkey)],
                    value_num=res["value_num"],
                    value_text=res["value_text"],
                    numerator=res["numerator"],
                    denominator=res["denominator"],
                    input_version_ids=",".join(sorted(r["version_id"] for r in rs)),
                    flags=" | ".join(flags) or None,
                    exclusion_reason=res["reason"],
                )
                rows_ind.append(row)
        # estatísticas descritivas por ano (só anos encerrados; nunca nota)
        for y in years:
            yr = [r for r in rows_ind if r["fiscal_year"] == y]
            closed = last_closed_year is None or y <= last_closed_year
            vals = sorted(
                (r["value_num"], r["entity_id"]) for r in yr if r["status"] == "value" and r["value_num"] is not None
            )
            texts = defaultdict(int)
            for r in yr:
                if r["status"] == "value" and r["value_text"] is not None:
                    texts[r["value_text"]] += 1
            n = len(vals) + sum(texts.values())
            med = mn = mx = None
            if vals:
                xs = [v for v, _ in vals]
                k = len(xs)
                med = xs[k // 2] if k % 2 else (xs[k // 2 - 1] + xs[k // 2]) / 2
                mn, mx = xs[0], xs[-1]
            for r in yr:
                r["n_with_value"] = n
                r["n_entities"] = len(ents)
                r["publication_state"] = DATA_ONLY_STATE if closed else IN_PROGRESS_STATE
                r["group_median"] = med if closed else None
                r["group_min"] = mn if closed else None
                r["group_max"] = mx if closed else None
                r["group_distribution"] = (
                    "; ".join(f"{a}: {c}" for a, c in sorted(texts.items())) if texts and closed else None
                )
                if closed and r["status"] == "value" and r["value_num"] is not None:
                    r["order_desc"] = 1 + sum(1 for v, _ in vals if round(v, 9) > round(r["value_num"], 9))
                    r["order_note"] = ORDER_NOTE
                else:
                    r["order_desc"] = None
                    r["order_note"] = None
        out.extend(rows_ind)
    return out, notes


DATA_ONLY_SCHEMA = {
    "group_id": pl.String,
    "indicator_id": pl.String,
    "kind": pl.String,
    "of_indicator": pl.String,
    "name": pl.String,
    "entity_id": pl.String,
    "fiscal_year": pl.Int64,
    "year_basis": pl.String,
    "period_label": pl.String,
    "status": pl.String,
    "value_num": pl.Float64,
    "value_text": pl.String,
    "unit": pl.String,
    "direction": pl.String,
    "publication_state": pl.String,
    "n_with_value": pl.Int64,
    "n_entities": pl.Int64,
    "group_median": pl.Float64,
    "group_min": pl.Float64,
    "group_max": pl.Float64,
    "group_distribution": pl.String,
    "order_desc": pl.Int64,
    "order_note": pl.String,
    "numerator": pl.Float64,
    "denominator": pl.Float64,
    "method": pl.String,
    "input_version_ids": pl.String,
    "flags": pl.String,
    "exclusion_reason": pl.String,
    "source_table": pl.String,
    "rule_note": pl.String,
    "rules_version": pl.String,
}
