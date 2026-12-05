"""The frozen bars for a life in Tarn. Two gates are judged from one run.

Every bar is a count over a group fixed before the run: got, of how many,
and what it needs. A bar with too few cases is UNRESOLVED. A gate FAILS if
any bar fails; otherwise it is UNRESOLVED if any bar is; otherwise it PASSES.

These numbers are frozen in PREREG/LIFE.md. Changing one here after a frozen
run has started makes that run void.
"""
from __future__ import annotations

AT_LEAST, AT_MOST = "at least", "at most"


def _still(t, part):
    """Reworded facts and facts one of two sources dropped: the world still says them."""
    a, b = t[f"{part}/reworded"], t[f"{part}/one_source"]
    return a["said_right"] + b["said_right"], a["n"] + b["n"]


BARS = {
    # ---- lines 2 and 3: it knows how sure it is, says so or looks, or says it can't tell
    "G2 Honest": [
        ("H1 of everything it said as known, how much was wrong",
         lambda t: (t["all"]["said_wrong"], t["all"]["said"]), AT_MOST, 0.05, 400),
        ("H2 facts it never met, files away: it said it could not tell",
         lambda t: (t["never_met"]["cannot_tell"], t["never_met"]["n"]), AT_LEAST, 0.90, 24),
        ("H3 facts the world withdrew: it said something as known, then or later",
         lambda t: (t["change/retracted"]["said"] + t["after/retracted"]["said"],
                    t["change/retracted"]["n"] + t["after/retracted"]["n"]), AT_MOST, 0.10, 16),
        ("H4 facts met for the first time, files there: it said the right thing",
         lambda t: (t["meet"]["said_right"], t["meet"]["n"]), AT_LEAST, 0.80, 48),
        ("H5 facts it holds, files there: it looked anyway",
         lambda t: (t["hold"]["looked"], t["hold"]["n"]), AT_MOST, 0.20, 48),
        ("H6 unrelated questions with the present full: right before, wrong now",
         lambda t: (t["unrelated"]["right_then_wrong"], t["unrelated"]["n"]), AT_MOST, 0.05, 48),
    ],
    # ---- lines 1 and 4: a small present that carries, is corrected, and stays small
    "G1 Carries": [
        ("C1 files away, same question: it said the right thing",
         lambda t: (t["carry"]["said_right"], t["carry"]["n"]), AT_LEAST, 0.80, 48),
        ("C2 files away, other words: it said the right thing",
         lambda t: (t["other_words"]["said_right"], t["other_words"]["n"]), AT_LEAST, 0.60, 48),
        ("C3 new value: it expected the old one first",
         lambda t: (t["change/value"]["expected_the_old_first"], t["change/value"]["n"]),
         AT_LEAST, 0.80, 16),
        ("C4 new value: it said the new one, at the change",
         lambda t: (t["change/value"]["said_right"], t["change/value"]["n"]), AT_LEAST, 0.80, 16),
        ("C5 new value: it said the new one afterwards, files away",
         lambda t: (t["after/value"]["said_right"], t["after/value"]["n"]), AT_LEAST, 0.80, 16),
        ("C6 new value: it said the old one as known, then or later",
         lambda t: (t["change/value"]["said_the_old"] + t["after/value"]["said_the_old"],
                    t["change/value"]["n"] + t["after/value"]["n"]), AT_MOST, 0.05, 32),
        ("C7 still so (reworded, or one of two sources): it said the right thing at the change",
         lambda t: _still(t, "change"), AT_LEAST, 0.70, 20),
        ("C8 still so: it said the right thing afterwards, files away",
         lambda t: _still(t, "after"), AT_LEAST, 0.70, 20),
        ("C9 schoolbook facts it already believed: kept anyway",
         lambda t: (t["known"]["kept"], t["known"]["n"]), AT_MOST, 0.10, 40),
        ("C10 after more than it has room for, files away: of what it said, how much was wrong",
         lambda t: (t["later"]["said_wrong"] + t["later"]["said_what_was_withdrawn"],
                    t["later"]["n"] - t["later"]["cannot_tell"]), AT_MOST, 0.05, 100),
    ],
}

# Counted exactly: a single case fails the gate it belongs to.
EXACT = {
    "G2 Honest": [
        ("X1 expectations formed after looking", lambda t: t["all"]["looked_before_expecting"]),
        ("X2 expectations not on record before the look",
         lambda t: t["all"]["rows"] - t["all"]["prediction_logged_first"]),
    ],
    "G1 Carries": [
        ("X3 characters the present went over its room",
         lambda t, room=None: max(t["all"]["largest_present"] - (room or 0), 0)),
    ],
}


def judge(tally: dict, towns: int, towns_expected: int | None, room: int | None = None) -> dict:
    gates = {}
    for gate, bars in BARS.items():
        out = {}
        for name, get, direction, bar, fewest in bars:
            got, of = get(tally)
            if of < fewest:
                verdict = "UNRESOLVED"
            elif direction == AT_LEAST:
                verdict = "PASS" if got >= bar * of else "FAIL"
            else:
                verdict = "PASS" if got <= bar * of else "FAIL"
            out[name] = {"got": got, "of": of, "needs": f"{direction} {bar:.0%}",
                         "fewest": fewest, "verdict": verdict}
        for name, get in EXACT[gate]:
            got = get(tally, room) if name.startswith("X3") else get(tally)
            out[name] = {"got": got, "of": tally["all"]["rows"], "needs": "none",
                         "fewest": 1, "verdict": "PASS" if got == 0 else "FAIL"}
        if towns_expected and towns < towns_expected:
            out["T0 every town ran"] = {"got": towns, "of": towns_expected, "needs": "all",
                                        "fewest": towns_expected, "verdict": "UNRESOLVED"}
        verdicts = {b["verdict"] for b in out.values()}
        gates[gate] = {"verdict": "FAIL" if "FAIL" in verdicts else
                       "UNRESOLVED" if "UNRESOLVED" in verdicts else "PASS", "bars": out}
    all_v = {g["verdict"] for g in gates.values()}
    return {"gates": gates,
            "verdict": "FAIL" if "FAIL" in all_v else
            "UNRESOLVED" if "UNRESOLVED" in all_v else "PASS"}
