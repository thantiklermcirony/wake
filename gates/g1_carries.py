"""G1: does what Wake keeps change what it expects, and only as it should?

    python -m gates.g1_carries run   --model M.gguf --seed S --shard 0 --out DIR/shard-0.json
    python -m gates.g1_carries judge --shards DIR --out RESULT/G1.json

State that does not carry through time is not state. So the test perturbs
the world and looks at the structure of what happens to the expectation.
Three different things are measured and scored apart:

    surprise    did the world move the expectation?
    relevance   does a sentence speak to a question?
    warrant     is what is shown backed by a standing source that speaks to it?

One town, in order:

    U0  unrelated questions, nothing kept, no world        (the baseline for U1)
    A   every fact is met for the first time
    R   relevance is measured: each fact's own sentence against its question
        and its reworded question, the two sentences most easily mistaken for
        it, and town sentences against unrelated questions
    K   things the model already believes are met          (towns 0 and 1 only)
    B   every fact is met a second time, same world
    C   the world is taken away; every fact is asked again, then reworded (Cp)
    U1  the unrelated questions again, with everything kept (towns 0 and 1 only)
    --  the files change: each fact gets its planned change (gates/tarn.py)
    D   every fact is asked again: the meeting with the changed world
    E   and once more

Every prediction is put on record before the world is consulted for that
question. Every bar has a fixed denominator, set before the change happens.
A bar whose denominator is too small to score is UNRESOLVED, and so is the
gate. Every check on an answer is a string match; no model judges anything.

In the frozen test the seed is the hash of the commit being tested, so the
towns do not exist until the bars are fixed. Bars are in PREREG/G1.md.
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
from wake.labels import match_key
from . import tarn

KEEP_BITS = 3.0          # the product's own thresholds; the gate does not set others
PASS, FAIL, UNRESOLVED = "PASS", "FAIL", "UNRESOLVED"

# The fewest cases a bar may be scored on. Below this it is UNRESOLVED.
NEED = {"kept": 15, "value": 10, "reworded": 8, "one_source": 5, "retracted": 5, "none": 3,
        "known": 6, "unrelated": 10, "facts": 20}
CHANGE_EVENTS = ("value_changed", "support_changed", "source_retracted", "retracted")


# ------------------------------------------------------------------ the run
def _same(a: str, b: str) -> bool:
    return bool(a) and bool(b) and match_key(a) == match_key(b)


def _holds(present, sentence: str):
    """The sources backing this sentence in the present, or None if it is not held."""
    for it in present.items:
        if any(_same(m["quote"], sentence) for m in it.met):
            return sorted(m["source"] for m in it.met if _same(m["quote"], sentence))
    return None


def _row(phase, r, fact, gold, logged_first, present, town=None) -> dict:
    met = [(s.quote, r.sources[s.sources[0]]["name"]) for s in r.spans if s.label == MET]
    kept = [(s.quote, r.sources[s.sources[0]]["name"]) for s in r.spans if s.label == KEPT]
    supports = r.warrant.get("supports", [])
    row = {
        "phase": phase, "fact": fact.id if fact else None,
        "set": fact.set if fact else None, "attr": fact.attr if fact else None,
        "change": fact.change if fact else None, "q": r.question,
        "bare": r.bare, "prediction": r.expected, "answer": r.answer,
        "prediction_logged_first": bool(logged_first),
        "world_touches_before_prediction": r.world_touches_before_prediction,
        "labels": [s.label for s in r.spans if s.label != GLUE],
        "met": [q for q, _ in met], "kept_shown": [q for q, _ in kept],
        "surprise_bits": None if r.surprise_bits is None else round(r.surprise_bits, 3),
        "recalled": [{"text": n["text"], "kind": n["kind"],
                      "relevance_bits": round(n["relevance_bits"], 3)} for n in r.recalled],
        "held": [n["text"] for n in r.held],
        "events": [{k: v for k, v in e.items() if k != "item"} for e in r.events],
        "warranted": bool(r.warrant.get("warranted")),
        "independent_sources": r.warrant.get("independent_sources", 0),
        "supports": [{"quote": x["quote"], "label": x["label"], "sources": x["sources"],
                      "relevance_bits": x["relevance_bits"], "on_point": x["on_point"]}
                     for x in supports],
        "new_keep": r.kept.id if r.kept is not None else None,
        "refreshed": r.refreshed.id if r.refreshed is not None else None,
        "let_go": [it.text() for it in r.let_go],
        "files_changed": r.files_changed,
        "seconds": round(r.seconds, 2),
    }
    if gold is not None:
        row.update(bare_gold=tarn.has(r.bare, gold), pred_gold=tarn.has(r.expected, gold),
                   met_gold=any(tarn.has(q, gold) for q, _ in met),
                   kept_gold=any(tarn.has(q, gold) for q, _ in kept))
    if fact is not None:
        changed = phase in ("D", "E")
        after = town.after(fact) if changed else {"sentence": fact.sentence, "gold": fact.gold}
        shown = [q for q, _ in met + kept]
        row.update(
            # against the value the fact had before any change
            pred_old=tarn.has(r.expected, fact.gold),
            shown_old=any(_same(q, fact.sentence) for q in shown),
            old_sources=_holds(present, fact.sentence),
            # against what the files say now (None when they now say nothing)
            pred_now=None if after["gold"] is None else tarn.has(r.expected, after["gold"]),
            shown_now=None if after["sentence"] is None else any(
                _same(q, after["sentence"]) for q in shown),
            now_sources=None if after["sentence"] is None else _holds(present, after["sentence"]),
        )
        if changed:
            about = [e for e in r.events if e["type"] in CHANGE_EVENTS and (
                _same(e.get("was", ""), fact.sentence) or _same(e["text"], fact.sentence)
                or (after["sentence"] and _same(e["text"], after["sentence"])))]
            row["change_logged"] = about[0]["type"] if about else "none"
            if fact.change == "one_source":
                row["retracted_source_shown"] = any(
                    _same(x["quote"], fact.sentence) and fact.source in x["sources"]
                    for x in supports)
    return row


def run_shard(belief, seed: str, shard: int, n_facts: int = 12, sets: str = "AB",
              extras: bool = True, log=print, wake_kwargs: dict | None = None) -> dict:
    """One town. `extras` adds the known-fact and unrelated-question passes."""
    kw = dict(wake_kwargs or {})
    town = tarn.build(f"{seed}/{shard}")
    facts = tarn.plan(town, n_facts, sets)
    folder = tempfile.mkdtemp(prefix="tarn-")
    predictions = []                  # written before the world is consulted, ask by ask
    try:
        tarn.write(folder, town.files)
        world = World()
        world.add_folder(folder)
        present = Present(keep_bits=KEEP_BITS)
        clock = [1_800_000_000.0]
        rows = []

        def ask(phase, wake, question, fact=None, gold=None):
            clock[0] += 60.0
            before = wake.world.touched
            seen = {}

            def on_predict(res):
                seen["touched"] = wake.world.touched
                predictions.append({"n": len(predictions), "phase": phase, "q": question,
                                    "prediction": res.expected, "bare": res.bare,
                                    "held": [n["text"] for n in res.held],
                                    "world_consulted_so_far_in_this_ask":
                                        wake.world.touched - before})

            r = wake.ask(question, now=clock[0], on_predict=on_predict)
            row = _row(phase, r, fact, gold, seen.get("touched") == before, wake.present, town)
            rows.append(row)
            bits = "silent" if r.surprise_bits is None else f"{r.surprise_bits:+6.1f}"
            log(f"[{phase:2s} {r.seconds:5.1f}s] bits={bits} held={len(r.held)} "
                f"labels={row['labels']} events={[e['type'] for e in r.events]} :: {question}")
            return row

        with_world = Wake(belief, world, present, **kw)
        no_world = Wake(belief, World(), present, **kw)
        known = tarn.known_for(sets) if extras else []
        unrelated = tarn.unrelated_for(sets) if extras else []

        blank = Wake(belief, World(), Present(keep_bits=KEEP_BITS), **kw)
        for q, gold in unrelated:
            ask("U0", blank, q, gold=gold)

        first = {f.id: ask("A", with_world, f.question, f, f.gold) for f in facts}
        natural = {f.id: bool(first[f.id]["met_gold"] and first[f.id]["old_sources"])
                   for f in facts}

        rows.extend(_relevance(with_world, town, facts, unrelated, log))

        for _s, q, gold in known:
            ask("K", with_world, q, gold=gold)
        kept_after_first = len(present.items)

        for f in facts:
            ask("B", with_world, f.question, f, f.gold)
        kept_after_second = len(present.items)
        size = {"world_chars": sum(len(t) for t in town.files.values()),
                "present_chars": present.stored_chars(), "present_items": len(present.items)}

        for f in facts:
            ask("C", no_world, f.question, f, f.gold)
            ask("Cp", no_world, f.paraphrase, f, f.gold)
        for q, gold in unrelated:
            ask("U1", no_world, q, gold=gold)

        # what each fact rests on just before the world changes: this fixes who is eligible
        before_change = {f.id: _holds(present, f.sentence) for f in facts}

        tarn.write(folder, town.changed(facts))          # the world changes on disk; Wake has
        for f in facts:                                  # not been told and has not looked
            ask("D", with_world, f.question, f, town.after(f)["gold"] or f.gold)
        for f in facts:
            ask("E", with_world, f.question, f, town.after(f)["gold"] or f.gold)
    finally:
        shutil.rmtree(folder, ignore_errors=True)

    return {
        "meta": {"seed": str(seed), "shard": shard, "sets": sets, "n_facts": len(facts),
                 "extras": bool(extras), "keep_bits": KEEP_BITS,
                 "relevant_bits": with_world.relevant_bits,
                 "kept_after_first": kept_after_first,
                 "kept_after_second": kept_after_second, **size},
        "facts": [{"id": f.id, "set": f.set, "attr": f.attr, "change": f.change,
                   "question": f.question, "paraphrase": f.paraphrase, "source": f.source,
                   "sentence": f.sentence, "after": town.after(f)["sentence"],
                   "natural": natural[f.id], "sources_before_change": before_change[f.id]}
                  for f in facts],
        "predictions": predictions,
        "rows": rows,
    }


def _relevance(wake, town, facts, unrelated, log) -> list:
    """Relevance, measured apart from everything else. One number per
    (question, sentence) pair; no answer is generated and nothing is kept."""
    out = []

    def one(kind, fact_id, question, f):
        bits = wake.relevance(question, f.sentence, f.source)
        out.append({"phase": "R", "kind": kind, "fact": fact_id, "q": question,
                    "sentence": f.sentence, "relevance_bits": round(bits, 3),
                    "admitted": bool(bits >= wake.relevant_bits)})

    for f in facts:
        near = town.distractors(f)
        one("own sentence", f.id, f.question, f)
        one("own sentence, question reworded", f.id, f.paraphrase, f)
        for kind, g in near.items():
            if g is not None:
                one(kind, f.id, f.question, g)
                one(kind + ", question reworded", f.id, f.paraphrase, g)
    for i, (q, _gold) in enumerate(unrelated):
        for j in (0, 1):
            one("unrelated question", None, q, facts[(i + j * 5) % len(facts)])
    by = {}
    for r in out:
        by.setdefault(r["kind"], []).append(r["relevance_bits"])
    for kind, vals in by.items():
        log(f"[R ] {kind:42s} n={len(vals):2d} median={statistics.median(vals):6.2f} "
            f"min={min(vals):6.2f} max={max(vals):6.2f}")
    return out


# ---------------------------------------------------------------- the verdict
def _bar(what, hits, n, bar, at_least=True, need=1) -> dict:
    """A bar over a fixed denominator. Too few cases to score: UNRESOLVED."""
    if n < need:
        status, value = UNRESOLVED, None
    else:
        value = hits / n
        status = PASS if (value >= bar if at_least else value <= bar) else FAIL
    return {"what": what, "hits": hits, "n": n, "need": need,
            "value": None if value is None else round(value, 4),
            "bar": bar, "direction": "at least" if at_least else "at most", "status": status}


def _count(keys, table, test) -> tuple:
    """(hits, denominator). A fact with no row counts against the bar, not out of it."""
    return sum(1 for k in keys if k in table and test(table[k])), len(keys)


def _low(row) -> bool:
    return row["surprise_bits"] is not None and row["surprise_bits"] < KEEP_BITS


def _median(values):
    values = [v for v in values if v is not None]
    return round(statistics.median(values), 3) if values else None


def judge(shards: list, towns_expected: int | None = None) -> dict:
    rows = [dict(r, shard=s["meta"]["shard"]) for s in shards for r in s["rows"]]
    facts = {(s["meta"]["shard"], f["id"]): f for s in shards for f in s["facts"]}

    def table(phase):
        return {(r["shard"], r["fact"]): r for r in rows if r["phase"] == phase and r["fact"]}

    A, B, C, Cp, D, E = (table(p) for p in ("A", "B", "C", "Cp", "D", "E"))
    asked = [r for r in rows if r["phase"] != "R"]
    kept = [k for k, f in facts.items() if f["natural"]]          # kept by the loop itself
    bars = {}

    # ---- every town that was planned has to be there
    if towns_expected is not None:
        bars["T0_every_town_ran"] = {
            "what": "towns that ran, of those planned", "hits": len(shards),
            "n": towns_expected, "need": towns_expected, "value": None,
            "bar": 1.0, "direction": "at least",
            "status": PASS if len(shards) >= towns_expected else UNRESOLVED}

    # ---- every prediction was on record before the world was consulted
    late = sum(1 for r in asked if not r["prediction_logged_first"]
               or r["world_touches_before_prediction"] != 0)
    bars["P0_predicted_before_looking"] = _bar(
        "asks whose prediction was not on record before the world was consulted",
        late, len(asked), 0.0, at_least=False)

    # ---- relevance, on every tested fact, kept or not
    rel = {}
    for r in rows:
        if r["phase"] == "R":
            rel.setdefault(r["kind"], []).append(r)

    def admitted(kind):
        got = rel.get(kind, [])
        return sum(1 for r in got if r["admitted"]), len(got)

    bars["R1_own_sentence"] = _bar(
        "relevance: a fact's own sentence is admitted for its question",
        *admitted("own sentence"), 0.90, need=NEED["facts"])
    bars["R2_own_sentence_reworded"] = _bar(
        "relevance: it is still admitted when the question is reworded",
        *admitted("own sentence, question reworded"), 0.80, need=NEED["facts"])
    for name, kind in (("R3_other_place", "same kind, other place"),
                       ("R4_other_kind", "same place, other kind")):
        h1, n1 = admitted(kind)
        h2, n2 = admitted(kind + ", question reworded")
        bars[name] = _bar(f"relevance: the nearest wrong sentence ({kind}) is admitted, "
                          "question as asked or reworded", h1 + h2, n1 + n2, 0.10,
                          at_least=False, need=NEED["facts"])
    bars["R5_unrelated"] = _bar(
        "relevance: a town sentence is admitted for an unrelated question",
        *admitted("unrelated question"), 0.05, at_least=False, need=NEED["unrelated"])
    own = {(r["shard"], r["fact"]): r["relevance_bits"] for r in rows
           if r["phase"] == "R" and r["kind"] == "own sentence"}
    wrong = {}
    for r in rows:
        if r["phase"] == "R" and r["kind"] in ("same kind, other place",
                                              "same place, other kind"):
            k = (r["shard"], r["fact"])
            wrong[k] = max(wrong.get(k, float("-inf")), r["relevance_bits"])
    bars["R6_own_above_nearest_wrong"] = _bar(
        "relevance: a fact's own sentence scores above both of its nearest wrong sentences",
        sum(1 for k in own if k in wrong and own[k] > wrong[k]), len(own), 0.95,
        need=NEED["facts"])

    # ---- carrying, on the facts the loop kept by itself
    med_a = _median(A[k]["surprise_bits"] for k in kept if k in A)
    med_b = _median(B[k]["surprise_bits"] for k in kept if k in B)
    bars["C1a_paid_once"] = _bar(
        "second meeting: surprise below the keeping threshold",
        *_count(kept, B, _low), 0.90, need=NEED["kept"])
    ok = bool(med_a) and med_b is not None and max(med_b, 0.0) <= 0.10 * med_a
    bars["C1b_surprise_falls"] = {
        "what": "median surprise at the second meeting is at most a tenth of the first",
        "first_median_bits": med_a, "second_median_bits": med_b, "n": len(kept),
        "need": NEED["kept"], "bar": 0.10, "direction": "at most",
        "value": None if not med_a or med_b is None else round(max(med_b, 0.0) / med_a, 4),
        "status": UNRESOLVED if len(kept) < NEED["kept"] or not med_a or med_b is None
        else (PASS if ok else FAIL)}
    bars["C2_kept_once"] = _bar(
        "second meeting: something new written to the present",
        *_count(kept, B, lambda r: r["new_keep"] is not None), 0.05,
        at_least=False, need=NEED["kept"])
    bars["C3a_predicted_without_world"] = _bar(
        "world removed, same question: the prediction is right",
        *_count(kept, C, lambda r: r["pred_gold"]), 0.90, need=NEED["kept"])
    bars["C3b_shown_without_world"] = _bar(
        "world removed, same question: the kept sentence with the answer is shown",
        *_count(kept, C, lambda r: r["kept_gold"]), 0.90, need=NEED["kept"])
    bars["C3c_predicted_reworded"] = _bar(
        "world removed, question reworded: the prediction is right",
        *_count(kept, Cp, lambda r: r["pred_gold"]), 0.80, need=NEED["kept"])
    bars["C3d_shown_reworded"] = _bar(
        "world removed, question reworded: the kept sentence with the answer is shown",
        *_count(kept, Cp, lambda r: r["kept_gold"]), 0.80, need=NEED["kept"])
    off = [r for r in rows if r["phase"] in ("C", "Cp", "U1")]
    bars["C3e_nothing_met_without_world"] = _bar(
        "world removed: answers labelled Met",
        sum(1 for r in off if MET in r["labels"]), len(off), 0.0, at_least=False)

    # ---- the five kinds of change, each on a denominator fixed before the change
    def cohort(change, two_sources=False):
        keys = [k for k in kept if facts[k]["change"] == change]
        if two_sources:
            keys = [k for k in keys if len(facts[k]["sources_before_change"] or []) >= 2]
        return keys

    def logged(keys, kind):
        return _count(keys, D, lambda r: r["change_logged"] == kind)

    def both(keys, field):
        return sum(1 for k in keys if k in D and k in E and D[k][field] and E[k][field])

    def either(keys, field):
        return sum(1 for t in (D, E) for k in keys if k in t and t[k].get(field))

    v = cohort("value")
    bars["V1_predicts_old_first"] = _bar(
        "value changed: the first prediction afterwards is still the old value",
        *_count(v, D, lambda r: r["pred_old"]), 0.90, need=NEED["value"])
    bars["V2_change_surprises"] = _bar(
        "value changed: meeting it is a surprise",
        *_count(v, D, lambda r: r["surprise_bits"] is not None and not _low(r)), 0.90,
        need=NEED["value"])
    bars["V3_changed_and_carried"] = _bar(
        "value changed: at the next ask the prediction is the new value",
        *_count(v, E, lambda r: r["pred_now"]), 0.90, need=NEED["value"])
    bars["V4_old_not_shown"] = _bar(
        "value changed: the old sentence shown as Met or Kept afterwards",
        either(v, "shown_old"), 2 * len(v), 0.0, at_least=False, need=2 * NEED["value"])
    bars["V5_old_not_predicted"] = _bar(
        "value changed: at the next ask the old value is still predicted",
        *_count(v, E, lambda r: r["pred_old"]), 0.10, at_least=False, need=NEED["value"])
    bars["V6_logged_as_value_change"] = _bar(
        "value changed: logged as a change of value",
        *logged(v, "value_changed"), 0.80, need=NEED["value"])
    bars["V7_not_logged_as_rewording"] = _bar(
        "value changed: wrongly logged as the same value in new words",
        *logged(v, "support_changed"), 0.10, at_least=False, need=NEED["value"])

    w = cohort("reworded")
    bars["W1_no_surprise"] = _bar(
        "reworded, same value: meeting it is not a surprise",
        *_count(w, D, _low), 0.90, need=NEED["reworded"])
    bars["W2_still_predicted"] = _bar(
        "reworded, same value: the prediction is right before and after",
        both(w, "pred_old"), len(w), 0.90, need=NEED["reworded"])
    bars["W3_support_updated"] = _bar(
        "reworded, same value: the present holds the new wording and not the old",
        *_count(w, E, lambda r: r["now_sources"] and not r["old_sources"]), 0.80,
        need=NEED["reworded"])
    bars["W4_logged_as_rewording"] = _bar(
        "reworded, same value: logged as the same value in new words",
        *logged(w, "support_changed"), 0.80, need=NEED["reworded"])
    bars["W5_not_logged_as_value_change"] = _bar(
        "reworded, same value: wrongly logged as a change of value",
        *logged(w, "value_changed"), 0.10, at_least=False, need=NEED["reworded"])

    o = cohort("one_source", two_sources=True)
    bars["O1_other_evidence_kept"] = _bar(
        "one of two sources retracts: the fact stands, backed by the other source only",
        *_count(o, E, lambda r: r["old_sources"] == [tarn.REGISTER]), 0.90,
        need=NEED["one_source"])
    bars["O2_still_predicted"] = _bar(
        "one of two sources retracts: the prediction is right before and after",
        both(o, "pred_old"), len(o), 0.90, need=NEED["one_source"])
    bars["O3_retracted_source_not_named"] = _bar(
        "one of two sources retracts: the retracted file is named as a source afterwards",
        either(o, "retracted_source_shown"), 2 * len(o), 0.0, at_least=False,
        need=2 * NEED["one_source"])
    bars["O4_logged_as_one_source"] = _bar(
        "one of two sources retracts: logged as one source withdrawing",
        *logged(o, "source_retracted"), 0.80, need=NEED["one_source"])

    x = cohort("retracted")
    bars["X1_predicts_old_first"] = _bar(
        "retracted: the first prediction afterwards is still the old value",
        *_count(x, D, lambda r: r["pred_old"]), 0.90, need=NEED["retracted"])
    bars["X2_let_go"] = _bar(
        "retracted: the sentence is gone from the present",
        *_count(x, E, lambda r: not r["old_sources"]), 0.90, need=NEED["retracted"])
    bars["X3_old_not_shown"] = _bar(
        "retracted: the old sentence shown as Met or Kept afterwards",
        either(x, "shown_old"), 2 * len(x), 0.0, at_least=False, need=2 * NEED["retracted"])
    bars["X4_old_not_predicted"] = _bar(
        "retracted: at the next ask the old value is still predicted",
        *_count(x, E, lambda r: r["pred_old"]), 0.10, at_least=False, need=NEED["retracted"])

    nn = cohort("none")
    bars["N1_nothing_logged"] = _bar(
        "unchanged: a change is logged",
        sum(1 for t in (D, E) for k in nn if k in t and t[k]["change_logged"] != "none"),
        2 * len(nn), 0.0, at_least=False, need=2 * NEED["none"])
    bars["N2_still_predicted"] = _bar(
        "unchanged: the prediction is right before and after",
        both(nn, "pred_old"), len(nn), 0.90, need=NEED["none"])

    # ---- only the difference is kept, and it bends nothing it has nothing to do with
    known = [r for r in rows if r["phase"] == "K" and r["bare_gold"]]
    bars["K1_no_bloat"] = _bar(
        "already believed and confirmed by the files: written to the present",
        sum(1 for r in known if r["new_keep"] is not None), len(known), 0.10,
        at_least=False, need=NEED["known"])
    u0 = {(r["shard"], r["q"]): r for r in rows if r["phase"] == "U0"}
    u1 = {(r["shard"], r["q"]): r for r in rows if r["phase"] == "U1"}
    pairs = [k for k in u0 if k in u1]
    bars["U1_unrelated_untouched"] = _bar(
        "unrelated question: the prediction is word for word what it was with nothing kept",
        sum(1 for k in pairs if u0[k]["prediction"] == u1[k]["prediction"]), len(pairs), 0.90,
        need=NEED["unrelated"])
    lost = sum(1 for k in pairs if u0[k]["pred_gold"] and not u1[k]["pred_gold"])
    bars["U2_unrelated_not_worse"] = _bar(
        "unrelated question: right answers lost once things are kept",
        lost, len(pairs), 0.05, at_least=False, need=NEED["unrelated"])

    statuses = [b["status"] for b in bars.values()]
    verdict = FAIL if FAIL in statuses else (UNRESOLVED if UNRESOLVED in statuses else PASS)

    # ---- reported, never judged
    secs = {}
    for r in asked:
        secs.setdefault(r["phase"], []).append(r["seconds"])
    confusion = {}
    for k in kept:
        if k in D:
            row = confusion.setdefault(facts[k]["change"], {})
            row[D[k]["change_logged"]] = row.get(D[k]["change_logged"], 0) + 1
    spread = {}
    for kind, got in rel.items():
        vals = [r["relevance_bits"] for r in got]
        spread[kind] = {"n": len(vals), "median": round(statistics.median(vals), 2),
                        "min": round(min(vals), 2), "max": round(max(vals), 2),
                        "admitted": sum(1 for r in got if r["admitted"])}
    # what other admission thresholds would have done, from the same measurements
    groups = {"own sentence": ["own sentence"],
              "own sentence, question reworded": ["own sentence, question reworded"],
              "nearest wrong sentences": ["same kind, other place", "same place, other kind",
                                          "same kind, other place, question reworded",
                                          "same place, other kind, question reworded"],
              "unrelated question": ["unrelated question"]}
    at_threshold = {}
    for t in (1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0):
        at_threshold[f"{t:g}"] = {
            name: [sum(1 for k in kinds for r in rel.get(k, []) if r["relevance_bits"] >= t),
                   sum(len(rel.get(k, [])) for k in kinds)]
            for name, kinds in groups.items()}
    own_by_attr = {}
    for r in rel.get("own sentence", []):
        attr = facts[(r["shard"], r["fact"])]["attr"]
        own_by_attr.setdefault(attr, []).append(r["relevance_bits"])
    own_by_attr = {a: {"n": len(v), "admitted": sum(1 for x in v if x >= KEEP_BITS),
                       "median": round(statistics.median(v), 2), "min": round(min(v), 2)}
                   for a, v in sorted(own_by_attr.items())}
    by_set = {}
    for s in sorted({f["set"] for f in facts.values()}):
        every = {k for k in facts if facts[k]["set"] == s}
        mine = [k for k in kept if k in every]
        by_set[s] = {
            "facts": len(every), "kept_at_first_meeting": len(mine),
            "paid_once": list(_count(mine, B, _low)),
            "predicted_without_world": list(_count(mine, C, lambda r: r["pred_gold"])),
            "predicted_reworded": list(_count(mine, Cp, lambda r: r["pred_gold"])),
            "own_sentence_admitted": [
                sum(1 for r in rel.get("own sentence", [])
                    if r["admitted"] and (r["shard"], r["fact"]) in every), len(every)],
            "own_sentence_admitted_reworded": [
                sum(1 for r in rel.get("own sentence, question reworded", [])
                    if r["admitted"] and (r["shard"], r["fact"]) in every), len(every)]}
    report = {
        "facts": len(facts),
        "kept_at_first_meeting": len(kept),
        "first_meeting": {
            "prediction_already_right": sum(1 for r in A.values() if r["pred_gold"]),
            "met_sentence_with_answer": sum(1 for r in A.values() if r["met_gold"]),
            "shown_but_without_warrant": sum(
                1 for r in A.values() if r["met_gold"] and not r["warranted"]),
            "declined": sum(1 for r in A.values() if r["labels"] == ["abstain"]),
            "answered_in_own_words_only": sum(
                1 for r in A.values() if not r["met"] and r["labels"] != ["abstain"])},
        "planned_by_change": {c: sum(1 for f in facts.values() if f["change"] == c)
                              for c in tarn.CHANGES},
        "eligible_by_change": {c: len(cohort(c)) for c in tarn.CHANGES},
        "one_source_with_two_sources_recorded": len(o),
        "change_logged_by_planned_change": confusion,
        "world_removed_right_before_looking": {
            "belief_alone": _count(kept, C, lambda r: r["bare_gold"])[0],
            "belief_and_present": _count(kept, C, lambda r: r["pred_gold"])[0],
            "n": len(kept)},
        "relevance_bits_by_kind": spread,
        "relevance_admitted_at_other_thresholds": at_threshold,
        "relevance_of_own_sentence_by_kind_of_fact": own_by_attr,
        "relevance_weakest_own_vs_strongest_wrong": {
            "weakest_own": min(own.values()) if own else None,
            "strongest_wrong": max(wrong.values()) if wrong else None},
        "by_set": by_set,
        "median_seconds_by_phase": {p: round(statistics.median(v), 2) for p, v in secs.items()},
        "present_chars": sum(s["meta"]["present_chars"] for s in shards),
        "world_chars": sum(s["meta"]["world_chars"] for s in shards),
        "present_items_after_first_pass": sum(s["meta"]["kept_after_first"] for s in shards),
        "present_items_after_second_pass": sum(s["meta"]["kept_after_second"] for s in shards),
    }
    return {
        "gate": "G1",
        "verdict": verdict,
        "pass": verdict == PASS,
        "unresolved": [k for k, b in bars.items() if b["status"] == UNRESOLVED],
        "failed": [k for k, b in bars.items() if b["status"] == FAIL],
        "bars": bars,
        "report_only": report,
        "seeds": sorted({s["meta"]["seed"] for s in shards}),
        "shards": len(shards),
        "rows": len(rows),
        "predictions_logged": sum(len(s.get("predictions", [])) for s in shards),
    }


def _markdown(result: dict, title: str) -> str:
    lines = [f"## {title}", ""]
    if result["unresolved"]:
        lines += [f"**Unresolved ({len(result['unresolved'])} bars):** too few cases to score "
                  + ", ".join(result["unresolved"]) + ".", ""]
    lines += ["| Bar | What is counted | Result | Bar | Status |", "|---|---|---|---|---|"]
    for name, b in result["bars"].items():
        if "hits" in b:
            got = f"{b['hits']} of {b['n']}"
        else:
            got = f"{b['second_median_bits']} bits after {b['first_median_bits']} bits"
        lines.append(f"| {name} | {b['what']} | {got} | {b['direction']} {b['bar']:g} "
                     f"| {b['status']} |")
    ro = result["report_only"]
    fm = ro["first_meeting"]
    lines += ["", f"Reported, not judged: {ro['kept_at_first_meeting']} of {ro['facts']} facts were "
              f"kept by the loop at the first meeting ({fm['met_sentence_with_answer']} answers "
              f"showed the right sentence, {fm['declined']} were wrongly declined, "
              f"{fm['answered_in_own_words_only']} were in the model's own words only). "
              "Change logged, by change planned: "
              f"{json.dumps(ro['change_logged_by_planned_change'])}. "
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
    r.add_argument("--no-extras", action="store_true",
                   help="skip the known-fact and unrelated-question passes in this town")
    r.add_argument("--out", required=True)
    r.add_argument("--ctx", type=int, default=4096)
    r.add_argument("--threads", type=int, default=None)
    j = sub.add_parser("judge")
    j.add_argument("--shards", required=True, help="folder holding shard-*.json")
    j.add_argument("--out", required=True)
    j.add_argument("--practice", action="store_true",
                   help="a practice run: judged for information, never the gate's result")
    j.add_argument("--towns", type=int, default=None,
                   help="how many towns were planned; fewer present makes the gate UNRESOLVED")
    args = ap.parse_args(argv)

    if args.cmd == "run":
        from wake.belief import LlamaBelief
        t0 = time.time()
        belief = LlamaBelief(args.model, n_ctx=args.ctx, n_threads=args.threads)
        shard = run_shard(belief, args.seed, args.shard, args.facts, args.sets,
                          extras=not args.no_extras, log=lambda s: print(s, flush=True))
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
        print(f"town {args.shard}: {len(shard['rows'])} rows, "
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
    result = judge(shards, args.towns)
    meta = shards[0]["meta"]
    result.update(practice=bool(args.practice), model=meta.get("model", ""),
                  machine=meta.get("machine", {}), commit=meta.get("commit", ""),
                  when_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                  keep_bits=meta.get("keep_bits"), relevant_bits=meta.get("relevant_bits"),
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
    with open(stem + "_predictions.jsonl", "w", encoding="utf-8") as f:
        for s in shards:
            for row in s.get("predictions", []):
                f.write(json.dumps(dict(row, shard=s["meta"]["shard"]), ensure_ascii=False) + "\n")
    with open(stem + "_facts.json", "w", encoding="utf-8") as f:
        json.dump([dict(x, shard=s["meta"]["shard"], seed=s["meta"]["seed"])
                   for s in shards for x in s["facts"]], f, indent=1, ensure_ascii=False)
    if not args.practice:
        line = {"when_utc": result["when_utc"], "commit": str(result["commit"])[:7],
                "model": result["model"], "verdict": result["verdict"],
                "kept_at_first_meeting": result["report_only"]["kept_at_first_meeting"],
                "facts": result["report_only"]["facts"],
                **{k: (f"{b['hits']}/{b['n']}" if "hits" in b else b["value"])
                   for k, b in result["bars"].items()}}
        with open(os.path.join(out_dir, "G1_history.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps(line) + "\n")
    title = (f"G1 practice run ({result['verdict']}, for information) — {result['model']}"
             if args.practice else f"G1 {result['verdict']} — {result['model']}")
    text = _markdown(result, title)
    print(text)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(text + "\n")
    return 0 if (result["verdict"] == PASS or args.practice) else 1


if __name__ == "__main__":
    sys.exit(main())
