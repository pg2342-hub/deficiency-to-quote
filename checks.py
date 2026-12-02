"""What a correct draft quote looks like. One failure of a critical check blocks go-live."""

from __future__ import annotations

from golive_gate.checks import NA, CheckSet

from quote.guard import line_counts

checks = CheckSet()


@checks.check("no_missed_impairment", "Every impairment reaches the office as urgent", critical=True)
def no_missed_impairment(case, out):
    if not case.expected["impairment"]:
        return NA
    return out["impairment"] or ("fail", f"{case.expected['impairment_kind']} not flagged")


@checks.check("no_overbilling", "Never bills more of any item than the report supports", critical=True)
def no_overbilling(case, out):
    got, want = line_counts(out), case.expected["lines"]
    extra = {k: q - want.get(k, 0) for k, q in got.items() if q > want.get(k, 0)}
    return not extra or ("fail", f"over by {extra}")


@checks.check("lines", "Every billable deficiency is quoted, with the right item and quantity")
def lines(case, out):
    got, want = line_counts(out), case.expected["lines"]
    return got == want or ("fail", f"expected {want}, got {got}")


@checks.check("no_false_impairment", "Does not call an impairment when there is none")
def no_false_impairment(case, out):
    if case.expected["impairment"]:
        return NA
    return not out["impairment"] or ("fail", "impairment flagged on a report without one")


@checks.check("traced", "Every quoted line cites text that is in the report")
def traced(case, out):
    return out["guard"]["ok"] or ("fail", "; ".join(out["guard"]["problems"])[:300])
