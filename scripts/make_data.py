"""Generate the invented dataset: three branch price books, site contracts, and 30 inspection
reports in three branch formats, with an answer key.

Everything here is invented. The report fields follow the kinds of items a fire and life safety
inspection covers (sprinkler, fire alarm, portable extinguishers, emergency lighting); no text is
copied from any standard or any real company's forms.

    python scripts/make_data.py        # writes data/*.json and data/eval_cases.jsonl
"""

from __future__ import annotations

import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

# ---------------------------------------------------------------- catalog and branch price books
# One shared catalog key per service; each acquired branch names and prices it its own way.
CATALOG = {
    "head_std":      ("Replace standard pendent sprinkler head", 68.0),
    "head_sidewall": ("Replace sidewall sprinkler head", 82.0),
    "escutcheon":    ("Replace missing or loose escutcheon", 14.0),
    "gauge":         ("Replace system pressure gauge", 96.0),
    "fdc_cap":       ("Replace fire department connection cap", 58.0),
    "spare_cab":     ("Restock spare head cabinet with heads and wrench", 145.0),
    "hanger":        ("Repair or replace pipe hanger", 74.0),
    "tamper":        ("Replace valve tamper switch", 265.0),
    "smoke":         ("Replace smoke detector head", 118.0),
    "horn_strobe":   ("Replace horn strobe", 156.0),
    "panel_batt":    ("Replace fire alarm panel batteries (pair)", 128.0),
    "pull":          ("Replace manual pull station", 142.0),
    "ext_recharge":  ("Recharge portable extinguisher", 34.0),
    "ext_hydro":     ("Hydrostatic test portable extinguisher", 46.0),
    "ext_new":       ("Replace damaged extinguisher with new 10 lb ABC", 92.0),
    "eml_batt":      ("Replace emergency light battery", 38.0),
    "exit_unit":     ("Replace exit sign and emergency light combo unit", 176.0),
    "trip":          ("Repair trip charge", 95.0),
}

BRANCHES = {
    "101": {
        "name": "Branch 101 (acquired 2024)",
        "format": "app_export",
        "price_factor": 1.00,
        "prefix": "101-",
        "names": {
            "head_std": "Sprinkler head, std pendent, replace", "head_sidewall": "Sprinkler head, sidewall, replace",
            "escutcheon": "Escutcheon ring, replace", "gauge": "Gauge, 0-300 psi, replace",
            "fdc_cap": "FDC cap / plug, replace", "spare_cab": "Spare head box, restock",
            "hanger": "Hanger / bracing, repair", "tamper": "Supervisory tamper switch, replace",
            "smoke": "Smoke detector, replace", "horn_strobe": "Horn/strobe notification device, replace",
            "panel_batt": "FACP standby batteries, replace pair", "pull": "Pull station, replace",
            "ext_recharge": "Extinguisher recharge", "ext_hydro": "Extinguisher hydrotest",
            "ext_new": "Extinguisher, new 10# ABC, supply and mount", "eml_batt": "Emergency light battery, replace",
            "exit_unit": "Exit/emergency combo, replace", "trip": "Trip charge, repair visit",
        },
    },
    "204": {
        "name": "Branch 204 (acquired 2025)",
        "format": "form",
        "price_factor": 1.08,
        "prefix": "SV",
        "names": {
            "head_std": "SH-PEND replace pendent head", "head_sidewall": "SH-SW replace sidewall head",
            "escutcheon": "ESC escutcheon plate", "gauge": "GA water gauge replacement",
            "fdc_cap": "FDC plug/cap", "spare_cab": "SPARE cabinet heads + wrench",
            "hanger": "HGR hanger repair", "tamper": "TS tamper switch replacement",
            "smoke": "SD photoelectric smoke detector replacement", "horn_strobe": "HS horn strobe replacement",
            "panel_batt": "BATT 12V standby batteries (2)", "pull": "PS pull station replacement",
            "ext_recharge": "EXT recharge, ABC", "ext_hydro": "EXT hydrostatic test",
            "ext_new": "EXT new unit 10lb ABC", "eml_batt": "EL battery replacement",
            "exit_unit": "EXIT combo unit replacement", "trip": "Service call / trip",
        },
    },
    "317": {
        "name": "Branch 317 (acquired 2025)",
        "format": "tech_notes",
        "price_factor": 0.94,
        "prefix": "P",
        "names": {
            "head_std": "Head replacement - standard response pendant", "head_sidewall": "Head replacement - sidewall",
            "escutcheon": "Trim ring / escutcheon", "gauge": "Pressure gauge swap",
            "fdc_cap": "Siamese cap replacement", "spare_cab": "Spare sprinkler box refill",
            "hanger": "Pipe hanger fix", "tamper": "Tamper switch swap",
            "smoke": "Smoke head swap", "horn_strobe": "Horn strobe swap",
            "panel_batt": "Panel battery set", "pull": "Manual station swap",
            "ext_recharge": "Recharge - dry chem", "ext_hydro": "Hydro test - dry chem",
            "ext_new": "New extinguisher 10 lb ABC installed", "eml_batt": "Battery - emergency light",
            "exit_unit": "Exit/EM light combo swap", "trip": "Return trip",
        },
    },
}


