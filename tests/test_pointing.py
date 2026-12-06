"""Reading as pointing: the answer is on the page already, or it is not here.
Tested with the scripted stand-in for the model."""
from wake import Wake, World, Present
from wake.mind import KEPT, ANSWERS, CAN, POINT, sentences, shared
from wake.testing import ScriptedBelief

Q = "When does the ferry leave?"
BACK = "When does the ferry return?"
PAGE = "Harrow's Ford is a river town. The ferry leaves at 8:05 each morning. The mayor is Ada Marsh."
SENTENCE = "The ferry leaves at 8:05 each morning."
# two yes-or-no numbers at 0.99 come to a chance of nine in ten; at 0.9, two in three
TARE = {"keys": ["yes", "can"], "together": True, "weights": [0.3], "start": -1.0}


def world(page=PAGE):
    w = World()
    w.add_text("harrow.txt", page)
    w.add_text("market.txt", "The market opens at 7:00 on Saturdays.")
    return w


def belief(**kw):
    kw.setdefault("knows", {Q: ("9:00", 0.2)})
    kw.setdefault("reads", {Q: [("leaves at 8:05", "8:05", 0.96)]})
    return ScriptedBelief(**kw)


def pointing(b, w=None, **kw):
    point = {"pick": "words", "witnesses": ("yes", "can"), "tare": TARE}
    point.update(kw)
    return Wake(b, w or world(), Present(), point=point)


def test_a_page_is_its_sentences_and_words_alone_pick_one():
    sents = sentences(PAGE)
    assert sents[1] == SENTENCE and len(sents) == 3
    assert shared(Q, sents) == [0, 2, 0]


def test_sure_of_the_place_it_says_what_the_sentence_says_and_keeps_it():
    b = belief()
    r = pointing(b).ask(Q, now=1000.0)
    assert r.resolved and r.grounds == "read" and r.said == "8:05"
    assert r.sentence == SENTENCE and r.source == "harrow.txt" and r.closest is None
    found = r.looked[0]["pointed"]
    assert found["at"] == 1 and found["n"] == 3 and found["chance"] > 0.75
    assert set(found["witnesses"]) == {"yes", "can"}
    assert any(e["type"] == KEPT for e in r.events)
    # the words of the answer were read off the one sentence, with nothing else of the page in view
    wrote = [m for m in b.seen if "Answer in as few words" in m[-1]["content"] or "best answer" in m[-1]["content"]]
    assert any(SENTENCE in m[-1]["content"] and "Ada Marsh" not in m[-1]["content"] for m in wrote)
    # and the one yes-or-no about the place was put to that sentence alone
    asked = [m[-1]["content"] for m in b.seen if ANSWERS in m[-1]["content"]]
    assert asked and all(SENTENCE in a and "Ada Marsh" not in a for a in asked)


def test_what_it_kept_answers_next_time_without_looking():
    wake = pointing(belief())
    wake.ask(Q, now=1000.0)
    r = Wake(wake.belief, None, wake.present, point=wake.point).ask(Q, now=2000.0)
    assert r.resolved and r.said == "8:05" and r.grounds == "present" and r.looked == []


def test_not_sure_of_the_place_it_does_not_say_so_and_hands_the_place_over():
    b = belief(cans={BACK: 0.9})                 # half-inclined to think the sentence answers it
    r = pointing(b).ask(BACK)
    assert not r.resolved and r.grounds == "none" and r.sentence is None
    assert r.closest == {"source": "harrow.txt", "sentence": SENTENCE,
                         "chance": r.looked[0]["pointed"]["chance"]}
    assert 0.5 < r.closest["chance"] < 0.75
    assert r.looked[0]["stopped"] == "point" and r.looked[0]["said"] == ""
    assert not any(e["type"] == KEPT for e in r.events)


def test_a_place_it_thinks_is_wrong_is_not_handed_over():
    r = pointing(belief()).ask(BACK)             # the stand-in says no to both questions about it
    assert not r.resolved and r.closest is None
    assert r.looked[0]["pointed"]["at"] == 1 and r.looked[0]["pointed"]["chance"] < 0.1


def test_nothing_here_has_a_word_of_the_question():
    w = World()
    w.add_text("harrow.txt", PAGE)
    b = belief()
    r = pointing(b, w).ask("Who painted the chapel ceiling?")
    assert not r.resolved and r.closest is None
    assert all(x["pointed"]["at"] is None and x["stopped"] == "point" for x in r.looked)
    assert not [m for m in b.seen if ANSWERS in m[-1]["content"]]       # and the model was not asked


def test_the_same_thing_said_of_two_places_cannot_be_mixed_up():
    page = "The ferry at Harrow leaves at 8:05. The ferry at Tolland leaves at 9:10."
    q = "When does the ferry at Tolland leave?"
    b = ScriptedBelief(reads={q: [("Tolland leaves at 9:10", "9:10", 0.96)]})
    r = pointing(b, world(page)).ask(q)
    assert r.resolved and r.said == "9:10" and r.sentence == "The ferry at Tolland leaves at 9:10."
    wrote = [m[-1]["content"] for m in b.seen if "best answer" in m[-1]["content"] and "Tolland leaves" in m[-1]["content"]]
    assert wrote and all("Harrow" not in c for c in wrote)


