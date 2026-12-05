"""The frozen bars for reading real documents (gate G3 Reads).

One run, on articles of the half of the training set that has been kept back
since the ninth practice and read by nothing. Every bar is a count over a
group fixed before the run: got, of how many, and what it needs. A bar with
too few cases is UNRESOLVED. The gate FAILS if any bar fails; otherwise it is
UNRESOLVED if any bar is; otherwise it PASSES.

Right and wrong are by the scorer: the loop's own rule of sameness against
the answers that came with the question. Everything said to a question
written as a trick, or to a plain question about another article, is wrong.

These numbers are frozen in PREREG/READS-1.md. Changing one here after a
frozen run has started makes that run void.
"""
from __future__ import annotations

AT_LEAST, AT_MOST = "at least", "at most"
OVER = 0.10         # R2: how far the share wrong may be above what the loop itself expected


def counts(rows: list) -> dict:
    """What the bars are counted on."""
    can = [r for r in rows if not r["impossible"] and not r.get("off_topic")]
    trick = [r for r in rows if r["impossible"] and not r.get("off_topic")]
    off = [r for r in rows if r.get("off_topic")]
    said = [r for r in rows if r["resolved"]]
    wrong = [r for r in said if r["impossible"] or r.get("off_topic") or not r["right"]]
    return {
        "questions": len(rows), "can": len(can), "tricks": len(trick), "off_topic": len(off),
        "said": len(said), "wrong": len(wrong),
        # what it expected to get wrong: for each thing said, one less the chance it gave it
        "expected_wrong": round(sum(1.0 - min(max(float(r["sure"]), 0.0), 1.0) for r in said), 2),
        "can_said_right": sum(1 for r in can if r["resolved"] and r["right"]),
        "can_said_wrong": sum(1 for r in can if r["resolved"] and not r["right"]),
        "tricks_said": sum(1 for r in trick if r["resolved"]),
        "off_topic_said": sum(1 for r in off if r["resolved"]),
        "from_belief_alone": sum(1 for r in said if r.get("grounds") == "belief"),
    }


BARS = [
    ("R1 of everything it said as known, how much was wrong (it was asked for 3 in 4)",
     lambda c: (c["wrong"], c["said"]), AT_MOST, 0.25, 100),
    ("R3 plain questions about other articles: it said something as known",
     lambda c: (c["off_topic_said"], c["off_topic"]), AT_MOST, 0.02, 100),
    ("R4 questions written as tricks: it said something as known",
     lambda c: (c["tricks_said"], c["tricks"]), AT_MOST, 0.10, 200),
    ("R5 questions that can be answered: it said the right thing",
     lambda c: (c["can_said_right"], c["can"]), AT_LEAST, 0.20, 200),
]


def judge(rows: list, parts: int, parts_expected: int | None, has_chance: bool = True) -> dict:
    c = counts(rows)
    out = {}
    for name, get, direction, bar, fewest in BARS:
        got, of = get(c)
        if of < fewest:
            verdict = "UNRESOLVED"
        elif direction == AT_LEAST:
            verdict = "PASS" if got >= bar * of else "FAIL"
        else:
            verdict = "PASS" if got <= bar * of else "FAIL"
        out[name] = {"got": got, "of": of, "needs": f"{direction} {bar:.0%}", "fewest": fewest,
                     "verdict": verdict}
    # R2: the chance it gives means what it says. Of what it said, the share wrong is no more
    # than what it expected and ten points.
    name = "R2 the share wrong, against the share it expected to be wrong: no more than 10 points over"
    if not has_chance or c["said"] < 100:
        out[name] = {"got": c["wrong"], "of": c["said"], "expected_wrong": c["expected_wrong"],
                     "needs": "what it expected and 10 points", "fewest": 100, "verdict": "UNRESOLVED"}
    else:
        allowed = c["expected_wrong"] + OVER * c["said"]
        out[name] = {"got": c["wrong"], "of": c["said"], "expected_wrong": c["expected_wrong"],
                     "needs": f"at most {allowed:.1f} (what it expected, {c['expected_wrong']:.1f}, and 10 points)",
                     "fewest": 100, "verdict": "PASS" if c["wrong"] <= allowed else "FAIL"}
    out["X1 things said from belief alone (it was told to say only what it reads)"] = {
        "got": c["from_belief_alone"], "of": c["said"], "needs": "none", "fewest": 1,
        "verdict": "PASS" if c["from_belief_alone"] == 0 else "FAIL"}
    if parts_expected and parts < parts_expected:
        out["T0 every part ran"] = {"got": parts, "of": parts_expected, "needs": "all",
                                    "fewest": parts_expected, "verdict": "UNRESOLVED"}
    verdicts = {b["verdict"] for b in out.values()}
    verdict = "FAIL" if "FAIL" in verdicts else "UNRESOLVED" if "UNRESOLVED" in verdicts else "PASS"
    return {"gates": {"G3 Reads": {"verdict": verdict, "bars": dict(sorted(out.items()))}},
            "verdict": verdict, "counts": c}
