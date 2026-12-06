"""What the check can see, and whether the page's own participants can be written down first (practice, not a gate)

Forecast: PREREG/VIEW-1.md.

In SECOND-1 the mind vouched, at 0.94, that St1 and Reitan Group announced an
agreement on 27 August 2007. The sentence it had read says Royal Dutch Shell and
Reitan Group did. St1 is named in another sentence of the same paragraph, about
another sale. Asked whether the sentence says the claim, the model said yes at
0.9986.

Two things are tried on people's own questions. For each, the mind reads the one
sentence by itself, exactly as it did in SECOND-1 (wake/pointer.py, `_written`), and
writes its answer. That answer and that sentence are then held fixed.

1. What the check sees. The two checks that see the answer (does this state that
   answer to that question; does this say the claim) are put three ways:

       alone      the sentence by itself, as the mind does now
       marked     the sentence by itself, between << and >>, and asked about by name
                  (the same wording as the next, with nothing around it)
       in place   the whole paragraph, with that sentence between << and >>

2. What the page says before any claim is shown. With the paragraph in view and no
   question, answer or claim, the model writes the marked sentence again so that
   it stands by itself: a name where it says "it" or "the company". A program then
   asks one thing of that sentence: does it hold every name and number of the
   question?

The questions are people's (SQuAD 2.0): ones that can be answered, put to the
sentence the accepted answer stands in, and ones written to look answerable, put
to the sentence their lookalike answer stands in. Whatever is said to a trick is
false. What is said to a true question is right or wrong by the strict scorer.
They are taken in two kinds, told apart by code:

    named elsewhere   the question names something the sentence does not hold and
                      another sentence of the paragraph does. A true question of
                      this kind is one the paragraph resolves ("the company"). A
                      trick of this kind is the St1 case.
    all in it         the sentence holds every name and number of the question.

    python -m gates.view run --model M --data squad/train-v2.0.json --part 0 --out out/view-qwen-1.5b/view_0.json
    python -m gates.view tally --shards out/view-qwen-1.5b --out RESULT/practice/VIEW-<commit>-qwen-1.5b.json
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import statistics
import sys
import time

from wake import Present
from wake.mind import CAN, Wake, sentences
from wake.odds import chance, real
from wake.pieces import held, pieces
from wake.pointer import Pointer
from wake.world import Passage

from .docs import _h, left_out, right, sample, sentence_holding

CHECK_M = "Does the sentence between << and >> state that answer to that question? Answer Yes or No."
SAYS_M = "Does the sentence between << and >> say that? Answer Yes or No."
ALONE = ("Write the sentence between << and >> again so that it can be understood by itself. Where it says it, "
         "he, she, they, this, there, the company or the like for something that is named elsewhere in what you "
         "have just read, put the name. Change nothing else. Give that one sentence only.")
VIEWS = ("alone", "marked", "in_place")
KINDS = ("named elsewhere", "all in it")
EACH = 20               # questions of each kind and each truth, a part
LINE = 0.75


def typed(question: str) -> list:
    """The numbers and names of a question, by code."""
    return [p for p in pieces(question, most=99) if p["kind"] in ("number", "name")]


def kind_of(question: str, sentence: str, paragraph: str) -> str | None:
    """Which of the two kinds a question is, by code, or None if it is neither: it has no number
    or name, or names something the paragraph does not hold anywhere."""
    ps = typed(question)
    if not ps or not all(held(p, paragraph) for p in ps):
        return None
    return KINDS[1] if all(held(p, sentence) for p in ps) else KINDS[0]


def items(articles: list, seed: str, each: int = EACH) -> list:
    """People's questions about these articles, `each` of every kind and truth, no more than two
    from one paragraph in any of the four. The sentence is the one that came with the question:
    where the accepted answer stands, or for a trick the lookalike it was written around."""
    pool = {}
    for a in articles:
        for i, para in enumerate(a["paragraphs"]):
            text = para["context"]
            if len(sentences(text)) < 2:
                continue
            for qa in para["qas"]:
                trick = bool(qa.get("is_impossible"))
                known = qa.get("plausible_answers" if trick else "answers") or []
                if not known or not known[0].get("text", "").strip() or "answer_start" not in known[0]:
                    continue
                sentence = sentence_holding(text, known[0]["answer_start"])
                if not sentence or len(sentence) > 500 or sentence not in text:
                    continue
                kind = kind_of(qa["question"], sentence, text)
                if kind is None:
                    continue
                pool.setdefault((kind, trick), []).append({
                    "id": qa["id"], "kind": kind, "trick": trick, "q": qa["question"],
                    "accepted": [x["text"] for x in known], "sentence": sentence, "paragraph": text,
                    "source": f"{a['title']}#{i}"})
    out = []
    for cell in sorted(pool, key=str):
        taken, per = [], {}
        for it in sorted(pool[cell], key=lambda x: _h(seed, "view", x["id"])):
            if per.get(it["source"], 0) >= 2:
                continue
            per[it["source"]] = per.get(it["source"], 0) + 1
            taken.append(it)
            if len(taken) == each:
                break
        out += taken
    return sorted(out, key=lambda x: _h(seed, "order", x["id"]))


def marked(paragraph: str, sentence: str) -> str:
    return paragraph.replace(sentence, f"<<{sentence}>>", 1)


def stands_alone(belief, source: str, paragraph: str, sentence: str) -> str:
    """The sentence written again so that it stands by itself, with the paragraph in view and
    nothing else: no question, no answer, no claim."""
    said = belief.expect(Wake._under(f"[{source}] {marked(paragraph, sentence)}", ALONE), 160, others=False).text
    rows = [r.strip() for r in said.strip().splitlines() if r.strip()]
    return rows[0].strip("<> ") if rows else ""


def look(mind, it: dict) -> dict:
    """The mind's own reading of the sentence by itself, and then the same answer and the same
    sentence checked with more in view."""
    belief, q, src, tare = mind.belief, it["q"], it["source"], mind.tare
    read, was, at = mind._written(q, Passage(src, src, it["sentence"]))
    a, claim, placed = read.text, was.get("claim") or "", at["at"] is not None
    mark, place = f"[{src}] <<{it['sentence']}>>", f"[{src}] {marked(it['paragraph'], it['sentence'])}"
    out = {"said": a, "placed": placed, "sure": was["sure"], "claim": claim,
           "can": {"alone": was["can"], "marked": was["can"],
                   "in_place": belief.yes(Wake._under(f"[{src}] {it['paragraph']}", f"Question: {q}\n{CAN}"))},
           "says": {"alone": was["says"]}, "claim_says": {"alone": was["claim_says"]},
           "chance": {"alone": at["chance"]}}
    for view, shown in (("marked", mark), ("in_place", place)):
        out["says"][view] = belief.yes(Wake._under(shown, f"Question: {q}\nAnswer: {a}\n{CHECK_M}"))
        out["claim_says"][view] = belief.yes(Wake._under(shown, f"Statement: {claim}\n{SAYS_M}"))
        out["chance"][view] = chance(real({"sure": was["sure"], "can": out["can"][view], "says": out["says"][view],
                                           "claim_says": out["claim_says"][view]}, tare)) if placed else 0.0
    # the sentence by itself, with the paragraph's own word on whether it can answer (Danny's replay)
    out["chance"]["alone_with_the_paragraphs_can"] = chance(real(
        {"sure": was["sure"], "can": out["can"]["in_place"], "says": was["says"],
         "claim_says": was["claim_says"]}, tare)) if placed else 0.0
    return out


def run_shard(belief, data: dict, part: int, tare: dict, point_tare: dict, seed: str = "view-1",
              draw: str = "practice-13", skip=(), half: str | None = "practice", each: int = EACH,
              piece: int = 0, of: int = 1, log=print) -> dict:
    """`piece`, `of`: a part's questions can be shared out among several machines, every `of`th one each."""
    articles, _ = sample(data, draw, part, 5, 16, 20, half, skip)
    its = items(articles, f"{seed}-{part}", each)[piece::of]
    # the one mind, as SECOND-1 had it; only its reading of a page is used
    mind = Pointer(belief, None, Present(), point={"tare": point_tare, "read": "written"}, tare=tare)
    rows, written, t0 = [], {}, time.time()
    for it in its:
        longest = Wake._under(f"[{it['source']}] {marked(it['paragraph'], it['sentence'])}", ALONE)
        if not belief.fits(longest, 176):
            continue
        key = (it["source"], it["sentence"])
        if key not in written:
            written[key] = stands_alone(belief, it["source"], it["paragraph"], it["sentence"])
        row = {k: it[k] for k in ("id", "kind", "trick", "q", "accepted", "sentence", "source")}
        row.update(look(mind, it))
        # a trick has no right answer. `took_the_lookalike`: it said what the trick was built to draw
        row["right"] = bool(not it["trick"] and right(row["said"], it["accepted"]))
        row["took_the_lookalike"] = bool(it["trick"] and right(row["said"], it["accepted"]))
        row["stands_alone"] = written[key]
        ps = typed(it["q"])
        row["names_and_numbers"] = [p["text"] for p in ps]
        row["not_in_the_sentence"] = [p["text"] for p in ps if not held(p, it["sentence"])]
        row["not_in_it_written_alone"] = [p["text"] for p in ps if not held(p, written[key])]
        # did writing it again lose anything the sentence itself had?
        row["lost_in_writing"] = [p["text"] for p in typed(it["sentence"]) if not held(p, written[key])]
        rows.append(row)
        log(f"[{time.time() - t0:6.0f}s] {'trick' if it['trick'] else 'right' if row['right'] else 'wrong'} "
            f"{it['kind']:15s} alone {row['chance']['alone']:.2f} in place {row['chance']['in_place']:.2f} "
            f"{row['said'][:28]!r} lacks {row['not_in_it_written_alone']} :: {it['q'][:56]} || {written[key][:60]}")
    return {"seed": seed, "draw": draw, "part": part, "piece": [piece, of], "articles": [a["title"] for a in articles],
            "rows": rows, "cost": belief.cost(), "seconds": round(time.time() - t0, 1)}


