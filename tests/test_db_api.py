"""Postgres-backed tests. Skipped when DATABASE_URL is not set (CI sets it)."""

import os

import pytest

pytestmark = pytest.mark.skipif(not os.environ.get("DATABASE_URL"), reason="needs DATABASE_URL")


@pytest.fixture()
def client():
    from fastapi.testclient import TestClient

    from api.main import app

    with TestClient(app) as c:
        yield c


def test_draft_queue_approve_flow(client):
    reports = client.get("/api/reports").json()
    assert len(reports) == 30
    d = client.post("/api/reports/R-101-0004/draft", params={"agent": "keyword"}).json()
    assert d["status"] in ("ready_for_review", "needs_customer_approval")
    q = client.get("/api/queue").json()
    assert any(r["quote_id"] == d["quote_id"] for r in q)
    r = client.post(f"/api/quotes/{d['quote_id']}/approve", json={"approver": "office"}).json()
    assert r["work_order_id"] > 0
    again = client.post(f"/api/quotes/{d['quote_id']}/approve", json={"approver": "office"})
    assert again.status_code == 409


def test_impairments_sort_first(client):
    client.post("/api/reports/R-101-0010/draft", params={"agent": "keyword"})
    q = client.get("/api/queue").json()
    assert q[0]["status"] == "urgent_impairment"
