"""Análise contrafactual de alavancas (ADR-0010).

Responde "quanto a nota ESG da empresa focal mudaria se ela adotasse, isolada ou conjuntamente, as práticas
declaradas no arquivo de alavancas". O resultado é HIPOTÉTICO: não é previsão, não é saída oficial e nunca
altera `rankings.csv`, `pillar_scores.csv` nem nenhum outro arquivo do motor.

Não há lógica de nota aqui. Cada cenário é uma `Variant` do motor v0.3 (troca de valor de célula quantitativa
e/ou de nível de rubrica) avaliada por `engine_v03.evaluate_year`, a mesma função da nota oficial e da
sensibilidade: percentil por posto médio de TODAS as empresas do grupo, escala fixa das rubricas, teto de
rubricas e renormalização quando falta dado. Os dados dos pares ficam congelados no exercício de referência.

Sem ligação com valuation, por desenho (ADR-0010, item 9).
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import statistics
import sys
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator

from seib.scoring import ENGINE_VERSION, engine_v03, v03

LABEL = "CONTRAFACTUAL — hipotético, não é previsão nem saída oficial"
MODULE_VERSION = "0.1.0"
SUBDIR = "contrafactual"
CSV_NAME = "counterfactual_levers.csv"
MANIFEST_NAME = "counterfactual_manifest.json"
DEFAULT_LEVERS = Path("config/scoring/counterfactual_levers_v0.1.yaml")
BASE_ID = "BASE"
_HIGHER = "higher_is_better"
_CAVEAT_PREFIXES = ("LIMITE INFERIOR", "LIMITE SUPERIOR", "ESTIMATIVA", "PROVISÓRIO")


class CounterfactualError(ValueError):
    pass


# ----------------------------------------------------------------------------- configuração
class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Target(_Strict):
    """Regra do alvo. `peer_median`: mediana dos valores harmonizados das DEMAIS empresas do conjunto de
    referência no exercício (calculada na execução). `fixed_value`: valor declarado. `rubric_level`: nível
    mínimo de rubrica."""

    rule: Literal["peer_median", "fixed_value", "rubric_level"]
    value: float | None = None
    level: int | None = Field(default=None, ge=0, le=3)

    @model_validator(mode="after")
    def _shape(self) -> Target:
        if self.rule == "peer_median" and (self.value is not None or self.level is not None):
            raise ValueError("peer_median não aceita value nem level: o alvo é calculado dos dados")
        if self.rule == "fixed_value" and (self.value is None or self.level is not None):
            raise ValueError("fixed_value exige value e não aceita level")
        if self.rule == "rubric_level" and (self.level is None or self.value is not None):
            raise ValueError("rubric_level exige level e não aceita value")
        return self


class Lever(_Strict):
    id: str = Field(min_length=1)
    indicator_id: str = Field(min_length=1)
    pillar: Literal["E", "S", "G"]
    description: str = Field(min_length=1)
    target: Target


class ScenarioSpec(_Strict):
    id: str = Field(min_length=1)
    label: str = Field(min_length=1)
    levers: list[str] = Field(min_length=1)


class LeversFile(_Strict):
    version: str
    status: str
    label: str
    group_id: str
    fiscal_year: int
    focal_entity: str
    levers: list[Lever] = Field(min_length=1)
    scenarios: list[ScenarioSpec] = Field(min_length=1)

    @model_validator(mode="after")
    def _refs(self) -> LeversFile:
        if self.label != LABEL:
            raise ValueError(f"label deve ser exatamente: {LABEL}")
        ids = [x.id for x in self.levers]
        if len(set(ids)) != len(ids):
            raise ValueError("alavanca com id repetido")
        sids = [s.id for s in self.scenarios]
        if len(set(sids)) != len(sids) or BASE_ID in sids:
            raise ValueError(f"cenário com id repetido ou reservado ({BASE_ID})")
        for s in self.scenarios:
            bad = sorted(set(s.levers) - set(ids))
            if bad or len(set(s.levers)) != len(s.levers):
                raise ValueError(f"cenário {s.id}: alavancas desconhecidas ou repetidas: {bad}")
            inds = [next(x for x in self.levers if x.id == i).indicator_id for i in s.levers]
            if len(set(inds)) != len(inds):
                raise ValueError(f"cenário {s.id}: duas alavancas sobre o mesmo indicador")
        return self


def load_levers(path: Path) -> tuple[LeversFile, str]:
    raw = Path(path).read_bytes()
    return LeversFile.model_validate(yaml.safe_load(raw.decode("utf-8"))), hashlib.sha256(raw).hexdigest()


# ----------------------------------------------------------------------------- resolução dos alvos
@dataclass
class ResolvedLever:
    lever: Lever
    kind: str  # quant_rank | rubric_level | fixed_map
    current: float | None
    target: float
    effective: bool  # False = a empresa já está no alvo ou melhor ("sem efeito")
    peers_used: dict[str, float] = field(default_factory=dict)
    note: str = ""
    base_caveats: tuple[str, ...] = ()  # ressalvas do valor de hoje (limite, estimativa): o ganho herda a incerteza
    ties_created: tuple[str, ...] = ()  # pares cujo valor é igual ao alvo (empate de valor no cenário)

    def as_dict(self) -> dict:
        t = self.lever.target
        return {
            "lever_id": self.lever.id,
            "indicator_id": self.lever.indicator_id,
            "pillar": self.lever.pillar,
            "description": self.lever.description,
            "rule": t.rule,
            "unit_kind": self.kind,
            "current": self.current,
            "target": self.target,
            "effective": self.effective,
            "peers_used": self.peers_used,
            "note": self.note,
            "base_caveats": list(self.base_caveats),
            "value_ties_created": list(self.ties_created),
        }


def peer_median(values: dict[str, float]) -> float:
    """Mediana dos pares com valor comparável (a empresa focal nunca entra)."""
    if not values:
        raise CounterfactualError("peer_median sem nenhum par com valor comparável")
    return float(statistics.median(values.values()))


def resolve_lever(
    lever: Lever, spec, focal: str, year: int, peers: list[str], res: dict, base_rows: list[dict]
) -> ResolvedLever:
    """Calcula o alvo e diz se a alavanca tem efeito. `spec` é a UnitSpec do indicador no conjunto pontuável."""
    ind, t = lever.indicator_id, lever.target
    if spec.pillar != lever.pillar:
        raise CounterfactualError(f"{lever.id}: {ind} é do pilar {spec.pillar}, não {lever.pillar}")
    if t.rule == "rubric_level":
        if spec.kind != "rubric_level":
            raise CounterfactualError(f"{lever.id}: {ind} não é rubrica")
        row = next((r for r in base_rows if r["entity_id"] == focal), None)
        cur = None if row is None or row.get("_rubric") is None else row["_rubric"].level
        if cur is None:
            raise CounterfactualError(
                f"{lever.id}: {focal} não tem nível de rubrica em {ind} ({year}); o módulo não "
                "cria leitura onde não há evidência registrada"
            )
        eff = cur < t.level
        return ResolvedLever(
            lever,
            spec.kind,
            float(cur),
            float(t.level),
            eff,
            note="" if eff else "sem efeito: nível atual igual ou maior que o alvo",
        )
    if spec.kind == "rubric_level":
        raise CounterfactualError(f"{lever.id}: {ind} é rubrica; use a regra rubric_level")
    r = res.get((ind, focal, year))
    if r is None or not r.usable or r.value is None:
        raise CounterfactualError(
            f"{lever.id}: {focal} não tem valor utilizável em {ind} ({year}); o módulo não "
            "cria dado onde a empresa não divulga"
        )
    used = {}
    if t.rule == "peer_median":
        used = {
            e: float(res[(ind, e, year)].value)
            for e in peers
            if (ind, e, year) in res and res[(ind, e, year)].usable and res[(ind, e, year)].value is not None
        }
        target = peer_median(used)
    else:
        target = float(t.value)
    cur = float(r.value)
    better = target > cur if spec.polarity == _HIGHER else target < cur
    caveats = tuple(str(f) for f in r.flags if str(f).lstrip().startswith(_CAVEAT_PREFIXES))
    same = (
        tuple(
            sorted(
                e
                for e in peers
                if (ind, e, year) in res
                and res[(ind, e, year)].usable
                and res[(ind, e, year)].value is not None
                and abs(float(res[(ind, e, year)].value) - target) < 1e-9
            )
        )
        if better
        else ()
    )
    return ResolvedLever(
        lever,
        spec.kind,
        cur,
        target,
        better,
        used,
        note="" if better else "sem efeito: valor atual igual ou melhor que o alvo",
        base_caveats=caveats,
        ties_created=same,
    )


# ----------------------------------------------------------------------------- execução
def _variant(params, sid: str, label: str, levers: list[ResolvedLever], focal: str, year: int) -> engine_v03.Variant:
    values, levels = {}, {}
    for x in levers:
        if not x.effective:
            continue
        key = (x.lever.indicator_id, focal, year)
        if x.kind == "rubric_level":
            levels[key] = int(x.target)
        else:
            values[key] = x.target
    return engine_v03.Variant(sid, label, params, level_overrides=levels, value_overrides=values, hypothetical=True)


def _measures(ye, ents: list[str], scope: str) -> dict:
    main = engine_v03.esg_main(ye, ents, scope)
    esg = {e: ye.esg[e].score for e in ents if ye.esg[e].score is not None}
    ranked = {e: s for e, s in esg.items() if e in main}
    pos = v03.positions({e: round(s, 9) for e, s in ranked.items()})
    ties = {e: engine_v03.technical_ties(ranked, ye.tie_range, e) for e in ranked}
    lev = {
        (e, p): (ye.pillars[(e, p)].level, ye.pillars[(e, p)].confidence) if (e, p) in ye.pillars else (None, None)
        for e in ents
        for p in v03.ALL_PILLARS
    }
    elev = {e: (ye.esg[e].level, ye.esg[e].confidence) for e in ents}
    pil = {
        (e, p): (ye.pillars[(e, p)].score if (e, p) in ye.pillars and ye.pillars[(e, p)].level != v03.NONE else None)
        for e in ents
        for p in v03.ALL_PILLARS
    }
    used = {e: ",".join(ye.esg[e].pillars_used) or None for e in ents}
    return {"esg": esg, "pos": pos, "ties": ties, "pillars": pil, "used": used, "main": main, "lev": lev, "elev": elev}


def compute(result, spec: LeversFile) -> dict:
    """Roda a base e os cenários sobre o resultado do motor (`engine.run`). Devolve linhas e alvos resolvidos.
    Não toca em `result.tables`."""
    sink = getattr(result, "v03_sink", None)
    if not sink or "ctx" not in sink:
        raise CounterfactualError("o método v0.3 não está ligado nesta configuração (sem contexto para avaliar)")
    ctx, res = sink["ctx"], sink["res"]
    gm = next((g for g in sink["groups"] if g.group_id == spec.group_id), None)
    if gm is None or spec.fiscal_year not in sink["years"].get(spec.group_id, []):
        raise CounterfactualError(f"grupo {spec.group_id} ou exercício {spec.fiscal_year} sem avaliação v0.3")
    ents = list(gm.reference)
    focal, year = spec.focal_entity, spec.fiscal_year
    if focal not in ents:
        raise CounterfactualError(f"{focal} não está no conjunto de referência de {spec.group_id}")
    params = ctx.bundle.config.method_v03
    scope = params.esg.ranking_scope
    base_var = engine_v03.Variant(BASE_ID, "Base (nota oficial, sem alavanca)", params)
    ye0, rows0 = engine_v03.evaluate_year(ctx, base_var, gm, year, ents, res)
    specs = {u.unit.spec.indicator_id: u.unit.spec for u in ye0.units}
    peers = [e for e in ents if e != focal]
    resolved = {}
    for lv in spec.levers:
        if lv.indicator_id not in specs:
            raise CounterfactualError(f"{lv.id}: {lv.indicator_id} não é unidade do conjunto pontuável")
        resolved[lv.id] = resolve_lever(
            lv, specs[lv.indicator_id], focal, year, peers, res, rows0.get(lv.indicator_id, [])
        )
    m0 = _measures(ye0, ents, scope)
    out_rows, scen_meta = [], []

    def emit(sid, label, lever_ids, m):
        f_esg, f0 = m["esg"].get(focal), m0["esg"].get(focal)
        for e in ents:
            row = {
                "label": LABEL,
                "scenario_id": sid,
                "scenario_label": label,
                "levers": ";".join(lever_ids) or None,
                "levers_without_effect": ";".join(i for i in lever_ids if not resolved[i].effective) or None,
                "base_caveats": " || ".join(f"{i}: {c}" for i in lever_ids for c in resolved[i].base_caveats) or None,
                "value_ties_created": ";".join(
                    f"{resolved[i].lever.indicator_id}={'+'.join(resolved[i].ties_created)}"
                    for i in lever_ids
                    if resolved[i].ties_created
                )
                or None,
                "group_id": spec.group_id,
                "fiscal_year": year,
                "focal_entity": focal,
                "focal_E": _r(m["pillars"][(focal, "E")]),
                "focal_S": _r(m["pillars"][(focal, "S")]),
                "focal_G": _r(m["pillars"][(focal, "G")]),
                "focal_ESG": _r(f_esg),
                "focal_gain_ESG_vs_base": _r(None if f_esg is None or f0 is None else f_esg - f0),
                "focal_gain_G_vs_base": _r(_diff(m["pillars"][(focal, "G")], m0["pillars"][(focal, "G")])),
                "focal_position": m["pos"].get(focal),
                "entity_id": e,
                "is_focal": e == focal,
                "E": _r(m["pillars"][(e, "E")]),
                "S": _r(m["pillars"][(e, "S")]),
                "G": _r(m["pillars"][(e, "G")]),
                "ESG": _r(m["esg"].get(e)),
                "pillars_used": m["used"].get(e),
                "G_level": m["lev"][(e, "G")][0],
                "G_confidence": m["lev"][(e, "G")][1],
                "ESG_level": m["elev"][e][0],
                "ESG_confidence": m["elev"][e][1],
                "in_main_ranking": e in m["main"],
                "position": m["pos"].get(e),
                "technical_tie_with": ",".join(m["ties"].get(e, [])) or None,
                "ESG_base": _r(m0["esg"].get(e)),
                "position_base": m0["pos"].get(e),
                "ESG_change_vs_base": _r(_diff(m["esg"].get(e), m0["esg"].get(e))),
            }
            out_rows.append(row)

    emit(BASE_ID, base_var.label, [], m0)
    for sc in spec.scenarios:
        chosen = [resolved[i] for i in sc.levers]
        var = _variant(params, sc.id, sc.label, chosen, focal, year)
        ye, _ = engine_v03.evaluate_year(ctx, var, gm, year, ents, res)
        emit(sc.id, sc.label, list(sc.levers), _measures(ye, ents, scope))
        scen_meta.append({"scenario_id": sc.id, "label": sc.label, "levers": list(sc.levers)})
    # soma dos ganhos isolados × ganho conjunto, para cada cenário com mais de uma alavanca (CF-05)
    single = {}
    for sc in spec.scenarios:
        if len(sc.levers) == 1:
            f = next(r for r in out_rows if r["scenario_id"] == sc.id and r["is_focal"])
            single[sc.levers[0]] = f["focal_gain_ESG_vs_base"]
    for meta in scen_meta:
        if len(meta["levers"]) > 1 and all(i in single and single[i] is not None for i in meta["levers"]):
            f = next(r for r in out_rows if r["scenario_id"] == meta["scenario_id"] and r["is_focal"])
            meta["sum_of_single_lever_gains"] = _r(sum(single[i] for i in meta["levers"]))
            meta["joint_gain"] = f["focal_gain_ESG_vs_base"]
    return {
        "rows": out_rows,
        "levers": [resolved[x.id].as_dict() for x in spec.levers],
        "scenarios": scen_meta,
        "entities": ents,
    }


def _r(x):
    return None if x is None else round(float(x), 4)


def _diff(a, b):
    return None if a is None or b is None else a - b


# ----------------------------------------------------------------------------- escrita (só na subpasta)
def write(
    out: dict,
    result,
    spec: LeversFile,
    levers_path: Path,
    levers_sha: str,
    export_dir: Path,
    silver_dir: Path | None = None,
) -> dict:
    """Grava `<export_dir>/contrafactual/` (CSV e manifesto). Nunca escreve fora da subpasta."""
    d = Path(export_dir) / SUBDIR
    d.mkdir(parents=True, exist_ok=True)
    prov = result.bundle.provenance()
    stamp = {
        "config_version": prov.get("config_version"),
        "config_sha256": prov.get("config_sha256"),
        "engine_version": ENGINE_VERSION,
        "counterfactual_module_version": MODULE_VERSION,
        "levers_version": spec.version,
        "levers_sha256": levers_sha,
    }
    rows = [{**r, **stamp} for r in out["rows"]]
    tmp = d / f".{CSV_NAME}.tmp"
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    tmp.replace(d / CSV_NAME)
    v3 = result.bundle.v03
    manifest = {
        "label": LABEL,
        "generated_at": datetime.now(UTC).isoformat(),
        **stamp,
        "levers_file": str(levers_path).replace("\\", "/"),
        "harmonized_version": prov.get("harmonized_version"),
        "harmonized_sha256": prov.get("harmonized_sha256"),
        "method_files": (
            {k: {"path": f.path, "version": f.version, "sha256": f.sha256} for k, f in v3.file_ids().items()}
            if v3 is not None
            else {}
        ),
        "silver": _silver_head(silver_dir),
        "group_id": spec.group_id,
        "fiscal_year": spec.fiscal_year,
        "focal_entity": spec.focal_entity,
        "peers_frozen_at": spec.fiscal_year,
        "levers": out["levers"],
        "scenarios": out["scenarios"],
        "how_to_read": (
            "Nota hipotética recalculada pelo próprio motor com um ou mais valores da empresa focal "
            "trocados pelo alvo. Não é previsão: nenhuma intenção da empresa foi verificada. Nota não é "
            "qualidade de governança. A soma dos ganhos isolados só fecha enquanto pesos e cobertura não mudam. As notas dos "
            "pares mudam porque o percentil é relativo; os dados deles não mudam."
        ),
        "official_outputs_untouched": True,
    }
    mt = d / f".{MANIFEST_NAME}.tmp"
    mt.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    mt.replace(d / MANIFEST_NAME)
    return {"dir": d, "csv": d / CSV_NAME, "manifest": d / MANIFEST_NAME, "rows": len(rows)}


def _silver_head(silver_dir: Path | None) -> dict | None:
    if silver_dir is None:
        return None
    commits = Path(silver_dir) / "_commits.jsonl"
    if not commits.is_file():
        return {"head_run_id": None, "n_commits": 0}
    lines = [x for x in commits.read_text(encoding="utf-8").splitlines() if x.strip()]
    return {"head_run_id": json.loads(lines[-1]).get("run_id") if lines else None, "n_commits": len(lines)}


# ----------------------------------------------------------------------------- CLI: seib-score counterfactual
def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="seib-score counterfactual", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument("--config", type=Path, default=None, help="configuração do motor (padrão: a do seib-score)")
    p.add_argument("--levers", type=Path, default=None, help=f"arquivo de alavancas (padrão: {DEFAULT_LEVERS})")
    p.add_argument("--data-dir", type=Path, default=None)
    p.add_argument("--registry-dir", type=Path, default=None)
    p.add_argument(
        "--export-dir",
        type=Path,
        default=None,
        help=f"a saída vai para <export-dir>/{SUBDIR}/ (padrão: exports/ciclo2)",
    )
    return p


def main(argv: list[str] | None = None) -> int:
    from seib.pipeline.paths import Paths
    from seib.registry.loader import RegistryError, load_registry
    from seib.scoring import cli, engine
    from seib.scoring.config import ScoringConfigError, load_bundle

    args = build_parser().parse_args(argv)
    base = Paths.default()
    paths = Paths(base.project_root, args.data_dir) if args.data_dir else base
    root = paths.project_root
    levers_path = args.levers or root / DEFAULT_LEVERS
    try:
        reg = load_registry(args.registry_dir)
        bundle = load_bundle(args.config or root / cli.DEFAULT_CONFIG, root, None)
        spec, sha = load_levers(levers_path)
        result = engine.run(paths, reg, bundle)  # em memória; nada é gravado pelo motor aqui
        out = compute(result, spec)
    except (RegistryError, ScoringConfigError, CounterfactualError, ValueError) as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 2
    info = write(out, result, spec, levers_path, sha, args.export_dir or root / cli.DEFAULT_EXPORT, paths.silver)
    print(LABEL)
    focal = spec.focal_entity
    for r in out["rows"]:
        if r["is_focal"]:
            print(
                f"  {r['scenario_id']:<10} G {r['focal_G']!s:>8}  ESG {r['focal_ESG']!s:>8}  "
                f"ganho {r['focal_gain_ESG_vs_base']!s:>8}  posição {r['position']}  {r['scenario_label']}"
            )
    print(f"empresa focal: {focal}; saída: {info['csv']} ({info['rows']} linhas); manifesto: {info['manifest']}")
    return 0
