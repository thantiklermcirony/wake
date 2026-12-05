"""Reading as pointing: the answer is on the page already, or it is not here.
Tested with the scripted stand-in for the model."""
from wake import Wake, World, Present
from wake.mind import KEPT, ANSWERS, POINT, sentences, shared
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
