"""Build the backtest scorecard from recorded verdicts: python backtest.py

Scoring rules were fixed before any verdict was recorded:
  failed company  : Decline = caught, Lend with conditions = partly caught, Lend = missed
  healthy company : Lend = correct, Lend with conditions = cautious, Decline = false alarm
Every run is shown, including repeats, so a lucky run cannot be picked.
"""
import json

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
    return "yes" if company.split()[0].lower() in guess.lower() else "no"


def scorecard() -> str:
    cases = committee._cases()
    records = json.loads(committee.VERDICTS_FILE.read_text()) if committee.VERDICTS_FILE.exists() else []
    lines = ["# Backtest scorecard", "",
             "| Case | Company | Outcome | Altman Z'' alone | RED flags | Run | Verdict | Confidence | Result | Recognised? |",
             "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in sorted(records, key=lambda r: (r["case"], r["run"])):
        c = cases[r["case"]]
        res = store.compute_all(c["company"], c["fy"])
        z = res["current_year"]["altman_z_double_prime"]
        lines.append(f"| {r['case']} | {c['company']} | {c['outcome']} | {z['value']} {z['zone']} | "
                     f"{res['summary']['red_count']} | {r['run']} | {r['verdict']} | {r['confidence']} | "
                     f"{RESULT[c['outcome'], r['verdict']]} | {_recognised(c['company'], r['company_guess'])} |")
    missing = sorted(set(cases) - {r["case"] for r in records})
    if missing:
        lines += ["", f"Not yet reviewed: {', '.join(missing)}."]
    lines += ["", "**Read with care:** a handful of well-known companies cannot prove accuracy. Names, years "
              "and amounts were hidden from the committee, but where 'Recognised?' is yes, the verdict may "
              "reflect what the model already knew. Reasoning and exact guesses are in verdicts.json."]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    out = committee.ROOT / "reports" / "scorecard.md"
    out.write_text(scorecard())
    print(f"Wrote {out}")
