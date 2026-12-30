# CreditRadar

**An AI credit committee for Indian corporate lending.** CreditRadar reads a company's annual report, debates the credit risk the way a bank's credit committee does, and writes a credit memo whose figures and red flags link to pages in the report.

Built on Claude with the Model Context Protocol (MCP): Claude does the reading and judgement, tested Python calculates every score.

## Results

Each company was judged on a single annual report. For the three that failed, it was published **before** the failure. The company name, the year and all rupee amounts were hidden from the committee.

| Company | Outcome | Altman Z'' alone | Committee verdict | Recognised by the model? |
| --- | --- | --- | --- | --- |
| Jet Airways | Failed | Distress | **Decline** (high confidence) | Yes |
| Cox & Kings | Failed | **Safe** | **Decline** (medium) | No |
| Future Retail | Failed | **Safe** (just above the line) | **Decline** (medium) | No |
| Titan | Healthy | Safe | Lend with conditions (medium) | Yes |
| Asian Paints | Healthy | Safe | Lend with conditions (2 runs: high, medium) | Yes |

All three failed companies were declined and neither healthy company was. The most informative cases are Cox & Kings and Future Retail: a distress score alone called both safe and the model did not recognise either, yet the committee declined both. In each, reported profit was not turning into cash while short-term borrowing roughly doubled and promoter pledges rose. Every run is in [reports/scorecard.md](reports/scorecard.md), and each company has a [credit memo](reports/memos).

Example: [the Future Retail memo](reports/memos/futureretail_FY2019.md), where profit jumped to 733 crore while operations used up 302 crore of cash.

### Limits

- **Five companies cannot establish accuracy.** This is a proof of concept.
- **Hiding names did not fully work.** The committee saw no names, years or amounts, yet the model guessed three of the five companies correctly, so those verdicts may reflect what it already knew.
- **The cases are clear-cut:** well-known failures and strong companies, not average borrowers.
- **No loan request was given** (amount, purpose, security), so a plain "Lend" was unlikely for any company.
- **One model plays all three roles** in one conversation; they are not independent reviewers.
- **Future Retail failed later, and not only for reasons visible in this report.** COVID-19 and a legal dispute with Amazon came in between, so the verdict shows the company was already fragile, not that its failure was predicted.
- One Asian Paints run may have followed another case in the same chat; it was repeated in a new chat with the same verdict.
- Thresholds are rules of thumb, partly anchored to Indian regulation. Figures are extracted by AI and cross-checked against the reports.

## Problem Statement

- Credit analysts usually see a borrower's stress only after it shows up in missed payments, when the lender has little room left to act.
- Warning signs are often already in the annual report 1 to 2 years earlier, but they're spread across 300+ pages of statements, notes and auditor remarks.
- Ratios like debt-to-equity and interest coverage only capture what the numbers show, and those numbers can look healthy while hiding pressure underneath.
- Governance risks such as promoter share pledging, loans to group companies, auditor qualifications and large contingent liabilities sit in the text, not the ratios.
- CreditRadar reads both the numbers and the fine print, so an analyst gets an early, evidence-backed warning instead of a late surprise.

## How it works

```mermaid
flowchart TD
    A["Annual report (PDF)"] --> B["1. READ: Claude<br/>20 figures and 5 governance findings,<br/>each with its page number"]
    B --> C["2. CALCULATE: Python<br/>Ratios, Altman Z'', Beneish M,<br/>RED / AMBER / GREEN flags"]
    C --> D["3. HIDE: Python<br/>Removes the name, year and rupee amounts"]
    D --> E["4. DEBATE: Claude, in a new chat"]
    E --> F["Analyst<br/>Why lend?"]
    F --> G["Skeptic<br/>Why not?"]
    G --> H["Chair<br/>Decides"]
    H --> I{"Every RED flag<br/>reviewed?"}
    I -- "No: refused" --> H
    I -- Yes --> J["5. RECORD: Python<br/>Lend / Lend with conditions / Decline"]
    J --> K["Credit memo"]
    J --> L["Scorecard: compared with<br/>what really happened"]

    classDef ai fill:#e4deff,stroke:#6b5bd2,color:#1f1a3d
    classDef py fill:#d3f0e6,stroke:#1f8a68,color:#0d3b2c
    classDef io fill:#f1efe8,stroke:#7a786f,color:#2c2b27
    class B,E,F,G,H ai
    class C,D,I,J py
    class A,K,L io
```

Purple steps are Claude (reading and judgement). Green steps are Python (calculation and rules).

| Step | Who | What happens |
| --- | --- | --- |
| 1. Read | Claude | Extracts 20 figures for two years, each with its page, and 5 governance findings, each with a page and a quote |
| 2. Calculate | Python tools, via MCP | Computes 6 ratios, Altman Z'', Beneish M and governance flags, the same way every time |
| 3. Hide | Python | Builds an anonymous case file: no name, year or rupee amounts |
| 4. Debate | Claude as Analyst, Skeptic, Chair | Argues for the loan, attacks that case, then decides: Lend, Lend with conditions, or Decline |
| 5. Record | Python | Refuses a verdict unless every RED flag is reviewed, then writes the memo and scorecard |

- **Method:** [docs/METHOD.md](docs/METHOD.md)
- **Where the governance thresholds come from:** [docs/GOVERNANCE_RULES.md](docs/GOVERNANCE_RULES.md)
- **Why not just upload the PDF to an AI assistant?** [docs/WHY_CREDITRADAR.md](docs/WHY_CREDITRADAR.md), including a baseline test in which plain Claude did well

## Setup

Needs Python 3.10 or newer and Claude Desktop.

```bash
git clone https://github.com/pksg2001/creditradar.git
cd creditradar
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest
```

In Claude Desktop, open Settings, Developer, Edit Config, add this with your own full paths, then restart the app:

```json
{
  "mcpServers": {
    "creditradar": {
      "command": "/full/path/to/creditradar/.venv/bin/python",
      "args": ["/full/path/to/creditradar/server.py"]
    }
  }
}
```

Annual reports are not included. Download them from BSE India or the company's investor page.

## Adding a company

1. Trim the annual report to its key pages with `trim.py`.
2. In Claude Desktop, attach the PDF and run the `extract_financials` prompt, then `extract_governance`. The second one also creates an anonymous case file and gives its letter.
3. In a **new chat** with web search off and nothing attached, run `credit_committee` with that letter.
4. For a backtest, record what happened afterwards with `python backtest.py E failed` (or `healthy`), which also rebuilds the scorecard. `python memos.py` writes the credit memos.

Once a case has a verdict, its data is locked. To correct an error, run `python backtest.py withdraw E "reason"`; the case stays visible on the scorecard and the company can be added again under a new letter.

Non-financial companies only: the scores do not suit banks or NBFCs.

## Status

Working: 18 MCP tools, 3 prompts and 2 resources; 90 automated tests; 5 companies judged.

Possible next steps: a standard loan request in every case file; capital spending and dividends as context; less famous, average companies; checking management's claims against the numbers; separate reviewers instead of one conversation.

## Built with

Claude Desktop (Pro plan), MCP Python SDK, Python 3.14, pytest. Courses completed for this project on Anthropic Academy: AI Fluency: Framework & Foundations, Introduction to Model Context Protocol, Claude Code in Action.
