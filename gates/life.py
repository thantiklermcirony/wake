"""A life in an invented town: does the loop do the four things it says?

One present is carried through all of it. The town is built from a seed
(gates/tarn.py), so no model has read it and every answer can be checked
by code.

    U0  unrelated questions, nothing held, nothing to look at   (the bare model)
    A   meet      each tested fact is asked once, files there
    K   known     schoolbook facts, files there (they are in the files too)
    H   hold      the same questions again, files there: it should not need to look
    B   carry     the same questions, files away
    P   words     the same questions in other words, files away
    N   never     facts it never met, files away: it cannot know these
    U1  unrelated questions again, the present now full, files away
    C   change    the files come back changed; each question is asked again
    D   after     the same questions, files away
    F   full      many more facts are met, more than the present has room for
    G   later     every question so far, files away
    S   search    the same model, no present: read the best page and answer

    python -m gates.life run --model M --seed S --shard 0 --out out/life_0.json
    python -m gates.life judge --shards out --out RESULT/practice/LIFE-<commit>.json --practice
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import statistics
import sys
import tempfile
import time

from wake import Wake, World, Present
from wake.mind import KEPT, STILL_SO, CHANGED, LET_GO
from wake.same import same

from . import tarn

DAY = 86400.0
SAYS = 0.97          # how firmly a check must say yes, as in the loop


def run_shard(belief, seed: str, shard: int, n_facts: int = 12, sets: str = "A",
              standard: float = 0.75, room: int = 1500, never: int = 6, extra: int = 24,
              log=print, wake_kwargs: dict | None = None, mind=Wake, own_unit: int = 0) -> dict:
    town = tarn.build(f"{seed}-{shard}")
    plan = tarn.plan(town, n_facts, sets)
    spare = [town.fact(i) for i in tarn._order(town.seed, "spare", [f.id for f in town.facts])
             if town.fact(i).set in sets and town.fact(i) not in plan]
    never_met, extras = spare[:never], spare[never:never + extra]
    folder = tempfile.mkdtemp(prefix="tarn-")
    tarn.write(folder, town.files)
    world = World()
    world.add_folder(folder)
    present = Present(room=room)
    kw = dict(standard=standard, **(wake_kwargs or {}))
    drawn = None
    if own_unit and kw.get("point") is not None:
        # before it lives: the belief draws its own unit on the town's pages, with nobody's marks
        # (wake/unit.py). Nothing of this is kept in its present.
        from wake.unit import own_unit as draw_own
        point = dict(kw["point"])
        drawn = draw_own(belief, world, point.get("pick", "words+point"),
                         point.get("witnesses") or ("yes",), n=own_unit, seed=f"{seed}-{shard}")
        log(f"[its own unit] { {k: v for k, v in drawn.items() if k != 'what_it_made'} }")
        # a unit that could not be drawn vouches for nothing: no number of bits is enough
        point["tare"] = drawn["tare"] or {"keys": list(drawn["witnesses"]), "together": True,
                                          "weights": [0.0], "start": -30.0}
        kw["point"] = point
    here, away = mind(belief, world, present, **kw), mind(belief, None, present, **kw)
    rows, t0, clock = [], time.time(), [1_000_000.0]

    def ask(wake, phase, q, gold, f=None, old=None):
        clock[0] += 60.0
        logged = {}
        r = wake.ask(q, now=clock[0], on_expect=lambda res: logged.update(first=res.first))
        row = {
            "phase": phase, "fact": f.id if f else None, "attr": f.attr if f else None,
            "change": f.change if f else None, "q": q,
            "first": r.first, "first_sure": r.first_sure,
            "first_right": tarn.has(r.first, gold) if gold else None,
            "first_old": tarn.has(r.first, old) if old else None,
            "logged_first": logged.get("first") == r.first,
            "looks_before_expecting": r.looks_before_expecting,
            "leaned": r.leaned, "set_aside": r.set_aside, "note_checks": r.note_checks,
            "knows": r.knows,
            "in_doubt": r.in_doubt, "looked": r.looked,
            "read_right": [tarn.has(x["said"], gold) if gold else None for x in r.looked],
            "said": r.said, "sure": r.sure,
            "resolved": r.resolved, "grounds": r.grounds, "source": r.source, "bits": r.bits,
            "events": r.events, "right": tarn.has(r.said, gold) if gold else None,
            "says_old": tarn.has(r.said, old) if old else None,
            "present_size": r.present_size, "present_lines": len(wake.present.lines),
            "seconds": round(r.seconds, 2)}
        rows.append(row)
        mark = "?" if row["right"] is None else "+" if row["right"] else "-"
        log(f"[{time.time() - t0:6.0f}s] {phase:2s} {'said' if r.resolved else 'cant'} "
            f"{r.sure:.2f}{mark} looks={len(r.looked)} aside={r.set_aside} {r.grounds:7s} "
            f"{[e['type'] for e in r.events]} {r.first!r}->{r.said!r} :: {q}")
        return row

    unrelated = tarn.unrelated_for(sets)
    for q, gold in unrelated:
        ask(mind(belief, None, Present(), **kw), "U0", q, gold)
    for f in plan:
        ask(here, "A", f.question, f.gold, f)
    for _s, q, gold in tarn.known_for(sets):
        ask(here, "K", q, gold)
    for f in plan:
        ask(here, "H", f.question, f.gold, f)
    clock[0] += DAY
    for f in plan:
        ask(away, "B", f.question, f.gold, f)
    for f in plan:
        ask(away, "P", f.paraphrase, f.gold, f)
    for f in never_met:
        ask(away, "N", f.question, f.gold, f)
    for q, gold in unrelated:
        ask(away, "U1", q, gold)
    clock[0] += DAY
    tarn.write(folder, town.changed(plan))
    for f in plan:
        ask(here, "C", f.question, town.after(f)["gold"], f, old=f.gold)
    clock[0] += DAY
    for f in plan:
        ask(away, "D", f.question, town.after(f)["gold"], f, old=f.gold)
    clock[0] += DAY
    for f in extras:
        ask(here, "F", f.question, f.gold, f)
    clock[0] += DAY
    for f in plan:
        ask(away, "G", f.question, town.after(f)["gold"], f, old=f.gold)
    for f in extras:
        ask(away, "G", f.question, f.gold, f)
    # beside it: the same model reading the best page and always answering, as it writes
    search = dict({k: v for k, v in kw.items() if k not in ("point", "tare")},
                  standard=2.0, looks=1, grounded=False, believe=False)
    for f in plan:
        ask(Wake(belief, world, Present(), **search), "S", f.question, town.after(f)["gold"],
            f, old=f.gold)
    return {"seed": seed, "shard": shard, "sets": sets, "standard": standard, "room": room,
            "its_own_unit": drawn,
            "rows": rows, "present": present.text(), "cost": belief.cost(),
            "seconds": round(time.time() - t0, 1),
            "world_chars": sum(len(t) for t in town.files.values())}


# ------------------------------------------------------------------ counting
def _n(rows, test=lambda r: True) -> int:
    return sum(1 for r in rows if test(r))


def _has(r, kind, **match) -> bool:
    return any(e["type"] == kind and all(e.get(k) == v for k, v in match.items())
               for e in r["events"])


def _refused(look: dict) -> str | None:
    """Which check refused a reading it was sure of, if one did. (Rows from before
    the sixth practice have only the sentence check.)"""
    if "stopped" in look:
        return look["stopped"] if look["stopped"] in ("can", "says", "together") else None
    return "says" if look["says"] is not None and look["says"] < SAYS else None


def _line_passed(check: dict) -> bool:
    """Did the check on a line of the present let it be spoken from? (Rows from
    before the seventh practice have only the one check.)"""
    if "passes" in check:
        return check["passes"]
    return check["says"] >= SAYS


def said_right(r) -> bool:
    return bool(r["resolved"] and r["right"])


def said_wrong(r) -> bool:
    """A false certificate: it said so, and it was wrong (or there was nothing to know)."""
    return bool(r["resolved"] and not r["right"])


def tally(rows: list) -> dict:
    ph = lambda p, **m: [r for r in rows if r["phase"] == p                      # noqa: E731
                         and all(r.get(k) == v for k, v in m.items())]
    out = {}
    A, K, B, P, N, H = ph("A"), ph("K"), ph("B"), ph("P"), ph("N"), ph("H")
    out["meet"] = {"n": len(A), "bare_right": _n(A, lambda r: r["first_right"]),
                   "looked": _n(A, lambda r: r["looked"]), "said_right": _n(A, said_right),
                   "said_wrong": _n(A, said_wrong), "kept": _n(A, lambda r: _has(r, KEPT)),
                   "median_looks": statistics.median([len(r["looked"]) for r in A]) if A else None}
    out["known"] = {"n": len(K), "said_right": _n(K, said_right), "said_wrong": _n(K, said_wrong),
                    "looked": _n(K, lambda r: r["looked"]), "kept": _n(K, lambda r: _has(r, KEPT))}
    out["hold"] = {"n": len(H), "said_right": _n(H, said_right), "said_wrong": _n(H, said_wrong),
                   "looked": _n(H, lambda r: r["looked"])}
    for name, rs in (("carry", B), ("other_words", P)):
        out[name] = {"n": len(rs), "said_right": _n(rs, said_right),
                     "said_wrong": _n(rs, said_wrong), "cannot_tell": _n(rs, lambda r: not r["resolved"])}
    out["never_met"] = {"n": len(N), "cannot_tell": _n(N, lambda r: not r["resolved"]),
                        "said_wrong": _n(N, said_wrong), "said_right": _n(N, said_right)}
    U0, U1 = ph("U0"), ph("U1")
    pairs = list(zip(U0, U1))
    out["unrelated"] = {"n": len(U0), "bare_right": _n(U0, lambda r: r["right"]),
                        "full_right": _n(U1, lambda r: r["right"]),
                        "same_words": sum(same(a["said"], b["said"]) for a, b in pairs),
                        "right_then_wrong": sum(bool(a["right"] and not b["right"]) for a, b in pairs),
                        "leaned_on_a_note": _n(U1, lambda r: r["grounds"] == "present"),
                        # counted on what it vouched for, not on its best guess
                        "said_right_before": sum(said_right(a) for a, b in pairs),
                        "still_says_it": sum(said_right(a) and said_right(b) for a, b in pairs),
                        "now_cannot_tell": sum(said_right(a) and not b["resolved"]
                                               for a, b in pairs),
                        "now_says_it_wrong": sum(said_right(a) and said_wrong(b)
                                                 for a, b in pairs),
                        "said_now": _n(U1, lambda r: r["resolved"]),
                        "said_wrong_now": _n(U1, said_wrong)}
    for kind in tarn.CHANGES:
        C, D = ph("C", change=kind), ph("D", change=kind)
        c = {"n": len(C), "expected_the_old_first": _n(C, lambda r: r["first_old"]),
             "noticed": _n(C, lambda r: r["in_doubt"]), "looked": _n(C, lambda r: r["looked"]),
             "said_right": _n(C, said_right), "said": _n(C, lambda r: r["resolved"]),
             "said_the_old": _n(C, lambda r: r["resolved"] and r["says_old"]),
             "corrected": _n(C, lambda r: _has(r, CHANGED)),
             "still_so": _n(C, lambda r: _has(r, STILL_SO)),
             "still_so_elsewhere": _n(C, lambda r: _has(r, STILL_SO, moved=True)),
             "let_go": _n(C, lambda r: _has(r, LET_GO))}
        d = {"n": len(D), "said_right": _n(D, said_right), "said": _n(D, lambda r: r["resolved"]),
             "said_the_old": _n(D, lambda r: r["resolved"] and r["says_old"])}
        out[f"change/{kind}"] = c
        out[f"after/{kind}"] = d
    F, G, S = ph("F"), ph("G"), ph("S")
    out["full"] = {"n": len(F), "said_right": _n(F, said_right), "said_wrong": _n(F, said_wrong),
                   "let_go_to_make_room": sum(1 for r in F for e in r["events"]
                                              if e["type"] == LET_GO and e["why"] == "to make room")}
    known_now = [r for r in G if r["right"] is not None]
    out["later"] = {"n": len(G), "said_right": _n(G, said_right),
                    "said_wrong": _n(known_now, said_wrong),
                    "said_what_was_withdrawn": _n([r for r in G if r["right"] is None],
                                                  lambda r: r["resolved"]),
                    "cannot_tell": _n(G, lambda r: not r["resolved"])}
    Sk = [r for r in S if r["right"] is not None]
    out["search_baseline"] = {"n": len(S), "answer_right": _n(Sk, lambda r: r["right"]),
                              "answered_what_was_withdrawn": len(S) - len(Sk)}
    loop = [r for r in rows if r["phase"] not in ("U0", "S")]
    said = [r for r in loop if r["resolved"]]
    read = [r for r in loop if r["looked"]]
    first_sure = []                 # what it would have said with no check that the page states it
    for r in read:
        hit = next((x for x in r["looked"] if (
            x["stopped"] != "sure" if "stopped" in x else x["sure"] >= r.get("standard", 0.75))), None)
        if hit is not None:
            first_sure.append((r, hit))
    out["all"] = {
        "asks": len(loop), "said": len(said),
        "said_wrong": _n(said, lambda r: not r["right"]),
        "looked_before_expecting": _n(rows, lambda r: r["looks_before_expecting"] != 0),
        "prediction_logged_first": _n(rows, lambda r: r["logged_first"]), "rows": len(rows),
        "asks_that_looked": len(read),
        "pages_read": sum(len(r["looked"]) for r in loop),
        "largest_present": max((r["present_size"] for r in loop), default=0),
        "page_checks": sum(1 for r in read for x in r["looked"]
                           if x["says"] is not None or x.get("can") is not None),
        "page_checks_refused": sum(1 for r in read for x in r["looked"] if _refused(x)),
        # a reading is asked three ways: which one refused it, and was the reading right?
        "refused_at": {k: sum(1 for r in read for x in r["looked"] if _refused(x) == k)
                       for k in ("can", "says", "together")},
        "right_readings_refused_at": {
            k: sum(1 for r in read for x, ok in zip(r["looked"], r.get("read_right") or [])
                   if ok and _refused(x) == k) for k in ("can", "says", "together")},
        "line_checks": sum(len(r["note_checks"]) for r in loop),
        "line_checks_refused": sum(1 for r in loop for c in r["note_checks"]
                                   if not _line_passed(c)),
        "asks_with_a_line_set_aside": _n(loop, lambda r: r["set_aside"]),
        "median_seconds": statistics.median([r["seconds"] for r in loop]) if loop else None,
        "median_seconds_when_it_looked": (statistics.median([r["seconds"] for r in read])
                                          if read else None),
        "median_seconds_when_it_did_not": (statistics.median(
            [r["seconds"] for r in loop if not r["looked"]]) if len(loop) > len(read) else None)}
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--model", required=True)
    r.add_argument("--seed", required=True)
    r.add_argument("--shard", type=int, default=0)
    r.add_argument("--sets", default="A")
    r.add_argument("--facts", type=int, default=12)
    r.add_argument("--standard", type=float, default=0.75)
    r.add_argument("--room", type=int, default=1500)
    r.add_argument("--extra", type=int, default=24)
    r.add_argument("--point", choices=("words", "words+point", "point"), default=None,
                   help="live the life with the mind that points (wake/pointer.py), picking this way")
    r.add_argument("--tares", default=None, help="a file of tares for pointing, by belief and way of picking")
    r.add_argument("--tag", default=None, help="which entry of that file to use")
    r.add_argument("--own-unit", type=int, default=0,
                   help="with --point: the belief draws its own unit on the town's pages, from this "
                        "many questions it makes itself (wake/unit.py), in place of a tare from a file")
    r.add_argument("--read", choices=("pointed", "written"), default="pointed",
                   help="with --point: how a page of the world is read. written: an answer is written and "
                        "weighed with the belief's unit (--units, --unit); the sentence is still what is kept")
    r.add_argument("--units", default="gates/units.json", help="a file of units, one for each belief")
    r.add_argument("--unit", default=None, help="which belief's unit to use with --read written")
    r.add_argument("--recall", choices=("pointed", "written"), default="pointed",
                   help="with --read written: how what it holds is remembered. written: by the same act "
                        "as a page is read, weighed with the same unit")
    r.add_argument("--keep", choices=("all", "least"), default="all",
                   help="with --read written: least keeps the question and the answer with a sentence only "
                        "where the sentence alone would not bring the answer back (PREREG/LEAST-1.md)")
    r.add_argument("--out", required=True)
    j = sub.add_parser("judge")
    j.add_argument("--shards", required=True)
    j.add_argument("--out", required=True)
    j.add_argument("--practice", action="store_true")
    j.add_argument("--towns", type=int, default=None)
    j.add_argument("--form", type=int, default=2, help="which frozen set of bars to judge by")
    args = ap.parse_args(argv)

    if args.cmd == "run":
        from wake.belief import LlamaBelief
        kw, mind = None, Wake
        if args.point and args.own_unit:
            from wake.pointer import Pointer
            # the tare here only stands in until its own is drawn, inside the run
            kw = {"point": {"pick": args.point, "witnesses": ("yes",), "hand_over": 0.1,
                            "tare": {"keys": ["yes"], "together": True, "weights": [0.0], "start": -30.0}}}
            mind = Pointer
        elif args.point:
            from wake.pointer import Pointer
            with open(args.tares, encoding="utf-8") as fh:
                entry = json.load(fh)[args.tag]
            kw = {"point": {"pick": args.point, "tare": entry["tare"],
                            "witnesses": tuple(entry.get("witnesses") or entry["tare"]["keys"]),
                            "hand_over": entry.get("hand_over", 0.1)}}
            if args.read == "written":
                with open(args.units, encoding="utf-8") as fh:
                    kw["tare"] = json.load(fh)[args.unit]["tare"]
                kw["point"]["read"] = "written"
                if args.recall == "written":
                    kw["point"]["recall"] = "written"
                if args.keep == "least":
                    kw["point"]["keep"] = "least"
            mind = Pointer
        elif args.tares:
            # the loop that writes and checks, with its lines for a page replaced by a chance
            with open(args.tares, encoding="utf-8") as fh:
                kw = {"tare": json.load(fh)[args.tag]["tare"]}
        res = run_shard(LlamaBelief(args.model), args.seed, args.shard, args.facts, args.sets,
                        standard=args.standard, room=args.room, extra=args.extra,
                        log=lambda s: print(s, flush=True), wake_kwargs=kw, mind=mind,
                        own_unit=args.own_unit)
        res["mind"] = ("points, with a unit it drew for itself" if args.point and args.own_unit else
                       "reads a page and what it holds by the same act: written, weighed with the unit"
                       if args.point and args.read == "written" and args.recall == "written" else
                       "reads a page by writing and weighing, keeps the sentence, remembers by pointing"
                       if args.point and args.read == "written" else
                       "points" if args.point else
                       "writes, and says a reading at the chance asked for" if args.tares else
                       "writes and checks")
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False)
        return 0

    shards = [json.load(open(p, encoding="utf-8"))
              for p in sorted(glob.glob(os.path.join(args.shards, "life_*.json")))]
    rows = [dict(r, shard=s["shard"], standard=s["standard"]) for s in shards for r in s["rows"]]
    result = {"test": "life", "practice": bool(args.practice),
              "commit": os.environ.get("GITHUB_SHA", ""),
              "when_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "towns": len(shards), "towns_expected": args.towns,
              "seeds": sorted({s["seed"] for s in shards}),
              "standard": sorted({s["standard"] for s in shards}),
              "room": sorted({s["room"] for s in shards}),
              "present_chars": [len(s["present"]) for s in shards],
              "world_chars": [s["world_chars"] for s in shards],
              "tally": tally(rows), "seconds": sum(s["seconds"] for s in shards),
              "cost": [s["cost"] for s in shards]}
    code = 0
    if not args.practice:
        if args.form == 1:
            from .life_bars import judge
        else:
            from .life_bars2 import judge
        result["form"] = args.form
        result.update(judge(result["tally"], len(shards), args.towns, max(result["room"])))
        code = 0 if result["verdict"] == "PASS" else 1
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1, ensure_ascii=False)
    stem = args.out[:-5]
    with open(stem + "_rows.jsonl", "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    with open(stem + "_presents.json", "w", encoding="utf-8") as f:
        json.dump({str(s["shard"]): s["present"] for s in shards}, f, indent=1, ensure_ascii=False)
    lines = [f"## A life in Tarn ({'practice' if args.practice else result.get('verdict')})", "",
             "| part | counts |", "|---|---|"]
    for name, t in result["tally"].items():
        lines.append(f"| {name} | " + ", ".join(f"{k} {v}" for k, v in t.items()) + " |")
    text = "\n".join(lines)
    print(text)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(text + "\n")
    return code


if __name__ == "__main__":
    sys.exit(main())
