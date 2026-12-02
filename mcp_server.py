"""MCP server: the same tools the agent uses, plus drafting and the review queue, so any MCP
client (Claude Code, Claude Desktop, an internal platform) can work quotes.

    python mcp_server.py              # stdio
"""

from __future__ import annotations

import os

from mcp.server.mcpserver import MCPServer

from quote import db, drafting, tools

server = MCPServer("deficiency-to-quote", instructions=(
    "Draft repair quotes from fire and life safety inspection reports. Drafts are checked and priced by code. "
    "Approving a quote creates a work order; only do that when a person in the office says so."))


@server.tool()
def get_report(report_id: str) -> str:
    """The inspection report text."""
    return tools.get_report(report_id)


@server.tool()
def search_price_book(branch: str, query: str) -> list[dict]:
    """Search one branch's price book by words."""
    return tools.search_price_book(branch, query)


@server.tool()
def get_site_contract(site_id: str) -> dict:
    """The site's service contract terms."""
    return tools.get_site_contract(site_id)


@server.tool()
def draft_quote(report_id: str, agent: str = "auto") -> dict:
    """Draft and guard a quote for one report. agent: auto, claude, replay or keyword."""
    d = drafting.draft(report_id, agent)
    if os.environ.get("DATABASE_URL"):
        with db.connect() as conn:
            d["quote_id"] = db.save_draft(conn, d, d["drafted_by"])
    return d


@server.tool()
def review_queue() -> list[dict]:
    """Open drafts, impairments first."""
    with db.connect() as conn:
        return [{**r, "total": float(r["total"])} for r in db.queue(conn)]


@server.tool()
def approve_quote(quote_id: int, approver: str) -> dict:
    """Approve a draft and open its work order. Requires the name of the person approving."""
    with db.connect() as conn:
        return {"work_order_id": db.approve(conn, quote_id, approver)}


if __name__ == "__main__":
    server.run()
