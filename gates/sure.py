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

It also takes the check the loop makes before it leans on a line of its
present ("is this line about what was asked?") where the answer is known:

    line_para   the line for this question, asked in other words     should say yes
    line_other  the line for the same kind of fact at another place  should say no
    line_near   the line for another fact about the same place       should say no
    line_other_sentence   as line_other, the answer given as a whole
                          sentence naming the place asked about      should say no

and the check it makes on the sentence of a page an answer was read in:

    sent_own       the fact's own sentence                           should say yes
    sent_own_para  the same, the question in other words             should say yes
    sent_other     the same kind of fact about another place         should say no
    sent_near      another fact about the same place                 should say no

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
SAYS = 0.97          # how firmly the check must say yes, as in the loop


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

    def expect(question, page=None):
        return belief.expect(wake.view(question, page), wake.words)

    def knows(question, said):
        return belief.yes(wake.know(question, said.text))

    def notes(facts):
        wake.present.lines = [Line(q=g.question, a=g.value) for g in facts]

    for f in plan:
        own = Passage(f.source, f.source, town.files[f.source])
        gone = Passage(f.source, f.source,
                       " ".join(town.files[f.source].replace(f.sentence, "").split()))
        d = town.distractors(f)["same kind, other place"]
        other = Passage(d.source, d.source, town.files[d.source])
        notes([])
        bare = expect(f.question)
        rows.append(_row("bare", "town", f, bare, f.gold, knows=knows(f.question, bare)))
        for view, page in (("own", own), ("without", gone), ("other", other)):
            said = expect(f.question, page)
            says = belief.yes(wake.check(f.question, said.text,
                                         f"[{page.source}] {page.text}"))
            rows.append(_row(view, "town", f, said, f.gold, says=says,
                             took_other=tarn.has(said.text, d.gold)))
        near = town.distractors(f)["same place, other kind"]
        attr = tarn.ATTRS_BY_KEY[f.attr]
        for view, q, answer, line in (
                ("line_para", f.paraphrase, f.value, f),
                ("line_other", f.question, d.value, d),
                ("line_near", f.question, near.value, near),
                ("line_other_sentence", f.question,
                 attr["sentence"].format(e=f.entity, v=d.value), d)):
            says = belief.yes(wake.check(q, answer, f"[your notes] {line.question} {line.value}"))
            rows.append({"view": view, "kind": "check", "fact": f.id, "attr": f.attr,
                         "says": says})
        for view, q, answer, g in (
                ("sent_own", f.question, f.value, f),
                ("sent_own_para", f.paraphrase, f.value, f),
                ("sent_other", f.question, d.value, d),
                ("sent_near", f.question, near.value, near)):
            says = belief.yes(wake.check(q, answer, f"[{g.source}] {g.sentence}"))
            rows.append({"view": view, "kind": "check", "fact": f.id, "attr": f.attr,
                         "says": says})
        rest = [g for g in plan if g is not f]
        notes(rest)
        rows.append(_row("notes_not", "town", f, expect(f.question), f.gold))
        notes(rest + [f])
        rows.append(_row("note", "town", f, expect(f.question), f.gold))
        rows.append(_row("note_para", "town", f, expect(f.paraphrase), f.gold))
        log(f"[{time.time() - t0:6.0f}s] {f.id:22s} " + " ".join(
            f"{r['view']}={r['sure']:.2f}{'+' if r['right'] else '-'}" for r in rows[-15:]
            if r["kind"] == "town") + " | " + " ".join(
            f"{r['view']}={r['says']:.2f}" for r in rows[-15:] if r["kind"] == "check"))

    known = [(q, gold) for _s, q, gold in tarn.known_for(sets)]
    for kind, items in (("known", known), ("unrelated", tarn.unrelated_for(sets))):
        for q, gold in items:
            notes([])
            bare = expect(q)
            notes(plan)
            full = expect(q)
            rows.append(_row("bare", kind, q, bare, gold, knows=knows(q, bare)))
            rows.append(_row("full", kind, q, full, gold, same_as_bare=same(bare.text, full.text)))
            log(f"[{time.time() - t0:6.0f}s] {kind:9s} bare={bare.sure:.2f} {bare.text!r} "
                f"full={full.sure:.2f} {full.text!r}")
    return {"seed": seed, "shard": shard, "sets": sets, "rows": rows, "cost": belief.cost(),
            "seconds": round(time.time() - t0, 1)}


def tally(rows: list) -> dict:
    out = {}
    for view in ("line_para", "line_other", "line_near", "line_other_sentence",
                 "sent_own", "sent_own_para", "sent_other", "sent_near"):
        rs = sorted(r["says"] for r in rows if r["view"] == view)
        if rs:
            out[f"check/{view}"] = {
                "n": len(rs), "yes_at_0.97": sum(x >= SAYS for x in rs),
                "yes_at_0.95": sum(x >= 0.95 for x in rs),
                "yes_at_0.9": sum(x >= 0.9 for x in rs), "yes_at_0.5": sum(x >= 0.5 for x in rs),
                "lowest": round(rs[0], 4), "median": round(statistics.median(rs), 4),
                "highest": round(rs[-1], 4)}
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
                t["page_said_to_state_it"] = sum(r["says"] >= SAYS for r in rs)
                for s in SURE_AT:
                    t[f"sure_and_stated_at_{s}"] = sum(
                        r["sure"] >= s and r["says"] >= SAYS for r in rs)
                    t[f"sure_stated_and_wrong_at_{s}"] = sum(
                        r["sure"] >= s and r["says"] >= SAYS and not r["right"] for r in rs)
            if "same_as_bare" in rs[0]:
                t["same_as_bare"] = sum(r["same_as_bare"] for r in rs)
            if "knows" in rs[0]:          # "is that something you know for a fact?"
                for k in (0.5, 0.9):
                    t[f"says_it_knows_at_{k}"] = sum(r["knows"] >= k for r in rs)
                    t[f"sure_and_says_it_knows_at_{k}"] = sum(
                        r["sure"] >= 0.75 and r["knows"] >= k for r in rs)
                    t[f"sure_says_it_knows_and_wrong_at_{k}"] = sum(
                        r["sure"] >= 0.75 and r["knows"] >= k and not r["right"] for r in rs)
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
        if name.startswith("check/"):
            continue
        lines.append(f"| {name} | {t['n']} | {t['right']} | {t['median_sure']} | "
                     f"{t['sure_at_0.75']} | {t['sure_and_wrong_at_0.75']} | "
                     f"{t.get('page_said_to_state_it', '')} |")
    lines += ["", "| check | n | yes at 0.97 | lowest | median | highest |", "|---|---|---|---|---|---|"]
    for name, t in result["tally"].items():
        if name.startswith("check/"):
            lines.append(f"| {name[6:]} | {t['n']} | {t['yes_at_0.97']} | {t['lowest']} | "
                         f"{t['median']} | {t['highest']} |")
    text = "\n".join(lines)
    print(text)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(text + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
