"""The tools the agent (and the MCP server) can call. Read-only: nothing here changes a quote."""

from __future__ import annotations

import re

from . import data

_WORD = re.compile(r"[a-z0-9]+")


def _tokens(s: str) -> set[str]:
    out = set()
    for t in _WORD.findall(s.lower()):
        out.add(t[:-1] if t.endswith("s") and len(t) > 3 else t)
    return out


def get_site_contract(site_id: str) -> dict:
    """The site's service contract: what it covers, its discount, and the quote size that needs the customer's approval."""
    s = data.sites().get(site_id)
    if not s:
        return {"error": f"unknown site {site_id}"}
    return {"site_id": site_id, "name": s["name"], "branch": s["branch"], **s["contract"]}


def search_price_book(branch: str, query: str, limit: int = 5) -> list[dict]:
    """Search one branch's price book by words. Each acquired branch names its items its own way."""
    book = data.price_books().get(branch)
    if not book:
        return [{"error": f"unknown branch {branch}"}]
    q = _tokens(query)
    scored = []
    for it in book["items"]:
        if it["catalog_key"] == "trip":
            continue  # the trip charge is added by code, never by the agent
        score = len(q & _tokens(it["description"]))
        if score:
            scored.append((score, it))
    scored.sort(key=lambda x: -x[0])
    return [{"sku": it["sku"], "description": it["description"], "unit": it["unit"]} for _, it in scored[:limit]]


def get_report(report_id: str) -> str:
    return data.report_text(report_id)
