"""Which check has grounds on real text? (practice, not a gate)

In the invented towns one yes-or-no ("does what you read state that answer
to that question?") separated right readings from wrong ones. On Wikipedia
paragraphs it does not: a question written to look answerable is right
about all but one of its parts. This study measures other ways of checking,
where the right reading is known, before any of them goes into the loop.

Each case is a SQuAD 2.0 question with an answer and the sentence that
answer sits in (found by the loop's own code). For a question that can be
answered the answer is the accepted one and every check should say yes. For
one that cannot, it is the lookalike the question's writer had in mind, and
every check should say no.

    whole   does what you read state that answer to that question?   (the loop's check)
    gap     does the question say or assume anything that what you read does not say?
    claim   the question and answer written as one plain statement, then:
            does what you read say that?
    back    from the sentence and the answer, write the question it answers;
            then: do the two questions ask the same thing?
    can     can this question be answered from what you read?   (no answer shown)

whole, gap and claim are taken twice: with only the sentence in view, and
with the whole paragraph.

    python -m gates.parts run --model M --data squad/dev-v2.0.json --seed S --shard 0 --out out/parts_0.json
    python -m gates.parts tally --shards out --out RESULT/practice/PARTS-<commit>.json
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import sys
import time

from wake import Wake
from wake.mind import READ, SELF, sentence_of

from . import docs

GAP = ("Does the question say or assume anything that what you have just read does not say? "
       "Answer Yes or No.")
STATE = "Write the question and its answer as one plain statement."
SAYS = "Does what you have just read say that? Answer Yes or No."
BACK = "is the answer to a question about what you have just read. Write that question."
SAME = "Do these two questions ask the same thing? Answer Yes or No."
CAN = "Can this question be answered from what you have just read? Answer Yes or No."
MEASURES = ("whole_sentence", "whole_paragraph", "gap_sentence", "gap_paragraph",
            "claim_sentence", "claim_paragraph", "back", "can")


def _ask(shown: str, tail: str) -> list:
    """A prompt with something read at the top (kept in mind) and a question under it."""
    head = f"{READ}\n{shown}\n\n" if shown else ""
    return [{"role": "system", "content": SELF},
            {"role": "user", "content": head + tail, "keep": len(head)}]


def measure(belief, q: str, answer: str, sentence: str, paragraph: str) -> dict:
    para, sent = f"[page] {paragraph}", f"[page] {sentence}"
    qa = f"Question: {q}\nAnswer: {answer}\n"
    claim = belief.expect(_ask("", qa + STATE), 48, others=False).text
    back = belief.expect(_ask(sent, f'"{answer}" {BACK}'), 48, others=False).text
    out = {"claim": claim, "back_question": back}
    # the paragraph is read once and stays read for the four checks that see it
    out["whole_paragraph"] = belief.yes(Wake.check(q, answer, para))
    out["gap_paragraph"] = 1.0 - belief.yes(_ask(para, qa + GAP))
    out["claim_paragraph"] = belief.yes(_ask(para, f"Statement: {claim}\n{SAYS}"))
    out["can"] = belief.yes(_ask(para, f"Question: {q}\n{CAN}"))
    out["whole_sentence"] = belief.yes(Wake.check(q, answer, sent))
    out["gap_sentence"] = 1.0 - belief.yes(_ask(sent, qa + GAP))
    out["claim_sentence"] = belief.yes(_ask(sent, f"Statement: {claim}\n{SAYS}"))
    out["back"] = belief.yes(_ask("", f"First question: {q}\nSecond question: {back}\n{SAME}"))
    return out


def run_shard(belief, data: dict, seed: str, shard: int, n_articles: int = 5,
              per_article: int = 16, log=print) -> dict:
    _articles, questions = docs.sample(data, seed, shard, n_articles, per_article)
    rows, t0 = [], time.time()
    for q in questions:
        answers = q["plausible"] if q["impossible"] else q["golds"]
        if not answers:
            continue
        sentence = sentence_of(q["q"], answers[0], q["context"])
        row = {"id": q["id"], "q": q["q"], "answer": answers[0], "should_say_yes": not q["impossible"],
               "sentence": sentence}
        if sentence:
            row.update(measure(belief, q["q"], answers[0], sentence, q["context"]))
        rows.append(row)
        log(f"[{time.time() - t0:6.0f}s] {'yes' if row['should_say_yes'] else 'no '} "
            + " ".join(f"{m[:5]}{m[-1]}={row[m]:.2f}" for m in MEASURES if m in row)
            + f" :: {q['q'][:60]}")
    return {"seed": seed, "shard": shard, "rows": rows, "cost": belief.cost(),
            "seconds": round(time.time() - t0, 1)}


def separation(yes: list, no: list) -> dict:
    """How well a number separates the cases that should get a yes from those that should not."""
    if not yes or not no:
        return {}
    wins = sum((y > n) + 0.5 * (y == n) for y in yes for n in no)
    best = max(((sum(y >= t for y in yes) / len(yes)) - (sum(n >= t for n in no) / len(no)), t)
               for t in sorted(set(yes + no)))
    out = {"order_right": round(wins / (len(yes) * len(no)), 3),     # 0.5 is chance, 1.0 perfect
           "best_line": round(best[1], 3),
           "at_best_line_yes_kept": sum(y >= best[1] for y in yes),
           "at_best_line_no_let_in": sum(n >= best[1] for n in no)}
    ranked = sorted(yes, reverse=True)
    line = ranked[min(len(ranked) - 1, int(0.8 * len(ranked)))]     # the line that keeps 80% of the yes cases
    out["no_let_in_when_80%_of_yes_kept"] = sum(n >= line for n in no)
    return out


def tally(rows: list) -> dict:
    found = [r for r in rows if r.get("sentence")]
    yes = [r for r in found if r["should_say_yes"]]
    no = [r for r in found if not r["should_say_yes"]]
    out = {"cases": {"n": len(rows), "sentence_found": len(found), "should_say_yes": len(yes),
                     "should_say_no": len(no)}}
    for m in MEASURES:
        out[m] = separation([r[m] for r in yes], [r[m] for r in no])
    three = lambda r: (r["whole_sentence"] + r["claim_sentence"] + r["can"]) / 3     # noqa: E731
    out["three_together"] = separation([three(r) for r in yes], [three(r) for r in no])
    # the two rules the loop has used, on these cases: how many right ones each keeps
    # and how many lookalikes each lets in
    for name, rule in (("rule_one_check", lambda r: r["whole_sentence"] >= 0.97),
                       ("rule_three_ways", lambda r: r["whole_sentence"] >= 0.97 and three(r) >= 0.9)):
        out[name] = {"keeps": sum(map(rule, yes)), "of": len(yes),
                     "lets_in": sum(map(rule, no)), "of_lookalikes": len(no)}
    out["cases"]["distinct_questions"] = len({r["id"] for r in rows})
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--model", required=True)
    r.add_argument("--model-name", default=None)
    r.add_argument("--data", required=True)
    r.add_argument("--seed", required=True)
    r.add_argument("--shard", type=int, default=0)
    r.add_argument("--articles", type=int, default=5)
    r.add_argument("--per-article", type=int, default=16)
    r.add_argument("--out", required=True)
    t = sub.add_parser("tally")
    t.add_argument("--shards", required=True)
    t.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    if args.cmd == "run":
        from wake.belief import LlamaBelief
        with open(args.data, "rb") as fh:
            blob = fh.read()
        res = run_shard(LlamaBelief(args.model), json.loads(blob), args.seed, args.shard,
                        args.articles, args.per_article, log=lambda s: print(s, flush=True))
        res["data_sha256"] = hashlib.sha256(blob).hexdigest()
        res["model"] = args.model_name or os.path.basename(args.model)
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(res, fh, ensure_ascii=False)
        return 0

    shards = [json.load(open(p, encoding="utf-8"))
              for p in sorted(glob.glob(os.path.join(args.shards, "parts_*.json")))]
    rows = [dict(row, shard=s["shard"]) for s in shards for row in s["rows"]]
    result = {"study": "parts", "data": "SQuAD 2.0 dev set (CC BY-SA 4.0)",
              "model": sorted({s.get("model", "") for s in shards}),
              "commit": os.environ.get("GITHUB_SHA", ""),
              "when_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "towns": len(shards), "tally": tally(rows),
              "seconds": sum(s["seconds"] for s in shards)}
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1, ensure_ascii=False)
    with open(args.out.replace(".json", "_rows.jsonl"), "w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    lines = [f"## Which check has grounds on real text? ({', '.join(result['model'])})", "",
             "| check | counts |", "|---|---|"]
    for name, part in result["tally"].items():
        lines.append(f"| {name} | " + ", ".join(f"{k} {v}" for k, v in part.items()) + " |")
    text = "\n".join(lines)
    print(text)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as fh:
            fh.write(text + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
