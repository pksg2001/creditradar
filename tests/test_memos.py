"""Tests for memos.py: every judged case gets a memo that repeats its recorded verdict."""
import pytest

import committee
import memos

JUDGED = sorted({r["case"] for r in committee._verdicts()
                 if "withdrawn" not in committee._cases()[r["case"]]})


@pytest.mark.parametrize("label", JUDGED)
def test_memo_repeats_the_recorded_verdict_and_every_flag(label):
    last = [r for r in committee._verdicts() if r["case"] == label][-1]
    text = memos.memo(label)
    assert f"Committee decision: {last['verdict']}" in text
    assert last["chair_reasoning"] in text
    for f in last["flag_reviews"]:
        assert f"| {memos.NAMES[f['flag']]} | {f['judgement']} |" in text
    assert "p." in text


def test_memos_are_written_for_judged_cases(tmp_path, monkeypatch):
    monkeypatch.setattr(memos, "MEMO_DIR", tmp_path)
    assert len(memos.write_all()) == len(JUDGED) == len(list(tmp_path.glob("*.md")))
