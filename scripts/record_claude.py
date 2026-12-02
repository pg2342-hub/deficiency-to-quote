"""Record one live Claude run over all 30 reports: runs/claude/run_<k>.jsonl.

    ANTHROPIC_API_KEY=... python scripts/record_claude.py --run 1
"""

from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from quote import claude_agent, data  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", type=int, required=True)
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    cases = data.cases()

    def one(c):
        i = c["input"]
        for attempt in range(3):
            try:
                return claude_agent.run(i["report_id"], i["branch"], i["site_id"])
            except Exception as e:  # rate limits, overloaded
                err = e
        raise err

    with ThreadPoolExecutor(a.workers) as ex:
        recs = list(ex.map(one, cases))
    out = ROOT / "runs" / "claude" / f"run_{a.run}.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("".join(json.dumps(r) + "\n" for r in recs))
    cost = sum(r["usage"]["cost_usd"] for r in recs)
    print(f"run {a.run}: {len(recs)} reports, ${cost:.2f}")


if __name__ == "__main__":
    main()
