"""Tests for forensics.py. Every expected value is worked out by hand in the comments."""
import pytest
import forensics


def test_altman_safe():
    # X1=0.1, X2=0.2, X3=0.1, X4=1.0
    # 3.25 + 6.56*0.1 + 3.26*0.2 + 6.72*0.1 + 1.05*1.0 = 6.28
    r = forensics.altman_z_double_prime(100, 200, 100, 500, 1000, 500)
    assert r["value"] == 6.28 and r["zone"] == "SAFE" and r["status"] == "GREEN"


def test_altman_distress_negative_equity():
    # Jet-style: losses wiped out equity. Score falls far below 4.35.
    r = forensics.altman_z_double_prime(-200, -300, -50, -400, 1000, 1400)
    assert r["zone"] == "DISTRESS" and r["status"] == "RED"
    assert r["weakest_component"] == "X1"          # -1.312 is the biggest drag


def test_altman_grey():
    # X1=0, X2=0.1, X3=0.05, X4=0.5 -> 3.25 + 0.326 + 0.336 + 0.525 = 4.44
    r = forensics.altman_z_double_prime(0, 100, 50, 500, 1000, 1000)
    assert r["value"] == 4.44 and r["zone"] == "GREY"


def test_altman_rejects_bad_input():
    with pytest.raises(ValueError):
        forensics.altman_z_double_prime(1, 1, 1, 1, 0, 1)


BASE = dict(revenue=1000, cost_of_goods_sold=600, sga_expense=200, depreciation=50,
            trade_receivables=100, current_assets=400, ppe_net=300, total_assets=1000,
            current_liabilities=250, long_term_debt=150, net_profit=80, operating_cash_flow=80)


def test_beneish_no_change_is_clean():
    # Identical years: all indices = 1, TATA = (80-80)/1000 = 0
    # M = -4.84 + (0.92+0.528+0.404+0.892+0.115-0.172-0.327) = -2.48
    r = forensics.beneish_m_score(BASE, BASE)
    assert r["value"] == -2.48 and r["status"] == "GREEN"
    assert r["indices"]["DSRI"]["value"] == 1.0
    assert r["red_drivers"] == []                # nothing changed, nothing to blame


def test_beneish_accruals_trigger_red():
    # Profit 280 but operating cash only 80: TATA = 200/1000 = 0.2
    # M = -2.48 + 4.679*0.2 = -1.54 (above -1.78)
    cur = dict(BASE, net_profit=280)
    r = forensics.beneish_m_score(cur, BASE)
    assert r["value"] == -1.54 and r["status"] == "RED"
    assert r["red_drivers"] == ["TATA"]          # the only index that moved


def test_beneish_receivables_jump():
    # Receivables double while sales flat: DSRI = 2.0
    cur = dict(BASE, trade_receivables=200)
    r = forensics.beneish_m_score(cur, BASE)
    assert r["indices"]["DSRI"]["value"] == 2.0
    assert r["red_drivers"][0] == "DSRI"
