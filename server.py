from mcp.server.mcpserver import MCPServer

mcp = MCPServer("creditradar")

@mcp.tool()
def current_ratio(current_assets: float, current_liabilities: float) -> float:
    """Liquidity check: current assets divided by current liabilities.
    Below 1.0 means short-term obligations exceed short-term assets."""
    return round(current_assets / current_liabilities, 2)

@mcp.tool()
def debt_to_equity(total_debt: float, shareholders_equity: float) -> float:
    """Leverage check: total debt divided by shareholders' equity.
    Above 2.0 is usually a warning sign for non-financial companies."""
    return round(total_debt / shareholders_equity, 2)

if __name__ == "__main__":
    mcp.run()