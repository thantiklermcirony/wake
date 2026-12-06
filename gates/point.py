"""Is the answer already on the page, and can the belief point at it? (practice, not a gate)

A question and its answer are one statement seen from two sides. Whoever
wrote the page held all of it. Whoever asks holds all of it but one part. So
nobody has to write the answer: it is on the page already. What is left is to
point at the sentence it is in, or to say that no sentence here is it.

That bounds what can happen. A page of N sentences leaves N + 1 possibilities.
Until now the loop let the model write an answer in its own words, counted
how much of what it might write says the same thing (a floor, because
wordings are without number), found the sentence afterwards by matching
words, and then asked the model three yes-or-no questions about it. Here
nothing is written and nothing is asked about what was written. Three
instruments, each read off the model's own probabilities:

    point   the page with its sentences numbered, and under it the question
            and "which numbered sentence answers the question, or 0 if none
            does?" The chance of each number as the first word of the reply.
            One reading of the page.
    asked   each sentence on its own, then "write one question that this
            answers": how surprised is the model by the question that was in
            fact asked, token by token, in bits. Set against the same with
            nothing read, that is how many bits of the question the sentence
            accounts for. A sentence that is the question's own statement
            should leave little of it unaccounted for. A lookalike should
            leave the part that was changed.
    yes     one sentence and the question: "does what you have just read
            answer this question?"

    words   no model at all: the sentence that shares the most words with the
            question. On the ninth practice's questions this alone is the
            answer's sentence 118 times in 160, where chance is 23%.

and, where an answer is known (the accepted one, or for a trick question the
lookalike its writer had in mind):

    back    the sentence, and "X is the answer to a question about what you
            have just read. Write that question": the surprise of the
            question that was asked.

The cases are SQuAD 2.0 questions drawn as gates/docs.py draws them, on the
pages the loop itself would look at (its two best), and on the question's own
page where that is not one of them.

Right is exact here. For a question that can be answered it is the sentence
that holds the accepted answer, on the question's own page. On any other
page, and for a trick question or one about another article, it is 0: no
sentence here answers it. Nothing is compared with an accepted wording.

    python -m gates.point run --model M --data squad/train-v2.0.json --half practice --seed S --shard 0 --out out/point_0.json
    python -m gates.point tally --shards out --out RESULT/practice/POINT-<commit>.json
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import math
import os
import sys
import time

from wake import World
from wake.mind import ANSWERS, MOST, POINT, sentences, shared, shares      # the loop's own words and cuts

from . import docs
from .docs import sentence_holding
from .parts import BACK, _ask

ASK = "Write one question that this answers."
ASK_NOTHING = "Write one question."
BACK_NOTHING = "is the answer to a question. Write that question."
LN2 = math.log(2.0)


def where(sents: list, sentence: str | None):
    """Which of a page's sentences is this one (a page may be cut a little differently)."""
    if not sentence:
        return None
    for i, s in enumerate(sents):
        if s == sentence:
            return i
    for i, s in enumerate(sents):
        if sentence in s or (len(s) > 20 and s in sentence):
            return i
    return None


def bits_of(logps: list) -> list:
    return [-x / LN2 for x in logps]


def point(belief, question: str, sents: list) -> dict:
    """The chance it gives to each sentence, and to none, as what answers the question."""
    return shares(belief, question, sents)


def asked(belief, question_tokens: list, shown: str, tail: str = ASK) -> list:
    """The surprise, in bits a token, of the question asked as what would be written here."""
    return bits_of(belief.each(_ask(shown, tail), question_tokens))


def most(belief, tokens: list, each_bits: list, n: int = 3) -> list:
    """Where the surprise sits: the tokens of the question with the most bits."""
    spell = getattr(belief, "spell", None)
    pieces = spell(tokens) if spell else [str(t) for t in tokens]
    top = sorted(range(len(each_bits)), key=lambda i: -each_bits[i])[:n]
    return [[i, pieces[i], round(each_bits[i], 2)] for i in sorted(top)]


