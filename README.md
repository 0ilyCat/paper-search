# paper-search

`paper-search` is a lightweight, local-script-driven skill package for searching arXiv, downloading PDFs, and extracting bounded text from papers. It is designed for skill-aware LLM clients that can call local commands directly, without MCP, HTTP services, or background daemons.

## What This Skill Does

- Search recent arXiv papers sorted by submission date.
- Download PDFs with local deduplication.
- Parse PDFs with PyMuPDF and return limited text as structured JSON.
- Combine search, download, and parse into one bounded workflow for LLM consumption.

## Project Layout

```text
paper-search/
  ├─ skill.yaml
  ├─ SKILL.md
  ├─ README.md
  ├─ requirements.txt
  ├─ .gitignore
  ├─ LICENSE
  ├─ scripts/
  │   ├─ search.py
  │   ├─ download.py
  │   ├─ parse.py
  │   ├─ fetch_and_parse.py
  │   ├─ acceptance_test.py
  │   └─ smoke_test.py
  └─ paper_search/
      ├─ __init__.py
      ├─ searcher.py
      ├─ downloader.py
      ├─ parser.py
      ├─ storage.py
      └─ utils.py
```

## Installation

1. Ensure Python 3.10+ is available.
2. Install dependencies:

```bash
python -m pip install -r requirements.txt
```

On macOS or Linux, `python3` may be the correct executable:

```bash
python3 -m pip install -r requirements.txt
```

## Environment Requirements

- Python 3.10 or newer
- Internet access for arXiv search and PDF download
- Packages in `requirements.txt`:
  - `arxiv`
  - `pymupdf`

No MCP packages, HTTP framework, database, or persistent service is required.

## Direct Script Usage

All scripts print exactly one JSON object to stdout:

```json
{
  "ok": true,
  "data": {},
  "error": null
}
```

### Search papers

```bash
python3 {baseDir}/scripts/search.py "cat:cs.CL AND large language model"
python3 {baseDir}/scripts/search.py "cat:cs.CV AND image segmentation" --max_results 3
python3 {baseDir}/scripts/search.py "medical imaging radiology pathology clinical" --max_results 12
```

### Download a paper

```bash
python3 {baseDir}/scripts/download.py --arxiv_id 2401.01234 --base_dir D:/my/path/
python3 {baseDir}/scripts/download.py --pdf_url https://arxiv.org/pdf/2401.01234.pdf
```

### Parse a PDF

```bash
python3 {baseDir}/scripts/parse.py --pdf_path ./pdf/example.pdf --max_pages 1
```

### Search, download, and parse in one call

```bash
python3 {baseDir}/scripts/fetch_and_parse.py "cat:cond-mat.mtrl-sci AND battery materials" --max_results 5 --base_dir D:/my/path/ --max_pages 1
```

### Run an end-to-end acceptance test

```bash
python3 {baseDir}/scripts/acceptance_test.py "cat:stat.ML AND causal inference" --max_pages 1
```

## How Skill-Aware Clients Can Call These Scripts

This package is meant to behave like a local toolbox. A client can:

1. Resolve the skill directory.
2. Invoke one of the scripts with normal CLI arguments.
3. Parse stdout as JSON.
4. Ignore stderr unless diagnostics are needed.

Recommended invocation pattern:

```bash
python3 {baseDir}/scripts/search.py "cat:cs.AI AND agent reasoning"
```

Where `{baseDir}` is the absolute path to the `paper-search` folder.

## Claude Code / Copilot / Similar Environments

### Example: Claude Code style

```bash
python3 /absolute/path/to/paper-search/scripts/search.py "cat:physics.med-ph AND imaging" --max_results 5
```

Then parse the JSON and select an `arxiv_id` for download:

```bash
python3 /absolute/path/to/paper-search/scripts/download.py --arxiv_id 2501.01234 --base_dir D:/my/path/
```

### Example: Copilot or local agent runner

Use these scripts as deterministic tools:

- `search.py` when the user asks for recent arXiv papers.
- `download.py` when the user wants a local PDF copy.
- `parse.py` when the user wants text from a downloaded paper.
- `fetch_and_parse.py` when the user wants a compact batch result in one step.

## Output Format

All scripts use the same top-level JSON schema:

```json
{
  "ok": true,
  "data": "... result payload ...",
  "error": null
}
```

### `search.py` data shape

```json
[
  {
    "title": "Paper title",
    "authors": ["Author A", "Author B"],
    "published": "2026-04-09T00:00:00+00:00",
    "summary": "Abstract text",
    "arxiv_id": "2604.01234",
    "pdf_url": "https://arxiv.org/pdf/2604.01234.pdf",
    "abs_url": "https://arxiv.org/abs/2604.01234"
  }
]
```

### `download.py` data shape

```json
{
  "arxiv_id": "2604.01234",
  "pdf_url": "https://arxiv.org/pdf/2604.01234.pdf",
  "pdf_path": "/abs/path/to/file.pdf",
  "file_size": 1234567,
  "downloaded": true,
  "history_path": "/abs/path/to/download_history.json"
}
```

### `parse.py` data shape

```json
{
  "pdf_path": "/abs/path/to/file.pdf",
  "page_count": 12,
  "pages_parsed": 1,
  "text": "Extracted text",
  "truncated": true
}
```

### `fetch_and_parse.py` data shape

```json
{
  "query": "cat:cs.CV AND image segmentation",
  "count": 2,
  "results": [
    {
      "paper": { "... search result ..." },
      "download": { "... download result ..." },
      "parse": { "... parse result ..." }
    }
  ]
}
```

## Download History

- The tool automatically manages `download_history.json`.
- If `base_dir` is `./pdf`, the history file is created at `./download_history.json`.
- If the history file does not exist, it is created automatically.
- Existing entries are reused to avoid duplicate downloads.

## Common Troubleshooting

### `ModuleNotFoundError: No module named 'arxiv'`

Install dependencies:

```bash
python3 -m pip install -r requirements.txt
```

### `ModuleNotFoundError: No module named 'fitz'`

`fitz` comes from `pymupdf`. Reinstall dependencies:

```bash
python3 -m pip install -r requirements.txt
```

### Search returns no results or relevance is low

- Check network access.
- Try a broader query.
- Lower query specificity and increase `--max_results` (for example `12`).
- Use title plus `summary` to shortlist first, then download only selected papers.

### Download fails

- Verify the paper exists on arXiv.
- Ensure the destination directory is writable.
- Retry using `--pdf_url` if the `arxiv_id` is unusual.
- Always pass `--base_dir` explicitly in VS Code/Copilot environments to avoid writing under `.claude/skills/...` after `Set-Location`.

### Parsing fails

- Confirm the file is a readable PDF.
- Retry with a smaller `--max_pages`.
- Inspect the JSON `error` field for the exact failure reason.

## Minimal Smoke Test

Run the local package sanity check:

```bash
python3 {baseDir}/scripts/smoke_test.py
```

This test verifies filename sanitization, history file creation, and JSON envelope helpers without requiring network access.

## End-to-End Acceptance Test

Run the full workflow test:

```bash
python3 {baseDir}/scripts/acceptance_test.py "cat:cs.CL AND retrieval augmented generation" --max_pages 1
```

This script performs:

- arXiv search
- first-result PDF download
- PDF parsing
- JSON health checks for all three stages

If `ok=true` and `data.checks.all_ok=true`, the skill is usable end to end in the current environment.
