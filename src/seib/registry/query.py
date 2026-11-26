"""Filtros de pesquisa sobre o registry e a coverage matrix."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable

from seib.registry.models import CoverageLink, RegistryEntry


def _eq(value, wanted: str | None) -> bool:
    return wanted is None or str(value).lower() == wanted.lower()


def filter_entries(
    entries: Iterable[RegistryEntry],
    *,
    entry_type: str | None = None,
    category: str | None = None,
    cost: str | None = None,
    code_license: str | None = None,
    code_openness: str | None = None,
    data_openness: str | None = None,
    priority: str | None = None,
    status: str | None = None,
    indicator: str | None = None,
    text: str | None = None,
) -> list[RegistryEntry]:
    """Retorna as entradas que satisfazem TODOS os filtros informados.

    `code_license` e `text` casam por substring (sem diferenciar maiúsculas);
    os demais filtros exigem igualdade exata com o valor do enum.
    """
    out = []
    for e in entries:
        if not (
            _eq(e.entry_type, entry_type)
            and _eq(e.category, category)
            and _eq(e.cost, cost)
            and _eq(e.code_openness, code_openness)
            and _eq(e.data_openness, data_openness)
            and _eq(e.priority, priority)
            and _eq(e.integration_status, status)
        ):
            continue
        if code_license is not None and code_license.lower() not in (e.code_license or "").lower():
            continue
        if indicator is not None and indicator.upper() not in e.related_indicators:
            continue
        if text is not None:
            haystack = " ".join(
                filter(None, [e.id, e.name, e.provider, e.notes, e.limitations])
            ).lower()
            if text.lower() not in haystack:
                continue
        out.append(e)
    return out


def filter_coverage(
    links: Iterable[CoverageLink],
    *,
    indicator: str | None = None,
    source_id: str | None = None,
    level: str | None = None,
) -> list[CoverageLink]:
    return [
        link
        for link in links
        if (indicator is None or link.indicator_ref.upper() == indicator.upper())
        and _eq(link.source_id, source_id)
        and _eq(link.coverage, level)
    ]


def stats(entries: Iterable[RegistryEntry]) -> dict[str, Counter]:
    entries = list(entries)
    fields = (
        "entry_type",
        "category",
        "cost",
        "code_openness",
        "data_openness",
        "priority",
        "integration_status",
        "verification_status",
    )
    return {f: Counter(str(getattr(e, f)) for e in entries) for f in fields}
