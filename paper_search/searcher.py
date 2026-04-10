from __future__ import annotations

import random
import time
from pathlib import Path
from typing import Any

from .downloader import download_paper
from .parser import parse_pdf
from .utils import setup_logging

LOGGER = setup_logging()


def _entry_to_dict(result: Any) -> dict[str, Any]:
    return {
        "title": result.title.strip(),
        "authors": [author.name for author in result.authors],
        "published": result.published.isoformat(),
        "summary": result.summary.strip(),
        "arxiv_id": result.get_short_id(),
        "pdf_url": result.pdf_url,
        "abs_url": result.entry_id,
    }


def _is_rate_limited_error(exc: Exception) -> bool:
    message = str(exc).lower()
    return "429" in message or "too many requests" in message


def search_papers(
    query: str,
    max_results: int = 5,
    retries: int = 4,
    delay_seconds: float = 3.0,
    backoff_factor: float = 2.0,
    jitter_seconds: float = 0.5,
) -> list[dict[str, Any]]:
    """Search arXiv and return structured results sorted by submission date."""
    import arxiv

    safe_max_results = max(1, min(max_results, 50))
    safe_retries = max(0, retries)
    safe_delay_seconds = max(0.0, delay_seconds)
    safe_backoff = max(1.0, backoff_factor)
    safe_jitter = max(0.0, jitter_seconds)

    LOGGER.info(
        "Searching arXiv for query=%r max_results=%s retries=%s delay_seconds=%s",
        query,
        safe_max_results,
        safe_retries,
        safe_delay_seconds,
    )
    # Keep API page size aligned with requested result count to avoid default page_size=100 requests.
    client = arxiv.Client(page_size=safe_max_results, delay_seconds=safe_delay_seconds, num_retries=0)
    search = arxiv.Search(
        query=query,
        max_results=safe_max_results,
        sort_by=arxiv.SortCriterion.SubmittedDate,
        sort_order=arxiv.SortOrder.Descending,
    )

    attempt = 0
    while True:
        try:
            return [_entry_to_dict(result) for result in client.results(search)]
        except Exception as exc:
            if not _is_rate_limited_error(exc) or attempt >= safe_retries:
                raise

            wait_seconds = safe_delay_seconds * (safe_backoff**attempt)
            wait_seconds += random.uniform(0.0, safe_jitter)
            attempt += 1
            LOGGER.warning(
                "arXiv rate limited (attempt %s/%s). Waiting %.2fs before retry.",
                attempt,
                safe_retries,
                wait_seconds,
            )
            time.sleep(wait_seconds)


def fetch_and_parse_papers(
    query: str,
    max_results: int = 5,
    base_dir: str | Path = "./pdf",
    max_pages: int = 1,
) -> dict[str, Any]:
    """Search papers, download them locally, and parse a bounded number of pages."""
    papers = search_papers(query=query, max_results=max_results)
    results: list[dict[str, Any]] = []
    for paper in papers:
        download_result = download_paper(
            arxiv_id=paper["arxiv_id"],
            pdf_url=paper["pdf_url"],
            base_dir=base_dir,
            title=paper["title"],
        )
        parse_result = parse_pdf(download_result["pdf_path"], max_pages=max_pages)
        results.append(
            {
                "paper": paper,
                "download": download_result,
                "parse": parse_result,
            }
        )
    return {
        "query": query,
        "count": len(results),
        "results": results,
    }
