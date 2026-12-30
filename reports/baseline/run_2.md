I'll check the financial statement pages visually, then run the numbers in code.

**Z'' = −3.68 (deep in the distress zone) and M = −3.19 (not flagged as a likely manipulator).** The Z''-score inputs come straight from the report. The M-score needs one judgement, because Jet does not report cost of goods sold or SG&A.

## Inputs (₹ lakhs, standalone)

Page numbers are the printed ones, with the PDF page in brackets.

| Input | FY2017-18 | FY2016-17 | Page | Used in |
|---|---:|---:|---|---|
| Total assets | 1,250,123 | 1,264,827 | 88 (15) | Both |
| Current assets | 705,345 | 533,494 | 88 (15) | Both |
| Current liabilities | 1,418,925 | 1,170,391 | 88 (15) | Both |
| Retained earnings | (1,087,768) | – | 92 (19), 112 (20) | Z'' |
| Total equity (book) | (724,200) | – | 88 (15) | Z'' |
| Total liabilities | 1,974,323 | – | 88 (15) | Z'' |
| Loss before tax | (76,762) | – | 89 (16) | Z'' |
| Finance cost | 84,286 | – | 89 (16) | Z'' |
| **EBIT** (loss before tax + finance cost) | **7,524** | – | Calculated | Z'' |
| Revenue from operations | 2,328,653 | 2,155,235 | 89 (16) | M |
| Trade receivables | 127,935 | 133,362 | 88 (15) | M |
| Property, plant and equipment | 289,127 | 485,955 | 88 (15) | M |
| Non-current borrowings | 508,556 | 696,785 | 88 (15) | M |
| Depreciation and amortisation | 62,057 | 67,090 | 89 (16) | M |
| Aircraft fuel | 695,325 | 547,378 | 89 (16) | M |
| Aircraft and engine lease rentals | 231,621 | 227,800 | 89 (16) | M |
| Employee benefits | 299,535 | 289,001 | 89 (16) | M |
| Other expenses | 817,143 | 686,372 | 89 (16) | M |
| **Cost of sales proxy** (sum of the four lines above) | **2,043,624** | **1,750,551** | Calculated | M |
| Selling and distribution (SG&A proxy) | 282,632 | 253,105 | 89 (16) | M |
| Loss for the year | (76,762) | – | 89 (16) | M |
| Operating cash flow | 169,764 | – | 90 (17) | M |

## 1. Altman Z''-score

Z'' = 3.25 + 6.56·X1 + 3.26·X2 + 6.72·X3 + 1.05·X4

| Ratio | Value | Contribution |
|---|---:|---:|
| Constant | – | 3.250 |
| X1: working capital (−713,580) / total assets | −0.5708 | −3.744 |
| X2: retained earnings / total assets | −0.8701 | −2.837 |
| X3: EBIT / total assets | 0.0060 | 0.040 |
| X4: book equity / total liabilities | −0.3668 | −0.385 |
| **Z''** | | **−3.68** |

**Meaning: severe financial distress.** Above 5.85 is usually read as safe, and below roughly 4.15–4.35 as distress.
- **Main causes:** current liabilities are twice current assets, and accumulated losses equal 87% of total assets.
- **Weak earnings:** EBIT is positive only because of ₹67,184 lakhs of other income. Without it, Z'' falls to −4.04.
- **Auditors' view:** they draw attention to the going-concern assumption, though their opinion is not modified (p. 81, PDF 10).

## 2. Beneish M-score

M = −4.84 + 0.920·DSRI + 0.528·GMI + 0.404·AQI + 0.892·SGI + 0.115·DEPI − 0.172·SGAI + 4.679·TATA − 0.327·LVGI

| Variable | Value | Contribution |
|---|---:|---:|
| Constant | – | −4.840 |
| DSRI: receivables relative to sales | 0.8879 | 0.817 |
| GMI: gross margin, 18.78% → 12.24% | 1.5340 | 0.810 |
| AQI: asset quality | 1.0541 | 0.426 |
| SGI: sales growth | 1.0805 | 0.964 |
| DEPI: depreciation rate | 0.6865 | 0.079 |
| SGAI: selling costs relative to sales | 1.0335 | −0.178 |
| TATA: (loss − operating cash flow) / total assets | −0.1972 | −0.923 |
| LVGI: leverage | 1.0444 | −0.342 |
| **M** | | **−3.19** |

**Meaning: no statistical sign of earnings manipulation.** The score is below both common cut-offs, −1.78 and the stricter −2.22. This does not prove the accounts are clean.
- **Warning sign:** the sharp fall in gross margin (GMI 1.53) gives management a motive to flatter results.
- **Cash flow flatters the score:** operating cash flow was helped by a ₹205,692 lakh rise in payables and other liabilities (p. 90, PDF 17). That may reflect delayed payments to suppliers rather than healthy trading.

## Judgement calls to check

- **Cost of sales and SG&A:** I treated "other expenses" as operating cost because its breakdown (Note 35) is not in the attached 32-page extract. Other reasonable cost splits and asset or debt definitions gave M between −3.44 and −3.03, so the conclusion holds.
- **Assets held for sale:** ₹172,891 lakhs appears under current assets in FY18. I kept it there, as reported. Excluding it from current assets would lower Z'' to −4.58.
- **Model fit:** Beneish built his model on US companies, so treat M as a screening tool for a loss-making Indian airline.

The formulas and cut-offs are the standard published ones, not from the report.

**Word meanings**
- **Proxy:** a stand-in used when the exact figure is not available.
- **Going concern:** the assumption that a company will keep operating for the foreseeable future.
- **Accruals** (what TATA measures): profit recorded in the accounts but not yet received as cash. For example, a ticket sold on credit adds to profit today, but the cash comes later.