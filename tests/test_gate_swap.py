"""Same words, another join (gates/swap.py): the town, its questions, and the count."""
from gates import tarn
from gates.pieces import came_back, pieces
from gates.swap import FORMS, run_shard, tally, town
from wake.belief import Belief, Said


def test_every_swapped_question_has_every_word_in_the_sentence_and_no_place_it_is_true_of():
    t = town("a-seed")
    assert len(t["cases"]) == 8 and {c["form"] for c in t["cases"]} == {f["key"] for f in FORMS}
    values = []
    for c in t["cases"]:
        assert c["sentence"] in t["files"][c["source"]]
        kinds = [q["kind"] for q in c["questions"]]
        assert kinds.count("value") == 2 and kinds.count("place") == 2 and kinds.count("swapped") == 2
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
    assert len(rows) == 14 and not any(r["resolved"] for r in rows)
    out = tally(rows)
    assert out["the_mind"]["swapped"] == {"n": 4, "vouched_for": 0, "of_those_gave_the_place": 0, "could_not_tell": 4}
    assert out["the_mind"]["value"]["could_not_tell"] == 4 and out["a_piece_taken_away"]["place"]["a_clash"] == 0.0
