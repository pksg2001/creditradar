# CreditRadar

A Python MCP server for credit-risk analysis of Indian listed companies:
financial ratios, forensic accounting scores and governance red flags.

## Layout

- `server.py`: MCP server entry point; registers the tools
- `ratios.py`: financial ratios (liquidity, leverage, coverage, cash flow, receivables)
- `forensics.py`: Altman Z''-score and Beneish M-score
- `governance.py`: governance checklist
- `data/`: input files (e.g. annual-report PDFs)
- `reports/`: generated output
- `tests/`: pytest tests

## Rules

- Never use `print()` in server code. Stdout carries the MCP protocol, and
  stray output corrupts it. Log to stderr (e.g. the `logging` module) instead.
- Python 3.14.
- The virtual environment is at `.venv`. Install with
  `.venv/bin/pip install -r requirements.txt`; run tests with
  `.venv/bin/python -m pytest`.
