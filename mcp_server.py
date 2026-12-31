"""QuotePilot MCP server — exposes quote generation to AI agents."""
from mcp.server.fastmcp import FastMCP
from engine import generate_quote, quote_to_text, TRADES, CATALOG

mcp = FastMCP("QuotePilot")


@mcp.tool()
def generate_quote(trade: str, customer: str, job: str, items: list[dict]) -> str:
    """Generate a professional quote for a job.

    Args:
        trade: one of general, plumbing, electrical, hvac, painting, landscaping, roofing, concrete
        customer: customer name
        job: short job description
        items: list of line items. Each is either
               {"catalog": "<catalog_key>", "qty": N, "labor_hours": H}
               or {"description": "...", "qty": N, "unit_cost": X, "labor_hours": H}

    Returns a formatted quote with subtotal, labor, margin, tax, and total.
    """
    q = generate_quote(trade, customer, job, items)
    return quote_to_text(q)


@mcp.tool()
def list_trades() -> str:
    """List available trade profiles with labor rates."""
    return "\n".join(f"{k}: {v['name']} (${v['labor_rate']}/hr)" for k, v in TRADES.items())


@mcp.tool()
def list_catalog() -> str:
    """List the common materials catalog."""
    return "\n".join(f"{k}: {v['name']} (${v['cost']}/{v['unit']})" for k, v in CATALOG.items())


if __name__ == "__main__":
    mcp.run(transport="stdio")
