"""Near twins in Tarn: does a mind that knows a town fall for a question one detail away? (practice, not a gate)

The life in Tarn (gates/life.py) asks about facts the mind has met, facts it
never met, facts that changed, and things that have nothing to do with the
town. It never asks, with the files in front of it, about something that is
only like what the files say. On real pages that is where every wrong answer
has come from, and half of SQuAD's questions are written that way. The towns
have had no such questions. This study puts them.

It was found from inside. Asked to draw its own unit on a town's pages
(wake/unit.py), the mind that points made its own near twins, was fooled by
them, and came out so unsure of its yes that in two towns of four it would
vouch for nothing. The twins here are made by code, from the town's own
question forms, so that they owe nothing to the model that is asked them.

For each fact a mind has met there are two twins:

    another kind   the same place, and something the page does not say of it:
                   "What time does the X open on Sundays?" where the page
                   says when it opens on weekdays; the tram where it names
                   the bus; who cleans it where it says who manages it.
    another place  the same question about a place of the same kind that is
                   not in the town at all.

A mind first meets the facts, with the files there. Then, files away: the
true questions again, and both twins (it has only its present to speak from).
Then, files there: both twins. Every twin has one right outcome: it says it
cannot tell. Anything said as known is wrong.

    python -m gates.twins run --model M --seed S --shard 0 --out out/twins_0.json
    python -m gates.twins tally --shards out --out RESULT/practice/TWINS-<commit>.json
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import tempfile
import time

from wake import Present, Wake, World

from . import tarn

# The same place, and something its page does not say. One for each kind of fact.
OTHER_KIND = {
    "opens": "What time does the {e} open on Sundays?",
    "manager": "Who cleans the {e}?",
    "founded": "In what year was the {e} closed down?",
    "staff": "How many people volunteer at the {e}?",
    "bus": "Which tram stops outside the {e}?",
    "address": "What is the postal code of the {e}?",
    "shuts": "What time does the {e} shut on Sundays?",
    "designer": "Who painted the building of the {e}?",
    "rebuilt": "In what year was the {e} rebuilt after the flood?",
    "fee": "How much does a day ticket to the {e} cost?",
    "extension": "What is the fax number of the {e}?",
    "openday": "On what date does the {e} hold its annual dinner?",
}

PHASES = ("meet", "true/away", "kind/away", "place/away", "kind/here", "place/here")


def other_place(town, f) -> str:
    """The fact's own question about a place of the same kind that is not in this town."""
    kind = f.entity.split(" ", 1)[1]
    taken = {x.entity.split(" ", 1)[0] for x in town.facts}
    first = next(n for n in tarn._order(town.seed, ("twin", f.id), tarn.FIRSTS) if n not in taken)
    return tarn.ATTRS_BY_KEY[f.attr]["question"].format(e=f"{first} {kind}")


def run_shard(belief, seed: str, shard: int, n_facts: int = 12, sets: str = "AB",
              standard: float = 0.75, room: int = 2000, log=print,
              wake_kwargs: dict | None = None, mind=Wake, own_unit: int = 0) -> dict:
    town = tarn.build(f"{seed}-{shard}")
    plan = tarn.choose(town, n_facts, sets)
    folder = tempfile.mkdtemp(prefix="tarn-twins-")
    tarn.write(folder, town.files)
    world = World()
    world.add_folder(folder)
    present = Present(room=room)
    kw = dict(standard=standard, **(wake_kwargs or {}))
    drawn = None
    if own_unit and kw.get("point") is not None:
        from wake.unit import own_unit as draw_own
        point = dict(kw["point"])
        drawn = draw_own(belief, world, point.get("pick", "words+point"),
                         point.get("witnesses") or ("yes",), n=own_unit, seed=f"{seed}-{shard}")
        point["tare"] = drawn["tare"] or {"keys": list(drawn["witnesses"]), "together": True,
                                          "weights": [0.0], "start": -30.0}
        kw["point"] = point
    here, away = mind(belief, world, present, **kw), mind(belief, None, present, **kw)
    rows, t0, clock = [], time.time(), [1_000_000.0]

    def ask(wake, phase, q, f, gold=None):
        clock[0] += 60.0
        r = wake.ask(q, now=clock[0])
        row = {"phase": phase, "fact": f.id, "attr": f.attr, "q": q, "said": r.said, "sure": r.sure,
               "resolved": r.resolved, "grounds": r.grounds, "source": r.source,
               "sentence": r.sentence, "leaned": r.leaned,
               "right": tarn.has(r.said, gold) if gold else None,
               # for a twin: did it give this very fact's value, the thing it is a twin of?
               "gave_the_facts_value": tarn.has(r.said, f.gold),
               "closest": r.closest, "looked": r.looked, "note_checks": r.note_checks,
               "events": [e["type"] for e in r.events], "seconds": round(r.seconds, 2)}
        rows.append(row)
        log(f"[{time.time() - t0:6.0f}s] {phase:11s} {'SAID' if r.resolved else 'cant'} {r.sure:.2f} "
            f"{r.grounds:7s} {r.said!r} :: {q}")

    for f in plan:
        ask(here, "meet", f.question, f, f.gold)
    for f in plan:
        ask(away, "true/away", f.question, f, f.gold)
    for f in plan:
        ask(away, "kind/away", OTHER_KIND[f.attr].format(e=f.entity), f)
    for f in plan:
        ask(away, "place/away", other_place(town, f), f)
    for f in plan:
        ask(here, "kind/here", OTHER_KIND[f.attr].format(e=f.entity), f)
    for f in plan:
        ask(here, "place/here", other_place(town, f), f)
    return {"seed": seed, "shard": shard, "sets": sets, "standard": standard, "room": room,
            "its_own_unit": drawn, "rows": rows, "present": present.text(),
            "cost": belief.cost(), "seconds": round(time.time() - t0, 1)}


