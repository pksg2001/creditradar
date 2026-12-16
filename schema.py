"""What one company's extracted data must look like.

Every figure is a Figure: a value PLUS the page it came from. A figure without
a page is rejected, which is what makes every number in a credit memo checkable.
"""
from pydantic import BaseModel, Field, field_validator

# The figures needed for one year. Each maps to a line in the annual report.
REQUIRED_FIELDS = {
    # Profit & loss
    "revenue":               "Revenue from operations",
    "cost_of_goods_sold":    "Materials consumed + purchases + change in inventories (airlines: fuel)",
    "sga_expense":           "Employee benefits + other expenses (+ selling expenses if shown separately)",
    "depreciation":          "Depreciation and amortisation",
    "finance_costs":         "Finance costs (interest)",
    "profit_before_tax":     "Profit / (loss) before tax",
    "tax_expense":           "Total tax expense (current + deferred)",
    "net_profit":            "Profit / (loss) for the year",
    # Cash flow
    "operating_cash_flow":   "Net cash from operating activities",
    # Balance sheet
    "current_assets":        "Total current assets",
    "current_liabilities":   "Total current liabilities",
    "trade_receivables":     "Trade receivables (current)",
    "ppe_net":               "Property, plant and equipment (net)",
    "total_assets":          "Total assets",
    "total_liabilities":     "Total liabilities (non-current + current)",
    "total_equity":          "Total equity (can be negative)",
    "retained_earnings":     "Retained earnings / surplus in P&L (within other equity)",
    "long_term_borrowings":  "Non-current borrowings",
    "short_term_borrowings": "Current borrowings",
    "current_maturities_ltd": "Current maturities of long-term debt (in other financial liabilities note)",
}


class Figure(BaseModel):
    """One number from the annual report, with its evidence."""
    value: float
    page: int = Field(ge=1, description="Page number PRINTED on the annual report page")
    source: str = Field(min_length=3, description="Statement or note, e.g. 'Balance sheet' or 'Note 20'")
    note: str = ""


class CompanyData(BaseModel):
    company: str
    fy: str = Field(pattern=r"^FY\d{4}$", description="Financial year, e.g. FY2018 for 2017-18")
    unit: str = Field(description="Unit of every value, e.g. 'INR crore' or 'INR lakh'")
    basis: str = "standalone"
    report_file: str
    current_year: dict[str, Figure]
    prior_year: dict[str, Figure]

    @field_validator("current_year", "prior_year")
    @classmethod
    def all_fields_present(cls, year: dict[str, Figure]) -> dict[str, Figure]:
        missing = sorted(set(REQUIRED_FIELDS) - set(year))
        if missing:
            raise ValueError(f"missing figures: {', '.join(missing)}")
        return year
