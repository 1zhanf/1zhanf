"""Storage layer for persisting inventory data."""

from __future__ import annotations

import json
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict


class AbstractStorage(ABC):
    """Simple interface for persisting application state."""

    @abstractmethod
    def load(self) -> Dict[str, Any]:
        """Load raw data from the storage backend."""

    @abstractmethod
    def save(self, data: Dict[str, Any]) -> None:
        """Persist raw data to the storage backend."""


class FileStorage(AbstractStorage):
    """A JSON file storage implementation."""

    def __init__(self, filepath: Path) -> None:
        self.filepath = filepath
        self.filepath.parent.mkdir(parents=True, exist_ok=True)

    def load(self) -> Dict[str, Any]:
        if not self.filepath.exists():
            return {"inventory": {}, "transactions": []}
        with self.filepath.open("r", encoding="utf-8") as fp:
            return json.load(fp)

    def save(self, data: Dict[str, Any]) -> None:
        with self.filepath.open("w", encoding="utf-8") as fp:
            json.dump(data, fp, ensure_ascii=False, indent=2)
