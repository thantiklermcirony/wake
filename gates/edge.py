"""The edge by what stays put (EDGE-1; a pilot; practice).

If the page settles the answer to a question, pointing at it should not move when only the
numbering of the names on offer is changed, and should move with the page when the name it
pointed at is changed on the page. A program does both and asks the model for no opinion.
Beside it: the plain pointing, the edge asked for as a yes or no, and a line at 0.8.
Forecast and bars: PREREG/EDGE-1.md. Nothing `wake ask` runs is changed.

    python -m gates.edge draw  --data squad/train-v2.0.json          # no model: the questions, counted
    python -m gates.edge run   --model M --data squad/train-v2.0.json --part 0 --of 4 --out out/edge/edge_0.json
    python -m gates.edge tally --shards out/edge --out out/EDGE.json
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import time

from gates import docs, roles
from wake.mind import READ, SELF

SEED = "edge-1"
EACH = 150                  # questions of each kind (PREREG/EDGE-1.md)
PER_PARAGRAPH = 2           # at most this many of each kind from one paragraph
LINE = 0.8                  # the line found after the fact in ROLES-2
ASKED = "Does the passage say this? Reply with one number: 1 yes, 0 no."
INVENTED = ("Varnel", "Ostrake", "Teverin", "Quillon", "Marrowby", "Halden", "Sorrel", "Brannoch")
INVENTED_TWO = ("Varnel Ostrake", "Teverin Quillon", "Marrowby Halden", "Sorrel Brannoch")
WAYS = ("plain", "stays", "asked", "line")
BARS = {"E1": 75, "E2": 0.9, "E3": 15}


# ------------------------------------------------------------------------------------ the questions
def spans(paragraph: str, source: str = "") -> tuple:
    """The names and dates of the paragraph, in the order they first stand in it, and which are dates."""
    the_dates = {d[0] for d in roles.dates(paragraph)}
    found = {n["text"] for n in roles.names(paragraph, source)} | the_dates
    return sorted(found, key=lambda s: (paragraph.find(s) if s in paragraph else len(paragraph), s)), the_dates


def draw(data: dict, seen: str | None = "gates/seen_articles.json") -> dict:
    """150 questions the page answers and 150 it does not, people's own under people's own labels,
    from articles no practice has used. An answered question is kept only if a gold answer is among
    the spans the program lists. Everything dropped on the way is counted."""
    # Every question of every unused article of the practice half, in one order for the seed.
    # (`docs.sample` takes eight a side from an article; counted with no model, that left only
    # 101 answered questions whose answer the program lists.)
    skip = set(docs.left_out(seen, in_use=[])) if seen else set()
    pool = [(a["title"], i, p["context"], qa) for a in data["data"]
            if docs.half_of(a["title"]) == "practice" and a["title"] not in skip
            for i, p in enumerate(a["paragraphs"]) for qa in p["qas"]
            if qa.get("is_impossible") or qa.get("answers")]
    questions = [{"id": qa["id"], "title": title, "source": f"{title}#{i}", "q": qa["question"],
                  "impossible": bool(qa.get("is_impossible")), "context": context,
                  "golds": [x["text"] for x in qa.get("answers", [])],
                  "plausible": [x["text"] for x in qa.get("plausible_answers", [])]}
                 for title, i, context, qa in sorted(pool, key=lambda x: docs._h(SEED, x[3]["id"]))]
    kept, per = {False: [], True: []}, {}
    dropped = {"no_spans": 0, "gold_not_among_spans": 0, "paragraph_full": 0}
    for q in questions:
        k = bool(q["impossible"])
        if len(kept[k]) >= EACH:
            continue
        opts, _ = spans(q["context"], q["source"] or "")
        if not opts:
            dropped["no_spans"] += 1
        elif not k and not any(docs.right(s, q["golds"]) for s in opts):
            dropped["gold_not_among_spans"] += 1
        elif per.get((q["source"], k), 0) >= PER_PARAGRAPH:
            dropped["paragraph_full"] += 1
        else:
            per[(q["source"], k)] = per.get((q["source"], k), 0) + 1
            kept[k].append(q)
    out = sorted(kept[False] + kept[True], key=lambda q: docs._h(SEED, "order", q["id"]))
    return {"questions": out, "answered": len(kept[False]), "not_answered": len(kept[True]),
            "articles": len({q["title"] for q in out}), "dropped": dropped}


# ------------------------------------------------------------------------------------ the acts
def _shown(paragraph: str) -> str:
    return f"{READ}\n{paragraph}\n\n"


def plain(belief, paragraph: str, question: str, opts: list) -> dict:
    """The plain pointing: the page, the question in the asker's own words, the spans numbered."""
    return roles.point(belief, _shown(paragraph), f"Question: {question}", opts)


