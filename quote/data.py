"""Load the invented branch price books, site contracts and inspection reports."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


@lru_cache
def price_books() -> dict:
    return json.loads((DATA / "price_books.json").read_text())


@lru_cache
def sites() -> dict:
    return json.loads((DATA / "sites.json").read_text())


def report_text(report_id: str) -> str:
    return (DATA / "reports" / f"{report_id}.txt").read_text()


@lru_cache
def cases() -> list[dict]:
    return [json.loads(l) for l in (DATA / "eval_cases.jsonl").read_text().splitlines() if l.strip()]


def book_item(branch: str, sku: str) -> dict | None:
    for it in price_books()[branch]["items"]:
        if it["sku"] == sku:
            return it
    return None


def book_item_by_key(branch: str, key: str) -> dict:
    return next(it for it in price_books()[branch]["items"] if it["catalog_key"] == key)
