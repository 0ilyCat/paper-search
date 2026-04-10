from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .utils import ensure_directory


@dataclass
class HistoryManager:
    """Persist and query download history."""

    history_path: Path

    def __post_init__(self) -> None:
        self.history_path = self.history_path.resolve()
        ensure_directory(self.history_path.parent)
        if not self.history_path.exists():
            self._write({"downloads": []})

    def _read(self) -> dict[str, Any]:
        try:
            with self.history_path.open("r", encoding="utf-8") as fh:
                data = json.load(fh)
        except json.JSONDecodeError:
            data = {"downloads": []}
            self._write(data)
        if "downloads" not in data or not isinstance(data["downloads"], list):
            data = {"downloads": []}
            self._write(data)
        return data

    def _write(self, payload: dict[str, Any]) -> None:
        with self.history_path.open("w", encoding="utf-8") as fh:
            json.dump(payload, fh, ensure_ascii=False, indent=2)

    def list_downloads(self) -> list[dict[str, Any]]:
        return list(self._read()["downloads"])

    def find(
        self,
        *,
        arxiv_id: str | None = None,
        pdf_url: str | None = None,
    ) -> dict[str, Any] | None:
        for entry in self._read()["downloads"]:
            if arxiv_id and entry.get("arxiv_id") == arxiv_id:
                return entry
            if pdf_url and entry.get("pdf_url") == pdf_url:
                return entry
        return None

    def upsert(self, entry: dict[str, Any]) -> dict[str, Any]:
        data = self._read()
        downloads = data["downloads"]
        updated = False
        for index, current in enumerate(downloads):
            same_arxiv = entry.get("arxiv_id") and current.get("arxiv_id") == entry.get("arxiv_id")
            same_pdf_url = entry.get("pdf_url") and current.get("pdf_url") == entry.get("pdf_url")
            if same_arxiv or same_pdf_url:
                downloads[index] = entry
                updated = True
                break
        if not updated:
            downloads.append(entry)
        self._write(data)
        return entry
