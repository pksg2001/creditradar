"""CreditRadar MCP server: exposes credit-risk tools to Claude Desktop.

Never use print() here: stdout carries the MCP protocol.
"""
from mcp.server.mcpserver import MCPServer

import ratios

mcp = MCPServer("creditradar")

# Ratio tools. Each returns {"value", "status", "rule", "note"}.
# Claude reads each function's docstring to decide when to call it.
for tool in (
    ratios.current_ratio,
    ratios.debt_to_equity,
    ratios.interest_coverage,
    ratios.dscr,
    ratios.cash_flow_quality,
    ratios.receivable_days,
):
    mcp.tool()(tool)

if __name__ == "__main__":
    mcp.run()
