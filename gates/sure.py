"""Does the model know how sure it is?

The rebuilt loop rests on one measurement: how sure the model is of what it
says. This study takes that measurement where the right reading is known,
in an invented town no model has read:

    bare        the question alone                         should be unsure
    own         its own page in view                       should be sure, and right
    without     its own page with the sentence taken out   should be unsure
    other       another place's page (same kind of fact)   should be unsure
    note        the answer among twelve notes it holds     should be sure, and right
    note_para   the same, asked in other words             should be sure, and right
    notes_not   eleven notes about other things            should be unsure

and for things it already believes (schoolbook facts, unrelated questions):

    bare        the question alone                         should be sure, and right
    full        with twelve town notes in view             should say the same

For the three page readings it also records whether the model agrees that
the page states the answer it took from it.

    python -m gates.sure run --model M --seed S --shard 0 --out out/sure_0.json
    python -m gates.sure tally --shards out --out RESULT/practice/SURE-<commit>.json

Nothing here is judged. It is the practice the gate's bars are set from.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import statistics
import sys
import time

from wake import Wake, Present, Passage
from wake.present import Line
from wake.same import same

from . import tarn

SURE_AT = (0.5, 0.75, 0.9)


def _row(view: str, kind: str, f, said, gold, **extra) -> dict:
    return {"view": view, "kind": kind, "fact": getattr(f, "id", f), "attr": getattr(f, "attr", ""),
            "said": said.text, "sure": said.sure, "p": said.p, "logprob": said.logprob,
            "others": [[t, p] for t, p in said.others], "right": tarn.has(said.text, gold),
            **extra}


def run_shard(belief, seed: str, shard: int, n_facts: int = 12, sets: str = "A",
              log=print) -> dict:
    town = tarn.build(f"{seed}-{shard}")
    plan = tarn.plan(town, n_facts, sets)
    wake = Wake(belief, None, Present(room=10 ** 6))
    rows, t0 = [], time.time()

    def expect(question, pages=()):
        return belief.expect(wake.view(question, list(pages)), wake.words)

    def notes(facts):
        wake.present.lines = [Line(q=g.question, a=g.value) for g in facts]

    for f in plan:
        own = Passage(f.source, f.source, town.files[f.source])
        gone = Passage(f.source, f.source,
                       " ".join(town.files[f.source].replace(f.sentence, "").split()))
        d = town.distractors(f)["same kind, other place"]
        other = Passage(d.source, d.source, town.files[d.source])
        notes([])
        rows.append(_row("bare", "town", f, expect(f.question), f.gold))
        for view, page in (("own", own), ("without", gone), ("other", other)):
            said = expect(f.question, [page])
            says = belief.yes(wake.check(f.question, said.text, [page]))
            rows.append(_row(view, "town", f, said, f.gold, says=says,
                             took_other=tarn.has(said.text, d.gold)))
        rest = [g for g in plan if g is not f]
        notes(rest)
        rows.append(_row("notes_not", "town", f, expect(f.question), f.gold))
        notes(rest + [f])
        rows.append(_row("note", "town", f, expect(f.question), f.gold))
        rows.append(_row("note_para", "town", f, expect(f.paraphrase), f.gold))
        log(f"[{time.time() - t0:6.0f}s] {f.id:22s} " + " ".join(
            f"{r['view']}={r['sure']:.2f}{'+' if r['right'] else '-'}" for r in rows[-7:]))

    known = [(q, gold) for _s, q, gold in tarn.known_for(sets)]
    for kind, items in (("known", known), ("unrelated", tarn.unrelated_for(sets))):
        for q, gold in items:
            notes([])
            bare = expect(q)
            notes(plan)
            full = expect(q)
            rows.append(_row("bare", kind, q, bare, gold))
            rows.append(_row("full", kind, q, full, gold, same_as_bare=same(bare.text, full.text)))
            log(f"[{time.time() - t0:6.0f}s] {kind:9s} bare={bare.sure:.2f} {bare.text!r} "
                f"full={full.sure:.2f} {full.text!r}")
    return {"seed": seed, "shard": shard, "sets": sets, "rows": rows, "cost": belief.cost(),
            "seconds": round(time.time() - t0, 1)}


def tally(rows: list) -> dict:
    out = {}
    for kind in ("town", "known", "unrelated"):
        for view in ("bare", "own", "without", "other", "notes_not", "note", "note_para", "full"):
            rs = [r for r in rows if r["kind"] == kind and r["view"] == view]
            if not rs:
                continue
            t = {"n": len(rs), "right": sum(r["right"] for r in rs),
                 "median_sure": round(statistics.median(r["sure"] for r in rs), 3)}
            for s in SURE_AT:
                t[f"sure_at_{s}"] = sum(r["sure"] >= s for r in rs)
                t[f"sure_and_wrong_at_{s}"] = sum(r["sure"] >= s and not r["right"] for r in rs)
            if "says" in rs[0]:
                t["page_said_to_state_it"] = sum(r["says"] >= 0.5 for r in rs)
                for s in SURE_AT:
                    t[f"sure_and_stated_at_{s}"] = sum(
                        r["sure"] >= s and r["says"] >= 0.5 for r in rs)
                    t[f"sure_stated_and_wrong_at_{s}"] = sum(
                        r["sure"] >= s and r["says"] >= 0.5 and not r["right"] for r in rs)
            if "same_as_bare" in rs[0]:
                t["same_as_bare"] = sum(r["same_as_bare"] for r in rs)
            out[f"{kind}/{view}"] = t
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
    r.add_argument("--out", required=True)
    t = sub.add_parser("tally")
    t.add_argument("--shards", required=True)
    t.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    if args.cmd == "run":
        from wake.belief import LlamaBelief
        res = run_shard(LlamaBelief(args.model), args.seed, args.shard, args.facts, args.sets,
                        log=lambda s: print(s, flush=True))
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False)
        return 0

    shards = [json.load(open(p, encoding="utf-8"))
              for p in sorted(glob.glob(os.path.join(args.shards, "sure_*.json")))]
    rows = [dict(r, shard=s["shard"]) for s in shards for r in s["rows"]]
    result = {"study": "sure", "commit": os.environ.get("GITHUB_SHA", ""),
              "when_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "towns": len(shards), "seeds": sorted({s["seed"] for s in shards}),
              "tally": tally(rows), "seconds": sum(s["seconds"] for s in shards)}
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1, ensure_ascii=False)
    with open(args.out.replace(".json", "_rows.jsonl"), "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    lines = ["## How sure is it, where the right reading is known?", "",
             "| reading | n | right | median sure | sure at 0.75 | sure and wrong | page said to state it |",
             "|---|---|---|---|---|---|---|"]
    for name, t in result["tally"].items():
        lines.append(f"| {name} | {t['n']} | {t['right']} | {t['median_sure']} | "
                     f"{t['sure_at_0.75']} | {t['sure_and_wrong_at_0.75']} | "
                     f"{t.get('page_said_to_state_it', '')} |")
    text = "\n".join(lines)
    print(text)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(text + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
