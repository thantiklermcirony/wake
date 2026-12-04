import math
import os

from wake import Wake, World, Present, Conversation, MET, KEPT, EXPECTED, ABSTAIN, GLUE
from wake.loop import (KEPT_NEW, MET_AGAIN, CORROBORATED, SOURCE_RETRACTED, SUPPORT_CHANGED,
                       VALUE_CHANGED, RETRACTED)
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


def kept_ferry():
    """A fresh script each time: the model that guesses 7:40 and can read a kept sentence."""
    return dict(
        expect={Q: "It leaves at 7:40."},
        answer={Q: '"The ferry to Harrow\'s Ford leaves at 8:05 each morning." [1]'},
        p_alone={Q: 0.5}, p_world={Q: 0.5 / 512},      # first meeting: 9 bits of surprise
        p_decline={Q: 1 / 512},                        # the kept sentence answers this question
        expect_held={Q: "It leaves at 8:05."}, p_held={Q: 0.6},
        p_held_world={Q: 0.7})                         # the world agrees with what is now expected


def test_what_was_kept_changes_the_next_expectation():
    belief = ScriptedBelief(**kept_ferry())
    present = Present(keep_bits=3.0)
    first = Wake(belief, world(), present).ask(Q, now=0.0)
    assert first.expected == "It leaves at 7:40." and first.held == []
    assert first.kept is not None and len(present.items) == 1
    belief.answer[Q] = '"The ferry to Harrow\'s Ford leaves at 8:05 each morning." [K1]'
    r = Wake(belief, World(), present).ask(Q, now=1.0)   # the folder is gone; the present remains
    assert r.bare == "It leaves at 7:40."                # belief alone has not changed
    assert r.expected == "It leaves at 8:05."            # belief and present together have
    assert len(r.held) == 1 and abs(r.held[0]["relevance_bits"] - 9.0) < 1e-9
    assert labels(r) == [KEPT] and r.surprise_bits is None
    assert r.sources["K1"]["name"] == "timetable.txt"


def test_the_same_world_does_not_surprise_twice():
    belief = ScriptedBelief(**kept_ferry())
    present = Present(keep_bits=3.0)
    wake = Wake(belief, world(), present)
    first = wake.ask(Q, now=0.0)
    assert abs(first.surprise_bits - 9.0) < 1e-9 and first.kept is not None
    again = wake.ask(Q, now=1.0)
    assert again.expected == "It leaves at 8:05."
    assert again.surprise_bits < 0                       # measured against the new expectation
    assert again.kept is None and again.refreshed is present.items[0]
    assert len(present.items) == 1 and present.items[0].hits == 2
    assert labels(again) == [MET]                        # the world showed it again


def test_a_kept_item_that_does_not_speak_to_the_question_stays_out():
    q2 = "When does the ferry cafe open?"
    belief = ScriptedBelief(**kept_ferry())
    belief.expect[q2] = "At nine."
    present = Present(keep_bits=3.0)
    Wake(belief, world(), present).ask(Q, now=0.0)
    before = len(belief.seen)
    r = Wake(belief, World(), present).ask(q2, now=1.0)
    assert len(r.recalled) == 1 and abs(r.recalled[0]["relevance_bits"]) < 1e-9
    assert r.held == [] and r.expected == r.bare == "At nine."
    assert labels(r) == [EXPECTED]                       # nothing held, so nothing verified
    assert len(belief.seen) - before == 2                # one bare answer, one measurement


