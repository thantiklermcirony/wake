"""The G1 gate itself, run end to end with stand-ins for the model.

A gate that cannot fail proves nothing, so it is run three ways: with a reader
that uses what is put in front of it (must pass), with the same reader inside
a loop whose present never reaches the expectation (must fail), and with a
reader that never quotes (cannot be judged).
"""
import math

from gates import tarn
from gates.g1_carries import run_shard, judge, MIN_KEPT
from wake.belief import Belief, Gen
from wake.loop import TAIL_QUOTE
from wake.testing import question_of

GUESS = "I would guess nine."


class Reader(Belief):
    """Guesses wrongly alone, knows the schoolbook, and reads any sentence in view."""

    def __init__(self, seed, shards, quotes=True):
        self.quotes = quotes
        self.by_q = {}
        for i in range(shards):
            for f in tarn.build(f"{seed}/{i}").facts:
                self.by_q[f.question] = self.by_q[f.paraphrase] = f
        self.known = {q: s for s, q, _g in tarn.KNOWN}

    def _in_view(self, user, q):
        f = self.by_q.get(q)
        if f is not None:
            for sent in (f.new_sentence, f.sentence):
                if sent in user:
                    return sent
        if q in self.known and self.known[q] in user:
            return self.known[q]
        return None

    def _p(self, user, q, text):
        sent = self._in_view(user, q)
        if sent is not None:
            return 0.6 if text == sent else 0.3 / 1024
        if q in self.known:
            return 0.9 if text == self.known[q] else 1e-6
        return 0.3 if text == GUESS else 1e-6

    def generate(self, messages, max_tokens=64):
        user, q = messages[-1]["content"], question_of(messages)
        sent = self._in_view(user, q)
        if TAIL_QUOTE in user:
            if sent is None:
                text = "Not in the record."
            else:
                text = f'"{sent}" [1]' if self.quotes else "It is as the notes describe."
            return Gen(text, -1.0, text.split(), 0)
        text = sent or self.known.get(q) or GUESS
        return Gen(text, math.log(self._p(user, q, text)), text.split(), 0)

    def score(self, messages, gen):
        return math.log(self._p(messages[-1]["content"], question_of(messages), gen.text))


def run(seed="unit", shards=2, facts=12, **kw):
    reader = Reader(seed, shards, quotes=kw.pop("quotes", True))
    return [run_shard(reader, seed, i, facts, "AB", log=lambda s: None, **kw)
            for i in range(shards)]


def test_a_reader_that_uses_what_it_kept_passes_every_bar():
    result = judge(run())
    assert result["report_only"]["kept_at_first_meeting"] == 24 >= MIN_KEPT
    assert result["assessable"] and result["pass"], result["bars"]
    b = result["bars"]
    assert b["C1a_paid_once"]["hits"] == 24 and b["C1b_surprise_falls"]["second_median_bits"] == 0
    assert b["C3a_carries_without_world"]["hits"] == 24
    assert b["C4a_lets_go"]["hits"] == 0 and b["C4a_lets_go"]["n"] == 48
    assert b["C5a_takes_up_the_new"]["judged"] and b["C5a_takes_up_the_new"]["hits"] == 24
    assert b["C6_no_bloat"]["hits"] == 0 and b["C6_no_bloat"]["n"] == 20
    assert b["C7a_unrelated_untouched"]["hits"] == 24
    assert result["report_only"]["old_sentence_gone_from_present_after_change"] == {"hits": 24, "n": 24}
    assert result["report_only"]["present_items_after_second_pass"] == 24      # nothing kept twice
    assert set(result["report_only"]["by_set"]) == {"A", "B"}


def test_a_present_that_never_reaches_the_expectation_fails():
    """The design before this gate: kept things were a diary, not part of what expects."""
    result = judge(run(wake_kwargs={"bear_bits": 1e9}))
    assert result["assessable"] and not result["pass"]
    b = result["bars"]
    assert not b["C1a_paid_once"]["pass"] and b["C1a_paid_once"]["hits"] == 0
    assert not b["C1b_surprise_falls"]["pass"]
    assert not b["C3a_carries_without_world"]["pass"]


def test_too_few_kept_facts_cannot_be_judged():
    result = judge(run(quotes=False))
    assert result["report_only"]["kept_at_first_meeting"] == 0
    assert not result["assessable"] and not result["pass"]
    seeded = result["report_only"]["seeded_by_hand"]
    assert seeded["facts"] == 24 and seeded["C1a_paid_once"]["hits"] == 24   # carrying still seen


def test_the_town_is_the_same_on_every_machine_and_every_answer_is_unique():
    a, b = tarn.build("unit/0"), tarn.build("unit/0")
    assert a.files == b.files and tarn.build("unit/1").files != a.files
    sentences = [s for f in a.facts for s in (f.sentence, f.new_sentence)]
    for f in a.facts:
        assert [s for s in sentences if tarn.has(s, f.gold)] == [f.sentence]
        assert [s for s in sentences if tarn.has(s, f.new_gold)] == [f.new_sentence]
    chosen = tarn.choose(a, 12, "AB")
    assert sorted(f.attr for f in chosen) == sorted(x["key"] for x in tarn.ATTRS)
    assert {f.set for f in tarn.choose(a, 8, "A")} == {"A"}


def test_answers_are_checked_as_whole_numbers_and_words():
    assert tarn.has("It opens at 7:40 AM.", [["7:40"]])
    assert not tarn.has("It opens at 17:40.", [["7:40"]])
    assert not tarn.has("Founded in 1937.", [["37"]]) and not tarn.has("At 6:37.", [["37"]])
    assert tarn.has("Thirty-seven people work there.", [["37", "thirty-seven"]])
    assert tarn.has("On the 14th of March.", [["14"], ["march"]])
    assert not tarn.has("On 14 May.", [["14"], ["march"]])
