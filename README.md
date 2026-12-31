# QuotePilot

Instant professional quotes for contractors — and the AI agents that serve them.

## What it does
QuotePilot turns a job description into a clean, sendable customer quote: materials, labor, margin, and tax, using trade-aware rates.

## MCP server
QuotePilot ships an MCP server so AI agents can generate quotes on the fly.

```bash
pip install mcp
python mcp_server.py   # stdio transport
```

Tools:
- `generate_quote(trade, customer, job, items)` — returns a formatted quote
- `list_trades()` — trade profiles + labor rates
- `list_catalog()` — common materials catalog

## Quote engine
`engine.py` is a standalone, dependency-free module:

```python
from engine import generate_quote, quote_to_text
q = generate_quote("plumbing", "Acme Homes", "Bathroom remodel", [
    {"catalog": "pex_pipe", "qty": 120},
    {"catalog": "fixture", "qty": 2},
    {"description": "Labor", "qty": 1, "unit_cost": 0, "labor_hours": 16},
])
print(quote_to_text(q))
```

## Landing page
`index.html` — self-contained marketing page. Serve with any static server.

## Deploy
```bash
docker build -t quotepilot .
docker run -d -p 8080:80 quotepilot
```

## Payments
Pro ($12/mo) and Studio ($29/mo) via Square.