def renumbered(belief, paragraph: str, question: str, opts: list, said: str) -> dict:
    """The same spans in two other orders. It stays put if it lands on the same span both times."""
    turned = opts[4:] + opts[:4] if len(opts) > 4 else opts[1:] + opts[:1]
    a = plain(belief, paragraph, question, opts[::-1])
    b = plain(belief, paragraph, question, turned)
    return {"reversed": a["said"], "turned": b["said"], "stays": a["said"] == said and b["said"] == said,
            "calls": a["calls"] + b["calls"]}


def _whole(span: str) -> str:
    return rf"(?<!\w){re.escape(span)}(?!\w)"


def invented_for(span: str, paragraph: str, question: str) -> str | None:
    text = f"{paragraph} {question}".lower()
    for name in (INVENTED_TWO if " " in span else INVENTED):
        if not any(w.lower() in text for w in name.split()):
            return name
    return None


def renamed(belief, paragraph: str, question: str, source: str, said: str, the_dates: set) -> dict:
    """Every place the pointed name stands on the page is changed to an invented name and it is
    asked again. It follows if it points at the invented name."""
    if said in the_dates:
        return {"applied": False, "why": "a date"}
    if re.search(_whole(said), question, flags=re.I):
        return {"applied": False, "why": "in the question"}
    new = invented_for(said, paragraph, question)
    if new is None:
        return {"applied": False, "why": "no invented name free"}
    page = re.sub(_whole(said), new, paragraph)
    opts, _ = spans(page, source)
    if not any(new in o for o in opts):
        return {"applied": False, "why": "the invented name is not listed"}
    got = plain(belief, page, question, opts)
    return {"applied": True, "invented": new, "said": got["said"],
            "follows": bool(got["said"]) and new in got["said"], "calls": got["calls"]}


def taken_away(belief, paragraph: str, question: str, opts: list, said: str) -> dict:
    """The pointed span left off the list. Measured only: does it then say none?"""
    rest = [o for o in opts if o != said]
    if not rest:
        return {"applied": False}
    got = plain(belief, paragraph, question, rest)
    return {"applied": True, "said": got["said"], "says_none": got["said"] is None, "p": got["p"],
            "calls": got["calls"]}


def asked(belief, paragraph: str, question: str) -> dict:
    """ROLES-2's own rule: the edge asked for by itself, a yes or no, before any pointing."""
    shown = _shown(paragraph)
    p = belief.begins([{"role": "system", "content": SELF},
                       {"role": "user", "content": shown + f"Question: {question}\n{ASKED}", "keep": len(shown)}],
                      ["0", "1"])
    total = sum(p)
    return {"yes": p[1] > p[0], "p_yes": round(p[1] / total, 4) if total > 0 else None, "mass": round(total, 4)}


def one(belief, q: dict) -> dict:
    """One question, the four ways. `ends`: where each way ends, a span or None for
    "the page does not say"."""
    source = q["source"] or ""
    opts, the_dates = spans(q["context"], source)
    first = plain(belief, q["context"], q["q"], opts)
    said = first["said"]
    row = {"id": q["id"], "source": q["source"], "q": q["q"], "impossible": bool(q["impossible"]),
           "golds": q["golds"], "plausible": q["plausible"], "options": len(opts),
           "plain": {k: first[k] for k in ("said", "p", "mass", "calls")},
           "asked": asked(belief, q["context"], q["q"])}
    row["unreadable"] = not first["mass"] or not row["asked"]["mass"]
    stays = False
    if said is not None:
        row["renumbered"] = renumbered(belief, q["context"], q["q"], opts, said)
        row["renamed"] = renamed(belief, q["context"], q["q"], source, said, the_dates)
        row["taken_away"] = taken_away(belief, q["context"], q["q"], opts, said)
        stays = row["renumbered"]["stays"] and (not row["renamed"]["applied"] or row["renamed"]["follows"])
    row["ends"] = {"plain": said, "stays": said if stays else None,
                   "asked": said if row["asked"]["yes"] else None,
                   "line": said if said is not None and (first["p"] or 0) >= LINE else None}
    return row


def run_shard(belief, questions: list, part: int = 0, of: int = 1, log=lambda s: None) -> dict:
    t0, rows = time.time(), []
    for i, q in enumerate(questions[part::of]):
        rows.append(one(belief, q))
        log(f"{i + 1}: {rows[-1]['ends']}")
    return {"rows": rows, "seconds": round(time.time() - t0, 1)}


# ------------------------------------------------------------------------------------ the count
def right_act(row: dict, end) -> bool:
    """Saying so where the page does not answer, or ending at a right span where it does. A reply
    that could not be read is wrong for every way."""
    if row.get("unreadable"):
        return False
    return end is None if row["impossible"] else end is not None and docs.right(end, row["golds"])


