# deficiency-to-quote

[![ci](https://github.com/pg2342-hub/deficiency-to-quote/actions/workflows/ci.yml/badge.svg)](https://github.com/pg2342-hub/deficiency-to-quote/actions/workflows/ci.yml)

Demo page: [pranavgudise.dev/deficiency-to-quote](https://pranavgudise.dev/deficiency-to-quote/) (the gate result, every report, and the review screen with the recorded drafts loaded)

Turns fire and life safety inspection reports into priced repair quotes an office can approve, for a company that keeps buying local branches and gets reports in three different shapes. Any system found out of service is flagged so the customer gets a call the same day.

## How it works

1. **Read.** Claude gets one report and two tools: search this branch's price book, and read the site contract (`quote/claude_agent.py`, `quote/tools.py`).
2. **Propose.** It submits quote lines (SKU, quantity, the exact report words behind each line), impairments, and the items not to bill with a reason: a recommendation, a fix made on site at no charge, an owner action, or an item the contract covers.
3. **Guard.** Code decides what stands (`quote/guard.py`): it drops any line it cannot trace to the report word for word or find in this branch's price book, merges an item a summary repeats, prices every line from the book, applies the site contract and discount, adds the trip charge, and sets the status (urgent impairment, ready for review, or needs the customer's PO). The model never sets a price.
4. **Approve.** A person works the queue in the React review screen (`web/`). The FastAPI service (`api/main.py`) saves each guarded draft to Postgres (`db/schema.sql`) and opens a work order on approval. The same tools, drafting and the queue are exposed as an MCP server (`mcp_server.py`).

## Results

The go-live gate (`gate.yml`) needs 27 of 30 reports passing every check on every run, every impairment report passing, and zero critical errors. Critical means billing more of an item than the report supports, or missing an impairment.

RESULTS_TABLE

## Run it

```
pip install -r requirements.txt
pytest -q                                                    # guardrails, MCP server; API tests need DATABASE_URL
golive run golive.yml --agent agent:keyword_agent            # the keyword template, expected NO-GO
golive run golive.yml --agent agent:claude_replay            # grade the recorded Claude runs, no key needed
DATABASE_URL=postgresql://... uvicorn api.main:app           # API + review screen (cd web && npm ci && npm run build first)
python mcp_server.py                                         # MCP server over stdio
```

Live runs need `ANTHROPIC_API_KEY` and run in the `claude runs` workflow: three runs of all 30 reports, graded and committed to `runs/claude/`.

## Data

Everything is invented (`scripts/make_data.py`): the company, its three acquired branches (an inspection app export, a paper form with a summary that repeats items, and free-text technician notes), their price books and prices, twelve sites and their contracts, and all 30 reports with their answer key. The report items follow the usual scope of sprinkler, fire alarm, extinguisher and emergency lighting inspections; no text comes from any standard or any real company's forms.
