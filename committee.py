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

# The same context is collected for every company, so no case gets special treatment.
CONTEXT_FIELDS = {
    "inventories": "Inventories (balance sheet)",
    "cash_and_bank": "Cash and cash equivalents + other current bank balances",
    "current_investments": "Current investments",
    "trade_payables": "Trade payables, all categories",
    "assets_held_for_sale": "Assets classified as held for sale",
    "other_income": "Other income (P&L)",
    "operating_profit_before_working_capital":
        "Operating profit before working capital changes (cash flow statement)",
    "loans_and_guarantees_to_subsidiaries":
        "Loans, advances and guarantees given to subsidiaries only, gross of provisions",
    "guarantees_counted_in_both_governance_checks":
        "Guarantees included in BOTH the related-party and the contingent findings",
}

Sector = Literal["Consumer products", "Services", "Industrials", "Materials", "Healthcare",
                 "Technology", "Infrastructure"]


def _cases() -> dict:
    return json.loads(CASES_FILE.read_text())


def _case(case_id: str) -> tuple[str, dict]:
    label = "Case " + case_id.strip().upper().removeprefix("CASE").strip()
    cases = _cases()
    if label not in cases:
        raise ToolError(f"Unknown case {case_id!r}. Available: {', '.join(cases)}.")
    return label, cases[label]


def _open_case(case_id: str) -> tuple[str, dict]:
    """A case the committee may still work on (not withdrawn)."""
    label, case = _case(case_id)
    if "withdrawn" in case:
        raise ToolError(f"{label} was withdrawn and can no longer be reviewed.")
    return label, case


def _verdicts() -> list[dict]:
    return json.loads(VERDICTS_FILE.read_text()) if VERDICTS_FILE.exists() else []


def judged_case(company: str, fy: str) -> str | None:
    """The case label if this company and year already has a verdict and is not withdrawn."""
    judged = {r["case"] for r in _verdicts()}
    for label, c in _cases().items():
        if label in judged and "withdrawn" not in c \
                and store._path(c["company"], c["fy"]) == store._path(company, fy):
            return label
    return None


def _trim(result: dict) -> dict:
    """Keep the score and rule; drop free text that could identify the company."""
    keep = ("value", "status", "zone", "rule", "weakest_component", "red_drivers")
    return {k: result[k] for k in keep if k in result}


def case_file(case_id: str) -> dict:
    """Get the anonymous case file for the credit committee, e.g. case_file("A").
    Holds every score, the red flags, key figures and context, with report pages.
    Amounts are an index: current-year total assets = 100. The company is hidden on
    purpose, so judge only the facts given."""
    label, case = _open_case(case_id)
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


class ContextFigure(BaseModel):
    current: float
    prior: float
    page: int = Field(ge=1, description="Page number PRINTED on the annual report page")


def add_case(company: str, fy: str, sector: Sector, context: dict[str, ContextFigure]) -> dict:
    """Create the anonymous case file for a company, once save_financials and
    save_governance are done. Gives it the next free letter.
      sector:  the closest broad sector (kept broad so it does not identify the company)
      context: all nine figures listed in the extract_governance prompt, each with current,
               prior and printed page, in the same unit as the saved financials
    The real-world outcome is NOT recorded here; the user sets it later from the terminal."""
    fy = store.normalise_fy(fy)
    name = store.load_financials(company, fy)["company"]
    store.load_governance(company, fy)               # raises a clear error if missing
    missing, extra = set(CONTEXT_FIELDS) - set(context), set(context) - set(CONTEXT_FIELDS)
    if missing or extra:
        raise ToolError(f"Case refused. Missing context: {sorted(missing)}; "
                        f"not recognised: {sorted(extra)}. Fix and call add_case again.")
    cases = _cases()
    same = [k for k, c in cases.items()
            if "withdrawn" not in c
            and store._path(c["company"], c["fy"]) == store._path(company, fy)]
    if same:
        raise ToolError(f"{name} {fy} is already {same[0]}. Existing cases are not changed, so "
                        "recorded verdicts always match the file they were based on.")
    last = max((ord(k[-1]) for k in cases), default=ord("A") - 1)   # never reuse a letter
    if last >= ord("Z"):
        raise ToolError("All 26 case letters are in use.")
    label = f"Case {chr(last + 1)}"
    cases[label] = {"company": name, "fy": fy, "sector": sector, "outcome": "unknown",
                    "context": {k: ContextFigure.model_validate(context[k]).model_dump()
                                for k in CONTEXT_FIELDS}}
    CASES_FILE.write_text(json.dumps(cases, indent=2))
    return {"created": label, "next": f"Open a NEW chat and run credit_committee with "
                                      f"{label[-1]}. This chat knows the company's name."}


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
    label, case = _open_case(case_id)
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

    records = _verdicts()
    run = 1 + sum(r["case"] == label for r in records)
    records.append({"case": label, "run": run,
                    "recorded_at": datetime.now().isoformat(timespec="seconds"), **v.model_dump()})
    VERDICTS_FILE.parent.mkdir(exist_ok=True)
    VERDICTS_FILE.write_text(json.dumps(records, indent=2, ensure_ascii=False))
    return {"recorded": label, "run": run, "verdict": v.verdict}
