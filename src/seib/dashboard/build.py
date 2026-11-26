"""Construtor do dashboard local do SEIB: `seib-dashboard`.

Lê o `dashboard_data.json` gerado pelo motor (`uv run seib-score`; schema em
`docs/phase-2/12_MATRIX_AND_DASHBOARD_DATA.md` §3) e grava um diretório autocontido:

    index.html  app.js  styles.css  dashboard_data.js

`dashboard_data.js` define `window.SEIB_DATA = {...}`; por isso o dashboard abre com duplo clique
(`file://`), sem servidor e sem `fetch`. Nada é enviado, publicado ou buscado em rede: não há CDN,
fonte externa nem analytics. Os dados são de uso interno e o diretório de saída fica em `exports/`
(ignorado pelo git); nenhum dado é copiado para `src/`.

Nada é recalculado aqui. Além do JSON, o construtor anexa, quando existirem ao lado dele, três
tabelas exportadas pelo mesmo motor (somente leitura, sem transformação de valores):

- `evidence_index.csv`  -> detalhe por `version_id` (tipo de documento, verificador, datas,
  motivo da versão) para o painel de auditoria;
- `coverage_matrix_six.csv` -> justificativa e lacuna de cada estado de cobertura;
- `rankings.csv` -> ranking parcial de governança do grupo B3 (cenário oficial).

Sem esses arquivos o dashboard funciona e informa o que não está disponível.

Códigos de saída: 0 ok; 2 arquivo de dados ausente ou inválido.
"""

from __future__ import annotations

import argparse
import csv
import json
import shutil
import sys
from pathlib import Path

TEMPLATE_DIR = Path(__file__).parent / "template"
TEMPLATE_FILES = ("index.html", "app.js", "styles.css")
DATA_JS = "dashboard_data.js"
DEFAULT_DATA = Path("exports/ciclo2/dashboard_data.json")
EXTRA_FILES = ("evidence_index.csv", "coverage_matrix_six.csv", "rankings.csv")


class DashboardBuildError(Exception):
    """Dados de entrada ausentes ou inválidos."""


def _read_csv(path: Path) -> list[dict[str, str]]:
    csv.field_size_limit(2**31 - 1)
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def _referenced_version_ids(data: dict) -> set[str]:
    ids: set[str] = set()
    b3 = data.get("b3") if isinstance(data.get("b3"), dict) else {}
    for rows in (data.get("cells") or [], b3.get("cells") or []):
        for row in rows:
            raw = row.get("version_ids") if isinstance(row, dict) else None
            if raw:
                ids.update(v.strip() for v in str(raw).split(",") if v.strip())
    return ids


def _blank_to_none(row: dict[str, str]) -> dict:
    """Descarta campos vazios (a interface trata chave ausente como "não consta nos dados")."""
    return {k: v for k, v in row.items() if v not in ("", None)}


def load_extras(data: dict, extras_dir: Path) -> dict:
    """Tabelas auxiliares exportadas pelo motor, se existirem. Nenhum valor é alterado."""
    extras: dict = {"files": []}

    evidence = extras_dir / "evidence_index.csv"
    if evidence.is_file():
        wanted = _referenced_version_ids(data)
        index = {}
        for row in _read_csv(evidence):
            vid = row.get("version_id")
            if vid and vid in wanted:
                rec = _blank_to_none(row)
                rec.pop("version_id", None)
                index[vid] = rec
        extras["evidence_index"] = index
        extras["files"].append(evidence.name)

    coverage = extras_dir / "coverage_matrix_six.csv"
    if coverage.is_file():
        rows = []
        for row in _read_csv(coverage):
            rec = _blank_to_none(row)
            try:
                rec["fiscal_year"] = int(row["fiscal_year"])
            except (KeyError, ValueError):
                continue
            rows.append(rec)
        extras["coverage_six"] = rows
        extras["files"].append(coverage.name)

    rankings = extras_dir / "rankings.csv"
    if rankings.is_file():
        keep = (
            "group_id",
            "fiscal_year",
            "ranking",
            "entity_id",
            "membership",
            "score",
            "position",
            "n_ranked",
            "critical_alerts",
            "scenario_id",
        )
        rows = []
        for row in _read_csv(rankings):
            if row.get("group_id") != "b3_adjusted" or row.get("scenario_id", "official") != "official":
                continue
            rec: dict = {k: (row.get(k) or None) for k in keep}
            try:
                rec["fiscal_year"] = int(row["fiscal_year"])
                rec["position"] = int(float(row["position"])) if row.get("position") else None
                rec["n_ranked"] = int(float(row["n_ranked"])) if row.get("n_ranked") else None
                rec["score"] = float(row["score"]) if row.get("score") else None
            except (KeyError, ValueError):
                continue
            rows.append(rec)
        extras["b3_partial_rankings"] = rows
        extras["files"].append(rankings.name)

    # subsetor e nome de exibição das entidades do grupo B3 (cadastro versionado; só leitura)
    b3_registry = Path(__file__).resolve().parents[3] / "registry" / "entities" / "b3_universe.yaml"
    if b3_registry.is_file():
        import yaml

        ents = (yaml.safe_load(b3_registry.read_text(encoding="utf-8")) or {}).get("entities") or []
        extras["b3_entities"] = [
            {
                "entity_id": e["entity_id"],
                "display_name": e.get("display_name") or e["entity_id"],
                "subsector": (e.get("role") or "").split(":", 1)[-1].strip() or None,
            }
            for e in ents
            if isinstance(e, dict) and e.get("entity_id")
        ]

    return extras


