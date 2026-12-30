"""Tests for the committee: nothing identifying leaks, and verdicts must be complete."""
import json
import re

import pytest
from mcp.server.mcpserver.exceptions import ToolError

import backtest
import committee
import resources
import store
from tests.test_governance import findings
from tests.test_store import year

CASES = [label[-1] for label, c in committee._cases().items() if "withdrawn" not in c]


@pytest.fixture(autouse=True)
def temp_verdicts(tmp_path, monkeypatch):
    monkeypatch.setattr(committee, "VERDICTS_FILE", tmp_path / "verdicts.json")


@pytest.mark.parametrize("case_id", CASES)
def test_case_file_hides_identity_and_outcome(case_id):
    raw = json.dumps(committee.case_file(case_id))
    assert "Tata" not in raw                      # TATA in capitals is a Beneish index
    text = raw.lower()
    assert committee._cases()[f"Case {case_id}"]["company"].lower() not in text
    for word in ("jet", "airways", "goyal", "cox", "kings", "kerkar", "titan", "asian",
                 "paints", "gold", "fy20", "2017", "2018", "crore", "lakh", "outcome", "healthy"):
        assert not re.search(rf"\b{word}", text), word


def test_documents_the_committee_reads_name_no_company():
    text = (resources.method() + resources.thresholds()).lower()
    for word in ("jet airways", "cox", "titan", "asian paints", "future retail"):
        assert word not in text


def test_every_case_has_the_same_fields():
    shapes = [(set(f["context"]), set(f["key_figures"])) for f in map(committee.case_file, CASES)]
    assert all(s == shapes[0] for s in shapes)


def test_amounts_are_indexed_to_total_assets():
    k = committee.case_file("A")["key_figures"]
    assert k["total_liabilities"]["current"] + k["total_equity"]["current"] == pytest.approx(100, abs=0.2)


def verdict(case_id, **over):
    args = dict(case_id=case_id, verdict="Decline", confidence="medium", analyst_case="a" * 50,
                skeptic_objections=["one", "two", "three"], chair_reasoning="c" * 50,
                company_guess="no idea",
                flag_reviews=[{"flag": f, "judgement": "unclear", "reason": "r" * 30}
                              for f in committee.case_file(case_id)["red_flags"]])
    args.update(over)
    return committee.record_verdict(**args)


def test_verdict_is_recorded_and_runs_are_counted():
    assert verdict("a")["run"] == 1
    assert verdict("Case A")["run"] == 2


def test_unreviewed_red_flag_is_refused():
    case_id = next(c for c in CASES if committee.case_file(c)["red_flags"])
    with pytest.raises(ToolError, match="not reviewed"):
        verdict(case_id, flag_reviews=[])


def test_two_objections_are_refused():
    with pytest.raises(ToolError, match="skeptic_objections"):
        verdict("A", skeptic_objections=["one", "two"])


def test_conditions_are_required():
    with pytest.raises(ToolError, match="condition"):
        verdict("A", verdict="Lend with conditions")


def test_unknown_case():
    with pytest.raises(ToolError, match="Unknown case"):
        committee.case_file("Z")


def test_scorecard_shows_every_run_and_missing_cases():
    verdict("A"), verdict("A", verdict="Lend")
    text = backtest.scorecard()
    assert text.count("| Case A |") == 2 and "Not yet reviewed: Case B" in text


def test_scorecard_marks_a_correct_guess_as_recognised():
    company = committee._cases()["Case A"]["company"]
    verdict("A"), verdict("A", company_guess=f"Possibly {company}")
    rows = [r for r in backtest.scorecard().splitlines() if r.startswith("| Case A |")]
    assert rows[0].endswith("| no |") and rows[1].endswith("| yes |")


