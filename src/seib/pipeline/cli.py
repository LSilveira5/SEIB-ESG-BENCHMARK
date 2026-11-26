"""CLI do pipeline: `seib-data ingest | validate | normalize | calc | coverage | values |
status | verify | sample | export`."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

import polars as pl
import yaml
from pydantic import ValidationError

from seib.pipeline import derive as derive_mod
from seib.pipeline import ids, normalize, schemas
from seib.pipeline.calculate import calculate, load_config
from seib.pipeline.coverage import build_matrix
from seib.pipeline.ingest import ingest
from seib.pipeline.paths import Paths
from seib.pipeline.storage import SilverStore, StorageError, write_atomic_csv, write_atomic_parquet
from seib.pipeline.validation import check_silver_integrity
from seib.pipeline.values import current_values
from seib.pipeline.verification import VerificationError, record_verification, sample_for_audit
from seib.registry.loader import RegistryError, load_registry


def _paths(args) -> Paths:
    base = Paths.default()
    return Paths(base.project_root, Path(args.data_dir)) if args.data_dir else base


def _print_ingest(res) -> None:
    print(f"run_id: {res.run_id}  committed: {res.committed}")
    for k, v in res.counts.items():
        print(f"  {k:<26} {v}")
    codes = res.rejection_codes()
    if codes:
        print("rejeições por motivo:")
        for code, n in codes.most_common():
            print(f"  {code:<40} {n}")
    if res.warnings:
        print(f"avisos: {len(res.warnings)} (ver relatório)")
    if res.quarantine_path:
        print(f"quarentena: {res.quarantine_path}")
    print(f"relatório: {res.report_path}")


def cmd_ingest(args, reg, paths) -> int:
    res = ingest(paths, reg, strict=args.strict, exclude=args.exclude or ())
    _print_ingest(res)
    return 0 if res.committed else 1


def cmd_validate(args, reg, paths) -> int:
    res = ingest(paths, reg, dry_run=True, exclude=args.exclude or ())
    print("[staging: simulação, nada gravado em Silver]")
    _print_ingest(res)
    problems = check_silver_integrity(SilverStore(paths.silver))
    print("[silver]")
    for p in problems:
        print(f"  PROBLEMA: {p}")
    if not problems:
        print("  OK: invariantes de Silver respeitadas")
    return 0 if not problems and not res.rejected else 1


def cmd_normalize(args, reg, paths) -> int:
    store = SilverStore(paths.silver)
    run_id = ids.new_run_id("normalize")
    with store.lock():
        tr, nv = normalize.build(
            store.read("observation_version"),
            store.read("normalized_value"),
            set(store.read("transformation")["transformation_id"].to_list()),
            run_id,
        )
        store.commit(
            run_id,
            "normalize",
            {
                "transformation": schemas.frame("transformation", tr),
                "normalized_value": schemas.frame("normalized_value", nv),
            },
        )
    print(f"normalize {normalize.TRANSFORM_VERSION}: {len(nv)} valor(es) novo(s), {len(tr)} transformação(ões) nova(s)")
    return 0


def _cmd_derive(args, reg, paths, raw: dict) -> int:
    try:
        cfg = derive_mod.DerivationConfig.model_validate(raw)
    except ValidationError as exc:
        print(f"configuração de derivações inválida:\n{exc}", file=sys.stderr)
        return 2
    res = derive_mod.derive(SilverStore(paths.silver), reg, cfg, dry_run=args.dry_run)
    mode = "SIMULAÇÃO (nada gravado)" if args.dry_run else f"committed: {res.committed}"
    print(f"run_id: {res.run_id}  {mode}")
    print(f"  calculadas: {len(res.created)}  sem mudança: {len(res.unchanged)}  não calculadas: {len(res.skipped)}")
    for c in res.created:
        print(f"  [{c['version_reason']}] {c['rule']}: {c['value']:.6g} {c['unit']} ({c['nature']})")
    for c in res.unchanged:
        print(f"  [sem mudança] {c['rule']}: {c['value']:.6g} {c['unit']}")
    for s in res.skipped:
        extra = s.get("insumo") or s.get("motivo") or ""
        print(
            f"  [não calculada] {s['rule']}: {s['reason']} {json.dumps(extra, ensure_ascii=False, default=str) if extra else ''}"
        )
    paths.reports.mkdir(parents=True, exist_ok=True)
    rp = paths.reports / f"calc_{res.run_id}.json"
    rp.write_text(json.dumps(res.as_dict(), ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    print(f"relatório: {rp}")
    return 0


def cmd_calc(args, reg, paths) -> int:
    cfg_path = Path(args.config) if args.config else paths.calculations_config
    raw = yaml.safe_load(cfg_path.read_text(encoding="utf-8"))
    if derive_mod.is_derivation_config(raw):
        return _cmd_derive(args, reg, paths, raw)
    if args.dry_run:
        print("--dry-run só se aplica a arquivos de derivação (kind: esg_derivations)", file=sys.stderr)
        return 2
    cfg = load_config(cfg_path)
    res = calculate(SilverStore(paths.silver), reg, cfg)
    print(f"run_id: {res.run_id}  criadas: {len(res.created)}  não calculadas: {len(res.skipped)}")
    paths.reports.mkdir(parents=True, exist_ok=True)
    rp = paths.reports / f"calc_{res.run_id}.json"
    rp.write_text(
        json.dumps({"created": res.created, "skipped": res.skipped}, ensure_ascii=False, indent=2, default=str),
        encoding="utf-8",
    )
    print(f"relatório: {rp}")
    return 0


def cmd_coverage(args, reg, paths) -> int:
    df = build_matrix(SilverStore(paths.silver), reg, years=args.years)
    out = paths.gold / "coverage_matrix.parquet"
    write_atomic_parquet(df, out)
    print(f"{df.height} linha(s) -> {out}")
    if df.height:
        print(df.group_by("status").len().sort("status"))
    return 0


def cmd_values(args, reg, paths) -> int:
    df = current_values(SilverStore(paths.silver), reg)
    out = paths.gold / "indicator_values.parquet"
    write_atomic_parquet(df, out)
    print(f"{df.height} valor(es) vigente(s) -> {out}")
    return 0


def cmd_status(args, reg, paths) -> int:
    store = SilverStore(paths.silver)
    print(f"commits: {len(store.commits())}")
    for t in schemas.SCHEMAS:
        print(f"  {t:<22} {store.read(t).height}")
    df = current_values(store, reg, include_rejected=True)
    if df.height == 0:
        print("(nenhuma observação vigente)")
        return 0
    for dims in (
        ["entity_id"],
        ["pillar"],
        ["fiscal_year"],
        ["nature"],
        ["verification_status"],
        ["entity_id", "pillar", "fiscal_year"],
    ):
        print(f"\n[{' × '.join(dims)}]")
        with pl.Config(tbl_rows=200, tbl_hide_dataframe_shape=True):
            print(df.group_by(dims).len().sort(dims))
    return 0


def cmd_verify(args, reg, paths) -> int:
    try:
        row = record_verification(
            SilverStore(paths.silver),
            version_id=args.version_id,
            outcome=args.outcome,
            method=args.method,
            verifier=args.verifier,
            verifier_type=args.verifier_type,
            verified_at=datetime.fromisoformat(args.verified_at) if args.verified_at else None,
            resulting_version_id=args.resulting_version_id,
            notes=args.notes,
        )
    except VerificationError as exc:
        print(f"recusado: {exc}", file=sys.stderr)
        return 2
    print(f"verificação registrada: {row['verification_id']} ({row['outcome']})")
    return 0


def cmd_sample(args, reg, paths) -> int:
    df = sample_for_audit(
        SilverStore(paths.silver),
        reg,
        n=args.n,
        seed=args.seed,
        nature=None if args.nature == "any" else args.nature,
        entity_id=args.entity,
    )
    write_atomic_csv(df, Path(args.out))
    print(f"{df.height} versão(ões) amostrada(s) (semente {args.seed}) -> {args.out}")
    return 0


def cmd_export(args, reg, paths) -> int:
    store = SilverStore(paths.silver)
    if args.what == "coverage":
        df = build_matrix(store, reg, years=args.years)
    elif args.what == "values":
        df = current_values(store, reg)
    else:
        df = store.read(args.what)
    write_atomic_csv(df, Path(args.out))
    print(f"{df.height} linha(s) -> {args.out}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="seib-data", description=__doc__)
    parser.add_argument("--data-dir", default=None, help="raiz de dados (padrão: data/ ou SEIB_DATA_DIR)")
    parser.add_argument("--registry-dir", type=Path, default=None)
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("ingest", help="staging -> Silver (idempotente)")
    p.add_argument("--strict", action="store_true", help="não grava nada se houver qualquer rejeição")
    p.add_argument(
        "--exclude",
        action="append",
        metavar="GLOB",
        help="pula fichas cujo caminho <entidade>/<arquivo> ou nome casa o padrão (repetível)",
    )
    p.set_defaults(func=cmd_ingest)
    p = sub.add_parser("validate", help="simula a ingestão e confere invariantes de Silver")
    p.add_argument("--exclude", action="append", metavar="GLOB")
    p.set_defaults(func=cmd_validate)
    sub.add_parser("normalize", help="normaliza valores pendentes (versão atual)").set_defaults(func=cmd_normalize)
    p = sub.add_parser(
        "calc",
        help="calcula métricas derivadas (config/calculations.yaml) ou derivações ESG "
        "explícitas (arquivo com kind: esg_derivations)",
    )
    p.add_argument("--config")
    p.add_argument(
        "--dry-run", action="store_true", help="só derivações: resolve insumos e calcula sem gravar em Silver"
    )
    p.set_defaults(func=cmd_calc)
    p = sub.add_parser("coverage", help="gera data/gold/coverage_matrix.parquet")
    p.add_argument("--years", type=int, nargs="*")
    p.set_defaults(func=cmd_coverage)
    sub.add_parser("values", help="gera data/gold/indicator_values.parquet").set_defaults(func=cmd_values)
    sub.add_parser("status", help="contagens por entidade/pilar/exercício/natureza/verificação").set_defaults(
        func=cmd_status
    )

    p = sub.add_parser("verify", help="registra um evento de verificação")
    p.add_argument("--version-id", required=True)
    p.add_argument("--outcome", required=True, choices=ids.VERIFICATION_OUTCOMES)
    p.add_argument("--method", required=True, choices=ids.VERIFICATION_METHODS)
    p.add_argument("--verifier", required=True)
    p.add_argument("--verifier-type", required=True, choices=["human", "agent"])
    p.add_argument("--verified-at")
    p.add_argument("--resulting-version-id")
    p.add_argument("--notes")
    p.set_defaults(func=cmd_verify)

    p = sub.add_parser("sample", help="amostra determinística para segunda extração")
    p.add_argument("--n", type=int, default=20)
    p.add_argument("--seed", type=int, required=True)
    p.add_argument("--nature", default="ai_extracted", choices=["ai_extracted", "reported", "calculated", "any"])
    p.add_argument("--entity")
    p.add_argument("--out", required=True)
    p.set_defaults(func=cmd_sample)

    p = sub.add_parser("export", help="exporta CSV (coverage, values ou tabela de Silver)")
    p.add_argument("--what", required=True, choices=["coverage", "values", *schemas.SCHEMAS])
    p.add_argument("--years", type=int, nargs="*")
    p.add_argument("--out", required=True)
    p.set_defaults(func=cmd_export)
    return parser


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    args = build_parser().parse_args(argv)
    try:
        reg = load_registry(args.registry_dir)
    except RegistryError as exc:
        print(f"Registry inválido ({len(exc.errors)} erro(s)); a ingestão exige registry válido:", file=sys.stderr)
        for err in exc.errors:
            print(f"  - {err}", file=sys.stderr)
        return 2
    try:
        return args.func(args, reg, _paths(args))
    except StorageError as exc:
        print(f"erro de armazenamento: {exc}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