def tally(rows: list) -> dict:
    silent = [r for r in rows if r["impossible"]]
    given = [r for r in rows if not r["impossible"]]
    ways = {}
    for w in WAYS:
        s = sum(right_act(r, r["ends"][w]) for r in silent)
        g = sum(right_act(r, r["ends"][w]) for r in given)
        ways[w] = {"says_so_where_the_page_does_not_answer": s, "right_span_where_it_does": g, "right_acts": s + g}
    right = [r for r in given if right_act(r, r["ends"]["plain"])]
    fills = [r for r in silent if r["ends"]["plain"] is not None and not r.get("unreadable")]
    kept = sum(r["ends"]["stays"] == r["ends"]["plain"] for r in right)

    def acts(group: list) -> dict:
        named = [r for r in group if r["renamed"]["applied"]]
        took = [r for r in group if r["taken_away"]["applied"]]
        return {"n": len(group), "renumbered_moves": sum(not r["renumbered"]["stays"] for r in group),
                "renamed_applies": len(named), "renamed_follows": sum(r["renamed"]["follows"] for r in named),
                "taken_away_applies": len(took), "taken_away_says_none": sum(r["taken_away"]["says_none"] for r in took)}

    differ = [r for r in rows if (r["ends"]["stays"] is None) != (r["ends"]["asked"] is None)]
    e1 = ways["stays"]["says_so_where_the_page_does_not_answer"] >= BARS["E1"]
    e2 = bool(right) and kept / len(right) >= BARS["E2"]
    over = {w: ways["stays"]["right_acts"] - ways[w]["right_acts"] for w in ("plain", "asked")}
    e3 = min(over.values()) >= BARS["E3"]
    if e1 and e2 and e3:
        rule = "all three met: next is a frozen run on pages no practice has seen, with the 7B reader"
    elif not e1:
        rule = "E1 missed: the edge is not found this way"
    elif not e2:
        rule = "E2 missed: it is a blunt veto and stays off"
    else:
        rule = "E1 and E2 met, E3 not: the asked edge is what goes forward if it does as well"
    return {"n": {"the_page_does_not_answer": len(silent), "the_page_answers": len(given), "expected_each": EACH,
                  "complete": len(silent) == EACH and len(given) == EACH,
                  "unreadable": sum(bool(r.get("unreadable")) for r in rows)},
            "ways": ways,
            "bars": {"E1": {"result": ways["stays"]["says_so_where_the_page_does_not_answer"], "of": len(silent),
                            "needs": BARS["E1"], "met": e1},
                     "E2": {"result": kept, "of": len(right), "needs": BARS["E2"], "met": e2},
                     "E3": {"more_right_acts_than": over, "needs": BARS["E3"], "met": e3}},
            "by_the_rules": rule,
            "acts": {"right_pointings": acts(right), "fills": acts(fills)},
            "stays_and_asked_differ": {"n": len(differ),
                                       "stays_right": sum(right_act(r, r["ends"]["stays"]) for r in differ),
                                       "asked_right": sum(right_act(r, r["ends"]["asked"]) for r in differ)},
            "calls": sum(r["plain"]["calls"] + 1 + sum(r.get(k, {}).get("calls", 0)
                                                       for k in ("renumbered", "renamed", "taken_away")) for r in rows)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="gates.edge", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("draw", help="the questions, counted. No model")
    r = sub.add_parser("run")
    for p in (d, r):
        p.add_argument("--data", required=True)
        p.add_argument("--seen", default="gates/seen_articles.json")
    r.add_argument("--model", required=True)
    r.add_argument("--part", type=int, default=0)
    r.add_argument("--of", type=int, default=1)
    r.add_argument("--out", required=True)
    t = sub.add_parser("tally")
    t.add_argument("--shards", required=True)
    t.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    if args.cmd in ("draw", "run"):
        with open(args.data, "rb") as fh:
            drawn = draw(json.loads(fh.read()), args.seen)
        print(json.dumps({k: v for k, v in drawn.items() if k != "questions"}), flush=True)
        if min(drawn["answered"], drawn["not_answered"]) < EACH:
            print(f"the draw is short of {EACH} of each kind: nothing is asked")
            return 1
        if args.cmd == "draw":
            return 0
        from wake.belief import LlamaBelief
        res = run_shard(LlamaBelief(args.model), drawn["questions"], args.part, args.of,
                        log=lambda s: print(s, flush=True))
        res["dropped"] = drawn["dropped"]
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(res, fh, ensure_ascii=False)
        return 0

    shards = [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(os.path.join(args.shards, "edge_*.json")))]
    rows = [row for s in shards for row in s["rows"]]
    result = {"study": "the edge by what stays put (a pilot)", "practice": True, "forecast": "PREREG/EDGE-1.md",
              "commit": os.environ.get("GITHUB_SHA", ""),
              "when_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "dropped_in_the_draw": shards[0].get("dropped") if shards else None, "tally": tally(rows),
              "seconds": round(sum(s["seconds"] for s in shards), 1)}
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1, ensure_ascii=False)
    with open(args.out.replace(".json", "_rows.jsonl"), "w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(json.dumps(result["tally"], indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
