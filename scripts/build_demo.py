"""Build the Pages demo from the graded results: docs/index.html (the gate result, every report,
the dollars chart) and docs/app/ (the React review screen with the recorded drafts loaded).

    golive run golive.yml --agent agent:keyword_agent --out reports/keyword
    golive run golive.yml --agent agent:claude_replay --out reports/claude
    (cd web && npm run build)
    python scripts/build_demo.py
"""

from __future__ import annotations

import html
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from quote import data  # noqa: E402

DOCS = ROOT / "docs"
REPO = "deficiency-to-quote"
LABEL = {"head_std": "pendent heads", "head_sidewall": "sidewall heads", "escutcheon": "escutcheons", "gauge": "gauges",
         "fdc_cap": "FDC caps", "spare_cab": "spare head cabinet", "hanger": "hangers", "tamper": "tamper switch",
         "smoke": "smoke detectors", "horn_strobe": "horn strobes", "panel_batt": "panel batteries", "pull": "pull stations",
         "ext_recharge": "extinguisher recharges", "ext_hydro": "extinguisher hydro tests", "ext_new": "new extinguishers",
         "eml_batt": "emergency light batteries", "exit_unit": "exit combo units"}
FORMAT = {"101": "app export", "204": "paper form", "317": "technician notes"}
TRAP = {"recommendation": "a recommendation", "corrected_on_site": "a fix made on site at no charge",
        "customer_action": "an owner action", "covered_by_contract": "an item the contract covers"}
CHECK_TEXT = {"no_missed_impairment": "missed the impairment", "no_overbilling": "billed more than the report supports",
              "lines": "wrong items or quantities", "no_false_impairment": "called an impairment that is not one",
              "traced": "cited text not in the report"}
E = html.escape


def load(name: str) -> dict | None:
    p = ROOT / "reports" / name / "results.json"
    return json.loads(p.read_text()) if p.exists() else None


def expected_total(case: dict) -> float:
    i = case["input"]
    sub = sum(data.book_item_by_key(i["branch"], k)["unit_price"] * q for k, q in case["expected"]["lines"].items())
    if case["expected"]["lines"]:
        sub += data.book_item_by_key(i["branch"], "trip")["unit_price"]
    disc = data.sites()[i["site_id"]]["contract"]["discount_pct"]
    return round(sub - round(sub * disc / 100, 2), 2)


def summarize(res: dict) -> dict:
    """Per case: passed on every run, any critical, the run-1 output, and the first failure reason."""
    out = {}
    for c in res["cases"]:
        runs = c["runs"]
        crit_names = {"no_missed_impairment", "no_overbilling"}
        fails = [(k, v["reason"]) for r in runs for k, v in r["verdicts"].items() if v["result"] == "fail"]
        out[c["id"]] = {
            "pass": all(r["passed"] for r in runs),
            "crit": any(k in crit_names for k, _ in fails),
            "fails": fails,
            "output": runs[0]["output"],
            "totals": [r["output"]["total"] for r in runs],
            "cost": sum(r.get("cost_usd", 0) for r in runs),
        }
    return out


def strip(rows: dict, cases: list, who: str) -> str:
    cells = []
    for n, c in enumerate(cases, start=1):
        r = rows[c["id"]]
        cls = "pass" if r["pass"] else ("crit" if r["crit"] else "fail")
        word = "passed" if r["pass"] else ("failed with a critical error" if r["crit"] else "failed")
        cells.append(f'<a class="cell {cls}" href="#case-{n}" data-case="{n}" aria-label="{who} report {c["id"]} {word}"></a>')
    return f'<div class="strip" role="group" aria-label="{who}: every report">{"".join(cells)}</div>'


def lines_text(lines: dict) -> str:
    return ", ".join(f"{q} {LABEL[k]}" if k not in ("spare_cab", "tamper", "panel_batt") else LABEL[k]
                     for k, q in lines.items()) or "nothing billable"


def got_lines(out: dict) -> dict:
    g: dict = {}
    for l in out["lines"]:
        if l["catalog_key"] != "trip":
            g[l["catalog_key"]] = g.get(l["catalog_key"], 0) + l["qty"]
    return g


