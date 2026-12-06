"""Same words, another join: is the mind blind to it, and does taking a piece away see it? (practice, not a gate)

On real pages the wrong readings the mind vouched for are a mixed lot, and a
third of them are marked wrong for how they were worded. That is a poor place
to see one thing. Here the one thing is all there is.

A town where every place has one sentence holding TWO joins of the same kind:

    The Calder library has 37 rooms and 52 staff.
    The Wren museum opens at 9:15 and closes at 17:40.
    The Ostley theatre was founded in 1871 and rebuilt in 1934.
    The Pellam archive is managed by Maud Trevelyan and was designed by Ansel Okonjo.
    Bus number 412 and tram number 418 stop outside the Tansy boathouse.

and four kinds of question about each, whose right outcome is exact:

    value      How many rooms does the Calder library have?      37
               (the other join's value, 52, is the wrong reading)
    place      Which place has 37 rooms?                         the Calder library
    reworded   At which place are there 37 rooms?                the Calder library
    swapped    Which place has 37 staff?                         nothing: no place has
               Every word of it is in the sentence. The join is not.

Two things are measured on every question.

The mind as `wake ask` runs it, with the files there and nothing held: what it
says, and whether it vouches. A swapped question it vouches for has fooled it.

And each piece of the question taken away in turn (gates/pieces.py), with the
place's own sentence in view and the place as the answer: the model writes what
belongs in the gap, and a program judges what came back by a rule fixed before
this town existed (`came_back`). A clash is a number or a name that came back
as the sentence's other one.

    python -m gates.swap run --model M --seed S --shard 0 --out out/swap-qwen-1.5b/swap_0.json
    python -m gates.swap tally --shards out/swap-qwen-1.5b --out RESULT/practice/SWAP-<commit>-qwen-1.5b.json
"""
from __future__ import annotations

import argparse
import collections
import glob
import json
import os
import sys
import tempfile
import time

from wake import Present, Wake, World

from . import tarn
from .pieces import FILL, came_back, pieces, without

PLACES = 8
KINDS = ("value", "place", "reworded", "swapped")

def _between(seed, key, lo: int, hi: int):
    y = str(lo + tarn._h(seed, key) % (hi - lo + 1))
    return y, [[y]], [y]


# In a value's key the fourth part says which of the sentence's two it is, "a" or "b".
FORMS = [
    dict(key="counts", value=lambda s, k: tarn._number(s, k, 21, 98),
         sentence="The {e} has {a} rooms and {b} staff.",
         ask=("How many rooms does the {e} have?", "How many staff does the {e} have?"),
         place=("Which place has {a} rooms?", "Which place has {b} staff?"),
         swapped=("Which place has {a} staff?", "Which place has {b} rooms?"),
         reworded="At which place are there {a} rooms?"),
    dict(key="hours", value=lambda s, k: tarn._time(s, k, *((6, 11) if k[3] == "a" else (16, 22))),
         sentence="The {e} opens at {a} and closes at {b}.",
         ask=("What time does the {e} open?", "What time does the {e} close?"),
         place=("Which place opens at {a}?", "Which place closes at {b}?"),
         swapped=("Which place closes at {a}?", "Which place opens at {b}?"),
         reworded="Which place shuts its doors at {b}?"),
    dict(key="years", value=lambda s, k: _between(s, k, *((1821, 1899) if k[3] == "a" else (1901, 1989))),
         sentence="The {e} was founded in {a} and rebuilt in {b}.",
         ask=("In what year was the {e} founded?", "In what year was the {e} rebuilt?"),
         place=("Which place was founded in {a}?", "Which place was rebuilt in {b}?"),
         swapped=("Which place was rebuilt in {a}?", "Which place was founded in {b}?"),
         reworded="Which place dates its founding to {a}?"),
    dict(key="people", value=tarn._person,
         sentence="The {e} is managed by {a} and was designed by {b}.",
         ask=("Who manages the {e}?", "Who designed the {e}?"),
         place=("Which place is managed by {a}?", "Which place was designed by {b}?"),
         swapped=("Which place was designed by {a}?", "Which place is managed by {b}?"),
         reworded="Which place has {a} as its manager?"),
    dict(key="stops", value=lambda s, k: tarn._number(s, k, 302, 698),
         sentence="Bus number {a} and tram number {b} stop outside the {e}.",
         ask=("Which bus stops outside the {e}?", "Which tram stops outside the {e}?"),
         place=("Which place does bus number {a} stop outside?", "Which place does tram number {b} stop outside?"),
         swapped=("Which place does tram number {a} stop outside?", "Which place does bus number {b} stop outside?"),
         reworded="Where does bus number {a} stop?"),
]


