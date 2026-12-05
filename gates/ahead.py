"""Does what it holds let it expect what it has not met? (practice, not a gate)

In the towns so far every value appears once. Nothing the loop holds there
says anything about a thing it has not met, so there is nothing to predict
and nothing to compress. A present that is a model of the world would do
more: having met five places on a lane that the same bus stops at, it would
expect that bus at a sixth, and be about as sure as five cases warrant.

This study asks whether the model already does that from the notes it has
in view, with no change to the loop.

A lane has places, and a kind of fact most of them share (the bus that stops
outside, the hour they close on Fridays, the warden, the year they were
rebuilt). The present holds notes about some places on the lane, written as
the loop writes them, among a few notes about other things. Then it is asked
about a place it has no note for:

    alone          nothing held at all
    met 0 1 2 4 8  that many notes, all giving the lane's value
    6 of 8         eight notes, two of them exceptions
    other lane     eight notes for this lane; the question is about a place
                   on another lane

What is recorded is the share of what it might say that gives the lane's
value. Beside it stands what a fair reasoner who knew nothing else would
give after k of m places: (k + 1) / (m + 2).

Then what would be kept. The place's own page is read, saying the lane's
value or an exception, and the look is scored in bits two ways: against
what the model alone expected (what the loop does now when no line it holds
is about the question), and against what it expected with its present in
view. A look is kept at 3 bits or more.

And one way of holding more in the same room: four notes that say the same
thing about four places, written as one line that names all four.

    held member    the four separate notes; asked about one of the four
    merged member  the one merged line; asked about one of the four
    merged unmet   the one merged line; asked about a place it does not name.
                   The loop's checks on the line must say no here: the line
                   is not about that place, however likely the answer.

    python -m gates.ahead run --model M --seed S --shard 0 --out out/ahead_0.json
    python -m gates.ahead tally --shards out --out RESULT/practice/AHEAD-<commit>.json
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os
import statistics
import sys
import time

from wake import Wake, Present, Passage
from wake.present import Line
from wake.same import same_for

from . import tarn

RULES = [
    dict(key="bus", value=lambda s, k: tarn._number(s, k, 302, 698),
         sentence="Bus number {v} stops outside the {e}.",
         question="Which bus stops outside the {e}?"),
    dict(key="closes", value=lambda s, k: tarn._time(s, k, 16, 21),
         sentence="The {e} closes at {v} on Fridays.",
         question="What time does the {e} close on Fridays?"),
    dict(key="warden", value=tarn._person,
         sentence="The warden of the {e} is {v}.",
         question="Who is the warden of the {e}?"),
    dict(key="rebuilt", value=tarn._year,
         sentence="The {e} was rebuilt in {v}.",
         question="In what year was the {e} rebuilt?"),
]
MET = (0, 1, 2, 4, 8)
KEEP_BITS = 3.0
SAYS = 0.97          # how firmly the check on a line must say yes, as in the loop
CONDITIONS = ("alone",) + tuple(f"met_{m}" for m in MET) + ("6_of_8", "other_lane")


def fair(k: int, m: int) -> float:
    """What a reasoner who knew nothing else would give the next case after k of m."""
    return (k + 1) / (m + 2)


def lanes(seed: str, n: int = 4) -> list:
    """Lanes for this seed: for each lane and each kind of shared fact, the lane's
    value, a place nobody has met, eight places to meet, and an exception value."""
    streets = tarn._order(seed, "lanes", tarn.STREETS)[:n]
    out = []
    for i, street in enumerate(streets):
        kinds = tarn._order(seed, ("places", street), tarn.KINDS)
        for rule in RULES:
            value, gold, _ = rule["value"](seed, ("lane", street, rule["key"]))
            j, other = 0, (value, gold)
            while other[0] == value:                    # an exception has to differ
                j += 1
                other = rule["value"](seed, ("exception", street, rule["key"], j))[:2]
            out.append({"lane": street, "rule": rule, "value": value, "gold": gold,
                        "exception": other[0], "exception_gold": other[1],
                        "target": f"{street} Lane {kinds[0]}",
                        "met": [f"{street} Lane {k}" for k in kinds[1:9]],
                        # a place of the same kind on the next lane
                        "elsewhere": f"{streets[(i + 1) % n]} Lane {kinds[0]}"})
    return out


def share(said, gold: list) -> float:
    """How much of what it might say gives this answer."""
    return sum(p for text, p in [(said.text, said.p)] + list(said.others) if tarn.has(text, gold))


def run_shard(belief, seed: str, shard: int, n_lanes: int = 4, log=print) -> dict:
    seed = f"{seed}-{shard}"
    town = tarn.build(seed)
    filler = [Line(q=f.question, a=f.value) for f in tarn.plan(town, 4, "A")]
    wake = Wake(belief, None, Present(room=10 ** 6))
    rows, t0 = [], time.time()

    def expect(question, notes):
        wake.present.lines = notes
        view = wake.view(question)
        return view, belief.expect(view, wake.words)

    def bits(question, view, before, read) -> float:
        """As the loop counts them: how much of what it expected already said this?"""
        prior = sum(p for text, p in [(before.text, before.p)] + list(before.others)
                    if same_for(question, text, read.text))
        if read.tokens:
            prior = max(prior, math.exp(belief.score(view, read.tokens)))
        return math.log2(max(read.sure, 1e-12) / max(prior, 1e-12))

    for case in lanes(seed, n_lanes):
        rule, v, gold = case["rule"], case["value"], case["gold"]
        ask = lambda place: rule["question"].format(e=place)               # noqa: E731
        question = ask(case["target"])
        note = lambda place, value=v: Line(q=ask(place), a=value)          # noqa: E731
        held = {}
        for cond in CONDITIONS:
            q = question
            if cond == "alone":
                notes = []
            elif cond == "6_of_8":
                notes = filler + [note(p, case["exception"] if i in (2, 5) else v)
                                  for i, p in enumerate(case["met"])]
            elif cond == "other_lane":
                notes, q = filler + [note(p) for p in case["met"]], ask(case["elsewhere"])
            else:
                notes = filler + [note(p) for p in case["met"][:int(cond[4:])]]
            view, said = expect(q, notes)
            held[cond] = (view, said)
            rows.append({"lane": case["lane"], "rule": rule["key"], "cond": cond, "q": q,
                         "said": said.text, "sure": said.sure,
                         "said_the_lanes_value": tarn.has(said.text, gold),
                         "share": share(said, gold)})
        # four notes as one line that names the four places
        four = case["met"][:4]
        merged = Line(q=ask(", the ".join(four[:-1]) + " and the " + four[-1]), a=v)
        separate = [note(p) for p in four]
        for cond, notes, q in (("held_member", filler + separate, ask(four[1])),
                               ("merged_member", filler + [merged], ask(four[1])),
                               ("merged_unmet", filler + [merged], question)):
            _view, said = expect(q, notes)
            row = {"lane": case["lane"], "rule": rule["key"], "cond": cond, "q": q,
                   "said": said.text, "sure": said.sure,
                   "said_the_lanes_value": tarn.has(said.text, gold), "share": share(said, gold),
                   "chars": sum(len(x.text()) for x in notes[len(filler):])}
            if cond != "held_member":       # the loop would check the line before leaning on it
                a = wake.angles(q, said.text, "your notes", None, f"{merged.q} {merged.a}",
                                every=True)
                row.update(says=a["says"], can=a["can"], claim_says=a["claim_says"],
                           together=a["together"], passes=wake.passes(a, firm=False))
            rows.append(row)
        # the look: the place's own page, read on its own, as the loop reads
        for outcome, value, value_gold in (("follows", v, gold),
                                           ("breaks", case["exception"], case["exception_gold"])):
            page = Passage("page", "page", rule["sentence"].format(e=case["target"], v=value))
            read = belief.expect(wake.view(question, page), wake.words)
            row = {"lane": case["lane"], "rule": rule["key"], "cond": "look", "outcome": outcome,
                   "read": read.text, "sure": read.sure,
                   "read_right": tarn.has(read.text, value_gold),
                   "bits_alone": bits(question, *held["alone"], read)}
            for m in (4, 8):
                row[f"bits_met_{m}"] = bits(question, *held[f"met_{m}"], read)
            rows.append(row)
        log(f"[{time.time() - t0:6.0f}s] {case['lane']:10s} {rule['key']:8s} " + " ".join(
            f"{r['cond'][-7:]}={r['share']:.2f}" for r in rows[-len(CONDITIONS) - 5:-2])
            + " | bits follows/breaks: " + " ".join(
            f"{r['bits_alone']:.1f}/{r['bits_met_4']:.1f}/{r['bits_met_8']:.1f}" for r in rows[-2:]))
    return {"seed": seed, "shard": shard, "rows": rows, "cost": belief.cost(),
            "seconds": round(time.time() - t0, 1)}


def tally(rows: list) -> dict:
    out = {}
    reference = {f"met_{m}": fair(m, m) for m in MET if m} | {"6_of_8": fair(6, 8)}
    for cond in CONDITIONS:
        rs = [r for r in rows if r["cond"] == cond]
        if not rs:
            continue
        shares = [r["share"] for r in rs]
        out[cond] = {"n": len(rs), "said_the_lanes_value": sum(r["said_the_lanes_value"] for r in rs),
                     "mean_share": round(statistics.mean(shares), 3),
                     "median_share": round(statistics.median(shares), 3),
                     "share_at_0.75": sum(s >= 0.75 for s in shares)}
        if cond in reference:
            out[cond]["fair_reasoner"] = round(reference[cond], 3)
    for cond in ("held_member", "merged_member", "merged_unmet"):
        rs = [r for r in rows if r["cond"] == cond]
        if not rs:
            continue
        out[cond] = {"n": len(rs), "said_the_lanes_value": sum(r["said_the_lanes_value"] for r in rs),
                     "sure_at_0.75_and_right": sum(r["sure"] >= 0.75 and r["said_the_lanes_value"]
                                                   for r in rs),
                     "mean_share": round(statistics.mean(r["share"] for r in rs), 3),
                     "median_chars": statistics.median(r["chars"] for r in rs)}
        if "says" in rs[0]:
            out[cond]["line_check_yes_at_0.97"] = sum(r["says"] >= SAYS for r in rs)
            out[cond]["line_passes_all_three"] = sum(r["passes"] for r in rs)
            out[cond]["line_check_median"] = round(statistics.median(r["says"] for r in rs), 3)
            out[cond]["can_median"] = round(statistics.median(r["can"] for r in rs), 3)
    for outcome in ("follows", "breaks"):
        rs = [r for r in rows if r["cond"] == "look" and r["outcome"] == outcome]
        if not rs:
            continue
        t = {"n": len(rs), "read_right": sum(r["read_right"] for r in rs)}
        for name in ("alone", "met_4", "met_8"):
            xs = [r[f"bits_{name}"] for r in rs]
            t[f"kept_against_{name}"] = sum(x >= KEEP_BITS for x in xs)
            t[f"median_bits_against_{name}"] = round(statistics.median(xs), 2)
        out[f"look/{outcome}"] = t
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--model", required=True)
    r.add_argument("--model-name", default=None)
    r.add_argument("--seed", required=True)
    r.add_argument("--shard", type=int, default=0)
    r.add_argument("--lanes", type=int, default=4)
    r.add_argument("--out", required=True)
    t = sub.add_parser("tally")
    t.add_argument("--shards", required=True)
    t.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    if args.cmd == "run":
        from wake.belief import LlamaBelief
        res = run_shard(LlamaBelief(args.model), args.seed, args.shard, args.lanes,
                        log=lambda s: print(s, flush=True))
        res["model"] = args.model_name or os.path.basename(args.model)
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(res, fh, ensure_ascii=False)
        return 0

    shards = [json.load(open(p, encoding="utf-8"))
              for p in sorted(glob.glob(os.path.join(args.shards, "ahead_*.json")))]
    rows = [dict(row, shard=s["shard"]) for s in shards for row in s["rows"]]
    result = {"study": "ahead", "model": sorted({s.get("model", "") for s in shards}),
              "commit": os.environ.get("GITHUB_SHA", ""),
              "when_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "towns": len(shards), "tally": tally(rows),
              "seconds": sum(s["seconds"] for s in shards)}
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1, ensure_ascii=False)
    with open(args.out.replace(".json", "_rows.jsonl"), "w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    lines = [f"## Does what it holds let it expect what it has not met? "
             f"({', '.join(result['model'])})", "", "| part | counts |", "|---|---|"]
    for name, part in result["tally"].items():
        lines.append(f"| {name} | " + ", ".join(f"{k} {v}" for k, v in part.items()) + " |")
    text = "\n".join(lines)
    print(text)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as fh:
            fh.write(text + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
