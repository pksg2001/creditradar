# CreditRadar

**An AI credit committee for Indian corporate lending.** CreditRadar reads a company's annual report, debates the credit risk the way a bank's credit committee does, and writes a credit memo where every figure and red flag links to a page in the report.

Built on Claude with the Model Context Protocol (MCP): Claude does the reading and judgement, tested Python does every calculation.

## Problem Statement

- Credit analysts usually see a borrower's stress only after it shows up in missed payments, when the lender has little room left to act.
- Warning signs are often already in the annual report 1 to 2 years earlier, but they're spread across 300+ pages of statements, notes and auditor remarks.
- Ratios like debt-to-equity and interest coverage only capture what the numbers show, and those numbers can look healthy while hiding pressure underneath.
- Governance risks such as promoter share pledging, loans to group companies, auditor qualifications and large contingent liabilities sit in the text, not the ratios.
- CreditRadar reads both the numbers and the fine print, so an analyst gets an early, evidence-backed warning instead of a late surprise.

**Why not just upload the PDF to an AI assistant?** See [docs/WHY_CREDITRADAR.md](docs/WHY_CREDITRADAR.md).

**How were the governance thresholds chosen?** See [docs/GOVERNANCE_RULES.md](docs/GOVERNANCE_RULES.md).

## How it works

| Step | Who | What happens |
| --- | --- | --- |
| 1 | Analyst (Claude) | Reads the annual report, extracts figures with page numbers, builds the lending case |
| 2 | CreditRadar tools (Python, via MCP) | Compute ratios, forensic scores and governance flags, the same way every time |
| 3 | Skeptic (Claude) | Attacks the analyst's case: hidden related-party loans, auditor remarks, claims the numbers contradict |
| 4 | Chair (Claude) | Weighs both sides and records a verdict: Lend, Lend with conditions, or Decline |

**Why this design:** the AI never does arithmetic, every claim carries a page reference, and a dedicated skeptic stops a single AI pass from agreeing with itself.

## Backtest

The committee is tested only on reports published **before** trouble surfaced:

| Company | Report | Outcome later |
| --- | --- | --- |
| Jet Airways | FY2017-18 | Stopped flying, April 2019 |
| Cox & Kings | FY2017-18 | Insolvency, October 2019 |
| Future Retail | FY2018-19 | Loan default in 2020, insolvency July 2022 |
| Asian Paints | FY2017-18 | Healthy (control) |
| Titan | FY2017-18 | Healthy (control) |

### Results

| Company | Outcome | Altman Z'' alone | Committee verdict | Recognised by the model? |
| --- | --- | --- | --- | --- |
| Jet Airways | Failed | Distress | **Decline** (high confidence) | Yes |
| Cox & Kings | Failed | **Safe** | **Decline** (medium) | No |
| Future Retail | Failed | **Safe** (just above the line) | **Decline** (medium) | No |
| Titan | Healthy | Safe | Lend with conditions (medium) | Yes |
| Asian Paints | Healthy | Safe | Lend with conditions (2 runs: high, medium) | Yes |

All three failed companies were declined and neither healthy company was. The most informative cases are Cox & Kings and Future Retail: a distress score alone called both safe and the model did not recognise either, yet the committee declined both. In each, reported profit was not turning into cash while short-term borrowing roughly doubled and promoter pledges rose. Every run is in [reports/scorecard.md](reports/scorecard.md), with the full reasoning in [reports/verdicts.json](reports/verdicts.json).

### Limits

- **Five companies cannot establish accuracy.** This is a proof of concept.
- **Hiding names did not fully work.** The committee saw no names, years or amounts, yet the model guessed three of the five companies correctly, so those verdicts may reflect what it already knew.
- **The cases are clear-cut:** well-known failures and strong companies, not average borrowers.
- **No loan request was given** (amount, purpose, security), so a plain "Lend" was unlikely for any company.
- **One model plays all three roles** in one conversation; they are not independent reviewers.
- **Future Retail failed later, and not only for reasons visible in this report.** COVID-19 and a legal dispute with Amazon came in between, so the verdict shows the company was already fragile, not that its failure was predicted.
- One Asian Paints run may have followed another case in the same chat; it was repeated in a new chat with the same verdict.

## Adding a company

1. Trim the annual report to its key pages with `trim.py`.
2. In Claude Desktop, attach the PDF and run the `extract_financials` prompt, then `extract_governance`. The second one also creates an anonymous case file and gives its letter.
3. In a **new chat** with web search off and nothing attached, run `credit_committee` with that letter.
4. For a backtest, record what happened afterwards with `python backtest.py E failed` (or `healthy`), which also rebuilds the scorecard.

Once a case has a verdict, its data is locked. To correct an error, run `python backtest.py withdraw E "reason"`; the case stays visible on the scorecard and the company can be added again under a new letter.

Non-financial companies only: the scores do not suit banks or NBFCs.

## Status

- [x] MCP server connected to Claude Desktop: 18 tools, 3 prompts, 2 resources
- [x] 6 credit ratios with RED / AMBER / GREEN status and stated rules
- [x] Forensic scores: Altman Z'' (bankruptcy risk) and Beneish M (earnings manipulation), with the drivers behind each score
- [x] Evidence-linked data extraction: every figure saved with its printed page number and source; incomplete data refused
- [x] Governance red flags with quoted evidence: pledging, related-party exposure, auditor remarks, contingent liabilities, restatements
- [x] Thresholds anchored to Indian regulation where one exists ([docs/GOVERNANCE_RULES.md](docs/GOVERNANCE_RULES.md))
- [x] 5 companies extracted, with figures cross-checked against the reports
- [x] 84 automated tests
- [x] Governance extracted for all 5 companies
- [x] Credit committee workflow (Analyst, Skeptic, Chair) on anonymous case files; every RED flag must be reviewed
- [x] Committee verdicts for all 5 cases
- [x] Backtest scorecard
- [ ] Baseline: the same task without CreditRadar

## Built with

Claude Desktop (Pro plan), MCP Python SDK, Python 3.14, pytest.
