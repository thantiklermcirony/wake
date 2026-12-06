"""Where the question itself points: one more sentence of the same page (practice, not a gate)

Forecast: PREREG/SECOND-1.md.

The one mind reads a page by writing an answer, and weighs it at the sentence that
answer was read in. A wrong answer is read in the wrong sentence. In the towns of
SWAP-2, asked "Which place employs 52 people?" on the right page, it wrote the
name of the town, weighed a sentence about the town, and never looked at the
sentence that answers the question. No line can help with that: what is under the
line is the wrong sentence.

Two minds meet the same questions here, each with two readings at most:

    off   the mind as it is. If a page's reading is not vouched for, the next page.
    on    the same with point={"second": True} (wake/pointer.py). If a page's reading
          is not vouched for, the question is asked where it points on that page, by
          its words and, where words cannot tell, by the belief pointing. The answer
          just read is not shown. If that is another sentence, it is read alone, in
          place of the next page. If it is the same sentence, the next page as before.

The line (3 in 4) and the four numbers are as they were.

In towns (gates/swap.py --second) a page is five sentences and the one that answers
stands first, in the middle or last. On real pages (gates/docs.py --second) the
articles are ones no practice has read.

Three things are counted apart for each mind: whether a reading of its was at the
sentence that answers the question, whether it gave the right answer (vouched for,
and right), and whether it vouched for a false one. Then the two are set side by
side question by question: what was gained and what was lost.

Two more minds are counted from these two without being run, because the first
reading of a page is the same in both and each reading is made without regard to
the others:

    where the page can answer   the second sentence only where the first reading
                                said the page can answer the question (1 in 2 or more)
    one reading more            the second sentence and then the next page as well

    python -m gates.second tally --dir out --out RESULT/practice/SECOND-<commit>-qwen-1.5b.json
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

from .docs import same_place

TRUE = ("value", "place", "reworded")               # the kinds of a town's question that can be answered
WHERE = {0: "first", 2: "middle", 4: "last"}        # where the answering sentence stands among five
CAN = 0.5                                           # "the page can answer it", for the mind that is counted


def _tokens(row: dict):
    t = row.get("tokens") or {}
    return sum(t.values()) if t else None


def _case(looks: list, here, vouched: bool, right: bool, true: bool, row: dict, **more) -> dict:
    """A question as both sets are counted. `looks`: the mind's readings in their order, each
    with what it said, its chance, whether it stopped there, and whether it was the second
    sentence of a page. `here(look)`: was that reading at the sentence that answers?"""
    first = looks[0] if looks else None
    second = next((x for x in looks if x.get("second")), None)
    out = {"true": true, "found": any(here(x) for x in looks), "vouched": vouched,
           "right": bool(vouched and true and right), "false": bool(vouched and not (true and right)),
           "readings": len(looks), "tokens": _tokens(row),
           "first": None if first is None else {"said": first.get("said"), "chance": first.get("chance"),
                                                "can": first.get("can"), "at_it": bool(here(first))},
           "second": None if second is None else {
               "at_it": bool(here(second)), "chance": second.get("chance"),
               # it stopped nowhere: this is the reading it vouched on
               "vouched": bool(vouched and second is looks[-1] and second.get("stopped") is None)}}
    out.update(more)
    return out


def of_town(row: dict) -> dict:
    """One question of a town (a row of gates/swap.py with every look kept)."""
    true = row["kind"] in TRUE
    here = lambda x: bool(x.get("own_sentence") or x.get("read_its_sentence_alone"))      # noqa: E731
    return _case(row["looks"], here, bool(row["resolved"]), bool(row["right"]), true, row,
                 id=f"{row['shard']}|{row['q']}", group=row["kind"], where=WHERE.get(row.get("at")),
                 by_belief=row.get("grounds") == "belief")


def of_page(row: dict) -> dict:
    """One question about a real page (a row of gates/docs.py)."""
    want = row.get("answer_sentence")
    here = lambda x: same_place(x.get("sentence"), want) or same_place(x.get("read_alone"), want)   # noqa: E731
    at = row.get("answer_sentence_at")
    where = None if not at else "only" if at[1] == 1 else "first" if at[0] == 0 else \
        "last" if at[0] == at[1] - 1 else "inside"
    group = "about another article" if row.get("off_topic") else "a trick" if row["impossible"] else "can be answered"
    # A question's id is not enough to tell it by: the same question can be asked in its own
    # article's part and again, in another part, as a question about another article. (The first
    # count of SECOND-1 paired by id alone and so set 12 questions beside the wrong twin.)
    return _case(row["looked"], here, bool(row["resolved"]), bool(row["right"]), not row["impossible"], row,
                 id=f"{row['shard']}|{row['id']}", group=group, where=where,
                 at_the_right_sentence=bool(row.get("place_right")))


def _mean(xs: list, digits: int = 2):
    xs = [x for x in xs if x is not None]
    return round(sum(xs) / len(xs), digits) if xs else None


def counts(cases: list) -> dict:
    """The three counts, and what the readings cost."""
    true = [c for c in cases if c["true"]]
    said = [c for c in cases if c["vouched"]]
    return {"questions": len(cases), "that_can_be_answered": len(true),
            "found_the_right_sentence": sum(c["found"] for c in true),
            "gave_the_right_answer": sum(c["right"] for c in true),
            "vouched_for_a_false_one": sum(c["false"] for c in cases),
            "of_those_for_a_question_that_can_be_answered": sum(c["false"] for c in true),
            "vouched_for": len(said),
            "right_of_what_it_vouched_for": round(sum(c["right"] for c in said) / len(said), 3) if said else None,
            "readings_a_question": _mean([c["readings"] for c in cases]),
            "tokens_a_question": _mean([c["tokens"] for c in cases], 0)}


def by(cases: list, key: str, only_true: bool = False) -> dict:
    out = {}
    for c in cases:
        if only_true and not c["true"]:
            continue
        out.setdefault(str(c.get(key)), []).append(c)
    return {k: counts(v) for k, v in sorted(out.items())}


def by_chance(more: int, fewer: int) -> float | None:
    """How often a coin would give this many or more of the questions that changed (a sign test, one side)."""
    n = more + fewer
    if n == 0:
        return None
    return round(sum(math.comb(n, k) for k in range(more, n + 1)) / 2 ** n, 4)


def paired(off: list, on: list) -> dict:
    """The two minds on the same questions: what the second gained and what it lost."""
    a = {c["id"]: c for c in off}
    pairs = [(a[c["id"]], c) for c in on if c["id"] in a]
    true = [(x, y) for x, y in pairs if x["true"]]
    both = [(x, y) for x, y in pairs if x["first"] and y["first"]]
    same = [x["first"]["said"] == y["first"]["said"] and x["first"]["chance"] is not None
            and y["first"]["chance"] is not None and abs(x["first"]["chance"] - y["first"]["chance"]) < 0.005
            for x, y in both]
    out = {"questions_in_both": len(pairs),
           "the_first_reading_was_the_same": round(sum(same) / len(same), 3) if same else None}
    for name, key, rows in (("the_right_sentence", "found", true), ("the_right_answer", "right", true),
                            ("a_false_one", "false", pairs)):
        gained = sum(1 for x, y in rows if y[key] and not x[key])
        lost = sum(1 for x, y in rows if x[key] and not y[key])
        out[name] = {"with_it_and_not_without": gained, "without_it_and_not_with": lost, "net": gained - lost}
    r = out["the_right_answer"]
    r["a_coin_would_do_this"] = by_chance(r["with_it_and_not_without"], r["without_it_and_not_with"])
    return out


def second_readings(on: list) -> dict:
    """The sentences read alone: how many, where, and what came of them."""
    out = {}
    for name, cases in (("questions_that_can_be_answered", [c for c in on if c["true"]]),
                        ("questions_that_cannot", [c for c in on if not c["true"]])):
        made = [c for c in cases if c["second"]]
        said = [c for c in made if c["second"]["vouched"]]
        part = {"questions": len(cases), "read_a_second_sentence": len(made),
                "it_was_the_sentence_that_answers" if name.endswith("answered") else
                "it_was_the_sentence_the_question_was_built_on": sum(c["second"]["at_it"] for c in made),
                "vouched_for_there": len(said)}
        if name.endswith("answered"):
            part["and_right"] = sum(c["right"] for c in said)
            part["and_wrong"] = sum(c["false"] for c in said)
            # where the first reading had missed the sentence, and the second was at it
            got = [c for c in made if c["second"]["at_it"] and not c["first"]["at_it"]]
            part["first_reading_missed_it_and_the_second_was_at_it"] = len(got)
            part["of_those_vouched_for_and_right"] = sum(c["right"] and c["second"]["vouched"] for c in got)
        out[name] = part
    return out


def where_the_page_can_answer(off: list, on: list, least: float = CAN) -> list:
    """A mind that reads the second sentence only where its first reading said the page can
    answer the question, and otherwise goes on to the next page. Counted, not run: with the first
    reading the same in both, it is the mind with the setting where `can` is high and the mind
    without it elsewhere."""
    a = {c["id"]: c for c in off}
    out = []
    for c in on:
        x = a[c["id"]]
        can = (x["first"] or {}).get("can")
        out.append(c if can is not None and can >= least else x)
    return out


def one_reading_more(off: list, on: list) -> list:
    """A mind that reads the second sentence and then, if it is still not sure, the next page as
    well: three readings at most. Counted, not run. Its tokens are an estimate: the two minds'
    together, less one first reading (the middle cost of a question settled at the first)."""
    a = {c["id"]: c for c in off}
    one = [c["tokens"] for c in off if c["readings"] == 1 and c["tokens"] is not None]
    first = statistics.median(one) if one else None
    out = []
    for c in on:
        x = a[c["id"]]
        if c["vouched"] or c["second"] is None or x["readings"] < 2:
            out.append(c)                   # it vouched, or it went on to the next page as before
            continue
        tokens = None if None in (c["tokens"], x["tokens"], first) else max(c["tokens"], c["tokens"] + x["tokens"] - first)
        out.append(dict(x, found=x["found"] or c["found"], readings=x["readings"] + 1, tokens=tokens,
                        second=c["second"]))
    if any(c["tokens"] is None for c in out):
        out = [dict(c, tokens=None) for c in out]       # no estimate for some: a mean of the rest would mislead
    return out


def one_set(off: list, on: list) -> dict:
    """Everything counted for one set of questions (the towns, or the real pages)."""
    ids = {c["id"] for c in off} & {c["id"] for c in on}
    off, on = [c for c in off if c["id"] in ids], [c for c in on if c["id"] in ids]
    gated, more = where_the_page_can_answer(off, on), one_reading_more(off, on)
    # Where the world offered the mind as it is no second page, the second sentence is a reading
    # more and not a reading in place of one. So the same counts, only for the questions on which
    # both made the same number of readings.
    n = {c["id"]: c["readings"] for c in off}
    even = {c["id"] for c in on if c["readings"] == n[c["id"]]}
    off_even, on_even = [c for c in off if c["id"] in even], [c for c in on if c["id"] in even]
    return {
        "as_it_is": counts(off), "with_the_second_sentence": counts(on),
        "side_by_side": paired(off, on),
        "where_both_made_as_many_readings": {"as_it_is": counts(off_even), "with_the_second_sentence": counts(on_even),
                                             "side_by_side": paired(off_even, on_even)},
        "the_sentences_read_alone": second_readings(on),
        "by_where_the_sentence_stands": {"as_it_is": by(off, "where", True),
                                         "with_the_second_sentence": by(on, "where", True)},
        "by_kind_of_question": {"as_it_is": by(off, "group"), "with_the_second_sentence": by(on, "group")},
        "counted_not_run": {
            "only_where_the_page_can_answer": dict(counts(gated), side_by_side=paired(off, gated)),
            "one_reading_more": dict(counts(more), side_by_side=paired(off, more))},
    }


def asked_of_it(pages: dict) -> dict:
    """The condition written before the run (PREREG/SECOND-1.md), on real pages at two readings."""
    side = pages["side_by_side"]
    right, false = side["the_right_answer"], side["a_false_one"]
    coin = right["a_coin_would_do_this"]
    more = right["net"] > 0 and coin is not None and coin < 0.1
    clean = false["net"] <= max(right["net"], 0) / 3
    return {"more_right_answers_than_a_coin_gives_one_time_in_ten": bool(more),
            "no_more_than_one_further_false_one_for_three_further_right_ones": bool(clean),
            "earns_a_frozen_run": bool(more and clean)}


# ------------------------------------------------------------------ stage by stage
# Added while the run was under way (PREREG/SECOND-1.md, the 21:36 addition), on Danny's question:
# when the setting finds a sentence the mind as it is did not, does a right answer come of it, and
# if not, where does it stop? Counted from the rows of the two arms, for questions that can be answered.
STAGES = ("found", "read_right_there", "vouched_for_and_right", "shown", "shown_with_a_right_reading")
FLOOR = 0.1                 # the least chance at which the nearest place is handed to the asker


def stages_of_page(row: dict) -> dict:
    """How far one question about a real page got: was a reading at the annotated sentence, was
    what it read there right (by the scorer on the words), was it vouched for and right, and was
    that sentence put in front of the asker, vouched for or handed over."""
    from .docs import right
    want = row.get("answer_sentence")
    here = lambda x: same_place(x.get("sentence"), want) or same_place(x.get("read_alone"), want)   # noqa: E731
    at = [x for x in row["looked"] if here(x)]
    read = any(right(x.get("said") or "", row["golds"]) for x in at)
    shown = bool(row.get("place_right")) or (not row["resolved"] and bool(row.get("closest_right")))
    return {"found": bool(at), "read_right_there": read,
            "vouched_for_and_right": bool(row.get("place_right")) and bool(row["right"]),
            "shown": shown, "shown_with_a_right_reading": shown and read}


def stages_of_town(row: dict) -> dict:
    """The same for a town's question. The place handed over is worked out as the mind does it:
    the reading with a place that it gave the most chance, if that is the floor or more."""
    at = [x for x in row["looks"] if x.get("own_sentence") or x.get("read_its_sentence_alone")]
    read = any(x.get("right") for x in at)
    if row["resolved"]:
        shown = bool(row["its_sentence"])
    else:
        placed = [x for x in row["looks"] if x["stopped"] != "no place" and x.get("acted_on") is not None]
        near = None
        for x in placed:
            if near is None or x["acted_on"] > near["acted_on"]:
                near = x
        shown = bool(near is not None and near["acted_on"] >= FLOOR and near["own_sentence"])
    return {"found": bool(at), "read_right_there": read,
            "vouched_for_and_right": bool(row["resolved"] and row["right"] and row["its_sentence"]),
            "shown": shown, "shown_with_a_right_reading": shown and read}


def stage_by_stage(off: dict, on: dict) -> dict:
    """`off`, `on`: for each question that can be answered, how far it got in each arm. What the
    setting newly found and what became of it; what was found only without it and what that was
    worth; and each stage in all."""
    ids = [i for i in off if i in on]
    newly = [i for i in ids if on[i]["found"] and not off[i]["found"]]
    given_up = [i for i in ids if off[i]["found"] and not on[i]["found"]]
    out = {"questions": len(ids),
           "newly_found_with_it": {"n": len(newly), **{k: sum(on[i][k] for i in newly) for k in STAGES[1:]}},
           "found_only_without_it": {"n": len(given_up), **{k: sum(off[i][k] for i in given_up) for k in STAGES[1:]}},
           "in_all": {k: {"as_it_is": sum(off[i][k] for i in ids), "with_it": sum(on[i][k] for i in ids),
                          "with_it_and_not_without": sum(on[i][k] and not off[i][k] for i in ids),
                          "without_it_and_not_with": sum(off[i][k] and not on[i][k] for i in ids)} for k in STAGES}}
    n = out["newly_found_with_it"]
    out["where_the_newly_found_stopped"] = {
        "misread": n["n"] - n["read_right_there"],
        "read_right_and_under_the_line": n["read_right_there"] - n["vouched_for_and_right"],
        "vouched_for_and_right": n["vouched_for_and_right"]}
    return out


def _load(folder: str, pattern: str) -> list:
    return [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(os.path.join(folder, pattern)))]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="gates.second", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("tally")
    t.add_argument("--dir", required=True,
                   help="holds second-towns.off, second-towns.on (town_*.json) and second-pages.off, "
                        "second-pages.on (docs_*.json)")
    t.add_argument("--tag", default="qwen-1.5b")
    t.add_argument("--out", required=True)
    c = sub.add_parser("recount", help="the same count again, from the rows a finished run left")
    c.add_argument("--towns", required=True, help="SECOND-<commit>-<tag>_towns_rows.jsonl")
    c.add_argument("--pages-off", required=True, help="DOCS-<commit>-second-pages.off_rows.jsonl")
    c.add_argument("--pages-on", required=True, help="DOCS-<commit>-second-pages.on_rows.jsonl")
    c.add_argument("--why", default="")
    c.add_argument("--out", required=True)
    f = sub.add_parser("stages", help="stage by stage, from the rows of a finished run")
    f.add_argument("--towns", help="SECOND-<commit>-<tag>_towns_rows.jsonl")
    f.add_argument("--pages-off", help="DOCS-<commit>-second-pages.off_rows.jsonl")
    f.add_argument("--pages-on", help="DOCS-<commit>-second-pages.on_rows.jsonl")
    f.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    if args.cmd == "recount":
        jl = lambda path: [json.loads(line) for line in open(path, encoding="utf-8")]       # noqa: E731
        towns = jl(args.towns)
        result = {"study": "where the question itself points: one more sentence of the same page", "practice": True,
                  "forecast": "PREREG/SECOND-1.md", "recount": args.why,
                  "when_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                  "towns": one_set([of_town(r) for r in towns if r["arm"] == "off"],
                                   [of_town(r) for r in towns if r["arm"] == "on"]),
                  "pages": one_set([of_page(r) for r in jl(args.pages_off)], [of_page(r) for r in jl(args.pages_on)])}
        result["asked_of_it"] = asked_of_it(result["pages"])
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(result, fh, indent=1, ensure_ascii=False)
        for kind in ("towns", "pages"):
            print(kind, json.dumps(result[kind]["side_by_side"]))
        print(json.dumps(result["asked_of_it"]))
        return 0

    if args.cmd == "stages":
        jl = lambda path: [json.loads(line) for line in open(path, encoding="utf-8")]       # noqa: E731
        out = {"study": "one more sentence of the same page, stage by stage", "practice": True,
               "forecast": "PREREG/SECOND-1.md, the addition of 21:36 UTC",
               "when_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        if args.towns:
            rows = [r for r in jl(args.towns) if r["kind"] in TRUE]
            arm = lambda a: {f"{r['shard']}|{r['q']}": stages_of_town(r) for r in rows if r["arm"] == a}   # noqa: E731
            out["towns"] = stage_by_stage(arm("off"), arm("on"))
        if args.pages_off and args.pages_on:
            arm = lambda path: {f"{r['shard']}|{r['id']}": stages_of_page(r) for r in jl(path)             # noqa: E731
                                if not r["impossible"]}
            out["pages"] = stage_by_stage(arm(args.pages_off), arm(args.pages_on))
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(out, fh, indent=1, ensure_ascii=False)
        print(json.dumps({k: v for k, v in out.items() if k in ("towns", "pages")}, indent=1))
        return 0

    result = {"study": "where the question itself points: one more sentence of the same page", "practice": True,
              "forecast": "PREREG/SECOND-1.md", "commit": os.environ.get("GITHUB_SHA", ""),
              "when_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    rows_out = []
    arms = {}
    for kind, pattern, make in (("towns", "town_*.json", of_town), ("pages", "docs_*.json", of_page)):
        for arm in ("off", "on"):
            shards = _load(os.path.join(args.dir, f"second-{kind}.{arm}"), pattern)
            rows = [dict(row, shard=s["shard"]) for s in shards for row in s["rows"]]
            arms[(kind, arm)] = {"cases": [make(r) for r in rows], "parts": len(shards),
                                 "seeds": sorted({s["seed"] for s in shards}),
                                 "seconds": round(sum(s["seconds"] for s in shards), 1)}
            if kind == "towns":             # the rows of real pages are kept by the documents' own tally
                rows_out += [dict(r, arm=arm) for r in rows]
        off, on = arms[(kind, "off")], arms[(kind, "on")]
        if not off["cases"] or not on["cases"]:
            continue
        result[kind] = dict(one_set(off["cases"], on["cases"]),
                            parts={"off": off["parts"], "on": on["parts"]}, seeds=off["seeds"],
                            seconds={"off": off["seconds"], "on": on["seconds"]})
    if "pages" in result:
        result["asked_of_it"] = asked_of_it(result["pages"])
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1, ensure_ascii=False)
    if rows_out:
        with open(args.out.replace(".json", "_towns_rows.jsonl"), "w", encoding="utf-8") as fh:
            for row in rows_out:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    lines = ["## One more sentence of the same page (practice)", "",
             "| | found the right sentence | gave the right answer | vouched for a false one | readings | tokens |",
             "|---|---|---|---|---|---|"]
    for kind in ("towns", "pages"):
        if kind not in result:
            continue
        for name in ("as_it_is", "with_the_second_sentence"):
            c = result[kind][name]
            lines.append(f"| {kind}, {name.replace('_', ' ')} | {c['found_the_right_sentence']} of {c['that_can_be_answered']} "
                         f"| {c['gave_the_right_answer']} | {c['vouched_for_a_false_one']} of {c['questions']} "
                         f"| {c['readings_a_question']} | {c['tokens_a_question']} |")
        for name, c in result[kind]["counted_not_run"].items():
            lines.append(f"| {kind}, counted: {name.replace('_', ' ')} | {c['found_the_right_sentence']} "
                         f"| {c['gave_the_right_answer']} | {c['vouched_for_a_false_one']} "
                         f"| {c['readings_a_question']} | {c['tokens_a_question']} |")
    if "asked_of_it" in result:
        lines += ["", "asked of it: " + json.dumps(result["asked_of_it"])]
    text = "\n".join(lines)
    print(text)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as fh:
            fh.write(text + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