def measure(belief, q: dict, pages: list, log=None) -> dict:
    """Every instrument, on every page given for this question.
    `pages` is a list of (Passage, which of the loop's looks it is or None)."""
    question = q["q"].strip()
    tokens = belief.words(question)
    kind = "off" if q.get("off_topic") else "trick" if q["impossible"] else "can"
    alone = asked(belief, tokens, "", ASK_NOTHING)
    row = {"id": q["id"], "q": question, "kind": kind, "answer": q.get("answer"),
           "answer_sentence": q.get("answer_sentence"), "tokens": len(tokens),
           "nothing": round(sum(alone), 3), "nothing_most": round(max(alone), 3) if alone else 0.0,
           "pages": []}
    if q.get("answer"):
        row["back_nothing"] = round(sum(asked(belief, tokens, "", f'"{q["answer"]}" {BACK_NOTHING}')), 3)
    for page, look in pages:
        sents = sentences(page.text)
        if not sents:
            continue
        at = where(sents, q.get("answer_sentence")) if page.source == q.get("source") else None
        out = {"source": page.source, "look": look, "own": at is not None, "n": len(sents), "at": at}
        out.update(point(belief, question, sents))
        each = [asked(belief, tokens, s) for s in sents]
        out["asked"] = [round(sum(e), 3) for e in each]
        # where what is left over sits: the largest surprise of any one token of the question
        out["asked_most"] = [round(max(e), 3) if e else 0.0 for e in each]
        out["page_bits"] = round(sum(asked(belief, tokens, page.text)), 3)
        out["shared"] = shared(question, sents)
        p_pick = max(range(len(sents)), key=lambda i: out["share"][i])
        a_pick = min(range(len(sents)), key=lambda i: out["asked"][i])
        w_pick = _pick(out, "words")
        out["yes"] = {str(i): round(belief.yes(_ask(sents[i], f"Question: {question}\n{ANSWERS}")), 6)
                      for i in sorted({p_pick, a_pick, w_pick} | ({at} if at is not None else set()))}
        out["where"] = {str(i): most(belief, tokens, each[i])
                        for i in sorted({p_pick, a_pick, w_pick} | ({at} if at is not None else set()))}
        if at is not None:
            out["most"] = out["where"][str(at)]
            if q.get("answer"):
                out["back"] = round(sum(asked(belief, tokens, sents[at], f'"{q["answer"]}" {BACK}')), 3)
        out["share"] = [round(x, 6) for x in out["share"]]
        out["none"], out["mass"] = round(out["none"], 6), round(out["mass"], 6)
        out["pointed"], out["asked_best"] = sents[p_pick][:200], sents[a_pick][:200]
        row["pages"].append(out)
    return row


def cases(data: dict, seed: str, shard: int, n_articles: int, per_article: int,
          off_topic: int, half: str | None) -> tuple:
    """The questions gates/docs.py would draw, each with its answer (or the lookalike a
    trick question was written around) and the sentence of its paragraph that holds it."""
    articles, questions = docs.sample(data, seed, shard, n_articles, per_article, off_topic, half)
    return articles, docs.places(articles, questions)


def run_shard(belief, data: dict, seed: str, shard: int, n_articles: int = 5,
              per_article: int = 8, off_topic: int = 10, half: str | None = None,
              looks: int = 2, log=print) -> dict:
    articles, questions = cases(data, seed, shard, n_articles, per_article, off_topic, half)
    world = World()
    for a in articles:
        for i, p in enumerate(a["paragraphs"]):
            world.add_text(f"{a['title']}#{i}", p["context"])
    rows, t0 = [], time.time()
    for q in questions:
        t1 = time.time()
        pages = [(p, k) for k, p in enumerate(world.pages(q["q"], most=looks))]
        if q.get("source") and q.get("answer_sentence"):
            seen = {p.id for p, _ in pages}
            for p in world.passages:                       # its own page, if the loop would not look there
                if (p.source == q["source"] and p.id not in seen
                        and where(sentences(p.text), q["answer_sentence"]) is not None):
                    pages.append((p, None))
        row = measure(belief, q, pages)
        row["seconds"] = round(time.time() - t1, 2)
        rows.append(row)
        first = row["pages"][0] if row["pages"] else {}
        log(f"[{time.time() - t0:6.0f}s] {row['kind']:5s} pages={len(row['pages'])} "
            f"none={first.get('none', 0):.2f} top={max(first.get('share') or [0]):.2f} "
            f"own={'y' if any(p['own'] for p in row['pages']) else 'n'} :: {q['q'][:70]}")
    return {"seed": seed, "shard": shard, "articles": [a["title"] for a in articles],
            "pages": len(world.passages), "rows": rows, "cost": belief.cost(),
            "seconds": round(time.time() - t0, 1)}