def test_the_belief_can_do_the_picking_and_its_share_can_be_a_witness():
    tare = {"keys": ["yes", "share"], "together": True, "weights": [0.3], "start": -1.0}
    b = belief()
    r = pointing(b, pick="point", witnesses=("yes", "share"), tare=tare).ask(Q)
    found = r.looked[0]["pointed"]
    assert r.resolved and r.said == "8:05" and found["at"] == 1
    assert found["witnesses"]["share"] > 0.9 and found["none"] < 0.1
    assert [m for m in b.seen if POINT in m[-1]["content"]]


def test_with_no_tare_it_cannot_vouch_for_a_place():
    r = pointing(belief(), tare=None).ask(Q)
    assert not r.resolved and r.closest is None and r.looked[0]["pointed"]["bits"] is None


def test_the_standard_asked_is_the_chance_it_needs():
    easy = pointing(belief(cans={BACK: 0.9})).ask(BACK, standard=0.6)
    assert easy.resolved and easy.sentence == SENTENCE          # two in three is enough when 0.6 is asked
    hard = pointing(belief()).ask(Q, standard=0.95)
    assert not hard.resolved and hard.closest["sentence"] == SENTENCE    # nine in ten is not 0.95: handed over


def test_without_the_setting_nothing_changes():
    r = Wake(belief(), world(), Present()).ask(Q)
    assert r.resolved and r.said == "8:05" and "pointed" not in r.looked[0] and r.closest is None


# ------------------------------------------------------------ the mind that points
from wake import Pointer                                             # noqa: E402
from wake.mind import STILL_SO, CHANGED, LET_GO                      # noqa: E402

OTHER = "What time is the ferry's departure?"
WHERE = "Who is the mayor?"


def mind(b, w=None, present=None, **kw):
    point = {"tare": TARE}
    point.update(kw)
    return Pointer(b, w if w is not None else world(), present if present is not None else Present(), point=point)


def away(m):
    """The same mind with its files away."""
    return Pointer(m.belief, None, m.present, point=m.point)


def test_the_mind_that_points_needs_a_tare():
    import pytest
    with pytest.raises(ValueError):
        Pointer(belief(), world(), Present(), point={"pick": "words"})


def test_it_keeps_the_worlds_own_sentence_with_the_question_and_what_it_said():
    m = mind(belief())
    first = m.ask(Q, now=1000.0)
    assert first.resolved and first.grounds == "read" and first.said == "8:05" and first.sentence == SENTENCE
    line = m.present.lines[0]
    assert (line.q, line.a, line.sentence) == ("", "", SENTENCE) and line.chance > 0.75 and line.seen == 1
    assert list(line.asked) == ["when does the ferry leave"] and line.said == {"when does the ferry leave": "8:05"}
    # and all of it is in its room: the sentence, the question, the words it said
    kept = f"- {SENTENCE}\n  ? when does the ferry leave > 8:05"
    assert m.present.text() == kept and m.present.size() == len(kept)
    assert [e["type"] for e in first.events] == [KEPT] and first.events[0]["sentence"] == SENTENCE


def test_everything_it_keeps_counts_in_its_room():
    p = Present(room=120)
    p.hold(SENTENCE, "harrow.txt", 1, bits=5.0, now=1000.0, chance=0.9, question=Q, said="8:05")
    alone = p.size()
    assert alone == len(SENTENCE) + 2 + len("\n  ? when does the ferry leave > 8:05") and p.fit(1000.0) == []
    p.hold("The mayor is Ada Marsh.", "harrow.txt", 1, bits=4.0, now=1100.0, chance=0.9,
           question="Who is the mayor?", said="Ada Marsh")
    assert p.size() > 120                                       # the two sentences alone would have fitted
    assert len(SENTENCE) + 2 + len("The mayor is Ada Marsh.") + 2 + 1 <= 120
    gone = p.fit(1100.0)
    assert len(gone) == 1 and len(p.lines) == 1 and p.size() <= 120


def test_with_the_files_away_it_reads_the_statement_it_holds_as_it_would_a_page():
    b = belief()
    m = mind(b)
    m.ask(Q, now=1000.0)
    asked = len(b.seen)
    again = away(m).ask(Q, now=2000.0)
    assert again.resolved and again.grounds == "present" and again.said == "8:05" and again.looked == []
    assert again.first == "8:05" and again.sentence == SENTENCE and again.leaned == SENTENCE
    # it has been asked this very question and answered it from this sentence: that is settled, it
    # says what it said then, and the model is not asked anything
    assert again.note_checks[0]["passes"] and again.note_checks[0]["asked_before"]
    assert b.seen[asked:] == []
    assert m.present.lines[0].used == 1 and list(m.present.lines[0].asked) == ["when does the ferry leave"]
    # in other words it is weighed afresh at the statement: asked whether it answers, then read
    b2 = belief(means={OTHER: Q})
    m2 = mind(b2)
    m2.ask(Q, now=1000.0)
    asked = len(b2.seen)
    other = away(m2).ask(OTHER, now=2000.0)
    assert other.resolved and other.grounds == "present" and not other.note_checks[0].get("asked_before")
    shown = [x[-1]["content"] for x in b2.seen[asked:]]
    assert len(shown) >= 2 and all(SENTENCE in c and "Ada Marsh" not in c for c in shown)
    # What it answered from memory is not kept as settled: only what it settled with the page in
    # view is. Asked again it is weighed again, by the same act, and comes out the same.
    assert set(m2.present.lines[0].asked) == {"when does the ferry leave"}
    once_more = away(m2).ask(OTHER, now=3000.0)
    assert once_more.resolved and once_more.said == other.said and not once_more.note_checks[0].get("asked_before")