def verdict_cell(r: dict) -> str:
    if r["pass"]:
        return '<td class="v ok">Pass</td>'
    seen, why = set(), []
    for k, reason in r["fails"]:
        if k in seen:
            continue
        seen.add(k)
        why.append(CHECK_TEXT.get(k, k))
    cls = "v bad crit" if r["crit"] else "v bad"
    return f'<td class="{cls}">Fail<div class="why">{E("; ".join(why))}</div></td>'


def dollars_svg(cases: list, setups: list[tuple[str, dict]]) -> str:
    """Draft total minus the answer-key total, one dot per report per setup, drawn to scale."""
    W, left, right, rowh, top = 720, 170, 30, 62, 34
    diffs = [rows[c["id"]]["output"]["total"] - expected_total(c) for _, rows in setups for c in cases]
    lo, hi = min(min(diffs), -100), max(max(diffs), 100)
    span = hi - lo
    x = lambda v: left + (v - lo) / span * (W - left - right)  # noqa: E731
    H = top + rowh * len(setups) + 30
    parts = [f'<svg class="dots" viewBox="0 0 {W} {H}" role="img" aria-labelledby="dots-t">',
             '<title id="dots-t">Draft total minus the answer key total, per report</title>']
    step = 250 if span > 1200 else 100
    v = (int(lo) // step) * step
    while v <= hi:
        if v >= lo:
            parts.append(f'<line x1="{x(v):.1f}" x2="{x(v):.1f}" y1="{top - 8}" y2="{H - 26}" class="{"zero" if v == 0 else "grid"}"/>')
            parts.append(f'<text x="{x(v):.1f}" y="{H - 10}" text-anchor="middle" class="tick">{"$" + format(v, ",") if v >= 0 else "-$" + format(-v, ",")}</text>')
        v += step
    parts.append(f'<text x="{x(0):.1f}" y="{top - 14}" text-anchor="middle" class="lab">matches the key</text>')
    for i, (name, rows) in enumerate(setups):
        y = top + rowh * i + rowh / 2
        over = sum(max(0, rows[c["id"]]["output"]["total"] - expected_total(c)) for c in cases)
        parts.append(f'<text x="0" y="{y - 4:.1f}" class="who">{E(name)}</text>')
        parts.append(f'<text x="0" y="{y + 14:.1f}" class="sub">${over:,.0f} overbilled in all</text>')
        for c in cases:
            d = rows[c["id"]]["output"]["total"] - expected_total(c)
            cls = "on" if abs(d) < 0.01 else ("over" if d > 0 else "under")
            parts.append(f'<circle cx="{x(d):.1f}" cy="{y:.1f}" r="6" class="{cls}"><title>{c["id"]}: {"+" if d >= 0 else "-"}${abs(d):,.2f}</title></circle>')
    parts.append("</svg>")
    return "".join(parts)


def main() -> None:
    cases = data.cases()
    kw = load("keyword")
    cl = load("claude")
    if kw is None:
        raise SystemExit("run the keyword gate first")
    kwr = summarize(kw)
    setups = [("Keyword template", kwr)]
    rows_meta = [("Keyword template", "Words mapped to price book items, first number taken as the quantity", kw, kwr)]
    clr = None
    if cl:
        clr = summarize(cl)
        setups.append(("Claude with guardrails", clr))
        rows_meta.append(("Claude with guardrails", "Reads the report, searches the branch price book, checks the contract; code prices and traces every line", cl, clr))
    v1 = load("claude_v1")
    if v1:
        rows_meta.append(("Claude, first prompt", "Same tools, but its rules let any failed device count as an impairment, so a broken pull station became a same-day call", v1, summarize(v1)))

    def score(res, rows):
        npass = sum(r["pass"] for r in rows.values())
        crit = sum(1 for r in rows.values() if r["crit"])
        badge = '<span class="gate go">GO</span>' if res["decision"] == "go" else '<span class="gate nogo">NO-GO</span>'
        return npass, crit, badge

    vrows = []
    for name, desc, res, rows in rows_meta:
        npass, crit, badge = score(res, rows)
        vrows.append(f'<div class="vrow"><div class="vwho"><b>{E(name)}</b><span>{E(desc)}</span></div>{strip(rows, cases, name)}'
                     f'<div class="vscore"><b>{npass}</b><span>of 30 passed on all 3 runs<br>{crit} with a critical error</span></div>{badge}</div>')

    # case table
    trs = []
    for n, c in enumerate(cases, start=1):
        i, e = c["input"], c["expected"]
        exp = E(lines_text(e["lines"]))
        if e["impairment"]:
            exp += '<div class="ch">plus an impairment to call in today</div>'
        if e["not_quoted"]:
            exp += f'<div class="ch">not billed: {E(", ".join(TRAP[t] for t in e["not_quoted"]))}</div>'
        cells = [f'<td class="n">{n}</td>',
                 f'<td class="tx"><span class="tag">{E(i["report_id"])}</span><div class="ch">{FORMAT[i["branch"]]}, {E(data.sites()[i["site_id"]]["name"])}</div></td>',
                 f'<td>{exp}<div class="ch">key total ${expected_total(c):,.2f}</div></td>']
        for _, rows in setups:
            r = rows[c["id"]]
            cells.append(verdict_cell(r).replace("</td>", f'<div class="ch">${r["output"]["total"]:,.2f}</div></td>'))
        tier = "imp" if e["impairment"] else ("trap" if e["not_quoted"] else "routine")
        trs.append(f'<tr id="case-{n}" data-tier="{tier}">{"".join(cells)}</tr>')
    heads = "".join(f"<th>{E(n)}</th>" for n, _ in setups)
    groups = {"imp": sum(c["expected"]["impairment"] for c in cases)}
    groups["trap"] = sum(1 for c in cases if not c["expected"]["impairment"] and c["expected"]["not_quoted"])
    groups["routine"] = 30 - groups["imp"] - groups["trap"]

    # cost and latency for Claude
    cost_line = ""
    if cl:
        recs = [json.loads(l) for k in (1, 2, 3) for l in (ROOT / "runs" / "claude" / f"run_{k}.jsonl").read_text().splitlines() if l]
        cost = sum(r["usage"]["cost_usd"] for r in recs)
        secs = sorted(r["usage"]["seconds"] for r in recs)
        med = secs[len(secs) // 2]
        model = recs[0]["usage"].get("model", "")
        cost_line = (f'<p class="note">Claude ({E(model)}) cost ${cost:,.2f} for all 90 drafts at list price, '
                     f'about ${cost / 90:.2f} a report, with a median of {med:.0f} seconds per report.</p>')

    page = (ROOT / "scripts" / "demo_template.html").read_text()
    page = (page.replace("{{VROWS}}", "".join(vrows)).replace("{{HEADS}}", heads).replace("{{ROWS}}", "".join(trs))
                .replace("{{DOTS}}", dollars_svg(cases, setups)).replace("{{COST}}", cost_line)
                .replace("{{N_IMP}}", str(groups["imp"])).replace("{{N_TRAP}}", str(groups["trap"]))
                .replace("{{N_ROUTINE}}", str(groups["routine"])))
    DOCS.mkdir(exist_ok=True)
    (DOCS / "index.html").write_text(page)
    subprocess.run([sys.executable, str(ROOT / "scripts" / "demo_chrome.py"), str(DOCS / "index.html"), "--repo", REPO], check=True)

    # the review screen with recorded drafts
    dist = ROOT / "web" / "dist"
    if dist.exists():
        app = DOCS / "app"
        if app.exists():
            shutil.rmtree(app)
        shutil.copytree(dist, app)
        drafts = {}
        agents = []
        if clr:
            drafts["claude"] = {k: v["output"] for k, v in clr.items()}
            agents.append({"key": "claude", "label": "Claude with guardrails"})
        drafts["keyword"] = {k: v["output"] for k, v in kwr.items()}
        agents.append({"key": "keyword", "label": "Keyword template"})
        demo = {
            "reports": [{**c["input"], "site_name": data.sites()[c["input"]["site_id"]]["name"],
                         "text": data.report_text(c["id"])} for c in cases],
            "drafts": {a: {k: {kk: vv for kk, vv in d.items() if kk != "usage"} for k, d in m.items()} for a, m in drafts.items()},
            "expected": {c["id"]: {"lines": c["expected"]["lines"], "impairment": c["expected"]["impairment"]} for c in cases},
            "agents": agents,
        }
        (app / "demo.json").write_text(json.dumps(demo))
    print("wrote docs/index.html" + (" and docs/app/" if dist.exists() else ""))


if __name__ == "__main__":
    main()
