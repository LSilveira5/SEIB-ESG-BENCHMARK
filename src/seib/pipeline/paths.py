"""Layout de diretórios do pipeline (sobreponível por SEIB_DATA_DIR para testes)."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]


@dataclass(frozen=True)
class Paths:
    project_root: Path
    data_root: Path

    @classmethod
    def default(cls) -> Paths:
        env = os.environ.get("SEIB_DATA_DIR")
        return cls(PROJECT_ROOT, Path(env) if env else PROJECT_ROOT / "data")

    @property
    def staging(self) -> Path:
        return self.data_root / "staging"

    @property
    def silver(self) -> Path:
        return self.data_root / "silver"

    @property
    def gold(self) -> Path:
        return self.data_root / "gold"

    @property
    def quarantine(self) -> Path:
        return self.data_root / "quarantine"

    @property
    def reports(self) -> Path:
        return self.data_root / "reports"

    @property
    def calculations_config(self) -> Path:
        return self.project_root / "config" / "calculations.yaml"
