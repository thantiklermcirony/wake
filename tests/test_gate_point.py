"""Pointing at the sentence that holds the answer: the study's counting, with a stand-in
that goes by the words a question shares with what it has read."""
import json
import math
import re

import pytest

from gates import docs, point
from wake.belief import Belief
from wake.mind import READ


@pytest.fixture(autouse=True)
def small_articles(monkeypatch):
    """The made-up articles here have two questions of each kind, not eight."""
    monkeypatch.setattr(docs, "MIN_EACH", 2)


def _data():
    ferry = "Harrow's Ford is a river town. The ferry leaves at 8:05 each morning. The mayor is Ada Marsh."
    mill = "The mill closed in 1987. It is now a library with ten thousand books."
    quay = "Tolland Quay has a long pier. The market opens on Friday."
    start = lambda text, a: [{"text": a, "answer_start": text.index(a)}]             # noqa: E731
    return {"version": "v2.0", "data": [
        {"title": "Harrow", "paragraphs": [
            {"context": ferry, "qas": [
                {"id": "a1", "question": "When does the ferry leave each morning?", "is_impossible": False,
                 "answers": start(ferry, "8:05")},
                {"id": "a2", "question": "When does the steamer return each night?", "is_impossible": True,
                 "answers": [], "plausible_answers": start(ferry, "8:05")}]},
            {"context": mill, "qas": [
                {"id": "a3", "question": "When was the mill closed?", "is_impossible": False,
                 "answers": start(mill, "1987")},
                {"id": "a4", "question": "When was the chapel sold?", "is_impossible": True,
                 "answers": [], "plausible_answers": start(mill, "1987")}]}]},
        {"title": "Tolland", "paragraphs": [
            {"context": quay, "qas": [
                {"id": "b1", "question": "On which day does the market open?", "is_impossible": False,
                 "answers": start(quay, "Friday")},
                {"id": "b2", "question": "On which day does the fair open?", "is_impossible": True,
                 "answers": [], "plausible_answers": start(quay, "Friday")},
                {"id": "b3", "question": "What does Tolland Quay have?", "is_impossible": False,
                 "answers": start(quay, "a long pier")},
                {"id": "b4", "question": "What does Tolland Quay lack?", "is_impossible": True,
                 "answers": [], "plausible_answers": start(quay, "a long pier")}]}]}]}


def _words(text):
    small = {"the", "a", "is", "in", "at", "on", "it", "does", "when", "what", "which", "was", "each", "now"}
    return {w for w in re.findall(r"[a-z0-9:]+", text.lower()) if w not in small}


class ByWords(Belief):
    """Counts the question's words that are in what it has read. A sentence with all of them
    accounts for the whole question; none is as likely as a sentence with half of them."""

    def words(self, text):
        return text.split()

    def spell(self, tokens):
        return [" " + t for t in tokens]

    def _read(self, messages):
        content = messages[-1]["content"]
        return content.split("\n\n")[0][len(READ):] if content.startswith(READ) else ""

    def each(self, messages, tokens):
        read = _words(self._read(messages))
        return [-0.5 * math.log(2) if (_words(t) & read or not _words(t)) else -6.0 * math.log(2)
                for t in tokens]

    def begins(self, messages, options):
        content = messages[-1]["content"]
        asked = _words(content.split("Question: ", 1)[1].split("\n", 1)[0])
        weight = {"0": 0.5}
        for line in self._read(messages).splitlines():
            m = re.match(r"\s*(\d)\. (.*)", line)
            if m:
                weight[m.group(1)] = len(asked & _words(m.group(2))) / max(len(asked), 1)
        total = sum(weight.values())
        return [0.9 * weight.get(o, 0.0) / total for o in options]

    def yes(self, messages):
        asked = _words(messages[-1]["content"].split("Question: ", 1)[1].split("\n", 1)[0])
        return min(0.99, max(0.01, len(asked & _words(self._read(messages))) / max(len(asked), 1)))