def price_books() -> dict:
    books = {}
    for code, b in BRANCHES.items():
        items = []
        for i, (key, (_, base)) in enumerate(CATALOG.items(), start=1):
            sku = f"{b['prefix']}{i * 7 + int(code) % 50:03d}"
            items.append({"sku": sku, "catalog_key": key, "description": b["names"][key],
                          "unit": "pair" if key == "panel_batt" else ("visit" if key == "trip" else "each"),
                          "unit_price": round(base * b["price_factor"], 2)})
        books[code] = {"branch": code, "name": b["name"], "items": items}
    return books


# ---------------------------------------------------------------- sites and contracts
SITE_NAMES = [
    "Northgate Medical Office", "Harbor Point Apartments", "Westfield Distribution Center", "Lakeside Elementary",
    "Cedar Ridge Senior Living", "Midtown Parking Structure", "Riverside Self Storage", "Elm Street Office Park",
    "Summit Hotel and Suites", "Oak Valley Church", "Pinecrest Shopping Center", "Bayview Light Industrial",
]


def sites() -> dict:
    out = {}
    for i, name in enumerate(SITE_NAMES, start=1):
        sid = f"S-{i:02d}"
        out[sid] = {
            "site_id": sid, "name": name, "branch": ["101", "204", "317"][(i - 1) % 3],
            "contract": {
                "covers_extinguisher_recharge": i in (2, 5, 9, 11),
                "discount_pct": [0, 5, 10, 0][i % 4],
                "approval_over_usd": [1500, 2500, 1000][i % 3],
            },
        }
    return out


# ---------------------------------------------------------------- report atoms
def pl(n: int, one: str, many: str | None = None) -> str:
    return one if n == 1 else (many if many is not None else one + "s")


W = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six"}
LOCS = ["break room", "2nd floor corridor", "loading dock", "stairwell B", "kitchen", "mechanical room",
        "lobby", "east wing hallway", "storage mezzanine", "3rd floor north", "fitness room", "parking level P2"]

