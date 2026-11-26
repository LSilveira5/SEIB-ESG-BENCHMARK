"""Source & Repository Registry (Fase 1) e Coverage Matrix preliminar."""

from seib.registry.loader import Registry, RegistryError, default_registry_dir, load_registry
from seib.registry.models import CoverageLink, IndicatorTheme, RegistryEntry

__all__ = [
    "CoverageLink",
    "IndicatorTheme",
    "Registry",
    "RegistryEntry",
    "RegistryError",
    "default_registry_dir",
    "load_registry",
]
