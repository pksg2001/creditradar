"""Build the backtest scorecard from recorded verdicts: python backtest.py

To record what really happened to a company, after its verdict is in:
  python backtest.py E failed      (or: healthy)

To withdraw an invalid case (it stays visible, and its data can then be corrected):
  python backtest.py withdraw E "reason"

Scoring rules were fixed before any verdict was recorded:
  failed company  : Decline = caught, Lend with conditions = partly caught, Lend = missed
  healthy company : Lend = correct, Lend with conditions = cautious, Decline = false alarm
Every run is shown, including repeats, so a lucky run cannot be picked.
"""
import json
import sys

import committee
import store

RESULT = {
    ("failed", "Decline"): "caught",
    ("failed", "Lend with conditions"): "partly caught",
    ("failed", "Lend"): "missed",
    ("healthy", "Lend"): "correct",
    ("healthy", "Lend with conditions"): "cautious",
    ("healthy", "Decline"): "false alarm",
}


def _recognised(company: str, guess: str) -> str:
    """'yes' if the model's own guess names the right company (full text: verdicts.json)."""
    return "yes" if company.lower() in guess.lower().replace("&", "and") else "no"


def scorecard() -> str:
    cases = committee._cases()
    records = committee._verdicts()
    withdrawn = {k: c for k, c in cases.items() if "withdrawn" in c}
    lines = ["# Backtest scorecard", "",
             "| Case | Company | Outcome | Altman Z'' alone | RED flags | Run | Verdict | Confidence | Result | Recognised? |",
             "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in sorted(records, key=lambda r: (r["case"], r["run"])):
        if r["case"] in withdrawn:
            continue
        c = cases[r["case"]]
        res = store.compute_all(c["company"], c["fy"])
        z = res["current_year"]["altman_z_double_prime"]
        lines.append(f"| {r['case']} | {c['company']} | {c['outcome']} | {z['value']} {z['zone']} | "
                     f"{res['summary']['red_count']} | {r['run']} | {r['verdict']} | {r['confidence']} | "
                     f"{RESULT.get((c['outcome'], r['verdict']), 'not scored')} | {_recognised(c['company'], r['company_guess'])} |")
    for k, c in withdrawn.items():
        past = ", ".join(r["verdict"] for r in records if r["case"] == k) or "none"
        lines += ["", f"Withdrawn: {k} ({c['company']} {c['fy']}). Reason: {c['withdrawn']}. "
                      f"Verdicts before withdrawal: {past}."]
    missing = sorted(set(cases) - set(withdrawn) - {r["case"] for r in records})
    if missing:
        lines += ["", f"Not yet reviewed: {', '.join(missing)}."]
    lines += ["", "**Read with care:** a handful of well-known companies cannot prove accuracy. Names, years "
              "and amounts were hidden from the committee, but where 'Recognised?' is yes, the verdict may "
              "reflect what the model already knew. Reasoning and exact guesses are in verdicts.json."]
    return "\n".join(lines) + "\n"


def set_outcome(case_id: str, outcome: str) -> None:
    """Record the real outcome. Refused before a verdict exists, or if already set."""
    label, case = committee._case(case_id)
    if outcome not in ("failed", "healthy"):
        raise SystemExit("Outcome must be 'failed' or 'healthy'.")
    records = committee._verdicts()
    if not any(r["case"] == label for r in records):
        raise SystemExit(f"{label} has no verdict yet. Run the committee first.")
    if case["outcome"] != "unknown":
        raise SystemExit(f"{label} is already recorded as {case['outcome']}.")
    cases = committee._cases()
    cases[label]["outcome"] = outcome
    committee.CASES_FILE.write_text(json.dumps(cases, indent=2))


def withdraw(case_id: str, reason: str) -> None:
    """Take a case out of the results without hiding it. Unlocks the company's data."""
    label, case = committee._case(case_id)
    if len(reason.strip()) < 10:
        raise SystemExit("Give a real reason (at least 10 characters).")
    if "withdrawn" in case:
        raise SystemExit(f"{label} is already withdrawn.")
    cases = committee._cases()
    cases[label]["withdrawn"] = reason.strip()
    committee.CASES_FILE.write_text(json.dumps(cases, indent=2))


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "withdraw":
        withdraw(sys.argv[2], sys.argv[3])
    elif len(sys.argv) == 3:
        set_outcome(sys.argv[1], sys.argv[2])
    out = committee.ROOT / "reports" / "scorecard.md"
    out.write_text(scorecard())
    print(f"Wrote {out}")