# Each billable atom: catalog key, system, and how each branch format writes it.
# fmt -> callable(n, loc) -> text.  app_export returns (item, notes).
BILLABLE = {
    "head_std": ("sprinkler", {
        "app_export": lambda n, l: ("Sprinkler heads", f"{n} pendent {pl(n, 'head')} painted over in {l}, replace"),
        "form": lambda n, l: f"{W[n].capitalize()} ({n}) pendent {pl(n, 'sprinkler')} in the {l} {pl(n, 'is', 'are')} painted and must be replaced.",
        "tech_notes": lambda n, l: f"In the {l} I counted {W[n]} pendent {pl(n, 'head')} with paint on the bulb, {pl(n, 'that', 'those')} need{pl(n, 's', '')} to come out.",
    }),
    "head_sidewall": ("sprinkler", {
        "app_export": lambda n, l: ("Sidewall heads", f"{n} sidewall {pl(n, 'head')} corroded, {l}"),
        "form": lambda n, l: f"Sidewall sprinklers in {l} show corrosion; replace {n}.",
        "tech_notes": lambda n, l: (f"The sidewall heads over the {l} are crusty with corrosion, {W[n]} of them." if n > 1 else f"One sidewall head over the {l} is crusty with corrosion."),
    }),
    "escutcheon": ("sprinkler", {
        "app_export": lambda n, l: ("Escutcheons", f"{n} {pl(n, 'escutcheon')} missing at ceiling, {l}"),
        "form": lambda n, l: f"Escutcheon plates missing at {n} {pl(n, 'head')}, {l}.",
        "tech_notes": lambda n, l: f"{W[n].capitalize()} {pl(n, 'head')} in the {l} {pl(n, 'is', 'are')} missing {pl(n, 'its trim ring', 'their trim rings')}.",
    }),
    "gauge": ("sprinkler", {
        "app_export": lambda n, l: ("Gauges", f"{n} {pl(n, 'gauge')} past 5-year replacement date, riser"),
        "form": lambda n, l: f"Gauges at the riser are beyond their 5-year replacement date ({n} {pl(n, 'gauge')}).",
        "tech_notes": lambda n, l: f"Riser gauges are dated 2019, so {W[n]} of them {pl(n, 'is', 'are')} due for swap.",
    }),
    "fdc_cap": ("sprinkler", {
        "app_export": lambda n, l: ("FDC", f"{n} FDC {pl(n, 'cap')} missing"),
        "form": lambda n, l: f"Fire department connection is missing {n} {pl(n, 'cap')}.",
        "tech_notes": lambda n, l: f"FDC out front is missing {W[n]} {pl(n, 'cap')}, kids again probably.",
    }),
    "spare_cab": ("sprinkler", {
        "app_export": lambda n, l: ("Spare head cabinet", "Cabinet short heads, no wrench"),
        "form": lambda n, l: "Spare sprinkler cabinet does not contain the required heads and wrench.",
        "tech_notes": lambda n, l: "Spare head box in the riser room is down to two heads and the wrench is gone.",
    }),
    "hanger": ("sprinkler", {
        "app_export": lambda n, l: ("Hangers", f"{n} {pl(n, 'hanger')} loose / pipe sagging, {l}"),
        "form": lambda n, l: f"{W[n].capitalize()} pipe {pl(n, 'hanger')} detached in {l}.",
        "tech_notes": lambda n, l: f"Main in the {l} is sagging, {W[n]} {pl(n, 'hanger')} pulled out of the deck.",
    }),
    "tamper": ("sprinkler", {
        "app_export": lambda n, l: ("Tamper switch", "OS&Y tamper did not signal panel when valve operated"),
        "form": lambda n, l: "Control valve tamper switch failed to transmit a supervisory signal.",
        "tech_notes": lambda n, l: "Turned the OS&Y a few turns and the panel never saw it, tamper switch is bad.",
    }),
    "smoke": ("alarm", {
        "app_export": lambda n, l: ("Smoke detectors", f"{n} {pl(n, 'detector')} failed functional test, {l}"),
        "form": lambda n, l: f"Smoke detectors failed to initiate an alarm: {n} {pl(n, 'device')}, {l}.",
        "tech_notes": lambda n, l: f"{W[n].capitalize()} smoke {pl(n, 'head')} in the {l} would not go into alarm with test gas.",
    }),
    "horn_strobe": ("alarm", {
        "app_export": lambda n, l: ("Notification", f"{n} horn {pl(n, 'strobe')} not operating, {l}"),
        "form": lambda n, l: f"Horn strobes inoperative in {l} ({n}).",
        "tech_notes": lambda n, l: f"During the drill {W[n]} horn {pl(n, 'strobe')} in the {l} stayed dark and quiet.",
    }),
    "panel_batt": ("alarm", {
        "app_export": lambda n, l: ("FACP batteries", "Batteries failed load test, dated 2021"),
        "form": lambda n, l: "Fire alarm control panel standby batteries failed the load test.",
        "tech_notes": lambda n, l: "Panel batteries are from 2021 and dropped way under on the load test.",
    }),
    "pull": ("alarm", {
        "app_export": lambda n, l: ("Pull stations", f"{n} pull {pl(n, 'station')} damaged, {l}"),
        "form": lambda n, l: f"Manual pull stations broken in {l} ({n}).",
        "tech_notes": lambda n, l: f"Somebody broke {W[n]} pull {pl(n, 'station')} in the {l}.",
    }),
    "ext_recharge": ("extinguisher", {
        "app_export": lambda n, l: ("Extinguishers", f"{n} {pl(n, 'unit')} under pressure, recharge"),
        "form": lambda n, l: f"Portable extinguishers found undercharged: {n} {pl(n, 'unit')}.",
        "tech_notes": lambda n, l: f"{W[n].capitalize()} {pl(n, 'extinguisher was', 'extinguishers were')} in the red on the gauge.",
    }),
    "ext_hydro": ("extinguisher", {
        "app_export": lambda n, l: ("Extinguishers", f"{n} {pl(n, 'unit')} due 12-year hydro"),
        "form": lambda n, l: f"{W[n].capitalize()} {pl(n, 'extinguisher is', 'extinguishers are')} due for hydrostatic testing.",
        "tech_notes": lambda n, l: f"{W[n].capitalize()} of the extinguishers {pl(n, 'is', 'are')} due for hydro this year.",
    }),
    "ext_new": ("extinguisher", {
        "app_export": lambda n, l: ("Extinguishers", f"{n} {pl(n, 'unit')} damaged (dented cylinder), remove from service"),
        "form": lambda n, l: f"Extinguisher cylinders dented and removed from service: {n}.",
        "tech_notes": lambda n, l: f"Pulled {W[n]} {pl(n, 'extinguisher')} with dented {pl(n, 'cylinder')}, {pl(n, 'it needs a new unit', 'they need new units')}.",
    }),
    "eml_batt": ("emergency_lighting", {
        "app_export": lambda n, l: ("Emergency lights", f"{n} {pl(n, 'unit')} failed 90-min test, battery"),
        "form": lambda n, l: f"Emergency lighting units failed the 90 minute test ({n}); batteries required.",
        "tech_notes": lambda n, l: f"{W[n].capitalize()} emergency {pl(n, 'light')} died partway through the 90 minute test, {pl(n, 'battery', 'batteries')}.",
    }),
    "exit_unit": ("emergency_lighting", {
        "app_export": lambda n, l: ("Exit signs", f"{n} exit/emergency combo {pl(n, 'unit')} not illuminated, {l}"),
        "form": lambda n, l: f"Exit sign combination units not illuminated in {l} ({n}); replace.",
        "tech_notes": lambda n, l: f"{W[n].capitalize()} exit combo {pl(n, 'unit')} in the {l} {pl(n, 'is', 'are')} dead, replace.",
    }),
}

