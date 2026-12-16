"""CreditRadar MCP server: exposes credit-risk tools to Claude Desktop.

Never use print() here: stdout carries the MCP protocol.
"""
from mcp.server.mcpserver import MCPServer

import forensics
import ratios
import store

mcp = MCPServer("creditradar")

# Claude reads each function's docstring to decide when to call it.
TOOLS = (
    # Evidence layer (store.py): extract once, with page numbers, then analyse
    store.required_fields,
    store.save_financials,
    store.load_financials,
    store.list_saved,
    store.compute_all,
    # Single calculations, for quick what-ifs (ratios.py, forensics.py)
    ratios.current_ratio,
    ratios.debt_to_equity,
    ratios.interest_coverage,
    ratios.dscr,
    ratios.cash_flow_quality,
    ratios.receivable_days,
    forensics.altman_z_double_prime,
    forensics.beneish_m_score,
)
for tool in TOOLS:
    mcp.tool()(tool)

if __name__ == "__main__":
    mcp.run()
