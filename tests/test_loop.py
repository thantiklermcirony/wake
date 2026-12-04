import math

from wake import Wake, World, Present, Conversation, MET, KEPT, EXPECTED, ABSTAIN, GLUE
from wake.testing import ScriptedBelief

FERRY = "The ferry to Harrow's Ford leaves at 8:05 each morning. It does not run on Sundays."
Q = "When does the ferry to Harrow's Ford leave?"


def world():
    w = World()
    w.add_text("timetable.txt", FERRY)
    w.add_text("mill.txt", "The mill closed in 1987 and is now a library.")
    return w


def labels(result):
    return [s.label for s in result.spans if s.label != GLUE]


def test_silent_world_leaves_the_expectation_unverified():
    belief = ScriptedBelief(expect={"Who wrote Hamlet?": "William Shakespeare."})
    r = Wake(belief, World(), Present()).ask("Who wrote Hamlet?")
    assert r.surprise_bits is None and r.kept is None
    assert labels(r) == [EXPECTED] and r.answer == "William Shakespeare."


def test_contradicted_expectation_is_measured_and_kept():
    belief = ScriptedBelief(
        expect={Q: "It leaves at 7:40."},
        answer={Q: '"The ferry to Harrow\'s Ford leaves at 8:05 each morning." [1]'},
        p_alone={Q: 0.5}, p_world={Q: 0.5 / 64})
    present = Present(keep_bits=3.0)
    r = Wake(belief, world(), present).ask(Q, now=0.0)
    assert abs(r.surprise_bits - 6.0) < 1e-9          # 64 times less likely = 6 bits
    assert labels(r) == [MET]
    assert r.kept is not None and len(present.items) == 1
    assert present.items[0].expected == "It leaves at 7:40."
    assert present.items[0].met[0]["source"] == "timetable.txt"


def test_confirmed_expectation_keeps_nothing():
    belief = ScriptedBelief(
        expect={Q: "It leaves at 8:05."},
        answer={Q: '"The ferry to Harrow\'s Ford leaves at 8:05 each morning." [1]'},
        p_alone={Q: 0.25}, p_world={Q: 0.9})
    present = Present(keep_bits=3.0)
    r = Wake(belief, world(), present).ask(Q, now=0.0)
    assert r.surprise_bits < 0 and r.confirmed is True
    assert labels(r) == [MET] and r.kept is None and present.items == []


def test_not_knowing_then_being_answered_is_kept():
    belief = ScriptedBelief(
        expect={},                                        # says "I don't know."
        answer={Q: '"It does not run on Sundays." [1]'},
        p_alone={Q: 0.8}, p_world={Q: 0.01})
    present = Present(keep_bits=3.0)
    r = Wake(belief, world(), present).ask(Q, now=0.0)
    assert r.expected == "I don't know." and r.kept is not None


def test_a_made_up_quote_is_never_met_and_never_kept():
    belief = ScriptedBelief(
        expect={Q: "It leaves at 7:40."},
        answer={Q: '"The ferry leaves at 9:30 on weekdays." [1]'},
        p_alone={Q: 0.5}, p_world={Q: 0.001})
    present = Present(keep_bits=3.0)
    r = Wake(belief, world(), present).ask(Q, now=0.0)
    assert labels(r) == [EXPECTED] and r.spans[0].claimed_quote
    assert r.kept is None and present.items == []


def test_unanswerable_question_abstains():
    q = "Who is the mayor of Harrow's Ford?"
    belief = ScriptedBelief(expect={q: "I don't know."})
    r = Wake(belief, world(), Present()).ask(q, now=0.0)
    assert labels(r) == [ABSTAIN] and r.kept is None


def test_the_expectation_shapes_the_search():
    w = World()
    w.add_text("a.txt", "Bright orange lichen covers the northern wall.")
    w.add_text("b.txt", "A quiet year with nothing to report.")
    q = "What is unusual there?"
    belief = ScriptedBelief(expect={q: "Perhaps orange lichen on a wall."},
                            answer={q: '"Bright orange lichen covers the northern wall." [1]'})
    r = Wake(belief, w, Present(), k=1).ask(q, now=0.0)
    assert labels(r) == [MET]                         # found only through the expectation


def test_what_was_kept_comes_back_labelled_kept():
    belief = ScriptedBelief(
        expect={Q: "It leaves at 7:40."},
        answer={Q: '"The ferry to Harrow\'s Ford leaves at 8:05 each morning." [1]'},
        p_alone={Q: 0.5}, p_world={Q: 0.001})
    present = Present(keep_bits=3.0)
    Wake(belief, world(), present).ask(Q, now=0.0)
    belief.answer[Q] = '"The ferry to Harrow\'s Ford leaves at 8:05 each morning." [K1]'
    r = Wake(belief, World(), present).ask(Q, now=1.0)   # the folder is gone; the present remains
    assert labels(r) == [KEPT]
    assert r.sources["K1"]["name"] == "timetable.txt"


def test_no_self_feeding_between_turns():
    q2 = "Does it run on Sundays?"
    belief = ScriptedBelief(
        expect={Q: "It leaves at 7:40.", q2: "Probably."},
        answer={Q: 'The boat is famously unreliable. '
                   '"The ferry to Harrow\'s Ford leaves at 8:05 each morning." [1]',
                q2: '"It does not run on Sundays." [1]'})
    talk = Conversation(Wake(belief, world(), Present(keep_bits=99.0)))
    first = talk.ask(Q, now=0.0)
    assert labels(first) == [EXPECTED, MET]
    before = len(belief.seen)
    talk.ask(q2, now=1.0)
    later = "\n".join(belief.seen[before:])
    assert "leaves at 8:05 each morning" in later       # the verified quote is carried
    assert "famously unreliable" not in later           # its own unverified words are not
    assert "It leaves at 7:40." not in later            # nor its earlier expectation


def test_surprise_is_reported_in_bits():
    belief = ScriptedBelief(expect={Q: "It leaves at 7:40."},
                            answer={Q: "Not in the record."},
                            p_alone={Q: 0.2}, p_world={Q: 0.05})
    r = Wake(belief, world(), Present()).ask(Q, now=0.0)
    assert abs(r.surprise_bits - math.log2(0.2 / 0.05)) < 1e-9


def test_sources_too_long_for_the_model_are_let_go_weakest_first():
    class Small(ScriptedBelief):
        def fits(self, messages, reserve=0):
            return len(messages[-1]["content"]) < 700

    w = World()
    w.add_text("timetable.txt", FERRY)
    w.add_text("padding.txt", "The ferry " + "is discussed at length here. " * 30)
    belief = Small(expect={Q: "It leaves at 7:40."},
                   answer={Q: '"The ferry to Harrow\'s Ford leaves at 8:05 each morning." [1]'})
    r = Wake(belief, w, Present()).ask(Q, now=0.0)
    assert [v["name"] for v in r.sources.values()] == ["timetable.txt"]
    assert labels(r) == [MET]
