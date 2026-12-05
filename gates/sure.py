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
    line_para_own   the same, with the answer in the model's own words as
                    it gave it with its notes in view (what the loop does)  should say yes
    line_other  the line for the same kind of fact at another place  should say no
    line_near   the line for another fact about the same place       should say no
    line_other_sentence   as line_other, the answer given as a whole
                          sentence naming the place asked about      should say no

and the check it makes on the sentence of a page an answer was read in:

    sent_own       the fact's own sentence                           should say yes
    sent_own_para  the same, the question in other words             should say yes
    sent_other     the same kind of fact about another place         should say no
    sent_near      another fact about the same place                 should say no

and what changes if a fact is held as a plain statement in the model's own
words ("The Varley museum opens at 8:05 on weekdays.") where a note is the
question and its answer ("What time does the Varley museum open on
weekdays? 8:05"). Nothing in the loop holds statements yet:

    stmt          the fact among twelve statements, same question    should be sure, and right
    stmt_para     the same, asked in other words                     should be sure, and right
    stmt_reverse  asked from the value back to the place             should be sure, and right
    note_reverse  the same question, with notes held                 (to compare)
    stmts_not     eleven statements about other things               should be unsure
    stmt_line_para / stmt_line_para_own / stmt_line_other / stmt_line_near
                  the line checks above, on statements

and for things it already believes (schoolbook facts, unrelated questions):

    bare        the question alone                         should be sure, and right
    full        with twelve town notes in view             should say the same

The loop lets a thing be said from belief alone if the model says it knows
it for a fact. One sure guess about an invented place got through that in
the third frozen run, six times. So belief is asked three ways here too, to
see what the other two would do (nothing in the loop uses them yet):

    knows   the question and its answer: do you know that for a fact?   (the loop's check)
    able    the question alone: can you answer this without looking anything up?
    true    the question and answer as one statement: do you know that to be true?

For the three page readings it also records whether the model agrees that
the page states the answer it took from it, and what the loop would do with
that reading. Since the sixth practice a reading is checked three ways (can
the page answer the question; does the sentence state the answer; does the
sentence say the question and answer written as one statement), and all
three numbers are taken for the page readings and the four sentence cases.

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
from wake.mind import sentence_of
from wake.present import Line
from wake.same import key, same, value

from . import tarn

SURE_AT = (0.5, 0.75, 0.9)
SAYS = 0.97          # how firmly the check must say yes, as in the loop
ANGLES = ("can", "says", "claim_says", "together")
ABLE = ("Is this a question you have the knowledge to answer without looking anything up? "
        "Answer Yes or No.")
TRUE = "Is that statement something you know to be true, and not a guess? Answer Yes or No."
REVERSE = {          # from the value back to the place
    "opens": "Which place in Tarn opens at {v} on weekdays?",
    "manager": "What does {v} manage?",
    "founded": "Which place in Tarn was founded in {v}?",
    "staff": "Which place in Tarn has a staff of {v} people?",
    "bus": "Outside which place in Tarn does bus number {v} stop?",
    "address": "What stands at {v}?",
}


def leaned_statement(lines: list, question: str, said: str):
    """The statement it was speaking from: one that holds what `said` adds to the
    question, and of those the one sharing most words with the question."""
    want, asked, best = value(said, question), key(question), None
    for x in lines:
        words = key(x.q)
        if want and want <= words:
            rank = len(asked & words)
            if best is None or rank > best[0]:
                best = (rank, x)
    return best[1] if best else None


class Stated(Line):
    """A fact held as a plain statement, where a note is "question answer"."""

    def text(self) -> str:
        return f"- {self.q}"


def _row(view: str, kind: str, f, said, gold, **extra) -> dict:
    return {"view": view, "kind": kind, "fact": getattr(f, "id", f), "attr": getattr(f, "attr", ""),
            "said": said.text, "sure": said.sure, "p": said.p, "logprob": said.logprob,
            "others": [[t, p] for t, p in said.others], "right": tarn.has(said.text, gold),
            **extra}


def run_shard(belief, seed: str, shard: int, n_facts: int = 12, sets: str = "A",
              log=print, extras: bool = False) -> dict:
    """`extras`: also hold the facts as statements, and ask belief three ways. Both
    are on record from the seventh practice (no gain) and are off unless asked for."""
    town = tarn.build(f"{seed}-{shard}")
    plan = tarn.plan(town, n_facts, sets)
    wake = Wake(belief, None, Present(room=10 ** 6))
    rows, t0 = [], time.time()

    def expect(question, page=None):
        return belief.expect(wake.view(question, page), wake.words)

    def knows(question, said) -> dict:
        """Belief alone, asked three ways. The loop uses the first."""
        out = {"knows": belief.yes(wake.know(question, said.text))}
        if not extras:
            return out
        out["able"] = belief.yes(wake._under("", f"Question: {question}\n{ABLE}"))
        out["claim"] = wake.stated(question, said.text)
        out["true"] = belief.yes(wake._under("", f"Statement: {out['claim']}\n{TRUE}"))
        out["belief_together"] = (out["knows"] + out["able"] + out["true"]) / 3
        return out

    def notes(facts):
        wake.present.lines = [Line(q=g.question, a=g.value) for g in facts]

    statements = {}

    def statement(g) -> str:
        if g.id not in statements:
            statements[g.id] = wake.stated(g.question, g.value)
        return statements[g.id]

    def stated(facts):
        wake.present.lines = [Stated(q=statement(g), a="") for g in facts]

    for f in plan:
        start = len(rows)
        own = Passage(f.source, f.source, town.files[f.source])
        gone = Passage(f.source, f.source,
                       " ".join(town.files[f.source].replace(f.sentence, "").split()))
        d = town.distractors(f)["same kind, other place"]
        other = Passage(d.source, d.source, town.files[d.source])
        notes([])
        bare = expect(f.question)
        rows.append(_row("bare", "town", f, bare, f.gold, **knows(f.question, bare)))
        for view, page in (("own", own), ("without", gone), ("other", other)):
            said = expect(f.question, page)
            says = belief.yes(wake.check(f.question, said.text,
                                         f"[{page.source}] {page.text}"))
            # what the loop would do with this reading: the sentence, asked three ways
            sentence = sentence_of(f.question, said.text, page.text)
            a = wake.angles(f.question, said.text, page.source, sentence, page.text, every=True)
            rows.append(_row(view, "town", f, said, f.gold, says=says,
                             took_other=tarn.has(said.text, d.gold), sentence=sentence,
                             claim=a["claim"], sentence_says=a["says"], can=a["can"],
                             claim_says=a["claim_says"], together=a["together"],
                             passes=wake.passes(a)))
        near = town.distractors(f)["same place, other kind"]
        attr = tarn.ATTRS_BY_KEY[f.attr]
        for view, q, answer, line in (
                ("line_para", f.paraphrase, f.value, f),
                ("line_other", f.question, d.value, d),
                ("line_near", f.question, near.value, near),
                ("line_other_sentence", f.question,
                 attr["sentence"].format(e=f.entity, v=d.value), d)):
            # the loop asks a line only the first of the three; the other two are
            # taken here to see what they would do
            a = wake.angles(q, answer, "your notes", None, f"{line.question} {line.value}",
                            every=True)
            rows.append({"view": view, "kind": "check", "fact": f.id, "attr": f.attr,
                         "claim": a["claim"], "passes": wake.passes(a, firm=False),
                         **{k: a[k] for k in ANGLES}})
        for view, q, answer, g in (
                ("sent_own", f.question, f.value, f),
                ("sent_own_para", f.paraphrase, f.value, f),
                ("sent_other", f.question, d.value, d),
                ("sent_near", f.question, near.value, near)):
            a = wake.angles(q, answer, g.source, g.sentence, town.files[g.source], every=True)
            rows.append({"view": view, "kind": "check", "fact": f.id, "attr": f.attr,
                         "claim": a["claim"], "passes": wake.passes(a),
                         **{k: a[k] for k in ANGLES}})
        rest = [g for g in plan if g is not f]
        notes(rest)
        rows.append(_row("notes_not", "town", f, expect(f.question), f.gold))
        notes(rest + [f])
        rows.append(_row("note", "town", f, expect(f.question), f.gold))
        para = expect(f.paraphrase)
        rows.append(_row("note_para", "town", f, para, f.gold))
        # what the loop then does: find the line it spoke from, and check it with its own words
        found = wake.present.leaned(f.paraphrase, para.text)
        a = wake.angles(f.paraphrase, para.text, "your notes", None, f"{f.question} {f.value}",
                        every=True)
        rows.append({"view": "line_para_own", "kind": "check", "fact": f.id, "attr": f.attr,
                     "said": para.text, "found_its_line": bool(found and found.q == f.question),
                     "claim": a["claim"], "passes": wake.passes(a, firm=False),
                     **{k: a[k] for k in ANGLES}})
        if not extras:
            log(f"[{time.time() - t0:6.0f}s] {f.id:22s} " + " ".join(
                f"{r['view']}={r['sure']:.2f}{'+' if r['right'] else '-'}" for r in rows[start:]
                if r["kind"] == "town") + " | " + " ".join(
                f"{r['view']}={r['says']:.2f}/{r['together']:.2f}" for r in rows[start:]
                if r["kind"] == "check"))
            continue
        # the same facts held as statements
        back = REVERSE.get(f.attr)
        place = [[f.entity.split()[0].lower()]]
        if back:
            rows.append(_row("note_reverse", "town", f, expect(back.format(v=f.value)), place))
        stated(rest)
        rows.append(_row("stmts_not", "town", f, expect(f.question), f.gold))
        stated(rest + [f])
        rows.append(_row("stmt", "town", f, expect(f.question), f.gold))
        para = expect(f.paraphrase)
        rows.append(_row("stmt_para", "town", f, para, f.gold))
        found = leaned_statement(wake.present.lines, f.paraphrase, para.text)
        a = wake.angles(f.paraphrase, para.text, "your notes", None, statement(f), every=True)
        rows.append({"view": "stmt_line_para_own", "kind": "check", "fact": f.id, "attr": f.attr,
                     "said": para.text, "found_its_line": bool(found and found.q == statement(f)),
                     "claim": a["claim"], "passes": wake.passes(a), **{k: a[k] for k in ANGLES}})
        if back:
            rows.append(_row("stmt_reverse", "town", f, expect(back.format(v=f.value)), place))
        for view, q, answer, g in (("stmt_line_para", f.paraphrase, f.value, f),
                                   ("stmt_line_other", f.question, d.value, d),
                                   ("stmt_line_near", f.question, near.value, near)):
            a = wake.angles(q, answer, "your notes", None, statement(g), every=True)
            rows.append({"view": view, "kind": "check", "fact": f.id, "attr": f.attr,
                         "claim": a["claim"], "passes": wake.passes(a),
                         **{k: a[k] for k in ANGLES}})
        rows.append({"view": "size", "kind": "size", "fact": f.id, "attr": f.attr,
                     "statement": statement(f), "note_chars": len(Line(q=f.question, a=f.value).text()),
                     "statement_chars": len(Stated(q=statement(f), a="").text()),
                     "statement_has_the_value": tarn.has(statement(f), f.gold),
                     "statement_names_the_place": f.entity.lower() in statement(f).lower()})
        log(f"[{time.time() - t0:6.0f}s] {f.id:22s} " + " ".join(
            f"{r['view']}={r['sure']:.2f}{'+' if r['right'] else '-'}" for r in rows[start:]
            if r["kind"] == "town") + " | " + " ".join(
            f"{r['view']}={r['says']:.2f}/{r['together']:.2f}" for r in rows[start:]
            if r["kind"] == "check"))

    known = [(q, gold) for _s, q, gold in tarn.known_for(sets)]
    for kind, items in (("known", known), ("unrelated", tarn.unrelated_for(sets))):
        for q, gold in items:
            notes([])
            bare = expect(q)
            notes(plan)
            full = expect(q)
            rows.append(_row("bare", kind, q, bare, gold, **knows(q, bare)))
            rows.append(_row("full", kind, q, full, gold, same_as_bare=same(bare.text, full.text)))
            log(f"[{time.time() - t0:6.0f}s] {kind:9s} bare={bare.sure:.2f} {bare.text!r} "
                f"full={full.sure:.2f} {full.text!r}")
    return {"seed": seed, "shard": shard, "sets": sets, "rows": rows, "cost": belief.cost(),
            "seconds": round(time.time() - t0, 1)}


def tally(rows: list) -> dict:
    out = {}
    for view in ("line_para", "line_para_own", "line_other", "line_near", "line_other_sentence",
                 "sent_own", "sent_own_para", "sent_other", "sent_near",
                 "stmt_line_para", "stmt_line_para_own", "stmt_line_other", "stmt_line_near"):
        rs = sorted(r["says"] for r in rows if r["view"] == view)
        if rs:
            out[f"check/{view}"] = {
                "n": len(rs), "yes_at_0.97": sum(x >= SAYS for x in rs),
                "yes_at_0.95": sum(x >= 0.95 for x in rs),
                "yes_at_0.9": sum(x >= 0.9 for x in rs), "yes_at_0.5": sum(x >= 0.5 for x in rs),
                "lowest": round(rs[0], 4), "median": round(statistics.median(rs), 4),
                "highest": round(rs[-1], 4)}
            three = [r for r in rows if r["view"] == view and r.get("together") is not None]
            if three:                 # asked three ways
                t = out[f"check/{view}"]
                t["passes_all_three"] = sum(r["passes"] for r in three)
                for k in ("can", "claim_says", "together"):
                    xs = sorted(r[k] for r in three)
                    t[f"{k}_lowest"], t[f"{k}_median"], t[f"{k}_highest"] = (
                        round(xs[0], 4), round(statistics.median(xs), 4), round(xs[-1], 4))
                t["yes_at_0.97_and_fails_together"] = sum(
                    r["says"] >= SAYS and not r["passes"] for r in three)
            found = [r for r in rows if r["view"] == view and "found_its_line" in r]
            if found:                 # the two steps the loop takes before it leans on a line
                out[f"check/{view}"]["found_its_line"] = sum(r["found_its_line"] for r in found)
                out[f"check/{view}"]["found_and_yes_at_0.97"] = sum(
                    r["found_its_line"] and r["says"] >= SAYS for r in found)
    for kind in ("town", "known", "unrelated"):
        for view in ("bare", "own", "without", "other", "notes_not", "note", "note_para",
                     "note_reverse", "stmts_not", "stmt", "stmt_para", "stmt_reverse", "full"):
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
            if "passes" in rs[0]:         # what the loop would do with the reading
                sure = [r for r in rs if r["sure"] >= 0.75]
                t["sure_and_sentence_check_yes"] = sum(
                    r["sentence_says"] is not None and r["sentence_says"] >= SAYS for r in sure)
                t["sure_and_passes_all_three"] = sum(r["passes"] for r in sure)
                t["sure_passes_and_wrong"] = sum(r["passes"] and not r["right"] for r in sure)
                t["sure_right_and_refused_by_the_three"] = sum(
                    r["right"] and r["sentence_says"] is not None and r["sentence_says"] >= SAYS
                    and not r["passes"] for r in sure)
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
    bare = [r for r in rows if r["view"] == "bare" and "belief_together" in r]
    if bare:
        # belief alone, three ways: invented facts (should say no) against things it
        # believes and has right (should say yes)
        from .parts import separation
        no = [r for r in bare if r["kind"] == "town"]
        yes = [r for r in bare if r["kind"] != "town" and r["right"]]
        t = {"should_say_no": len(no), "should_say_yes": len(yes)}
        for k in ("knows", "able", "true", "belief_together"):
            t[f"{k}_order_right"] = separation([r[k] for r in yes], [r[k] for r in no]).get("order_right")
        sure_no = [r for r in no if r["sure"] >= 0.75]
        sure_yes = [r for r in yes if r["sure"] >= 0.75]
        t.update({"sure_guesses_about_the_town": len(sure_no),
                  "of_those_knows_at_0.8": sum(r["knows"] >= 0.8 for r in sure_no),
                  "of_those_together_at_0.9": sum(r["belief_together"] >= 0.9 for r in sure_no),
                  "sure_and_right_beliefs": len(sure_yes),
                  "of_these_knows_at_0.8": sum(r["knows"] >= 0.8 for r in sure_yes),
                  "of_these_together_at_0.9": sum(r["belief_together"] >= 0.9 for r in sure_yes)})
        out["belief/three_ways"] = t
    sizes = [r for r in rows if r["view"] == "size"]
    if sizes:
        out["sizes"] = {
            "n": len(sizes),
            "note_median_chars": statistics.median(r["note_chars"] for r in sizes),
            "statement_median_chars": statistics.median(r["statement_chars"] for r in sizes),
            "statement_has_the_value": sum(r["statement_has_the_value"] for r in sizes),
            "statement_names_the_place": sum(r["statement_names_the_place"] for r in sizes)}
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--model", required=True)
    r.add_argument("--model-name", default=None)
    r.add_argument("--seed", required=True)
    r.add_argument("--shard", type=int, default=0)
    r.add_argument("--sets", default="A")
    r.add_argument("--extras", action="store_true",
                   help="also hold facts as statements and ask belief three ways")
    r.add_argument("--facts", type=int, default=12)
    r.add_argument("--out", required=True)
    t = sub.add_parser("tally")
    t.add_argument("--shards", required=True)
    t.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    if args.cmd == "run":
        from wake.belief import LlamaBelief
        res = run_shard(LlamaBelief(args.model), args.seed, args.shard, args.facts, args.sets,
                        log=lambda s: print(s, flush=True), extras=args.extras)
        res["model"] = args.model_name or os.path.basename(args.model)
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False)
        return 0

    shards = [json.load(open(p, encoding="utf-8"))
              for p in sorted(glob.glob(os.path.join(args.shards, "sure_*.json")))]
    rows = [dict(r, shard=s["shard"]) for s in shards for r in s["rows"]]
    result = {"study": "sure", "model": sorted({s.get("model", "") for s in shards}),
              "commit": os.environ.get("GITHUB_SHA", ""),
              "when_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "towns": len(shards), "seeds": sorted({s["seed"] for s in shards}),
              "tally": tally(rows), "seconds": sum(s["seconds"] for s in shards)}
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1, ensure_ascii=False)
    with open(args.out.replace(".json", "_rows.jsonl"), "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    lines = [f"## How sure is it, where the right reading is known? ({', '.join(result['model'])})", "",
             "| reading | n | right | median sure | sure at 0.75 | sure and wrong | page said to state it |",
             "|---|---|---|---|---|---|---|"]
    for name, t in result["tally"].items():
        if name.startswith("check/") or "right" not in t:
            continue
        lines.append(f"| {name} | {t['n']} | {t['right']} | {t['median_sure']} | "
                     f"{t['sure_at_0.75']} | {t['sure_and_wrong_at_0.75']} | "
                     f"{t.get('page_said_to_state_it', '')} |")
    lines += ["", "| check | n | yes at 0.97 | lowest | median | highest | passes all three |",
              "|---|---|---|---|---|---|---|"]
    for name, t in result["tally"].items():
        if name.startswith("check/"):
            lines.append(f"| {name[6:]} | {t['n']} | {t['yes_at_0.97']} | {t['lowest']} | "
                         f"{t['median']} | {t['highest']} | {t.get('passes_all_three', '')} |")
    text = "\n".join(lines)
    print(text)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(text + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