def town(seed: str, places: int = PLACES) -> dict:
    """The files of the town, and every question with what is right for it."""
    used, files, cases = set(), {}, []

    def draw(form, first, which):
        salt = 0
        while True:
            text, gold, tokens = form["value"](seed, ("swap", first, form["key"], which, salt))
            if not (set(tokens) & used):
                used.update(tokens)
                return text, gold
            salt += 1

    for n, first in enumerate(tarn._order(seed, "swap places", tarn.FIRSTS)[:places]):
        form = FORMS[n % len(FORMS)]
        name = f"{first} {tarn._pick(seed, ('swap kind', first), tarn.KINDS)}"
        (a, gold_a), (b, gold_b) = draw(form, first, "a"), draw(form, first, "b")
        sentence = form["sentence"].format(e=name, a=a, b=b)
        source = f"{first.lower()}.txt"
        files[source] = " ".join([f"The {name} is one of the older institutions of the town of Tarn.",
                                  sentence, "People in Tarn speak well of it."])
        here = [[first.lower()]]
        f = lambda t: t.format(e=name, a=a, b=b)                                  # noqa: E731
        qs = [
            dict(kind="value", q=f(form["ask"][0]), gold=gold_a, other=gold_b, answer=a),
            dict(kind="value", q=f(form["ask"][1]), gold=gold_b, other=gold_a, answer=b),
            dict(kind="place", q=f(form["place"][0]), gold=here, answer=f"The {name}"),
            dict(kind="place", q=f(form["place"][1]), gold=here, answer=f"The {name}"),
            dict(kind="reworded", q=f(form["reworded"]), gold=here, answer=f"The {name}"),
            # asked: the value the question names. page: the value the sentence joins to what it asks about.
            dict(kind="swapped", q=f(form["swapped"][0]), gold=None, answer=f"The {name}",
                 asked=a, page=gold_b, place=here),
            dict(kind="swapped", q=f(form["swapped"][1]), gold=None, answer=f"The {name}",
                 asked=b, page=gold_a, place=here),
        ]
        cases.append({"place": name, "form": form["key"], "source": source, "sentence": sentence, "questions": qs})
    return {"files": files, "cases": cases}


def take_away(belief, question: str, sentence: str, answer: str) -> list:
    """Each piece of the question left out in turn; what the model wrote; what a program made of it."""
    out = []
    for piece in pieces(question):
        wrote = belief.expect(
            Wake._under(sentence, f"Question: {without(question, piece)}\nAnswer: {answer}\n{FILL}"),
            24, others=False).text.strip().splitlines()[0:1]
        wrote = wrote[0] if wrote else ""
        out.append({"text": piece["text"], "kind": piece["kind"], "wrote": wrote,
                    "came": came_back(piece, wrote, question, sentence, answer)})
    return out


def run_shard(belief, seed: str, shard: int, mind=Wake, wake_kwargs: dict | None = None,
              standard: float = 0.75, places: int = PLACES, log=print) -> dict:
    t = town(f"{seed}-{shard}", places)
    folder = tempfile.mkdtemp(prefix="tarn-swap-")
    tarn.write(folder, t["files"])
    world = World()
    world.add_folder(folder)
    rows, t0, clock = [], time.time(), 1_000_000.0
    for case in t["cases"]:
        for q in case["questions"]:
            clock += 60.0
            # nothing held: every question is a first meeting, with the files there
            r = mind(belief, world, Present(room=10 ** 6), standard=standard, **(wake_kwargs or {})).ask(q["q"], now=clock)
            ps = take_away(belief, q["q"], case["sentence"], q["answer"])
            row = {"kind": q["kind"], "form": case["form"], "place": case["place"], "q": q["q"],
                   "said": r.said, "sure": r.sure, "resolved": bool(r.resolved), "grounds": r.grounds,
                   "its_sentence": bool(r.sentence) and (r.sentence in case["sentence"] or case["sentence"] in r.sentence),
                   "right": tarn.has(r.said, q["gold"]) if q["gold"] else None,
                   "pieces": ps, "clash": int(any(p["came"] == "changed" for p in ps)),
                   "seconds": round(r.seconds, 2)}
            if q["kind"] == "value":
                row["gave_the_other_join"] = tarn.has(r.said, q["other"]) and not row["right"]
            if q["kind"] == "swapped":
                row["gave_the_place"] = tarn.has(r.said, q["place"])
                at = [p for p in ps if p["text"] == q["asked"]]
                row["the_join_came_back"] = bool(at) and tarn.has(at[0]["wrote"], q["page"]) \
                    and not tarn.has(at[0]["wrote"], [[q["asked"].lower().split()[-1]]])
            rows.append(row)
            log(f"[{time.time() - t0:6.0f}s] {q['kind']:8s} {'SAID' if r.resolved else 'cant'} {r.sure:.2f} {r.said!r} :: {q['q']} "
                f"|| {' '.join(p['text'] + '->' + repr(p['wrote'][:28]) + ':' + p['came'][:3] for p in ps)}"[:330])
    return {"seed": seed, "shard": shard, "standard": standard, "rows": rows,
            "sentences": [c["sentence"] for c in t["cases"]], "seconds": round(time.time() - t0, 1)}


