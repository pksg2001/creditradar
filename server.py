"""CreditRadar MCP server: exposes credit-risk tools and workflows to Claude Desktop.

Never use print() here: stdout carries the MCP protocol.
"""
import logging
from pathlib import Path

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.prompts import Prompt
from mcp.server.mcpserver.resources import FunctionResource

import committee
import forensics
import prompts
import ratios
import resources
import store

LOG_DIR = Path(__file__).parent / "logs"
LOG_DIR.mkdir(exist_ok=True)
logging.basicConfig(filename=LOG_DIR / "creditradar.log", level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(name)s: %(message)s")

mcp = MCPServer("creditradar")


# ---------------------------------------------------------------- Tools
# Functions Claude can call. Claude reads each docstring to decide when to use it.

# Evidence layer (store.py): extract once with page numbers, then analyse.
mcp.add_tool(store.required_fields)
mcp.add_tool(store.save_financials)
mcp.add_tool(store.load_financials)
mcp.add_tool(store.list_saved)
mcp.add_tool(store.compute_all)
mcp.add_tool(store.save_governance)
mcp.add_tool(store.load_governance)

# Credit committee (committee.py): anonymous case in, recorded verdict out.
mcp.add_tool(committee.add_case)
mcp.add_tool(committee.case_file)
mcp.add_tool(committee.record_verdict)

# Single calculations for quick what-ifs (ratios.py).
mcp.add_tool(ratios.current_ratio)
mcp.add_tool(ratios.debt_to_equity)
mcp.add_tool(ratios.interest_coverage)
mcp.add_tool(ratios.dscr)
mcp.add_tool(ratios.cash_flow_quality)
mcp.add_tool(ratios.receivable_days)

# Forensic scores (forensics.py).
mcp.add_tool(forensics.altman_z_double_prime)
mcp.add_tool(forensics.beneish_m_score)


# ---------------------------------------------------------------- Prompts
# Ready-made workflows the user starts with one click in Claude Desktop (prompts.py).

mcp.add_prompt(Prompt.from_function(prompts.extract_financials))
mcp.add_prompt(Prompt.from_function(prompts.extract_governance))
mcp.add_prompt(Prompt.from_function(prompts.credit_committee))


# ---------------------------------------------------------------- Resources
# Documents Claude can read to explain or justify a judgement (resources.py).

mcp.add_resource(FunctionResource(uri="creditradar://thresholds", name="thresholds",
                                  description=resources.thresholds.__doc__,
                                  mime_type="text/markdown", fn=resources.thresholds))
mcp.add_resource(FunctionResource(uri="creditradar://method", name="method",
                                  description=resources.method.__doc__,
                                  mime_type="text/markdown", fn=resources.method))


if __name__ == "__main__":
    mcp.run()
