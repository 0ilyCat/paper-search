from __future__ import annotations

from pathlib import Path
from typing import Any
from urllib.parse import urlparse
from urllib.request import urlretrieve

from .storage import HistoryManager
from .utils import ensure_directory, safe_filename, setup_logging

LOGGER = setup_logging()


def _resolve_pdf_metadata(
    arxiv_id: str | None,
    pdf_url: str | None,
    title: str | None,
) -> dict[str, str]:
    import arxiv

    resolved_arxiv_id = arxiv_id
    resolved_pdf_url = pdf_url
    resolved_title = title

    if resolved_arxiv_id and not resolved_pdf_url:
        client = arxiv.Client()
        search = arxiv.Search(id_list=[resolved_arxiv_id], max_results=1)
        result = next(client.results(search), None)
        if result is None:
            raise ValueError(f"Could not find arXiv paper for id '{resolved_arxiv_id}'.")
        resolved_pdf_url = result.pdf_url
        resolved_title = resolved_title or result.title

    if not resolved_pdf_url:
        raise ValueError("Either arxiv_id or pdf_url must be provided.")

    if not resolved_arxiv_id:
        parsed = urlparse(resolved_pdf_url)
        candidate = Path(parsed.path).stem
        if candidate.endswith(".pdf"):
            candidate = Path(candidate).stem
        resolved_arxiv_id = candidate or "unknown"

    if not resolved_title:
        resolved_title = resolved_arxiv_id

    return {
        "arxiv_id": resolved_arxiv_id,
        "pdf_url": resolved_pdf_url,
        "title": resolved_title,
    }


def _history_path_for(base_dir: Path) -> Path:
    return base_dir.resolve() / "download_history.json"


def download_paper(
    *,
    arxiv_id: str | None = None,
    pdf_url: str | None = None,
    base_dir: str | Path = "./pdf",
    title: str | None = None,
) -> dict[str, Any]:
    """Download an arXiv PDF with deduplication and history tracking."""
    base_path = ensure_directory(Path(base_dir).resolve())
    history = HistoryManager(_history_path_for(base_path))
    metadata = _resolve_pdf_metadata(arxiv_id=arxiv_id, pdf_url=pdf_url, title=title)
    resolved_arxiv_id = metadata["arxiv_id"]
    resolved_pdf_url = metadata["pdf_url"]
    resolved_title = metadata["title"]

    existing = history.find(arxiv_id=resolved_arxiv_id, pdf_url=resolved_pdf_url)
    if existing:
        existing_path = Path(existing["pdf_path"])
        if existing_path.exists():
            LOGGER.info("Reusing existing download from history: %s", existing_path)
            return {
                "arxiv_id": resolved_arxiv_id,
                "pdf_url": resolved_pdf_url,
                "pdf_path": str(existing_path),
                "file_size": existing_path.stat().st_size,
                "downloaded": False,
                "history_path": str(history.history_path),
            }

    filename = f"{safe_filename(resolved_arxiv_id)}_{safe_filename(resolved_title, 80)}.pdf"
    target_path = base_path / filename

    if target_path.exists():
        LOGGER.info("Reusing existing file path: %s", target_path)
        entry = {
            "arxiv_id": resolved_arxiv_id,
            "pdf_url": resolved_pdf_url,
            "pdf_path": str(target_path),
            "file_size": target_path.stat().st_size,
        }
        history.upsert(entry)
        return {
            **entry,
            "downloaded": False,
            "history_path": str(history.history_path),
        }

    LOGGER.info("Downloading paper %s to %s", resolved_arxiv_id, target_path)
    urlretrieve(resolved_pdf_url, target_path)
    entry = {
        "arxiv_id": resolved_arxiv_id,
        "pdf_url": resolved_pdf_url,
        "pdf_path": str(target_path),
        "file_size": target_path.stat().st_size,
    }
    history.upsert(entry)
    return {
        **entry,
        "downloaded": True,
        "history_path": str(history.history_path),
    }
