"""The credit committee: anonymous case files in, recorded verdicts out.

The model may know from its training what happened to a famous company, so the
committee never sees names, years, quotes or rupee amounts. Amounts are shown as
an index where current-year total assets = 100. The key (case -> company) is in
data/committee/cases.json and is not returned by any tool.
"""
import json
from datetime import datetime
from pathlib import Path
from typing import Literal

from mcp.server.mcpserver.exceptions import ToolError
from pydantic import BaseModel, Field, ValidationError

import store

ROOT = Path(__file__).parent
CASES_FILE = ROOT / "data" / "committee" / "cases.json"
VERDICTS_FILE = ROOT / "reports" / "verdicts.json"

INDEXED_FIGURES = ("revenue", "profit_before_tax", "net_profit", "finance_costs",
                   "operating_cash_flow", "trade_receivables", "current_assets",
                   "current_liabilities", "total_liabilities", "total_equity",
                   "long_term_borrowings", "short_term_borrowings", "current_maturities_ltd")


def _cases() -> dict:
    return json.loads(CASES_FILE.read_text())


def _case(case_id: str) -> tuple[str, dict]:
    label = "Case " + case_id.strip().upper().removeprefix("CASE").strip()
    cases = _cases()
    if label not in cases:
        raise ToolError(f"Unknown case {case_id!r}. Available: {', '.join(cases)}.")
    return label, cases[label]


def _trim(result: dict) -> dict:
    """Keep the score and rule; drop free text that could identify the company."""
    keep = ("value", "status", "zone", "rule", "weakest_component", "red_drivers")
    return {k: result[k] for k in keep if k in result}


def case_file(case_id: str) -> dict:
    """Get the anonymous case file for the credit committee, e.g. case_file("A").
    Holds every score, the red flags, key figures and context, with report pages.
    Amounts are an index: current-year total assets = 100. The company is hidden on
    purpose, so judge only the facts given."""
    label, case = _case(case_id)
    fin = store.load_financials(case["company"], case["fy"])
    res = store.compute_all(case["company"], case["fy"])
    cur, prev = fin["current_year"], fin["prior_year"]
    base = cur["total_assets"]["value"]

    def idx(value):
        return round(value / base * 100, 1)

    checks = res["governance"]["checks"]
    findings = store.load_governance(case["company"], case["fy"])
    aud = findings["auditor"]
    return {
        "case": label,
        "sector": case["sector"],
        "amounts": "Index: current-year total assets = 100",
        "null_values": "No meaningful number, e.g. a ratio to net worth when net worth is "
                       "negative, a cash ratio in a loss year, or a yes/no check",
        "key_figures": {f: {"current": idx(cur[f]["value"]), "prior": idx(prev[f]["value"]),
                            "page": cur[f]["page"]} for f in INDEXED_FIGURES},
        "context": {k: {"current": idx(v["current"]), "prior": idx(v["prior"]), "page": v["page"]}
                    for k, v in case["context"].items()},
        "scores_current_year": {k: _trim(v) for k, v in res["current_year"].items()},
        "scores_prior_year": {k: _trim(v) for k, v in res["prior_year"].items()},
        "beneish_m_score": {**_trim(res["beneish_m_score"]),
                            "indices": {k: v["value"] for k, v in
                                        res["beneish_m_score"]["indices"].items()}},
        "governance": {
            **{k: {**_trim(v), "page": (findings[k].get("evidence") or {}).get("page")}
               for k, v in checks.items()},
            "pledge_prior_year_pct": findings["pledge"].get("prior_year_pct"),
            "auditor_facts": {k: aud[k] for k in ("opinion", "emphasis_of_matter",
                                                  "going_concern_doubt", "caro_default_reported")},
            "restatement_kind": findings["restatement"].get("kind"),
        },
        "red_flags": res["summary"]["red_flags"],
    }


class FlagReview(BaseModel):
    flag: str
    judgement: Literal["real risk", "false alarm", "unclear"]
    reason: str = Field(min_length=20, description="Why, citing figures or pages from the case file")


class Verdict(BaseModel):
    verdict: Literal["Lend", "Lend with conditions", "Decline"]
    confidence: Literal["low", "medium", "high"]
    analyst_case: str = Field(min_length=40)
    skeptic_objections: list[str] = Field(min_length=3)
    flag_reviews: list[FlagReview]
    chair_reasoning: str = Field(min_length=40)
    conditions: list[str] = []
    company_guess: str = Field(min_length=2, description="Company you think this is, or 'no idea'")


def record_verdict(case_id: str, verdict: str, confidence: str, analyst_case: str,
                   skeptic_objections: list[str], flag_reviews: list[FlagReview],
                   chair_reasoning: str, company_guess: str,
                   conditions: list[str] | None = None) -> dict:
    """Record the Chair's decision on a case. Refused unless every RED flag in the case
    file has been reviewed and the Skeptic raised at least 3 objections.
      verdict: Lend / Lend with conditions / Decline;  confidence: low / medium / high
      flag_reviews: one per RED flag: flag, judgement (real risk / false alarm / unclear), reason
      company_guess: be honest; name the company if you think you recognise it, else 'no idea'"""
    label, case = _case(case_id)
    try:
        v = Verdict(verdict=verdict, confidence=confidence, analyst_case=analyst_case,
                    skeptic_objections=skeptic_objections, flag_reviews=flag_reviews,
                    chair_reasoning=chair_reasoning, conditions=conditions or [],
                    company_guess=company_guess)
    except ValidationError as err:
        problems = "; ".join(f"{'.'.join(map(str, e['loc']))}: {e['msg']}" for e in err.errors())
        raise ToolError(f"Verdict refused. Fix and call record_verdict again: {problems}") from err

    reds = set(store.compute_all(case["company"], case["fy"])["summary"]["red_flags"])
    reviewed = {f.flag for f in v.flag_reviews}
    if reds != reviewed:
        raise ToolError(f"Verdict refused. RED flags not reviewed: {sorted(reds - reviewed)}; "
                        f"not RED flags in this case: {sorted(reviewed - reds)}.")
    if v.verdict == "Lend with conditions" and not v.conditions:
        raise ToolError("Verdict refused. 'Lend with conditions' needs at least one condition.")

    records = json.loads(VERDICTS_FILE.read_text()) if VERDICTS_FILE.exists() else []
    run = 1 + sum(r["case"] == label for r in records)
    records.append({"case": label, "run": run,
                    "recorded_at": datetime.now().isoformat(timespec="seconds"), **v.model_dump()})
    VERDICTS_FILE.parent.mkdir(exist_ok=True)
    VERDICTS_FILE.write_text(json.dumps(records, indent=2, ensure_ascii=False))
    return {"recorded": label, "run": run, "verdict": v.verdict}
