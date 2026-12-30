# Why CreditRadar, and not just "upload the PDF and ask an AI"?

**Short answer:** for a one-off quick read, asking Claude directly is fine. Lending needs more than a quick read: every borrower must be judged by the **same method**, with **checkable evidence**, a **saved record**, and a way to **measure** whether the method works. Arithmetic is not the reason: in the test below, plain Claude calculated correctly. CreditRadar provides those; Claude provides the reading and judgement.

## In one paragraph

An AI assistant is a capable analyst, but lenders do not let even their best analysts use their own formulas and thresholds for each borrower. CreditRadar plays the role of the credit policy, the standard model and the credit file: fixed definitions, tested calculations, page-cited evidence and saved data. That is what makes decisions consistent across borrowers, and what makes it possible to backtest the method on companies that later failed.

## What each approach gives you

| Need | Plain AI assistant with a PDF | With CreditRadar |
| --- | --- | --- |
| Same method every time | Definitions can change between chats: in the test below, "cost of sales" for one company was 14,017 crore in two runs and 20,436 crore in another | One written checklist, and the figures chosen are saved once and reused |
| Correct maths | Correct in all three test runs | Correct, and the formulas are open to inspection and covered by automated tests |
| Same thresholds | "Is 1.3x interest cover bad?" can be answered differently on different days | Thresholds written down in one place (`ratios.py`, `forensics.py`), visible and changeable |
| Evidence | Cites pages well when asked | Every figure must carry its printed page number and source, or the save is refused (`schema.py`) |
| Memory | Lost when the chat ends | Saved per company and year in `data/`, reusable and version-controlled |
| Comparison and proof | Five separate chats cannot be compared fairly | All companies on one method, which makes a backtest scorecard possible |
| Effort and cost | Re-reads 30 pages every time a question is asked | Reads the report once; every later check runs on the saved figures |

## Who does what

| Claude (the AI) | CreditRadar (the code) |
| --- | --- |
| Reads the annual report, including scanned or broken-text pages, using vision | Defines the 20 figures needed and where to find them |
| Makes extraction judgement calls (what counts as debt, revenue net of excise duty, what to exclude) and records them in notes | Rejects data with missing figures or pages |
| Interprets results: is a RED flag real or a false alarm? | Calculates every ratio and score exactly, the same way every time |
| Reads governance text (pledges, related-party loans, auditor remarks) | Saves the evidence trail and runs the backtest |
| Debates and decides as Analyst, Skeptic and Chair | Keeps thresholds and the method visible and version-controlled |

Each covers the other's gap: code alone cannot read a report or judge a red flag, and separate AI chats leave no common method or record to measure.

## The analogy

| In a bank | In CreditRadar |
| --- | --- |
| Credit analyst | Claude (Analyst role) |
| Credit policy manual | Thresholds and rules in the code |
| Standard Excel credit model | `ratios.py`, `forensics.py`, `compute_all` |
| Borrower's credit file | `data/<company>_<FY>.json` with page references |
| Credit committee | Analyst, Skeptic and Chair prompts |
| Model validation by the risk team | Tests, spot-checks and the backtest |

## Evidence from this project

- **Arithmetic and definitions:** extraction choices are recorded in each figure's `note` (for example Titan's gold on loan treated as short-term borrowing), so a reviewer can see and challenge every definition.
- **Spot-checks:** a sample of each company's extracted figures was compared with the report pages in a separate AI-assisted pass. The sampled values matched. The pass also found two definition differences (revenue gross of excise duty for Titan and Asian Paints; Titan's retained earnings without the general reserve), which were corrected so that every company follows the same rules.
- **Why judgement is still needed:** the Beneish M-score flags Titan, a healthy company, as RED (-1.38 against a threshold of -1.78). The report offers context a formula cannot weigh: cash was absorbed by a 943 crore rise in inventories and 263 crore of gold-loan repayments, both inside operating cash flow (p.125), and receivables rose from a very small base (about 3 to 4.5 days of sales). No single item explains the flag: adjusting only for the gold loan (-1.51) or only for receivables (-1.73) leaves it RED; adjusting for both gives -1.86. Deciding whether that is a real risk or a false alarm takes a reader, not a threshold.

## Baseline test: plain Claude without CreditRadar

The same prompt and the same trimmed Jet Airways FY2017-18 report were given to Claude in three separate chats, with CreditRadar and web search off. The full answers are in [reports/baseline](../reports/baseline).

| | Altman Z'' | Beneish M | What was counted as cost of sales | Gross margin | Fixed assets |
| --- | --- | --- | --- | --- | --- |
| Plain Claude, run 1 | -3.68 | -3.23 | Fuel, leases, maintenance, landing: 14,017 crore | 39.8% | Includes work in progress |
| Plain Claude, run 2 | -3.68 | -3.19 | Fuel, leases, all staff, all other expenses: 20,436 crore | 12.2% | Excludes it |
| Plain Claude, run 3 | -3.68 | -3.23 | Same as run 1 | 39.8% | Includes work in progress |
| CreditRadar | -3.67 | -3.44 | Fuel only: 6,953 crore | 70.1% | Excludes it |

**What plain Claude did well.** The arithmetic was right in every run, inputs were page-cited, judgement calls were disclosed, and all three runs reached CreditRadar's conclusions: deep distress, and no sign of manipulation. The Altman difference (0.01) comes from CreditRadar adding the small general reserve.

**What changed between runs.** One run in three defined cost of sales differently, moving gross margin from 40% to 12% for the same company and year. The final scores stayed close partly because the higher margin index was offset by a lower asset-quality index. The distress cut-off quoted also varied (4.15 or 4.35).

**What this shows, and does not show.** For one company, plain Claude is a good choice. Comparing several companies needs the same definitions each time. The test does not show that the differences change a conclusion: Jet Airways is far from every cut-off, and borderline companies were not tested. It is three runs on one report.

**A weakness it exposed in CreditRadar.** Counting only fuel as an airline's cost of sales is narrow; leases, maintenance and landing fees are also direct costs, and the runs that included them made the better choice. The recorded figures were left unchanged because the committee's verdict was based on them.

## When plain AI is the better choice

- A quick, one-off read of a single company.
- Exploring a question you have not yet decided how to measure.
- Summarising qualitative sections such as the chairman's letter.

CreditRadar is for decisions that must be **consistent, explainable and measurable**: lending, credit monitoring and screening many borrowers.

## Common questions

- **"Couldn't you just write a better prompt?"** A prompt can ask for consistency; it cannot enforce it. Code can refuse data without page numbers and saves the definitions used. The baseline test shows why that matters: an identical prompt still produced different definitions.
- **"Isn't the AI still extracting the numbers, so it can still be wrong?"** Yes. That is why every figure carries its page, the schema rejects incomplete data, and a sample of each company's figures is cross-checked against the report. Errors become visible and checkable instead of hidden.
- **"How would this scale to 500 companies?"** Serve reports from the server instead of attaching them, process in batches, and send only flagged or low-confidence cases to a human reviewer.
