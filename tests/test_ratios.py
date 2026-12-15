import ratios


def test_ratio_stubs_exist():
    """Placeholder: every planned ratio function is defined and callable."""
    for name in (
        "current_ratio",
        "debt_to_equity",
        "interest_coverage",
        "dscr",
        "cash_flow_quality",
        "receivable_days",
    ):
        assert callable(getattr(ratios, name))
