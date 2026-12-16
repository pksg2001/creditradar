"""Financial ratio calculations for credit-risk analysis.

Every function returns a dict:
    {"value": float | None, "status": "RED" | "AMBER" | "GREEN", "rule": str, "note": str}

Thresholds are common rules of thumb for Indian non-financial companies,
not regulatory limits. They are kept in THRESHOLDS so they are easy to
show, defend and change.
"""

THRESHOLDS = {
    "current_ratio":     {"red_below": 1.0, "green_from": 1.5},
    "debt_to_equity":    {"red_above": 2.0, "green_below": 1.0},
    "interest_coverage": {"red_below": 1.5, "green_from": 3.0},
    "dscr":              {"red_below": 1.0, "green_from": 1.25},
    "cash_flow_quality": {"red_below": 0.0, "green_from": 0.7},
    "receivable_days":   {"red_rise_pct": 20.0, "red_rise_days": 10.0},
}


def _result(value, status, rule, note=""):
    return {"value": None if value is None else round(value, 2),
            "status": status, "rule": rule, "note": note}


def _grade_higher_is_better(value, red_below, green_from):
    if value < red_below:
        return "RED"
    if value < green_from:
        return "AMBER"
    return "GREEN"


def current_ratio(current_assets: float, current_liabilities: float) -> dict:
    """Liquidity: current assets / current liabilities.

    RED below 1.0 (short-term obligations exceed short-term assets),
    AMBER 1.0-1.5, GREEN 1.5 and above.
    """
    t = THRESHOLDS["current_ratio"]
    rule = f"RED < {t['red_below']}, GREEN >= {t['green_from']}"
    if current_liabilities <= 0:
        return _result(None, "GREEN", rule, "No current liabilities reported.")
    value = current_assets / current_liabilities
    return _result(value, _grade_higher_is_better(value, t["red_below"], t["green_from"]), rule)


def debt_to_equity(total_debt: float, shareholders_equity: float) -> dict:
    """Leverage: total debt (long-term + short-term borrowings) / shareholders' equity.

    RED above 2.0, AMBER 1.0-2.0, GREEN below 1.0.
    Negative or zero equity is always RED: the company has eroded its net worth,
    and the ratio itself would be meaningless.
    """
    t = THRESHOLDS["debt_to_equity"]
    rule = f"RED > {t['red_above']}, GREEN < {t['green_below']}, negative equity = RED"
    if shareholders_equity <= 0:
        return _result(None, "RED", rule,
                       "Net worth is zero or negative: liabilities exceed assets.")
    value = total_debt / shareholders_equity
    if value > t["red_above"]:
        status = "RED"
    elif value >= t["green_below"]:
        status = "AMBER"
    else:
        status = "GREEN"
    return _result(value, status, rule)


def interest_coverage(ebit: float, interest_expense: float) -> dict:
    """Debt-servicing ability: EBIT / interest expense (finance costs).

    EBIT = profit before tax + finance costs.
    RED below 1.5, AMBER 1.5-3.0, GREEN 3.0 and above.
    """
    t = THRESHOLDS["interest_coverage"]
    rule = f"RED < {t['red_below']}, GREEN >= {t['green_from']}"
    if interest_expense <= 0:
        return _result(None, "GREEN", rule, "No interest expense: effectively debt-free.")
    value = ebit / interest_expense
    note = "Operating profit does not cover interest." if value < 1 else ""
    return _result(value, _grade_higher_is_better(value, t["red_below"], t["green_from"]), rule, note)


def dscr(net_operating_income: float, total_debt_service: float) -> dict:
    """Debt Service Coverage Ratio:
    (EBITDA - tax paid) / (interest + principal repayments due in the year).

    Principal due = "current maturities of long-term debt" in the notes.
    RED below 1.0 (cannot meet this year's debt payments from operations),
    AMBER 1.0-1.25, GREEN 1.25 and above.
    """
    t = THRESHOLDS["dscr"]
    rule = f"RED < {t['red_below']}, GREEN >= {t['green_from']}"
    if total_debt_service <= 0:
        return _result(None, "GREEN", rule, "No debt service due this year.")
    value = net_operating_income / total_debt_service
    return _result(value, _grade_higher_is_better(value, t["red_below"], t["green_from"]), rule)


def cash_flow_quality(operating_cash_flow: float, net_profit: float) -> dict:
    """Earnings quality: cash flow from operations / net profit.

    RED below 0 (profits reported but operations burn cash),
    AMBER 0-0.7 (profits only partly backed by cash), GREEN 0.7 and above.
    Loss-making companies: ratio not meaningful; RED if operations also burn cash.
    """
    t = THRESHOLDS["cash_flow_quality"]
    rule = f"RED < {t['red_below']}, GREEN >= {t['green_from']}; check 2 years running"
    if net_profit <= 0:
        status = "RED" if operating_cash_flow < 0 else "AMBER"
        return _result(None, status, rule,
                       "Company is loss-making; compare operating cash flow directly.")
    value = operating_cash_flow / net_profit
    return _result(value, _grade_higher_is_better(value, t["red_below"], t["green_from"]), rule)


def receivable_days(trade_receivables: float, revenue: float,
                    prior_receivable_days: float | None = None, days: int = 365) -> dict:
    """Collection period: trade receivables / revenue * 365.

    The level depends on the industry, so the status looks at the trend:
    RED if receivable days rose more than 20% AND more than 10 days versus the
    prior year (customers paying slower, or revenue booked before cash comes in).
    The 10-day floor stops tiny bases (e.g. 3 -> 4.5 days in a cash business)
    from triggering. Without a prior-year value the status is AMBER (not yet judged).
    """
    t = THRESHOLDS["receivable_days"]
    rule = f"RED if up more than {t['red_rise_pct']}% and more than {t['red_rise_days']} days year on year"
    if revenue <= 0:
        return _result(None, "AMBER", rule, "No revenue reported.")
    value = trade_receivables / revenue * days
    if prior_receivable_days is None or prior_receivable_days <= 0:
        return _result(value, "AMBER", rule, "Give prior-year receivable days to judge the trend.")
    change = (value - prior_receivable_days) / prior_receivable_days * 100
    change_days = value - prior_receivable_days
    status = "RED" if change > t["red_rise_pct"] and change_days > t["red_rise_days"] else "GREEN"
    return _result(value, status, rule,
                   f"Change vs prior year: {change:+.1f}% ({change_days:+.1f} days)")
