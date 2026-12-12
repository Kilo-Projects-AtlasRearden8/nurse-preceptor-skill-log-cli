"""Local JSON storage for sign-off entries."""

from __future__ import annotations

import json
from pathlib import Path
from typing import List

from models import SignOffEntry

DEFAULT_LOG_PATH = Path("signoffs.json")


def load_entries(path: Path = DEFAULT_LOG_PATH) -> List[SignOffEntry]:
    """Load all sign-off entries from the JSON log file.

    Returns an empty list when the file does not exist yet.
    """
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, list):
        raise ValueError(f"log file {path} does not contain a JSON list")
    return [SignOffEntry.from_dict(item) for item in data]


def save_entries(entries: List[SignOffEntry], path: Path = DEFAULT_LOG_PATH) -> None:
    """Write all sign-off entries to the JSON log file."""
    with path.open("w", encoding="utf-8") as handle:
        json.dump([entry.to_dict() for entry in entries], handle, indent=2)
        handle.write("\n")


def init_log(path: Path = DEFAULT_LOG_PATH) -> None:
    """Create an empty sign-off log file if it does not already exist."""
    if path.exists():
        return
    save_entries([], path)