# ----------------------------------------------------------------- counting
def _pick(page: dict, how: str):
    """The sentence an instrument points at: point's largest share, asked's fewest bits,
    or (words) the most of the question's words, the earlier sentence where two tie; or
    (words+point) the most of its words, and point's largest share among those that tie."""
    if how == "words":
        xs = page["shared"]
        return max(range(len(xs)), key=lambda i: (xs[i], -i)) if xs else None
    if how == "words+point":
        xs = page["shared"]
        if not xs:
            return None
        tied = [i for i, n in enumerate(xs) if n == max(xs)]
        return max(tied, key=lambda i: (page["share"][i], -i))
    xs = page["share"] if how == "point" else page["asked"]
    if not xs:
        return None
    return (max if how == "point" else min)(range(len(xs)), key=lambda i: xs[i])


def right_at(row: dict, page: dict):
    """The sentence that is right to point at here, or None where none is."""
    return page["at"] if row["kind"] == "can" and page["own"] else None


def _median(xs: list):
    return sorted(xs)[len(xs) // 2] if xs else None


def _second(xs: list) -> float:
    return sorted(xs)[1] if len(xs) > 1 else max(xs) + 20.0


SCORES = {
    # name: (which instrument's pick is judged, the number that says how firmly)
    "point: the share on its pick": ("point", lambda r, p: max(p["share"])),
    "point: not none": ("point", lambda r, p: 1.0 - p["none"]),
    "asked: bits of the question its best sentence accounts for":
        ("asked", lambda r, p: r["nothing"] - min(p["asked"])),
    "asked: share of the question accounted for":
        ("asked", lambda r, p: 1.0 - min(p["asked"]) / r["nothing"] if r["nothing"] > 0 else 0.0),
    "asked: bits ahead of the next sentence": ("asked", lambda r, p: _second(p["asked"]) - min(p["asked"])),
    "page: bits of the question the whole page accounts for":
        ("point", lambda r, p: r["nothing"] - p["page_bits"]),
    "yes, at the sentence point picks": ("point", lambda r, p: p["yes"].get(str(_pick(p, "point")), 0.0)),
    "point and yes together (their mean)":
        ("point", lambda r, p: (max(p["share"]) + p["yes"].get(str(_pick(p, "point")), 0.0)) / 2),
    "yes, at the sentence sharing most words (picked by code)":
        ("words", lambda r, p: p["yes"].get(str(_pick(p, "words")), 0.0)),
    # what is left over, and not what is alike: no one token of the question left unaccounted for
    "asked: the largest surprise of any one token, at its best sentence (less is better)":
        ("asked", lambda r, p: -p["asked_most"][_pick(p, "asked")]),
}


def order(yes: list, no: list):
    """The chance that a case where pointing is right scores above one where it is not."""
    if not yes or not no:
        return None
    import bisect
    no = sorted(no)
    wins = 0.0
    for v in yes:
        lo, hi = bisect.bisect_left(no, v), bisect.bisect_right(no, v)
        wins += lo + 0.5 * (hi - lo)
    return round(wins / (len(yes) * len(no)), 3)


def replay(rows: list, how: str, score, line: float) -> dict:
    """What would be said going through the loop's own looks in order and pointing at
    the first page whose score is at or over the line."""
    out = {"said": 0, "right": 0, "wrong": 0, "to_tricks": 0, "to_off_topic": 0}
    for r in rows:
        for p in sorted((p for p in r["pages"] if p["look"] is not None), key=lambda p: p["look"]):
            if score(r, p) >= line:
                good = right_at(r, p) is not None and _pick(p, how) == right_at(r, p)
                out["said"] += 1
                out["right"] += good
                out["wrong"] += not good
                out["to_tricks"] += r["kind"] == "trick"
                out["to_off_topic"] += r["kind"] == "off"
                break
    return out


def frontier(rows: list, how: str, score, at=(5, 10, 15, 20)) -> dict:
    """The most that could be said right with no more than so many wrong, over every line."""
    lines = sorted({score(r, p) for r in rows for p in r["pages"] if p["look"] is not None}, reverse=True)
    best = {k: 0 for k in at}
    for t in lines:
        s = replay(rows, how, score, t)
        for k in at:
            if s["wrong"] <= k:
                best[k] = max(best[k], s["right"])
    return {f"right_with_at_most_{k}_wrong": v for k, v in best.items()}


def tally(rows: list) -> dict:
    can = [r for r in rows if r["kind"] == "can"]
    trick = [r for r in rows if r["kind"] == "trick"]
    off = [r for r in rows if r["kind"] == "off"]
    own = lambda r: next((p for p in r["pages"] if p["own"]), None)                # noqa: E731
    n = lambda xs, test: sum(1 for x in xs if test(x))                              # noqa: E731
    can_own = [(r, own(r)) for r in can if own(r)]
    trick_own = [(r, own(r)) for r in trick if own(r)]
    others = [(r, p) for r in can + trick for p in r["pages"] if not p["own"]]     # a page that is not its own
    off_pages = [(r, p) for r in off for p in r["pages"]]
    top_none = lambda p: p["none"] >= max(p["share"])                               # noqa: E731
    out = {
        "cases": {"can_be_answered": len(can), "tricks": len(trick), "off_topic": len(off),
                  "its_own_page_is_one_of_the_two_looks": n(can, lambda r: any(p["own"] and p["look"] is not None
                                                                              for p in r["pages"])),
                  "median_sentences_a_page": _median([p["n"] for r in rows for p in r["pages"]]),
                  "median_seconds": _median([r.get("seconds", 0) for r in rows])},
        "on_its_own_page_can_be_answered": {
            "n": len(can_own),
            "point_picks_the_answers_sentence": n(can_own, lambda x: _pick(x[1], "point") == x[1]["at"]),
            "and_gives_it_more_than_none": n(can_own, lambda x: _pick(x[1], "point") == x[1]["at"]
                                             and not top_none(x[1])),
            "asked_picks_the_answers_sentence": n(can_own, lambda x: _pick(x[1], "asked") == x[1]["at"]),
            "words_pick_the_answers_sentence": n(can_own, lambda x: _pick(x[1], "words") == x[1]["at"]),
            "both_pick_it": n(can_own, lambda x: _pick(x[1], "point") == x[1]["at"] == _pick(x[1], "asked")),
            "both_pick_the_same_wrong_one": n(can_own, lambda x: _pick(x[1], "point") == _pick(x[1], "asked")
                                              != x[1]["at"])},
        "says_none_where_none_is_right": {
            "tricks_on_their_own_page": f"{n(trick_own, lambda x: top_none(x[1]))} of {len(trick_own)}",
            "tricks_pick_is_the_lookalikes_sentence": n(trick_own, lambda x: _pick(x[1], "point") == x[1]["at"]),
            "another_page": f"{n(others, lambda x: top_none(x[1]))} of {len(others)}",
            "off_topic": f"{n(off_pages, lambda x: top_none(x[1]))} of {len(off_pages)}"},
    }
    # how well each number orders the pages where its pick is right above those where it is not
    pairs = [(r, p) for r in rows for p in r["pages"]]
    out["orders_right_above_wrong"] = {}
    for name, (how, score) in SCORES.items():
        good = lambda r, p: right_at(r, p) is not None and _pick(p, how) == right_at(r, p)     # noqa: E731
        out["orders_right_above_wrong"][name] = order([score(r, p) for r, p in pairs if good(r, p)],
                                                      [score(r, p) for r, p in pairs if not good(r, p)])
    # the answer's sentence against the lookalike's, as the fifth practice counted its checks
    yes_at = lambda x: x[1]["yes"].get(str(x[1]["at"]))                                         # noqa: E731
    acc = lambda x: x[0]["nothing"] - x[1]["asked"][x[1]["at"]]                                 # noqa: E731
    backed = [x for x in can_own if "back" in x[1]], [x for x in trick_own if "back" in x[1]]
    out["answers_sentence_against_the_lookalikes"] = {
        "cases": f"{len(can_own)} and {len(trick_own)}",
        "point: share on that sentence": order([x[1]["share"][x[1]["at"]] for x in can_own],
                                               [x[1]["share"][x[1]["at"]] for x in trick_own]),
        "point: not none": order([1 - x[1]["none"] for x in can_own], [1 - x[1]["none"] for x in trick_own]),
        "asked: bits accounted for": order([acc(x) for x in can_own], [acc(x) for x in trick_own]),
        "asked: fewest bits": order([-x[1]["asked"][x[1]["at"]] for x in can_own],
                                    [-x[1]["asked"][x[1]["at"]] for x in trick_own]),
        "asked: the largest surprise of any one token (less is better)":
            order([-x[1]["asked_most"][x[1]["at"]] for x in can_own],
                  [-x[1]["asked_most"][x[1]["at"]] for x in trick_own]),
        "asked: how much of what is left over sits in one token (less is better)":
            order([-x[1]["asked_most"][x[1]["at"]] / max(x[1]["asked"][x[1]["at"]], 1e-9) for x in can_own],
                  [-x[1]["asked_most"][x[1]["at"]] / max(x[1]["asked"][x[1]["at"]], 1e-9) for x in trick_own]),
        "back: fewest bits": order([-x[1]["back"] for x in backed[0]], [-x[1]["back"] for x in backed[1]]),
        "back: bits accounted for": order([x[0]["back_nothing"] - x[1]["back"] for x in backed[0]],
                                          [x[0]["back_nothing"] - x[1]["back"] for x in backed[1]]),
        "yes": order([yes_at(x) for x in can_own if yes_at(x) is not None],
                     [yes_at(x) for x in trick_own if yes_at(x) is not None])}
    # the loop's own two looks, in order, pointing in place of writing and checking
    out["through_the_loops_looks"] = {}
    for name in ("point: the share on its pick", "point and yes together (their mean)",
                 "asked: bits of the question its best sentence accounts for",
                 "yes, at the sentence sharing most words (picked by code)"):
        how, score = SCORES[name]
        out["through_the_loops_looks"][name] = frontier(rows, how, score)
    how, score = SCORES["point: the share on its pick"]
    out["pointing_when_its_pick_has_this_share"] = {
        str(t): "{right} right, {wrong} wrong ({to_tricks} to tricks, {to_off_topic} off topic)".format(
            **replay(rows, how, score, t)) for t in (0.5, 0.67, 0.75, 0.9, 0.97)}
    # plain questions: what can be answered, and what these pages say nothing about
    plain = [r for r in rows if r["kind"] != "trick"]
    out["plain_questions_through_the_loops_looks"] = {
        name: frontier(plain, SCORES[name][0], SCORES[name][1], at=(2, 5, 10))
        for name in ("point: the share on its pick", "point and yes together (their mean)",
                     "asked: bits of the question its best sentence accounts for",
                     "yes, at the sentence sharing most words (picked by code)")}
    return out


def beside(rows: list, loop_rows: list) -> dict:
    """Pointing and the loop, on the questions both were given (rows of gates/docs.py).

    The loop writes an answer, so a scorer has to compare its words with the accepted ones.
    To put the two on one footing, an answer the loop said also counts as right when the
    sentence it read it in is the answer's sentence, which is all that pointing is asked for."""
    mine = {r["id"]: r for r in rows}

    def right(l) -> bool:
        r = mine[l["id"]]
        if r["kind"] != "can":
            return False
        want, got = r.get("answer_sentence"), (l.get("sentence") or "").strip()
        return bool(l.get("right_same")) or bool(want and got and (got == want or want in got or got in want))

    out = {}
    for name, keep in (("all_questions", lambda r: True), ("plain_questions", lambda r: r["kind"] != "trick")):
        ids = {r["id"] for r in rows if keep(r)} & {l["id"] for l in loop_rows}
        sub, said = [r for r in rows if r["id"] in ids], [l for l in loop_rows if l["id"] in ids and l["resolved"]]
        loop = {"said": len(said), "right": sum(right(l) for l in said),
                "right_by_the_scorer_alone": sum(bool(l.get("right_same")) and mine[l["id"]]["kind"] == "can"
                                                 for l in said)}
        loop["wrong"] = loop["said"] - loop["right"]
        entry = {"questions": len(ids), "can_be_answered": sum(r["kind"] == "can" for r in sub), "the_loop": loop}
        for score_name in ("point: the share on its pick", "point and yes together (their mean)",
                           "yes, at the sentence sharing most words (picked by code)"):
            how, score = SCORES[score_name]
            entry[score_name] = {"right_at_the_loops_count_of_wrong": frontier(
                sub, how, score, at=(loop["wrong"],))[f"right_with_at_most_{loop['wrong']}_wrong"]}
        out[name] = entry
    return out


# ------------------------------------------------- a tare for the loop that points
SETS = (("yes",), ("yes", "share"), ("yes", "can"), ("yes", "share", "can"))


def witnessed(rows: list, pick: str, loop_rows: list | None = None) -> list:
    """Every page measured, as the loop that points would meet it: the sentence it would pick,
    what the belief said about that one place, and whether the place is right.
    `can` (can the page answer the question at all) is not measured here; it is taken from the
    loop's own rows for the same question and page, where there are any."""
    cans = {}
    for l in loop_rows or []:
        for x in l.get("looked", []):
            if x.get("can") is not None:
                cans[(l["id"], x["source"])] = x["can"]
    out = []
    for r in rows:
        for p in r["pages"]:
            at = _pick(p, pick)
            if at is None or (pick.startswith("words") and p["shared"][at] == 0):
                continue                                    # the loop would not ask about this page
            # yes was asked at four sentences a page (point's, asked's and words' picks and the
            # answer's own). A pick that is none of those was not measured and is not right:
            # it is kept here without a yes, and counted (`not_measured`) where a tare is drawn.
            numbers = {"yes": p["yes"].get(str(at)), "share": p["share"][at],
                       "can": cans.get((r["id"], p["source"]))}
            out.append(({k: v for k, v in numbers.items() if v is not None},
                        right_at(r, p) is not None and at == right_at(r, p), r.get("shard", 0)))
    return out


def tares(rows: list, loop_rows: list | None = None, picks=("words", "point", "words+point")) -> dict:
    """For each way of picking, the witnesses to ask and what they are worth (one unit for all of
    them: gates/weigh.py). The set is chosen by drawing the unit on the even parts and losing
    the fewest bits on the odd parts and the other way round; fewer witnesses win a tie."""
    from . import weigh
    out = {}
    for pick in picks:
        seen = witnessed(rows, pick, loop_rows)
        best = None
        for keys in SETS:
            have = [(n, ok, sh) for n, ok, sh in seen if all(k in n for k in keys)]
            if len(have) < 40 or not any(ok for _, ok, _ in have) or all(ok for _, ok, _ in have):
                continue
            lost = []
            for mine in (0, 1):
                a = [(n, ok) for n, ok, sh in have if sh % 2 == mine]
                b = [(n, ok) for n, ok, sh in have if sh % 2 != mine]
                if not a or not b:
                    continue
                lost.append(weigh.lost(b, weigh.fit(a, keys=keys, together=True)))
            if not lost:
                continue
            score = (round(sum(lost) / len(lost), 3), len(keys))
            if best is None or score < best[0]:
                best = (score, keys, have)
        if best is None:
            continue
        (lost_bits, _n), keys, have = best
        prs = [(n, ok) for n, ok, _ in have]
        tare = weigh.fit(prs, keys=keys, together=True)
        out[pick] = {"pick": pick, "witnesses": list(keys), "tare": tare,
                     "not_measured": sum(1 for n, _, _ in seen if "yes" not in n),
                     "bits_lost_a_page_on_the_other_half": lost_bits,
                     "knowing_only_the_rate": round(weigh.knowing_only_the_rate(prs), 3),
                     "orders_right_above_wrong": weigh._r(weigh.order(prs, lambda n: weigh.real(n, tare))),
                     "pages": len(prs), "right": sum(ok for _, ok in prs)}
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--model", required=True)
    r.add_argument("--model-name", default=None)
    r.add_argument("--data", required=True)
    r.add_argument("--half", choices=("practice", "frozen"), default=None)
    r.add_argument("--seed", required=True)
    r.add_argument("--shard", type=int, default=0)
    r.add_argument("--articles", type=int, default=5)
    r.add_argument("--per-article", type=int, default=8)
    r.add_argument("--off-topic", type=int, default=10)
    r.add_argument("--looks", type=int, default=2)
    r.add_argument("--out", required=True)
    t = sub.add_parser("tally")
    t.add_argument("--shards", required=True)
    t.add_argument("--out", required=True)
    t.add_argument("--loop-rows", default=None,
                   help="rows of gates/docs.py for the same questions, to set the loop beside pointing")
    w = sub.add_parser("tares", help="weigh the witnesses for the loop that points, from this study's rows")
    w.add_argument("--rows", required=True)
    w.add_argument("--loop-rows", default=None)
    w.add_argument("--tag", required=True)
    w.add_argument("--out", required=True, help="a file of tares by belief and way of picking; added to")
    args = ap.parse_args(argv)

    if args.cmd == "tares":
        with open(args.rows, encoding="utf-8") as fh:
            rows = [json.loads(x) for x in fh if x.strip()]
        loop_rows = None
        if args.loop_rows and os.path.exists(args.loop_rows):
            with open(args.loop_rows, encoding="utf-8") as fh:
                loop_rows = [json.loads(x) for x in fh if x.strip()]
        book = {}
        if os.path.exists(args.out):
            with open(args.out, encoding="utf-8") as fh:
                book = json.load(fh)
        for pick, entry in tares(rows, loop_rows).items():
            entry["drawn_on"] = os.path.basename(args.rows)
            book[f"{args.tag}.{pick}"] = entry
            print(f"{args.tag}.{pick}: ask {entry['witnesses']}, one bit worth {entry['tare']['weights'][0]} "
                  f"(start {entry['tare']['start']}); loses {entry['bits_lost_a_page_on_the_other_half']} bits a page "
                  f"on the other half against {entry['knowing_only_the_rate']} knowing only the rate")
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(book, fh, indent=1)
        return 0

    if args.cmd == "run":
        from wake.belief import LlamaBelief
        with open(args.data, "rb") as fh:
            blob = fh.read()
        res = run_shard(LlamaBelief(args.model), json.loads(blob), args.seed, args.shard,
                        args.articles, args.per_article, args.off_topic, args.half, args.looks,
                        log=lambda s: print(s, flush=True))
        res["data_sha256"] = hashlib.sha256(blob).hexdigest()
        res["model"] = args.model_name or os.path.basename(args.model)
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(res, fh, ensure_ascii=False)
        return 0

    shards = [json.load(open(p, encoding="utf-8"))
              for p in sorted(glob.glob(os.path.join(args.shards, "point_*.json")))]
    rows = [dict(row, shard=s["shard"]) for s in shards for row in s["rows"]]
    result = {"study": "point", "data": "SQuAD 2.0 (CC BY-SA 4.0)",
              "seed": sorted({s["seed"] for s in shards}),
              "model": sorted({s.get("model", "") for s in shards}),
              "commit": os.environ.get("GITHUB_SHA", ""),
              "when_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "towns": len(shards), "tally": tally(rows),
              "seconds": sum(s["seconds"] for s in shards)}
    if args.loop_rows and os.path.exists(args.loop_rows):
        with open(args.loop_rows, encoding="utf-8") as fh:
            result["tally"]["beside_the_loop"] = beside(rows, [json.loads(x) for x in fh if x.strip()])
        result["loop_rows"] = os.path.basename(args.loop_rows)
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1, ensure_ascii=False)
    with open(args.out.replace(".json", "_rows.jsonl"), "w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    lines = [f"## Is the answer already on the page, and can it point at it? ({', '.join(result['model'])})",
             "", "| part | counts |", "|---|---|"]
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
