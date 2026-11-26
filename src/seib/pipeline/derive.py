"""Derivações ESG explícitas: uma regra = uma saída (entidade × indicador × período).

Complementa `calculate.py` (razões FIN com pareamento automático) sem alterá-lo. Aqui não há
pareamento automático: cada insumo é apontado pela regra, pela chave natural da observação
(versão vigente no momento do cálculo) ou, excepcionalmente, por `version_id` fixo com
`reason` obrigatório (conflito decidido).

Fórmula: expressão aritmética restrita, analisada com `ast` e avaliada por um intérprete
próprio que só aceita números, nomes declarados (insumos e constantes), `+ - * /`, sinal
unário e parênteses. Nada de `eval`, chamadas, atributos, potências ou comparações.

Saída: observação com a natureza DECLARADA na regra (`calculated` ou `estimated`), versão
com `transformation_id` (kind `calculation`/`estimation`) e `transformation_input` ligando
cada versão-insumo. Insumo ausente, ambíguo, rejeitado ou em conflito não resolvido -> a
regra não calcula e o motivo vai para o relatório; nada é imputado. Somente acréscimo:
mudança de regra ou de insumo gera nova versão (`recalculation`) e preserva a anterior.
"""

from __future__ import annotations

import ast
import json
import math
import re
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from seib.pipeline import ids, normalize, schemas
from seib.pipeline.storage import SilverStore
from seib.pipeline.values import all_versions
from seib.registry.loader import Registry

CONFIG_KIND = "esg_derivations"
CODE_VERSION = "seib.pipeline.derive@1.0.0"
EXTRACTOR_PREFIX = "seib.pipeline.derive"
_NAME_RE = re.compile(r"^[a-z][a-z0-9_]{0,40}$")
_KEY_FIELDS = ("entity_id", "indicator_id", "perimeter", "basis", "period_type", "period_end")


class FormulaError(ValueError):
    pass


# --------------------------------------------------------------------------- fórmula segura

_BINOPS = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/"}


def parse_formula(text: str) -> ast.Expression:
    """Analisa e valida a gramática restrita; levanta FormulaError fora dela."""
    try:
        tree = ast.parse(text, mode="eval")
    except SyntaxError as exc:
        raise FormulaError(f"fórmula inválida: {exc.msg}") from exc

    def check(node: ast.AST) -> None:
        if isinstance(node, ast.Expression):
            check(node.body)
        elif isinstance(node, ast.BinOp) and type(node.op) in _BINOPS:
            check(node.left)
            check(node.right)
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub | ast.UAdd):
            check(node.operand)
        elif isinstance(node, ast.Constant) and type(node.value) in (int, float):
            pass
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            if not _NAME_RE.match(node.id):
                raise FormulaError(f"nome inválido na fórmula: {node.id!r}")
        else:
            raise FormulaError(f"elemento não permitido na fórmula: {type(node).__name__}")

    check(tree)
    return tree


def formula_names(tree: ast.Expression) -> set[str]:
    return {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}


def evaluate(tree: ast.Expression, env: dict[str, float]) -> float:
    """Avalia a árvore já validada. Divisão por zero levanta ZeroDivisionError."""

    def ev(node: ast.AST) -> float:
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.BinOp):
            a, b = ev(node.left), ev(node.right)
            op = type(node.op)
            if op is ast.Add:
                return a + b
            if op is ast.Sub:
                return a - b
            if op is ast.Mult:
                return a * b
            if b == 0:
                raise ZeroDivisionError("divisão por zero")
            return a / b
        if isinstance(node, ast.UnaryOp):
            v = ev(node.operand)
            return -v if isinstance(node.op, ast.USub) else v
        if isinstance(node, ast.Constant):
            return float(node.value)
        if isinstance(node, ast.Name):
            return float(env[node.id])
        raise FormulaError(f"elemento não permitido: {type(node).__name__}")  # inalcançável após parse

    return ev(tree)