def test_the_prediction_is_made_before_the_world_is_consulted(tmp_path):
    d = tmp_path / "docs"
    d.mkdir()
    f = d / "timetable.txt"
    f.write_text(FERRY, encoding="utf-8")
    w = World()
    w.add_folder(str(d))
    belief = ScriptedBelief(**kept_ferry())
    present = Present(keep_bits=3.0)
    Wake(belief, w, present).ask(Q, now=0.0)
    st = os.stat(f)
    f.write_text(FERRY.replace("8:05", "8:20"), encoding="utf-8")       # the world changes
    os.utime(f, ns=(st.st_atime_ns, st.st_mtime_ns + 2_000_000_000))
    belief.answer[Q] = '"The ferry to Harrow\'s Ford leaves at 8:20 each morning." [1]'
    seen = {}

    def on_predict(res):
        seen["touched"] = w.touched
        seen["prediction"] = res.expected
        seen["still_indexed"] = [p.text for p in w.passages]

    before = w.touched
    r = Wake(belief, w, present).ask(Q, now=1.0, on_predict=on_predict)
    assert seen["touched"] == before and r.world_touches_before_prediction == 0
    assert seen["prediction"] == "It leaves at 8:05."     # a real prediction: it had not looked
    assert "8:05" in seen["still_indexed"][0]             # the files had not been read again yet
    assert r.files_changed == 1 and w.touched > before
    assert r.surprise_bits > 3.0                          # and so the change was a surprise


def test_a_changed_value_replaces_what_was_kept():
    belief = ScriptedBelief(**kept_ferry())
    present = Present(keep_bits=3.0)
    w = world()
    Wake(belief, w, present).ask(Q, now=0.0)
    old = present.items[0]
    w.add_text("timetable.txt", "The ferry to Harrow\'s Ford leaves at 8:20 each morning.")
    belief.answer[Q] = '"The ferry to Harrow\'s Ford leaves at 8:20 each morning." [1]'
    r = Wake(belief, w, present).ask(Q, now=1.0)
    assert r.expected == "It leaves at 8:05."            # predicted from what it held
    assert [e["type"] for e in r.events] == [VALUE_CHANGED, KEPT_NEW]
    assert r.let_go == [old] and r.kept is not None
    assert len(present.items) == 1 and "8:20" in present.items[0].text()
    assert labels(r) == [MET]                            # the old sentence is not shown


def test_a_reworded_sentence_with_the_same_value_is_told_apart_from_a_change():
    belief = ScriptedBelief(**kept_ferry())
    present = Present(keep_bits=3.0)
    w = world()
    Wake(belief, w, present).ask(Q, now=0.0)
    item = present.items[0]
    reworded = "Each morning the ferry to Harrow's Ford departs at 8:05."
    w.add_text("timetable.txt", reworded)
    belief.answer[Q] = f'"{reworded}" [1]'
    belief.p_world[Q] = 0.7                              # the world agrees with the prediction
    r = Wake(belief, w, present).ask(Q, now=1.0)
    assert r.expected == "It leaves at 8:05." and r.surprise_bits < 3.0
    assert [e["type"] for e in r.events] == [SUPPORT_CHANGED]
    assert present.items == [item] and item.text() == reworded       # same item, new support
    assert item.extra["earlier_support"][0]["quote"].endswith("8:05 each morning.")
    assert r.let_go == [] and r.kept is None


def test_one_source_retracting_leaves_independent_evidence_standing():
    w = World()
    w.add_text("timetable.txt", FERRY)
    w.add_text("notice.txt", "The ferry to Harrow's Ford leaves at 8:05 each morning.")
    belief = ScriptedBelief(**kept_ferry())
    present = Present(keep_bits=3.0)
    first = Wake(belief, w, present).ask(Q, now=0.0)
    item = present.items[0]
    assert sorted(item.sources()) == ["notice.txt", "timetable.txt"]  # two sources say it
    assert first.warrant["independent_sources"] == 2
    w.add_text("timetable.txt", "It does not run on Sundays.")        # one of them retracts
    r = Wake(belief, w, present).ask(Q, now=1.0)
    assert r.expected == "It leaves at 8:05."
    assert [e["type"] for e in r.events] == [SOURCE_RETRACTED, MET_AGAIN]
    assert r.events[0]["retracted"] == ["timetable.txt"]
    assert present.items == [item] and item.sources() == ["notice.txt"]
    assert labels(r) == [MET] and r.met()[0][1] == "notice.txt"
    assert r.warrant["independent_sources"] == 1


