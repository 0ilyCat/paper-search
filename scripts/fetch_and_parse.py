#!/usr/bin/env python3
from __future__ import annotations

import argparse
import logging
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from paper_search.searcher import fetch_and_parse_papers
from paper_search.utils import error_response, print_json, setup_logging, success_response


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Search, download, and parse arXiv papers.")
    parser.add_argument("query", help="Search query for arXiv.")
    parser.add_argument("--max_results", type=int, default=5, help="Maximum number of papers to process.")
    parser.add_argument("--base_dir", default="./pdf", help="Directory to store downloaded PDFs.")
    parser.add_argument("--max_pages", type=int, default=1, help="Maximum number of pages to parse per PDF.")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    setup_logging(logging.INFO)
    try:
        data = fetch_and_parse_papers(
            query=args.query,
            max_results=args.max_results,
            base_dir=args.base_dir,
            max_pages=args.max_pages,
        )
        print_json(success_response(data))
        return 0
    except Exception as exc:
        print_json(error_response(str(exc)))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