def input_roles(tree: ast.Expression) -> dict[str, str]:
    """Papel de cada nome: `denominator` se só aparece à direita de uma divisão (número ímpar de
    divisões), `numerator` se a fórmula tem divisão e o nome só aparece fora de denominador,
    `input` nos demais casos (fórmula linear, ou nome em ambos os lados)."""
    seen: dict[str, set[str]] = {}
    has_div = any(isinstance(n, ast.BinOp) and isinstance(n.op, ast.Div) for n in ast.walk(tree))

    def walk(node: ast.AST, inverted: bool) -> None:
        if isinstance(node, ast.Expression):
            walk(node.body, inverted)
        elif isinstance(node, ast.BinOp):
            walk(node.left, inverted)
            walk(node.right, not inverted if isinstance(node.op, ast.Div) else inverted)
        elif isinstance(node, ast.UnaryOp):
            walk(node.operand, inverted)
        elif isinstance(node, ast.Name):
            seen.setdefault(node.id, set()).add("denominator" if inverted else "numerator")

    walk(tree, False)
    out = {}
    for name, sides in seen.items():
        out[name] = sides.pop() if (has_div and len(sides) == 1) else "input"
    return out


# --------------------------------------------------------------------------- configuração


class InputRef(BaseModel):
    """Aponta UMA observação de Silver: pela chave natural (versão vigente) ou por
    `version_id` fixo com `reason`. Com `version_id`, campos de chave informados viram
    asserções conferidas contra a versão fixada."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    version_id: str | None = None
    reason: str | None = None
    entity_id: str | None = None  # padrão: entidade da saída
    indicator_id: str | None = None
    perimeter: str | None = None
    basis: str | None = None
    period_type: str | None = None
    period_start: date | None = None
    period_end: date | None = None
    source_id: str | None = None
    nature: Literal["reported", "ai_extracted", "calculated", "estimated"] | None = None
    unit: str | None = Field(default=None, description="unidade NORMALIZADA esperada; diverge -> não calcula")

    @model_validator(mode="after")
    def _check(self) -> InputRef:
        if self.version_id is not None:
            if not (self.reason and self.reason.strip()):
                raise ValueError("insumo com version_id fixo exige `reason`")
        else:
            if self.reason is not None:
                raise ValueError("`reason` só se aplica a insumo com version_id fixo")
            missing = [
                k
                for k in ("indicator_id", "perimeter", "basis", "period_type", "period_end")
                if getattr(self, k) is None
            ]
            if missing:
                raise ValueError(f"insumo pela chave natural exige {missing}")
        return self


class Constant(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    value: float
    unit: str
    source: str = Field(min_length=3, description="documento/URL/decisão que sustenta o valor")


class Output(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    entity_id: str
    indicator_id: str
    perimeter: str
    basis: str
    period_type: Literal[ids.PERIOD_TYPES]  # type: ignore[valid-type]
    period_start: date
    period_end: date
    unit: str
    nature: Literal["calculated", "estimated"]
    source_id: str | None = None  # padrão: fonte comum a todos os insumos
    comparability_flags: list[str] = Field(default_factory=list)
    notes: str | None = None

    @model_validator(mode="after")
    def _check(self) -> Output:
        if not ids.PERIMETER_RE.match(self.perimeter):
            raise ValueError(f"perímetro inválido: {self.perimeter!r}")
        if self.period_start > self.period_end:
            raise ValueError("period_start > period_end")
        if self.period_type == "instant" and self.period_start != self.period_end:
            raise ValueError("instant exige period_start = period_end")
        if not self.basis.strip():
            raise ValueError("basis vazio")
        return self


class DerivationRule(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    id: str = Field(min_length=3)
    rule_version: str = Field(pattern=r"^\d+\.\d+\.\d+$")
    enabled: bool = True
    disabled_reason: str | None = None
    description: str
    decided_by: str
    decision_ref: str
    output: Output
    formula: str
    inputs: dict[str, InputRef] = Field(min_length=1)
    constants: dict[str, Constant] = Field(default_factory=dict)

    @field_validator("inputs", "constants")
    @classmethod
    def _names(cls, v: dict) -> dict:
        bad = [k for k in v if not _NAME_RE.match(k)]
        if bad:
            raise ValueError(f"nomes inválidos (use minúsculas, dígitos e _): {bad}")
        return v

    @model_validator(mode="after")
    def _check(self) -> DerivationRule:
        tree = parse_formula(self.formula)
        names = formula_names(tree)
        clash = set(self.inputs) & set(self.constants)
        if clash:
            raise ValueError(f"nome usado como insumo e constante: {sorted(clash)}")
        declared = set(self.inputs) | set(self.constants)
        undeclared = names - declared
        if undeclared:
            raise ValueError(f"fórmula usa nomes não declarados: {sorted(undeclared)}")
        unused = declared - names
        if unused:
            raise ValueError(f"insumos/constantes declarados e não usados na fórmula: {sorted(unused)}")
        if not self.enabled and not (self.disabled_reason and self.disabled_reason.strip()):
            raise ValueError("regra desabilitada exige `disabled_reason`")
        return self

    def output_key(self) -> tuple:
        o = self.output
        return (
            o.entity_id,
            o.indicator_id,
            o.perimeter,
            o.basis,
            o.period_type,
            o.period_start,
            o.period_end,
            o.nature,
        )


class DerivationConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    version: int
    kind: Literal["esg_derivations"]
    description: str | None = None
    rules: list[DerivationRule]

    @model_validator(mode="after")
    def _unique(self) -> DerivationConfig:
        seen_ids: set[str] = set()
        seen_out: dict[tuple, str] = {}
        for r in self.rules:
            if r.id in seen_ids:
                raise ValueError(f"id de regra repetido: {r.id}")
            seen_ids.add(r.id)
            if not r.enabled:
                continue
            k = r.output_key()
            if k in seen_out:
                raise ValueError(f"regras {seen_out[k]} e {r.id} produzem a mesma observação")
            seen_out[k] = r.id
        return self


def is_derivation_config(raw: object) -> bool:
    return isinstance(raw, dict) and raw.get("kind") == CONFIG_KIND


def load_config(path: Path) -> DerivationConfig:
    return DerivationConfig.model_validate(yaml.safe_load(Path(path).read_text(encoding="utf-8")))


# --------------------------------------------------------------------------- execução


@dataclass
class DeriveResult:
    run_id: str
    committed: bool = False
    dry_run: bool = False
    created: list[dict] = field(default_factory=list)
    unchanged: list[dict] = field(default_factory=list)
    skipped: list[dict] = field(default_factory=list)

    def as_dict(self) -> dict:
        return {
            "run_id": self.run_id,
            "dry_run": self.dry_run,
            "committed": self.committed,
            "created": self.created,
            "unchanged": self.unchanged,
            "skipped": self.skipped,
        }


class _Skip(Exception):
    def __init__(self, reason: str, **detail):
        super().__init__(reason)
        self.reason = reason
        self.detail = detail


def _key_desc(name: str, ref: InputRef, entity: str) -> dict:
    if ref.version_id:
        return {"input": name, "version_id": ref.version_id}
    d = {"input": name, "entity_id": ref.entity_id or entity}
    for k in (
        "indicator_id",
        "perimeter",
        "basis",
        "period_type",
        "period_start",
        "period_end",
        "source_id",
        "nature",
        "unit",
    ):
        v = getattr(ref, k)
        if v is not None:
            d[k] = str(v)
    return d


def _matches(row: dict, ref: InputRef, entity: str) -> bool:
    want = {"entity_id": ref.entity_id or entity}
    for k in ("indicator_id", "perimeter", "basis", "period_type", "period_start", "period_end", "source_id", "nature"):
        v = getattr(ref, k)
        if v is not None:
            want[k] = v
    return all(row[k] == v for k, v in want.items())


def _check_value(row: dict, name: str, ref: InputRef, desc: dict) -> None:
    if row["value_type"] != "numeric" or row["value_normalized"] is None:
        raise _Skip("insumo_sem_valor_numerico_normalizado", insumo=desc, version_id=row["version_id"])
    if ref.unit is not None and row["unit_normalized"] != ref.unit:
        raise _Skip(
            "unidade_divergente",
            insumo=desc,
            version_id=row["version_id"],
            unidade_encontrada=row["unit_normalized"],
            unidade_esperada=ref.unit,
        )


DERIVED_NATURES = ("calculated", "estimated")


def _own_output(row: dict, rule_id: str) -> bool:
    return (row["extractor"] or "").startswith(f"{EXTRACTOR_PREFIX}:{rule_id}@")


def _resolve(name: str, ref: InputRef, entity: str, rows: list[dict], by_vid: dict[str, dict], rule_id: str) -> dict:
    """Sem `nature` explícita, a chave natural só casa observações reported/ai_extracted:
    usar um valor derivado como insumo (encadeamento) exige `nature: calculated|estimated`.
    A saída da própria regra nunca é insumo dela mesma."""
    desc = _key_desc(name, ref, entity)
    if ref.version_id:
        row = by_vid.get(ref.version_id)
        if row is None:
            raise _Skip("insumo_fixado_inexistente", insumo=desc)
        if _own_output(row, rule_id):
            raise _Skip("insumo_e_saida_da_propria_regra", insumo=desc)
        if ref.entity_id is not None or any(getattr(ref, k) is not None for k in _KEY_FIELDS[1:]):
            if not _matches(row, ref, entity):
                raise _Skip("insumo_fixado_diverge_da_chave", insumo=desc)
        if not row["is_current"]:
            raise _Skip(
                "insumo_fixado_substituido (versão fixada deixou de ser vigente; decisão precisa ser revista)",
                insumo=desc,
            )
        if row["verification_status"] == "rejected":
            raise _Skip("insumo_rejeitado", insumo=desc)
        _check_value(row, name, ref, desc)
        return row
    found = [
        r
        for r in rows
        if r["is_current"]
        and _matches(r, ref, entity)
        and not _own_output(r, rule_id)
        and (ref.nature is not None or r["nature"] not in DERIVED_NATURES)
    ]
    if not found:
        raise _Skip("insumo_ausente", insumo=desc)
    usable = [r for r in found if r["verification_status"] != "rejected"]
    if not usable:
        raise _Skip("insumo_rejeitado", insumo=desc, version_ids=[r["version_id"] for r in found])
    if any(r["in_conflict"] for r in usable):
        raise _Skip(
            "insumo_em_conflito (use version_id fixo com reason após decisão)",
            insumo=desc,
            version_ids=sorted(r["version_id"] for r in usable),
        )
    if len({r["observation_id"] for r in usable}) > 1 or len(usable) > 1:
        raise _Skip(
            "insumo_ambiguo (mais de uma observação casa; especifique source_id/nature/period_start)",
            insumo=desc,
            candidatos=[
                {
                    "version_id": r["version_id"],
                    "source_id": r["source_id"],
                    "nature": r["nature"],
                    "value": r["value_normalized"],
                }
                for r in usable
            ],
        )
    row = usable[0]
    _check_value(row, name, ref, desc)
    return row


def _flags(rule: DerivationRule, resolved: dict[str, dict]) -> list[str]:
    out = list(dict.fromkeys(rule.output.comparability_flags))
    for name in sorted(resolved):
        for f in json.loads(resolved[name]["comparability_flags"] or "[]"):
            item = f"input {name}: {f}"
            if item not in out:
                out.append(item)
    return out


def _transformation_id(rule: DerivationRule, resolved: dict[str, dict]) -> str:
    spec = rule.model_dump(mode="json", exclude={"description"})
    pairs = sorted((n, r["version_id"]) for n, r in resolved.items())
    return ids.uuid5("derivation", rule.id, rule.rule_version, ids.canonical_json(spec), ids.canonical_json(pairs))


def derive(store: SilverStore, registry: Registry, config: DerivationConfig, *, dry_run: bool = False) -> DeriveResult:
    """Aplica as regras de derivação a observações de Silver e grava os valores derivados, com os insumos usados."""
    run_id = ids.new_run_id("derive")
    result = DeriveResult(run_id=run_id, dry_run=dry_run)
    now = ids.utcnow()
    source_ids = {s.id for s in registry.sources}
    entity_ids = {e.entity_id for e in registry.entities}

    def body() -> None:
        allv = all_versions(store, registry)
        rows = list(allv.iter_rows(named=True))
        by_vid = {r["version_id"]: r for r in rows}
        cur_by_obs = {r["observation_id"]: r for r in rows if r["is_current"]}
        seq_by_obs: dict[str, int] = {}
        for r in rows:
            seq_by_obs[r["observation_id"]] = max(seq_by_obs.get(r["observation_id"], 0), r["version_seq"])
        known_obs = set(store.read("observation")["observation_id"].to_list())
        new_obs, new_ver, new_tr, new_ti = [], [], [], []

        for rule in config.rules:
            o = rule.output
            ctx = {
                "rule": rule.id,
                "rule_version": rule.rule_version,
                "entity_id": o.entity_id,
                "indicator_id": o.indicator_id,
                "period_end": str(o.period_end),
                "nature": o.nature,
            }
            try:
                if not rule.enabled:
                    raise _Skip("regra_desabilitada", motivo=rule.disabled_reason)
                item = registry.indicator_or_metric(o.indicator_id)
                if item is None:
                    raise _Skip("indicador_saida_desconhecido (não está no registry)", indicator_id=o.indicator_id)
                if o.entity_id not in entity_ids:
                    raise _Skip("entidade_saida_desconhecida", entity_id=o.entity_id)
                resolved = {
                    name: _resolve(name, ref, o.entity_id, rows, by_vid, rule.id) for name, ref in rule.inputs.items()
                }
                vids = [r["version_id"] for r in resolved.values()]
                if len(set(vids)) != len(vids):
                    raise _Skip("insumo_duplicado (a mesma versão atende dois nomes)", version_ids=vids)
                src = o.source_id
                if src is None:
                    srcs = {r["source_id"] for r in resolved.values()}
                    if len(srcs) != 1:
                        raise _Skip(
                            "fonte_saida_indefinida (insumos de fontes diferentes; declare output.source_id)",
                            fontes=sorted(srcs),
                        )
                    src = srcs.pop()
                if src not in source_ids:
                    raise _Skip("fonte_saida_desconhecida", source_id=src)
                tree = parse_formula(rule.formula)
                env = {n: r["value_normalized"] for n, r in resolved.items()}
                env.update({n: c.value for n, c in rule.constants.items()})
                try:
                    value = evaluate(tree, env)
                except ZeroDivisionError:
                    raise _Skip("divisao_por_zero", valores=env) from None
                if not math.isfinite(value):
                    raise _Skip("resultado_nao_finito", valores=env)
            except _Skip as s:
                result.skipped.append({**ctx, "reason": s.reason, **s.detail})
                continue

            tid = _transformation_id(rule, resolved)
            oid = ids.observation_key(
                o.entity_id,
                o.perimeter,
                o.indicator_id,
                item.version,
                o.period_type,
                o.period_start,
                o.period_end,
                o.basis,
                o.nature,
                src,
            )
            cur = cur_by_obs.get(oid)
            if cur is not None and cur["transformation_id"] == tid:
                result.unchanged.append(
                    {**ctx, "value": cur["value_num"], "unit": o.unit, "version_id": cur["version_id"]}
                )
                continue
            reason = "original" if cur is None else "recalculation"
            supersedes = None if cur is None else cur["version_id"]
            seq = seq_by_obs.get(oid, 0) + 1
            vfp = ids.sha256_text(
                ids.canonical_json(["numeric", ids.num_key(value), None, None, o.unit, "units", None])
            )
            vid = ids.uuid5("version", oid, vfp, reason, tid, supersedes)
            roles = input_roles(tree)
            if oid not in known_obs:
                new_obs.append(
                    {
                        "observation_id": oid,
                        "entity_id": o.entity_id,
                        "perimeter": o.perimeter,
                        "indicator_id": o.indicator_id,
                        "indicator_version": item.version,
                        "period_type": o.period_type,
                        "period_start": o.period_start,
                        "period_end": o.period_end,
                        "basis": o.basis,
                        "nature": o.nature,
                        "source_id": src,
                        "recorded_at": now,
                        "run_id": run_id,
                    }
                )
                known_obs.add(oid)
            pubs = [r["published_at"] for r in resolved.values() if r["published_at"] is not None]
            new_ver.append(
                {
                    "version_id": vid,
                    "observation_id": oid,
                    "version_seq": seq,
                    "value_type": "numeric",
                    "value_raw": repr(value),
                    "value_num": value,
                    "unit_reported": o.unit,
                    "scale_reported": "units",
                    "currency_reported": None,
                    "published_at": max(pubs) if pubs else None,
                    "collected_at": None,
                    "recorded_at": now,
                    # derivação não é extração: sem documento nem método de extração (contrato §4/§5);
                    # a proveniência está em transformation + transformation_input.
                    "document_id": None,
                    "extraction_method": None,
                    "extractor": f"{EXTRACTOR_PREFIX}:{rule.id}@{rule.rule_version}",
                    "transformation_id": tid,
                    "version_reason": reason,
                    "supersedes_version_id": supersedes,
                    "restriction_level": ids.most_restrictive([r["restriction_level"] for r in resolved.values()]),
                    "comparability_flags": json.dumps(_flags(rule, resolved), ensure_ascii=False),
                    "notes": o.notes,
                    "value_fingerprint": vfp,
                    "run_id": run_id,
                }
            )
            seq_by_obs[oid] = seq
            new_tr.append(
                {
                    "transformation_id": tid,
                    "kind": "calculation" if o.nature == "calculated" else "estimation",
                    "method": f"derivation:{rule.id}",
                    "parameters": json.dumps(
                        {
                            "rule_id": rule.id,
                            "rule_version": rule.rule_version,
                            "formula": rule.formula,
                            "nature": o.nature,
                            "output_unit": o.unit,
                            "decided_by": rule.decided_by,
                            "decision_ref": rule.decision_ref,
                            "value": value,
                            "inputs": {
                                n: {
                                    "version_id": r["version_id"],
                                    "observation_id": r["observation_id"],
                                    "indicator_id": r["indicator_id"],
                                    "perimeter": r["perimeter"],
                                    "basis": r["basis"],
                                    "period_end": str(r["period_end"]),
                                    "source_id": r["source_id"],
                                    "nature": r["nature"],
                                    "value_normalized": r["value_normalized"],
                                    "unit_normalized": r["unit_normalized"],
                                    "role": roles.get(n, "input"),
                                    "pinned": rule.inputs[n].version_id is not None,
                                    "pinned_reason": rule.inputs[n].reason,
                                }
                                for n, r in sorted(resolved.items())
                            },
                            "constants": {n: c.model_dump() for n, c in sorted(rule.constants.items())},
                        },
                        ensure_ascii=False,
                        sort_keys=True,
                        default=str,
                    ),
                    "code_version": CODE_VERSION,
                    "transform_version": rule.rule_version,
                    "run_at": now,
                    "run_id": run_id,
                }
            )
            new_ti += [
                {
                    "transformation_id": tid,
                    "input_version_id": r["version_id"],
                    "role": roles.get(n, "input"),
                    "run_id": run_id,
                }
                for n, r in sorted(resolved.items())
            ]
            result.created.append(
                {
                    **ctx,
                    "value": value,
                    "unit": o.unit,
                    "version_id": vid,
                    "version_reason": reason,
                    "perimeter": o.perimeter,
                    "basis": o.basis,
                    "source_id": src,
                    "inputs": {n: r["version_id"] for n, r in sorted(resolved.items())},
                }
            )

        if dry_run:
            return
        ver_df = schemas.frame("observation_version", new_ver)
        existing_tids = set(store.read("transformation")["transformation_id"].to_list())
        n_tr, n_nv = normalize.build(
            ver_df, store.read("normalized_value"), existing_tids | {t["transformation_id"] for t in new_tr}, run_id
        )
        frames = {
            "observation": schemas.frame("observation", new_obs),
            "observation_version": ver_df,
            "transformation": schemas.frame("transformation", new_tr + n_tr),
            "transformation_input": schemas.frame("transformation_input", new_ti),
            "normalized_value": schemas.frame("normalized_value", n_nv),
        }
        record = store.commit(
            run_id,
            "derive",
            frames,
            summary={
                "created": len(result.created),
                "unchanged": len(result.unchanged),
                "skipped": len(result.skipped),
            },
        )
        result.committed = bool(record["parts"])  # nada novo -> nenhum commit gravado

    if dry_run:
        body()
    else:
        with store.lock():
            body()
    return result
