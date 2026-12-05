"""What each number is worth: the arithmetic, on made-up looks."""
import hashlib
import json
import math

from gates import weigh


def _u(*key) -> float:
    """A number between 0 and 1 that depends only on the key."""
    return int(hashlib.sha256("|".join(map(str, key)).encode()).hexdigest()[:12], 16) / 16 ** 12


def _look(sure, can, says, claim_says):
    return {"sure": sure, "can": can, "says": says, "claim_says": claim_says, "said": "x"}


def _rows(n=600, weights=(0.5, 0.3, 0.0, 0.2), start=-1.0, shards=4):
    """Looks whose chance of being right follows a known rule."""
    rows = []
    for i in range(n):
        look = _look(*(0.02 + 0.96 * _u("v", i, k) for k in range(4)))
        z = sum(w * weigh.bits(look[k]) for w, k in zip(weights, weigh.KEYS)) + start
        ok = _u("y", i) < weigh.chance(z)
        rows.append({"id": i, "impossible": False, "off_topic": False, "shard": i % shards,
                     "looked": [look], "read_right": [ok]})
    return rows


def test_a_share_as_odds_and_back():
    assert weigh.bits(0.5) == 0
    assert abs(weigh.bits(0.8) - 2.0) < 1e-12 and abs(weigh.bits(0.8) + weigh.bits(0.2)) < 1e-12
    assert abs(weigh.chance(weigh.bits(0.37)) - 0.37) < 1e-12
    assert 9.9 < weigh.bits(1.0) < 10.0 and abs(weigh.bits(0.0) + weigh.bits(1.0)) < 1e-9      # the ceiling


def test_adding_as_odds_is_adding_under_a_ceiling():
    """Two shares added as odds combine as two speeds do under a ceiling: (u + v) / (1 + uv)."""
    for p, q in ((0.9, 0.8), (0.6, 0.3), (0.99, 0.5), (0.2, 0.1)):
        u, v = 2 * p - 1, 2 * q - 1
        both = weigh.chance(weigh.bits(p) + weigh.bits(q))
        assert abs((2 * both - 1) - (u + v) / (1 + u * v)) < 1e-9
        assert both < 1                                     # never past the ceiling
    assert abs(weigh.chance(weigh.bits(0.9) + weigh.bits(0.5)) - 0.9) < 1e-12              # 0.5 adds nothing


def test_the_weights_that_made_the_looks_are_found():
    rows = _rows()
    t = weigh.fit(weigh.pairs(rows))
    assert t["looks"] == 600 and t["keys"] == list(weigh.KEYS)
    for got, made in zip(t["weights"], (0.5, 0.3, 0.0, 0.2)):
        assert abs(got - made) < 0.12
    assert abs(t["start"] + 1.0) < 0.5
    prs = weigh.pairs(rows)
    assert weigh.lost(prs, t) < weigh.knowing_only_the_rate(prs)
    assert weigh.order(prs, lambda look: weigh.real(look, t)) > 0.7
    one = weigh.fit(prs, together=True)
    assert len(one["weights"]) == 1 and weigh.lost(prs, one) >= weigh.lost(prs, t) - 1e-9


def test_what_would_be_said_goes_through_the_looks_in_order():
    good, bad = _look(0.9, 0.99, 0.99, 0.99), _look(0.2, 0.1, 0.1, 0.1)
    rows = [{"impossible": False, "looked": [bad, good], "read_right": [False, True]},      # second look said, right
            {"impossible": False, "looked": [good, good], "read_right": [False, True]},     # first look said, wrong
            {"impossible": True, "looked": [good], "read_right": [True]},                   # a trick: wrong whatever it read
            {"impossible": False, "looked": [bad], "read_right": [True]},                   # nothing passes: not said
            {"impossible": True, "off_topic": True, "looked": [good], "read_right": [False]},
            {"impossible": False, "looked": [{"sure": 0.9, "said": "x"}], "read_right": [True]}]   # a look without its checks
    s = weigh.said(rows, weigh.three_lines)
    assert (s["said"], s["right"], s["wrong"], s["to_what_cannot_be_answered"]) == (3, 1, 2, 1)
    assert (s["off_topic"], s["off_topic_said"]) == (1, 1)
    assert len(weigh.pairs(rows)) == 6                      # the off-topic look and the bare look are left out


def test_saying_at_a_chance_asked_for_needs_no_line():
    """A look is said when its chance of being right is the chance asked for: the tare's bits at that chance."""
    t = {"keys": list(weigh.KEYS), "together": True, "weights": [0.25], "start": -3.0}
    strong, weak = _look(0.9, 0.999, 0.999, 0.999), _look(0.7, 0.9, 0.9, 0.9)
    assert weigh.chance(weigh.real(strong, t)) > 0.9 > 0.75 > weigh.chance(weigh.real(weak, t))
    rows = [{"impossible": False, "looked": [weak, strong], "read_right": [False, True]},
            {"impossible": False, "looked": [weak], "read_right": [True]}]
    got = weigh.test(rows, t)["said_at_a_chance_of"]
    assert (got["0.75"]["said"], got["0.75"]["right"]) == (1, 1) and got["0.9"]["said"] == 1
    assert abs(weigh.bits(0.75, 0.0) - math.log2(3)) < 1e-12


