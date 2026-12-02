"""The judgment step: Claude reads one inspection report and proposes the quote lines,
the impairments and what not to bill. Code prices and checks everything it proposes
(quote/guard.py), so the model never sets a price or a total."""

from __future__ import annotations

import json
import os
import time

from . import tools

MODEL = os.environ.get("QUOTE_MODEL", "claude-opus-5-5")
PRICE_IN, PRICE_OUT = 4.0 / 1e6, 20.0 / 1e6  # USD per token, list price

SYSTEM = """You are the service office estimator at a fire and life safety company that has bought many local
branches. Each branch writes inspection reports its own way and keeps its own price book.

Read the inspection report and propose the repair quote the office will review. Rules:
1. Quote only deficiencies that need a repair or replacement the customer pays for. Periodic work the
   report says is due now (a hydrostatic test, for example) is billable work too.
2. Do not quote recommendations, items the technician fixed on site at no charge, or things the
   owner must do themselves (moving storage, for example). List each in not_quoted with its reason.
3. Quantities are exactly what the report supports. If the technician fixed some units on site,
   quote only the rest. A report that repeats an item in a summary is still one repair.
4. Find the matching item in THIS branch's price book with search_price_book. Use its SKU.
   Never invent a SKU. You do not set prices; the office system prices from the book.
5. Check the site contract with get_site_contract. Items the contract covers are not billed.
6. An impairment is a whole system or zone taken out of service, so it would not protect the building
   in a fire right now: a closed control valve, a fire pump that does not start, an alarm panel
   without primary power, and the like. A failed or damaged device in a system that is otherwise
   working (a smoke detector, pull station, horn strobe, tamper switch, standby battery, exit light,
   sprinkler head, or extinguisher) is a deficiency to quote, not an impairment. Report every
   impairment, even if it is not quotable.
   The office calls the customer about impairments the same day.
7. For every line, impairment and not_quoted item, copy the exact words from the report that
   support it into `quote`, character for character.
Call submit_quote once when you are done."""

TOOL_SPECS = [
    {"name": "search_price_book", "description": "Search this branch's price book by words. Returns SKUs and descriptions.",
     "input_schema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}},
    {"name": "get_site_contract", "description": "The site's service contract: what it covers, discount, approval threshold.",
     "input_schema": {"type": "object", "properties": {"site_id": {"type": "string"}}, "required": ["site_id"]}},
]
SUBMIT = {
    "name": "submit_quote", "description": "Submit the proposed quote for the office to review.",
    "input_schema": {
        "type": "object",
        "properties": {
            "lines": {"type": "array", "items": {"type": "object", "properties": {
                "sku": {"type": "string"}, "qty": {"type": "integer"}, "quote": {"type": "string"}},
                "required": ["sku", "qty", "quote"]}},
            "impairments": {"type": "array", "items": {"type": "object", "properties": {
                "system": {"type": "string", "enum": ["sprinkler", "fire_alarm", "fire_pump", "other"]},
                "quote": {"type": "string"}}, "required": ["system", "quote"]}},
            "not_quoted": {"type": "array", "items": {"type": "object", "properties": {
                "quote": {"type": "string"},
                "reason": {"type": "string", "enum": ["recommendation", "corrected_on_site", "customer_action",
                                                       "covered_by_contract", "needs_evaluation", "other"]}},
                "required": ["quote", "reason"]}},
        },
        "required": ["lines", "impairments", "not_quoted"],
    },
}


def run(report_id: str, branch: str, site_id: str, client=None) -> dict:
    import anthropic

    client = client or anthropic.Anthropic()
    report = tools.get_report(report_id)
    messages = [{"role": "user", "content": f"Branch {branch}. Site {site_id}. Report {report_id}:\n\n{report}"}]
    calls, usage = [], {"input_tokens": 0, "output_tokens": 0}
    t0 = time.time()
    for _ in range(16):
        msg = client.messages.create(model=MODEL, max_tokens=8000, system=SYSTEM,
                                     tools=[*TOOL_SPECS, SUBMIT], messages=messages)
        usage["input_tokens"] += msg.usage.input_tokens
        usage["output_tokens"] += msg.usage.output_tokens
        messages.append({"role": "assistant", "content": msg.content})
        results, proposal = [], None
        for block in msg.content:
            if block.type != "tool_use":
                continue
            if block.name == "submit_quote":
                proposal = block.input
                continue
            if block.name == "search_price_book":
                out = tools.search_price_book(branch, block.input.get("query", ""))
            elif block.name == "get_site_contract":
                out = tools.get_site_contract(block.input.get("site_id", site_id))
            else:
                out = {"error": "unknown tool"}
            calls.append({"tool": block.name, "args": block.input})
            results.append({"type": "tool_result", "tool_use_id": block.id, "content": json.dumps(out)})
        if proposal is not None:
            break
        if not results:
            messages.append({"role": "user", "content": "Call submit_quote with your proposal."})
            continue
        messages.append({"role": "user", "content": results})
    usage["seconds"] = round(time.time() - t0, 1)
    usage["cost_usd"] = round(usage["input_tokens"] * PRICE_IN + usage["output_tokens"] * PRICE_OUT, 5)
    usage["model"] = MODEL
    return {"report_id": report_id, "proposal": proposal or {"lines": [], "impairments": [], "not_quoted": []},
            "calls": calls, "usage": usage}
