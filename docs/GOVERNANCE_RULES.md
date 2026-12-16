# How CreditRadar's governance rules and numbers were decided

Every governance rule in CreditRadar is either **anchored to an Indian regulation**, **defined by a category in auditing standards**, or **openly labelled as analyst judgement**. The rules live in one place, `GOVERNANCE_RULES` in `governance.py`, and each carries its `basis` and `source`, so Claude can quote them (via the `creditradar://thresholds` resource) and a reviewer can challenge them.

## Principles used to set the numbers

1. **Anchor to regulation where it exists.** If an Indian regulator already says when something becomes significant, use that level instead of inventing one.
2. **Label judgement honestly.** Where no anchor exists, the rule says "analyst judgement" in the code and in this document.
3. **Decide on principle, not on results.** Thresholds are changed only for a reason that would hold without knowing which companies failed. Tuning numbers until the failed companies turn RED and the healthy ones turn GREEN would be overfitting, and would make the backtest meaningless.
4. **Measure against scale.** Rupee amounts are compared with net worth, because ₹1,000 crore is huge for one company and small for another.
5. **Keep a record.** Every change is listed in the version history below, with its reason.

## The rules

### 1. Promoter pledging

| Status | Rule |
| --- | --- |
| RED | Pledged shares ≥ 50% of promoter holding, **or** ≥ 20% of the company's total share capital, **or** pledged % up more than 5 points in a year |
| AMBER | Any pledged promoter shares |
| GREEN | None pledged |

- **Basis:** regulatory anchor.
- **Source:** [SEBI circular SEBI/HO/CFD/DCR1/CIR/P/2019/90, 7 August 2019](https://www.sebi.gov.in/legal/circulars/aug-2019/disclosure-of-reasons-for-encumbrance-by-promoter-of-listed-companies_43837.html). From 1 October 2019, promoters must disclose detailed reasons for encumbrance once it reaches 50% of their shareholding or 20% of the company's total share capital. These are the levels at which the regulator considers pledging significant.
- **Judgement part:** the +5 point rise. A fast increase signals growing stress even below SEBI's levels.
- **Note on timing:** the circular came after the FY2018 reports in the backtest. Using it is not hindsight about any company; it is the regulator's view of when pledging becomes significant, applied identically to every company.

### 2. Related-party exposure (loans, advances and guarantees to group companies, promoters and key management)

| Status | Rule |
| --- | --- |
| RED | More than 60% of net worth |
| AMBER | More than 10% of net worth |
| GREEN | 10% or less |
| RED (always) | Any exposure when net worth is zero or negative |

- **Basis:** regulatory scale reference (RED) plus analyst judgement (AMBER).
- **Source for RED:** [Companies Act 2013, section 186(2)](https://www.incometaxindia.gov.in/w/section-186-98). Loans, guarantees and investments beyond the higher of 60% of paid-up capital, free reserves and securities premium, or 100% of free reserves and securities premium, need a shareholders' special resolution. CreditRadar uses net worth as a close proxy for that base.
- **Caveat:** section 186 has exemptions (for example some loans to wholly owned subsidiaries), so CreditRadar uses it as a **scale reference**, meaning "lending at the level where Indian company law normally asks shareholders' permission", not as a legal finding of breach.
- **Source for AMBER:** analyst judgement, echoing the 10% materiality idea in SEBI's related-party rules ([LODR Regulation 23](https://ca2013.com/lodr-regulation-23/)). SEBI's test applies to transactions measured against turnover, so the analogy is loose and is stated as such.
- **Counting rule:** only money lent, advanced or guaranteed counts, not ordinary sales or purchases with related parties.

### 3. Auditor concerns

| Status | Rule |
| --- | --- |
| RED | Modified opinion (qualified, adverse or disclaimer), going-concern doubt, or CARO reports a default on loans or interest |
| AMBER | Emphasis of matter |
| GREEN | Clean (unmodified) opinion |

- **Basis:** categorical. These outcomes are defined by auditing standards and the Companies (Auditor's Report) Order (CARO). No number is involved.
- **Lesson from the backtest:** Cox & Kings had a clean audit opinion and still collapsed. A GREEN here is not a clean bill of health on its own.

### 4. Contingent liabilities

| Status | Rule |
| --- | --- |
| RED | More than 25% of net worth |
| AMBER | More than 10% of net worth |
| GREEN | 10% or less |

- **Basis:** analyst judgement. No regulatory threshold was found.
- **Reasoning:** a quarter of the owners' cushion depending on disputes and guarantees going the company's way is a level a lender would want explained.
- **Known overlap:** corporate guarantees given to group companies can appear both here and under related-party exposure. The two flags are then not independent, and the committee's Skeptic should say so.
- **To revisit:** with a larger sample of companies.

### 5. Restated or corrected figures

| Status | Kind of restatement |
| --- | --- |
| RED | **Corrigendum** (notice correcting a published report) or **error correction** (prior-period error) |
| AMBER | **Accounting policy change** applied retrospectively |
| GREEN (noted) | **Business combination** (comparatives restated for a merger or amalgamation) or **regrouping** (presentation only) |
| RED | A restatement whose kind was not recorded (cautious default) |
| GREEN | None found |

- **Basis:** categorical, following accounting standards.
- **Source:** Ind AS 8 distinguishes correcting prior-period **errors** from changing accounting **policies**; Ind AS 103 can **require** comparatives to be restated after a business combination. Only corrections of published figures question their reliability.
- **How it is recorded:** Claude records the `kind` and quotes the words that show it; the code applies the table above.
- **Judgement left to the committee:** whether a correction is material (a typo in a note versus changed cash-flow figures).

## Evidence rule (applies to all five)

Every finding must include the **printed page number** and a **short exact quote** from the report. A finding without a quote is refused by the schema. This stops the AI from inventing a concern it cannot point to.

## Version history

| Version | Change | Reason |
| --- | --- | --- |
| v1 | Pledging RED above 25% of promoter shares; related-party RED above 10% of net worth (AMBER 5%) | First-pass rules of thumb, chosen by the author |
| v2 | Pledging re-anchored to SEBI's 50% of holding / 20% of total capital levels; related-party RED re-anchored to the Companies Act s.186 scale (60%), AMBER raised to 10%; every rule given a `basis` and `source` | Replace unexplained numbers with regulatory anchors where they exist. Made on principle, not to change any company's result: Cox & Kings is RED under both versions |
| v3 | Restatements scored by kind: corrigendum or error correction RED; policy change AMBER; merger restatement or regrouping GREEN (noted) | v2 treated every restatement as RED, including restatements that accounting standards require after a merger (Ind AS 103). Separating them follows the standards' own distinction (Ind AS 8 vs Ind AS 103). Cox & Kings' corrigendum remains RED; Asian Paints' amalgamation restatement becomes GREEN |

## What would change these rules

- A larger backtest showing a rule raises too many false alarms on healthy companies, or misses failures.
- A change in the underlying regulation.
- Sector differences (for example, holding companies naturally lend to subsidiaries), which would justify sector-specific thresholds.

Any change must be recorded in the version history with its reason.

## Summary

Every governance rule is either anchored to Indian regulation (SEBI's 2019 pledge-disclosure levels, the Companies Act section 186 limit on inter-corporate lending), defined by auditing categories, or openly labelled as analyst judgement. Thresholds are changed only on principle, never to improve backtest results, and every change is recorded in the version history with its reason.
