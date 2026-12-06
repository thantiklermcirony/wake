"""The second look that stands somewhere else (gates/sieve.py): its looks and its tally."""
import json
import random

from gates.sieve import lacking, look_again, most_right, tally
from wake.belief import Belief, Said

LOOK = {"q": "Which regional tram stops at the harbour?", "sentence": "The national 12 tram stops at the harbour.",
        "source": "trams#1", "said": "The 12", "claim": "The 12 is the regional tram that stops at the harbour."}


class ReadsBack(Belief):
    """Writes the question the sentence answers, picks the word that fits worst, and says
    no when 'regional' is put to a sentence that does not have it."""
    def __init__(self):
        self.seen = []

    def expect(self, messages, max_tokens=24, others=True):
        self.seen.append(messages)
        asked_back = "Give the question only" in messages[-1]["content"]
        return Said(text="Which national tram stops at the harbour?" if asked_back else "regional.")

    def yes(self, messages):
        self.seen.append(messages)
        content = messages[-1]["content"]
        if "Words:" not in content:
            return 0.9
        return 0.1 if "regional" in content.split("Words:")[-1] else 0.9


def test_lacking_gives_the_words_as_written_that_the_other_does_not_have():
    assert lacking("Which Regional tram stops at the harbour?", "The national 12 tram stops at the harbour.") == ["Regional"]
    assert lacking("Which tram stops there?", "The 12 tram stops at the harbour.") == []


def test_only_the_control_puts_the_question_asked_beside_the_sentence():
    belief = ReadsBack()
    again = look_again(belief, LOOK)
    beside = [m[-1]["content"] for m in belief.seen if LOOK["q"] in m[-1]["content"] and LOOK["sentence"] in m[-1]["content"]]
    assert len(beside) == 1 and "does not say" in beside[0] and again["misses"] == 0.9
    assert again["back"] == "Which national tram stops at the harbour?"
    assert again["site_words"] == ["regional"] and again["site"] == 0.1     # only what differs, at the page
    assert again["left_site"] == 0.1 and again["worst_words"] == "regional" and again["worst_site"] == 0.1
    assert again["back_left"] == 0.25


def test_nothing_is_put_when_nothing_differs():
    belief = ReadsBack()
    again = look_again(belief, dict(LOOK, q="Which national tram stops at the harbour?"))
    assert again["site_words"] == [] and again["site"] is None and again["left_site"] is None


def test_most_right_stops_at_one_wrong_too_many():
    scored = [(0.9, True), (0.8, False), (0.7, True), (0.6, True), (0.5, False), (0.4, True)]
    assert most_right(scored, 0) == 1 and most_right(scored, 1) == 3 and most_right(scored, 2) == 4
    assert most_right([(0.5, True), (0.5, False)], 0) == 0                  # at a tie the wrong one comes first


def test_a_second_look_that_knows_adds_bits_and_one_that_does_not_adds_none(tmp_path):
    rnd = random.Random(3)
    looks = []
    for run in ("A", "B"):
        for i in range(240):
            ok = rnd.random() < 0.55
            four = [min(0.99, max(0.01, (0.6 if ok else 0.4) + rnd.uniform(-0.35, 0.35))) for _ in range(4)]
            knows = min(0.99, max(0.01, (0.85 if ok else 0.15) + rnd.uniform(-0.1, 0.1)))
            looks.append({"run": run, "id": f"{run}{i}", "i": 0, "four": four, "chance": sum(four) / 4,
                          "vouched": sum(four) / 4 > 0.55, "ok": ok, "trick": (not ok) and i % 2 == 0,
                          "back": "Which tram?", "back_left": rnd.random(), "same_q": rnd.uniform(0.05, 0.95),
                          "site_words": ["x"], "site": knows, "left_words": [], "left_site": None,
                          "worst_words": "x", "worst_site": rnd.uniform(0.05, 0.95),
                          "misses": rnd.uniform(0.05, 0.95), "seconds": 1.0})
    for n in range(2):
        (tmp_path / f"sieve_{n}.json").write_text(json.dumps({"looks": looks[n::2], "seconds": 10.0}))
    out, rows = tally(str(tmp_path), None)
    assert out["looks"] == 480 == len(rows) and set(out["by_run"]) == {"A", "B"}
    assert out["arms"]["site"]["adds_carried"] > 0.3
    assert abs(out["arms"]["same_q"]["adds_carried"]) < 0.02 and abs(out["arms"]["worst_site"]["adds_carried"]) < 0.02
    assert out["arms"]["left_site"]["nothing_to_judge"] == 480
    assert out["best_single"]["arm"] == "site"
    line = out["best_single"]["at_the_line"]
    assert line["right_at_as_many_wrong_with_the_second_look"] > line["right_at_as_many_wrong_by_its_own_chance"]
    veto = out["arms"]["site"]["veto"]
    assert veto["right_stopped"] <= 0.2 * veto["right"]
    assert veto["trick_stopped"] + veto["wrong_answerable_stopped"] >= 0.8 * (veto["trick"] + veto["wrong_answerable"])