def test_another_wording_is_settled_at_the_statement_it_holds():
    b = belief(means={OTHER: Q})
    m = mind(b)
    m.ask(Q, now=1000.0)
    r = away(m).ask(OTHER, now=2000.0)
    assert r.resolved and r.grounds == "present" and r.said == "8:05" and r.leaned == SENTENCE
    asked = [x[-1]["content"] for x in b.seen if ANSWERS in x[-1]["content"] and OTHER in x[-1]["content"]]
    assert asked and all(SENTENCE in a for a in asked)


def test_a_statement_it_holds_that_does_not_answer_the_question_is_set_aside():
    b = belief(knows={Q: ("9:00", 0.2), "Who captains the ferry?": ("Tom Reed", 0.2)})
    m = mind(b)
    m.ask(Q, now=1000.0)
    r = away(m).ask("Who captains the ferry?", now=2000.0)
    assert not r.resolved and r.leaned is None and r.set_aside == 1
    assert r.note_checks and not r.note_checks[0]["passes"]
    assert r.first == "Tom Reed"                               # what it expects from belief alone, unsure


def test_a_question_that_shares_no_word_with_what_it_holds_brings_nothing_to_mind():
    paris = "What is the capital of France?"
    b = belief(knows={Q: ("9:00", 0.2), paris: ("Paris", 0.99)})
    m = mind(b)
    m.ask(Q, now=1000.0)
    r = m.ask(paris, now=2000.0)
    assert r.resolved and r.grounds == "belief" and r.said == "Paris" and r.looked == []
    assert r.note_checks == [] and r.set_aside == 0
    shown = [x[-1]["content"] for x in b.seen if paris in x[-1]["content"]]
    # nothing it holds was put to the model. The pages were glanced at (can any answer this?) and none can
    assert shown and all(CAN in c for c in shown if SENTENCE in c)
    assert r.glance and all(g["can"] < 0.5 for g in r.glance)


def test_where_words_cannot_tell_sentences_apart_the_belief_chooses_among_them():
    tied = "The ferry leaves from the east pier. The ferry leaves at 8:05 each morning. The mayor is Ada Marsh."
    assert shared(Q, sentences(tied)) == [2, 2, 0]
    first = Pointer(belief(), world(tied), Present(), point={"pick": "words", "tare": TARE}).ask(Q)
    assert not first.resolved and first.looked[0]["pointed"]["at"] == 0      # words alone take the first
    b = belief()
    r = mind(b, world(tied)).ask(Q)
    found = r.looked[0]["pointed"]
    assert r.resolved and r.said == "8:05" and found["at"] == 1 and found["tied"] == 2
    chose = [x[-1]["content"] for x in b.seen if POINT in x[-1]["content"]]
    assert len(chose) == 1 and "Ada Marsh" not in chose[0]                   # only the two were in view


def test_what_it_holds_about_one_thing_is_told_apart_the_same_way():
    leaves, mayor = "The ferry leaves at 8:05 each morning.", "The ferry was built by the mayor Ada Marsh."
    who = "Who built the ferry?"
    b = belief(reads={Q: [("leaves at 8:05", "8:05", 0.96)], who: [("built by the mayor", "Ada Marsh", 0.96)]},
               knows={Q: ("9:00", 0.2), who: ("nobody", 0.2)})
    m = mind(b, world(f"{leaves} {mayor}"))
    assert m.ask(Q, now=1000.0).said == "8:05" and m.ask(who, now=1100.0).said == "Ada Marsh"
    assert [x.sentence for x in m.present.lines] == [leaves, mayor]
    about = "What about the ferry?"                                         # one shared word with each
    r = away(m).ask(about, now=2000.0)
    assert r.note_checks[0]["in_view"] == 2 and r.note_checks[0]["tied"] == 2 and not r.resolved
    r = away(m).ask(who, now=3000.0)
    assert r.resolved and r.grounds == "present" and r.said == "Ada Marsh" and r.leaned == mayor


def test_when_the_file_changes_and_the_sentence_is_still_there_it_is_still_so_by_the_words():
    b = belief()
    w = world()
    m = mind(b, w)
    m.ask(Q, now=1000.0)
    w.add_text("harrow.txt", PAGE + " The quay was rebuilt in 1990.")       # the file changed; the sentence did not
    r = m.ask(Q, now=2000.0)
    assert r.in_doubt and r.resolved and r.said == "8:05" and r.grounds == "read"
    assert [e["type"] for e in r.events] == [STILL_SO] and r.looked[0]["pointed"]["still_there"]
    assert m.present.lines[0].seen == 2 and len(m.present.lines) == 1       # met again
    asked = [x[-1]["content"] for x in b.seen if "The quay was rebuilt" in x[-1]["content"]]
    assert asked == []                                          # the changed page was never put to the model


