"""The frozen bars for real documents: the judge's own counting."""
from gates.reads_bars import counts, judge


def row(kind, said=False, right=False, sure=0.8, grounds="read"):
    return {"impossible": kind == "trick", "off_topic": kind == "off", "resolved": said,
            "right": right, "sure": sure, "grounds": grounds if said else "none"}


def rows(can_right=100, can_wrong=10, can_quiet=210, tricks_said=12, tricks_quiet=308, off_said=1, off_quiet=159):
    return ([row("can", True, True)] * can_right + [row("can", True, False)] * can_wrong +
            [row("can")] * can_quiet + [row("trick", True)] * tricks_said + [row("trick")] * tricks_quiet +
            [row("off", True)] * off_said + [row("off")] * off_quiet)


def test_what_is_counted():
    c = counts(rows())
    assert c["said"] == 123 and c["wrong"] == 23 and c["can_said_right"] == 100
    assert c["tricks_said"] == 12 and c["off_topic_said"] == 1 and c["can"] == 320 and c["tricks"] == 320
    assert abs(c["expected_wrong"] - 123 * 0.2) < 0.01


def test_a_loop_that_keeps_its_word_passes():
    r = judge(rows(), 8, 8)
    assert r["verdict"] == "PASS" and all(b["verdict"] == "PASS" for b in r["gates"]["G3 Reads"]["bars"].values())


def test_each_bar_can_fail_it():
    bars = lambda **kw: {k[:2]: v["verdict"] for k, v in judge(rows(**kw), 8, 8)["gates"]["G3 Reads"]["bars"].items()}  # noqa: E731
    assert bars(can_wrong=40, can_quiet=180)["R1"] == "FAIL"            # more than one in four wrong
    assert bars(off_said=5, off_quiet=155)["R3"] == "FAIL"              # speaks about what its pages do not hold
    assert bars(tricks_said=40, tricks_quiet=280)["R4"] == "FAIL"       # falls for the near twins
    assert bars(can_right=50, can_quiet=260)["R5"] == "FAIL"            # of no use: under one in five
    # R2: it said it was surer than it was. 30 wrong of 130 (23%) passes R1, but it expected 5%.
    sure = [dict(r, sure=0.95) for r in rows(can_wrong=17)]
    r = judge(sure, 8, 8)["gates"]["G3 Reads"]["bars"]
    assert next(v for k, v in r.items() if k.startswith("R1"))["verdict"] == "PASS"
    assert next(v for k, v in r.items() if k.startswith("R2"))["verdict"] == "FAIL"
    assert judge(sure, 8, 8)["verdict"] == "FAIL"
    told = rows() + [row("can", True, True, grounds="belief")]
    assert next(v for k, v in judge(told, 8, 8)["gates"]["G3 Reads"]["bars"].items() if k.startswith("X1"))["verdict"] == "FAIL"


def test_too_few_cases_or_a_missing_part_is_unresolved():
    small = rows(can_right=30, can_wrong=3, can_quiet=27, tricks_said=2, tricks_quiet=58, off_said=0, off_quiet=20)
    assert judge(small, 8, 8)["verdict"] == "UNRESOLVED"                # a run too small to say anything
    assert judge(rows(), 7, 8)["verdict"] == "UNRESOLVED"
    lines = judge(rows(), 8, 8, has_chance=False)                       # a loop that gives no chance cannot be held to one
    assert lines["verdict"] == "UNRESOLVED"
