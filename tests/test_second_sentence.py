"""One more sentence of the same page, chosen from the question and the page alone (wake/pointer.py)."""
from wake import Present, World
from wake.pointer import Pointer
from wake.testing import ScriptedBelief

PAGE = "Harrow's Ford is a river town. The ferry leaves at 8:05 each morning. The mayor is Ada Marsh."
FACT = "The ferry leaves at 8:05 each morning."
Q = "Which boat goes at 8:05?"
TARE = {"keys": ["yes", "can"], "together": True, "weights": [0.3], "start": -1.0}
UNIT = {"keys": ["sure", "can", "says", "claim_says"], "together": True, "weights": [0.24], "start": -3.84}


class Drawn(ScriptedBelief):
    """With the whole page in view it is drawn to the town's name. It is only sure of anything
    asked about the sentence that answers the question."""
    def yes(self, messages):
        if FACT not in messages[-1]["content"]:
            self.seen.append(messages)
            self.calls += 1
            return 0.05
        return super().yes(messages)


def belief():
    return Drawn(knows={Q: ("a barge", 0.2)},
                 reads={Q: [("river town", "Harrow's Ford", 0.9), ("leaves at 8:05", "The ferry", 0.96)]})


def world():
    w = World()
    w.add_text("harrow.txt", PAGE)
    w.add_text("market.txt", "The market opens at 7:00 on Saturdays.")
    return w


def mind(b, **point):
    return Pointer(b, world(), Present(), point=dict({"tare": TARE, "read": "written"}, **point), tare=UNIT)


def test_drawn_to_the_wrong_part_of_the_page_it_never_weighs_the_sentence_that_answers():
    r = mind(belief()).ask(Q, now=1000.0)
    assert not r.resolved
    assert r.looked[0]["said"] == "Harrow's Ford" and r.looked[0]["sentence"] == "Harrow's Ford is a river town."
    assert all(x["sentence"] != FACT for x in r.looked)


def test_one_more_sentence_of_the_page_is_chosen_from_the_question_and_read_by_itself():
    b = belief()
    r = mind(b, second=True).ask(Q, now=1000.0)
    assert r.resolved and r.grounds == "read" and r.said == "The ferry" and r.sentence == FACT
    first, second = r.looked
    assert first["stopped"] == "chance" and second["second"] and second["stopped"] is None
    assert second["source"] == "harrow.txt" and second["sentence"] == FACT
    # what the second reading was shown: that sentence, and nothing of the first answer
    shown = [m[-1]["content"] for m in b.seen if FACT in m[-1]["content"] and "river town" not in m[-1]["content"]]
    assert shown and not any("Harrow's Ford" in c for c in shown)


def test_it_takes_the_place_of_the_next_page_so_no_more_is_read_than_before():
    r = mind(belief(), second=True).ask(Q, now=1000.0, looks=2)
    assert [x["source"] for x in r.looked] == ["harrow.txt", "harrow.txt"]
    plain = mind(belief()).ask(Q, now=1000.0, looks=2)
    assert len(plain.looked) == 2 and plain.looked[1]["source"] == "market.txt"
    one = mind(belief(), second=True).ask(Q, now=1000.0, looks=1)
    assert len(one.looked) == 1 and not one.resolved


def test_there_is_no_second_sentence_when_no_other_sentence_has_a_word_of_the_question():
    m = mind(belief(), second=True)
    page = next(iter(m.world.pages(Q, most=1)))
    assert m._other_place(Q, page, "Harrow's Ford is a river town.") == FACT
    assert m._other_place("Who is the baker?", page, None) is None
    assert m._other_place(Q, page, FACT) is None                # the one sentence with its words is taken


def test_where_the_question_points_at_the_sentence_just_weighed_the_next_page_is_read_as_before():
    q = "Who is the mayor?"
    b = Drawn(knows={q: ("nobody", 0.2)}, reads={q: [("mayor is Ada Marsh", "Ada Marsh", 0.9)]})
    r = mind(b, second=True).ask(q, now=1000.0)
    assert not r.resolved
    assert [x["source"] for x in r.looked] == ["harrow.txt", "market.txt"]
    assert r.looked[0]["sentence"] == "The mayor is Ada Marsh." and not any(x.get("second") for x in r.looked)


def test_among_sentences_the_words_cannot_tell_apart_the_one_already_weighed_is_left_out():
    w = World()
    w.add_text("ferry.txt", "The ferry is old. The ferry leaves at 8:05 each morning. The ferry is painted green.")
    q = "What about the ferry?"
    b = ScriptedBelief(reads={q: [("leaves at 8:05", "It leaves at 8:05", 0.9)]})
    m = Pointer(b, w, Present(), point={"tare": TARE, "read": "written", "second": True}, tare=UNIT)
    page = next(iter(w.pages(q, most=1)))
    # three sentences have the one word of the question. One has been weighed: the belief points among the other two
    assert m._other_place(q, page, "The ferry is old.") == FACT
    assert m._other_place(q, page, "The ferry is painted green.") == FACT
    # with words alone and nothing to choose by, the first of them in the page's own order
    m.point["pick"] = "words"
    assert m._other_place(q, page, FACT) == "The ferry is old."
