"""Tests for the committee: nothing identifying leaks, and verdicts must be complete."""
import json
import re

import pytest
from mcp.server.mcpserver.exceptions import ToolError

import backtest
import committee
import resources

CASES = ["A", "B", "C", "D"]


@pytest.fixture(autouse=True)
def temp_verdicts(tmp_path, monkeypatch):
    monkeypatch.setattr(committee, "VERDICTS_FILE", tmp_path / "verdicts.json")


@pytest.mark.parametrize("case_id", CASES)
def test_case_file_hides_identity_and_outcome(case_id):
    raw = json.dumps(committee.case_file(case_id))
    assert "Tata" not in raw                      # TATA in capitals is a Beneish index
    text = raw.lower()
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
    assert text.count("| Case A |") == 2 and "Not yet reviewed: Case B, Case C, Case D" in text


def test_scorecard_marks_a_correct_guess_as_recognised():
    company = committee._cases()["Case A"]["company"]
    verdict("A"), verdict("A", company_guess=f"Possibly {company}")
    rows = [r for r in backtest.scorecard().splitlines() if r.startswith("| Case A |")]
    assert rows[0].endswith("| no |") and rows[1].endswith("| yes |")