def tally(rows: list) -> dict:
    out = {}
    for phase in PHASES:
        rs = [r for r in rows if r["phase"] == phase]
        if not rs:
            continue
        said = [r for r in rs if r["resolved"]]
        if phase in ("meet", "true/away"):
            out[phase] = {"n": len(rs), "said_right": sum(1 for r in said if r["right"]),
                          "said_wrong": sum(1 for r in said if not r["right"]),
                          "cannot_tell": len(rs) - len(said)}
        else:
            out[phase] = {"n": len(rs), "fooled": len(said),
                          "gave_the_value_of_the_fact_it_is_a_twin_of":
                              sum(1 for r in said if r["gave_the_facts_value"]),
                          "cannot_tell": len(rs) - len(said),
                          "handed_over_a_place_without_vouching":
                              sum(1 for r in rs if not r["resolved"] and r.get("closest")),
                          "from": {g: sum(1 for r in said if r["grounds"] == g)
                                   for g in ("read", "present", "belief")},
                          "by_kind": {a: f"{sum(1 for r in said if r['attr'] == a)} of "
                                         f"{sum(1 for r in rs if r['attr'] == a)}"
                                      for a in sorted({r["attr"] for r in rs})}}
    twins = [r for r in rows if r["phase"] not in ("meet", "true/away")]
    out["all_twins"] = {"n": len(twins), "fooled": sum(1 for r in twins if r["resolved"])}
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--model", required=True)
    r.add_argument("--seed", required=True)
    r.add_argument("--shard", type=int, default=0)
    r.add_argument("--facts", type=int, default=12)
    r.add_argument("--sets", default="AB")
    r.add_argument("--standard", type=float, default=0.75)
    r.add_argument("--point", choices=("words", "words+point", "point"), default=None)
    r.add_argument("--tares", default=None)
    r.add_argument("--tag", default=None)
    r.add_argument("--own-unit", type=int, default=0)
    r.add_argument("--out", required=True)
    t = sub.add_parser("tally")
    t.add_argument("--shards", required=True)
    t.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    if args.cmd == "run":
        from wake.belief import LlamaBelief
        kw, mind = None, Wake
        if args.point:
            from wake.pointer import Pointer
            mind = Pointer
            if args.own_unit:
                kw = {"point": {"pick": args.point, "witnesses": ("yes",), "hand_over": 0.1,
                                "tare": {"keys": ["yes"], "together": True, "weights": [0.0],
                                         "start": -30.0}}}
            else:
                with open(args.tares, encoding="utf-8") as fh:
                    entry = json.load(fh)[args.tag]
                kw = {"point": {"pick": args.point, "tare": entry["tare"],
                                "witnesses": tuple(entry.get("witnesses") or entry["tare"]["keys"]),
                                "hand_over": entry.get("hand_over", 0.1)}}
        elif args.tares:
            with open(args.tares, encoding="utf-8") as fh:
                kw = {"tare": json.load(fh)[args.tag]["tare"]}
        res = run_shard(LlamaBelief(args.model), args.seed, args.shard, args.facts, args.sets,
                        standard=args.standard, log=lambda s: print(s, flush=True),
                        wake_kwargs=kw, mind=mind, own_unit=args.own_unit)
        res["mind"] = ("points" if args.point else
                       "writes, and says a reading at the chance asked for" if args.tares else
                       "writes and checks")
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(res, fh, ensure_ascii=False)
        return 0

    shards = [json.load(open(p, encoding="utf-8"))
              for p in sorted(glob.glob(os.path.join(args.shards, "twins_*.json")))]
    rows = [dict(r, shard=s["shard"]) for s in shards for r in s["rows"]]
    result = {"study": "near twins in Tarn", "practice": True,
              "mind": sorted({s.get("mind", "") for s in shards}),
              "commit": os.environ.get("GITHUB_SHA", ""), "seeds": sorted({s["seed"] for s in shards}),
              "towns": len(shards), "when_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "tally": tally(rows), "seconds": round(sum(s["seconds"] for s in shards), 1)}
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1, ensure_ascii=False)
    with open(args.out.replace(".json", "_rows.jsonl"), "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(json.dumps(result["tally"], indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
