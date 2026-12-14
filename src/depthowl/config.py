"""Instellingen van DepthOwl: waar staat de data?

Standaard staat alle data in de map `data/`. Wil je ze ergens anders,
zet dan de omgevingsvariabele DEPTHOWL_DATA_DIR in je terminal.
"""

import os
from pathlib import Path

DEFAULT_DATA_DIR = "data"


def get_data_dir() -> Path:
    """Geef de hoofdmap voor alle data (raw / bronze / silver / gold)."""
    # Gebruik DEPTHOWL_DATA_DIR als die bestaat, anders gewoon "data".
    return Path(os.environ.get("DEPTHOWL_DATA_DIR") or DEFAULT_DATA_DIR)


def get_raw_dir() -> Path:
    """Geef de map voor ruwe, onbewerkte downloads."""
    return get_data_dir() / "raw"