def test_when_the_world_says_otherwise_the_statement_is_replaced():
    b = belief(reads={Q: [("leaves at 8:05", "8:05", 0.96), ("leaves at 9:40", "9:40", 0.96)]})
    w = world()
    m = mind(b, w)
    m.ask(Q, now=1000.0)
    w.add_text("harrow.txt", PAGE.replace("8:05", "9:40"))
    r = m.ask(Q, now=2000.0)
    assert r.first == "8:05" and r.in_doubt and r.resolved and r.said == "9:40"
    assert [e["type"] for e in r.events] == [CHANGED] and r.events[0]["was"] == "8:05"
    line = m.present.lines[0]
    assert line.sentence == SENTENCE.replace("8:05", "9:40") and line.seen == 1 and len(m.present.lines) == 1
    assert away(m).ask(Q, now=3000.0).said == "9:40"


def test_when_the_world_puts_it_in_other_words_it_holds_the_new_words():
    new = "Each morning at 8:05 the ferry leaves."
    b = belief(reads={Q: [("leaves at 8:05", "8:05", 0.96), ("8:05 the ferry leaves", "8:05", 0.96)]})
    w = world()
    m = mind(b, w)
    m.ask(Q, now=1000.0)
    w.add_text("harrow.txt", PAGE.replace(SENTENCE, new))
    r = m.ask(Q, now=2000.0)
    assert r.in_doubt and r.resolved and r.said == "8:05" and [e["type"] for e in r.events] == [STILL_SO]
    assert [x.sentence for x in m.present.lines] == [new] and m.present.lines[0].seen == 2


def test_when_the_world_no_longer_says_it_the_statement_is_let_go():
    b = belief()
    w = world()
    m = mind(b, w)
    m.ask(Q, now=1000.0)
    w.add_text("harrow.txt", "Harrow's Ford is a river town. The mayor is Ada Marsh.")
    r = m.ask(Q, now=2000.0)
    assert r.in_doubt and not r.resolved and [e["type"] for e in r.events] == [LET_GO]
    assert m.present.lines == []


def test_a_sentence_that_answers_two_questions_is_held_once_and_met_twice():
    where = "Where does the ferry leave from?"
    one = "The ferry leaves at 8:05 from the east pier."
    b = belief(reads={Q: [("leaves at 8:05", "8:05", 0.96)], where: [("leaves at 8:05", "the east pier", 0.96)]},
               knows={Q: ("9:00", 0.2), where: ("the quay", 0.2)})
    m = mind(b, world(f"{one} The mayor is Ada Marsh."))
    assert m.ask(Q, now=1000.0).said == "8:05"
    r = away(m).ask(where, now=2000.0)
    assert r.resolved and r.grounds == "present" and r.said == "the east pier"   # its own words, same sentence
    assert [x.sentence for x in m.present.lines] == [one]


def test_the_present_is_a_page_in_the_worlds_words_and_stays_in_its_room():
    p = Present(room=60)
    a = p.hold("The ferry leaves at 8:05 each morning.", "harrow.txt", "s1", bits=9.0, now=1000.0, chance=0.9)
    assert p.hold("The ferry leaves at 8:05 each morning.", "ferry.txt", "s2", bits=2.0, now=1500.0, chance=0.8) is a
    assert a.seen == 2 and set(a.where) == {"harrow.txt", "ferry.txt"} and a.bits == 9.0 and a.chance == 0.9
    p.hold("The mayor is Ada Marsh.", "harrow.txt", "s1", bits=3.0, now=2000.0, chance=0.9)
    assert [n for n, _ in p.cued("When does the ferry leave?")] == [2]
    assert p.cued("What is the capital of France?") == []
    gone = p.fit(now=2000.0)
    assert [x.sentence for x in gone] == ["The mayor is Ada Marsh."] and p.size() <= 60


# ---- one mind: a page read by writing and weighing, the sentence kept, remembered by pointing
UNIT = {"keys": ["sure", "can", "says", "claim_says"], "together": True, "weights": [0.24], "start": -3.84}


def written(b, w=None, present=None):
    return Pointer(b, w if w is not None else world(), present if present is not None else Present(),
                   point={"tare": TARE, "read": "written"}, tare=UNIT)


def test_to_read_by_writing_it_needs_the_beliefs_unit():
    import pytest
    with pytest.raises(ValueError):
        Pointer(belief(), world(), Present(), point={"tare": TARE, "read": "written"})


def test_a_page_read_by_writing_is_weighed_by_its_four_numbers_and_the_sentence_is_what_it_keeps():
    b = belief()
    m = written(b)
    r = m.ask(Q, now=1000.0)
    look = r.looked[0]
    assert all(look[k] is not None for k in ("sure", "can", "says", "claim_says"))
    assert look["pointed"]["read"] == "written" and 0.78 < look["chance"] < 0.83
    assert r.resolved and r.grounds == "read" and r.said == "8:05" and r.sure == look["chance"]
    assert r.sentence == SENTENCE and r.source == "harrow.txt" and r.closest is None
    # it wrote its answer with the whole page in view; what it holds is the world's sentence, not its answer
    line = m.present.lines[0]
    assert (line.q, line.a, line.sentence) == ("", "", SENTENCE) and line.chance == look["chance"]
    assert [e["type"] for e in r.events] == [KEPT] and r.events[0]["sentence"] == SENTENCE


