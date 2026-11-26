"""Carrega e valida os arquivos YAML do registry.

Layout esperado (ver registry/README.md):

    registry/sources/*.yaml        -> {entries: [...]}  (fontes, APIs, datasets, provedores, docs)
    registry/repositories/*.yaml   -> {entries: [...]}  (repositórios e bibliotecas)
    registry/indicators/*.yaml     -> {themes: [...]}   (temas provisórios)
    registry/indicators/dictionary/*.yaml -> {source: {...}, indicators: [...]} (120 indicadores)
    registry/indicators/metrics/*.yaml    -> {metrics: [...]}  (FIN-*/CTX-*)
    registry/entities/*.yaml       -> {entities: [...]} (chaves `x-*` livres para âncoras YAML)
    registry/coverage/*.yaml       -> {links: [...]}

Os subdiretórios de `indicators/` não são lidos pelo glob dos temas, que continuam
independentes dos indicadores.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

import yaml
from pydantic import ValidationError

from seib.registry.catalog import Entity, Indicator, Metric, load_dictionary_file
from seib.registry.models import (
    REPOSITORY_TYPES,
    SOURCE_TYPES,
    CoverageLink,
    IndicatorTheme,
    RegistryEntry,
)


class _UniqueKeyLoader(yaml.SafeLoader):
    """SafeLoader que rejeita chaves duplicadas em vez de ficar com a última."""


def _unique_mapping(loader: yaml.SafeLoader, node: yaml.MappingNode, deep: bool = False):
    seen = set()
    for key_node, _ in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in seen:
            raise yaml.constructor.ConstructorError(
                None, None, f"chave duplicada '{key}'", key_node.start_mark
            )
        seen.add(key)
    return loader.construct_mapping(node, deep)


_UniqueKeyLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _unique_mapping
)


class RegistryError(Exception):
    """Erros de validação agregados do registry."""

    def __init__(self, errors: list[str]):
        self.errors = errors
        super().__init__("\n".join(errors))


@dataclass(frozen=True)
class Registry:
    sources: tuple[RegistryEntry, ...] = ()
    repositories: tuple[RegistryEntry, ...] = ()
    themes: tuple[IndicatorTheme, ...] = ()
    coverage: tuple[CoverageLink, ...] = ()
    origin: dict[str, str] = field(default_factory=dict)  # id -> arquivo de origem
    indicators: tuple[Indicator, ...] = ()
    metrics: tuple[Metric, ...] = ()
    entities: tuple[Entity, ...] = ()
    dictionary_source: dict = field(default_factory=dict)

    def indicator_or_metric(self, ref: str) -> Indicator | Metric | None:
        return next((i for i in (*self.indicators, *self.metrics) if i.id == ref), None)

    def entity(self, entity_id: str) -> Entity | None:
        return next((e for e in self.entities if e.entity_id == entity_id), None)

    @property
    def entries(self) -> tuple[RegistryEntry, ...]:
        return self.sources + self.repositories

    def get(self, entry_id: str) -> RegistryEntry | None:
        return next((e for e in self.entries if e.id == entry_id), None)


def default_registry_dir() -> Path:
    env = os.environ.get("SEIB_REGISTRY_DIR")
    if env:
        return Path(env)
    return Path(__file__).resolve().parents[3] / "registry"


def _read_items(path: Path, key: str, errors: list[str]) -> list[dict]:
    return _read_items_ext(path, key, errors, allow_x_keys=False)


def _read_items_ext(path: Path, key: str, errors: list[str], *, allow_x_keys: bool) -> list[dict]:
    try:
        doc = yaml.load(path.read_text(encoding="utf-8"), Loader=_UniqueKeyLoader)  # noqa: S506
    except yaml.YAMLError as exc:
        errors.append(f"{path.name}: YAML inválido: {exc}")
        return []
    if doc is None:
        return []
    if isinstance(doc, dict) and allow_x_keys:
        doc = {k: v for k, v in doc.items() if not str(k).startswith("x-")}
    if not isinstance(doc, dict) or set(doc) != {key}:
        errors.append(f"{path.name}: esperado um mapeamento com a única chave '{key}'")
        return []
    items = doc[key] or []
    if not isinstance(items, list):
        errors.append(f"{path.name}: '{key}' deve ser uma lista")
        return []
    return items


def _fmt(exc: ValidationError) -> str:
    return "; ".join(
        f"{'.'.join(str(p) for p in err['loc']) or '<entrada>'}: {err['msg']}"
        for err in exc.errors()
    )


def _load_dir(directory: Path, key: str, model, errors: list[str], *, allow_x_keys: bool = False):
    loaded = []
    if not directory.is_dir():
        return loaded
    for path in sorted(directory.glob("*.yaml")):
        for i, raw in enumerate(_read_items_ext(path, key, errors, allow_x_keys=allow_x_keys)):
            label = (raw.get("id") or raw.get("entity_id")) if isinstance(raw, dict) else None
            where = f"{directory.name}/{path.name}[{label or i}]"
            try:
                loaded.append((model.model_validate(raw), f"{directory.name}/{path.name}"))
            except ValidationError as exc:
                errors.append(f"{where}: {_fmt(exc)}")
    return loaded


def load_registry(registry_dir: Path | None = None) -> Registry:
    """Carrega todo o registry; levanta RegistryError com todos os problemas encontrados."""
    root = Path(registry_dir) if registry_dir else default_registry_dir()
    errors: list[str] = []
    if not root.is_dir():
        raise RegistryError([f"diretório do registry não encontrado: {root}"])

    sources = _load_dir(root / "sources", "entries", RegistryEntry, errors)
    repos = _load_dir(root / "repositories", "entries", RegistryEntry, errors)
    themes = _load_dir(root / "indicators", "themes", IndicatorTheme, errors)
    links = _load_dir(root / "coverage", "links", CoverageLink, errors)
    metrics = _load_dir(root / "indicators" / "metrics", "metrics", Metric, errors)
    entities = _load_dir(root / "entities", "entities", Entity, errors, allow_x_keys=True)
    indicators: list[Indicator] = []
    dictionary_source: dict = {}
    dict_dir = root / "indicators" / "dictionary"
    if dict_dir.is_dir():
        for path in sorted(dict_dir.glob("*.yaml")):
            try:
                dictionary_source, items = load_dictionary_file(path)
                indicators.extend(items)
            except (ValueError, ValidationError, yaml.YAMLError) as exc:
                msg = _fmt(exc) if isinstance(exc, ValidationError) else str(exc)
                errors.append(f"indicators/dictionary/{path.name}: {msg}")

    seen_ind: set[str] = set()
    for ind in indicators:
        if ind.id in seen_ind:
            errors.append(f"indicators/dictionary[{ind.id}]: indicador duplicado")
        seen_ind.add(ind.id)
    for metric, where in metrics:
        if metric.id in seen_ind:
            errors.append(f"{where}[{metric.id}]: id duplicado")
        seen_ind.add(metric.id)
    seen_ent: set[str] = set()
    for ent, where in entities:
        if ent.entity_id in seen_ent:
            errors.append(f"{where}[{ent.entity_id}]: entidade duplicada")
        seen_ent.add(ent.entity_id)
    for ent, where in entities:
        if ent.parent_entity_id and ent.parent_entity_id not in seen_ent:
            errors.append(f"{where}[{ent.entity_id}]: parent_entity_id desconhecido")

    for entry, where in sources:
        if entry.entry_type not in SOURCE_TYPES:
            errors.append(f"{where}[{entry.id}]: entry_type '{entry.entry_type}' pertence a repositories/")
    for entry, where in repos:
        if entry.entry_type not in REPOSITORY_TYPES:
            errors.append(f"{where}[{entry.id}]: entry_type '{entry.entry_type}' pertence a sources/")

    origin: dict[str, str] = {}
    for entry, where in sources + repos:
        if entry.id in origin:
            errors.append(f"{where}[{entry.id}]: id duplicado (também em {origin[entry.id]})")
        origin[entry.id] = where

    theme_ids: set[str] = set()
    for theme, where in themes:
        if theme.id in theme_ids:
            errors.append(f"{where}[{theme.id}]: tema duplicado")
        theme_ids.add(theme.id)

    for entry, where in sources + repos:
        for ref in entry.related_indicators:
            if ref not in theme_ids:
                errors.append(f"{where}[{entry.id}]: indicador/tema desconhecido '{ref}'")

    source_ids = {entry.id for entry, _ in sources}
    seen_links: set[tuple[str, str]] = set()
    for link, where in links:
        key = (link.indicator_ref, link.source_id)
        if link.indicator_ref not in theme_ids:
            errors.append(f"{where}[{key}]: indicador/tema desconhecido")
        if link.source_id not in source_ids:
            errors.append(f"{where}[{key}]: source_id não existe no Source Registry")
        if key in seen_links:
            errors.append(f"{where}[{key}]: relação duplicada")
        seen_links.add(key)

    if errors:
        raise RegistryError(errors)
    return Registry(
        sources=tuple(e for e, _ in sources),
        repositories=tuple(e for e, _ in repos),
        themes=tuple(t for t, _ in themes),
        coverage=tuple(link for link, _ in links),
        origin=origin,
        indicators=tuple(indicators),
        metrics=tuple(m for m, _ in metrics),
        entities=tuple(e for e, _ in entities),
        dictionary_source=dictionary_source,
    )
