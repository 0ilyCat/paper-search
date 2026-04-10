#!/usr/bin/env python3
from __future__ import annotations

import argparse
import logging
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from paper_search.searcher import search_papers
from paper_search.utils import error_response, print_json, setup_logging, success_response


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Search arXiv papers.")
    parser.add_argument("query", help="Search query for arXiv.")
    parser.add_argument("--max_results", type=int, default=10, help="Maximum number of results to return.")
    parser.add_argument("--retries", type=int, default=4, help="Retry times when arXiv returns 429.")
    parser.add_argument(
        "--delay_seconds",
        type=float,
        default=3.0,
        help="Base delay between arXiv requests in seconds.",
    )
    parser.add_argument(
        "--backoff_factor",
        type=float,
        default=2.0,
        help="Exponential backoff factor for 429 retries.",
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()
    setup_logging(logging.INFO)
    try:
        data = search_papers(
            query=args.query,
            max_results=args.max_results,
            retries=args.retries,
            delay_seconds=args.delay_seconds,
            backoff_factor=args.backoff_factor,
        )
        print_json(success_response(data))
        return 0
    except Exception as exc:
        print_json(error_response(str(exc)))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
