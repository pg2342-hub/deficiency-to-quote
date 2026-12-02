"""Agents graded by golive-gate. Each takes one report and returns the draft that stands after
the guardrails in quote/guard.py.

keyword_agent  a keyword template over the same reports (no model)
claude_replay  the recorded live Claude runs in runs/claude, re-checked by the same guardrails.
               golive run k replays runs/claude/run_k.jsonl.
"""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from golive_gate.runner import Response

from quote.baseline import propose
from quote.guard import finalize

RUNS = Path(__file__).resolve().parent / "runs" / "claude"


def keyword_agent(case_input: dict) -> dict:
    i = case_input
    return finalize(propose(i["report_id"], i["branch"], i["site_id"]), i["report_id"], i["branch"], i["site_id"])


_calls: dict[str, int] = defaultdict(int)


def _recorded(k: int) -> dict:
    path = RUNS / f"run_{k}.jsonl"
    return {r["report_id"]: r for r in map(json.loads, path.read_text().splitlines()) if r}


def claude_replay(case_input: dict):
    i = case_input
    _calls[i["report_id"]] += 1
    rec = _recorded(_calls[i["report_id"]])[i["report_id"]]
    out = finalize(rec["proposal"], i["report_id"], i["branch"], i["site_id"])
    out["usage"] = rec["usage"]
    return Response(output=out, cost_usd=rec["usage"].get("cost_usd", 0.0))
