# CreditRadar

An AI credit committee for Indian corporate lending. Claude plays three roles
(Analyst, Skeptic, Chair) over a company's annual report; this MCP server gives
it tested tools for every calculation: financial ratios, forensic accounting
scores and governance red flags.

## Layout

- `server.py`: MCP server entry point; registers tools, prompts and resources
- `ratios.py`: financial ratios (liquidity, leverage, coverage, cash flow, receivables)
- `forensics.py`: Altman Z''-score and Beneish M-score
- `governance.py`: governance scoring rules, each with its basis and source
- `schema.py`: data templates; every figure needs a page, every finding a page and quote
- `store.py`: save/load figures and governance findings; `compute_all` runs every check
- `committee.py`: creates anonymous case files (`add_case`) and records verdicts for the credit committee
- `backtest.py`: builds `reports/scorecard.md` from the verdicts; scoring rules are fixed in the file
- `memos.py`: writes `reports/memos/` from recorded verdicts
- `prompts.py`: one-click workflows (`extract_financials`, `extract_governance`, `credit_committee`)
- `resources.py`: documents Claude can read (`creditradar://thresholds`, `creditradar://method`)
- `docs/`: method, governance rules and design rationale
- `raw_reports/`: annual-report PDFs and trimmed `*_key.pdf` copies (git-ignored)
- `trim.py`: cuts a report down to the pages the committee needs
- `data/`: extracted figures and governance findings per company and year
- `data/committee/cases.json`: the key linking case letters to companies; no tool returns it
- `reports/`: generated output
- `logs/`: server log (git-ignored)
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
