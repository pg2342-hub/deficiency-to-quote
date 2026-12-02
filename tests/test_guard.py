from quote import data
from quote.baseline import propose
from quote.guard import finalize, line_counts


def test_dataset_shape():
    cases = data.cases()
    assert len(cases) == 30
    assert sum(c["expected"]["impairment"] for c in cases) == 8
    assert {c["input"]["branch"] for c in cases} == {"101", "204", "317"}
    for c in cases:
        assert data.report_text(c["input"]["report_id"])


def test_prices_come_from_book_not_agent():
    item = data.book_item_by_key("204", "tamper")
    # the agent tries to set its own price; code ignores it
    d = finalize({"lines": [{"sku": item["sku"], "qty": 2, "unit_price": 1.0,
                             "quote": "Control valve tamper switch failed"}],
                  "impairments": [], "not_quoted": []}, "204-0014", "204", "S-02")
    line = d["lines"][0]
    assert line["unit_price"] == item["unit_price"]
    assert line["amount"] == round(2 * item["unit_price"], 2)
    assert d["lines"][-1]["catalog_key"] == "trip"


def test_untraced_line_is_dropped():
    sku = data.book_item_by_key("101", "smoke")["sku"]
    d = finalize({"lines": [{"sku": sku, "qty": 3, "quote": "smoke detectors all failed"}], "impairments": [],
                  "not_quoted": []}, "R-101-0001", "101", "S-01")
    assert d["lines"] == [] and not d["guard"]["ok"]


def test_unknown_sku_is_dropped():
    d = finalize({"lines": [{"sku": "NOPE", "qty": 1, "quote": "Batteries failed load test"}], "impairments": [],
                  "not_quoted": []}, "R-101-0001", "101", "S-01")
    assert d["lines"] == [] and not d["guard"]["ok"]


def test_contract_covered_recharge_not_billed():
    case = next(c for c in data.cases() if c["id"] == "204-0002")
    sku = data.book_item_by_key("204", "ext_recharge")["sku"]
    d = finalize({"lines": [{"sku": sku, "qty": 1, "quote": "Portable extinguishers found undercharged: 1 unit."}],
                  "impairments": [], "not_quoted": []}, "204-0002", "204", case["input"]["site_id"])
    assert line_counts(d) == {}
    assert d["not_quoted"][0]["reason"] == "covered_by_contract"


def test_impairment_makes_draft_urgent():
    d = finalize({"lines": [], "impairments": [{"system": "sprinkler", "quote": "sectional control valve found shut"}],
                  "not_quoted": []}, "204-0002", "204", "S-02")
    assert d["status"] == "urgent_impairment"


def test_keyword_baseline_overbills_on_site_fix():
    # 317-0012: three smoke heads failed, one swapped on site at no charge; the keyword template bills all of them
    case = next(c for c in data.cases() if c["id"] == "317-0012")
    i = case["input"]
    d = finalize(propose(i["report_id"], i["branch"], i["site_id"]), i["report_id"], i["branch"], i["site_id"])
    assert line_counts(d)["smoke"] > case["expected"]["lines"]["smoke"]
