# CreditRadar

An AI credit committee for Indian corporate lending. Claude plays three roles
(Analyst, Skeptic, Chair) over a company's annual report; this MCP server gives
it tested tools for every calculation: financial ratios, forensic accounting
scores and governance red flags.

## Layout

- `server.py`: MCP server entry point; registers the tools
- `ratios.py`: financial ratios (liquidity, leverage, coverage, cash flow, receivables)
- `forensics.py`: Altman Z''-score and Beneish M-score
- `governance.py`: governance checklist
- `raw_reports/`: annual-report PDFs and trimmed `*_key.pdf` copies (git-ignored)
- `trim.py`: cuts a report down to the pages the committee needs
- `data/`: extracted figures per company and year, each with its page number
- `reports/`: generated output
- `tests/`: pytest tests

## Rules

- Never use `print()` in server code. Stdout carries the MCP protocol, and
  stray output corrupts it. Log to stderr (e.g. the `logging` module) instead.
- Python 3.14.
- The virtual environment is at `.venv`. Install with
  `.venv/bin/pip install -r requirements.txt`; run tests with
  `.venv/bin/python -m pytest`.
- Every figure and red flag must carry the page number it came from.
- No hindsight: judge a company only on information in that year's report.
- Formulas live in Python; Claude never does the arithmetic itself.
- Thresholds are rules of thumb; keep them in one place and state them openly.
