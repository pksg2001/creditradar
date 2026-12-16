"""Tests for schema.py and store.py: evidence rules and compute_all."""
import pytest
from mcp.server.mcpserver.exceptions import ToolError

import store
from schema import REQUIRED_FIELDS


def year(**overrides):
    """A complete, simple year: every figure on page 10 of the 'Balance sheet'."""
    base = dict(revenue=1000, cost_of_goods_sold=600, sga_expense=200, depreciation=50,
                finance_costs=40, profit_before_tax=110, tax_expense=30, net_profit=80,
                operating_cash_flow=90, current_assets=400, current_liabilities=250,
                trade_receivables=100, ppe_net=300, total_assets=1000, total_liabilities=600,
                total_equity=400, retained_earnings=250, long_term_borrowings=150,
                short_term_borrowings=50, current_maturities_ltd=20)
    base.update(overrides)
    return {k: {"value": v, "page": 10, "source": "Balance sheet"} for k, v in base.items()}


@pytest.fixture(autouse=True)
def temp_data_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "DATA_DIR", tmp_path)


def save(cur=None, prev=None):
    return store.save_financials("Test Co", "FY2018", "INR crore", "test.pdf",
                                 cur or year(), prev or year())


def test_save_and_load_roundtrip():
    assert save()["figures"] == 2 * len(REQUIRED_FIELDS)
    d = store.load_financials("Test Co", "FY2018")
    assert d["current_year"]["revenue"] == {"value": 1000, "page": 10,
                                            "source": "Balance sheet", "note": ""}


def test_figure_without_page_is_rejected():
    cur = year()
    del cur["revenue"]["page"]
    with pytest.raises(ToolError, match="page"):
        save(cur=cur)


def test_missing_figure_is_rejected():
    cur = year()
    del cur["finance_costs"]
    with pytest.raises(ToolError, match="finance_costs"):
        save(cur=cur)


def test_compute_all_healthy_company():
    save()
    r = store.compute_all("Test Co", "FY2018")
    cy = r["current_year"]
    assert cy["current_ratio"]["value"] == 1.6                    # 400 / 250
    assert cy["debt_to_equity"]["value"] == 0.55                  # (150+50+20) / 400
    assert cy["interest_coverage"]["value"] == 3.75               # (110+40) / 40
    assert cy["current_ratio"]["evidence"]["current_assets"] == "p.10 (Balance sheet)"
    assert r["summary"]["red_count"] == 0


def test_compute_all_flags_distressed_company():
    bad = year(total_equity=-200, profit_before_tax=-30, net_profit=-30,
               operating_cash_flow=-60, current_assets=200, retained_earnings=-400)
    save(cur=bad)
    r = store.compute_all("Test Co", "FY2018")
    reds = r["summary"]["red_flags"]
    assert "debt_to_equity" in reds and "altman_z_double_prime" in reds
    assert "interest_coverage" in reds                             # EBIT 10 / 40 = 0.25


@pytest.mark.parametrize("given", ["FY2018", "2018", "FY18", "fy 2018", "2017-18", "2017-2018"])
def test_financial_year_formats_are_normalised(given):
    store.save_financials("Test Co", given, "INR crore", "test.pdf", year(), year())
    assert store.load_financials("Test Co", "FY2018")["fy"] == "FY2018"


def test_bad_year_gives_a_readable_error():
    with pytest.raises(ToolError, match="Save refused") as exc:
        store.save_financials("Test Co", "last year", "INR crore", "test.pdf", year(), year())
    assert "fy" in str(exc.value)


def test_load_missing_company_says_what_is_saved():
    with pytest.raises(ToolError, match="No saved data"):
        store.load_financials("Nobody Ltd", "FY2018")
