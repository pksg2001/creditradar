"""MCP Resources: documents Claude can read to explain or justify its judgements."""
from pathlib import Path

import forensics
import governance
import ratios

DOCS = Path(__file__).parent / "docs"


def thresholds() -> str:
    """Every rule CreditRadar uses to mark a result RED, AMBER or GREEN, and why."""
    lines = ["# CreditRadar thresholds", "",
             "Rules of thumb for Indian non-financial companies, applied identically to every borrower.", "",
             "## Ratios"]
    for name, rule in ratios.THRESHOLDS.items():
        lines.append(f"- **{name}**: {rule}")
    lines += ["", "## Forensic scores",
              f"- **Altman Z''**: distress below {forensics.ALTMAN_DISTRESS_BELOW}, "
              f"safe above {forensics.ALTMAN_SAFE_FROM} (emerging-markets version)",
              f"- **Beneish M**: RED above {forensics.BENEISH_THRESHOLD}",
              "", "## Governance"]
    for name, rule in governance.GOVERNANCE_RULES.items():
        limits = {k: v for k, v in rule.items() if k not in ("why", "basis", "source")}
        lines.append(f"- **{name}**: {limits or 'yes/no rule'}")
        lines.append(f"  - Basis: {rule['basis']}")
        lines.append(f"  - Source: {rule['source']}")
        lines.append(f"  - Why: {rule['why']}")
    lines += ["", "How these numbers were chosen: docs/GOVERNANCE_RULES.md"]
    return "\n".join(lines)


def method() -> str:
    """The CreditRadar credit method: principles, checks and how the committee decides."""
    return (DOCS / "METHOD.md").read_text()
