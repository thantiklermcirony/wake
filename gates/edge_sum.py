"""The edge as a sum of small signs (EDGE-2; a pilot; practice; no model is asked).

EDGE-1 measured five signs for every pointing. As vetoes they threw away one right answer in
three. Here they are weighed: a unit, a weight for each sign and a start, fitted to say whether
a pointing is right, and judged in ten lots so that no article is judged by a unit that saw it.
Forecast and bars: PREREG/EDGE-2.md. Nothing `wake ask` runs is changed.

    python -m gates.edge_sum --rows RESULT/practice/EDGE-62e0693_rows.jsonl --out RESULT/practice/EDGE-2.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import time

from gates import docs
from gates.edge import right_act

FULL = ("asked", "share", "stays", "follows", "none_when_taken")
CHEAP = ("asked", "share")
LOTS, PENALTY, STEPS, RATE = 10, 1.0, 2000, 0.5      # the one fixed recipe
BARS = {"within": 5, "S1": 215, "S2": 95}


def signs(row: dict) -> dict | None:
    """The five signs of a pointing that was not 0. A half where an act was not applied."""
    if row["ends"]["plain"] is None:
        return None
    half = lambda d, k: float(bool(d[k])) if d.get("applied") else 0.5
    p_yes = row["asked"].get("p_yes")
    return {"asked": 0.5 if p_yes is None else p_yes, "share": row["plain"]["p"] or 0.0,
            "stays": float(bool(row["renumbered"]["stays"])), "follows": half(row["renamed"], "follows"),
            "none_when_taken": half(row["taken_away"], "says_none")}


def pointed_right(row: dict) -> bool:
    return not row["impossible"] and docs.right(row["ends"]["plain"], row["golds"])


def lot_of(row: dict) -> int:
    title = (row["source"] or "").rsplit("#", 1)[0]
    return int(hashlib.sha256(f"edge-2|{title}".encode()).hexdigest(), 16) % LOTS


def gives(w: list, x: list) -> float:
    z = w[-1] + sum(a * b for a, b in zip(w, x))
    return 1 / (1 + math.exp(-max(-30.0, min(30.0, z))))


def fit(xs: list, ys: list) -> list:
    """A weight for each sign, and the start last. The same penalty and steps every time."""
    k, n = len(xs[0]), len(xs)
    w = [0.0] * (k + 1)
    for _ in range(STEPS):
        g = [0.0] * (k + 1)
        for x, y in zip(xs, ys):
            d = gives(w, x) - y
            for j in range(k):
                g[j] += d * x[j]
            g[k] += d
        for j in range(k):
            w[j] -= RATE * (g[j] + PENALTY * w[j]) / n
        w[k] -= RATE * g[k] / n
    return w


def in_lots(rows: list, keys: tuple) -> dict:
    """Where each question ends when its lot is judged by a unit fitted on the other nine."""
    pointed = [(r, signs(r)) for r in rows if r["ends"]["plain"] is not None]
    ends = {r["id"]: None for r in rows}
    for lot in range(LOTS):
        fitted_on = [(r, s) for r, s in pointed if lot_of(r) != lot]
        judged = [(r, s) for r, s in pointed if lot_of(r) == lot]
        if not judged or not fitted_on:
            continue
        w = fit([[s[k] for k in keys] for _, s in fitted_on], [float(pointed_right(r)) for r, _ in fitted_on])
        for r, s in judged:
            if gives(w, [s[k] for k in keys]) >= 0.5:
                ends[r["id"]] = r["ends"]["plain"]
    return ends


def count(rows: list, ends: dict) -> dict:
    silent = sum(right_act(r, ends[r["id"]]) for r in rows if r["impossible"])
    given = sum(right_act(r, ends[r["id"]]) for r in rows if not r["impossible"])
    right = [r for r in rows if not r["impossible"] and right_act(r, r["ends"]["plain"])]
    return {"says_so_where_the_page_does_not_answer": silent, "right_span_where_it_does": given,
            "right_acts": silent + given, "right_pointings_kept": sum(ends[r["id"]] is not None for r in right),
            "of_right_pointings": len(right)}


def study(rows: list) -> dict:
    ways = {w: count(rows, {r["id"]: r["ends"][w] for r in rows}) for w in ("plain", "asked", "line")}
    ways["cheap unit"] = count(rows, in_lots(rows, CHEAP))
    ways["full unit"] = count(rows, in_lots(rows, FULL))
    forward = "cheap unit" if ways["full unit"]["right_acts"] - ways["cheap unit"]["right_acts"] <= BARS["within"] \
        else "full unit"
    s1 = ways[forward]["right_acts"] >= BARS["S1"]
    s2 = ways[forward]["right_pointings_kept"] >= BARS["S2"]
    if s1 and s2:
        rule = f"S1 and S2 met: the {forward} is fitted on all the rows, frozen, and tried on pages it has not seen"
    elif not s1:
        rule = "S1 missed: the signs do not add up to more than the one question. The next door is the size"
    else:
        rule = "S1 met and S2 missed: another blunt veto. Off"
    pointed = [(r, signs(r)) for r in rows if r["ends"]["plain"] is not None]
    whole = {name: dict(zip(keys + ("start",), [round(v, 3) for v in fit(
        [[s[k] for k in keys] for _, s in pointed], [float(pointed_right(r)) for r, _ in pointed])]))
        for name, keys in (("cheap unit", CHEAP), ("full unit", FULL))}
    lots = [sum(lot_of(r) == i for r, _ in pointed) for i in range(LOTS)]
    return {"n": {"rows": len(rows), "pointings_not_0": len(pointed), "in_each_lot": lots},
            "ways": ways, "goes_forward": forward,
            "bars": {"S1": {"result": ways[forward]["right_acts"], "needs": BARS["S1"], "met": s1},
                     "S2": {"result": ways[forward]["right_pointings_kept"], "needs": BARS["S2"], "met": s2}},
            "by_the_rules": rule, "weights_fitted_on_all_rows": whole,
            "recipe": {"lots": LOTS, "penalty": PENALTY, "steps": STEPS, "rate": RATE}}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="gates.edge_sum", description=__doc__.split("\n\n")[0])
    ap.add_argument("--rows", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    with open(args.rows, encoding="utf-8") as fh:
        rows = [json.loads(line) for line in fh if line.strip()]
    result = {"study": "the edge as a sum of small signs (a pilot; no model is asked)", "practice": True,
              "forecast": "PREREG/EDGE-2.md", "rows": os.path.basename(args.rows),
              "commit": os.environ.get("GITHUB_SHA", ""),
              "when_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "tally": study(rows)}
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1, ensure_ascii=False)
    print("EDGE-2 " + json.dumps(result["tally"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
