#!/usr/bin/env python3
from __future__ import annotations

import argparse
import logging
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from paper_search.parser import parse_pdf
from paper_search.utils import error_response, print_json, setup_logging, success_response


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Parse a PDF with PyMuPDF.")
    parser.add_argument("--pdf_path", required=True, help="Path to a local PDF.")
    parser.add_argument("--max_pages", type=int, default=1, help="Maximum number of pages to parse.")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    setup_logging(logging.INFO)
    try:
        data = parse_pdf(pdf_path=args.pdf_path, max_pages=args.max_pages)
        print_json(success_response(data))
        return 0
    except Exception as exc:
        print_json(error_response(str(exc)))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