def test_what_it_read_by_writing_it_remembers_by_pointing():
    b = belief()
    m = written(b)
    m.ask(Q, now=1000.0)
    asked = len(b.seen)
    again = Pointer(b, None, m.present, point=m.point, tare=UNIT).ask(Q, now=2000.0)
    assert again.resolved and again.grounds == "present" and again.said == "8:05" and again.looked == []
    assert again.leaned == SENTENCE and again.note_checks[0]["passes"]
    shown = [x[-1]["content"] for x in b.seen[asked:]]
    assert all(SENTENCE in c and "Ada Marsh" not in c for c in shown)


def test_an_answer_in_words_the_page_does_not_use_is_placed_by_the_statement_it_writes_of_it():
    # "Is there a morning ferry?" "Yes": no sentence holds the word, so its words give no place
    yes = "Is there a morning ferry?"
    b = belief(knows={yes: ("No idea", 0.2)}, reads={yes: [("each morning", "Yes", 0.96)]})
    m = written(b)
    r = m.ask(yes, now=1000.0)
    look = r.looked[0]
    assert r.resolved and r.said == "Yes" and r.grounds == "read"
    assert look["placed_by"] == "statement" and r.sentence == SENTENCE      # the sentence nearest "... morning ferry? Yes"
    assert [x.sentence for x in m.present.lines] == [SENTENCE]


def test_not_sure_enough_of_what_it_wrote_it_hands_over_the_place_it_read_it_in():
    b = belief(cans={Q: 0.5})                       # the page is thought only half likely to hold an answer
    m = written(b)
    r = m.ask(Q, now=1000.0)
    assert not r.resolved and r.looked[0]["stopped"] == "chance" and 0.5 < r.looked[0]["chance"] < 0.65
    assert r.closest == {"source": "harrow.txt", "sentence": SENTENCE, "chance": r.looked[0]["chance"]}
    assert m.present.lines == []
    easy = written(belief(cans={Q: 0.5})).ask(Q, standard=0.55, now=1000.0)
    assert easy.resolved and easy.said == "8:05" and easy.sentence == SENTENCE


def test_read_by_writing_a_changed_file_is_still_so_by_the_words_or_corrected():
    b = belief(reads={Q: [("leaves at 8:05", "8:05", 0.96), ("leaves at 9:40", "9:40", 0.96)]})
    w = world()
    m = written(b, w)
    m.ask(Q, now=1000.0)
    w.add_text("harrow.txt", PAGE + " The baker is Tom Reed.")          # the file changed, the sentence did not
    still = m.ask(Q, now=2000.0)
    assert still.resolved and still.in_doubt and still.looked[0]["pointed"].get("still_there")
    assert [e["type"] for e in still.events] == [STILL_SO]
    w.add_text("harrow.txt", PAGE.replace("8:05", "9:40"))              # now the world says otherwise
    new = m.ask(Q, now=3000.0)
    assert new.first == "8:05" and new.in_doubt and new.resolved and new.said == "9:40"
    assert [e["type"] for e in new.events] == [CHANGED] and new.events[0]["was"] == "8:05"
    assert [x.sentence for x in m.present.lines] == ["The ferry leaves at 9:40 each morning."]
    w.add_text("harrow.txt", "Harrow's Ford is a river town. The mayor is Ada Marsh.")
    gone = m.ask(Q, now=4000.0)                                         # and now it says nothing of it
    assert gone.in_doubt and not gone.resolved and [e["type"] for e in gone.events] == [LET_GO]
    assert m.present.lines == []


# ---- what it merely believes: the world outranks it wherever the world speaks
PARIS = "What is the capital of France?"


def test_sure_of_a_belief_and_with_a_page_that_can_answer_it_reads_and_says_what_the_page_says():
    b = belief(knows={Q: ("9:00", 0.9)})                   # it believes 9:00 and would say it knows
    r = written(b).ask(Q, now=1000.0)
    assert r.first == "9:00" and r.knows >= 0.8 and r.glance and r.glance[0]["can"] >= 0.5
    assert r.resolved and r.grounds == "read" and r.said == "8:05" and r.sentence == SENTENCE
    # the mind that points does the same
    r = mind(belief(knows={Q: ("9:00", 0.9)})).ask(Q, now=1000.0)
    assert r.grounds == "read" and r.said == "8:05"
    # with the glance turned off it says what it believes, wrongly, and never looks: the fifth frozen life
    old = Pointer(belief(knows={Q: ("9:00", 0.9)}), world(), Present(), point={"tare": TARE, "glance": False})
    r = old.ask(Q, now=1000.0)
    assert r.resolved and r.grounds == "belief" and r.said == "9:00" and r.looked == [] and r.glance is None


def test_sure_of_a_belief_and_no_page_can_answer_it_says_so_as_belief_and_reads_nothing():
    b = belief(knows={Q: ("9:00", 0.2), PARIS: ("Paris", 0.99)})
    r = written(b).ask(PARIS, now=1000.0)
    assert r.resolved and r.grounds == "belief" and r.said == "Paris" and r.looked == []
    assert [g["source"] for g in r.glance] and all(g["can"] < 0.5 for g in r.glance)


