"""Gera as figuras do README a partir das saídas do motor (`exports/ciclo2`).

Uso (matplotlib não é dependência do projeto; entra só para esta execução):

    uv run --with matplotlib==3.9.2 python scripts/make_readme_figures.py --exports exports/ciclo2

Lê `rankings.csv` e `pillar_scores.csv` (cenário oficial, grupo `fitness_core`, exercício 2025) e grava
`docs/img/esg_ranking_2025.png` e `docs/img/pillars_2025.png`. Não calcula nenhuma nota: só desenha o que o
motor gravou.
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

NAMES = {
    "smartfit": "Smart Fit",
    "basic-fit": "Basic-Fit",
    "the-gym-group": "The Gym Group",
    "sats": "SATS",
    "planet-fitness": "Planet Fitness",
    "viva-leisure": "Viva Leisure",
}
HIGHLIGHT, OTHER = "#1f5f8b", "#9db4c8"


def _rows(path: Path, year: str) -> list[dict]:
    with path.open(encoding="utf-8") as fh:
        return [
            r
            for r in csv.DictReader(fh)
            if r["group_id"] == "fitness_core" and r["fiscal_year"] == year and r["scenario_id"] == "official"
        ]


def esg_ranking(exports: Path, out: Path, year: str) -> None:
    """Barras da nota ESG das empresas no ranking principal (três pilares avaliados)."""
    rows = [r for r in _rows(exports / "rankings.csv", year) if r["ranking"] == "esg_performance" and r["position"]]
    rows.sort(key=lambda r: int(r["position"]))
    labels = [f"{r['position']}º {NAMES.get(r['entity_id'], r['entity_id'])}" for r in rows]
    scores = [float(r["score"]) for r in rows]
    colors = [HIGHLIGHT if r["entity_id"] == "smartfit" else OTHER for r in rows]
    fig, ax = plt.subplots(figsize=(7, 3.2))
    bars = ax.barh(labels[::-1], scores[::-1], color=colors[::-1])
    ax.bar_label(bars, fmt="%.1f", padding=3)
    ax.set_xlim(0, 100)
    ax.set_xlabel("Nota ESG relativa (0–100, percentil entre pares)")
    ax.set_title(f"Ranking ESG preliminar, exercício {year}")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    plt.close(fig)


def pillars(exports: Path, out: Path, year: str) -> None:
    """Barras agrupadas das notas de pilar; pilar sem nota fica vazio e marcado."""
    rows = [r for r in _rows(exports / "pillar_scores.csv", year) if r["membership"] == "reference"]
    ents = [e for e in NAMES if any(r["entity_id"] == e for r in rows)]
    by = {(r["entity_id"], r["pillar"]): r for r in rows}
    fig, ax = plt.subplots(figsize=(8, 3.6))
    width = 0.26
    for i, (p, color) in enumerate((("E", "#4c8c4a"), ("S", "#d08c2f"), ("G", "#3f6fa3"))):
        xs = [k + (i - 1) * width for k in range(len(ents))]
        vals = []
        for k, e in enumerate(ents):
            r = by.get((e, p))
            if r and r["state"] == "scored":
                vals.append(float(r["score"]))
                if float(r["score"]) == 0.0:  # nota zero é resultado (última posição), não ausência
                    ax.text(xs[k], 1, "0", ha="center", va="bottom", fontsize=7)
            else:
                vals.append(0.0)
                ax.text(xs[k], 2, "s/n", ha="center", va="bottom", fontsize=7, rotation=90)
        ax.bar(xs, vals, width, label=p, color=color)
    ax.set_xticks(range(len(ents)), [NAMES[e] for e in ents], fontsize=8)
    ax.set_ylim(0, 100)
    ax.set_ylabel("Nota do pilar (0–100)")
    ax.set_title(f"Notas por pilar, exercício {year} (s/n = sem nota)")
    ax.legend(ncols=3, frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    plt.close(fig)


def main() -> None:
    """Lê os argumentos e grava as duas figuras em `docs/img/`."""
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--exports", type=Path, default=Path("exports/ciclo2"))
    ap.add_argument("--out", type=Path, default=Path("docs/img"))
    ap.add_argument("--year", default="2025")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    esg_ranking(a.exports, a.out / f"esg_ranking_{a.year}.png", a.year)
    pillars(a.exports, a.out / f"pillars_{a.year}.png", a.year)
    print(f"figuras gravadas em {a.out}")


if __name__ == "__main__":
    main()
