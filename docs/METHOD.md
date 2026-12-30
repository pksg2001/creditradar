# The CreditRadar credit method

CreditRadar judges a borrower the way a bank's credit committee does: on numbers, on behaviour, and on evidence.

## Principles
1. **Evidence first.** Every figure carries the page it came from; every governance finding carries a page and a quote.
2. **No hindsight.** A company is judged only on information in that year's annual report.
3. **Same method for everyone.** Definitions, formulas and thresholds are fixed in code and applied identically to every company.
4. **The AI reads and judges; the code calculates.** Claude never does the arithmetic.
5. **Flags are questions, not verdicts.** A RED flag means "explain this". The committee decides whether it is a real risk or a false alarm.

## What is checked
| Area | Checks | Question it answers |
| --- | --- | --- |
| Liquidity | Current ratio | Can it pay bills due this year? |
| Leverage | Debt-to-equity | How much is funded by lenders vs owners? |
| Debt service | Interest coverage, DSCR | Can operations pay interest and principal? |
| Earnings quality | Cash-flow quality, receivable days | Are profits turning into cash? |
| Distress | Altman Z'' (emerging-markets) | Is it heading towards bankruptcy? |
| Manipulation | Beneish M-score | Could reported earnings be overstated? |
| Governance | Pledging, related-party exposure, auditor, contingent liabilities, restatements | Can we trust the people and the numbers? |

## How the committee works
The committee sees an anonymous case file: no name, year or rupee amounts.

1. **Analyst** makes the strongest honest case for lending.
2. **Skeptic** challenges the analyst: which healthy-looking numbers mislead, what is counted twice, and what the case file does not show.
3. **Chair** reviews every RED flag, weighs both sides and decides: Lend, Lend with conditions, or Decline, with conditions and the evidence behind them.

## How the thresholds were chosen
See [GOVERNANCE_RULES.md](GOVERNANCE_RULES.md): each governance rule is anchored to Indian regulation, defined by auditing categories, or labelled as analyst judgement.

## Known limits
- Thresholds are rules of thumb for Indian non-financial companies, not regulatory limits.
- Not designed for banks or NBFCs.
- Figures are read by AI from annual reports and a sample is cross-checked against the report pages.
- A small backtest shows the method can work; it does not prove its accuracy.
