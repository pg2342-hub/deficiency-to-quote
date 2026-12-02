"""The office's API: list reports, draft a quote, work the review queue, approve into a work order.

    DATABASE_URL=postgresql://... uvicorn api.main:app --reload
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from quote import data, db, drafting, tools


@asynccontextmanager
async def lifespan(_app):
    with db.connect() as conn:
        db.init(conn)
    yield


app = FastAPI(title="deficiency-to-quote", lifespan=lifespan)


class Decision(BaseModel):
    approver: str


@app.get("/api/reports")
def reports() -> list[dict]:
    return [{**c["input"], "title": c["title"]} for c in data.cases()]


@app.get("/api/reports/{report_id}")
def report(report_id: str) -> dict:
    try:
        return {"report_id": report_id, "text": tools.get_report(report_id)}
    except FileNotFoundError:
        raise HTTPException(404, "no such report")


@app.post("/api/reports/{report_id}/draft")
def draft(report_id: str, agent: str = "auto") -> dict:
    try:
        d = drafting.draft(report_id, agent)
    except KeyError:
        raise HTTPException(404, "no such report")
    with db.connect() as conn:
        d["quote_id"] = db.save_draft(conn, d, d["drafted_by"])
    return d


@app.get("/api/queue")
def queue() -> list[dict]:
    with db.connect() as conn:
        return [{**r, "total": float(r["total"])} for r in db.queue(conn)]


@app.post("/api/quotes/{quote_id}/approve")
def approve(quote_id: int, d: Decision) -> dict:
    with db.connect() as conn:
        try:
            return {"quote_id": quote_id, "work_order_id": db.approve(conn, quote_id, d.approver)}
        except KeyError:
            raise HTTPException(404, "no such quote")
        except ValueError as e:
            raise HTTPException(409, str(e))


@app.post("/api/quotes/{quote_id}/reject")
def reject(quote_id: int, d: Decision) -> dict:
    with db.connect() as conn:
        db.reject(conn, quote_id, d.approver)
    return {"quote_id": quote_id, "status": "rejected"}


_WEB = Path(__file__).resolve().parents[1] / "web" / "dist"
if _WEB.exists():
    app.mount("/", StaticFiles(directory=_WEB, html=True), name="web")
