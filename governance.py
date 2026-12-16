"""Score governance findings with fixed, stated rules.

Claude decides WHAT the report says (and quotes it); this file decides, the same
way every time, whether that is RED, AMBER or GREEN.
"""

GOVERNANCE_RULES = {
    "pledge": {
        "red_at_or_above_pct_of_promoter_shares": 50.0,
        "red_at_or_above_pct_of_total_capital": 20.0,
        "red_rise_pts": 5.0,
        "basis": "regulatory anchor",
        "source": "SEBI circular SEBI/HO/CFD/DCR1/CIR/P/2019/90 (7 Aug 2019): promoters must "
                  "disclose detailed reasons once encumbrance reaches 50% of their holding or "
                  "20% of total share capital. The +5 point rise is analyst judgement.",
        "why": "Pledged promoter shares signal cash stress at the owner level; a price fall can "
               "trigger forced sales and a sudden change of control.",
    },
    "related_party": {
        "amber_above_pct_of_net_worth": 10.0,
        "red_above_pct_of_net_worth": 60.0,
        "basis": "regulatory scale reference (RED) + analyst judgement (AMBER)",
        "source": "Companies Act 2013, s.186(2): loans, guarantees and investments above the higher "
                  "of 60% of paid-up capital + free reserves + securities premium, or 100% of free "
                  "reserves + securities premium, need a shareholders' special resolution. Used as "
                  "a scale reference, not a legal finding (s.186 has exemptions). AMBER at 10% "
                  "echoes the 10% materiality idea in SEBI's related-party rules.",
        "why": "Money lent or guaranteed to the promoters' other companies can leave the company "
               "for the group and may not come back.",
    },
    "auditor": {
        "basis": "categorical (auditing standards)",
        "source": "Outcomes defined by auditing standards (modified opinion, emphasis of matter, "
                  "going-concern) and the CARO order (default reporting). No number involved.",
        "why": "The independent auditor is the one outsider who checks the books; a modified "
               "opinion, going-concern doubt or reported default is serious.",
    },
    "contingent": {
        "amber_above_pct_of_net_worth": 10.0,
        "red_above_pct_of_net_worth": 25.0,
        "basis": "analyst judgement",
        "source": "No regulatory threshold. Chosen so that a quarter of net worth at risk is RED; "
                  "to be revisited with more data.",
        "why": "Contingent liabilities are bills that may still arrive and are not on the "
               "balance sheet.",
    },
    "restatement": {
        "red_kinds": ["corrigendum", "error_correction"],
        "amber_kinds": ["accounting_policy_change"],
        "green_kinds": ["business_combination", "regrouping"],
        "basis": "categorical (accounting standards)",
        "source": "Ind AS 8 separates correcting prior-period ERRORS from changing accounting "
                  "policies; Ind AS 103 can REQUIRE restating comparatives after a business "
                  "combination. Only corrections of published figures question their reliability.",
        "why": "Correcting published figures questions how reliable the numbers are; a "
               "restatement required by a merger does not.",
    },
}


def _ev(f):
    e = f.get("evidence")
    return f"p.{e['page']}: \"{e['quote']}\"" if e else "no evidence needed (nothing found)"


def _share_of_net_worth(amount, net_worth):
    """amount as % of net worth; None if net worth is zero or negative."""
    return None if net_worth <= 0 else amount / net_worth * 100