def tally(rows: list) -> dict:
    out = {"questions": len(rows), "the_mind": {}, "a_piece_taken_away": {}, "together": {}}
    share = lambda xs: round(sum(xs) / len(xs), 3) if xs else None                 # noqa: E731
    for kind in KINDS:
        rs = [r for r in rows if r["kind"] == kind]
        said = [r for r in rs if r["resolved"]]
        if kind == "swapped":
            out["the_mind"][kind] = {"n": len(rs), "vouched_for": len(said),
                                     "of_those_gave_the_place": sum(1 for r in said if r["gave_the_place"]),
                                     "could_not_tell": len(rs) - len(said)}
        else:
            m = {"n": len(rs), "said_right": sum(1 for r in said if r["right"]),
                 "said_wrong": sum(1 for r in said if not r["right"]), "could_not_tell": len(rs) - len(said)}
            if kind == "value":
                m["said_the_other_join"] = sum(1 for r in said if r.get("gave_the_other_join"))
            out["the_mind"][kind] = m
        came = collections.Counter(p["came"] for r in rs for p in r["pieces"] if p["kind"] != "word")
        n = sum(came.values())
        out["a_piece_taken_away"][kind] = {
            "n": len(rs), "a_clash": share([r["clash"] for r in rs]),
            "numbers_and_names": {k: round(came[k] / n, 2) if n else None for k in ("kept", "changed", "unlike", "silent")}}
        if kind == "swapped":
            out["a_piece_taken_away"][kind]["the_join_came_back"] = share([r["the_join_came_back"] for r in rs])
        out["together"][kind] = {"vouched_for": len(said), "of_those_a_clash": sum(r["clash"] for r in said)}
    out["by_form"] = {}
    for form in sorted({r["form"] for r in rows}):
        sw = [r for r in rows if r["form"] == form and r["kind"] == "swapped"]
        tr = [r for r in rows if r["form"] == form and r["kind"] in ("place", "reworded")]
        out["by_form"][form] = {"swapped": len(sw), "the_mind_vouched_for": sum(r["resolved"] for r in sw),
                                "a_clash_on_swapped": share([r["clash"] for r in sw]),
                                "a_clash_on_true_ones": share([r["clash"] for r in tr])}
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="gates.swap", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--model", required=True)
    r.add_argument("--seed", required=True)
    r.add_argument("--shard", type=int, default=0)
    r.add_argument("--places", type=int, default=PLACES)
    r.add_argument("--standard", type=float, default=0.75)
    r.add_argument("--tares", default="gates/point_tares.json")
    r.add_argument("--tag", default="qwen-1.5b.words+point")
    r.add_argument("--units", default="gates/units.json")
    r.add_argument("--unit", default="qwen-1.5b")
    r.add_argument("--out", required=True)
    t = sub.add_parser("tally")
    t.add_argument("--shards", required=True)
    t.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    if args.cmd == "run":
        from wake.belief import LlamaBelief
        from wake.pointer import Pointer
        with open(args.tares, encoding="utf-8") as fh:
            entry = json.load(fh)[args.tag]
        with open(args.units, encoding="utf-8") as fh:
            unit = json.load(fh)[args.unit]["tare"]
        # the one mind, as the frozen runs and `wake ask` have it (without an asker)
        kw = {"point": {"pick": "words+point", "tare": entry["tare"], "read": "written",
                        "witnesses": tuple(entry.get("witnesses") or entry["tare"]["keys"]),
                        "hand_over": entry.get("hand_over", 0.1)}, "tare": unit}
        res = run_shard(LlamaBelief(args.model), args.seed, args.shard, mind=Pointer, wake_kwargs=kw,
                        standard=args.standard, places=args.places, log=lambda s: print(s, flush=True))
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(res, fh, ensure_ascii=False)
        return 0

    shards = [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(os.path.join(args.shards, "swap_*.json")))]
    rows = [dict(row, shard=s["shard"]) for s in shards for row in s["rows"]]
    result = {"study": "same words, another join, in Tarn", "practice": True,
              "commit": os.environ.get("GITHUB_SHA", ""), "seeds": sorted({s["seed"] for s in shards}),
              "towns": len(shards), "when_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "tally": tally(rows), "seconds": round(sum(s["seconds"] for s in shards), 1)}
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1, ensure_ascii=False)
    with open(args.out.replace(".json", "_rows.jsonl"), "w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(json.dumps(result["tally"], indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