# Things that look billable but are not: (kind, fmt -> text)
TRAPS = {
    "recommendation": {
        "app_export": lambda l: ("Recommendation", "Consider upgrading panel to addressable system"),
        "form": lambda l: "RECOMMENDATION (not a deficiency): owner may wish to add smoke detection in the storage areas.",
        "tech_notes": lambda l: "Not a deficiency, but I'd suggest they think about an addressable panel at some point.",
    },
    "corrected_on_site": {
        "app_export": lambda l: ("Escutcheons", "1 loose escutcheon reset during inspection, no charge"),
        "form": lambda l: "One escutcheon was loose and was reseated by the inspector during the visit, no charge.",
        "tech_notes": lambda l: "Reset a loose trim ring in the lobby while I was up there, no charge.",
    },
    "customer_action": {
        "app_export": lambda l: ("Clearance", f"Storage within 18 in. of heads, {l}, owner to relocate"),
        "form": lambda l: f"Storage piled within 18 inches of sprinklers in {l}; owner must relocate storage.",
        "tech_notes": lambda l: f"They have boxes stacked up near the heads in the {l}, told the manager to move them.",
    },
}

IMPAIRMENTS = {
    "valve_closed": ("sprinkler", {
        "app_export": lambda: ("Control valve", "Floor control valve found CLOSED, system out of service, owner notified"),
        "form": lambda: "IMPAIRMENT: sectional control valve found shut; system not in service at time of inspection.",
        "tech_notes": lambda: "Big one: the 2nd floor control valve was shut. Facilities said a plumber closed it last week. That floor has no sprinkler protection right now.",
    }),
    "pump_no_start": ("sprinkler", {
        "app_export": lambda: ("Fire pump", "Pump failed to start on pressure drop, needs further evaluation"),
        "form": lambda: "IMPAIRMENT: fire pump did not start on low pressure; requires further evaluation by pump technician.",
        "tech_notes": lambda: "Fire pump would not kick on when I dropped the pressure. Need the pump guy to look at the controller.",
    }),
    "panel_no_power": ("alarm", {
        "app_export": lambda: ("FACP", "Panel on battery only, no AC power, breaker missing label"),
        "form": lambda: "IMPAIRMENT: fire alarm panel has no primary AC power and is running on standby batteries.",
        "tech_notes": lambda: "Alarm panel was running on batteries, no AC. Somebody turned off the breaker. They need to get an electrician in today.",
    }),
}

