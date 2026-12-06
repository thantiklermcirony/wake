"""The pieces of a question taken away at the sentence the mind read (wake/pieces.py, wake/pointer.py)."""
from wake import Present, World
from wake.belief import Said
from wake.pieces import FILL, SAME, came_back, given_back, others
from wake.pointer import Pointer
from wake.testing import ScriptedBelief

PAGE = "Harrow's Ford is a river town. The ferry leaves at 8:05 and returns at 9:40. The mayor is Ada Marsh."
SENTENCE = "The ferry leaves at 8:05 and returns at 9:40."
TRUE = "Which boat leaves at 8:05?"
OTHER_WORDS = "Which boat departs at 8:05?"
SWAPPED = "Which boat returns at 8:05?"
TARE = {"keys": ["yes", "can"], "together": True, "weights": [0.3], "start": -1.0}
UNIT = {"keys": ["sure", "can", "says", "claim_says"], "together": True, "weights": [0.24], "start": -3.84}


class Gaps(ScriptedBelief):
    """Writes what it is told belongs in each gap, and says whether two words mean the same."""
    def __init__(self, fills=None, same=None, **kw):
        super().__init__(**kw)
        self.fills, self.sames = fills or {}, same or {}

    def expect(self, messages, max_tokens=24, others=True):
        content = messages[-1]["content"]
        if FILL in content:
            self.seen.append(messages)
            return Said(text=self.fills.get(content.split("Question: ")[1].splitlines()[0], ""))
        return super().expect(messages, max_tokens, others)

    def yes(self, messages):
        content = messages[-1]["content"]
        if SAME in content:
            first = content.split("First: ")[1].splitlines()[0]
            second = content.split("Second: ")[1].splitlines()[0]
            return self.sames.get((first, second), 0.05)
        return super().yes(messages)


def world():
    w = World()
    w.add_text("harrow.txt", PAGE)
    return w


def mind(b, pieces=None):
    point = {"tare": TARE, "read": "written"}
    if pieces:
        point["pieces"] = pieces
    return Pointer(b, world(), Present(), point=point, tare=UNIT)


def reads(q, **kw):
    return dict(knows={q: ("a barge", 0.2)}, reads={q: [("leaves at 8:05", "The ferry", 0.96)]}, **kw)


def test_the_strict_reading_does_not_call_a_number_kept_when_the_other_one_came_back_with_it():
    n = {"text": "8:05", "kind": "number"}
    whole = "The ferry leaves at 8:05 and returns at 9:40."
    assert came_back(n, whole, SWAPPED, SENTENCE, "The ferry") == "kept"            # the rule as SWAP-1 used it
    assert came_back(n, whole, SWAPPED, SENTENCE, "The ferry", only=True) == "both"
    assert came_back(n, "The ferry leaves at 8:05.", TRUE, SENTENCE, "The ferry", only=True) == "kept"
    assert came_back(n, "The ferry returns at 9:40.", SWAPPED, SENTENCE, "The ferry", only=True) == "changed"


def test_the_words_the_page_put_in_a_gap_are_what_neither_the_question_nor_the_answer_has():
    assert others("The ferry leaves at 8:05.", "Which boat ____ at 8:05?", "The ferry") == "leaves"
    assert others("8:05", "Which boat departs at ____?", "The ferry") == ""


def test_every_piece_given_back_is_a_licence_and_a_word_may_come_back_as_one_that_means_the_same():
    fills = {"Which boat ____ at 8:05?": "leaves", "Which boat departs at ____?": "The ferry leaves at 8:05."}
    back = given_back(Gaps(fills, same={("departs", "leaves"): 0.9}), Pointer._under, OTHER_WORDS, SENTENCE, "The ferry")
    assert back["licence_a"] and back["licence_b"] and not back["clash"]
    assert back["words_differ"] == [["departs", "leaves", 0.9]]
    unsure = given_back(Gaps(fills, same={("departs", "leaves"): 0.2}), Pointer._under, OTHER_WORDS, SENTENCE, "The ferry")
    assert unsure["licence_a"] and not unsure["licence_b"]


def test_to_measure_is_to_write_it_down_and_decide_as_before():
    kw = reads(TRUE, cans={TRUE: 0.5})                              # under the line by its four numbers
    fills = {"Which boat ____ at 8:05?": "leaves", "Which boat leaves at ____?": "8:05"}
    plain = mind(Gaps(fills, **kw)).ask(TRUE, now=1000.0)
    measured = mind(Gaps(fills, **kw), "measure").ask(TRUE, now=1000.0)
    assert not plain.resolved and not measured.resolved and plain.looked[0]["chance"] == measured.looked[0]["chance"]
    assert "gave_back" not in plain.looked[0] and measured.looked[0]["gave_back"]["licence_b"]


def test_with_a_licence_a_reading_under_the_line_is_carried_to_the_line_and_no_further():
    kw = reads(OTHER_WORDS, cans={OTHER_WORDS: 0.5})
    fills = {"Which boat ____ at 8:05?": "leaves", "Which boat departs at ____?": "8:05"}
    r = mind(Gaps(fills, same={("departs", "leaves"): 0.9}, **kw), "licence").ask(OTHER_WORDS, now=1000.0)
    at = r.looked[0]["pointed"]
    assert r.resolved and r.grounds == "read" and r.said == "The ferry" and r.sentence == SENTENCE
    assert at["licensed"] and at["chance_read"] < 0.75 and r.sure == 0.75
    quiet = mind(Gaps(fills, same={("departs", "leaves"): 0.1}, **kw), "licence").ask(OTHER_WORDS, now=1000.0)
    assert not quiet.resolved and quiet.looked[0]["stopped"] == "chance"


def test_a_number_that_comes_back_as_the_sentences_other_one_stops_a_reading_it_was_sure_of():
    kw = reads(SWAPPED)
    fills = {"Which boat ____ at 8:05?": "leaves", "Which boat returns at ____?": "The ferry returns at 9:40."}
    sure = mind(Gaps(fills, **kw)).ask(SWAPPED, now=1000.0)
    assert sure.resolved and sure.said == "The ferry"              # by its four numbers it would have said so
    r = mind(Gaps(fills, **kw), "licence").ask(SWAPPED, now=1000.0)
    assert not r.resolved and r.looked[0]["stopped"] == "clash" and r.looked[0]["gave_back"]["clash"]
    assert r.looked[0]["pointed"]["chance"] == 0.0 and r.looked[0]["pointed"]["chance_read"] >= 0.75
