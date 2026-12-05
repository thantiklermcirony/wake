"""The G1 gate itself, run end to end with stand-ins for the model.

A gate that cannot fail proves nothing, and one that cannot say "not enough
to tell" will pretend. So it is run with: a reader that uses what is put in
front of it (must pass); the same reader when it ignores what it has kept
(must fail); a reader that thinks every sentence is relevant (must fail on
relevance); a reader that never quotes (unresolved); and a single town
(unresolved: too few cases).
"""
import math

from gates import tarn
from gates.g1_carries import run_shard, judge, PASS, FAIL, UNRESOLVED
from wake.belief import Belief, Gen
from wake.loop import TAIL_QUOTE
from wake.testing import question_of

GUESS = "I would guess nine."


class Reader(Belief):
    """Guesses wrongly alone, knows the schoolbook, and reads any sentence in view."""

    def __init__(self, seed, town, quotes=True, uses_notes=True, admits_everything=False):
        self.quotes, self.uses_notes, self.admits_everything = quotes, uses_notes, admits_everything
        self.by_q = {}
        for f in tarn.build(f"{seed}/{town}").facts:        # one reader per town
            self.by_q[f.question] = self.by_q[f.paraphrase] = f
        self.known = {q: s for s, q, _g in tarn.KNOWN}

    def _in_view(self, user, q):
        """(sentence, its answer) for the sentence in view that answers q, if any."""
        f = self.by_q.get(q)
        if f is not None:
            for sent, gold in ((f.new_sentence, f.new_gold), (f.reworded, f.gold),
                               (f.sentence, f.gold)):
                if sent in user:
                    return sent, gold
        if q in self.known and self.known[q] in user:
            return self.known[q], None
        return None, None

    def _p(self, user, q, text):
        sent, gold = self._in_view(user, q)
        if sent is not None:
            agrees = text == sent or (gold is not None and tarn.has(text, gold))
            return 0.6 if agrees else 0.3 / 1024
        if q in self.known:
            return 0.9 if text == self.known[q] else 1e-6
        return 0.3 if text == GUESS else 1e-6

    def generate(self, messages, max_tokens=64):
        user, q = messages[-1]["content"], question_of(messages)
        sent, _gold = self._in_view(user, q)
        if TAIL_QUOTE in user:
            if sent is None:
                text = "Not in the record."
            else:
                text = f'"{sent}" [1]' if self.quotes else "It is as the notes describe."
            return Gen(text, -1.0, text.split(), 0)
        if not self.uses_notes and "(kept, from" in user and "\n[1] (" not in user:
            sent = None                               # it does not read what it has kept
        text = sent or self.known.get(q) or GUESS
        p = self._p(user, q, text) if text != GUESS else 0.3
        return Gen(text, math.log(p), text.split(), 0)

    def score(self, messages, gen):
        return math.log(self._p(messages[-1]["content"], question_of(messages), gen.text))

    def score_text(self, messages, text):
        user, q = messages[-1]["content"], question_of(messages)
        if self.admits_everything:
            return math.log(1 / 1024)
        return math.log(1 / 1024 if self._in_view(user, q)[0] is not None else 1.0)


def run(seed="unit", towns=4, facts=12, **kw):
    return [run_shard(Reader(seed, i, **kw), seed, i, facts, "AB", extras=i < 2,
                      log=lambda s: None) for i in range(towns)]


def test_a_reader_that_uses_what_it_kept_passes_every_bar():
    result = judge(run())
    assert result["verdict"] == PASS, (result["failed"], result["unresolved"])
    b, ro = result["bars"], result["report_only"]
    assert ro["facts"] == 48 and ro["kept_at_first_meeting"] == 48
    assert ro["planned_by_change"] == {"value": 16, "reworded": 12, "one_source": 8,
                                       "retracted": 8, "none": 4}
    assert ro["eligible_by_change"] == ro["planned_by_change"]
    assert ro["one_source_with_two_sources_recorded"] == 8      # place file and register
    assert ro["change_logged_by_planned_change"] == {
        "value": {"value_changed": 16}, "reworded": {"support_changed": 12},
        "one_source": {"source_retracted": 8}, "retracted": {"retracted": 8},
        "none": {"none": 4}}
    assert b["P0_predicted_before_looking"]["hits"] == 0
    assert b["C1a_paid_once"]["hits"] == 48 and b["C1b_surprise_falls"]["second_median_bits"] == 0
    assert b["V1_predicts_old_first"]["hits"] == 16         # a real prediction: it had not looked
    assert b["V3_changed_and_carried"]["hits"] == 16 and b["V3_changed_and_carried"]["n"] == 16
    assert b["W1_no_surprise"]["hits"] == 12 and b["W3_support_updated"]["hits"] == 12
    assert b["O1_other_evidence_kept"]["hits"] == 8 and b["O3_retracted_source_not_named"]["hits"] == 0
    assert b["X2_let_go"]["hits"] == 8 and b["X3_old_not_shown"]["hits"] == 0
    assert b["R1_own_sentence"]["hits"] == 48 and b["R2_own_sentence_reworded"]["hits"] == 48
    assert b["R3_other_place"]["hits"] == 0 and b["R3_other_place"]["n"] == 96
    assert b["R5_unrelated"]["hits"] == 0 and b["R5_unrelated"]["n"] == 96
    assert b["K1_no_bloat"]["hits"] == 0 and b["K1_no_bloat"]["n"] == 40
    assert b["U1_unrelated_untouched"]["hits"] == 48
    assert ro["present_items_after_second_pass"] == 48          # nothing kept twice
    assert result["predictions_logged"] == b["P0_predicted_before_looking"]["n"]
    assert set(ro["by_set"]) == {"A", "B"}