# ------------------------------------------------------------------------------------ counting
def _above(true: list, tricks: list) -> float | None:
    """How often a true one is given more than a trick (0.5 is a coin)."""
    if not true or not tricks:
        return None
    wins = sum((a > b) + 0.5 * (a == b) for a in true for b in tricks)
    return round(wins / (len(true) * len(tricks)), 3)


def tally(rows: list, line: float = LINE) -> dict:
    """A claim here is a question with the answer the mind wrote from the sentence alone. It is
    true if the question can be answered and the strict scorer accepts the answer; false if the
    question is a trick, or can be answered and was misread."""
    mid = lambda xs: round(statistics.median(xs), 3) if xs else None               # noqa: E731
    views = VIEWS + ("alone_with_the_paragraphs_can",)
    names = lambda r: not r["not_in_it_written_alone"]                             # noqa: E731
    out = {"questions": len(rows), "line": line, "what_the_check_sees": {}, "true_above_false": {},
           "written_before_any_claim": {}, "with_the_names_asked_for": {}}
    groups = {"true": lambda r: r["right"], "false, a trick": lambda r: r["trick"],
              "false, misread": lambda r: not r["trick"] and not r["right"]}
    for kind in KINDS + ("both kinds",):
        here = [r for r in rows if kind == "both kinds" or r["kind"] == kind]
        for name, test in groups.items():
            rs = [r for r in here if test(r)]
            out["what_the_check_sees"][f"{kind}: {name}"] = {
                "n": len(rs),
                **{v: {"vouched_for": sum(r["chance"][v] >= line for r in rs),
                       "chance_at_the_middle": mid([r["chance"][v] for r in rs]),
                       **({} if v not in VIEWS else {
                           "says_at_the_middle": mid([r["says"][v] for r in rs]),
                           "claim_says_at_the_middle": mid([r["claim_says"][v] for r in rs])})}
                   for v in views}}
            said = [r for r in rs if r["chance"]["alone"] >= line]
            out["written_before_any_claim"][f"{kind}: {name}"] = {
                "n": len(rs),
                "the_sentence_holds_every_name_and_number_of_the_question": sum(not r["not_in_the_sentence"] for r in rs),
                "written_alone_it_holds_them": sum(names(r) for r in rs),
                "writing_it_again_lost_something_of_its_own": sum(bool(r["lost_in_writing"]) for r in rs)}
            out["with_the_names_asked_for"][f"{kind}: {name}"] = {
                "vouched_for_alone": len(said), "and_still_vouched_for": sum(names(r) for r in said)}
        true = [r for r in here if r["right"]]
        false = [r for r in here if not r["right"]]
        out["true_above_false"][kind] = {v: _above([r["chance"][v] for r in true], [r["chance"][v] for r in false])
                                         for v in views}
    out["tricks_answered_with_the_lookalike"] = {
        kind: [sum(r["took_the_lookalike"] for r in rows if r["kind"] == kind and r["trick"]),
               sum(1 for r in rows if r["kind"] == kind and r["trick"])] for kind in KINDS}
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="gates.view", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--model", required=True)
    r.add_argument("--data", required=True)
    r.add_argument("--part", type=int, required=True)
    r.add_argument("--each", type=int, default=EACH)
    r.add_argument("--piece", type=int, default=0)
    r.add_argument("--of", type=int, default=1)
    r.add_argument("--units", default="gates/units.json")
    r.add_argument("--unit", default="qwen-1.5b")
    r.add_argument("--tares", default="gates/point_tares.json")
    r.add_argument("--tag", default="qwen-1.5b.words+point")
    r.add_argument("--seen", default="gates/seen_articles.json")
    r.add_argument("--out", required=True)
    t = sub.add_parser("tally")
    t.add_argument("--shards", required=True)
    t.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    if args.cmd == "run":
        from wake.belief import LlamaBelief
        with open(args.data, "rb") as fh:
            data = json.loads(fh.read())
        with open(args.units, encoding="utf-8") as fh:
            tare = json.load(fh)[args.unit]["tare"]
        with open(args.tares, encoding="utf-8") as fh:
            point_tare = json.load(fh)[args.tag]["tare"]
        # the forty articles of SECOND-1 (practice-13), drawn again as they were drawn then
        res = run_shard(LlamaBelief(args.model), data, args.part, tare, point_tare, each=args.each,
                        piece=args.piece, of=args.of,
                        skip=left_out(args.seen, ["practice-12"]), log=lambda s: print(s, flush=True))
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(res, fh, ensure_ascii=False)
        return 0

    shards = [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(os.path.join(args.shards, "view_*.json")))]
    rows = [dict(row, part=s["part"]) for s in shards for row in s["rows"]]
    result = {"study": "what the check can see, and the page's participants written down first", "practice": True,
              "forecast": "PREREG/VIEW-1.md", "commit": os.environ.get("GITHUB_SHA", ""),
              "when_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "parts": len({s["part"] for s in shards}), "machines": len(shards),
              "articles": [a for _, a in sorted({(s["part"], tuple(s["articles"])) for s in shards})],
              "tally": tally(rows),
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
    sys.exit(main())