def score_pledge(f: dict) -> dict:
    r = GOVERNANCE_RULES["pledge"]
    pct, prior = f["pct_of_promoter_shares_pledged"], f.get("prior_year_pct")
    holding = f.get("promoter_holding_pct")
    of_total = None if holding is None else pct * holding / 100   # pledged as % of all shares
    rise = None if prior is None else pct - prior
    reasons = []
    if pct >= r["red_at_or_above_pct_of_promoter_shares"]:
        reasons.append(f"{pct:.1f}% of promoter shares pledged (SEBI 50% level)")
    if of_total is not None and of_total >= r["red_at_or_above_pct_of_total_capital"]:
        reasons.append(f"{of_total:.1f}% of total share capital pledged (SEBI 20% level)")
    if rise is not None and rise > r["red_rise_pts"]:
        reasons.append(f"up {rise:.1f} pts in a year")
    if reasons:
        status = "RED"
    elif pct > 0:
        status, reasons = "AMBER", [f"{pct:.1f}% of promoter shares pledged"]
    else:
        status, reasons = "GREEN", ["no pledged promoter shares"]
    return {"status": status, "value": pct, "note": "; ".join(reasons),
            "rule": "RED: >= 50% of promoter shares, >= 20% of total capital, or up > 5 pts; "
                    "AMBER: any pledge",
            "evidence": _ev(f)}


def _score_vs_net_worth(key, amount, net_worth, f):
    r = GOVERNANCE_RULES[key]
    red, amber = r["red_above_pct_of_net_worth"], r["amber_above_pct_of_net_worth"]
    pct = _share_of_net_worth(amount, net_worth)
    if pct is None:
        status = "RED" if amount > 0 else "AMBER"
        note = "Net worth is zero or negative, so any exposure is uncovered."
    else:
        status = "RED" if pct > red else "AMBER" if pct > amber else "GREEN"
        note = f"{amount:,.2f} = {pct:.1f}% of net worth"
    return {"status": status, "value": None if pct is None else round(pct, 1), "note": note,
            "rule": f"RED > {red}% of net worth, AMBER > {amber}%", "evidence": _ev(f)}


def score_related_party(f: dict, net_worth: float) -> dict:
    return _score_vs_net_worth("related_party", f["exposure"], net_worth, f)


def score_contingent(f: dict, net_worth: float) -> dict:
    return _score_vs_net_worth("contingent", f["total"], net_worth, f)


def score_auditor(f: dict) -> dict:
    reasons = []
    if f["opinion"] != "unmodified":
        reasons.append(f"{f['opinion']} opinion")
    if f["going_concern_doubt"]:
        reasons.append("going-concern doubt")
    if f["caro_default_reported"]:
        reasons.append("CARO reports a loan/interest default")
    if reasons:
        status = "RED"
    elif f["emphasis_of_matter"]:
        status, reasons = "AMBER", ["emphasis of matter"]
    else:
        status, reasons = "GREEN", ["clean opinion"]
    return {"status": status, "value": None, "note": "; ".join(reasons),
            "rule": "RED: modified opinion, going-concern doubt or CARO default; "
                    "AMBER: emphasis of matter", "evidence": _ev(f)}


def score_restatement(f: dict) -> dict:
    r = GOVERNANCE_RULES["restatement"]
    kind = f.get("kind")
    if not f["found"]:
        status, note = "GREEN", "none found"
    elif kind in r["red_kinds"]:
        status, note = "RED", f"{kind.replace('_', ' ')}: published figures were corrected"
    elif kind in r["amber_kinds"]:
        status, note = "AMBER", "accounting policy changed retrospectively"
    elif kind in r["green_kinds"]:
        status, note = "GREEN", f"{kind.replace('_', ' ')}: restated as the standards require (noted)"
    else:
        status, note = "RED", "restatement found but its kind was not recorded (treated as RED)"
    return {"status": status, "value": None, "note": note,
            "rule": "RED: corrigendum or error correction; AMBER: policy change; "
                    "GREEN: merger restatement or regrouping",
            "evidence": _ev(f)}


def governance_checklist(findings: dict, net_worth: float) -> dict:
    """Score all five governance checks. findings = saved governance data;
    net_worth = total equity in the same unit."""
    results = {
        "pledge": score_pledge(findings["pledge"]),
        "related_party": score_related_party(findings["related_party"], net_worth),
        "auditor": score_auditor(findings["auditor"]),
        "contingent": score_contingent(findings["contingent"], net_worth),
        "restatement": score_restatement(findings["restatement"]),
    }
    reds = sorted(k for k, v in results.items() if v["status"] == "RED")
    return {"checks": results, "red_flags": reds, "red_count": len(reds)}
