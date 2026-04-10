from __future__ import annotations

import json
import logging
import re
import sys
from pathlib import Path
from typing import Any

LOGGER_NAME = "paper_search"
MAX_FILENAME_LENGTH = 120
INVALID_FILENAME_CHARS = r'[<>:"/\\|?*\x00-\x1f]'


def setup_logging(level: int = logging.INFO) -> logging.Logger:
    """Configure package logging to stderr."""
    logger = logging.getLogger(LOGGER_NAME)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stderr)
        handler.setFormatter(
            logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
        )
        logger.addHandler(handler)
    logger.setLevel(level)
    logger.propagate = False
    return logger


def safe_filename(value: str, max_length: int = MAX_FILENAME_LENGTH) -> str:
    """Return a filesystem-safe filename stem."""
    normalized = re.sub(INVALID_FILENAME_CHARS, "_", value)
    normalized = re.sub(r"\s+", " ", normalized).strip()
    normalized = normalized.rstrip(". ")
    normalized = normalized.replace("/", "_").replace("\\", "_")
    normalized = re.sub(r"_+", "_", normalized)
    if not normalized:
        normalized = "paper"
    return normalized[:max_length].strip(" ._") or "paper"


def ensure_directory(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def success_response(data: Any) -> dict[str, Any]:
    return {"ok": True, "data": data, "error": None}


def error_response(message: str) -> dict[str, Any]:
    return {"ok": False, "data": None, "error": message}


def print_json(payload: dict[str, Any]) -> None:
    print(json.dumps(payload, ensure_ascii=False, indent=2))