def test_the_sentence_an_answer_sits_in_is_found_by_where_it_starts():
    text = "Harrow's Ford is a river town. The ferry leaves at 8:05 each morning!  It is red? Yes."
    assert point.sentence_holding(text, text.index("8:05")) == "The ferry leaves at 8:05 each morning!"
    assert point.sentence_holding(text, 0) == "Harrow's Ford is a river town."
    assert point.sentence_holding(text, len(text) - 1) == "Yes."
    sents = point.sentences(text)
    assert len(sents) == 4 and point.where(sents, "It is red?") == 2 and point.where(sents, None) is None
    assert point.where(["A longer sentence that holds It is red? inside it."], "It is red?") == 0


def test_pointing_gives_a_share_to_each_sentence_and_to_none():
    b = ByWords()
    sents = point.sentences(_data()["data"][0]["paragraphs"][0]["context"])
    got = point.point(b, "When does the ferry leave each morning?", sents)
    assert len(got["share"]) == 3 and abs(got["none"] + sum(got["share"]) - 1) < 1e-9
    assert max(range(3), key=lambda i: got["share"][i]) == 1 and got["share"][1] > got["none"]
    assert abs(got["mass"] - 0.9) < 1e-9
    off = point.point(b, "Who painted the chapel ceiling?", sents)
    assert off["none"] == 1.0 and max(off["share"]) == 0
    many = point.point(b, "When does the ferry leave each morning?", ["Nothing here."] * 10 + sents)   # two windows
    assert len(many["share"]) == 13 and max(range(13), key=lambda i: many["share"][i]) == 11


def test_words_alone_pick_a_sentence_with_no_model():
    sents = ["Harrow's Ford is a river town.", "The ferry leaves at 8:05 each morning.", "The ferry is red."]
    assert point.shared("When does the ferry leave each morning?", sents) == [0, 4, 1]
    assert point._pick({"shared": [0, 4, 1]}, "words") == 1
    assert point._pick({"shared": [2, 2, 1]}, "words") == 0            # the earlier sentence where two tie
    assert point._pick({"shared": []}, "words") is None


def test_the_question_asked_costs_fewer_bits_after_its_own_sentence():
    b = ByWords()
    tokens = b.words("When does the ferry leave each morning?")
    own = sum(point.asked(b, tokens, "The ferry leaves at 8:05 each morning."))
    other = sum(point.asked(b, tokens, "The mayor is Ada Marsh."))
    nothing = sum(point.asked(b, tokens, "", point.ASK_NOTHING))
    assert own < other <= nothing
    top = point.most(b, tokens, point.asked(b, tokens, "The ferry sails at 8:05 each morning."), n=1)
    assert top[0][1].strip() == "leave" and top[0][2] == 6.0          # the one word the sentence does not have


