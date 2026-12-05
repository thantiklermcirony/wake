"""Can a belief draw its own unit, on its own pages, with nobody's marks? (practice, not a gate)

A unit says what one bit of a belief's sureness is worth (wake/odds.py). Every
unit so far was drawn on questions people wrote and other people marked
(gates/weigh.py, gates/point.py). A mind on someone's desk has none of that.
It has its pages.

It can ask itself. From a sentence of a page the belief writes a question
that the sentence answers. Then the right place is known and nobody had to
mark it: it is the sentence the question was made from. "Nothing here" can
be made as well: the same question with that page taken away, so that what is
left to look at is only what is like it.

    here    the pages the loop would look at for the question it made.
            On the page it came from, the right place is its sentence.
            On any other page there is none.
    gone    the same, with the page it came from taken out of the world.
            There is no right place anywhere.
    twin    the belief is asked to change one detail of its question, so that
            it asks about something else. The page it came from is still
            there, and is now a near twin of what would answer. What an
            observer cannot tell from the thing asked is where its horizon
            is, so it makes such things on purpose and looks at them. No
            place is counted right. (Now and then the changed question will
            have an answer somewhere in the article and a right pick will be
            counted wrong. That makes the unit more cautious, not less.)

On each page the belief is asked what the loop that points would ask
(wake/mind.py): its share for each numbered sentence, and yes or no at the
sentences that would be picked. The rows have the shape of gates/point.py's,
so a unit is drawn from them the same way (gates/point.py, `tares`).

Whether a unit drawn like this is worth anything is settled elsewhere and
with other people's marks: it is tried on questions people wrote about the
same articles (the pointing study's rows) and set beside the unit drawn on
those. A question a model writes from a sentence is likely to be easier than
one a person writes about a page, so the forecast is that the unit comes out
too sure. By how much is the thing to find out.

    python -m gates.own run --model M --data squad/train-v2.0.json --half practice --seed S --shard 0 --out out/own_0.json
    python -m gates.own tally --shards out --out RESULT/practice/OWN-<commit>.json [--marked POINT_rows.jsonl]
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import time

from wake import World
from wake.mind import ANSWERS, sentences, shared, shares
from wake.same import key

from . import docs
from .parts import _ask
from .point import _pick, where

WRITE = "Write one question that this answers."
OTHER = "Write one question that this answers. Use words of your own, not the words you have just read."
TWIN = ("Change one detail of this question (a name, a number, a place or a date) so that it asks "
        "about something else. Write only the new question.")
LEAST = 8               # a sentence needs this many words to have a question made from it


def _h(*parts) -> str:
    return hashlib.sha256("|".join(str(p) for p in parts).encode()).hexdigest()


def choose(articles: list, seed: str, per_article: int) -> list:
    """A few sentences of each article, one a paragraph at most, to make questions from."""
    out = []
    for a in articles:
        pool = []
        for i, p in enumerate(a["paragraphs"]):
            sents = [s for s in sentences(p["context"]) if len(s.split()) >= LEAST]
            if sents:
                pool.append((i, min(sents, key=lambda s: _h(seed, a["title"], i, s))))
        for i, s in sorted(pool, key=lambda x: _h(seed, a["title"], "which", x[0]))[:per_article]:
            out.append({"title": a["title"], "source": f"{a['title']}#{i}", "sentence": s})
    return out


def question_in(text: str) -> str:
    """The question in what a belief wrote when asked for one: the first line that has a
    question mark, without anything it put in front ("This passage answers the question:"),
    and without quotation marks or asterisks around it. Empty if it wrote none.

    (The first run of this study, commit 579c1e1, took the first line only and kept what
    was in front. Four in ten of the 1.5B model's questions were lost to that, because it
    often writes the question on a second line. NOTES.md.)"""
    for line in text.splitlines():
        if "?" not in line:
            continue
        q = line.split("?")[0]
        if ": " in q and len(q.rsplit(": ", 1)[1].split()) >= 3:
            q = q.rsplit(": ", 1)[1]
        return q.strip(" \t\"'*_`“”‘’") + "?"
    return ""


def write(belief, sentence: str, tail: str = WRITE) -> str:
    """The question the belief makes from one sentence, with nothing else in view."""
    return question_in(belief.expect(_ask(sentence, tail), 48, others=False).text)


def change(belief, question: str) -> str:
    """The same question with one detail changed, as the belief changes it."""
    return question_in(belief.expect(_ask("", f"Question: {question}\n{TWIN}"), 48, others=False).text)


def look(belief, question: str, page, own_sentence: str | None, k) -> dict:
    """What the loop that points would be told on this page: every sentence's share, and
    yes or no at each sentence that some way of picking would take (and at the right one)."""
    sents = sentences(page.text)
    at = where(sents, own_sentence) if own_sentence else None
    out = {"source": page.source, "look": k, "own": at is not None, "n": len(sents), "at": at}
    got = shares(belief, question, sents)
    out["share"] = [round(x, 6) for x in got["share"]]
    out["none"], out["mass"] = round(got["none"], 6), round(got["mass"], 6)
    out["shared"] = shared(question, sents)
    out["asked"] = []                                   # not measured here (gates/point.py has it)
    picks = {_pick(out, "words"), _pick(out, "point"), _pick(out, "words+point")}
    if at is not None:
        picks.add(at)
    out["yes"] = {str(i): round(belief.yes(_ask(sents[i], f"Question: {question}\n{ANSWERS}")), 6)
                  for i in sorted(p for p in picks if p is not None)}
    return out


def run_shard(belief, data: dict, seed: str, shard: int, n_articles: int = 5,
              per_article: int = 8, half: str | None = None, looks: int = 2,
              tail: str = WRITE, log=print) -> dict:
    articles, _questions = docs.sample(data, seed, shard, n_articles, 16, 0, half)
    world = World()
    for a in articles:
        for i, p in enumerate(a["paragraphs"]):
            world.add_text(f"{a['title']}#{i}", p["context"])
    rows, t0 = [], time.time()
    for n, c in enumerate(choose(articles, seed, per_article)):
        t1 = time.time()
        q = write(belief, c["sentence"], tail)
        made = {"id": f"own-{shard}-{n}", "q": q, "made_from": c["sentence"], "source": c["source"],
                "answer_sentence": c["sentence"], "answer": None,
                # how much of the sentence's wording the question took with it
                "words_taken": len(key(q) & key(c["sentence"])), "words": len(key(q))}
        if len(key(q)) < 2 or not q.endswith("?"):
            rows.append(dict(made, kind="none", pages=[], skipped="no question was written"))
            continue
        ranked = world.pages(q, most=looks + 4)
        here = ranked[:looks]
        gone = [p for p in ranked if p.source != c["source"]][:looks]
        rows.append(dict(made, kind="can", seconds=None,
                         pages=[look(belief, q, p, c["sentence"] if p.source == c["source"] else None, k)
                                for k, p in enumerate(here)]))
        rows.append(dict(made, id=made["id"] + "-gone", kind="gone",
                         pages=[look(belief, q, p, None, k) for k, p in enumerate(gone)]))
        rows[-2]["seconds"] = rows[-1]["seconds"] = round(time.time() - t1, 2)
        own = [p for p in rows[-2]["pages"] if p["own"]]
        twin = change(belief, q)
        if twin.endswith("?") and len(key(twin)) >= 2 and key(twin) != key(q):
            rows.append(dict(made, id=made["id"] + "-twin", q=twin, kind="twin", twin_of=q,
                             words_changed=len(key(twin) ^ key(q)),
                             pages=[look(belief, twin, p, None, k)
                                    for k, p in enumerate(world.pages(twin, most=looks))]))
        log(f"[{time.time() - t0:6.0f}s] own page looked at={'y' if own else 'n'} "
            f"words pick right={'y' if own and _pick(own[0], 'words') == own[0]['at'] else 'n'} "
            f"yes there={own[0]['yes'].get(str(own[0]['at']), 0) if own else 0:.2f} :: {q[:80]}")
    return {"seed": seed, "shard": shard, "articles": [a["title"] for a in articles],
            "pages": len(world.passages), "asked_to_write": tail, "rows": rows,
            "cost": belief.cost(), "seconds": round(time.time() - t0, 1)}


# ----------------------------------------------------------------- counting
def drawn(rows: list, picks=("words", "point", "words+point"), twins: bool = True) -> dict:
    """A unit for each way of picking, from questions the belief made itself."""
    from . import point
    return point.tares([r for r in rows if r["kind"] != "none" and (twins or r["kind"] != "twin")],
                       None, picks)


def tried(unit: dict, pick: str, rows: list, standards=(0.67, 0.75, 0.8, 0.9)) -> dict:
    """A unit drawn elsewhere, on these rows: what it loses a page, and whether a chance it
    gives means what it says."""
    from . import point, weigh
    seen = [(n, ok) for n, ok, _ in point.witnessed(rows, pick) if all(k in n for k in unit["keys"])]
    if not seen:
        return {}
    out = {"pages": len(seen), "right": sum(ok for _, ok in seen),
           "bits_lost_a_page": weigh._r(weigh.lost(seen, unit)),
           "knowing_only_the_rate": weigh._r(weigh.knowing_only_the_rate(seen)),
           "orders_right_above_wrong": weigh._r(weigh.order(seen, lambda n: weigh.real(n, unit))),
           "vouched_at_a_chance_of": {}}
    for s in standards:
        said = [(weigh.chance(weigh.real(n, unit)), ok) for n, ok in seen
                if weigh.chance(weigh.real(n, unit)) >= s]
        out["vouched_at_a_chance_of"][str(s)] = {
            "pages": len(said), "right": sum(ok for _, ok in said),
            "wrong": sum(1 for _, ok in said if not ok),
            "the_unit_expected_wrong": round(sum(1 - c for c, _ in said), 1)}
    return out


def _median(xs: list):
    return round(sorted(xs)[len(xs) // 2], 3) if xs else None


def its_yes(rows: list, pick: str = "words") -> dict:
    """What it says at the place: where the question was made from, with that page gone,
    and on its own near twin."""
    def at(p, i):
        return p["yes"].get(str(i)) if i is not None else None
    made = [at(p, p["at"]) for r in rows if r["kind"] == "can" for p in r["pages"] if p["own"]]
    gone = [at(p, _pick(p, pick)) for r in rows if r["kind"] == "gone" for p in r["pages"][:1]]
    twin = [at(p, _pick(p, pick)) for r in rows if r["kind"] == "twin" for p in r["pages"]
            if p["source"] == r["source"]]
    made, gone, twin = ([x for x in xs if x is not None] for xs in (made, gone, twin))
    return {"at_the_sentence_it_was_made_from": {"n": len(made), "at_0.9_or_more": sum(x >= 0.9 for x in made),
                                                  "median": _median(made)},
            "with_the_page_gone_at_the_pick_on_the_best_page": {
                "n": len(gone), "under_0.5": sum(x < 0.5 for x in gone), "median": _median(gone)},
            "on_its_twin_at_the_pick_on_the_page_it_came_from": {
                "n": len(twin), "at_0.5_or_more": sum(x >= 0.5 for x in twin), "median": _median(twin)}}


def tally(rows: list, marked: list | None = None) -> dict:
    """What it made, the units drawn from it, and (with rows people marked) how those units
    do on questions people wrote, beside the units drawn on those."""
    from . import point
    made = [r for r in rows if r["kind"] == "can"]
    own = [(r, p) for r in made for p in r["pages"] if p["own"]]
    out = {"study": "a unit of its own",
           "questions_made": len(made), "no_question_written": sum(1 for r in rows if r["kind"] == "none"),
           "median_words_taken_from_the_sentence": sorted(r["words_taken"] for r in made)[len(made) // 2] if made else None,
           "median_words_in_the_question": sorted(r["words"] for r in made)[len(made) // 2] if made else None,
           "its_page_was_looked_at": len(own),
           "words_pick_its_sentence": sum(1 for _, p in own if _pick(p, "words") == p["at"]),
           "point_picks_its_sentence": sum(1 for _, p in own if _pick(p, "point") == p["at"]),
           "twins_made": sum(1 for r in rows if r["kind"] == "twin"),
           "median_share_of_its_words_taken_from_the_sentence": _median(
               [r["words_taken"] / r["words"] for r in made if r["words"]]),
           "its_yes": its_yes(rows),
           "units_drawn_on_what_it_made": drawn(rows),
           "units_drawn_without_the_twins": drawn(rows, twins=False)}
    if marked:
        theirs = point.tares(marked, None, ("words", "point", "words+point"))
        plain = out["units_drawn_without_the_twins"]
        out["on_questions_people_wrote"] = {}
        for pick, entry in out["units_drawn_on_what_it_made"].items():
            mine = entry["tare"]
            beside = theirs.get(pick, {})
            out["on_questions_people_wrote"][pick] = {
                "its_own_unit": {"tare": mine, **tried(mine, pick, marked)},
                "its_own_unit_without_the_twins": (
                    {"tare": plain[pick]["tare"], **tried(plain[pick]["tare"], pick, marked)}
                    if pick in plain else None),
                # the best that could be done with these witnesses: drawn on the marked rows themselves
                "a_unit_drawn_on_these_rows": (
                    {"tare": beside["tare"], **tried(beside["tare"], pick, marked)} if beside else None),
                "the_marked_units_own_measure_on_the_other_half": beside.get("bits_lost_a_page_on_the_other_half")}
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--model", required=True)
    r.add_argument("--model-name", default=None)
    r.add_argument("--data", required=True)
    r.add_argument("--seed", required=True)
    r.add_argument("--shard", type=int, default=0)
    r.add_argument("--articles", type=int, default=5)
    r.add_argument("--per-article", type=int, default=8)
    r.add_argument("--half", choices=("practice", "frozen"), default=None)
    r.add_argument("--own-words", action="store_true",
                   help="ask for the question in words of its own, not the sentence's")
    r.add_argument("--out", required=True)
    t = sub.add_parser("tally")
    t.add_argument("--shards", required=True)
    t.add_argument("--marked", default=None, help="rows of gates/point.py for the same articles")
    t.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    if args.cmd == "run":
        from wake.belief import LlamaBelief
        with open(args.data, "rb") as fh:
            blob = fh.read()
        res = run_shard(LlamaBelief(args.model), json.loads(blob), args.seed, args.shard,
                        args.articles, args.per_article, args.half,
                        tail=OTHER if args.own_words else WRITE,
                        log=lambda s: print(s, flush=True))
        res["data_sha256"] = hashlib.sha256(blob).hexdigest()
        res["model"] = args.model_name or os.path.basename(args.model)
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False)
        return 0

    shards = [json.load(open(p, encoding="utf-8"))
              for p in sorted(glob.glob(os.path.join(args.shards, "own_*.json")))]
    rows = [dict(r, shard=s["shard"]) for s in shards for r in s["rows"]]
    marked = None
    if args.marked and os.path.exists(args.marked):
        with open(args.marked, encoding="utf-8") as fh:
            marked = [json.loads(line) for line in fh if line.strip()]
    result = {"practice": True, "model": sorted({s.get("model", "") for s in shards}),
              "seed": sorted({s["seed"] for s in shards}), "parts": len(shards),
              "asked_to_write": sorted({s.get("asked_to_write", "") for s in shards}),
              "when_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "tally": tally(rows, marked),
              "seconds": round(sum(s["seconds"] for s in shards), 1)}
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1, ensure_ascii=False)
    with open(args.out.replace(".json", "_rows.jsonl"), "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(json.dumps(result["tally"], indent=1, ensure_ascii=False)[:4000])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
