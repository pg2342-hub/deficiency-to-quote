"""One entry point for drafting a quote, used by the API, the MCP server and the tests."""

from __future__ import annotations

import json
import os
from pathlib import Path

from . import baseline, data
from .guard import finalize

RUNS = Path(__file__).resolve().parents[1] / "runs" / "claude"


def _meta(report_id: str) -> dict:
    for c in data.cases():
        if c["input"]["report_id"] == report_id:
            return c["input"]
    raise KeyError(report_id)


def draft(report_id: str, agent: str = "auto") -> dict:
    """agent: 'claude' (live, needs ANTHROPIC_API_KEY), 'replay' (recorded run 1), 'keyword', or 'auto'."""
    m = _meta(report_id)
    if agent == "auto":
        agent = "claude" if os.environ.get("ANTHROPIC_API_KEY") else ("replay" if (RUNS / "run_1.jsonl").exists() else "keyword")
    if agent == "keyword":
        proposal, usage = baseline.propose(report_id, m["branch"], m["site_id"]), None
    elif agent == "replay":
        recs = {r["report_id"]: r for r in map(json.loads, (RUNS / "run_1.jsonl").read_text().splitlines()) if r}
        proposal, usage = recs[report_id]["proposal"], recs[report_id]["usage"]
    elif agent == "claude":
        from . import claude_agent
        rec = claude_agent.run(report_id, m["branch"], m["site_id"])
        proposal, usage = rec["proposal"], rec["usage"]
    else:
        raise ValueError(agent)
    out = finalize(proposal, report_id, m["branch"], m["site_id"])
    out["drafted_by"] = agent
    if usage:
        out["usage"] = usage
    return out
