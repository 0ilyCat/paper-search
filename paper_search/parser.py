from __future__ import annotations

from pathlib import Path
from typing import Any

from .utils import setup_logging

LOGGER = setup_logging()
MAX_TEXT_CHARS = 12000


def parse_pdf(pdf_path: str | Path, max_pages: int = 1, max_chars: int = MAX_TEXT_CHARS) -> dict[str, Any]:
    """Extract bounded text from a PDF using PyMuPDF."""
    import fitz

    path = Path(pdf_path).resolve()
    if not path.exists():
        raise FileNotFoundError(f"PDF file does not exist: {path}")

    safe_max_pages = max(1, max_pages)
    LOGGER.info("Parsing PDF %s with max_pages=%s", path, safe_max_pages)
    try:
        with fitz.open(path) as document:
            page_count = document.page_count
            pages_to_parse = min(page_count, safe_max_pages)
            chunks: list[str] = []
            for page_index in range(pages_to_parse):
                text = document.load_page(page_index).get_text("text")
                chunks.append(text.strip())
    except Exception as exc:
        raise RuntimeError(f"Failed to parse PDF '{path}': {exc}") from exc

    combined = "\n\n".join(chunk for chunk in chunks if chunk)
    truncated = len(combined) > max_chars
    text = combined[:max_chars]
    return {
        "pdf_path": str(path),
        "page_count": page_count,
        "pages_parsed": pages_to_parse,
        "text": text,
        "truncated": truncated,
    }
