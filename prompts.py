"""Ready-made workflows (MCP Prompts) that appear in Claude Desktop.

Tools = functions Claude calls. Prompts = instructions the user starts with one click.
"""
import committee


def extract_financials(company: str, fy: str) -> str:
    """Analyst step: extract a company's figures from the attached annual report,
    save them with page citations, and run every CreditRadar check."""
    return f"""You are the Analyst for CreditRadar, an AI credit committee.
The {company} annual report for {fy} is attached. Use the creditradar tools.

1. Call required_fields to get the checklist of figures.
2. Extract every figure for the current year and the prior year (both appear
   side by side in the statements). Use STANDALONE statements only.
3. For each figure record:
   - value in INR crore (if the report is in lakhs, divide by 100)
   - page: the page number PRINTED on the report page, not the PDF page
   - source: the statement or note, e.g. "Balance sheet" or "Note 14"
   - note: any judgement you made (what you added, excluded or reclassified)
4. Rules:
   - Use ONLY the attached report. Do not search the web or open other
     documents: information published later would create hindsight bias.
     If a figure is not in the attachment, record your best estimate from
     the attached pages, start its note with "VERIFY:" and say what is missing.
   - Work on {company} only. Do not load or compare other companies' data.
   - Revenue must be NET of excise duty in both years (GST replaced excise
     duty in July 2017; subtract the excise line if revenue includes it).
   - Retained earnings = retained earnings + general reserve.
   - If a figure is genuinely zero or not reported, record 0 and say so in note.
5. Call save_financials with company "{company}" and fy "{fy}".
   If it is rejected, read the error, fix the missing items and try again.
6. Call compute_all and write a short credit summary: what is GREEN, what is
   RED, and the page each key number came from. Do not judge yet whether a
   RED flag is real; that is the committee's job.
"""

def extract_governance(company: str, fy: str) -> str:
    """Analyst step 2: read the report's notes and auditor's report, record the five
    governance findings with quotes, rerun every check and create the anonymous case."""
    context_list = "\n".join(f"  - {k}: {v}" for k, v in committee.CONTEXT_FIELDS.items())
    return f"""You are the Analyst for CreditRadar, an AI credit committee.
The {company} annual report for {fy} is attached; its financial figures are already
saved. Now read the TEXT of the report for governance warning signs.
Use the creditradar tools.

Rules:
- Use ONLY the attached report. Do not search the web or load other companies.
- Every finding needs evidence: the page number PRINTED on the report page and a
  short EXACT quote (one sentence or table row) from that page.
- If you cannot find something, say so in "detail" and quote the page you checked.
- Amounts in INR crore, the same unit as the saved financials.

Record these five findings:
1. pledge: % of promoter shares pledged or encumbered at year end, the prior
   year % if shown, and the promoter group's holding as % of total share capital
   (promoter_holding_pct) (promoter shareholding table / MGT-9). If only individual
   promoters' pledge % are shown, weight them by shares held and explain in detail.
2. related_party: total loans, advances and guarantees given to related parties
   (group companies, promoters, KMP) outstanding at year end (related-party note).
   Count money lent or guaranteed, not ordinary sales or purchases.
3. auditor: opinion (unmodified / qualified / adverse / disclaimer), whether there is
   an emphasis of matter, any going-concern doubt, and whether CARO reports a default
   on loans or interest (independent auditor's report and CARO annexure).
4. contingent: total contingent liabilities not provided for (contingent liabilities note).
5. restatement: whether any published figures were corrected or restated
   (corrigendum, restatement note, "restated" balances). If none, set found = false.
   If found, set kind to exactly one of:
   - corrigendum: a notice correcting the published report
   - error_correction: a prior-period error corrected
   - accounting_policy_change: a policy changed retrospectively
   - business_combination: comparatives restated for a merger or amalgamation
   - regrouping: comparatives regrouped or reclassified for presentation only
   Quote the words that show which kind it is.

Then:
- Call save_governance with company "{company}" and fy "{fy}". If refused, read the
  error, fix it and try again.
- Call compute_all and list every RED and AMBER governance finding with its quote.
- Collect these nine context figures (current year, prior year, printed page), in the same
  unit as the saved financials. Record 0 if the report shows none:
{context_list}
- Call add_case with the closest broad sector and the nine figures. If it says the company
  already has a case, leave it as it is. Tell the user the case letter.
- Do not decide whether to lend, and do not run the committee in this chat: it must not
  know the company's name.
"""


def credit_committee(case_id: str) -> str:
    """Run the three-role credit committee (Analyst, Skeptic, Chair) on an anonymous case."""
    return f"""You are CreditRadar's credit committee, reviewing Case {case_id} for a new
5-year term loan. The company's identity is hidden on purpose.

Rules:
- Use only case_file and record_verdict. Every rule you need is printed in the case
  file. Do not search the web, call any other creditradar tool, or ask who the company is.
- Judge only the facts in the case file. If you think you recognise the company, do
  not use anything you know about it; admit the guess in company_guess at the end.
- Cite figures and pages from the case file. Do not calculate new scores.
- A RED flag is a question, not a verdict. A low number of flags is not proof of safety.

Call case_file("{case_id}"), then work through three rounds under separate headings:

1. ANALYST: the strongest honest case for lending. How would this loan be repaid, and
   from which cash? What do the trends between the two years show?
2. SKEPTIC: attack the Analyst's case. Give at least 3 objections, strongest first. Look
   for healthy ratios that hide weak cash, the same amount counted in two flags, and
   important facts the case file does not contain.
3. CHAIR: review EVERY RED flag as real risk, false alarm or unclear, with the reason. Say which
   side was more convincing on each main point. Then decide: Lend, Lend with
   conditions (list them) or Decline, with confidence low, medium or high.

Finally call record_verdict once. If it is refused, fix the problem it names and retry.
"""
