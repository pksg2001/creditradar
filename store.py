"""Save, load and analyse extracted company data (data/<company>_<FY>.json)."""
import json
import logging
import re
from pathlib import Path

from mcp.server.mcpserver.exceptions import ToolError
from pydantic import ValidationError

import forensics
import governance
import ratios
from schema import REQUIRED_FIELDS, CompanyData, Figure, GovernanceData, normalise_fy

DATA_DIR = Path(__file__).parent / "data"
log = logging.getLogger("creditradar")


def _path(company: str, fy: str) -> Path:
    slug = re.sub(r"[^a-z0-9]+", "", company.lower())
    return DATA_DIR / f"{slug}_{normalise_fy(fy)}.json"


def _explain(err: ValidationError) -> str:
    """Turn pydantic's error into one plain line per problem, e.g. 'fy: must look like FY2018'."""
    lines = []
    for e in err.errors():
        where = ".".join(str(x) for x in e["loc"])
        lines.append(f"- {where}: {e['msg']} (got {e.get('input')!r})"[:300])
    return "Save refused. Fix these and call save_financials again:\n" + "\n".join(lines)


def _refuse_if_judged(company: str, fy: str) -> None:
    """Data behind a recorded verdict is locked, so the verdict always matches its evidence."""
    import committee                    # imported here because committee imports store
    if label := committee.judged_case(company, fy):
        raise ToolError(f"{label} already has a verdict based on this data, so it is locked. "
                        "To correct it, the user must first withdraw the case from the terminal.")


def required_fields() -> dict:
    """List every figure CreditRadar needs per year, and where to find it in an annual report.
    Call this BEFORE extracting figures from a report."""
    return REQUIRED_FIELDS


def save_financials(company: str, fy: str, unit: str, report_file: str,
                    current_year: dict[str, Figure], prior_year: dict[str, Figure],
                    basis: str = "standalone") -> dict:
    """Save figures extracted from an annual report. EVERY figure needs a value,
    the page number printed on the report, and its source (statement or note).
    Both years come from the same report (current year and comparative prior year).
    Rejects the save if any required figure or page is missing."""
    log.info("save_financials called: %s %s", company, fy)
    _refuse_if_judged(company, fy)
    try:
        data = CompanyData(company=company, fy=fy, unit=unit, basis=basis,
                           report_file=report_file, current_year=current_year,
                           prior_year=prior_year)
        DATA_DIR.mkdir(exist_ok=True)
        path = _path(company, fy)
        path.write_text(data.model_dump_json(indent=2))
    except ValidationError as err:
        log.warning("save_financials refused for %s %s: %s", company, fy, err)
        raise ToolError(_explain(err)) from err
    except Exception:
        log.exception("save_financials failed for %s %s", company, fy)
        raise
    log.info("saved %s", path.name)
    return {"saved": str(path.name), "figures": 2 * len(REQUIRED_FIELDS)}


def load_financials(company: str, fy: str) -> dict:
    """Load previously saved figures for a company and financial year."""
    path = _path(company, fy)
    if not path.exists():
        raise ToolError(f"No saved data for {company} {fy}. Saved so far: {list_saved()}. "
                        "Run save_financials first.")
    return json.loads(path.read_text())


def list_saved() -> list[str]:
    """List companies and years with saved data, and whether governance is done."""
    out = []
    for p in sorted(DATA_DIR.glob("*.json")):
        if p.stem.endswith("_governance"):
            continue
        has_gov = (DATA_DIR / f"{p.stem}_governance.json").exists()
        out.append(p.stem + ("" if has_gov else "  (governance not yet extracted)"))
    return out


def _gov_path(company: str, fy: str) -> Path:
    return _path(company, fy).with_name(_path(company, fy).stem + "_governance.json")


def save_governance(company: str, fy: str, unit: str, pledge: dict, related_party: dict,
                    auditor: dict, contingent: dict, restatement: dict) -> dict:
    """Save the five governance findings read from an annual report's text.
    Every finding needs evidence: the PRINTED page number and a short exact quote.
      pledge:        pct_of_promoter_shares_pledged, prior_year_pct, detail, evidence
      related_party: exposure (loans/advances/guarantees to related parties, same unit
                     as the financials), detail, evidence
      auditor:       opinion (unmodified/qualified/adverse/disclaimer), emphasis_of_matter,
                     going_concern_doubt, caro_default_reported, detail, evidence
      contingent:    total, detail, evidence
      restatement:   found, detail, evidence (only if found)
    Save the financials first (save_financials): governance is scored against net worth."""
    log.info("save_governance called: %s %s", company, fy)
    _refuse_if_judged(company, fy)
    try:
        data = GovernanceData(company=company, fy=fy, unit=unit, pledge=pledge,
                              related_party=related_party, auditor=auditor,
                              contingent=contingent, restatement=restatement)
        path = _gov_path(company, fy)
        path.write_text(data.model_dump_json(indent=2))
    except ValidationError as err:
        log.warning("save_governance refused for %s %s: %s", company, fy, err)
        raise ToolError(_explain(err).replace("save_financials", "save_governance")) from err
    log.info("saved %s", path.name)
    return {"saved": path.name, "findings": 5}