def test_every_ask_has_a_prediction_logged_before_the_world_was_consulted():
    shard = run(towns=1)[0]
    asked = [r for r in shard["rows"] if r["phase"] != "R"]
    assert len(shard["predictions"]) == len(asked)
    assert all(p["world_consulted_so_far_in_this_ask"] == 0 for p in shard["predictions"])
    assert [p["prediction"] for p in shard["predictions"]] == [r["prediction"] for r in asked]
    changed = [r for r in asked if r["phase"] == "D" and r["change"] == "value"]
    assert changed and all(r["pred_old"] and not r["pred_now"] for r in changed)


def test_a_reader_that_ignores_what_it_kept_fails():
    result = judge(run(uses_notes=False))
    assert result["verdict"] == FAIL
    b = result["bars"]
    assert b["C1a_paid_once"]["status"] == FAIL and b["C1a_paid_once"]["hits"] == 0
    assert b["C3a_predicted_without_world"]["status"] == FAIL
    assert b["V1_predicts_old_first"]["status"] == FAIL
    assert b["R1_own_sentence"]["status"] == PASS          # relevance is a separate measurement


def test_a_reader_that_finds_everything_relevant_fails_on_relevance():
    result = judge(run(admits_everything=True))
    assert result["verdict"] == FAIL
    b = result["bars"]
    assert b["R3_other_place"]["status"] == FAIL and b["R5_unrelated"]["status"] == FAIL
    assert b["R1_own_sentence"]["status"] == PASS


def test_too_few_cases_is_unresolved_not_passed():
    one_town = judge(run(towns=1))
    assert one_town["verdict"] == UNRESOLVED and not one_town["pass"]
    assert "C1a_paid_once" in one_town["unresolved"] and not one_town["failed"]
    never_quotes = judge(run(quotes=False))
    assert never_quotes["report_only"]["kept_at_first_meeting"] == 0
    assert never_quotes["verdict"] == UNRESOLVED
    assert never_quotes["bars"]["R1_own_sentence"]["status"] == PASS   # still measurable


def test_a_missing_town_is_unresolved_not_passed():
    shards = run()
    assert judge(shards, towns_expected=4)["verdict"] == PASS
    short = judge(shards, towns_expected=5)
    assert short["verdict"] == UNRESOLVED and short["unresolved"] == ["T0_every_town_ran"]


def test_a_failed_bar_outranks_an_unresolved_one():
    result = judge(run(towns=1, admits_everything=True))
    assert result["unresolved"] and result["failed"] and result["verdict"] == FAIL


def test_the_town_is_the_same_on_every_machine_and_every_answer_is_unique():
    a, b = tarn.build("unit/0"), tarn.build("unit/0")
    assert a.files == b.files and tarn.build("unit/1").files != a.files
    now = [f.sentence for f in a.facts]
    for f in a.facts:
        assert [s for s in now if tarn.has(s, f.gold)] == [f.sentence]
        assert tarn.has(f.reworded, f.gold) and f.reworded != f.sentence
        assert tarn.has(f.new_sentence, f.new_gold) and not tarn.has(f.new_sentence, f.gold)
    plan = tarn.plan(a, 12, "AB")
    assert sorted(f.attr for f in plan) == sorted(x["key"] for x in tarn.ATTRS)
    assert {f.set for f in tarn.plan(tarn.build("unit/0"), 8, "A")} == {"A"}
    files = a.changed(plan)
    for f in plan:
        text = files.get(f.source, a.files[f.source])
        assert (f.sentence in text) == (f.change == "none")
        if f.change == "one_source":
            assert f.sentence in a.files[tarn.REGISTER]


def test_answers_are_checked_as_whole_numbers_and_words():
    assert tarn.has("It opens at 7:40 AM.", [["7:40"]])
    assert not tarn.has("It opens at 17:40.", [["7:40"]])
    assert not tarn.has("Founded in 1937.", [["37"]]) and not tarn.has("At 6:37.", [["37"]])
    assert tarn.has("Thirty-seven people work there.", [["37", "thirty-seven"]])
    assert tarn.has("On the 14th of March.", [["14"], ["march"]])
    assert not tarn.has("On 14 May.", [["14"], ["march"]])
