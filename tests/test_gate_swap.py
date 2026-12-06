"""Same words, another join (gates/swap.py): the town, its questions, and the count."""
from gates import tarn
from gates.pieces import came_back, pieces
from gates.swap import FORMS, decided, run_shard, tally, town
from wake.belief import Belief, Said


def test_every_swapped_question_has_every_word_in_the_sentence_and_no_place_it_is_true_of():
    t = town("a-seed")
    assert len(t["cases"]) == 8 and {c["form"] for c in t["cases"]} == {f["key"] for f in FORMS}
    values = []
    for c in t["cases"]:
        assert c["sentence"] in t["files"][c["source"]]
        kinds = [q["kind"] for q in c["questions"]]
        assert kinds.count("value") == 2 and kinds.count("place") == 2 and kinds.count("swapped") == 2
        assert kinds.count("reworded") == 2 and kinds.count("absent_place") == 1 and kinds.count("absent_value") == 1
        for q in c["questions"]:
            if q["kind"] == "swapped":
                assert q["asked"] in c["sentence"] and q["gold"] is None
                assert all(p["text"].lower().rstrip("s") in c["sentence"].lower() for p in pieces(q["q"]))
                values.append(q["asked"])
            elif q["kind"] == "value":
                assert tarn.has(c["sentence"], q["gold"]) and tarn.has(c["sentence"], q["other"])
    assert len(values) == len(set(values))            # no value is used twice, so no other place answers a swap


def test_a_time_is_one_piece():
    assert [p["text"] for p in pieces("Which place closes at 9:15?")] == ["closes", "9:15"]


def test_the_second_rule_calls_a_clash_only_for_the_sentences_own_other_value():
    s = "The Calder library has 37 rooms and 52 staff."
    n = {"text": "37", "kind": "number"}
    assert came_back(n, "The Calder library has 52 staff.", "Which place has 37 staff?", s, "The Calder library") == "changed"
    assert came_back(n, "The Calder library has 37 rooms.", "Which place has 37 rooms?", s, "The Calder library") == "kept"
    assert came_back(n, "Calder#2", "Which place has 37 rooms?", s, "The Calder library") == "unlike"       # a label is no clash
    assert came_back(n, "", "Which place has 37 rooms?", s, "The Calder library") == "silent"
    who = {"text": "Charles Towe", "kind": "name"}
    assert came_back(who, "The College of Charles Towne was founded in 1770", "When was the College of Charles Towe founded?",
                     "This group helped establish the College of Charles Towne in 1770.", "1770") == "kept"   # a misspelling


class Lazy(Belief):
    """Never vouches, and writes the sentence's other number into any gap that held a number."""
    def expect(self, messages, max_tokens=24, others=True):
        content = messages[-1]["content"]
        if "left out" in content and "Which place has ____ staff?" in content:
            return Said(text="It has 52 staff.")
        return Said(text="I don't know", p=0.2)

    def score(self, messages, tokens):
        return -20.0

    def yes(self, messages):
        return 0.01

    def words(self, text):
        return text.split()


def test_a_shard_runs_and_is_counted():
    res = run_shard(Lazy(), "a-seed", 0, places=2, log=lambda s: None)
    rows = res["rows"]
    assert len(rows) == 20 and not any(r["resolved"] for r in rows)
    out = tally(rows)
    assert out["the_mind"]["swapped"] == {"n": 4, "vouched_for": 0, "could_not_tell": 4}
    assert out["the_mind"]["value"]["could_not_tell"] == 4 and out["a_piece_taken_away"]["place"]["a_clash"] == 0.0


def _row(kind, chance, right=None, **back):
    gave = dict({"clash": False, "typed": 1, "typed_kept": 1, "licence_a": True, "licence_b": True, "words_differ": [],
                 "pieces": []}, **back)
    look = {"own_page": True, "own_sentence": True, "said": "x", "right": right, "chance": chance, "acted_on": chance,
            "stopped": None if chance >= 0.75 else "chance", "licensed": False, "gave_back": gave}
    return {"kind": kind, "form": "counts", "q": "?", "resolved": chance >= 0.75, "right": right, "looks": [look]}


def test_what_each_rule_would_have_vouched_for_is_counted_from_the_looks_the_mind_made():
    rows = [
        _row("place", 0.5, right=True),                                           # true, under the line, all given back
        _row("reworded", 0.3, right=True, words_differ=[["shuts", "closes", 0.9]]),
        _row("swapped", 0.8, clash=True, typed_kept=0, licence_a=False, licence_b=False),   # it would have vouched
        _row("absent_place", 0.4, licence_b=False, words_differ=[["visitors", "rooms", 0.2]]),
        _row("value", 0.9, right=True),
    ]
    assert decided(rows[0], 0.75, veto=False, licence=None) is None
    assert decided(rows[0], 0.75, veto=True, licence="licence_a")["right"] is True
    assert decided(rows[2], 0.75, veto=False, licence=None) is not None and decided(rows[2], 0.75, veto=True, licence=None) is None
    out = tally(rows)
    rules = out["by_rule"]
    assert rules["as it is"]["place"]["said_right"] == 0 and rules["as it is"]["swapped"]["vouched_for"] == 1
    assert rules["a clash stops it"]["swapped"]["vouched_for"] == 0
    a, b = rules["and every number and name given back carries it"], rules["and every word too"]
    assert a["place"]["said_right"] == 1 and a["reworded"]["said_right"] == 1 and a["absent_place"]["vouched_for"] == 1
    assert b["place"]["said_right"] == 1 and b["reworded"]["said_right"] == 1 and b["absent_place"]["vouched_for"] == 0
    words = out["two_words_that_differ"]
    assert words["reworded"]["said_to_mean_the_same"] == 1.0 and words["absent_place"]["said_to_mean_the_same"] == 0.0
    assert words["a_rewording_ranked_above_another_thing"] == 1.0
    assert out["where_a_true_one_it_would_not_vouch_for_stopped"]["place"] == {"at its sentence: chance": 1}
    assert out["pairs_of_words_to_settle_for_a_reworded_question"] == 1.0
