"""CLI do registry: `seib-registry validate | list | show | stats | coverage | export |
indicators | import-indicators`."""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

from seib.registry.loader import Registry, RegistryError, default_registry_dir, load_registry
from seib.registry.models import (
    Category,
    CodeOpenness,
    Cost,
    CoverageLevel,
    DataOpenness,
    EntryType,
    IntegrationStatus,
    Priority,
    RegistryEntry,
)
from seib.registry.query import filter_coverage, filter_entries, stats

LIST_COLUMNS = (
    "id",
    "entry_type",
    "category",
    "cost",
    "code_openness",
    "data_openness",
    "priority",
    "integration_status",
)
EXPORT_COLUMNS = (
    "id",
    "name",
    "entry_type",
    "category",
    "provider",
    "url",
    "repository",
    "code_openness",
    "code_license",
    "data_openness",
    "data_license",
    "access_type",
    "authentication",
    "cost",
    "geographic_coverage",
    "historical_coverage",
    "update_frequency",
    "related_indicators",
    "storage_permission",
    "redistribution_permission",
    "repo_activity",
    "repo_activity_note",
    "integration_status",
    "priority",
    "last_verified",
    "verification_status",
)


def _cell(entry: RegistryEntry, column: str) -> str:
    value = getattr(entry, column)
    if value is None:
        return ""
    if isinstance(value, list):
        return ";".join(value)
    return str(value)


def _table(rows: list[list[str]], header: list[str]) -> str:
    widths = [max(len(r[i]) for r in [header, *rows]) for i in range(len(header))]
    fmt = "  ".join(f"{{:<{w}}}" for w in widths)
    lines = [fmt.format(*header), fmt.format(*("-" * w for w in widths))]
    lines += [fmt.format(*r) for r in rows]
    return "\n".join(line.rstrip() for line in lines)


def _select(reg: Registry, args) -> list[RegistryEntry]:
    pool = {"sources": reg.sources, "repositories": reg.repositories, "all": reg.entries}[
        args.registry
    ]
    return filter_entries(
        pool,
        entry_type=args.type,
        category=args.category,
        cost=args.cost,
        code_license=args.code_license,
        code_openness=args.code_openness,
        data_openness=args.data_openness,
        priority=args.priority,
        status=args.status,
        indicator=args.indicator,
        text=args.text,
    )


def _add_filters(p: argparse.ArgumentParser) -> None:
    p.add_argument("--registry", choices=["all", "sources", "repositories"], default="all")
    p.add_argument("--type", choices=[e.value for e in EntryType])
    p.add_argument("--category", choices=[e.value for e in Category])
    p.add_argument("--cost", choices=[e.value for e in Cost])
    p.add_argument("--code-license", help="substring da licença do código (ex.: MIT, Apache)")
    p.add_argument("--code-openness", choices=[e.value for e in CodeOpenness])
    p.add_argument("--data-openness", choices=[e.value for e in DataOpenness])
    p.add_argument("--priority", choices=[e.value for e in Priority])
    p.add_argument("--status", choices=[e.value for e in IntegrationStatus])
    p.add_argument("--indicator", help="id do indicador/tema relacionado (ex.: E-GHG)")
    p.add_argument("--text", help="busca textual em id, nome, provedor, notas e limitações")


def cmd_validate(reg: Registry, args) -> int:
    print(
        f"OK: {len(reg.sources)} fontes, {len(reg.repositories)} repositórios, "
        f"{len(reg.themes)} temas, {len(reg.coverage)} relações de cobertura, "
        f"{len(reg.indicators)} indicadores, {len(reg.metrics)} métricas FIN/CTX, "
        f"{len(reg.entities)} entidades."
    )
    return 0


def cmd_indicators(reg: Registry, args) -> int:
    rows = [
        [i.id, i.pillar, i.subcategory, i.name_original, i.unit]
        for i in reg.indicators
        if args.pillar is None or i.pillar_code == args.pillar
    ]
    if args.metrics:
        rows += [[m.id, "FIN/CTX", m.collection, m.name, m.unit_kind.value] for m in reg.metrics]
    print(_table(rows, ["id", "pillar", "subcategory", "name", "unit"]) if rows else "(nenhum)")
    print(f"\n{len(rows)} registro(s).")
    return 0


def cmd_import_indicators(args) -> int:
    """Gera (ou confere, com --check) o YAML do Indicator Registry a partir do CSV oficial."""
    from seib.registry.catalog import build_dictionary, dump_dictionary

    registry_dir = Path(args.registry_dir) if args.registry_dir else default_registry_dir()
    repo_root = registry_dir.resolve().parent
    csv_path = registry_dir / "indicators" / "original" / "SEIB_Data_Dictionary_v1.0.csv"
    out = registry_dir / "indicators" / "dictionary" / "seib_data_dictionary_v1.0.yaml"
    text = dump_dictionary(build_dictionary(csv_path, repo_root))
    if args.check:
        current = out.read_text(encoding="utf-8") if out.is_file() else None
        if current != text:
            print(f"DIVERGENTE: {out} não corresponde ao CSV oficial", file=sys.stderr)
            return 1
        print(f"OK: {out.name} corresponde ao CSV oficial")
        return 0
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".yaml.tmp")
    tmp.write_text(text, encoding="utf-8", newline="\n")
    tmp.replace(out)
    print(f"gerado: {out}")
    return 0