# ---------------------------------------------------------------- adding a new company
@pytest.fixture
def new_company(tmp_path, monkeypatch):
    """A temporary data folder holding one fully extracted company and no cases."""
    monkeypatch.setattr(store, "DATA_DIR", tmp_path)
    monkeypatch.setattr(committee, "CASES_FILE", tmp_path / "cases.json")
    (tmp_path / "cases.json").write_text("{}")
    store.save_financials("New Co", "FY2020", "INR crore", "n.pdf", year(), year())
    store.save_governance("New Co", "FY2020", "INR crore", **findings())


CONTEXT = {k: {"current": 10, "prior": 5, "page": 9} for k in committee.CONTEXT_FIELDS}


def test_add_case_creates_an_anonymous_case(new_company):
    assert committee.add_case("New Co", "2019-20", "Industrials", CONTEXT)["created"] == "Case A"
    f = committee.case_file("A")
    assert f["context"]["inventories"]["current"] == 1.0          # 10 of 1000 total assets
    assert "New Co" not in json.dumps(f)


def test_add_case_needs_all_nine_figures(new_company):
    with pytest.raises(ToolError, match="inventories"):
        committee.add_case("New Co", "FY2020", "Industrials",
                           {k: v for k, v in CONTEXT.items() if k != "inventories"})


def test_add_case_needs_extraction_first(new_company):
    with pytest.raises(ToolError, match="No saved data"):
        committee.add_case("Other Co", "FY2020", "Industrials", CONTEXT)


def test_existing_case_is_never_overwritten(new_company):
    committee.add_case("New Co", "FY2020", "Industrials", CONTEXT)
    with pytest.raises(ToolError, match="already Case A"):
        committee.add_case("NEW CO", "FY2020", "Industrials", CONTEXT)


def test_outcome_only_after_a_verdict_and_only_once(new_company):
    committee.add_case("New Co", "FY2020", "Industrials", CONTEXT)
    with pytest.raises(SystemExit, match="no verdict"):
        backtest.set_outcome("A", "failed")
    verdict("A")
    assert "not scored" in backtest.scorecard()
    backtest.set_outcome("A", "failed")
    assert "| caught |" in backtest.scorecard()
    with pytest.raises(SystemExit, match="already"):
        backtest.set_outcome("A", "healthy")


def test_data_is_locked_after_a_verdict_until_withdrawn(new_company):
    committee.add_case("New Co", "FY2020", "Industrials", CONTEXT)
    store.save_financials("New Co", "FY2020", "INR crore", "n.pdf", year(), year())   # still open
    verdict("A")
    with pytest.raises(ToolError, match="locked"):
        store.save_financials("New Co", "FY2020", "INR crore", "n.pdf", year(), year())
    with pytest.raises(ToolError, match="locked"):
        store.save_governance("New Co", "FY2020", "INR crore", **findings())
    backtest.withdraw("A", "a figure was misread")
    store.save_financials("New Co", "FY2020", "INR crore", "n.pdf", year(), year())


def test_withdrawn_case_stays_visible_and_its_letter_is_not_reused(new_company):
    committee.add_case("New Co", "FY2020", "Industrials", CONTEXT)
    verdict("A")
    backtest.withdraw("A", "a figure was misread")
    text = backtest.scorecard()
    assert "Withdrawn: Case A" in text and "misread" in text and "| Case A |" not in text
    with pytest.raises(ToolError, match="withdrawn"):
        committee.case_file("A")
    assert committee.add_case("New Co", "FY2020", "Industrials", CONTEXT)["created"] == "Case B"


def test_deleting_a_case_never_causes_an_overwrite(new_company, tmp_path):
    keep = {"company": "Other Co", "fy": "FY2020"}
    (tmp_path / "cases.json").write_text(json.dumps({"Case A": keep, "Case C": keep}))
    assert committee.add_case("New Co", "FY2020", "Industrials", CONTEXT)["created"] == "Case D"


def test_withdrawing_needs_a_reason(new_company):
    committee.add_case("New Co", "FY2020", "Industrials", CONTEXT)
    with pytest.raises(SystemExit, match="reason"):
        backtest.withdraw("A", "oops")