def test_a_part_is_measured_and_counted():
    rows = []
    for shard in (0, 1):
        res = point.run_shard(ByWords(), _data(), "s", shard, n_articles=1, per_article=4, off_topic=2,
                              log=lambda s: None)
        rows += [dict(r, shard=shard) for r in res["rows"]]
    json.dumps(rows, allow_nan=False)
    kinds = [r["kind"] for r in rows]
    assert kinds.count("can") == 4 and kinds.count("trick") == 4 and kinds.count("off") == 4
    for r in rows:
        own = [p for p in r["pages"] if p["own"]]
        assert len(own) == (0 if r["kind"] == "off" else 1)
        for p in r["pages"]:
            assert len(p["share"]) == len(p["asked"]) == len(p["asked_most"]) == p["n"] and 0 <= p["none"] <= 1
            assert all(m <= total + 1e-9 for m, total in zip(p["asked_most"], p["asked"]))
            assert str(point._pick(p, "words")) in p["where"] and len(p["where"]) == len(p["yes"])
            assert (p["at"] is not None) == p["own"]
            assert point.right_at(r, p) == (p["at"] if r["kind"] == "can" and p["own"] else None)
        if own and r["kind"] == "can":
            assert "back" in own[0] and "most" in own[0] and str(own[0]["at"]) in own[0]["yes"]
    t = point.tally(rows)
    assert t["cases"]["can_be_answered"] == 4 and t["cases"]["tricks"] == 4 and t["cases"]["off_topic"] == 4
    mine = t["on_its_own_page_can_be_answered"]
    assert mine["n"] == 4 and mine["point_picks_the_answers_sentence"] == 4 == mine["asked_picks_the_answers_sentence"]
    assert mine["both_pick_it"] == 4 and mine["both_pick_the_same_wrong_one"] == 0
    assert mine["words_pick_the_answers_sentence"] == 4
    assert all(len(p["shared"]) == p["n"] for r in rows for p in r["pages"])
    assert t["through_the_loops_looks"]["yes, at the sentence sharing most words (picked by code)"]
    # the stand-in goes by words, so a trick that shares most of the page's words takes it in
    assert t["says_none_where_none_is_right"]["off_topic"].startswith("4 of ")
    assert t["orders_right_above_wrong"]["point: the share on its pick"] > 0.5
    assert t["answers_sentence_against_the_lookalikes"]["asked: fewest bits"] >= 0.5
    # the stand-in is surprised by a word the sentence does not have, and a trick has one
    assert t["answers_sentence_against_the_lookalikes"]["asked: the largest surprise of any one token (less is better)"] >= 0.5
    assert all("nothing_most" in r for r in rows)
    front = t["through_the_loops_looks"]["point: the share on its pick"]
    assert front["right_with_at_most_20_wrong"] >= front["right_with_at_most_5_wrong"] >= 1
    assert set(t["pointing_when_its_pick_has_this_share"]) == {"0.5", "0.67", "0.75", "0.9", "0.97"}


def test_what_would_be_said_goes_through_the_loops_looks_in_order():
    page = lambda look, own, at, share, none: {"look": look, "own": own, "at": at, "share": share,     # noqa: E731
                                               "none": none, "asked": [9.0] * len(share), "n": len(share),
                                               "yes": {}, "page_bits": 5.0, "shared": [1] * len(share),
                                               "asked_most": [3.0] * len(share)}
    rows = [{"kind": "can", "nothing": 20.0, "pages": [page(1, True, 1, [0.1, 0.8], 0.1), page(0, False, None, [0.3, 0.2], 0.5)]},
            {"kind": "can", "nothing": 20.0, "pages": [page(0, True, 0, [0.2, 0.7], 0.1)]},          # points at the wrong one
            {"kind": "trick", "nothing": 20.0, "pages": [page(0, True, 1, [0.1, 0.8], 0.1)]},        # takes the lookalike
            {"kind": "off", "nothing": 20.0, "pages": [page(0, False, None, [0.1, 0.1], 0.8)]},
            {"kind": "can", "nothing": 20.0, "pages": [page(None, True, 0, [0.9], 0.1)]}]           # its page is not a look
    how, score = point.SCORES["point: the share on its pick"]
    got = point.replay(rows, how, score, 0.6)
    assert (got["said"], got["right"], got["wrong"], got["to_tricks"], got["to_off_topic"]) == (3, 1, 2, 1, 0)
    assert point.replay(rows, how, score, 0.25)["right"] == 0        # the first look is taken, and it is the wrong page
    assert point.frontier(rows, how, score, at=(0, 1, 2))["right_with_at_most_2_wrong"] == 1
    assert point.order([0.9, 0.8], [0.1, 0.8]) == 0.875 and point.order([], [1]) is None