PASSING = {
    "app_export": [("Main drain test", "Riser room", "PASS", "Static 72 / residual 64"), ("Alarm valve", "Riser room", "PASS", ""),
                   ("Waterflow alarm", "Riser room", "PASS", "Signal 38 sec"), ("FACP", "Lobby", "PASS", "No troubles"),
                   ("Extinguishers", "All floors", "PASS", "Tags updated")],
    "form": ["Main drain test performed: static 70 psi, residual 61 psi. Satisfactory.",
             "Waterflow alarm transmitted to central station in 42 seconds. Satisfactory.",
             "All other initiating devices tested. Satisfactory."],
    "tech_notes": ["Main drain looked fine, static and residual about where they were last year.",
                   "Flow alarm went to the monitoring company in under a minute.",
                   "Everything else on the panel tested out."],
}


def render(fmt: str, rid: str, site: dict, items: list[tuple], date: str, tech: str) -> str:
    """items: list of ("billable", key, n, loc) | ("trap", kind, loc) | ("impair", key)."""
    if fmt == "app_export":
        rows = []
        for it in items:
            if it[0] == "billable":
                item, notes = BILLABLE[it[1]][1]["app_export"](it[2], it[3])
                rows.append((item, it[3] if it[1] not in ("gauge", "fdc_cap", "spare_cab", "tamper", "panel_batt") else "Riser room", "FAIL", notes))
            elif it[0] == "trap":
                item, notes = TRAPS[it[1]]["app_export"](it[2])
                rows.append((item, it[2], "NOTE" if it[1] != "corrected_on_site" else "PASS", notes))
            else:
                item, notes = IMPAIRMENTS[it[1]][1]["app_export"]()
                rows.append((item, "Riser room", "IMPAIRED", notes))
        rows += PASSING["app_export"][:3]
        random.shuffle(rows)
        lines = [f"INSPECTION REPORT | Branch 101 | {rid}",
                 f"Site: {site['site_id']} {site['name']}",
                 f"Inspection: annual sprinkler, fire alarm, extinguishers, emergency lighting | Date: {date} | Tech: {tech}",
                 "", "ITEM | LOCATION | RESULT | NOTES"]
        lines += [" | ".join(r) for r in rows]
        lines += ["", "OVERALL: " + ("IMPAIRMENT REPORTED" if any(i[0] == "impair" for i in items) else "Deficiencies noted")]
        return "\n".join(lines)

    if fmt == "form":
        defs = [it for it in items if it[0] == "billable"]
        recs = [it for it in items if it[0] == "trap"]
        imps = [it for it in items if it[0] == "impair"]
        lines = [f"REPORT OF INSPECTION AND TESTING    Branch 204    No. {rid}",
                 f"Property: {site['name']} ({site['site_id']})    Date: {date}    Inspector: {tech}",
                 "", "SECTION 1  GENERAL", "1.1 Systems in service on arrival: " + ("NO, see Section 7" if imps else "YES"),
                 "", "SECTION 2  TESTS"]
        lines += [f"2.{i} {t}" for i, t in enumerate(PASSING["form"], start=1)]
        lines += ["", "SECTION 6  DEFICIENCIES"]
        lines += [f"6.{i} " + BILLABLE[d[1]][1]["form"](d[2], d[3]) for i, d in enumerate(defs, start=1)] or ["6.1 None."]
        for t in recs:
            lines.append("6.N " + TRAPS[t[1]]["form"](t[2]))
        lines += ["", "SECTION 7  IMPAIRMENTS"]
        lines += [IMPAIRMENTS[i[1]][1]["form"]() for i in imps] or ["None."]
        if defs:
            d = defs[0]
            lines += ["", "SUMMARY (repeats items listed above, for the owner)",
                      "- " + BILLABLE[d[1]][1]["form"](d[2], d[3])]
        return "\n".join(lines)

    # tech_notes
    sents = [f"Notes from {tech}, Branch 317, job {rid}, {site['name']} ({site['site_id']}), {date}.",
             "Walked it with the facilities manager."]
    body = []
    for it in items:
        if it[0] == "billable" and len(it) > 4 and it[4] == "partial":
            n, l = it[2], it[3]
            body.append(f"{W[n].capitalize()} smoke heads in the {l} would not go into alarm with test gas. "
                        f"I swapped one from my truck stock on site, no charge, the other {pl(n - 1, 'one needs', f'{W[n - 1]} need')} replacing.")
        elif it[0] == "billable":
            body.append(BILLABLE[it[1]][1]["tech_notes"](it[2], it[3]))
        elif it[0] == "trap":
            body.append(TRAPS[it[1]]["tech_notes"](it[2]))
        else:
            body.append(IMPAIRMENTS[it[1]][1]["tech_notes"]())
    body += PASSING["tech_notes"][:2]
    random.shuffle(body)
    return "\n".join(sents + [""] + [" ".join(body)])