def cmd_list(reg: Registry, args) -> int:
    found = _select(reg, args)
    rows = [[_cell(e, c) for c in LIST_COLUMNS] for e in found]
    print(_table(rows, list(LIST_COLUMNS)) if rows else "(nenhuma entrada)")
    print(f"\n{len(found)} entrada(s).")
    return 0


def cmd_show(reg: Registry, args) -> int:
    entry = reg.get(args.id)
    if entry is None:
        print(f"id não encontrado: {args.id}", file=sys.stderr)
        return 1
    for key, value in entry.model_dump(mode="json").items():
        if key == "evidence":
            print("evidence:")
            for ev in value:
                print(f"  - {ev['url']} ({ev['accessed']}): {ev['note']}")
        else:
            print(f"{key}: {value}")
    print(f"origem: registry/{reg.origin[entry.id]}")
    links = filter_coverage(reg.coverage, source_id=entry.id)
    if links:
        print("cobertura:")
        for link in links:
            print(f"  - {link.indicator_ref}: {link.coverage}")
    return 0


def cmd_stats(reg: Registry, args) -> int:
    for name, counter in stats(_select(reg, args)).items():
        print(f"[{name}]")
        for value, count in sorted(counter.items()):
            print(f"  {value:<24} {count}")
    return 0


def cmd_coverage(reg: Registry, args) -> int:
    links = filter_coverage(
        reg.coverage, indicator=args.indicator, source_id=args.source, level=args.level
    )
    if args.gaps:
        if args.indicator or args.source or args.level:
            print("--gaps não pode ser combinado com --indicator/--source/--level", file=sys.stderr)
            return 2
        covered = {link.indicator_ref for link in reg.coverage if link.coverage == "confirmed"}
        gaps = [t for t in reg.themes if t.id not in covered]
        print("Temas sem nenhuma cobertura confirmada:")
        for t in gaps:
            print(f"  {t.id:<18} {t.name}")
        print(f"\n{len(gaps)} de {len(reg.themes)} tema(s).")
        return 0
    rows = [[link.indicator_ref, link.source_id, str(link.coverage), link.limitations] for link in links]
    header = ["indicator_ref", "source_id", "coverage", "limitations"]
    print(_table(rows, header) if rows else "(nenhuma relação)")
    print(f"\n{len(links)} relação(ões).")
    return 0


def cmd_export(reg: Registry, args) -> int:
    found = _select(reg, args)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    if args.format == "csv":
        with out.open("w", encoding="utf-8", newline="") as fh:
            writer = csv.writer(fh)
            writer.writerow(EXPORT_COLUMNS)
            writer.writerows([_cell(e, c) for c in EXPORT_COLUMNS] for e in found)
    else:
        cols = ("id", "name", "category", "cost", "code_license", "data_openness", "priority", "integration_status")
        lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
        lines += ["| " + " | ".join(_cell(e, c).replace("|", "/") for c in cols) + " |" for e in found]
        out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(found)} entrada(s) exportada(s) para {out}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="seib-registry", description=__doc__)
    parser.add_argument("--registry-dir", type=Path, default=None)
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("validate", help="valida schema e integridade referencial").set_defaults(
        func=cmd_validate
    )
    p = sub.add_parser("list", help="lista entradas com filtros")
    _add_filters(p)
    p.set_defaults(func=cmd_list)

    p = sub.add_parser("show", help="mostra uma entrada completa")
    p.add_argument("id")
    p.set_defaults(func=cmd_show)

    p = sub.add_parser("stats", help="contagens por dimensão")
    _add_filters(p)
    p.set_defaults(func=cmd_stats)

    p = sub.add_parser("coverage", help="consulta a coverage matrix")
    p.add_argument("--indicator")
    p.add_argument("--source")
    p.add_argument("--level", choices=[e.value for e in CoverageLevel])
    p.add_argument("--gaps", action="store_true", help="temas sem cobertura confirmada")
    p.set_defaults(func=cmd_coverage)

    p = sub.add_parser("export", help="exporta entradas filtradas (CSV ou Markdown)")
    _add_filters(p)
    p.add_argument("--format", choices=["csv", "md"], default="csv")
    p.add_argument("--out", required=True)
    p.set_defaults(func=cmd_export)

    p = sub.add_parser("indicators", help="lista os 120 indicadores (e métricas FIN/CTX)")
    p.add_argument("--pillar", choices=["E", "S", "G"])
    p.add_argument("--metrics", action="store_true", help="inclui o catálogo FIN-*/CTX-*")
    p.set_defaults(func=cmd_indicators)

    p = sub.add_parser("import-indicators", help="gera/confere o YAML a partir do CSV oficial")
    p.add_argument("--check", action="store_true", help="só confere; não grava")
    p.set_defaults(func=None, raw=cmd_import_indicators)
    return parser


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    args = build_parser().parse_args(argv)
    if getattr(args, "raw", None):
        return args.raw(args)
    try:
        reg = load_registry(args.registry_dir)
    except RegistryError as exc:
        print(f"Registry inválido ({len(exc.errors)} erro(s)):", file=sys.stderr)
        for err in exc.errors:
            print(f"  - {err}", file=sys.stderr)
        return 2
    return args.func(reg, args)


if __name__ == "__main__":
    raise SystemExit(main())
