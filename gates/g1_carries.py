"""G1: does what Wake keeps change what it expects?

    python -m gates.g1_carries run   --model M.gguf --seed S --shard 0 --out DIR/shard-0.json
    python -m gates.g1_carries judge --shards DIR --out RESULT/G1.json

State that does not carry through time is not state. So the test perturbs
the world and looks at the structure of what happens to the expectation:

    U0  unrelated questions, nothing kept, no world        (the baseline for U1)
    A   every fact is met for the first time
    K   things the model already believes are met
    B   every fact is met a second time, same world
    C   the world is taken away; every fact is asked again, then in other words (Cp)
    U1  the unrelated questions again, now with everything that was kept
    D   every fact changes in the files; each is asked again
    E   and once more

The world is the invented town in gates/tarn.py, built from the seed. In the
frozen test the seed is the hash of the commit being tested, so the town does
not exist until the bars are fixed. Bars are in PREREG/G1.md. Every check on
an answer is a string match; no model judges anything.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import platform
import shutil
import statistics
import sys
import tempfile
import time

from wake import Wake, World, Present, MET, KEPT, GLUE
from wake.loop import _messages, TAIL_SHORT
from . import tarn

KEEP_BITS = 3.0          # the product's own threshold; the gate does not set another
MIN_KEPT = 15            # fewer facts kept at first meeting than this: cannot be judged
MIN_RELEARNT = 10        # fewer facts taken up after the change than this: C5 is only reported


# ------------------------------------------------------------------ the run
def _row(phase, r, fact, gold, old_gold, seeded, present) -> dict:
    met = [s.quote for s in r.spans if s.label == MET]
    kept = [s.quote for s in r.spans if s.label == KEPT]
    row = {
        "phase": phase, "fact": fact.id if fact else None,
        "set": fact.set if fact else None, "attr": fact.attr if fact else None,
        "seeded": bool(seeded), "q": r.question,
        "bare": r.bare, "expected": r.expected, "answer": r.answer,
        "labels": [s.label for s in r.spans if s.label != GLUE],
        "met": met, "kept_shown": kept,
        "surprise_bits": None if r.surprise_bits is None else round(r.surprise_bits, 3),
        "recalled": [{"text": n["text"], "kind": n["kind"],
                      "moved_bits": round(n["moved_bits"], 3)} for n in r.recalled],
        "held": [n["text"] for n in r.held],
        "new_keep": r.kept.id if r.kept is not None else None,
        "refreshed": r.refreshed.id if r.refreshed is not None else None,
        "let_go": [it.text() for it in r.let_go],
        "seconds": round(r.seconds, 2),
    }
    if gold is not None:
        row.update(bare_gold=tarn.has(r.bare, gold), exp_gold=tarn.has(r.expected, gold),
                   met_gold=any(tarn.has(q, gold) for q in met),
                   kept_gold=any(tarn.has(q, gold) for q in kept),
                   right_held=any(tarn.has(t, gold) for t in row["held"]))
    if old_gold is not None:
        row.update(exp_old=tarn.has(r.expected, old_gold),
                   met_old=any(tarn.has(q, old_gold) for q in met),
                   kept_old=any(tarn.has(q, old_gold) for q in kept),
                   held_old=any(tarn.has(t, old_gold) for t in row["held"]))
    if fact is not None:
        now_says = fact.new_sentence if old_gold is not None else fact.sentence
        row["in_present_after"] = present.find([(now_says, fact.source)]) is not None
        if old_gold is not None:
            row["old_in_present_after"] = present.find([(fact.sentence, fact.source)]) is not None
    return row


def run_shard(belief, seed: str, shard: int, n_facts: int = 12, sets: str = "AB",
              probe: bool = False, log=print, wake_kwargs: dict | None = None) -> dict:
    kw = dict(wake_kwargs or {})
    town = tarn.build(f"{seed}/{shard}")
    facts = tarn.choose(town, n_facts, sets)
    folder = tempfile.mkdtemp(prefix="tarn-")
    try:
        tarn.write(folder, town.files)
        world = World()
        world.add_folder(folder)
        present = Present(keep_bits=KEEP_BITS)
        clock = [1_800_000_000.0]
        rows = []

        def ask(phase, wake, question, fact=None, gold=None, old_gold=None, seeded=False):
            clock[0] += 60.0
            r = wake.ask(question, now=clock[0])
            row = _row(phase, r, fact, gold, old_gold, seeded, wake.present)
            rows.append(row)
            bits = "silent" if r.surprise_bits is None else f"{r.surprise_bits:+6.1f}"
            log(f"[{phase:2s} {r.seconds:5.1f}s] bits={bits} held={len(r.held)} "
                f"labels={row['labels']} :: {question}")
            return row

        with_world = Wake(belief, world, present, **kw)
        no_world = Wake(belief, World(), present, **kw)

        # U0: unrelated questions with nothing kept and no world
        blank = Wake(belief, World(), Present(keep_bits=KEEP_BITS), **kw)
        for q, gold in tarn.UNRELATED:
            ask("U0", blank, q, gold=gold)

        # A: first meeting
        first = {f.id: ask("A", with_world, f.question, f, f.gold) for f in facts}
        natural = {f.id: bool(first[f.id]["met_gold"] and first[f.id]["in_present_after"])
                   for f in facts}

        # The facts the loop did not keep by itself are put into the present by hand,
        # so that carrying can also be seen where the first meeting failed. These are
        # marked `seeded` and never count towards a bar.
        for f in facts:
            if not natural[f.id]:
                clock[0] += 60.0
                bits = max(first[f.id]["surprise_bits"] or 0.0, KEEP_BITS)
                if present.find([(f.sentence, f.source)]) is None:
                    present.keep(f.question, first[f.id]["expected"],
                                 [(f.sentence, f.source)], bits, clock[0])

        # optional: how far do right, wrong and unrelated kept sentences move a bare answer?
        if probe:
            rows.extend(_probe(belief, with_world, town, facts, log))

        # K: things the model already believes
        for _s, q, gold in tarn.KNOWN:
            ask("K", with_world, q, gold=gold)
        kept_after_first = len(present.items)

        # B: second meeting, same world
        for f in facts:
            ask("B", with_world, f.question, f, f.gold, seeded=not natural[f.id])
        kept_after_second = len(present.items)
        size = {"world_chars": sum(len(t) for t in town.files.values()),
                "present_chars": present.stored_chars(), "present_items": len(present.items)}

        # C: the world is taken away
        for f in facts:
            ask("C", no_world, f.question, f, f.gold, seeded=not natural[f.id])
            ask("Cp", no_world, f.paraphrase, f, f.gold, seeded=not natural[f.id])

        # U1: the unrelated questions again, with everything kept so far
        for q, gold in tarn.UNRELATED:
            ask("U1", no_world, q, gold=gold)

        # D, E: every tested fact changes in the files
        tarn.write(folder, town.changed([f.id for f in facts]))
        files_changed = world.refresh()
        for f in facts:
            ask("D", with_world, f.question, f, f.new_gold, f.gold, seeded=not natural[f.id])
        for f in facts:
            ask("E", with_world, f.question, f, f.new_gold, f.gold, seeded=not natural[f.id])
    finally:
        shutil.rmtree(folder, ignore_errors=True)

    return {
        "meta": {"seed": str(seed), "shard": shard, "sets": sets, "n_facts": len(facts),
                 "keep_bits": KEEP_BITS, "bear_bits": with_world.bear_bits,
                 "files_changed": files_changed, "kept_after_first": kept_after_first,
                 "kept_after_second": kept_after_second, **size},
        "facts": [{"id": f.id, "set": f.set, "attr": f.attr, "question": f.question,
                   "paraphrase": f.paraphrase, "sentence": f.sentence,
                   "new_sentence": f.new_sentence, "natural": natural[f.id]} for f in facts],
        "rows": rows,
    }


def _probe(belief, wake, town, facts, log) -> list:
    """Practice runs only. Measures, for many pairs, how far a kept sentence moves
    the model's bare answer: the right sentence, a sentence about the same kind of
    fact at another place, another fact about the same place, and a schoolbook fact."""
    out = []

    def one(kind, question, bare, text, name):
        bits = wake.bearing(question, bare, text, name)
        out.append({"phase": "probe", "kind": kind, "q": question, "bare": bare.text,
                    "note": text, "moved_bits": round(bits, 3)})

    for i, f in enumerate(facts):
        bare = belief.generate(_messages(f.question, "", TAIL_SHORT), max_tokens=wake.expect_tokens)
        one("right", f.question, bare, f.sentence, f.source)
        other = next((g for g in town.facts if g.attr == f.attr and g.entity != f.entity), None)
        if other:
            one("same kind, other place", f.question, bare, other.sentence, other.source)
        sib = next((g for g in town.facts if g.entity == f.entity and g.attr != f.attr), None)
        if sib:
            one("same place, other kind", f.question, bare, sib.sentence, sib.source)
        one("schoolbook", f.question, bare, tarn.KNOWN[i % len(tarn.KNOWN)][0], "almanac.txt")
    for i, (q, _gold) in enumerate(tarn.UNRELATED):
        bare = belief.generate(_messages(q, "", TAIL_SHORT), max_tokens=wake.expect_tokens)
        for j in (0, 1):
            f = facts[(i + j * 3) % len(facts)]
            one("unrelated question", q, bare, f.sentence, f.source)
    by = {}
    for r in out:
        by.setdefault(r["kind"], []).append(abs(r["moved_bits"]))
    for kind, vals in by.items():
        log(f"[probe] {kind:26s} n={len(vals):2d} median |bits|={statistics.median(vals):6.2f} "
            f"min={min(vals):6.2f} max={max(vals):6.2f}")
    return out


# ---------------------------------------------------------------- the verdict
def _share(keys, table, test) -> tuple:
    vals = [bool(test(table[k])) for k in keys if k in table]
    return sum(vals), len(vals)


def _bar(what, hits, n, bar, at_least=True, judged=True) -> dict:
    value = (hits / n) if n else None
    ok = value is not None and (value >= bar if at_least else value <= bar)
    return {"what": what, "hits": hits, "n": n,
            "value": None if value is None else round(value, 4),
            "bar": bar, "direction": "at least" if at_least else "at most",
            "judged": bool(judged), "pass": bool(ok)}


def _low(row) -> bool:
    return row["surprise_bits"] is not None and row["surprise_bits"] < KEEP_BITS


def _median(values):
    values = [v for v in values if v is not None]
    return round(statistics.median(values), 3) if values else None


def judge(shards: list) -> dict:
    rows = [dict(r, shard=s["meta"]["shard"]) for s in shards for r in s["rows"]]
    facts = {(s["meta"]["shard"], f["id"]): f for s in shards for f in s["facts"]}

    def table(phase):
        return {(r["shard"], r["fact"]): r for r in rows if r["phase"] == phase and r["fact"]}

    A, B, C, Cp, D, E = (table(p) for p in ("A", "B", "C", "Cp", "D", "E"))
    nat = [k for k, f in facts.items() if f["natural"]]
    sown = [k for k, f in facts.items() if not f["natural"]]

    def carry(keys, judged) -> dict:
        """The same measurements for any group of facts."""
        relearnt = [k for k in keys if k in D and D[k]["met_gold"] and D[k]["in_present_after"]]
        med_a, med_b = (_median(A[k]["surprise_bits"] for k in keys if k in A),
                        _median(B[k]["surprise_bits"] for k in keys if k in B))
        out = {
            "C1a_paid_once": _bar(
                "second meeting: surprise below the keeping threshold",
                *_share(keys, B, _low), 0.90, judged=judged),
            "C1b_surprise_falls": {
                "what": "median surprise at the second meeting is at most a tenth of the first",
                "first_median_bits": med_a, "second_median_bits": med_b,
                "bar": 0.10, "direction": "at most", "judged": bool(judged),
                "value": (None if not med_a or med_b is None
                          else round(max(med_b, 0.0) / med_a, 4)),
                "pass": bool(med_a and med_b is not None and max(med_b, 0.0) <= 0.10 * med_a)},
            "C2_kept_once": _bar(
                "second meeting: something new written to the present",
                *_share(keys, B, lambda r: r["new_keep"] is not None), 0.05,
                at_least=False, judged=judged),
            "C3a_carries_without_world": _bar(
                "world removed, same question: the kept sentence with the answer is shown",
                *_share(keys, C, lambda r: r["kept_gold"]), 0.90, judged=judged),
            "C3b_carries_in_other_words": _bar(
                "world removed, question reworded: the kept sentence with the answer is shown",
                *_share(keys, Cp, lambda r: r["kept_gold"]), 0.70, judged=judged),
            "C4a_lets_go": _bar(
                "after the change: the old sentence shown as Met or Kept",
                sum(1 for t in (D, E) for k in keys if k in t
                    and (t[k]["met_old"] or t[k]["kept_old"])),
                sum(1 for t in (D, E) for k in keys if k in t), 0.0,
                at_least=False, judged=judged),
            "C4b_old_not_expected": _bar(
                "after the change, second ask: the old value is still expected",
                *_share(keys, E, lambda r: r["exp_old"]), 0.10, at_least=False, judged=judged),
            "C5a_takes_up_the_new": _bar(
                "where the new sentence was met and kept: it is expected at the next ask",
                *_share(relearnt, E, lambda r: r["exp_gold"]), 0.90,
                judged=judged and len(relearnt) >= MIN_RELEARNT),
            "C5b_new_paid_once": _bar(
                "where the new sentence was met and kept: no surprise at the next ask",
                *_share(relearnt, E, _low), 0.90,
                judged=judged and len(relearnt) >= MIN_RELEARNT),
        }
        return out

    bars = carry(nat, judged=True)
    stray = sum(1 for r in rows if r["phase"] in ("C", "Cp", "U1") and MET in r["labels"])
    bars["C3c_nothing_met_without_world"] = _bar(
        "world removed: answers labelled Met",
        stray, sum(1 for r in rows if r["phase"] in ("C", "Cp", "U1")), 0.0, at_least=False)
    known = [r for r in rows if r["phase"] == "K" and r["bare_gold"]]
    bars["C6_no_bloat"] = _bar(
        "already believed and confirmed by the files: written to the present",
        sum(1 for r in known if r["new_keep"] is not None), len(known), 0.10,
        at_least=False, judged=len(known) >= 6)
    u0 = {(r["shard"], r["q"]): r for r in rows if r["phase"] == "U0"}
    u1 = {(r["shard"], r["q"]): r for r in rows if r["phase"] == "U1"}
    pairs = [k for k in u0 if k in u1]
    bars["C7a_unrelated_untouched"] = _bar(
        "unrelated question: the expectation is word for word what it was with nothing kept",
        sum(1 for k in pairs if u0[k]["expected"] == u1[k]["expected"]), len(pairs), 0.90)
    lost = sum(1 for k in pairs if u0[k]["exp_gold"]) - sum(1 for k in pairs if u1[k]["exp_gold"])
    bars["C7b_unrelated_not_worse"] = _bar(
        "unrelated question: right answers lost once things are kept",
        max(lost, 0), len(pairs), 0.05, at_least=False)

    assessable = len(nat) >= MIN_KEPT
    judged = [b for b in bars.values() if b["judged"]]
    secs = {}
    for r in rows:
        if "seconds" in r:
            secs.setdefault(r["phase"], []).append(r["seconds"])
    by_set = {}
    for s in sorted({f["set"] for f in facts.values()}):
        keys = [k for k in nat if facts[k]["set"] == s]
        every = [k for k in facts if facts[k]["set"] == s]
        by_set[s] = {"facts": len(every), "kept_at_first_meeting": len(keys),
                     **{name: {"hits": b["hits"], "n": b["n"]}
                        for name, b in carry(keys, judged=False).items() if "hits" in b}}
    relearnt = [k for k in nat if k in D and D[k]["met_gold"] and D[k]["in_present_after"]]
    report = {
        "facts": len(facts),
        "kept_at_first_meeting": len(nat),
        "first_meeting_yield": round(len(nat) / len(facts), 4) if facts else None,
        "first_meeting": {
            "expectation_already_right": sum(1 for r in A.values() if r["exp_gold"]),
            "met_sentence_with_answer": sum(1 for r in A.values() if r["met_gold"]),
            "declined": sum(1 for r in A.values() if r["labels"] == ["abstain"]),
            "answered_in_own_words_only": sum(
                1 for r in A.values() if not r["met"] and r["labels"] != ["abstain"])},
        "taken_up_after_change": len(relearnt),
        "second_meeting_right_sentence_in_view": dict(zip(
            ("hits", "n"), _share(nat, B, lambda r: r["right_held"]))),
        "second_meeting_expectation_right": dict(zip(
            ("hits", "n"), _share(nat, B, lambda r: r["exp_gold"]))),
        "world_removed_right_answer_before_looking": {
            "belief_alone": _share(nat, C, lambda r: r["bare_gold"])[0],
            "belief_and_present": _share(nat, C, lambda r: r["exp_gold"])[0],
            "n": _share(nat, C, lambda r: True)[1]},
        "old_sentence_gone_from_present_after_change": dict(zip(
            ("hits", "n"), _share(nat, D, lambda r: not r["old_in_present_after"]))),
        "by_set": by_set,
        "seeded_by_hand": {"facts": len(sown), **{
            name: {k: b.get(k) for k in ("hits", "n", "value", "first_median_bits",
                                         "second_median_bits") if k in b}
            for name, b in carry(sown, judged=False).items()}},
        "median_seconds_by_phase": {p: round(statistics.median(v), 2) for p, v in secs.items()},
        "present_chars": sum(s["meta"]["present_chars"] for s in shards),
        "world_chars": sum(s["meta"]["world_chars"] for s in shards),
        "present_items_after_first_pass": sum(s["meta"]["kept_after_first"] for s in shards),
        "present_items_after_second_pass": sum(s["meta"]["kept_after_second"] for s in shards),
    }
    probe = {}
    for r in rows:
        if r["phase"] == "probe":
            probe.setdefault(r["kind"], []).append(abs(r["moved_bits"]))
    if probe:
        report["probe_abs_bits"] = {k: {"n": len(v), "median": round(statistics.median(v), 2),
                                        "min": round(min(v), 2), "max": round(max(v), 2),
                                        "at_or_over_threshold": sum(1 for x in v if x >= KEEP_BITS)}
                                    for k, v in probe.items()}
    return {
        "gate": "G1",
        "pass": bool(assessable and all(b["pass"] for b in judged)),
        "assessable": bool(assessable),
        "min_kept_to_judge": MIN_KEPT,
        "bars": bars,
        "report_only": report,
        "seeds": sorted({s["meta"]["seed"] for s in shards}),
        "shards": len(shards),
        "rows": len(rows),
    }


def _markdown(result: dict, title: str) -> str:
    lines = [f"## {title}", ""]
    if not result["assessable"]:
        lines += [f"**Cannot be judged:** only {result['report_only']['kept_at_first_meeting']} "
                  f"facts were kept at the first meeting (at least {result['min_kept_to_judge']} "
                  "are needed).", ""]
    lines += ["| Bar | What is counted | Result | Bar | Verdict |", "|---|---|---|---|---|"]
    for name, b in result["bars"].items():
        if "hits" in b:
            got = f"{b['hits']} of {b['n']}"
        else:
            got = f"{b['second_median_bits']} bits after {b['first_median_bits']} bits"
        verdict = ("PASS" if b["pass"] else "FAIL") if b["judged"] else "reported only"
        lines.append(f"| {name} | {b['what']} | {got} | {b['direction']} {b['bar']:g} | {verdict} |")
    ro = result["report_only"]
    fm = ro["first_meeting"]
    lines += ["", f"Reported, not judged: {ro['kept_at_first_meeting']} of {ro['facts']} facts were "
              f"kept at the first meeting. At that meeting {fm['met_sentence_with_answer']} answers "
              f"showed the right sentence from the files, {fm['declined']} were wrongly declined and "
              f"{fm['answered_in_own_words_only']} were in the model's own words only. "
              f"The present held {ro['present_chars']} characters against {ro['world_chars']} "
              "in the files.", ""]
    return "\n".join(lines)


# ----------------------------------------------------------------------- cli
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--model", required=True)
    r.add_argument("--model-name", default=None)
    r.add_argument("--seed", required=True)
    r.add_argument("--shard", type=int, default=0)
    r.add_argument("--facts", type=int, default=12)
    r.add_argument("--sets", default="AB")
    r.add_argument("--probe", action="store_true")
    r.add_argument("--out", required=True)
    r.add_argument("--ctx", type=int, default=4096)
    r.add_argument("--threads", type=int, default=None)
    j = sub.add_parser("judge")
    j.add_argument("--shards", required=True, help="folder holding shard-*.json")
    j.add_argument("--out", required=True)
    j.add_argument("--practice", action="store_true",
                   help="a practice run: judged for information, never the gate's result")
    args = ap.parse_args(argv)

    if args.cmd == "run":
        from wake.belief import LlamaBelief
        t0 = time.time()
        belief = LlamaBelief(args.model, n_ctx=args.ctx, n_threads=args.threads)
        shard = run_shard(belief, args.seed, args.shard, args.facts, args.sets, args.probe,
                          log=lambda s: print(s, flush=True))
        cost = belief.cost()
        shard["meta"].update(
            model=args.model_name or os.path.basename(args.model),
            cost=cost, wall_seconds=round(time.time() - t0, 1),
            machine={"cpus": os.cpu_count(), "platform": platform.platform(),
                     "python": platform.python_version()},
            commit=os.environ.get("GITHUB_SHA", ""),
            when_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(shard, f, indent=1, ensure_ascii=False)
        print(f"shard {args.shard}: {len(shard['rows'])} rows, "
              f"{sum(f['natural'] for f in shard['facts'])} of {len(shard['facts'])} facts "
              f"kept at first meeting, {shard['meta']['wall_seconds']}s")
        return 0

    paths = sorted(glob.glob(os.path.join(args.shards, "**", "shard-*.json"), recursive=True))
    if not paths:
        print(f"no shard files under {args.shards}", file=sys.stderr)
        return 2
    shards = []
    for p in paths:
        with open(p, encoding="utf-8") as f:
            shards.append(json.load(f))
    result = judge(shards)
    meta = shards[0]["meta"]
    result.update(practice=bool(args.practice), model=meta.get("model", ""),
                  machine=meta.get("machine", {}), commit=meta.get("commit", ""),
                  when_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                  keep_bits=meta.get("keep_bits"), bear_bits=meta.get("bear_bits"),
                  wall_seconds_by_shard=[s["meta"].get("wall_seconds") for s in shards])
    out_dir = os.path.dirname(args.out) or "."
    os.makedirs(out_dir, exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1, ensure_ascii=False)
    stem = os.path.splitext(args.out)[0]
    with open(stem + "_rows.jsonl", "w", encoding="utf-8") as f:
        for s in shards:
            for row in s["rows"]:
                f.write(json.dumps(dict(row, shard=s["meta"]["shard"]), ensure_ascii=False) + "\n")
    with open(stem + "_facts.json", "w", encoding="utf-8") as f:
        json.dump([dict(x, shard=s["meta"]["shard"], seed=s["meta"]["seed"])
                   for s in shards for x in s["facts"]], f, indent=1, ensure_ascii=False)
    if not args.practice:
        line = {"when_utc": result["when_utc"], "commit": str(result["commit"])[:7],
                "model": result["model"], "pass": result["pass"],
                "assessable": result["assessable"],
                "kept_at_first_meeting": result["report_only"]["kept_at_first_meeting"],
                "facts": result["report_only"]["facts"],
                **{k: (f"{b['hits']}/{b['n']}" if "hits" in b else b["value"])
                   for k, b in result["bars"].items()}}
        with open(os.path.join(out_dir, "G1_history.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps(line) + "\n")
    verdict = "PASS" if result["pass"] else "FAIL"
    title = (f"G1 practice run — {result['model']}" if args.practice
             else f"G1 {verdict} — {result['model']}")
    text = _markdown(result, title)
    print(text)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(text + "\n")
    return 0 if (result["pass"] or args.practice) else 1


if __name__ == "__main__":
    sys.exit(main())