def build(data_json: Path, out_dir: Path, *, with_extras: bool = True) -> dict:
    """Grava o dashboard em `out_dir` e devolve um resumo (arquivos e tamanhos)."""
    data_json = Path(data_json)
    out_dir = Path(out_dir)
    if not data_json.is_file():
        raise DashboardBuildError(f"arquivo de dados não encontrado: {data_json} (gere com `uv run seib-score`)")
    try:
        data = json.loads(data_json.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise DashboardBuildError(f"JSON inválido em {data_json}: {exc}") from exc
    if not isinstance(data, dict):
        raise DashboardBuildError(f"{data_json}: esperado um objeto JSON na raiz")
    for name in TEMPLATE_FILES:
        if not (TEMPLATE_DIR / name).is_file():
            raise DashboardBuildError(f"template ausente: {TEMPLATE_DIR / name}")

    if with_extras:
        data["_extras"] = load_extras(data, data_json.parent)
    data["_built_from"] = data_json.name

    out_dir.mkdir(parents=True, exist_ok=True)
    for name in TEMPLATE_FILES:
        shutil.copyfile(TEMPLATE_DIR / name, out_dir / name)

    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    # U+2028/2029 são válidos em JSON mas quebravam literais em JavaScript antigo; "</" evita
    # qualquer leitura como fechamento de marcação se o arquivo for embutido.
    payload = payload.replace("\u2028", "\\u2028").replace("\u2029", "\\u2029").replace("</", "<\\/")
    tmp = out_dir / (DATA_JS + ".tmp")
    tmp.write_text("window.SEIB_DATA = " + payload + ";\n", encoding="utf-8")
    tmp.replace(out_dir / DATA_JS)

    # painel por tema em Markdown, ao lado do JSON do motor (mesmo conteúdo da aba 1)
    from seib.dashboard.theme_panel import render_theme_panel

    (data_json.parent / "PAINEL_POR_TEMA.md").write_text(render_theme_panel(data), encoding="utf-8")
    files = {name: (out_dir / name).stat().st_size for name in (*TEMPLATE_FILES, DATA_JS)}
    return {"out_dir": str(out_dir), "files": files, "extras": (data.get("_extras") or {}).get("files", [])}


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="seib-dashboard", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument(
        "--data", type=Path, default=DEFAULT_DATA, help=f"dashboard_data.json do motor (padrão: {DEFAULT_DATA})"
    )
    p.add_argument("--out", type=Path, default=None, help="diretório de saída (padrão: <diretório do JSON>/dashboard)")
    p.add_argument(
        "--no-extras", action="store_true", help="não anexar evidence_index.csv, coverage_matrix_six.csv e rankings.csv"
    )
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    out = args.out if args.out is not None else args.data.parent / "dashboard"
    try:
        summary = build(args.data, out, with_extras=not args.no_extras)
    except DashboardBuildError as exc:
        print(f"erro: {exc}", file=sys.stderr)
        return 2
    print(f"Dashboard gravado em {summary['out_dir']}")
    for name, size in summary["files"].items():
        print(f"  {name}: {size / 1024:.0f} KiB")
    print("  tabelas auxiliares: " + (", ".join(summary["extras"]) or "nenhuma"))
    print(f"Abra {Path(summary['out_dir']) / 'index.html'} com duplo clique (arquivo local; sem rede).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
