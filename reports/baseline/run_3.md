I'll check the key statement pages by eye and run the arithmetic in code.

**For FY2017-18, Jet Airways' standalone Z''-score is −3.68 (severe financial distress) and its M-score is −3.23 (not flagged as a likely earnings manipulator).** The Z''-score uses only reported line items, apart from EBIT. The M-score needed a few classification choices, listed below.

## Inputs (₹ lakhs)

Page numbers are the ones printed in the report, with the PDF page in brackets.

| Input | FY18 | FY17 | Page | Used in |
|---|---|---|---|---|
| Total current assets | 705,345 | 533,494 | 88 (PDF 15) | Z, M |
| Total assets | 1,250,123 | 1,264,827 | 88 (PDF 15) | Z, M |
| Total current liabilities | 1,418,925 | 1,170,391 | 88 (PDF 15) | Z, M |
| Total liabilities | 1,974,323 | – | 88 (PDF 15) | Z |
| Total equity (book) | (724,200) | – | 88 (PDF 15) | Z |
| Retained earnings | (1,087,768) | – | 92, 112 (PDF 19, 20) | Z |
| Profit/(loss) before tax | (76,762) | – | 89 (PDF 16) | Z |
| Finance cost | 84,286 | – | 89 (PDF 16) | Z |
| Trade receivables | 127,935 | 133,362 | 88 (PDF 15) | M |
| Property, plant and equipment (PPE) | 289,127 | 485,955 | 88 (PDF 15) | M |
| Capital work-in-progress | 2,474 | 70,930 | 88 (PDF 15) | M |
| Non-current borrowings | 508,556 | 696,785 | 88 (PDF 15) | M |
| Revenue from operations | 2,328,653 | 2,155,235 | 89 (PDF 16) | M |
| Aircraft fuel | 695,325 | 547,378 | 89 (PDF 16) | M |
| Aircraft and engine lease rentals | 231,621 | 227,800 | 89 (PDF 16) | M |
| Maintenance cost | 237,517 | 194,396 | 50 (PDF 7) | M |
| Landing and navigation | 237,188 | 203,370 | 50 (PDF 7) | M |
| Selling and distribution | 282,632 | 253,105 | 89 (PDF 16) | M |
| Depreciation and amortisation | 62,057 | 67,090 | 89 (PDF 16) | M |
| Profit/(loss) for the year | (76,762) | – | 89 (PDF 16) | M |
| Net operating cash flow | 169,764 | – | 90 (PDF 17) | M |

**Derived figures**
- Working capital: 705,345 − 1,418,925 = **(713,580)**
- EBIT: −76,762 + 84,286 = **7,524**
- Direct operating cost, used as cost of sales: **1,401,651** (FY18) and **1,172,944** (FY17)

## 1. Altman Z''-score

| Ratio | Value | Weight | Contribution |
|---|---|---|---|
| Constant | – | – | 3.250 |
| X1: Working capital / total assets | −0.5708 | 6.56 | −3.744 |
| X2: Retained earnings / total assets | −0.8701 | 3.26 | −2.837 |
| X3: EBIT / total assets | 0.0060 | 6.72 | 0.040 |
| X4: Book equity / total liabilities | −0.3668 | 1.05 | −0.385 |
| **Z''-score** | | | **−3.68** |

## 2. Beneish M-score

| Index | Value | Weight | Contribution |
|---|---|---|---|
| Constant | – | – | −4.840 |
| DSRI (receivables) | 0.8879 | 0.920 | 0.817 |
| GMI (gross margin) | 1.1449 | 0.528 | 0.605 |
| AQI (asset quality) | 1.4684 | 0.404 | 0.593 |
| SGI (sales growth) | 1.0805 | 0.892 | 0.964 |
| DEPI (depreciation) | 0.6128 | 0.115 | 0.070 |
| SGAI (selling costs) | 1.0335 | −0.172 | −0.178 |
| TATA (accruals) | −0.1972 | 4.679 | −0.923 |
| LVGI (leverage) | 1.0444 | −0.327 | −0.342 |
| **M-score** | | | **−3.23** |

## What the scores mean

**Z'' = −3.68: deep in the distress zone.** With the 3.25 constant, below 4.35 is distress, 4.35 to 5.85 is grey, and above 5.85 is safe.
- Current liabilities are about twice current assets, and accumulated losses have left equity negative.
- EBIT is positive only because of ₹67,184 lakhs of other income. Excluding it, the score falls to −4.04.
- The auditors also drew attention to the going-concern assumption (p. 81, PDF 10).

**M = −3.23: below the usual −1.78 cutoff, and the stricter −2.22 one.** The model does not flag likely manipulation, but that is not proof of clean accounts.
- The most *exculpatory* input is TATA, because operating cash flow far exceeded profit.
- That cash came largely from a ₹205,692 lakh rise in payables and other liabilities (p. 90, PDF 17), so it signals strain rather than strength.
- With TATA set to zero, the score would be about −2.31, still below both cutoffs.

## Judgement calls in the M-score

- **Cost of sales:** The report has no such line, so I used fuel, leases, maintenance, and landing and navigation. Staff cost is in neither cost of sales nor SGAI, because the crew/office split isn't in this PDF.
- **SGAI:** I used selling and distribution expenses only, as administrative costs aren't shown separately.
- **PPE:** I included capital work-in-progress. The FY18 drop in PPE partly reflects ₹172,891 lakhs of assets held for sale, now in current assets, and this distorts AQI and DEPI.
- **Depreciation:** It includes amortisation, because the note splitting them isn't in this PDF.

I tested 102 combinations of alternative cost, SGA and PPE definitions. The M-score stayed between −3.44 and −2.99, so the conclusion doesn't change.

**Word meanings**
- *Exculpatory*: tending to clear someone of blame.
- *Accruals*: the part of profit not yet matched by cash. For example, a ticket sold on credit adds to profit today but to cash only later.