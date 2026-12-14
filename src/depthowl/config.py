"""Instellingen van DepthOwl, gelezen uit omgevingsvariabelen.

Elke instelling heeft een veilige standaardwaarde, zodat het project ook
zonder `.env` werkt. De waarden worden pas gelezen wanneer je de functie
oproept, zodat een gewijzigde omgevingsvariabele meteen meetelt.
"""

import os
from pathlib import Path

DEFAULT_DATA_DIR = "data"


def get_data_dir() -> Path:
    """Hoofdmap voor alle data (raw / bronze / silver / gold).

    Instelbaar via `DEPTHOWL_DATA_DIR`; standaard `data`.
    """
    return Path(os.environ.get("DEPTHOWL_DATA_DIR") or DEFAULT_DATA_DIR)


def get_raw_dir() -> Path:
    """Map voor ruwe, onbewerkte downloads."""
    return get_data_dir() / "raw"
