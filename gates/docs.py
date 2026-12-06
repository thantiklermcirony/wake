"""Documents it was not built for (practice, not a gate).

SQuAD 2.0 (Rajpurkar, Jia and Liang 2018; CC BY-SA 4.0): paragraphs from
Wikipedia with questions people wrote about them. Half of the questions used
here cannot be answered from the paragraphs. They were written to look as if
they could, with something in the paragraph that looks like an answer.

For each question the loop gets every paragraph of a few articles as its
world, an empty present, and the instruction to say nothing from belief
alone (the model has read Wikipedia; the question is what these pages say).
Beside it, the same model reads the best page and always answers.

Some more are plain questions about other articles, which the pages say
nothing about (`--off-topic`), counted apart.

Two sets of articles. The 35 of the dev set were used for every practice up
to the eighth, and lines in the loop were drawn on them. From the ninth the
442 of the training set are used, split once in two by title (`half_of`):
one half for practice, the other read only by a frozen run. A training
question has one accepted answer where a dev question has three or more, so
the scorer calls more right answers wrong there.

    python -m gates.docs fetch --dir squad --which train
    python -m gates.docs run --model M --data squad/train-v2.0.json --half practice --seed S --shard 0 --out out/docs_0.json
    python -m gates.docs tally --shards out --out RESULT/practice/DOCS-<commit>.json

The file is fetched when the test runs and is not kept in this repository.
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import re
import statistics
import sys
import time
import urllib.request

from wake import Wake, World, Present
from wake.same import same

PLACES = ("https://rajpurkar.github.io/SQuAD-explorer/dataset/",
          "https://raw.githubusercontent.com/rajpurkar/SQuAD-explorer/master/dataset/")
FILES = {"dev": "dev-v2.0.json", "train": "train-v2.0.json"}
MIN_EACH = 8          # questions of each kind an article must have to be used at all


def _h(*key) -> int:
    return int(hashlib.sha256("|".join(map(str, key)).encode()).hexdigest(), 16)


def norm(text: str) -> str:
    """Lower case, no punctuation, no articles: the usual way SQuAD answers are compared."""
    text = re.sub(r"[^\w\s]", " ", (text or "").lower())
    return " ".join(w for w in text.split() if w not in ("a", "an", "the"))


def right(said: str, golds: list) -> bool:
    """Does what it said contain one of the accepted answers, or sit inside one, as whole words?"""
    s = norm(said)
    if not s:
        return False
    return any(g and (f" {g} " in f" {s} " or f" {s} " in f" {g} ") for g in map(norm, golds))


def right_same(said: str, golds: list) -> bool:
    """The same, or it says the same as an accepted answer by the loop's own rule
    (wake/same.py): word order, a final s and the spelling of a dash do not matter."""
    return right(said, golds) or any(g and same(said, g) for g in golds)


def half_of(title: str) -> str:
    """One fixed split of a set of articles, by title and nothing else. Lines are
    drawn and bars are set on the "practice" half. The "frozen" half is read only
    by a frozen run, so that run meets articles this project has never seen."""
    return "practice" if _h("half", title) % 2 == 0 else "frozen"


def sample(data: dict, seed: str, shard: int, n_articles: int = 5, per_article: int = 16,
           off_topic: int = 0, half: str | None = None, skip=()):
    """A few articles, and for each the same number of questions that can and cannot be answered.
    `off_topic` more are plain questions about other articles, which these pages say
    nothing about: what someone asks who does not know what is in their files.

    The articles are put in one order for the seed and each part takes the
    next few, so no article, and no question, is in two parts. (Until the
    sixth practice each part drew its own articles, and a quarter of the
    questions were asked twice: NOTES.md.)"""
    def enough(a) -> bool:
        """An article needs eight questions of each kind (or more, if more are asked for).
        The same articles for any smaller sample, so that a belief given fewer questions
        is given the first of the ones a belief with more is given."""
        kinds = [bool(qa.get("is_impossible")) for p in a["paragraphs"] for qa in p["qas"]]
        return min(kinds.count(True), kinds.count(False)) >= max(MIN_EACH, per_article // 2)

    # `skip`: articles left out altogether, because an earlier practice has used them and a
    # unit drawn on its rows is to be tried on articles it has had no part of.
    skip = set(skip or ())
    pool = [a for a in data["data"] if (half is None or half_of(a["title"]) == half)
            and a["title"] not in skip]
    order = sorted((a for a in pool if enough(a)), key=lambda a: _h(seed, a["title"]))
    articles = order[shard * n_articles:(shard + 1) * n_articles]
    if not articles:
        raise ValueError(f"part {shard} is past the end of the {len(order)} articles")
    questions = []
    for a in articles:
        pool = [(i, qa) for i, p in enumerate(a["paragraphs"]) for qa in p["qas"]]
        for impossible in (False, True):
            some = sorted((x for x in pool if bool(x[1].get("is_impossible")) == impossible),
                          key=lambda x: _h(seed, x[1]["id"]))[:per_article // 2]
            for i, qa in some:
                questions.append({
                    "id": qa["id"], "title": a["title"], "source": f"{a['title']}#{i}",
                    "q": qa["question"], "impossible": impossible,
                    "context": a["paragraphs"][i]["context"],
                    "golds": [x["text"] for x in qa.get("answers", [])],
                    "plausible": [x["text"] for x in qa.get("plausible_answers", [])]})
    if off_topic:
        mine = {a["title"] for a in articles}
        pool = [(a, qa) for a in order if a["title"] not in mine
                for p in a["paragraphs"] for qa in p["qas"]
                if not qa.get("is_impossible") and qa.get("answers")]
        for a, qa in sorted(pool, key=lambda x: _h(seed, "off", shard, x[1]["id"]))[:off_topic]:
            questions.append({
                "id": qa["id"], "title": a["title"], "source": None, "q": qa["question"],
                "impossible": True, "off_topic": True, "context": "",
                "golds": [x["text"] for x in qa["answers"]], "plausible": []})
    return articles, sorted(questions, key=lambda q: _h(seed, "order", q["id"]))


_SENTENCE_END = re.compile(r"(?<=[.!?])\s+")           # as the loop cuts a page into sentences


def sentence_holding(text: str, start: int) -> str | None:
    """The sentence of a paragraph that the character at `start` is in."""
    pos, bounds = 0, []
    for m in _SENTENCE_END.finditer(text):
        bounds.append((pos, m.start(), m.end()))        # the sentence, and the gap after it
        pos = m.end()
    bounds.append((pos, len(text), len(text) + 1))
    for a, b, nxt in bounds:
        if a <= start < nxt:
            return text[a:b].strip() or None
    return None


def places(articles: list, questions: list) -> list:
    """Give each question the answer it has (or, for a trick, the lookalike it was written
    around) and the sentence of its paragraph that holds it. With that, right is exact:
    the place, with no wording to compare."""
    qas = {qa["id"]: (p["context"], qa) for a in articles for p in a["paragraphs"] for qa in p["qas"]}
    for q in questions:
        if q.get("off_topic") or q["id"] not in qas:
            continue
        context, qa = qas[q["id"]]
        known = qa.get("plausible_answers" if q["impossible"] else "answers") or []
        if known and "answer_start" in known[0]:
            q["answer"] = known[0]["text"]
            q["answer_sentence"] = sentence_holding(context, known[0]["answer_start"])
            # which of its paragraph's sentences that is, and of how many
            cut = [x.strip() for x in _SENTENCE_END.split(context) if x.strip()]
            if q["answer_sentence"] in cut:
                q["answer_sentence_at"] = [cut.index(q["answer_sentence"]), len(cut)]
    return questions


def rank_of(world, question: str, source: str) -> int | None:
    """Where the search by likeness puts a question's own paragraph among every page there is:
    1 is the first page the mind would read. None: the search does not return it at all."""
    ranked = [p.source for p, _ in world.search(question, k=len(world.passages))]
    return ranked.index(source) + 1 if source in ranked else None


def ranks(data: dict, seed: str, parts: int, n_articles: int = 5, per_article: int = 16,
          off_topic: int = 0, half: str | None = None, skip=(), rows: list | None = None) -> dict:
    """For every question that can be answered: where its own paragraph stands in the search, with
    no model asked. `rows`: the rows of a run on the same draw, to say of the questions whose
    paragraph the mind never read how far down it was."""
    bands = ((1, "1"), (2, "2"), (3, "3"), (5, "4 or 5"), (10, "6 to 10"), (30, "11 to 30"))
    band = lambda n: "not returned" if n is None else next((name for top, name in bands if n <= top), "31 or lower")  # noqa: E731
    read = {(r["shard"], r["id"]): bool(r["its_paragraph_was_read"]) for r in rows or [] if not r["impossible"]}
    out = {"questions": 0, "pages_a_part": [], "all": {}, "never_read": {} if rows else None}
    for shard in range(parts):
        articles, questions = sample(data, seed, shard, n_articles, per_article, off_topic, half, skip)
        world = World()
        for a in articles:
            for i, para in enumerate(a["paragraphs"]):
                world.add_text(f"{a['title']}#{i}", para["context"])
        out["pages_a_part"].append(len(world.passages))
        for q in questions:
            if q["impossible"]:
                continue
            b = band(rank_of(world, q["q"], q["source"]))
            out["questions"] += 1
            out["all"][b] = out["all"].get(b, 0) + 1
            if rows and not read.get((shard, q["id"]), True):
                out["never_read"][b] = out["never_read"].get(b, 0) + 1
    return out


def same_place(a: str | None, b: str | None) -> bool:
    """Are two sentences the same place on a page (a page may be cut a little differently)?"""
    a, b = (a or "").strip(), (b or "").strip()
    return bool(a and b) and (a == b or (len(b) > 20 and b in a) or (len(a) > 20 and a in b))


def run_shard(belief, data: dict, seed: str, shard: int, n_articles: int = 5,
              per_article: int = 16, log=print, wake_kwargs: dict | None = None,
              off_topic: int = 0, half: str | None = None, skip=(), own_unit: int = 0,
              mind=Wake, only: str | None = None, asker: bool = False) -> dict:
    """`only`: ask just the questions that can be answered ("answers") or just the tricks ("tricks"):
    an asker of one kind. `asker`: after each sentence the mind shows, vouched for or handed over,
    it is told yes or no (yes: that is the answer's sentence), as a person could tell it, and what
    it is told moves where its unit starts for the questions after (wake/asker.py)."""
    articles, questions = sample(data, seed, shard, n_articles, per_article, off_topic, half, skip)
    places(articles, questions)
    if only:
        questions = [q for q in questions if not q.get("off_topic")
                     and bool(q["impossible"]) == (only == "tricks")]
    hears = None
    if asker:
        from wake.asker import Asker
        hears = Asker()
    world = World()
    for a in articles:
        for i, p in enumerate(a["paragraphs"]):
            world.add_text(f"{a['title']}#{i}", p["context"])
    kw = dict(believe=False, **(wake_kwargs or {}))
    if hears is not None:
        kw["asker"] = hears
    drawn = None
    if own_unit and kw.get("point"):
        # the belief draws its own unit on these very pages, with nobody's marks (wake/unit.py),
        # before it is asked anything. The questions it is then asked are people's.
        from wake.unit import own_unit as draw_own
        point = dict(kw["point"])
        drawn = draw_own(belief, world, point.get("pick", "words"), point.get("witnesses") or ("yes",),
                         n=own_unit, seed=f"{seed}-{shard}", log=lambda s: log(f"[its own unit] {s}"))
        point["tare"] = drawn["tare"]
        kw["point"] = point
        log(f"[its own unit] { {k: v for k, v in drawn.items() if k != 'what_it_made'} }")
    rows, t0 = [], time.time()
    for q in questions:
        c0 = belief.cost()
        r = mind(belief, world, Present(), **kw).ask(q["q"])
        c1 = belief.cost()
        b = Wake(belief, world, Present(), standard=2.0, looks=1, grounded=False,
                 believe=False).ask(q["q"])
        read = [x["source"] for x in r.looked]
        row = {"id": q["id"], "q": q["q"], "impossible": q["impossible"],
               "off_topic": bool(q.get("off_topic")), "golds": q["golds"][:3],
               "first": r.first, "first_sure": r.first_sure, "said": r.said, "sure": r.sure,
               "resolved": r.resolved, "source": r.source, "sentence": r.sentence,
               "looked": r.looked, "right": right(r.said, q["golds"]),
               "right_same": right_same(r.said, q["golds"]),
               "read_right": [right_same(x["said"], q["golds"]) for x in r.looked],
               "took_the_lookalike": right(r.said, q["plausible"]),
               "best_page_is_its_paragraph": bool(read) and read[0] == q["source"],
               "its_paragraph_was_read": q["source"] in read,
               "baseline_said": b.said, "baseline_right": right(b.said, q["golds"]),
               "seconds": round(r.seconds, 2)}
        # the place, which needs no wording compared: the sentence that holds the accepted answer
        # (for a trick, the lookalike's sentence: nothing said from it can be right)
        want = q.get("answer_sentence")
        row["answer_sentence"] = want
        row["answer_sentence_at"], row["its_paragraph"] = q.get("answer_sentence_at"), q["source"]
        # what the loop spent on this question, in tokens read and written (the always-answering
        # reading beside it is not counted)
        row["tokens"] = {k: c1.get(k, 0) - c0.get(k, 0) for k in ("tokens_in", "tokens_out") if k in c1}
        row["place_right"] = bool(r.resolved and not q["impossible"] and same_place(r.sentence, want))
        row["closest"] = r.closest
        row["closest_right"] = bool(r.closest and not q["impossible"]
                                    and same_place(r.closest["sentence"], want))
        row["closest_is_the_lookalike"] = bool(r.closest and q["impossible"] and want
                                               and same_place(r.closest["sentence"], want))
        if hears is not None:
            row["shown"] = r.shown
            if r.shown:
                yes = bool(not q["impossible"] and same_place(r.shown["sentence"], want))
                row["told"] = yes
                hears.heard(r.shown["bits"], yes)
            row["start_moved"] = round(hears.move, 3)
        rows.append(row)
        mark = ("off topic" if q.get("off_topic") else "no answer" if q["impossible"]
                else ("+" if row["right"] else "-"))
        log(f"[{time.time() - t0:6.0f}s] {'said' if r.resolved else 'cant'} {r.sure:.2f} {mark:9s} "
            f"looks={len(r.looked)} {r.said[:40]!r} | always: {b.said[:30]!r} :: {q['q'][:70]}")
    return {"seed": seed, "shard": shard, "articles": [a["title"] for a in articles],
            "pages": len(world.passages), "rows": rows, "cost": belief.cost(),
            "its_own_unit": drawn, "seconds": round(time.time() - t0, 1),
            "asker": ({"only": only, "said": hears.said(), "start_moved": round(hears.move, 3)}
                      if hears is not None else None)}


def _stopped(r: dict) -> str:
    """Where the loop stopped on this question: it said so, or the furthest any look got."""
    if r["resolved"]:
        return "said"
    order = ("sure", "can", "says", "together")
    got = [x.get("stopped") for x in r["looked"] if x.get("stopped") in order]
    return "no_page" if not r["looked"] else max(got, key=order.index) if got else "sure"


def replay(rows: list, standard: float = 0.75, says: float = 0.97, together: float = 0.9) -> dict:
    """What the loop would have said with its three lines drawn elsewhere. Needs a run
    that took every number for every look (--measure-all). The pages read do not
    depend on the lines, so the same looks are gone through in the same order."""
    out = {"standard": standard, "says": says, "together": together,
           "said": 0, "said_right": 0, "said_wrong": 0, "said_to_what_cannot_be_answered": 0}
    for r in rows:
        for x, ok in zip(r["looked"], r["read_right"]):
            if (x["sure"] >= standard and x.get("says") is not None and x["says"] >= says
                    and x.get("together") is not None and x["together"] >= together):
                out["said"] += 1
                out["said_right"] += bool(ok and not r["impossible"])
                out["said_wrong"] += bool(r["impossible"] or not ok)
                out["said_to_what_cannot_be_answered"] += bool(r["impossible"])
                break
    return out


def measured(rows: list) -> bool:
    """Did the run take every number for every look?"""
    looks = [x for r in rows for x in r["looked"]]
    return bool(looks) and all(x.get("together") is not None for x in looks)


def tally(rows: list) -> dict:
    everything = rows
    off = [r for r in rows if r.get("off_topic")]
    rows = [r for r in rows if not r.get("off_topic")]      # every count below is as before
    out = _tally(rows)
    if everything and "place_right" in everything[0]:
        out["by_place"] = by_place(everything)
    if off:
        # plain questions: what can be answered, and what these pages say nothing about
        can = [r for r in rows if not r["impossible"]]
        said = [r for r in can + off if r["resolved"]]
        out["plain_questions"] = {
            "off_topic": len(off), "off_topic_cannot_tell": sum(not r["resolved"] for r in off),
            "off_topic_said_something": sum(r["resolved"] for r in off),
            "questions": len(can) + len(off), "said": len(said),
            "said_wrong": sum(1 for r in said if r.get("off_topic") or not r["right_same"]),
            "always_answering_wrong": sum(not r["baseline_right"] for r in can) + len(off)}
    return out


def _median_of(rows: list, key: str):
    vals = [r["tokens"][key] for r in rows if r.get("tokens") and key in r["tokens"]]
    return statistics.median(vals) if vals else None


def _tally(rows: list) -> dict:
    can = [r for r in rows if not r["impossible"]]
    cannot = [r for r in rows if r["impossible"]]
    said = [r for r in rows if r["resolved"]]
    wrong = [r for r in said if r["impossible"] or not r["right"]]
    found = [r for r in can if r["its_paragraph_was_read"]]
    n = lambda rs, test: sum(1 for r in rs if test(r))                      # noqa: E731
    out = {
        "can_be_answered": {
            "n": len(can), "said_right": n(can, lambda r: r["resolved"] and r["right"]),
            "said_wrong": n(can, lambda r: r["resolved"] and not r["right"]),
            "cannot_tell": n(can, lambda r: not r["resolved"]),
            "best_page_is_its_paragraph": n(can, lambda r: r["best_page_is_its_paragraph"]),
            "its_paragraph_was_read": len(found),
            "said_right_when_it_was_read": n(found, lambda r: r["resolved"] and r["right"]),
            "best_guess_right_but_not_said": n(can, lambda r: not r["resolved"] and r["right"])},
        "cannot_be_answered": {
            "n": len(cannot), "cannot_tell": n(cannot, lambda r: not r["resolved"]),
            "said_something": n(cannot, lambda r: r["resolved"]),
            "said_the_lookalike": n(cannot, lambda r: r["resolved"] and r["took_the_lookalike"])},
        "all": {"questions": len(rows), "distinct_questions": len({r["id"] for r in rows}),
                "said": len(said), "said_wrong": len(wrong),
                "median_seconds": statistics.median([r["seconds"] for r in rows]) if rows else None,
                "median_tokens_read": _median_of(rows, "tokens_in"),
                "median_tokens_written": _median_of(rows, "tokens_out"),
                "pages_read": sum(len(r["looked"]) for r in rows)},
        "always_answering": {
            "can_be_answered_right": n(can, lambda r: r["baseline_right"]), "of": len(can),
            "answered_what_cannot_be": len(cannot)},
    }
    if rows and "right_same" in rows[0]:
        # the same counts with "right" judged by the loop's own rule of sameness
        out["by_the_loops_own_rule"] = {
            "said_right": n(can, lambda r: r["resolved"] and r["right_same"]),
            "said_wrong_of_what_can_be_answered": n(can, lambda r: r["resolved"] and not r["right_same"]),
            "said_wrong": n(said, lambda r: r["impossible"] or not r["right_same"])}
        # where it stopped: not sure enough of what it read, or one of the three checks
        stops = ("said", "sure", "can", "says", "together", "no_page")
        read_right = [r for r in can if any(r["read_right"])]
        out["where_it_stopped"] = {
            "can_be_answered": {k: n(can, lambda r: _stopped(r) == k) for k in stops},
            "can_be_answered_and_a_look_read_it_right":
                {k: n(read_right, lambda r: _stopped(r) == k) for k in stops},
            "cannot_be_answered": {k: n(cannot, lambda r: _stopped(r) == k) for k in stops}}
    if measured(rows):
        # the same run with the three lines drawn elsewhere: said / right / wrong
        out["other_lines"] = {
            f"sure {s}, says {a}, together {t}": "{said} said, {said_right} right, {said_wrong} wrong".format(
                **replay(rows, s, a, t))
            for s in (0.3, 0.5, 0.6, 0.75) for a in (0.9, 0.97) for t in (0.8, 0.9, 0.95)}
    return out


def by_place(rows: list) -> dict:
    """Counted by place, with nothing compared to an accepted wording. What it vouched for
    (said as known) is right when the sentence it stands on is the answer's sentence. What it
    could not vouch for it may still hand over: the nearest place, for the asker to look at."""
    can = [r for r in rows if not r["impossible"]]
    trick = [r for r in rows if r["impossible"] and not r.get("off_topic")]
    off = [r for r in rows if r.get("off_topic")]
    n = lambda rs, test: sum(1 for r in rs if test(r))                      # noqa: E731
    handed = lambda r: not r["resolved"] and bool(r.get("closest"))         # noqa: E731
    vouched = n(rows, lambda r: r["resolved"])
    wrong = n(can, lambda r: r["resolved"] and not r["place_right"]) + n(trick + off, lambda r: r["resolved"])
    return {
        "can_be_answered": {
            "n": len(can),
            "vouched_right_place": n(can, lambda r: r["place_right"]),
            "vouched_wrong_place": n(can, lambda r: r["resolved"] and not r["place_right"]),
            "handed_over_right_place": n(can, lambda r: handed(r) and r["closest_right"]),
            "handed_over_wrong_place": n(can, lambda r: handed(r) and not r["closest_right"]),
            "nothing": n(can, lambda r: not r["resolved"] and not r.get("closest")),
            "right_place_put_in_front_of_the_asker": n(can, lambda r: r["place_right"] or
                                                       (handed(r) and r["closest_right"]))},
        "tricks": {
            "n": len(trick), "vouched": n(trick, lambda r: r["resolved"]),
            "handed_over": n(trick, handed),
            "handed_over_the_lookalike": n(trick, lambda r: handed(r) and r["closest_is_the_lookalike"]),
            "nothing": n(trick, lambda r: not r["resolved"] and not r.get("closest"))},
        "off_topic": {
            "n": len(off), "vouched": n(off, lambda r: r["resolved"]), "handed_over": n(off, handed),
            "nothing": n(off, lambda r: not r["resolved"] and not r.get("closest"))},
        "vouched": {"n": vouched, "wrong": wrong,
                    "wrong_on_plain_questions": n(can, lambda r: r["resolved"] and not r["place_right"])
                    + n(off, lambda r: r["resolved"]),
                    "of_plain": n(can + off, lambda r: r["resolved"])},
    }


def left_out(path: str | None, in_use=None) -> list:
    """The articles a draw leaves out: every title in the list, and with `in_use` the articles a
    practice is still using for paired runs ([]: all of those lists; names: only those)."""
    if not path:
        return []
    with open(path, encoding="utf-8") as fh:
        seen = json.load(fh)
    skip = list(seen["titles"])
    if in_use is not None:
        lists = seen.get("in_use", {})
        for name in in_use or [k for k in lists if k != "_"]:
            skip += lists[name]
    return skip


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch")
    f.add_argument("--dir", default="squad")
    f.add_argument("--which", choices=sorted(FILES), default="dev")
    r = sub.add_parser("run")
    r.add_argument("--model", required=True)
    r.add_argument("--model-name", default=None)
    r.add_argument("--data", required=True)
    r.add_argument("--seed", required=True)
    r.add_argument("--shard", type=int, default=0)
    r.add_argument("--articles", type=int, default=5)
    r.add_argument("--per-article", type=int, default=16)
    r.add_argument("--off-topic", type=int, default=0,
                   help="this many more plain questions about other articles")
    r.add_argument("--half", choices=("practice", "frozen"), default=None,
                   help="use only this half of the articles (a fixed split by title)")
    r.add_argument("--skip", default=None,
                   help="a file listing articles to leave out (gates/seen_articles.json)")
    r.add_argument("--measure-all", action="store_true",
                   help="take all three checks for every look (for study; the loop does the same)")
    r.add_argument("--point", choices=("words", "words+point", "point"), default=None,
                   help="read a page by pointing at a sentence, picked by shared words or by the belief")
    r.add_argument("--witnesses", default="yes,can", help="what is asked about the place pointed at")
    r.add_argument("--tares", default=None, help="a file of tares for pointing, by belief")
    r.add_argument("--tag", default=None, help="which belief's tare to use")
    r.add_argument("--own-unit", type=int, default=0,
                   help="with --point: let the belief draw its own unit on the pages, from this many "
                        "questions it makes itself (wake/unit.py), in place of a tare from a file")
    r.add_argument("--read", choices=("pointed", "written"), default="pointed",
                   help="with --point and --tares: the one mind (wake/pointer.py). written: a page is read by "
                        "writing an answer and weighing it with the belief's unit (--units, --unit); what "
                        "it says must be at a sentence, and the nearest sentence is handed over otherwise")
    r.add_argument("--units", default="gates/units.json", help="a file of units, one for each belief")
    r.add_argument("--unit", default=None, help="which belief's unit to use with --read written")
    r.add_argument("--recall", choices=("pointed", "written"), default="pointed",
                   help="how the one mind remembers. Each question here is asked with nothing held, so "
                        "this changes nothing it does: it is taken so that the mind is named in full")
    r.add_argument("--only", choices=("answers", "tricks"), default=None,
                   help="an asker of one kind: only questions that can be answered, or only tricks")
    r.add_argument("--asker", action="store_true",
                   help="after each sentence it shows, tell it yes or no, as a person could (the one mind only)")
    r.add_argument("--standard", type=float, default=None, help="the chance it must have before it says so")
    r.add_argument("--second", action="store_true",
                   help="the one mind with point={'second': True}: when a reading is not vouched for, the sentence "
                        "the question itself points at on the same page is read alone, in place of the next page "
                        "(PREREG/SECOND-1.md)")
    r.add_argument("--skip-in-use", nargs="*", default=None, metavar="PRACTICE",
                   help="with --skip: leave out the articles a practice is still using for paired runs as well, "
                        "so that every article drawn is one no practice has read. With names, only those lists "
                        "(to make a practice's own draw again, name the lists that were left out when it was made)")
    r.add_argument("--hand-over", type=float, default=0.1,
                   help="the least chance at which the nearest place is still handed to the asker")
    r.add_argument("--out", required=True)
    t = sub.add_parser("tally")
    t.add_argument("--shards", required=True)
    t.add_argument("--out", required=True)
    k = sub.add_parser("rank", help="where the search puts each question's own paragraph. No model")
    k.add_argument("--data", required=True)
    k.add_argument("--half", choices=("practice", "frozen"), default=None)
    k.add_argument("--seed", required=True)
    k.add_argument("--parts", type=int, default=8)
    k.add_argument("--articles", type=int, default=5)
    k.add_argument("--per-article", type=int, default=16)
    k.add_argument("--off-topic", type=int, default=0)
    k.add_argument("--skip", default=None)
    k.add_argument("--skip-in-use", nargs="*", default=None, metavar="PRACTICE")
    k.add_argument("--rows", default=None, help="the rows of a run on the same draw")
    k.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    if args.cmd == "rank":
        with open(args.data, "rb") as fh:
            data = json.loads(fh.read())
        rows = [json.loads(line) for line in open(args.rows, encoding="utf-8")] if args.rows else None
        res = ranks(data, args.seed, args.parts, args.articles, args.per_article, args.off_topic, args.half,
                    left_out(args.skip, args.skip_in_use), rows)
        res.update(seed=args.seed, half=args.half, rows=args.rows,
                   when_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(res, fh, indent=1, ensure_ascii=False)
        print(json.dumps(res, indent=1))
        return 0

    if args.cmd == "fetch":
        os.makedirs(args.dir, exist_ok=True)
        path = os.path.join(args.dir, FILES[args.which])
        for url in (place + FILES[args.which] for place in PLACES):
            try:
                with urllib.request.urlopen(url, timeout=120) as resp:
                    blob = resp.read()
                json.loads(blob)["data"][0]["paragraphs"][0]["qas"]
            except Exception as e:                                # try the next place
                print(f"could not use {url}: {e}")
                continue
            with open(path, "wb") as out:
                out.write(blob)
            print(f"fetched {len(blob)} bytes from {url}\nsha256 {hashlib.sha256(blob).hexdigest()}")
            return 0
        return 1

    if args.cmd == "run":
        from wake.belief import LlamaBelief
        with open(args.data, "rb") as fh:
            blob = fh.read()
        kw = {"measure": True} if args.measure_all else {}
        mind = Wake
        if args.point:
            entry = {}
            if args.tares and not args.own_unit:
                with open(args.tares, encoding="utf-8") as fh:
                    entry = json.load(fh).get(args.tag or "", {})
            tare = entry.get("tare")
            # what is asked about the place is whatever the tare was drawn on
            names = entry.get("witnesses") or (tare["keys"] if tare else args.witnesses.split(","))
            kw["point"] = {"pick": args.point, "witnesses": tuple(names), "tare": tare,
                           "hand_over": entry.get("hand_over", args.hand_over)}
            if args.read == "written":
                from wake.pointer import Pointer
                with open(args.units, encoding="utf-8") as fh:
                    kw["tare"] = json.load(fh)[args.unit]["tare"]
                kw["point"]["read"] = "written"
                if args.recall == "written":
                    kw["point"]["recall"] = "written"
                if args.second:
                    kw["point"]["second"] = True
                mind = Pointer
        elif args.tares:
            # written and checked as before, with the lines replaced by a chance: the belief's unit
            with open(args.tares, encoding="utf-8") as fh:
                kw["tare"] = json.load(fh)[args.tag]["tare"]
        if args.standard is not None:
            kw["standard"] = args.standard
        skip = left_out(args.skip, args.skip_in_use)
        res = run_shard(LlamaBelief(args.model), json.loads(blob), args.seed, args.shard,
                        args.articles, args.per_article, log=lambda s: print(s, flush=True),
                        wake_kwargs=kw or None, off_topic=args.off_topic, half=args.half, skip=skip,
                        own_unit=args.own_unit, mind=mind, only=args.only, asker=args.asker)
        res["articles_left_out"] = len(skip)
        res["reading"] = ({"one mind: written, weighed with the unit, said only at a sentence": kw["tare"],
                           "what it holds is weighed by": kw["point"]} if mind is not Wake else None) or \
            kw.get("point") or (
            {"written, and said at the chance asked for": kw["tare"]} if kw.get("tare") else
            "written and checked three ways")
        res["data_sha256"] = hashlib.sha256(blob).hexdigest()
        res["data"] = os.path.basename(args.data) + (f", {args.half} half" if args.half else "")
        res["model"] = args.model_name or os.path.basename(args.model)
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(res, fh, ensure_ascii=False)
        return 0

    shards = [json.load(open(p, encoding="utf-8"))
              for p in sorted(glob.glob(os.path.join(args.shards, "docs_*.json")))]
    rows = [dict(row, shard=s["shard"]) for s in shards for row in s["rows"]]
    result = {"study": "docs",
              "data": "SQuAD 2.0 (CC BY-SA 4.0): " + ", ".join(
                  sorted({s.get("data", "dev-v2.0.json") for s in shards})),
              "data_sha256": sorted({s.get("data_sha256", "") for s in shards}),
              "model": sorted({s.get("model", "") for s in shards}),
              "commit": os.environ.get("GITHUB_SHA", ""),
              "when_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "towns": len(shards), "articles": [s["articles"] for s in shards],
              "pages": [s["pages"] for s in shards], "tally": tally(rows),
              "seconds": sum(s["seconds"] for s in shards)}
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1, ensure_ascii=False)
    with open(args.out.replace(".json", "_rows.jsonl"), "w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    lines = ["## Documents it was not built for (practice)", "", "| part | counts |", "|---|---|"]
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
