# Why CreditRadar, and not just "upload the PDF and ask an AI"?

**Short answer:** for a one-off quick read, asking Claude directly is fine. Lending needs more than a quick read: every borrower must be judged by the **same method**, with **exact maths**, **checkable evidence**, a **saved record**, and a way to **measure** whether the method works. CreditRadar provides those; Claude provides the reading and judgement.

## In one paragraph

An AI assistant is a capable analyst, but lenders do not let even their best analysts use their own formulas and thresholds for each borrower. CreditRadar plays the role of the credit policy, the standard model and the credit file: fixed definitions, tested calculations, page-cited evidence and saved data. That is what makes decisions consistent across borrowers, and what makes it possible to backtest the method on companies that later failed.

## What each approach gives you

| Need | Plain AI assistant with a PDF | With CreditRadar |
| --- | --- | --- |
| Same method every time | Defines terms its own way each time (is gold on loan "debt"? EBIT before or after exceptional items?) | Definitions fixed in code; every company measured the same way |
| Exact maths | Beneish M needs 24 inputs and 8 sub-calculations; a language model can slip on arithmetic without anyone noticing | Tested Python (84 automated tests); same inputs always give the same answer |
| Same thresholds | "Is 1.3x interest cover bad?" can be answered differently on different days | Thresholds written down in one place (`ratios.py`, `forensics.py`), visible and changeable |
| Evidence | Cites pages if asked, sometimes | Every figure must carry its printed page number and source, or the save is refused (`schema.py`) |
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

Neither is enough alone: plain AI is inconsistent and cannot be measured; code alone cannot read a report or judge a red flag.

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
- **Baseline test (Day 6):** plain Claude, without CreditRadar, is asked three times in separate chats to calculate Altman Z'' and Beneish M for Jet Airways FY2018. Results are compared with each other and with CreditRadar's result (Altman Z'' = -3.67, using retained earnings + general reserve from Note 19; an earlier calculation using total other equity gave -2.76 because it wrongly included securities premium).

| Run | Altman Z'' | Beneish M | Inputs or definitions that differed |
| --- | --- | --- | --- |
| Plain Claude, run 1 | | | |
| Plain Claude, run 2 | | | |
| Plain Claude, run 3 | | | |
| CreditRadar | -3.67 | -3.44 | Fixed definitions, page-cited (retained earnings from Note 19, p.112) |

*Fill in after the Day 6 baseline test. Report the result honestly, whichever way it goes.*

## When plain AI is the better choice

- A quick, one-off read of a single company.
- Exploring a question you have not yet decided how to measure.
- Summarising qualitative sections such as the chairman's letter.

CreditRadar is for decisions that must be **consistent, explainable and measurable**: lending, credit monitoring and screening many borrowers.

## Common questions

- **"Couldn't you just write a better prompt?"** A prompt can ask for consistency; it cannot enforce it. Code can refuse data without page numbers and calculate the same way every time. Prompts also drift as wording changes; code is versioned and tested.
- **"Isn't the AI still extracting the numbers, so it can still be wrong?"** Yes. That is why every figure carries its page, the schema rejects incomplete data, and a sample of each company's figures is cross-checked against the report. Errors become visible and checkable instead of hidden.
- **"How would this scale to 500 companies?"** Serve reports from the server instead of attaching them, process in batches, and send only flagged or low-confidence cases to a human reviewer.
