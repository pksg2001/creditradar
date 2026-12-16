"""Tests for governance scoring, save/load, and how it feeds compute_all."""
import pytest
from mcp.server.mcpserver.exceptions import ToolError

import governance
import resources
import store
from tests.test_store import year

EV = {"page": 40, "quote": "a short exact quote from the report"}


def findings(**over):
    f = {
        "pledge": {"pct_of_promoter_shares_pledged": 0.0, "evidence": EV},
        "related_party": {"exposure": 10.0, "detail": "loans to group firms", "evidence": EV},
        "auditor": {"opinion": "unmodified", "emphasis_of_matter": False,
                    "going_concern_doubt": False, "caro_default_reported": False, "evidence": EV},
        "contingent": {"total": 20.0, "evidence": EV},
        "restatement": {"found": False},
    }
    f.update(over)
    return f


# ---------------------------------------------------------------- scoring rules
@pytest.mark.parametrize("pct,prior,holding,expected", [
    (0, None, None, "GREEN"),
    (30, None, None, "AMBER"),      # pledged, but below SEBI's 50%-of-holding level
    (50, None, None, "RED"),        # exactly at SEBI's 50% level
    (12, 5, None, "RED"),           # small, but up 7 pts in a year
    (40, 30, 30, "RED"),            # +10 pts in a year
    (40, None, 60, "RED"),          # 40% of a 60% holding = 24% of all shares >= 20%
    (40, None, 45, "AMBER"),        # 40% of 45% = 18% of all shares, below 20%
])
def test_pledge(pct, prior, holding, expected):
    f = {"pct_of_promoter_shares_pledged": pct, "prior_year_pct": prior,
         "promoter_holding_pct": holding, "evidence": EV}
    assert governance.score_pledge(f)["status"] == expected


def test_cox_and_kings_pledge_is_red_on_both_sebi_tests():
    # 62.62% of promoter shares; promoters hold 49.34% -> 30.9% of total capital
    f = {"pct_of_promoter_shares_pledged": 62.62, "prior_year_pct": 46.47,
         "promoter_holding_pct": 49.34, "evidence": EV}
    r = governance.score_pledge(f)
    assert r["status"] == "RED"
    assert "SEBI 50%" in r["note"] and "SEBI 20%" in r["note"] and "up 16.1 pts" in r["note"]


@pytest.mark.parametrize("exposure,expected", [(50, "GREEN"), (150, "AMBER"), (700, "RED")])
def test_related_party_vs_net_worth(exposure, expected):
    # net worth 1000: 5% green, 15% amber, 70% red (Companies Act s.186 scale: 60%)
    f = {"exposure": exposure, "detail": "loans", "evidence": EV}
    assert governance.score_related_party(f, net_worth=1000)["status"] == expected


def test_negative_net_worth_makes_any_exposure_red():
    f = {"exposure": 5, "detail": "loans", "evidence": EV}
    assert governance.score_related_party(f, net_worth=-200)["status"] == "RED"


@pytest.mark.parametrize("change,expected", [
    ({}, "GREEN"),
    ({"emphasis_of_matter": True}, "AMBER"),
    ({"going_concern_doubt": True}, "RED"),
    ({"caro_default_reported": True}, "RED"),
    ({"opinion": "qualified"}, "RED"),
])
def test_auditor(change, expected):
    f = dict(findings()["auditor"], **change)
    assert governance.score_auditor(f)["status"] == expected


@pytest.mark.parametrize("kind,expected", [
    ("corrigendum", "RED"),               # Cox & Kings: published report corrected
    ("error_correction", "RED"),
    ("accounting_policy_change", "AMBER"),
    ("business_combination", "GREEN"),    # Asian Paints: restated for an amalgamation
    ("regrouping", "GREEN"),
    (None, "RED"),                        # found, but kind not recorded: stay cautious
])
def test_restatement_scored_by_kind(kind, expected):
    f = {"found": True, "kind": kind, "detail": "",
         "evidence": {"page": 2, "quote": "Corrigendum to the Annual Report"}}
    r = governance.score_restatement(f)
    assert r["status"] == expected and "p.2" in r["evidence"]


def test_no_restatement_is_green():
    assert governance.score_restatement({"found": False})["status"] == "GREEN"


def test_unknown_restatement_kind_is_refused():
    bad = findings(restatement={"found": True, "kind": "small typo", "evidence": EV})
    with pytest.raises(ToolError, match="kind"):
        store.save_governance("Test Co", "FY2018", "INR crore", **bad)


# ---------------------------------------------------------------- save / load / compute_all
@pytest.fixture(autouse=True)
def temp_data_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "DATA_DIR", tmp_path)


def save_fin():
    store.save_financials("Test Co", "FY2018", "INR crore", "t.pdf", year(), year())


def test_finding_without_quote_is_refused():
    bad = findings(pledge={"pct_of_promoter_shares_pledged": 0, "evidence": {"page": 3, "quote": ""}})
    with pytest.raises(ToolError, match="quote"):
        store.save_governance("Test Co", "FY2018", "INR crore", **bad)


def test_compute_all_without_governance_says_so():
    save_fin()
    r = store.compute_all("Test Co", "FY2018")
    assert "not yet extracted" in r["governance"]["note"]
    assert "(governance not yet extracted)" in store.list_saved()[0]


def test_compute_all_includes_governance_reds():
    save_fin()                                   # net worth 400
    store.save_governance("Test Co", "2018", "INR crore",
                          **findings(pledge={"pct_of_promoter_shares_pledged": 55, "evidence": EV},
                                     restatement={"found": True, "kind": "corrigendum",
                                                  "detail": "corrigendum", "evidence": EV}))
    r = store.compute_all("Test Co", "FY2018")
    assert r["governance"]["red_flags"] == ["pledge", "restatement"]
    assert "governance.pledge" in r["summary"]["red_flags"]
    assert store.list_saved() == ["testco_FY2018"]


def test_thresholds_resource_lists_every_rule():
    text = resources.thresholds()
    for word in ("current_ratio", "Altman", "Beneish", "pledge", "related_party", "Why:",
                 "Source:", "SEBI", "s.186", "analyst judgement"):
        assert word in text
