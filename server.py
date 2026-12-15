"""CreditRadar MCP server: exposes credit-risk tools to Claude Desktop.

Never use print() here: stdout carries the MCP protocol.
"""
from mcp.server.mcpserver import MCPServer

import forensics
import ratios

mcp = MCPServer("creditradar")

# Each tool returns a dict with a value, a RED/AMBER/GREEN status and the rule used.
# Claude reads each function's docstring to decide when to call it.
TOOLS = (
    # Ratios (ratios.py)
    ratios.current_ratio,
    ratios.debt_to_equity,
    ratios.interest_coverage,
    ratios.dscr,
    ratios.cash_flow_quality,
    ratios.receivable_days,
    # Forensic scores (forensics.py)
    forensics.altman_z_double_prime,
    forensics.beneish_m_score,
)
for tool in TOOLS:
    mcp.tool()(tool)

if __name__ == "__main__":
    mcp.run()
