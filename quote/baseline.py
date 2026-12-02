"""A keyword template: the kind of rule set an office writes first. No model.

It maps words to price book items, takes the first number in the sentence as the quantity, and
calls anything marked IMPAIRMENT or "out of service" an impairment.
"""

from __future__ import annotations

import re

from . import data

KEYWORDS = {
    "head_std": r"pendent|painted",
    "head_sidewall": r"sidewall",
    "escutcheon": r"escutcheon|trim ring",
    "gauge": r"gauge(?!.*red)",
    "fdc_cap": r"\bfdc\b|fire department connection",
    "spare_cab": r"spare",
    "hanger": r"hanger",
    "tamper": r"tamper",
    "smoke": r"smoke (detector|head)",
    "horn_strobe": r"horn",
    "panel_batt": r"batter(y|ies)(?!.*(emergency|90))",
    "pull": r"pull station",
    "ext_recharge": r"undercharged|under pressure|in the red",
    "ext_hydro": r"hydro",
    "ext_new": r"dented",
    "eml_batt": r"90.?min",
    "exit_unit": r"exit",
}
NUM = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6}
_NUM = re.compile(r"\b(\d+|one|two|three|four|five|six)\b", re.I)


def _segments(text: str) -> list[str]:
    out = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if " | " in line:
            out.append(line)
        else:
            out += [s.strip() for s in re.split(r"(?<=[.!?])\s+", line) if s.strip()]
    return out


_LEAD = re.compile(r"^(-\s+|\d+\.[0-9N]+\s+)")


def _qty(seg: str) -> int:
    seg = _LEAD.sub("", seg)
    for m in _NUM.finditer(seg):
        tok = m.group(1).lower()
        if tok.isdigit():
            n = int(tok)
            if 0 < n < 20:
                return n
        else:
            return NUM[tok]
    return 1


def propose(report_id: str, branch: str, site_id: str) -> dict:
    text = data.report_text(report_id)
    book = {it["catalog_key"]: it["sku"] for it in data.price_books()[branch]["items"]}
    lines, imps = [], []
    for seg in _segments(text):
        low = seg.lower()
        if low.startswith(("section", "1.1", "summary")):
            continue
        if re.search(r"impair|out of service|not in service", low):
            imps.append({"system": "unknown", "quote": seg})
            continue
        for key, pat in KEYWORDS.items():
            if re.search(pat, low):
                lines.append({"sku": book[key], "qty": _qty(seg), "quote": seg})
                break
    return {"lines": lines, "impairments": imps, "not_quoted": []}
