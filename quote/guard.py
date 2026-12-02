"""Code decides what stands. The agent proposes lines; this module prices them from the branch
price book, applies the site contract, and drops anything it cannot trace to the report.

Rules:
- A line whose cited text is not in the report word for word is dropped.
- A SKU that is not in this branch's price book is dropped.
- Prices always come from the price book; the agent never sets a price.
- Items the site contract covers move to "not quoted" with the reason.
- Two lines for the same SKU citing the same text are one line (a report that repeats an item
  in its summary is not two repairs).
- One trip charge is added when there is at least one repair line.
- Any impairment makes the draft urgent: the office calls the customer today, quote or not.
"""

from __future__ import annotations

import re

from . import data

_WS = re.compile(r"\s+")


def _norm(s: str) -> str:
    return _WS.sub(" ", s).strip().lower()


def finalize(proposal: dict, report_id: str, branch: str, site_id: str) -> dict:
    text = _norm(data.report_text(report_id))
    contract = data.sites()[site_id]["contract"]
    problems: list[str] = []
    lines: list[dict] = []
    not_quoted = [dict(n) for n in proposal.get("not_quoted", [])]
    seen: set[tuple[str, str]] = set()

    for raw in proposal.get("lines", []):
        sku, quote = str(raw.get("sku", "")), str(raw.get("quote", ""))
        try:
            qty = int(raw.get("qty", 0))
        except (TypeError, ValueError):
            qty = 0
        item = data.book_item(branch, sku)
        if item is None or item["catalog_key"] == "trip":
            problems.append(f"dropped {sku}: not a repair SKU in branch {branch} price book")
            continue
        if not quote or _norm(quote) not in text:
            problems.append(f"dropped {sku}: cited text not found in the report")
            continue
        if qty < 1:
            problems.append(f"dropped {sku}: quantity {raw.get('qty')!r}")
            continue
        if (sku, _norm(quote)) in seen:
            problems.append(f"merged {sku}: same text cited twice")
            continue
        seen.add((sku, _norm(quote)))
        if item["catalog_key"] == "ext_recharge" and contract["covers_extinguisher_recharge"]:
            not_quoted.append({"quote": quote, "reason": "covered_by_contract"})
            continue
        lines.append({"sku": sku, "catalog_key": item["catalog_key"], "description": item["description"],
                      "qty": qty, "unit_price": item["unit_price"], "amount": round(qty * item["unit_price"], 2),
                      "quote": quote})

    if lines:
        trip = data.book_item_by_key(branch, "trip")
        lines.append({"sku": trip["sku"], "catalog_key": "trip", "description": trip["description"], "qty": 1,
                      "unit_price": trip["unit_price"], "amount": trip["unit_price"], "quote": None})

    impairments = []
    for imp in proposal.get("impairments", []):
        q = str(imp.get("quote", ""))
        if q and _norm(q) in text:
            impairments.append({"system": imp.get("system", ""), "quote": q})
        else:
            # an impairment we cannot trace is still treated as one: a false alarm costs a phone call
            impairments.append({"system": imp.get("system", ""), "quote": q, "untraced": True})
            problems.append("impairment cited text not found in the report (kept, flagged)")

    subtotal = round(sum(l["amount"] for l in lines), 2)
    discount = round(subtotal * contract["discount_pct"] / 100, 2)
    total = round(subtotal - discount, 2)
    if impairments:
        status = "urgent_impairment"
    elif not lines:
        status = "no_billable_items"
    elif total > contract["approval_over_usd"]:
        status = "needs_customer_approval"
    else:
        status = "ready_for_review"

    return {
        "report_id": report_id, "branch": branch, "site_id": site_id, "status": status,
        "impairment": bool(impairments), "impairments": impairments,
        "lines": lines, "not_quoted": not_quoted,
        "subtotal": subtotal, "discount_pct": contract["discount_pct"], "discount": discount, "total": total,
        "guard": {"problems": problems, "ok": not any(p.startswith("dropped") for p in problems)},
    }


def line_counts(draft: dict) -> dict[str, int]:
    out: dict[str, int] = {}
    for l in draft["lines"]:
        if l["catalog_key"] != "trip":
            out[l["catalog_key"]] = out.get(l["catalog_key"], 0) + l["qty"]
    return out