def test_a_page_seemed_able_to_answer_but_no_place_is_worth_one_in_ten_so_the_belief_is_said():
    b = belief(knows={Q: ("9:00", 0.2), PARIS: ("Paris", 0.99)}, cans={PARIS: 0.9})
    r = written(b).ask(PARIS, now=1000.0)
    assert r.glance[0]["can"] >= 0.5 and r.looked and all(x["chance"] < 0.1 for x in r.looked)
    assert r.resolved and r.grounds == "belief" and r.said == "Paris" and r.closest is None and r.source is None


def test_a_page_can_answer_and_it_is_not_sure_of_what_it_read_so_the_belief_is_not_said():
    b = belief(knows={Q: ("9:00", 0.9)}, cans={Q: 0.5})
    r = written(b).ask(Q, now=1000.0)
    assert r.first == "9:00" and not r.resolved and r.grounds == "none"
    assert r.closest and r.closest["sentence"] == SENTENCE and 0.1 <= r.closest["chance"] < 0.75


def test_with_the_files_away_a_belief_is_said_unless_something_it_holds_may_answer():
    b = belief(knows={Q: ("9:00", 0.2), PARIS: ("Paris", 0.99)})
    m = written(b)
    m.ask(Q, now=1000.0)
    gone = Pointer(b, None, m.present, point=m.point, tare=UNIT)
    r = gone.ask(PARIS, now=2000.0)
    assert r.resolved and r.grounds == "belief" and r.said == "Paris" and r.glance is None
    # it believes it knows when the ferry returns, and holds a sentence that may be about that
    b2 = belief(knows={Q: ("9:00", 0.2), BACK: ("6:00", 0.9)}, cans={BACK: 0.9})
    m2 = written(b2)
    m2.ask(Q, now=1000.0)
    r = Pointer(b2, None, m2.present, point=m2.point, tare=UNIT).ask(BACK, now=2000.0)
    assert r.note_checks and 0.1 <= r.note_checks[0]["chance"] < 0.75
    assert not r.resolved and r.first == "6:00" and r.grounds == "none"
    # and the statement that may answer is handed over, as a place on a page would be
    assert r.closest == {"source": "what I hold", "sentence": SENTENCE, "chance": r.note_checks[0]["chance"]}


# ---- remembering by the same act as reading: what comes to mind is a short page, read with the unit
def both(b, w=None, present=None):
    return Pointer(b, w if w is not None else world(), present if present is not None else Present(),
                   point={"tare": TARE, "read": "written", "recall": "written"}, tare=UNIT)


def test_to_remember_by_writing_it_needs_the_unit_too():
    import pytest
    with pytest.raises(ValueError):
        Pointer(belief(), world(), Present(), point={"tare": TARE, "recall": "written"})


def test_what_it_holds_is_read_as_a_page_is_and_weighed_with_the_same_unit():
    b = belief(means={OTHER: Q})
    m = both(b)
    m.ask(Q, now=1000.0)
    asked = len(b.seen)
    again = Pointer(b, None, m.present, point=m.point, tare=UNIT).ask(OTHER, now=2000.0)   # in other words
    assert again.resolved and again.grounds == "present" and again.said == "8:05" and again.looked == []
    note = again.note_checks[0]
    assert note["sentence"] == SENTENCE and note["passes"] and note["said"] == "8:05"
    assert all(note[k] is not None for k in ("sure", "can", "says", "claim_says")) and 0.78 < note["chance"] < 0.83
    assert again.leaned == SENTENCE and again.sure == note["chance"] and m.present.lines[0].used == 1
    # the model saw only what came to mind, never anything else
    shown = [x[-1]["content"] for x in b.seen[asked:] if "8:05" in x[-1]["content"] or SENTENCE in x[-1]["content"]]
    assert shown and all("Ada Marsh" not in c for c in shown)


def test_remembering_by_writing_another_wording_and_a_question_it_cannot_answer():
    b = belief(means={OTHER: Q})
    m = both(b)
    m.ask(Q, now=1000.0)
    gone = Pointer(b, None, m.present, point=m.point, tare=UNIT)
    r = gone.ask(OTHER, now=2000.0)
    assert r.resolved and r.grounds == "present" and r.said == "8:05"
    back = gone.ask(BACK, now=3000.0)                 # the sentence comes to mind and does not answer this
    assert not back.resolved and back.set_aside == 1 and not back.note_checks[0]["passes"]


