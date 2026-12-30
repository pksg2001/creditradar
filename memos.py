"""Write a readable credit memo for every judged case: python memos.py

Nothing new is decided here. The scores come from compute_all, the evidence from the
saved findings, and the arguments word for word from reports/verdicts.json. Names are
added back only now, after the committee has decided.
"""
import committee
import store

MEMO_DIR = committee.ROOT / "reports" / "memos"

NAMES = {
    "current_ratio": "Current ratio", "debt_to_equity": "Debt-to-equity",
    "interest_coverage": "Interest coverage", "dscr": "DSCR",
    "cash_flow_quality": "Cash-flow quality", "receivable_days": "Receivable days",
    "altman_z_double_prime": "Altman Z''", "beneish_m_score": "Beneish M",
    "governance.pledge": "Promoter pledging", "governance.related_party": "Related-party exposure",
    "governance.auditor": "Auditor", "governance.contingent": "Contingent liabilities",
    "governance.restatement": "Restatement",
}
KEY_FIGURES = {
    "revenue": "Revenue", "net_profit": "Net profit", "operating_cash_flow": "Cash from operations",
    "short_term_borrowings": "Short-term borrowings", "long_term_borrowings": "Long-term borrowings",
    "total_equity": "Net worth", "total_assets": "Total assets",
}


def _cell(text) -> str:
    return str(text).replace("|", "/").replace("\n", " ")


def _pages(result: dict) -> str:
    ev = result.get("evidence")
    if isinstance(ev, dict):
        return ", ".join(sorted({v.split(" ")[0] for v in ev.values()}))
    return ev or ""


def _bullets(items: list[str]) -> list[str]:
    return [f"- {_cell(i)}" for i in items]


def memo(label: str) -> str:
    case = committee._cases()[label]
    runs = [r for r in committee._verdicts() if r["case"] == label]
    last = runs[-1]
    fin = store.load_financials(case["company"], case["fy"])
    res = store.compute_all(case["company"], case["fy"])
    cur, prev, unit = fin["current_year"], fin["prior_year"], fin["unit"]

    out = [f"# Credit memo: {case['company']}, {case['fy']}", "",
           f"**Committee decision: {last['verdict']}** (confidence: {last['confidence']})", "",
           f"Reviewed anonymously as {label}. Run {last['run']} of {len(runs)} is shown"
           + (f"; earlier: {', '.join(r['verdict'] for r in runs[:-1])}." if len(runs) > 1 else ".")
           + f" Source: {fin['basis']} annual report. Pages are the printed page numbers.", "",
           f"## Key figures ({unit})", "", "| Figure | This year | Last year | Page |", "| --- | --- | --- | --- |"]
    out += [f"| {name} | {cur[k]['value']:,.2f} | {prev[k]['value']:,.2f} | p.{cur[k]['page']} |"
            for k, name in KEY_FIGURES.items()]

    out += ["", "## Financial and forensic checks", "",
            "| Check | Last year | This year | Status | Pages |", "| --- | --- | --- | --- | --- |"]
    checks = {**res["current_year"], "beneish_m_score": res["beneish_m_score"]}
    for k, r in checks.items():
        before = res["prior_year"].get(k, {}).get("value")
        pages = "P&L, balance sheet, cash flow" if k == "beneish_m_score" else _pages(r)
        value = "n/m" if r["value"] is None else r["value"]
        out.append(f"| {NAMES[k]} | {'-' if before is None else before} | {value} | {r['status']} | {pages} |")

    out += ["", "## Governance checks", "", "| Check | Status | Finding | Evidence |", "| --- | --- | --- | --- |"]
    out += [f"| {NAMES['governance.' + k]} | {r['status']} | {_cell(r['note'])} | {_cell(r['evidence'])} |"
            for k, r in res["governance"]["checks"].items()]

    out += ["", "## The debate", "",
            "The committee saw amounts only as an index (this year's total assets = 100).", "",
            "**Analyst: the case for lending**", "", last["analyst_case"], "",
            "**Skeptic: the case against**", "", *_bullets(last["skeptic_objections"]), "",
            "**Chair: the decision**", "", last["chair_reasoning"]]
    if last["flag_reviews"]:
        out += ["", "## RED flags reviewed", "", "| Flag | Judgement | Why |", "| --- | --- | --- |"]
        out += [f"| {NAMES.get(f['flag'], f['flag'])} | {f['judgement']} | {_cell(f['reason'])} |"
                for f in last["flag_reviews"]]
    if last["conditions"]:
        out += ["", "## Conditions", "", *_bullets(last["conditions"])]
    out += ["", "## Limits", "",
            f"- When asked which company this was, the model answered: \"{_cell(last['company_guess'])}\"",
            "- Backtest exercise by an AI committee, not lending or investment advice."]
    return "\n".join(out) + "\n"


def write_all() -> list[str]:
    MEMO_DIR.mkdir(parents=True, exist_ok=True)
    judged = {r["case"] for r in committee._verdicts()}
    written = []
    for label, case in committee._cases().items():
        if label in judged and "withdrawn" not in case:
            path = MEMO_DIR / (store._path(case["company"], case["fy"]).stem + ".md")
            path.write_text(memo(label))
            written.append(path.name)
    return written


if __name__ == "__main__":
    print("Wrote", ", ".join(write_all()))
