"""Financial ratio calculations for credit-risk analysis.

Stubs only: formulas are not implemented yet.
"""


def current_ratio(current_assets: float, current_liabilities: float) -> float:
    """Liquidity: current assets / current liabilities.

    Below 1.0 means short-term obligations exceed short-term assets.
    """
    raise NotImplementedError


def debt_to_equity(total_debt: float, shareholders_equity: float) -> float:
    """Leverage: total debt / shareholders' equity.

    Above 2.0 is usually a warning sign for non-financial companies.
    """
    raise NotImplementedError


def interest_coverage(ebit: float, interest_expense: float) -> float:
    """Debt-servicing ability: EBIT / interest expense.

    Below 1.5 suggests earnings barely cover interest costs.
    """
    raise NotImplementedError


def dscr(net_operating_income: float, total_debt_service: float) -> float:
    """Debt Service Coverage Ratio: cash available for debt service /
    (principal + interest due in the period).

    Indian lenders typically look for DSCR of at least 1.2-1.5.
    """
    raise NotImplementedError


def cash_flow_quality(operating_cash_flow: float, net_profit: float) -> float:
    """Earnings quality: cash flow from operations / net profit.

    A ratio persistently below 1.0 means reported profits are not
    turning into cash, a common early warning of aggressive accounting.
    """
    raise NotImplementedError


def receivable_days(trade_receivables: float, revenue: float, days: int = 365) -> float:
    """Collection period: trade receivables / revenue * days.

    Rising receivable days can signal weakening customers or
    revenue being booked before cash is collected.
    """
    raise NotImplementedError
