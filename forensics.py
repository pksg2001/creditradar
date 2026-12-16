"""Forensic accounting scores: distress (Altman Z'') and manipulation (Beneish M).

Both return their parts, not just the final score, so Claude (and you)
can explain WHICH component drove the result.
"""
from typing_extensions import TypedDict  # works on all Python versions pydantic supports

# ---------------------------------------------------------------- Altman Z''

ALTMAN_WEIGHTS = {"X1": 6.56, "X2": 3.26, "X3": 6.72, "X4": 1.05}
ALTMAN_CONSTANT = 3.25          # emerging-markets version (Altman, 2005)
ALTMAN_SAFE_FROM = 5.85         # = 2.60 + 3.25
ALTMAN_DISTRESS_BELOW = 4.35    # = 1.10 + 3.25


def altman_z_double_prime(
    working_capital: float,
    retained_earnings: float,
    ebit: float,
    book_equity: float,
    total_assets: float,
    total_liabilities: float,
) -> dict:
    """Altman Z''-score (emerging-markets form) for bankruptcy risk.

    Inputs from the balance sheet and P&L, all in the same unit:
      working_capital   = current assets - current liabilities
      retained_earnings = "Retained earnings" / "Surplus in P&L" inside Other equity
      ebit              = profit before tax + finance costs
      book_equity       = total shareholders' equity (can be negative)
    Zones: above 5.85 SAFE (GREEN), 4.35-5.85 GREY (AMBER), below 4.35 DISTRESS (RED).
    Returns the score and each component, so the main driver can be explained.
    """
    if total_assets <= 0 or total_liabilities <= 0:
        raise ValueError("total_assets and total_liabilities must be positive")
    ratios = {
        "X1": working_capital / total_assets,      # liquidity
        "X2": retained_earnings / total_assets,    # cumulative profitability / age
        "X3": ebit / total_assets,                 # operating productivity of assets
        "X4": book_equity / total_liabilities,     # solvency cushion
    }
    contributions = {k: ALTMAN_WEIGHTS[k] * v for k, v in ratios.items()}
    score = ALTMAN_CONSTANT + sum(contributions.values())
    if score > ALTMAN_SAFE_FROM:
        zone, status = "SAFE", "GREEN"
    elif score >= ALTMAN_DISTRESS_BELOW:
        zone, status = "GREY", "AMBER"
    else:
        zone, status = "DISTRESS", "RED"
    weakest = min(contributions, key=contributions.get)
    return {
        "value": round(score, 2),
        "zone": zone,
        "status": status,
        "components": {k: {"ratio": round(ratios[k], 4),
                           "contribution": round(contributions[k], 2)} for k in ratios},
        "weakest_component": weakest,
        "rule": f"DISTRESS < {ALTMAN_DISTRESS_BELOW}, SAFE > {ALTMAN_SAFE_FROM}",
    }


# ---------------------------------------------------------------- Beneish M

class YearFinancials(TypedDict):
    """One year's figures for the Beneish M-score (same unit for every field)."""
    revenue: float
    cost_of_goods_sold: float
    sga_expense: float               # employee benefits + other expenses
    depreciation: float
    trade_receivables: float
    current_assets: float
    ppe_net: float                   # property, plant & equipment, net
    total_assets: float
    current_liabilities: float
    long_term_debt: float            # non-current borrowings
    net_profit: float
    operating_cash_flow: float


BENEISH_WEIGHTS = {"DSRI": 0.920, "GMI": 0.528, "AQI": 0.404, "SGI": 0.892,
                   "DEPI": 0.115, "SGAI": -0.172, "TATA": 4.679, "LVGI": -0.327}
BENEISH_CONSTANT = -4.84
BENEISH_THRESHOLD = -1.78

BENEISH_MEANING = {
    "DSRI": "Receivables growing faster than sales (revenue booked before cash?)",
    "GMI":  "Gross margin shrinking (pressure to dress up results)",
    "AQI":  "More costs parked as long-term 'other' assets",
    "SGI":  "Fast sales growth (growth firms are under pressure to keep it up)",
    "DEPI": "Depreciation slowing (assets given longer lives to lift profit)",
    "SGAI": "Overheads rising relative to sales",
    "TATA": "Profits not backed by cash (accruals)",
    "LVGI": "Leverage rising (debt covenants create pressure)",
}


def _gross_margin(y):  return (y["revenue"] - y["cost_of_goods_sold"]) / y["revenue"]
def _soft_assets(y):   return 1 - (y["current_assets"] + y["ppe_net"]) / y["total_assets"]
def _dep_rate(y):      return y["depreciation"] / (y["depreciation"] + y["ppe_net"])
def _leverage(y):      return (y["current_liabilities"] + y["long_term_debt"]) / y["total_assets"]


def beneish_indices(cur: YearFinancials, prev: YearFinancials) -> dict:
    """The 8 Beneish indices. A value of 1.0 means 'no change from last year'."""
    return {
        "DSRI": (cur["trade_receivables"] / cur["revenue"]) /
                (prev["trade_receivables"] / prev["revenue"]),
        "GMI":  _gross_margin(prev) / _gross_margin(cur),
        "AQI":  _soft_assets(cur) / _soft_assets(prev),
        "SGI":  cur["revenue"] / prev["revenue"],
        "DEPI": _dep_rate(prev) / _dep_rate(cur),
        "SGAI": (cur["sga_expense"] / cur["revenue"]) /
                (prev["sga_expense"] / prev["revenue"]),
        "TATA": (cur["net_profit"] - cur["operating_cash_flow"]) / cur["total_assets"],
        "LVGI": _leverage(cur) / _leverage(prev),
    }


def beneish_m_score(current_year: YearFinancials, prior_year: YearFinancials) -> dict:
    """Beneish M-score: likelihood that reported earnings are manipulated.

    Needs two consecutive years (an annual report shows both).
    Above -1.78 = higher likelihood of manipulation (RED); otherwise GREEN.
    Returns all 8 indices with what each one means, and up to 3 "red_drivers":
    the indices that moved furthest in the risky direction versus last year.
    """
    idx = beneish_indices(current_year, prior_year)
    contributions = {k: BENEISH_WEIGHTS[k] * v for k, v in idx.items()}
    score = BENEISH_CONSTANT + sum(contributions.values())
    # Rank by how far each index moved from "normal" (1.0 = no change; TATA's normal is 0),
    # weighted. An unchanged index pushes the score up by its weight alone, so raw
    # contribution would wrongly blame it.
    neutral = {k: (0.0 if k == "TATA" else 1.0) for k in idx}
    push = {k: BENEISH_WEIGHTS[k] * (idx[k] - neutral[k]) for k in idx}
    top = [k for k in sorted(push, key=push.get, reverse=True) if push[k] > 0][:3]
    return {
        "value": round(score, 2),
        "status": "RED" if score > BENEISH_THRESHOLD else "GREEN",
        "indices": {k: {"value": round(v, 3), "contribution": round(contributions[k], 3),
                        "meaning": BENEISH_MEANING[k]} for k, v in idx.items()},
        "red_drivers": top,
        "rule": f"RED if M > {BENEISH_THRESHOLD}",
    }
