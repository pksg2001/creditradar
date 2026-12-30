I'll check the key statement pages against the original PDF, then compute both scores in code, including how far they move under different classification choices.

**Jet Airways, standalone, FY2017-18**
- **Altman Z'' = −3.68:** deep in the distress zone (below 4.15).
- **Beneish M = −3.23:** below the −1.78 cut-off, so no manipulation flag.

The formulas and cut-offs are the standard published ones; every figure comes from your PDF.

## Inputs (₹ lakhs)

Page numbers are the printed ones, with the PDF page in brackets.

| Input | FY18 | FY17 | Page |
|---|---|---|---|
| Total current assets | 705,345 | 533,494 | 88 (15) |
| Total current liabilities | 1,418,925 | 1,170,391 | 88 (15) |
| Total assets | 1,250,123 | 1,264,827 | 88 (15) |
| Total liabilities | 1,974,323 | 1,912,414 | 88 (15) |
| Total equity (book value) | (724,200) | not used | 88 (15) |
| Trade receivables | 127,935 | 133,362 | 88 (15) |
| Property, plant and equipment (PP&E) | 289,127 | 485,955 | 88 (15) |
| Capital work-in-progress | 2,474 | 70,930 | 88 (15) |
| Non-current borrowings | 508,556 | 696,785 | 88 (15) |
| Retained earnings | (1,087,768) | not used | 112 (20) |
| Revenue from operations | 2,328,653 | 2,155,235 | 89 (16) |
| Loss before tax | (76,762) | not used | 89 (16) |
| Finance cost | 84,286 | not used | 89 (16) |
| Loss for the year | (76,762) | not used | 89 (16) |
| Depreciation and amortisation | 62,057 | 67,090 | 89 (16) |
| Selling and distribution expenses | 282,632 | 253,105 | 89 (16) |
| Aircraft fuel | 695,325 | 547,378 | 89 (16) |
| Aircraft and engine lease rentals | 231,621 | 227,800 | 89 (16) |
| Maintenance cost | 237,517 | 194,396 | 50 (7) |
| Landing and navigation | 237,188 | 203,370 | 50 (7) |
| Net operating cash flow | 169,764 | not used | 90 (17) |

**Derived figures**
- Working capital: 705,345 − 1,418,925 = **(713,580)**
- EBIT: −76,762 + 84,286 = **7,524**
- Cost of sales (fuel + leases + maintenance + landing): **1,401,651** in FY18 and **1,172,944** in FY17
- Gross margin: **39.81%** in FY18 and **45.58%** in FY17

## 1. Altman Z''-score

Z'' = 3.25 + 6.56·X1 + 3.26·X2 + 6.72·X3 + 1.05·X4

| Ratio | Value | Weighted |
|---|---|---|
| Constant | | 3.250 |
| X1: working capital / total assets | −0.5708 | −3.744 |
| X2: retained earnings / total assets | −0.8701 | −2.837 |
| X3: EBIT / total assets | 0.0060 | 0.040 |
| X4: book equity / total liabilities | −0.3668 | −0.385 |
| **Z''** | | **−3.68** |

**What it means:** above 5.85 is safe and below 4.15 is distress. Jet is far below the distress line.
- Current liabilities are twice current assets, and accumulated losses are 87% of total assets.
- EBIT is positive only because of ₹67,184 lakhs of other income (p. 89). Without it, Z'' falls to −4.04.
- The auditors also drew attention to the going-concern assumption (p. 81).

## 2. Beneish M-score

| Variable | Value | Coefficient | Weighted |
|---|---|---|---|
| Constant | | | −4.840 |
| DSRI (receivables / sales) | 0.888 | 0.920 | 0.817 |
| GMI (gross margin) | 1.145 | 0.528 | 0.605 |
| AQI (asset quality) | 1.468 | 0.404 | 0.593 |
| SGI (sales growth) | 1.080 | 0.892 | 0.964 |
| DEPI (depreciation rate) | 0.613 | 0.115 | 0.070 |
| SGAI (selling expenses / sales) | 1.034 | −0.172 | −0.178 |
| TATA (accruals / total assets) | −0.197 | 4.679 | −0.923 |
| LVGI (leverage) | 1.044 | −0.327 | −0.342 |
| **M** | | | **−3.23** |

**What it means:** the model does not class Jet as a likely earnings manipulator. This is a statistical screen, not proof of clean accounts.
- **Accruals:** the low score owes a lot to TATA. Operating cash flow was positive largely because payables and other liabilities rose by ₹205,692 lakhs (p. 90). That can reflect delayed payments as easily as good earnings quality. With TATA set to zero, M would be −2.31, still not flagged.
- **Warning signs:** the falling gross margin (GMI) and weaker asset quality (AQI) are both above 1.

## Judgement calls
- **Cost of sales:** Jet reports no such line, so I used the four direct flying costs. Employee costs are excluded because the report does not split crew from office staff.
- **Selling and administrative costs:** I used only selling and distribution expenses, because the notes that break down other expenses are not in your PDF.
- **PP&E:** I included capital work-in-progress. Assets held for sale (₹172,891 lakhs) stay in current assets, as reported. Excluding them would lower Z'' to −4.58.
- **Sensitivity:** across the alternative cost and asset classifications I tested, M ranged from −3.39 to −3.03. The conclusion never changed.

**Taken together:** the scores point to a *precarious* balance sheet rather than *spurious* earnings. For example, a shop can keep honest books and still be close to *insolvency*.

**Word meanings**
- **Precarious:** unstable, likely to fail
- **Spurious:** false, not genuine
- **Insolvency:** being unable to pay debts

This is analysis of reported figures, not investment advice.