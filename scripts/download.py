#!/usr/bin/env python3
from __future__ import annotations

import argparse
import logging
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from paper_search.downloader import download_paper
from paper_search.utils import error_response, print_json, setup_logging, success_response


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Download an arXiv paper PDF.")
    parser.add_argument("--arxiv_id", help="arXiv identifier, for example 2401.01234.")
    parser.add_argument("--pdf_url", help="Direct PDF URL.")
    parser.add_argument("--base_dir", default="./pdf", help="Directory to store downloaded PDFs.")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    setup_logging(logging.INFO)
    if not args.arxiv_id and not args.pdf_url:
        print_json(error_response("Either --arxiv_id or --pdf_url must be provided."))
        return 1

    try:
        data = download_paper(arxiv_id=args.arxiv_id, pdf_url=args.pdf_url, base_dir=args.base_dir)
        print_json(success_response(data))
        return 0
    except Exception as exc:
        print_json(error_response(str(exc)))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
