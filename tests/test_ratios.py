"""Tests for ratios.py. Each expected value can be checked by hand."""
import ratios


def test_current_ratio_amber():
    r = ratios.current_ratio(500, 400)            # 500 / 400 = 1.25
    assert r["value"] == 1.25 and r["status"] == "AMBER"


def test_current_ratio_red():
    assert ratios.current_ratio(300, 400)["status"] == "RED"      # 0.75


def test_debt_to_equity_red():
    r = ratios.debt_to_equity(800, 250)           # 800 / 250 = 3.2
    assert r["value"] == 3.2 and r["status"] == "RED"


def test_negative_equity_is_red():
    # Jet Airways-style case: net worth wiped out by losses
    r = ratios.debt_to_equity(8000, -2000)
    assert r["value"] is None and r["status"] == "RED"


def test_interest_coverage():
    r = ratios.interest_coverage(ebit=600, interest_expense=200)   # 3.0
    assert r["value"] == 3.0 and r["status"] == "GREEN"
    assert ratios.interest_coverage(100, 200)["status"] == "RED"   # 0.5


def test_interest_coverage_debt_free():
    assert ratios.interest_coverage(600, 0)["status"] == "GREEN"


def test_dscr():
    r = ratios.dscr(net_operating_income=900, total_debt_service=1000)  # 0.9
    assert r["value"] == 0.9 and r["status"] == "RED"


def test_cash_flow_quality():
    assert ratios.cash_flow_quality(80, 100)["status"] == "GREEN"   # 0.8
    assert ratios.cash_flow_quality(40, 100)["status"] == "AMBER"   # 0.4
    assert ratios.cash_flow_quality(-50, 100)["status"] == "RED"    # profits, cash burn


def test_cash_flow_quality_loss_making():
    r = ratios.cash_flow_quality(-50, -100)
    assert r["value"] is None and r["status"] == "RED"


def test_receivable_days_trend():
    r = ratios.receivable_days(trade_receivables=100, revenue=365)      # 100 days
    assert r["value"] == 100.0 and r["status"] == "AMBER"
    r = ratios.receivable_days(130, 365, prior_receivable_days=100)     # +30%
    assert r["status"] == "RED"
    r = ratios.receivable_days(110, 365, prior_receivable_days=100)     # +10%
    assert r["status"] == "GREEN"


def test_receivable_days_small_base_is_not_red():
    # Titan-style cash business: 3.0 -> 4.5 days is +50% but only +1.5 days
    r = ratios.receivable_days(4.5, 365, prior_receivable_days=3.0)
    assert r["status"] == "GREEN"
