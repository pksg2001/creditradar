"""Forensic accounting scores for distress and manipulation detection.

Stubs only: formulas are not implemented yet.
"""


def altman_z_double_prime(
    working_capital: float,
    retained_earnings: float,
    ebit: float,
    book_equity: float,
    total_assets: float,
    total_liabilities: float,
) -> float:
    """Altman Z''-score: the four-variable version for non-manufacturers
    and emerging-market companies.

    Uses working capital, retained earnings, EBIT and book equity,
    each scaled by total assets (equity by total liabilities).
    Conventional zones (emerging-market form, with the 3.25 constant):
    above 5.85 safe, 4.15-5.85 grey, below 4.15 distress.
    """
    raise NotImplementedError


def beneish_m_score(current_year: dict, prior_year: dict) -> float:
    """Beneish M-score: 8-variable model for earnings manipulation.

    Variables: DSRI, GMI, AQI, SGI, DEPI, SGAI, LVGI, TATA, computed
    from two consecutive years of financials.
    A score above -1.78 suggests a higher likelihood of manipulation.
    """
    raise NotImplementedError