def load_governance(company: str, fy: str) -> dict:
    """Load previously saved governance findings for a company and financial year."""
    path = _gov_path(company, fy)
    if not path.exists():
        raise ToolError(f"No governance findings for {company} {fy}. Run save_governance first.")
    return json.loads(path.read_text())


def _evidence(year: dict, *fields: str) -> dict:
    return {f: f"p.{year[f]['page']} ({year[f]['source']})" for f in fields}


def _year_metrics(y: dict) -> dict:
    v = {k: f["value"] for k, f in y.items()}
    total_debt = v["long_term_borrowings"] + v["short_term_borrowings"] + v["current_maturities_ltd"]
    ebit = v["profit_before_tax"] + v["finance_costs"]
    ebitda = ebit + v["depreciation"]

    def with_ev(result, *fields):
        result["evidence"] = _evidence(y, *fields)
        return result

    return {
        "current_ratio": with_ev(ratios.current_ratio(v["current_assets"], v["current_liabilities"]),
                                 "current_assets", "current_liabilities"),
        "debt_to_equity": with_ev(ratios.debt_to_equity(total_debt, v["total_equity"]),
                                  "long_term_borrowings", "short_term_borrowings",
                                  "current_maturities_ltd", "total_equity"),
        "interest_coverage": with_ev(ratios.interest_coverage(ebit, v["finance_costs"]),
                                     "profit_before_tax", "finance_costs"),
        "dscr": with_ev(ratios.dscr(ebitda - v["tax_expense"],
                                    v["finance_costs"] + v["current_maturities_ltd"]),
                        "profit_before_tax", "finance_costs", "depreciation",
                        "tax_expense", "current_maturities_ltd"),
        "cash_flow_quality": with_ev(ratios.cash_flow_quality(v["operating_cash_flow"], v["net_profit"]),
                                     "operating_cash_flow", "net_profit"),
        "altman_z_double_prime": with_ev(forensics.altman_z_double_prime(
            working_capital=v["current_assets"] - v["current_liabilities"],
            retained_earnings=v["retained_earnings"], ebit=ebit,
            book_equity=v["total_equity"], total_assets=v["total_assets"],
            total_liabilities=v["total_liabilities"]),
            "current_assets", "current_liabilities", "retained_earnings",
            "profit_before_tax", "finance_costs", "total_equity",
            "total_assets", "total_liabilities"),
    }


def _beneish_inputs(y: dict) -> dict:
    v = {k: f["value"] for k, f in y.items()}
    return {"revenue": v["revenue"], "cost_of_goods_sold": v["cost_of_goods_sold"],
            "sga_expense": v["sga_expense"], "depreciation": v["depreciation"],
            "trade_receivables": v["trade_receivables"], "current_assets": v["current_assets"],
            "ppe_net": v["ppe_net"], "total_assets": v["total_assets"],
            "current_liabilities": v["current_liabilities"],
            "long_term_debt": v["long_term_borrowings"], "net_profit": v["net_profit"],
            "operating_cash_flow": v["operating_cash_flow"]}


def compute_all(company: str, fy: str) -> dict:
    """Run EVERY CreditRadar calculation on saved data in one call: 5 ratios and
    Altman Z'' for both years, receivable-days trend, the Beneish M-score, and the
    five governance checks (if governance findings have been saved).
    Each result lists the report pages its inputs came from ('evidence').
    Use this instead of calling the individual ratio tools for a saved company."""
    d = load_financials(company, fy)
    cur, prev = d["current_year"], d["prior_year"]
    rd_prev = ratios.receivable_days(prev["trade_receivables"]["value"], prev["revenue"]["value"])
    rd = ratios.receivable_days(cur["trade_receivables"]["value"], cur["revenue"]["value"],
                                prior_receivable_days=rd_prev["value"])
    rd["evidence"] = _evidence(cur, "trade_receivables", "revenue")
    beneish = forensics.beneish_m_score(_beneish_inputs(cur), _beneish_inputs(prev))
    beneish["evidence"] = "All P&L, balance sheet and cash-flow pages, both years"
    current, prior = _year_metrics(cur), _year_metrics(prev)
    current["receivable_days"] = rd
    all_results = {**current, "beneish_m_score": beneish}
    reds = sorted(k for k, r in all_results.items() if r["status"] == "RED")

    gov_path = _gov_path(company, fy)
    if gov_path.exists():
        gov = governance.governance_checklist(json.loads(gov_path.read_text()),
                                              net_worth=cur["total_equity"]["value"])
        reds += [f"governance.{k}" for k in gov["red_flags"]]
    else:
        gov = {"note": "Governance not yet extracted. Run the extract_governance prompt."}

    return {
        "company": d["company"], "fy": d["fy"], "unit": d["unit"], "basis": d["basis"],
        "current_year": current,
        "prior_year": prior,
        "beneish_m_score": beneish,
        "governance": gov,
        "summary": {"red_flags": reds, "red_count": len(reds)},
    }
