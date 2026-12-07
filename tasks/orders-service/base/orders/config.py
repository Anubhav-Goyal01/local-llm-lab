from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from .storage import DEFAULT_DATA_DIR


@dataclass(frozen=True)
class Settings:
    data_dir: Path
    default_format: str
    per_page: int
    report_currency: str


def load_settings() -> Settings:
    return Settings(
        data_dir=Path(os.environ.get("ORDERS_DATA_DIR", DEFAULT_DATA_DIR)),
        default_format=os.environ.get("ORDERS_FORMAT", "table"),
        per_page=int(os.environ.get("ORDERS_PER_PAGE", "20")),
        report_currency=os.environ.get("ORDERS_REPORT_CURRENCY", "USD"),
    )