def test_a_sentence_withdrawn_with_nothing_in_its_place_is_let_go():
    belief = ScriptedBelief(**kept_ferry())
    present = Present(keep_bits=3.0)
    w = world()
    Wake(belief, w, present).ask(Q, now=0.0)
    old = present.items[0]
    w.add_text("timetable.txt", "It does not run on Sundays.")
    belief.answer[Q] = "Not in the record."
    r = Wake(belief, w, present).ask(Q, now=1.0)
    assert r.expected == "It leaves at 8:05."            # it did not know yet
    assert [e["type"] for e in r.events] == [RETRACTED]
    assert r.let_go == [old] and present.items == []
    assert labels(r) == [ABSTAIN]                        # and the old sentence is not shown
    again = Wake(belief, w, present).ask(Q, now=2.0)
    assert again.expected == "It leaves at 7:40." and again.held == []   # back to belief alone


def test_agreement_in_other_words_is_one_more_support():
    other = "Departure for Harrow's Ford is at 8:05 every morning."
    w = world()
    w.add_text("notice.txt", other)
    belief = ScriptedBelief(**kept_ferry())
    belief.p_decline[Q] = {"8:05": 1 / 512}              # both sentences speak to the question
    present = Present(keep_bits=3.0)
    Wake(belief, w, present).ask(Q, now=0.0)
    item = present.items[0]
    assert item.sources() == ["timetable.txt"]
    belief.answer[Q] = f'"{other}" [2]'
    r = Wake(belief, w, present).ask(Q, now=1.0)
    assert [e["type"] for e in r.events] == [CORROBORATED] and r.events[0]["in_other_words"]
    assert item.sources() == ["timetable.txt", "notice.txt"] and len(present.items) == 1
    w.add_text("timetable.txt", "It does not run on Sundays.")        # the first source retracts
    belief.answer[Q] = f'"{other}" [1]'
    r = Wake(belief, w, present).ask(Q, now=2.0)
    assert [e["type"] for e in r.events][0] == SOURCE_RETRACTED
    assert present.items == [item] and item.text() == other           # the other still backs it


def test_a_sentence_beside_the_point_has_no_warrant_and_is_not_kept():
    belief = ScriptedBelief(**kept_ferry())
    belief.p_decline[Q] = {"8:05": 1 / 512}              # the mill sentence does not answer Q
    belief.answer[Q] = '"The mill closed in 1987 and is now a library." [2]'
    present = Present(keep_bits=3.0)
    r = Wake(belief, world(), present).ask(Q, now=0.0)
    assert labels(r) == [MET]                            # it is in the record, word for word
    assert r.surprise_bits > 3.0                         # and the world did move the expectation
    assert r.warrant["warranted"] is False               # but that sentence does not back an answer
    assert r.warrant["supports"][0]["on_point"] is False
    assert r.kept is None and present.items == []


def test_a_kept_item_stands_while_its_file_is_away():
    belief = ScriptedBelief(**kept_ferry())
    present = Present(keep_bits=3.0)
    Wake(belief, world(), present).ask(Q, now=0.0)
    elsewhere = World()
    elsewhere.add_text("mill.txt", "The mill closed in 1987 and is now a library.")
    r = Wake(belief, elsewhere, present).ask(Q, now=1.0)
    assert r.let_go == [] and len(present.items) == 1    # absent is not withdrawn
    assert r.expected == "It leaves at 8:05."


def test_no_self_feeding_between_turns():
    q2 = "Does it run on Sundays?"
    belief = ScriptedBelief(
        expect={Q: "It leaves at 7:40.", q2: "Probably."},
        answer={Q: 'The boat is famously unreliable. '
                   '"The ferry to Harrow\'s Ford leaves at 8:05 each morning." [1]',
                q2: '"It does not run on Sundays." [1]'})
    belief.p_decline[q2] = 1 / 64                        # the carried quote bears on q2
    talk = Conversation(Wake(belief, world(), Present(keep_bits=99.0)))
    first = talk.ask(Q, now=0.0)
    assert labels(first) == [EXPECTED, MET]
    before = len(belief.seen)
    second = talk.ask(q2, now=1.0)
    later = "\n".join(belief.seen[before:])
    assert [n["kind"] for n in second.held] == ["carried"]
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