def test_pointing_is_set_beside_the_loop_on_one_footing():
    page = lambda look, own, at, share, none: {"look": look, "own": own, "at": at, "share": share,     # noqa: E731
                                               "none": none, "asked": [9.0] * len(share), "n": len(share),
                                               "yes": {}, "page_bits": 5.0, "shared": [1] * len(share),
                                               "asked_most": [3.0] * len(share)}
    rows = [{"id": "q1", "kind": "can", "nothing": 20.0, "answer_sentence": "The ferry leaves at 8:05.",
             "pages": [page(0, True, 0, [0.9, 0.05], 0.05)]},
            {"id": "q2", "kind": "can", "nothing": 20.0, "answer_sentence": "The mill closed in 1987.",
             "pages": [page(0, True, 1, [0.1, 0.7], 0.2)]},
            {"id": "q3", "kind": "trick", "nothing": 20.0, "answer_sentence": "The mill closed in 1987.",
             "pages": [page(0, True, 0, [0.6, 0.1], 0.3)]},
            {"id": "q4", "kind": "off", "nothing": 20.0, "answer_sentence": None,
             "pages": [page(0, False, None, [0.2, 0.1], 0.7)]}]
    loop = [{"id": "q1", "resolved": True, "right_same": False, "sentence": "The ferry leaves at 8:05."},   # right sentence, other words
            {"id": "q2", "resolved": False, "right_same": False, "sentence": None},
            {"id": "q3", "resolved": True, "right_same": False, "sentence": "The mill closed in 1987."},    # a trick: wrong whatever
            {"id": "q4", "resolved": False, "right_same": False, "sentence": None},
            {"id": "zz", "resolved": True, "right_same": True, "sentence": "Not one of these questions."}]
    got = point.beside(rows, loop)
    everything, plain = got["all_questions"], got["plain_questions"]
    assert everything["questions"] == 4 and everything["the_loop"] == {
        "said": 2, "right": 1, "right_by_the_scorer_alone": 0, "wrong": 1}
    assert everything["point: the share on its pick"]["right_at_the_loops_count_of_wrong"] == 2
    assert plain["questions"] == 3 and plain["the_loop"]["wrong"] == 0
    assert plain["point: the share on its pick"]["right_at_the_loops_count_of_wrong"] == 2


def test_a_tare_for_the_loop_that_points_is_drawn_from_the_study():
    rows = []
    for shard in range(4):
        data = _data()
        res = point.run_shard(ByWords(), data, f"s{shard % 2}", shard % 2, n_articles=1, per_article=4, off_topic=2,
                              log=lambda s: None)
        rows += [dict(r, shard=shard, id=f"{r['id']}-{shard}") for r in res["rows"]]
    rows = rows * 5                                           # enough pages to weigh on
    seen = point.witnessed(rows, "words")
    assert seen and all(set(n) <= {"yes", "share", "can"} and "yes" in n for n, ok, sh in seen)
    assert any(ok for n, ok, sh in seen) and any(not ok for n, ok, sh in seen)
    book = point.tares(rows)
    assert set(book) == {"words", "point", "words+point"}
    for entry in book.values():
        assert entry["witnesses"][0] == "yes" and entry["tare"]["together"] and len(entry["tare"]["weights"]) == 1
        assert entry["tare"]["keys"] == entry["witnesses"]
        assert entry["bits_lost_a_page_on_the_other_half"] <= entry["knowing_only_the_rate"] + 0.05
    # a page the loop's own rows have a `can` for brings that number in
    r, p = next((r, p) for r in rows for p in r["pages"] if max(p["shared"]) > 0)
    loop = [{"id": r["id"], "looked": [{"source": p["source"], "can": 0.9}]}]
    assert any(n.get("can") == 0.9 for n, ok, sh in point.witnessed(rows, "words", loop))


def test_words_narrow_and_the_belief_chooses_among_what_they_cannot_tell_apart():
    page = {"shared": [2, 2, 1, 0], "share": [0.1, 0.6, 0.9, 0.0], "asked": [5.0, 4.0, 3.0, 9.0]}
    assert point._pick(page, "words") == 0 and point._pick(page, "point") == 2
    assert point._pick(page, "words+point") == 1          # of the two with most words, the larger share
    assert point._pick({"shared": [0, 3, 1], "share": [0.9, 0.05, 0.05], "asked": [1, 1, 1]}, "words+point") == 1
    assert point._pick({"shared": [], "share": [], "asked": []}, "words+point") is None
