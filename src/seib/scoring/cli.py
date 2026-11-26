"""CLI do motor de scoring preliminar: `seib-score`.

Lê a configuração (padrão `config/scoring/pilot_v0.3.yaml`), a tabela harmonizada indicada
nela (ou `--harmonized`), as regras do grupo B3 (`b3_rules_file` da configuração ou
`--b3-rules`) e os valores vigentes de Silver. O motor NUNCA escreve em Silver: as saídas
(notas, pilares, DDQ, painel de risco, derivações e, com a configuração v0.3, a matriz
quantitativa e o `dashboard_data.json`) vão para Gold e para o diretório de exportação, e
são substituídas atomicamente a cada execução.

Códigos de saída: 0 ok; 2 configuração/tabela inválida ou ausente; 3 armazenamento.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from seib.pipeline.paths import Paths
from seib.pipeline.storage import StorageError
from seib.registry.loader import RegistryError, load_registry
from seib.scoring import engine, report
from seib.scoring.b3_rules import load_rules
from seib.scoring.config import ScoringConfigError, load_bundle
from seib.scoring.inputs import DroppedUseRowsError, HarmonizedInputError

DEFAULT_CONFIG = Path("config/scoring/pilot_v0.14.yaml")
DEFAULT_B3_RULES_LEGACY = Path("config/scoring/b3_fre_rules_v0.1.yaml")  # só se a configuração não indicar
DEFAULT_EXPORT = Path("exports/ciclo2")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="seib-score", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument("--config", type=Path, default=None, help=f"configuração do motor (padrão: {DEFAULT_CONFIG})")
    p.add_argument(
        "--harmonized",
        type=Path,
        default=None,
        help="tabela harmonizada; padrão: `harmonized_inputs_file` da configuração",
    )
    p.add_argument(
        "--b3-rules",
        type=Path,
        default=None,
        help="regras de insumos do grupo B3; padrão: `b3_rules_file` da configuração "
        f"(sem ela, {DEFAULT_B3_RULES_LEGACY}, se existir)",
    )
    p.add_argument("--data-dir", type=Path, default=None, help="raiz de dados (padrão: data/ ou SEIB_DATA_DIR)")
    p.add_argument("--registry-dir", type=Path, default=None)
    p.add_argument("--export-dir", type=Path, default=None, help=f"padrão: {DEFAULT_EXPORT}")
    p.add_argument(
        "--no-matrix",
        action="store_true",
        help="não gera a matriz quantitativa nem o dashboard_data.json (só configuração v0.3)",
    )
    p.add_argument(
        "--no-silver",
        "--dry-run",
        dest="no_silver",
        action="store_true",
        help="simulação: sem --export-dir/--data-dir próprios, grava em subpastas dry-run/ "
        "(o motor nunca escreve em Silver)",
    )
    return p


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    raw = list(sys.argv[1:] if argv is None else argv)
    if raw and raw[0] == "counterfactual":
        # ADR-0010: subcomando de análise contrafactual; o comando sem subcomando continua idêntico
        from seib.scoring import counterfactual

        return counterfactual.main(raw[1:])
    args = build_parser().parse_args(argv)
    base = Paths.default()
    paths = Paths(base.project_root, args.data_dir) if args.data_dir else base
    root = paths.project_root
    config = args.config or root / DEFAULT_CONFIG
    harmonized = args.harmonized  # None -> harmonized_inputs_file da configuração
    export_dir = args.export_dir or root / DEFAULT_EXPORT
    # --no-silver sem destinos próprios não sobrescreve o Gold/exports oficiais
    dry_subdir = "dry-run" if args.no_silver and not args.export_dir and not args.data_dir else None
    # --no-silver com --export-dir próprio: exports onde pedido, Gold numa subpasta dry-run (não
    # sobrescreve o Gold oficial da versão da configuração)
    gold_sub = "dry-run" if args.no_silver and not args.data_dir else dry_subdir
    try:
        reg = load_registry(args.registry_dir)
    except RegistryError as exc:
        print(f"Registry inválido ({len(exc.errors)} erro(s)).", file=sys.stderr)
        for err in exc.errors[:20]:
            print(f"  - {err}", file=sys.stderr)
        return 2
    try:
        bundle = load_bundle(config, root, harmonized)
        if bundle.harmonized is None:
            print(f"tabela harmonizada ausente: {harmonized or bundle.config.harmonized_inputs_file}", file=sys.stderr)
            return 2
        b3_path = args.b3_rules
        if b3_path is None:
            b3_path = Path(bundle.config.b3_rules_file) if bundle.config.b3_rules_file else DEFAULT_B3_RULES_LEGACY
            if not b3_path.is_absolute():
                b3_path = root / b3_path
        b3 = load_rules(b3_path) if Path(b3_path).is_file() else None
        res = engine.run(paths, reg, bundle, b3_rules=b3)
        out = report.write(res, paths.gold, export_dir, subdir=dry_subdir, gold_subdir=gold_sub)
        mout = None
        if bundle.config.publication is not None and not args.no_matrix:
            from seib.scoring import matrix

            mout = matrix.write(res, paths, reg, export_dir, subdir=dry_subdir, gold_subdir=gold_sub)
    except (ScoringConfigError, HarmonizedInputError) as exc:
        print(f"erro de configuração/insumos: {exc}", file=sys.stderr)
        probs = getattr(exc, "problems", [])
        for p in probs if isinstance(exc, DroppedUseRowsError) else probs[:50]:
            print(f"  - {p}", file=sys.stderr)
        return 2
    except StorageError as exc:
        print(f"erro de armazenamento: {exc}", file=sys.stderr)
        return 3
    _stamp_manifest(Path(out["export_dir"]), paths, root)
    print(bundle.config.label)
    print(
        f"config {bundle.config_id.version} ({bundle.config_id.sha256[:12]}), papéis {bundle.roles_id.path} "
        f"{bundle.roles_id.version}, harmonizada {bundle.harmonized_id.version} ({bundle.harmonized_id.sha256[:12]})"
    )
    if b3 is not None:
        print(f"regras B3 {b3[1].version} ({b3[1].sha256[:12]})")
    print(f"derivações da tabela harmonizada: {len(res.derivations_created)} (em Gold; nada gravado em Silver)")
    for name, df in sorted(res.tables.items()):
        print(f"  {name:<30} {df.height}")
    print(f"gold: {out['gold_dir']}\nexports: {out['export_dir']}\nrelatório: {out['markdown']}")
    if mout:
        print(f"matriz: {mout['gold_dir']} ({', '.join(f'{k}={v}' for k, v in mout['tables'].items())})")
        print(f"excel: {mout['xlsx']}\ndashboard: {mout['dashboard']}")
    if bundle.config.publication_v04 is not None:
        pend = bundle.provenance().get("pending_user_approval")
        if pend:
            print(pend)
        if mout and "company_estimate_cells_changed" in mout:
            print(
                f"V-14: células da matriz marcadas como estimativa da empresa: {mout['company_estimate_cells_changed']}"
            )
    if res.warnings:
        print(f"avisos: {len(set(res.warnings))} (ver manifest.json)")
    return 0


def _stamp_manifest(export_dir: Path, paths, root: Path) -> None:
    """Auditoria da v0.9 (V9-8): registra no manifesto o último commit de Silver lido e o SHA-256 dos arquivos de
    derivações, para que a execução seja reproduzível."""
    import hashlib
    import json

    mf = export_dir / "manifest.json"
    if not mf.is_file():
        return
    doc = json.loads(mf.read_text(encoding="utf-8"))
    commits = paths.silver / "_commits.jsonl"
    head, n = None, 0
    if commits.is_file():
        lines = [x for x in commits.read_text(encoding="utf-8").splitlines() if x.strip()]
        n = len(lines)
        head = json.loads(lines[-1]).get("run_id") if lines else None
    doc["silver"] = {"head_run_id": head, "n_commits": n}
    doc["derivation_files"] = {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted((root / "config").glob("derivations_esg_v*.yaml"))
    }
    # auditoria da v0.10 (V10-3): SHA-256 do código que gerou a saída (o repositório pode não estar commitado)
    code = sorted((root / "src" / "seib" / "scoring").glob("*.py")) + sorted(
        (root / "src" / "seib" / "dashboard").rglob("*.*")
    )
    doc["code_files"] = {
        str(p.relative_to(root)).replace("\\", "/"): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in code
        if p.is_file() and "__pycache__" not in p.parts
    }
    mf.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())