def test_the_loops_three_lines_are_the_loops():
    assert weigh.three_lines(_look(0.6, 0.9, 0.97, 0.9))
    assert not weigh.three_lines(_look(0.59, 1, 1, 1))
    assert not weigh.three_lines(_look(1, 1, 0.96, 1))
    assert not weigh.three_lines(_look(1, 0.7, 0.98, 1))    # the three together fall short of 0.9


def test_the_line_is_the_lowest_that_keeps_the_share_asked_for():
    rows = _rows(400)
    t = weigh.fit(weigh.pairs(rows))
    line = weigh.line_for(rows, t, 0.15, least=10)
    s = weigh.said(rows, lambda look: weigh.real(look, t) >= line, lambda look: weigh.chance(weigh.real(look, t)))
    assert s["said"] >= 10 and s["wrong"] / s["said"] <= 0.15
    assert abs(s["the_tare_expected_wrong"] - s["wrong"]) < 0.5 * s["said"]
    assert all(w / (r + w) > 0.15 for v, r, w in weigh.by_line(rows, t) if v < line and r + w >= 10)
    assert weigh.line_for(rows, t, 0.0, least=10 ** 6) is None


def test_what_can_be_promised_from_a_count():
    """0 wrong in 10 does not promise none wrong: it promises fewer than about 1 in 5, nine times in ten."""
    assert abs(weigh.at_most(0, 10, 0.9) - (1 - 0.1 ** 0.1)) < 1e-6            # 0.2057
    assert 0.25 < weigh.at_most(1, 10, 0.9) < 0.4 and weigh.at_most(10, 10) == 1.0
    assert weigh.at_most(10, 100, 0.9) < weigh.at_most(1, 10, 0.9)            # the same share, seen ten times as often
    assert weigh.at_most(10, 100, 0.99) > weigh.at_most(10, 100, 0.9) > 0.10
    assert weigh.at_most(0, 0) == 1.0


def test_a_promised_line_sits_above_the_line_the_count_alone_would_draw():
    rows = _rows(400)
    t = weigh.fit(weigh.pairs(rows))
    plain = weigh.line_for(rows, t, 0.25, least=10)
    promised = weigh.promised_line(rows, t, 0.25, sure=0.9, least=10)
    assert promised is not None and promised >= plain
    s = weigh.said(rows, lambda look: weigh.real(look, t) >= promised)
    assert weigh.at_most(s["wrong"], s["said"], 0.9) <= 0.25
    assert weigh.promised_line(rows, t, 0.0001, least=10) is None


def test_a_report_with_a_tare_fixed_beforehand(tmp_path):
    rows = _rows(480)
    fixed = weigh.fit(weigh.pairs(_rows(300, start=-1.2)))
    fixed["line"] = 1.0
    p = tmp_path / "rows.jsonl"
    p.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    tares = tmp_path / "tares.json"
    tares.write_text(json.dumps({"_": "note", "made-up": {"each_weighed": fixed}}))
    out = tmp_path / "W.json"
    assert weigh.main(["report", "--tag", "made-up", "--rows", str(p), "--tares", str(tares), "--out", str(out)]) == 0
    d = json.loads(out.read_text())
    assert d["belief"] == "made-up" and d["questions"] == 480
    got = d["fixed_before_the_run"]["each_weighed"]["on_these_rows"]
    assert got["line"] == 1.0 and got["at_the_line"]["said"] > 0 and "the_tare_expected_wrong" in got["at_the_line"]
    at = got["said_at_a_chance_of"]
    assert set(at) == {"0.67", "0.75", "0.8", "0.9"} and at["0.67"]["said"] >= at["0.75"]["said"] >= at["0.9"]["said"]
    assert set(d["halves"]) == {"drawn_on_even_parts", "drawn_on_odd_parts"}
    h = d["halves"]["drawn_on_even_parts"]["each_weighed"]["on_the_other_parts"]
    assert h["bits_lost_a_look"] < h["knowing_only_the_rate"]
    assert d["when_its_checks_could_not_be_surer"]["looks"] == 480
    # a belief with no tare fixed beforehand still gets its halves
    assert weigh.main(["report", "--tag", "another", "--rows", str(p), "--tares", str(tares), "--out", str(out)]) == 0
    assert "fixed_before_the_run" not in json.loads(out.read_text())


def test_nothing_to_weigh_against():
    """Every look wrong (or none at all): no weights can be found, and nothing breaks."""
    rows = [{"impossible": False, "off_topic": False, "shard": i % 2, "looked": [_look(0.5, 0.5, 0.5, 0.5)],
             "read_right": [False]} for i in range(6)]
    t = weigh.fit(weigh.pairs(rows))
    assert t["cannot_be_weighed"] and t["weights"] == [0, 0, 0, 0] and t["start"] < -9
    d = weigh.report(rows, "none", {})
    assert d["each_alone_orders"]["sure"] is None
    json.dumps(d, allow_nan=False)
    assert weigh.report([], "empty", {})["questions"] == 0
    assert weigh.fit([])["looks"] == 0


def test_the_fixed_tares_are_whole():
    import os
    with open(os.path.join(os.path.dirname(weigh.__file__), "tares.json"), encoding="utf-8") as f:
        tares = json.load(f)
    for tag in ("qwen-1.5b", "phi-3.5-mini"):
        for name in ("each_weighed", "one_unit"):
            t = tares[tag][name]
            assert len(t["weights"]) == (1 if t["together"] else 4) and isinstance(t["line"], float)
            assert math.isfinite(weigh.real(_look(0.7, 0.9, 0.9, 0.9), t))