def test_remembering_by_writing_two_statements_about_one_thing_are_told_apart_by_the_answer_it_expects():
    where = "Where does the ferry leave from?"
    w = world("The ferry leaves at 8:05 each morning. The ferry leaves from the east pier.")
    b = belief(reads={Q: [("leaves at 8:05", "8:05", 0.96)], where: [("from the east pier", "the east pier", 0.96)]},
               knows={Q: ("9:00", 0.2), where: ("the quay", 0.2)})
    m = both(b, w)
    assert m.ask(Q, now=1000.0).said == "8:05" and m.ask(where, now=1100.0).said == "the east pier"
    assert len(m.present.lines) == 2
    gone = Pointer(b, None, m.present, point=m.point, tare=UNIT)
    a, c = gone.ask(where, now=2000.0), gone.ask(Q, now=2100.0)         # the very questions: settled already
    assert a.grounds == "present" and a.said == "the east pier" and a.leaned == "The ferry leaves from the east pier."
    assert c.grounds == "present" and c.said == "8:05" and c.leaned == SENTENCE
    assert a.note_checks[0]["asked_before"] and c.note_checks[0]["asked_before"]
    # asked in other words, both statements come to mind and the answer it writes picks the place
    place, time_ = "From where does the ferry leave?", "At what time does the ferry leave?"
    b.means.update({place: where, time_: Q})
    a, c = gone.ask(place, now=3000.0), gone.ask(time_, now=3100.0)
    assert a.said == "the east pier" and a.leaned == "The ferry leaves from the east pier."
    assert c.said == "8:05" and c.leaned == SENTENCE
    assert a.note_checks[0]["in_view"] == 2 and not a.note_checks[0].get("asked_before")


# ---- the asker's bits: a yes or no from the person moves where the unit starts, for pages
def test_what_it_shows_the_asker_is_on_record_with_the_bits_its_unit_gave():
    r = written(belief()).ask(Q, now=1000.0)
    assert r.shown["kind"] == "vouched" and r.shown["sentence"] == SENTENCE and r.shown["source"] == "harrow.txt"
    assert r.shown["bits"] == r.looked[0]["unit_bits"] == r.looked[0]["bits"]       # nobody has said anything yet
    r = written(belief(cans={Q: 0.5})).ask(Q, now=1000.0)
    assert not r.resolved and r.shown["kind"] == "handed over" and r.shown["sentence"] == SENTENCE
    assert written(belief(knows={Q: ("9:00", 0.2), PARIS: ("Paris", 0.99)})).ask(PARIS, now=1000.0).shown is None


def test_an_asker_who_keeps_saying_yes_makes_it_bolder_and_one_who_says_no_makes_it_quiet(tmp_path):
    from wake.asker import Asker
    unsure = dict(cans={Q: 0.5})                       # by its unit alone: about 6 in 10, not said
    plain = Pointer(belief(**unsure), world(), Present(), point={"tare": TARE, "read": "written"}, tare=UNIT)
    first = plain.ask(Q, now=1000.0)
    assert not first.resolved and 0.5 < first.looked[0]["chance"] < 0.65
    asker = Asker(str(tmp_path / "asker.json"))
    for _ in range(6):                                  # six times it showed a sentence like this and was told yes
        asker.heard(first.shown["bits"], True)
    assert asker.move > 1.0 and asker.said() == (6, 6)
    bold = Pointer(belief(**unsure), world(), Present(), point={"tare": TARE, "read": "written"}, tare=UNIT,
                   asker=asker)
    r = bold.ask(Q, now=1000.0)
    assert r.resolved and r.said == "8:05" and r.looked[0]["bits"] == r.looked[0]["unit_bits"] + asker.move
    assert r.shown["bits"] == r.looked[0]["unit_bits"]             # what a yes or no is about is the unit's own count
    # it is kept between runs
    again = Asker(str(tmp_path / "asker.json"))
    assert again.said() == (6, 6) and abs(again.move - asker.move) < 1e-9
    # and an asker who says no to what it was sure of takes its sureness away
    sure = written(belief()).ask(Q, now=1000.0)
    wary = Asker()
    for _ in range(8):
        wary.heard(sure.shown["bits"], False)
    assert wary.move < -2.0
    quiet = Pointer(belief(), world(), Present(), point={"tare": TARE, "read": "written"}, tare=UNIT, asker=wary)
    r = quiet.ask(Q, now=1000.0)
    assert not r.resolved and r.shown["kind"] in ("handed over",) or r.shown is None


def test_the_askers_word_does_not_move_how_it_weighs_what_it_holds():
    from wake.asker import Asker
    asker = Asker()
    for _ in range(6):
        asker.heard(0.0, True)
    b = belief(means={OTHER: Q})
    m = Pointer(b, world(), Present(), point={"tare": TARE, "read": "written", "recall": "written"}, tare=UNIT,
                asker=asker)
    m.ask(Q, now=1000.0)
    again = Pointer(b, None, m.present, point=m.point, tare=UNIT, asker=asker).ask(OTHER, now=2000.0)
    assert again.grounds == "present" and 0.78 < again.note_checks[0]["chance"] < 0.83     # the unit's own count


def test_not_sure_of_what_it_read_but_it_says_the_same_as_what_it_believed_so_it_is_said():
    # it believes 8:05 and would say it knows; the page can answer; it reads 8:05 there, at 6 in 10
    b = belief(knows={Q: ("8:05", 0.9)}, cans={Q: 0.5})
    r = written(b).ask(Q, now=1000.0)
    assert r.glance and r.looked and r.looked[0]["chance"] < 0.75 and r.looked[0]["said"] == "8:05"
    assert r.resolved and r.grounds == "belief" and r.said == "8:05" and r.sure == 0.9
    assert r.sentence == SENTENCE and r.source == "harrow.txt" and r.closest is None     # where the files agree
    # had it believed otherwise, the same reading would have kept it quiet
    b = belief(knows={Q: ("9:00", 0.9)}, cans={Q: 0.5})
    r = written(b).ask(Q, now=1000.0)
    assert not r.resolved and r.closest["sentence"] == SENTENCE


