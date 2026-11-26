"""Normalização relativa para grupos pequenos (H1.3–H1.5).

* Percentil por posto médio: `nota = 100 × (posto − 1) / (n − 1)`, posto ascendente na
  direção favorável; empates recebem a média dos postos.
* Mínimo de pares: com menos de `min_peers` valores elegíveis do conjunto de referência,
  ninguém recebe nota (os valores brutos continuam exibidos).
* Todos empatados -> indicador retirado do exercício (não discrimina).
* Transformações prévias declaradas: `abs` e `cap`.
* Booleano/categórico: mapa fixo, não relativizado.
* Entidades `positioned_only`: posição por interpolação linear entre os valores vizinhos
  do conjunto de referência, limitada a [0, 100]; nunca alteram as notas do conjunto.

Funções puras: recebem valores, devolvem notas. Sem I/O.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from seib.scoring.config import CapTransform

PERCENT_UNITS = {"%", "percent", "percentage", "pct", "% of total", "percentual"}

# estados por (indicador, exercício, grupo)
SCORED = "scored"
INSUFFICIENT = "insufficient_peers"
ALL_TIED = "withdrawn_all_tied"
UNIT_MISMATCH = "inconsistent_units"
BASIS_MISMATCH = "incompatible_basis"
NOT_SCORABLE = "not_scorable_polarity"
DROPPED_ALL_TIED = "dropped_all_tied"  # C-1: mapa fixo em que todos os pares têm a mesma nota"


@dataclass
class IndicatorNorm:
    status: str
    n_peers: int
    scores: dict[str, float] = field(default_factory=dict)  # entidade -> nota
    ranks: dict[str, float] = field(default_factory=dict)  # posto médio (1 = pior)
    positions: dict[str, int] = field(default_factory=dict)  # 1 = melhor do conjunto
    transformed: dict[str, float] = field(default_factory=dict)  # valor após transformação
    best_value: float | None = None  # melhor valor transformado (referência)
    detail: str | None = None


def apply_transform(value: float, transform) -> float:
    """Aplica a transformação do indicador ao valor bruto (valor absoluto ou teto)."""
    if transform is None:
        return value
    if transform == "abs":
        return abs(value)
    if isinstance(transform, CapTransform):
        return min(value, transform.cap)
    raise ValueError(f"transformação desconhecida: {transform!r}")


def is_percent_unit(unit: str | None) -> bool:
    """Unidade percentual declarada: '%', 'percent', ou descritiva iniciada por '%'
    (ex.: '% da liderança')."""
    if unit is None:
        return False
    u = unit.strip().lower()
    return u in PERCENT_UNITS or u.startswith("%")


def unit_ok_for_transform(unit: str | None, transform) -> bool:
    if isinstance(transform, CapTransform) and transform.unit == "percent":
        return is_percent_unit(unit)
    return True


def mean_ranks(oriented: dict[str, float]) -> dict[str, float]:
    """Postos médios ascendentes (1 = menor valor orientado = pior)."""
    items = sorted(oriented.items(), key=lambda kv: (kv[1], kv[0]))
    ranks: dict[str, float] = {}
    i = 0
    while i < len(items):
        j = i
        while j + 1 < len(items) and items[j + 1][1] == items[i][1]:
            j += 1
        avg = (i + 1 + j + 1) / 2
        for k in range(i, j + 1):
            ranks[items[k][0]] = avg
        i = j + 1
    return ranks


def interpolate(x: float, ref_oriented: dict[str, float], ref_scores: dict[str, float]) -> float:
    """Posição de um valor externo contra o conjunto de referência (orientado: maior = melhor)."""
    pts: dict[float, float] = {}
    for e, v in ref_oriented.items():
        pts[v] = ref_scores[e]  # empatados têm a mesma nota
    xs = sorted(pts)
    if x <= xs[0]:
        return 0.0 if x < xs[0] else pts[xs[0]]
    if x >= xs[-1]:
        return 100.0 if x > xs[-1] else pts[xs[-1]]
    for a, b in zip(xs, xs[1:], strict=False):
        if a <= x <= b:
            t = (x - a) / (b - a)
            return max(0.0, min(100.0, pts[a] + t * (pts[b] - pts[a])))
    raise AssertionError("inalcançável")


def score_relative(
    ref: dict[str, float],
    positioned: dict[str, float],
    polarity: str,
    *,
    min_peers: int,
    drop_if_all_tied: bool,
    transform=None,
) -> IndicatorNorm:
    """Notas por posto médio. `ref`/`positioned`: entidade -> valor bruto elegível."""
    if polarity not in ("higher_is_better", "lower_is_better"):
        return IndicatorNorm(NOT_SCORABLE, len(ref), detail=f"polaridade {polarity} não ordenável")
    t_ref = {e: apply_transform(v, transform) for e, v in ref.items()}
    t_pos = {e: apply_transform(v, transform) for e, v in positioned.items()}
    out = IndicatorNorm(SCORED, len(t_ref), transformed={**t_ref, **t_pos})
    if len(t_ref) < min_peers:
        out.status = INSUFFICIENT
        out.detail = f"{len(t_ref)} par(es) elegível(is) < mínimo {min_peers}"
        return out
    sign = 1.0 if polarity == "higher_is_better" else -1.0
    oriented = {e: sign * v for e, v in t_ref.items()}
    if drop_if_all_tied and len(set(oriented.values())) == 1:
        out.status = ALL_TIED
        out.detail = "todos os pares empatados: indicador não discrimina e é retirado do exercício"
        return out
    n = len(oriented)
    ranks = mean_ranks(oriented)
    out.ranks = ranks
    out.scores = {e: 100.0 * (r - 1) / (n - 1) for e, r in ranks.items()}
    out.positions = {e: 1 + sum(1 for v in oriented.values() if v > oriented[e]) for e in oriented}
    best = max(oriented.values())
    out.best_value = sign * best
    for e, v in t_pos.items():
        out.scores[e] = interpolate(sign * v, oriented, out.scores)
        out.positions[e] = 1 + sum(1 for w in oriented.values() if w > sign * v)
    return out


def score_fixed_map(
    ref: dict[str, str],
    positioned: dict[str, str],
    mapping: dict[str, float],
    *,
    min_peers: int,
    drop_if_all_tied: bool = False,
) -> tuple[IndicatorNorm, dict[str, str]]:
    """Mapa fixo (não relativizado). Devolve também as categorias sem mapa (exclusões)."""
    unmapped = {e: c for e, c in {**ref, **positioned}.items() if c not in mapping}
    ref_ok = {e: c for e, c in ref.items() if c in mapping}
    pos_ok = {e: c for e, c in positioned.items() if c in mapping}
    out = IndicatorNorm(SCORED, len(ref_ok))
    out.transformed = {e: mapping[c] for e, c in {**ref_ok, **pos_ok}.items()}
    if len(ref_ok) < min_peers:
        out.status = INSUFFICIENT
        out.detail = f"{len(ref_ok)} par(es) elegível(is) < mínimo {min_peers}"
        return out, unmapped
    if drop_if_all_tied and len({mapping[c] for c in ref_ok.values()}) == 1:
        out.status = DROPPED_ALL_TIED
        out.detail = (
            "todos os pares com valor recebem a mesma nota no mapa fixo: indicador não discrimina "
            "e é retirado do exercício (C-1)"
        )
        return out, unmapped
    out.scores = {e: float(mapping[c]) for e, c in {**ref_ok, **pos_ok}.items()}
    out.best_value = max(mapping[c] for c in ref_ok.values())
    return out, unmapped