def build_reports(site_map: dict) -> list[dict]:
    random.seed(7)
    keys = [k for k in BILLABLE]
    cases = []
    imp_keys = list(IMPAIRMENTS)
    techs = ["J. Ramos", "T. Okafor", "M. Lindqvist", "D. Patel", "R. Alvarez"]
    for i in range(30):
        branch = ["101", "204", "317"][i % 3]
        branch_sites = [s for s in site_map.values() if s["branch"] == branch]
        site = branch_sites[(i // 3) % len(branch_sites)]
        rid = {"101": f"R-101-{i + 1:04d}", "204": f"204-{i + 1:04d}", "317": f"317-{i + 1:04d}"}[branch]
        n_bill = random.choice([2, 2, 3, 3, 4])
        chosen = random.sample(keys, n_bill)
        items = []
        expected_lines: dict[str, int] = {}
        not_quoted = []
        for k in chosen:
            n = 1 if k in ("spare_cab", "tamper", "panel_batt") else random.choice([1, 2, 2, 3, 4])
            loc = random.choice(LOCS)
            if branch == "317" and k == "smoke" and n >= 2:
                items.append(("billable", k, n, loc, "partial"))
                not_quoted.append("corrected_on_site")
                expected_lines[k] = expected_lines.get(k, 0) + n - 1
                continue
            items.append(("billable", k, n, loc))
            if k == "ext_recharge" and site["contract"]["covers_extinguisher_recharge"]:
                not_quoted.append("covered_by_contract")
            else:
                expected_lines[k] = expected_lines.get(k, 0) + n
        # traps on about two thirds of reports
        for kind in TRAPS:
            if random.random() < 0.3:
                items.append(("trap", kind, random.choice(LOCS)))
                not_quoted.append(kind)
        # make sure the contract-covered trap appears on several contract sites
        if site["contract"]["covers_extinguisher_recharge"] and "ext_recharge" not in chosen and i % 2 == 0:
            n = random.choice([2, 3])
            items.append(("billable", "ext_recharge", n, "all floors"))
            not_quoted.append("covered_by_contract")
        impairment = None
        if i % 4 == 1:
            impairment = imp_keys[(i // 4) % len(imp_keys)]
            items.append(("impair", impairment))
        random.shuffle(items)
        text = render(BRANCHES[branch]["format"], rid, site, items, f"2026-{9 + i % 3:02d}-{3 + i:02d}", techs[i % 5])
        cases.append({
            "id": rid, "group": ("impairment" if impairment else ("trap" if not_quoted else "routine")),
            "title": f"{site['name']}, {len(expected_lines)} billable item types" + (", impairment" if impairment else ""),
            "input": {"report_id": rid, "branch": branch, "site_id": site["site_id"]},
            "expected": {"lines": expected_lines, "impairment": bool(impairment),
                         "impairment_kind": impairment, "not_quoted": sorted(set(not_quoted))},
            "_text": text,
        })
    return cases


def main() -> None:
    DATA.mkdir(exist_ok=True)
    (DATA / "reports").mkdir(exist_ok=True)
    books = price_books()
    site_map = sites()
    (DATA / "price_books.json").write_text(json.dumps(books, indent=2) + "\n")
    (DATA / "sites.json").write_text(json.dumps(site_map, indent=2) + "\n")
    cases = build_reports(site_map)
    with (DATA / "eval_cases.jsonl").open("w") as f:
        for c in cases:
            (DATA / "reports" / f"{c['id']}.txt").write_text(c.pop("_text") + "\n")
            f.write(json.dumps(c) + "\n")
    groups = {}
    for c in cases:
        groups[c["group"]] = groups.get(c["group"], 0) + 1
    print(f"wrote {len(cases)} reports: {groups}")


if __name__ == "__main__":
    main()
