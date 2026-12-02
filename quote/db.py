"""Postgres persistence: seed the reference data, save guarded drafts, approve into work orders."""

from __future__ import annotations

import json
import os
from pathlib import Path

import psycopg
from psycopg.rows import dict_row

from . import data
from .make_formats import FORMATS

SCHEMA = Path(__file__).resolve().parents[1] / "db" / "schema.sql"


def connect(url: str | None = None) -> psycopg.Connection:
    return psycopg.connect(url or os.environ["DATABASE_URL"], row_factory=dict_row, autocommit=False)


def init(conn: psycopg.Connection) -> None:
    conn.execute(SCHEMA.read_text())
    for code, book in data.price_books().items():
        conn.execute("INSERT INTO branches VALUES (%s, %s, %s) ON CONFLICT (code) DO NOTHING",
                     (code, book["name"], FORMATS[code]))
        for it in book["items"]:
            conn.execute("""INSERT INTO price_book_items VALUES (%s,%s,%s,%s,%s,%s)
                            ON CONFLICT (branch, sku) DO UPDATE SET unit_price = EXCLUDED.unit_price""",
                         (code, it["sku"], it["catalog_key"], it["description"], it["unit"], it["unit_price"]))
    for s in data.sites().values():
        c = s["contract"]
        conn.execute("""INSERT INTO sites VALUES (%s,%s,%s,%s,%s,%s) ON CONFLICT (site_id) DO NOTHING""",
                     (s["site_id"], s["name"], s["branch"], c["covers_extinguisher_recharge"],
                      c["discount_pct"], c["approval_over_usd"]))
    for case in data.cases():
        i = case["input"]
        conn.execute("""INSERT INTO inspection_reports (report_id, site_id, branch, body) VALUES (%s,%s,%s,%s)
                        ON CONFLICT (report_id) DO NOTHING""",
                     (i["report_id"], i["site_id"], i["branch"], data.report_text(i["report_id"])))
    conn.commit()


def save_draft(conn: psycopg.Connection, draft: dict, drafted_by: str) -> int:
    row = conn.execute("""INSERT INTO quotes (report_id, status, drafted_by, subtotal, discount, total, draft)
                          VALUES (%s,%s,%s,%s,%s,%s,%s) RETURNING quote_id""",
                       (draft["report_id"], draft["status"], drafted_by, draft["subtotal"], draft["discount"],
                        draft["total"], json.dumps(draft))).fetchone()
    qid = row["quote_id"]
    for n, l in enumerate(draft["lines"], start=1):
        conn.execute("INSERT INTO quote_lines VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
                     (qid, n, draft["branch"], l["sku"], l["qty"], l["unit_price"], l["amount"], l["quote"]))
    for imp in draft["impairments"]:
        conn.execute("INSERT INTO impairments (quote_id, system, evidence) VALUES (%s,%s,%s)",
                     (qid, imp["system"], imp["quote"]))
    conn.commit()
    return qid


def queue(conn: psycopg.Connection) -> list[dict]:
    """Open drafts, impairments first, then largest totals."""
    return conn.execute("""SELECT q.quote_id, q.report_id, r.site_id, s.name AS site, q.status, q.total
                           FROM quotes q JOIN inspection_reports r USING (report_id) JOIN sites s USING (site_id)
                           WHERE q.status NOT IN ('approved','rejected')
                           ORDER BY (q.status = 'urgent_impairment') DESC, q.total DESC""").fetchall()


def approve(conn: psycopg.Connection, quote_id: int, approver: str) -> int:
    q = conn.execute("SELECT q.status, r.site_id FROM quotes q JOIN inspection_reports r USING (report_id) "
                     "WHERE quote_id = %s FOR UPDATE", (quote_id,)).fetchone()
    if q is None:
        raise KeyError(quote_id)
    if q["status"] in ("approved", "rejected"):
        raise ValueError(f"quote {quote_id} is already {q['status']}")
    if q["status"] == "no_billable_items":
        raise ValueError("nothing to approve")
    conn.execute("UPDATE quotes SET status='approved', decided_by=%s, decided_at=now() WHERE quote_id=%s",
                 (approver, quote_id))
    wo = conn.execute("INSERT INTO work_orders (quote_id, site_id) VALUES (%s,%s) RETURNING work_order_id",
                      (quote_id, q["site_id"])).fetchone()["work_order_id"]
    conn.commit()
    return wo


def reject(conn: psycopg.Connection, quote_id: int, approver: str) -> None:
    conn.execute("UPDATE quotes SET status='rejected', decided_by=%s, decided_at=now() "
                 "WHERE quote_id=%s AND status NOT IN ('approved','rejected')", (approver, quote_id))
    conn.commit()
