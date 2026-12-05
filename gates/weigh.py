"""What is each of a belief's numbers worth? (practice, not a gate)

For every look the loop takes four numbers, each a share between 0 and 1:
how sure it is of the words (`sure`), and three checks of the reading (`can`,
`says`, `claim_says`). The loop cuts each with a line of its own, drawn by
hand on one model's answers.

A share has a ceiling at 1. Things with a ceiling do not add. They add as
odds: log2(p / (1 - p)), in bits. Two shares added this way combine as two
speeds do under a ceiling, (u + v) / (1 + uv) with u = 2p - 1.

That gives the shape. It does not give the unit. How much one of a belief's
bits is worth has to be measured, once for each belief: on looks whose
reading is known to be right or wrong, the weights and the start that make

    chance it is right = 1 / (1 + 2 ** -(weights . bits + start))

lose least. The answer is called a tare here, after weighing a scale empty
before using it. With a tare a look has one number, in bits that mean what
they say, and the loop needs no line of its own: it says a look when its
chance of being right is the chance that was asked for.

    python -m gates.weigh fit  --rows A_rows.jsonl B_rows.jsonl --share 0.15 --out tare.json
    python -m gates.weigh test --tare tare.json --rows C_rows.jsonl
    python -m gates.weigh report --tag T --rows C_rows.jsonl --tares gates/tares.json --out WEIGH.json

Rows are those written by `gates.docs tally` for a run that took every
number for every look (`--measure-all`). Nothing in the loop reads a tare
yet. This file measures whether one would carry to articles it was not
drawn on.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

from wake.odds import CEILING, bits, chance, real as _real      # the arithmetic itself is the loop's

KEYS = ("sure", "can", "says", "claim_says")
STANDARDS = (0.67, 0.75, 0.8, 0.9)      # chances of being right that might be asked for
LN2 = math.log(2.0)


def load(paths) -> list:
    rows = []
    for p in paths:
        with open(p, encoding="utf-8") as f:
            rows += [json.loads(line) for line in f if line.strip()]
    return rows


def whole(look: dict, keys=KEYS) -> bool:
    return all(look.get(k) is not None for k in keys)


def pairs(rows: list, keys=KEYS) -> list:
    """Every look with all its numbers, and whether what it read was right.
    Questions about other articles are left out: they are counted apart."""
    out = []
    for r in rows:
        if r.get("off_topic"):
            continue
        for look, ok in zip(r["looked"], r["read_right"]):
            if whole(look, keys):
                out.append((look, bool(ok and not r["impossible"])))
    return out


def _x(look: dict, keys, together: bool) -> list:
    b = [bits(look[k]) for k in keys]
    return [sum(b)] if together else b


def fit(prs: list, keys=KEYS, together: bool = False, steps: int = 80) -> dict:
    """The weights and start that lose least on these looks (Newton's method).
    together=True gives every number the same weight: the plain sum, one unit."""
    X = [_x(look, keys, together) + [1.0] for look, _ in prs]
    y = [1.0 if ok else 0.0 for _, ok in prs]
    k = (1 if together else len(keys)) + 1
    w = [0.0] * k
    if not y or sum(y) in (0, len(y)):
        # Nothing to weigh against: every look right, or none. All it can say is the rate.
        start = 0.0 if not y else bits(sum(y) / len(y))
        return {"keys": list(keys), "together": together, "weights": [0.0] * (k - 1),
                "start": round(start, 4), "looks": len(prs), "right": int(sum(y)),
                "cannot_be_weighed": True}
    for _ in range(steps):
        g = [0.0] * k
        H = [[1e-6 if i == j else 0.0 for j in range(k)] for i in range(k)]
        for x, t in zip(X, y):
            p = chance(sum(a * b for a, b in zip(w, x)))
            d = (p - t) * LN2
            s = p * (1.0 - p) * LN2 * LN2
            for i in range(k):
                g[i] += d * x[i]
                for j in range(k):
                    H[i][j] += s * x[i] * x[j]
        step = _solve(H, g)
        w = [a - b for a, b in zip(w, step)]
        if max(abs(b) for b in step) < 1e-10:
            break
    return {"keys": list(keys), "together": together,
            "weights": [round(a, 4) for a in w[:-1]], "start": round(w[-1], 4),
            "looks": len(prs), "right": int(sum(y))}


def _solve(A: list, b: list) -> list:
    n = len(b)
    M = [row[:] + [v] for row, v in zip(A, b)]
    for i in range(n):
        piv = max(range(i, n), key=lambda r: abs(M[r][i]))
        M[i], M[piv] = M[piv], M[i]
        for r in range(n):
            if r != i and M[i][i]:
                m = M[r][i] / M[i][i]
                for c in range(i, n + 1):
                    M[r][c] -= m * M[i][c]
    return [M[i][n] / M[i][i] if M[i][i] else 0.0 for i in range(n)]


def real(look: dict, tare: dict) -> float:
    """What this look is worth, in bits that mean what they say: its odds of being right."""
    return _real(look, tare)


def lost(prs: list, tare: dict) -> float:
    """Bits lost a look when the tare's chance is taken at its word. Lower is better."""
    if not prs:
        return float("nan")
    t = 0.0
    for look, ok in prs:
        p = min(max(chance(real(look, tare)), 1e-9), 1.0 - 1e-9)
        t -= math.log2(p) if ok else math.log2(1.0 - p)
    return t / len(prs)


def knowing_only_the_rate(prs: list) -> float:
    """Bits lost a look by someone who knows only how often looks are right."""
    if not prs:
        return float("nan")
    p = sum(ok for _, ok in prs) / len(prs)
    if p in (0.0, 1.0):
        return 0.0
    return -(p * math.log2(p) + (1 - p) * math.log2(1 - p))


def order(prs: list, score) -> float:
    """How often a right look is given more than a wrong one (ties count half)."""
    yes = sorted(score(look) for look, ok in prs if ok)
    no = sorted(score(look) for look, ok in prs if not ok)
    if not yes or not no:
        return float("nan")
    import bisect
    wins = 0.0
    for v in yes:
        lo, hi = bisect.bisect_left(no, v), bisect.bisect_right(no, v)
        wins += lo + 0.5 * (hi - lo)
    return wins / (len(yes) * len(no))


def said(rows: list, passes, expects=None) -> dict:
    """What would be said, going through each question's looks in order as the loop does
    and saying the first that passes. Questions about other articles are counted apart."""
    out = {"said": 0, "right": 0, "wrong": 0, "to_what_cannot_be_answered": 0,
           "off_topic_said": 0, "off_topic": 0}
    exp = 0.0
    for r in rows:
        off = bool(r.get("off_topic"))
        out["off_topic"] += off
        for look, ok in zip(r["looked"], r["read_right"]):
            if whole(look) and passes(look):
                if off:
                    out["off_topic_said"] += 1
                else:
                    out["said"] += 1
                    good = bool(ok and not r["impossible"])
                    out["right"] += good
                    out["wrong"] += not good
                    out["to_what_cannot_be_answered"] += bool(r["impossible"])
                    if expects:
                        exp += 1.0 - expects(look)
                break
    if expects:
        out["the_tare_expected_wrong"] = round(exp, 1)
    return out


def three_lines(look: dict, sure: float = 0.6, says: float = 0.97, together: float = 0.9) -> bool:
    """The loop's own rule for a sentence read off a page, as it stands."""
    return (look["sure"] >= sure and look["says"] >= says
            and (look["can"] + look["says"] + look["claim_says"]) / 3 >= together)


def by_line(rows: list, tare: dict) -> list:
    """(line, right, wrong) for every line that could be drawn, highest first."""
    vals = sorted({real(look, tare) for r in rows if not r.get("off_topic")
                   for look in r["looked"] if whole(look)}, reverse=True)
    out = []
    for t in vals:
        s = said(rows, lambda look: real(look, tare) >= t)
        out.append((t, s["right"], s["wrong"]))
    return out


def line_for(rows: list, tare: dict, share: float, least: int = 20):
    """The lowest line on these rows at which no more than this share of what is said is wrong."""
    best = None
    for t, right, wrong in by_line(rows, tare):
        if right + wrong >= least and wrong / (right + wrong) <= share:
            best = t
    return best


def at_most(k: int, n: int, sure: float = 0.9) -> float:
    """Having seen k wrong in n, the largest share wrong that could still be the truth:
    the share at which seeing k or fewer would happen only 1 time in 1/(1 - sure).
    Exact, from counting (the binomial), with nothing assumed about how the numbers lie."""
    if n <= 0:
        return 1.0
    if k >= n:
        return 1.0

    def tail(p: float) -> float:            # chance of k or fewer wrong in n, if the true share is p
        total, term = 0.0, (1.0 - p) ** n
        for i in range(k + 1):
            total += term
            term = term * (n - i) / (i + 1) * p / (1.0 - p) if p < 1.0 else 0.0
        return total

    lo, hi = k / n, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if tail(mid) > 1.0 - sure:
            lo = mid
        else:
            hi = mid
    return hi


def promised_line(rows: list, tare: dict, share: float, sure: float = 0.9, least: int = 10):
    """The lowest line that can be promised on these rows: having seen what was seen here,
    no more than `share` of what is said above it is wrong, with `sure` chance of the promise
    holding on rows not yet seen (if they are like these). A line drawn where the count alone
    looks good promises too much: the fewer looks it was drawn on, the higher this one sits."""
    best = None
    for t, right, wrong in by_line(rows, tare):
        n = right + wrong
        if n >= least and at_most(wrong, n, sure) <= share:
            best = t
    return best


def most_right(curve: list, wrong: int) -> int:
    ok = [r for _, r, w in curve if w <= wrong]
    return max(ok) if ok else 0


def fewest_wrong(curve: list, right: int):
    ok = [w for _, r, w in curve if r >= right]
    return min(ok) if ok else None


def _r(x, places: int = 3):
    """Rounded, or nothing where there is no number to give."""
    return None if x is None or x != x else round(x, places)


def test(rows: list, tare: dict, line=None) -> dict:
    """A tare drawn elsewhere, on these rows."""
    prs = pairs(rows)
    loop = said(rows, three_lines)
    curve = by_line(rows, tare)
    out = {"looks": len(prs), "right_looks": sum(ok for _, ok in prs),
           "orders_right_above_wrong": _r(order(prs, lambda look: real(look, tare))),
           "bits_lost_a_look": _r(lost(prs, tare)),
           "knowing_only_the_rate": _r(knowing_only_the_rate(prs)),
           "the_loops_three_lines": loop,
           "right_at_the_three_lines_wrong": most_right(curve, loop["wrong"]),
           "wrong_at_the_three_lines_right": fewest_wrong(curve, loop["right"])}
    if line is not None:
        out["line"] = line
        out["at_the_line"] = said(rows, lambda look: real(look, tare) >= line,
                                  lambda look: chance(real(look, tare)))
    # No line drawn at all: say a look when its chance of being right is what was asked for.
    out["said_at_a_chance_of"] = {
        str(s): said(rows, lambda look, s=s: real(look, tare) >= bits(s, 0.0),
                     lambda look: chance(real(look, tare)))
        for s in STANDARDS}
    return out


def halves(rows: list, share: float = 0.15, least: int = 10) -> dict:
    """With no tare drawn elsewhere: draw one on the even parts and try it on the odd, and the other way."""
    out = {}
    for name, mine in (("drawn_on_even_parts", 0), ("drawn_on_odd_parts", 1)):
        a = [r for r in rows if r.get("shard", 0) % 2 == mine]
        b = [r for r in rows if r.get("shard", 0) % 2 != mine]
        if not pairs(a) or not pairs(b):
            continue
        out[name] = {}
        for label, together in (("each_weighed", False), ("one_unit", True)):
            t = fit(pairs(a), together=together)
            line = line_for(a, t, share, least)
            out[name][label] = {"tare": t, "on_the_other_parts": test(b, t, line)}
    return out


def ceiling(prs: list, at: float = 0.99) -> dict:
    """When all three checks say yes as firmly as they can: how often, and how often right."""
    top = [(look, ok) for look, ok in prs if all(look[k] >= at for k in KEYS[1:])]
    return {"looks": len(prs), "all_three_checks_at_0.99": len(top),
            "share_of_looks": round(len(top) / len(prs), 3) if prs else None,
            "right": sum(ok for _, ok in top),
            "right_share": round(sum(ok for _, ok in top) / len(top), 3) if top else None}


def _for(tag: str, table: dict | None):
    """A belief's entry in a table kept by belief, where the tag may also name a way of
    reading after a last dot (qwen-1.5b.unit)."""
    table = table or {}
    return table.get(tag) or table.get(tag.rsplit(".", 1)[0])


def report(rows: list, tag: str, tares: dict, share: float = 0.15, promises: dict | None = None,
           units: dict | None = None) -> dict:
    prs = pairs(rows)
    can = [r for r in rows if not r.get("off_topic") and not r["impossible"]]
    out = {"study": "what each number is worth", "belief": tag,
           "questions": sum(1 for r in rows if not r.get("off_topic")),
           "the_eye": {"can_be_answered": len(can),
                       "a_look_read_it_right": sum(1 for r in can if any(r["read_right"]))},
           "when_its_checks_could_not_be_surer": ceiling(prs),
           "each_alone_orders": {k: _r(order(prs, lambda look, k=k: look[k])) for k in KEYS},
           "drawn_on_these_rows": {"each_weighed": fit(prs), "one_unit": fit(prs, together=True)},
           "halves": halves(rows, share)}
    unit = _for(tag, units)
    if unit and unit.get("tare"):
        # one unit for this belief, fixed before the run (gates/units.json)
        out["unit_fixed_before_the_run"] = {"tare": unit["tare"], "drawn_on": unit.get("drawn_on"),
                                            "on_these_rows": test(rows, unit["tare"])}
    fixed = _for(tag, tares)
    if fixed:
        out["fixed_before_the_run"] = {
            name: {"tare": t, "on_these_rows": test(rows, t, t.get("line"))}
            for name, t in fixed.items() if isinstance(t, dict) and "weights" in t}
    promised = _for(tag, promises)
    if fixed and promised:
        # lines promised from counts alone before the run: did each keep its promise here?
        out["promised_before_the_run"] = {}
        for name, by_share in promised.items():
            tare = fixed.get(name)
            if not tare:
                continue
            for share, p in by_share.items():
                if p.get("line") is None:
                    out["promised_before_the_run"][f"{name}, no more than {float(share):.0%} wrong"] = "no line could be promised"
                    continue
                s = said(rows, lambda look: real(look, tare) >= p["line"])
                out["promised_before_the_run"][f"{name}, no more than {float(share):.0%} wrong"] = {
                    "line": p["line"], "right": s["right"], "wrong": s["wrong"],
                    "share_wrong": round(s["wrong"] / s["said"], 3) if s["said"] else None,
                    "kept": bool(s["said"]) and s["wrong"] / s["said"] <= float(share),
                    "off_topic_said": s["off_topic_said"]}
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fit")
    f.add_argument("--rows", nargs="+", required=True)
    f.add_argument("--share", type=float, default=0.15)
    f.add_argument("--together", action="store_true")
    f.add_argument("--out")
    t = sub.add_parser("test")
    t.add_argument("--tare", required=True)
    t.add_argument("--rows", nargs="+", required=True)
    t.add_argument("--out")
    r = sub.add_parser("report")
    r.add_argument("--tag", required=True)
    r.add_argument("--rows", nargs="+", required=True)
    r.add_argument("--tares", default=os.path.join(os.path.dirname(__file__), "tares.json"))
    r.add_argument("--promises", default=os.path.join(os.path.dirname(__file__), "promises.json"))
    r.add_argument("--units", default=os.path.join(os.path.dirname(__file__), "units.json"))
    r.add_argument("--share", type=float, default=0.15)
    r.add_argument("--commit", default="")
    r.add_argument("--out")
    args = ap.parse_args(argv)

    rows = load(args.rows)
    if args.cmd == "fit":
        out = fit(pairs(rows), together=args.together)
        out["line"] = line_for(rows, out, args.share)
        out["share_wrong_asked_for"] = args.share
        out["drawn_on"] = [os.path.basename(p) for p in args.rows]
    elif args.cmd == "test":
        with open(args.tare, encoding="utf-8") as fh:
            tare = json.load(fh)
        out = test(rows, tare, tare.get("line"))
    else:
        tares = {}
        if args.tares and os.path.exists(args.tares):
            with open(args.tares, encoding="utf-8") as fh:
                tares = json.load(fh)
        promises = {}
        if args.promises and os.path.exists(args.promises):
            with open(args.promises, encoding="utf-8") as fh:
                promises = json.load(fh)
        units = {}
        if args.units and os.path.exists(args.units):
            with open(args.units, encoding="utf-8") as fh:
                units = json.load(fh)
        out = report(rows, args.tag, tares, args.share, promises, units)
        out["commit"] = args.commit
    text = json.dumps(out, indent=1)
    if getattr(args, "out", None):
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