# ---- a sentence remembers the questions it has answered
def test_the_same_question_is_settled_by_having_been_answered_and_a_near_twin_is_not():
    b = belief(means={"when does the ferry leave ?": Q})
    m = both(b)
    first = m.ask(Q, now=1000.0)
    line = m.present.lines[0]
    assert line.asked == {"when does the ferry leave": first.sure} and line.q == "" and line.a == ""
    gone = Pointer(b, None, m.present, point=m.point, tare=UNIT)
    calls = b.calls
    again = gone.ask("when does the ferry leave ?", now=2000.0)         # the same question, typed a little differently
    assert again.resolved and again.grounds == "present" and again.said == "8:05" and again.sure == first.sure
    assert b.calls - calls <= 2                                         # read off the sentence, and what it expects
    twin = gone.ask(BACK, now=3000.0)                                   # one word different: weighed afresh
    assert not twin.resolved and not twin.note_checks[0].get("asked_before") and not twin.note_checks[0]["passes"]
    assert "when does the ferry return" not in line.asked


def test_asked_for_more_than_it_was_sure_of_then_it_weighs_again():
    b = belief()
    m = both(b)
    m.ask(Q, now=1000.0)                                                # sure at about 8 in 10
    gone = Pointer(b, None, m.present, point=m.point, tare=UNIT)
    r = gone.ask(Q, standard=0.95, now=2000.0)
    assert not r.resolved and not r.note_checks[0].get("asked_before") and r.note_checks[0]["chance"] < 0.95


def test_when_the_world_changes_what_the_old_words_answered_goes_with_them():
    where = "Where does the ferry leave from?"
    b = belief(reads={Q: [("leaves at 8:05", "8:05", 0.96), ("leaves at 9:40", "9:40", 0.96)],
                      where: [("from the east pier", "the east pier", 0.96)]},
               knows={Q: ("9:00", 0.2), where: ("the quay", 0.2)})
    w = world("The ferry leaves at 8:05 from the east pier. The mayor is Ada Marsh.")
    m = both(b, w)
    m.ask(Q, now=1000.0)
    line = m.present.lines[0]
    line.answers(where, 0.9, "the east pier")                           # as if that too had been settled at the page
    assert set(line.asked) == {"when does the ferry leave", "where does the ferry leave from"}
    w.add_text("harrow.txt", "The ferry leaves at 9:40 each morning. The mayor is Ada Marsh.")
    r = m.ask(Q, now=2000.0)
    assert r.said == "9:40" and [e["type"] for e in r.events] == [CHANGED]
    assert set(m.present.lines[0].asked) == {"when does the ferry leave"}     # the pier is no longer in what it holds
    assert m.present.lines[0].said == {"when does the ferry leave": "9:40"}


# ---- keep the least that brings it back
def least(b, w=None, present=None):
    return Pointer(b, w if w is not None else world(), present if present is not None else Present(),
                   point={"tare": TARE, "read": "written", "keep": "least"}, tare=UNIT)


class PoorFromMemory(ScriptedBelief):
    """A stand-in that is sure of the place with the whole page in view and not with the sentence alone."""
    def yes(self, messages):
        content = messages[-1]["content"]
        if (ANSWERS in content or CAN in content) and "Ada Marsh" not in content:
            self.seen.append(messages)
            self.calls += 1
            return 0.2
        return super().yes(messages)


def test_a_sentence_that_brings_its_answer_back_is_kept_alone():
    b = belief()
    m = least(b)
    first = m.ask(Q, now=1000.0)
    assert first.resolved and first.grounds == "read" and first.said == "8:05"
    line = m.present.lines[0]
    assert line.sentence == SENTENCE and line.asked == {} and line.said == {}
    assert m.present.text() == f"- {SENTENCE}"                          # and that is all its room is charged
    gone = Pointer(b, None, m.present, point=m.point, tare=UNIT)
    again = gone.ask(Q, now=2000.0)
    assert again.resolved and again.grounds == "present" and again.said == "8:05"
    assert not again.note_checks[0].get("asked_before")                 # weighed from memory, as it was when kept
    assert line.asked == {}                                             # and still nothing more is kept


def test_where_the_sentence_alone_would_not_bring_it_back_the_question_is_kept_with_it():
    b = PoorFromMemory(knows={Q: ("9:00", 0.2)}, reads={Q: [("leaves at 8:05", "8:05", 0.96)]})
    m = least(b)
    first = m.ask(Q, now=1000.0)
    assert first.resolved and first.said == "8:05"
    line = m.present.lines[0]
    assert list(line.asked) == ["when does the ferry leave"] and line.said == {"when does the ferry leave": "8:05"}
    gone = Pointer(b, None, m.present, point=m.point, tare=UNIT)
    calls = b.calls
    again = gone.ask(Q, now=2000.0)
    assert again.resolved and again.said == "8:05" and again.note_checks[0]["asked_before"]
    assert b.calls == calls                                             # settled: the model is not asked


def test_without_the_setting_the_question_is_always_kept():
    m = written(belief())
    m.ask(Q, now=1000.0)
    assert list(m.present.lines[0].asked) == ["when does the ferry leave"]
