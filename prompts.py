"""Ready-made workflows (MCP Prompts) that appear in Claude Desktop.

Tools = functions Claude calls. Prompts = instructions the user starts with one click.
"""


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