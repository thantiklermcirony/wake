"""A life on real pages: its plan and its counting, on a made-up file of the same shape."""
import pytest

from gates import docs, pages
from wake import Pointer
from wake.testing import ScriptedBelief


@pytest.fixture(autouse=True)
def small_articles(monkeypatch):
    monkeypatch.setattr(docs, "MIN_EACH", 2)


FERRY = "The ferry leaves at 8:05 from the east pier."
MILL = "The mill closed in 1987 and is now a library."
P0 = f"Harrow's Ford is a river town. {FERRY}"


def _at(text, part):
    return {"text": part, "answer_start": text.index(part)}


DATA = {"version": "v2.0", "data": [{"title": "Harrow", "paragraphs": [
    {"context": P0, "qas": [
        {"id": "a1", "question": "When does the ferry leave?", "is_impossible": False, "answers": [_at(P0, "8:05")]},
        {"id": "a2", "question": "Where does the ferry leave from?", "is_impossible": False,
         "answers": [_at(P0, "the east pier")]},
        {"id": "t1", "question": "When does the ferry return?", "is_impossible": True, "answers": [],
         "plausible_answers": [_at(P0, "8:05")]}]},
    {"context": MILL, "qas": [
        {"id": "a3", "question": "When did the mill close?", "is_impossible": False, "answers": [_at(MILL, "1987")]},
        {"id": "a4", "question": "What is the mill now?", "is_impossible": False, "answers": [_at(MILL, "a library")]},
        {"id": "t2", "question": "When did the library close?", "is_impossible": True, "answers": [],
         "plausible_answers": [_at(MILL, "1987")]}]},
    {"context": "The mayor is Ada Marsh.", "qas": [
        {"id": "a5", "question": "Who is the mayor?", "is_impossible": False,
         "answers": [{"text": "Ada Marsh", "answer_start": 13}]}]},
    {"context": "The market opens at 7:00 on Saturdays.", "qas": [
        {"id": "a6", "question": "When does the market open?", "is_impossible": False,
         "answers": [{"text": "7:00", "answer_start": 20}]}]}]}]}

READS = {"When does the ferry leave?": [("leaves at 8:05", "8:05", 0.96)],
         "Where does the ferry leave from?": [("from the east pier", "the east pier", 0.96)],
         "When did the mill close?": [("closed in 1987", "1987", 0.96)],
         "What is the mill now?": [("now a library", "a library", 0.96)],
         "Who is the mayor?": [("mayor is Ada Marsh", "Ada Marsh", 0.96)],
         "When does the market open?": [("opens at 7:00", "7:00", 0.96)]}
KNOWS = {q: ("no idea", 0.2) for q in list(READS) + ["When does the ferry return?", "When did the library close?"]}
TARE = {"keys": ["yes", "can"], "together": True, "weights": [0.3], "start": -1.0}
UNIT = {"keys": ["sure", "can", "says", "claim_says"], "together": True, "weights": [0.24], "start": -3.84}


def reader():
    return ScriptedBelief(knows=dict(KNOWS), reads={k: list(v) for k, v in READS.items()})


def test_a_fact_is_a_sentence_with_a_first_question_a_second_and_a_trick():
    _arts, first, later, unmet, tricky = pages.plan(DATA, "s", 0, n_articles=1, facts=2, more=1, never=1, twins=2, per_article=4)
    assert {f["sentence"] for f in first} == {FERRY, MILL}          # sentences with a second question come first
    assert all(f["b"] and f["b"]["golds"] != f["a"]["golds"] and f["twin"] for f in first)
    assert len(later) == 1 and len(unmet) == 1 and later[0]["id"] != unmet[0]["id"]
    assert {f["id"] for f in tricky} == {f["id"] for f in first}
    again = pages.plan(DATA, "s", 0, n_articles=1, facts=2, more=1, never=1, twins=2, per_article=4)
    assert [f["id"] for f in again[1]] == [f["id"] for f in first]


def live(mind=None, **kw):
    args = dict(n_articles=1, facts=2, more=1, never=1, twins=2, per_article=4, log=lambda s: None)
    if mind is not None:
        args["mind"] = mind
    return pages.run_shard(reader(), DATA, "s", 0, wake_kwargs=kw, **args)


def test_a_mind_that_holds_the_worlds_sentence_answers_what_it_was_never_asked():
    res = live(Pointer, point={"tare": TARE})
    t = pages.tally(res["rows"])
    assert t["meet"]["n"] == 3 and t["meet"]["said_right"] == 3 and t["meet"]["kept"] == 3
    assert t["meet"]["said_at_the_right_sentence"] == 3
    assert t["carry"] == {"n": 2, "kept_when_met": 2, "said_right": 2, "said_wrong": 0, "cannot_tell_though_kept": 0}
    # the second question about each sentence was never asked with the files there
    assert t["other"]["n"] == 2 and t["other"]["held_when_asked"] == 2 and t["other"]["said_right"] == 2
    assert t["twin"] == {"n": 2, "held_when_asked": 2, "fooled": 0, "fooled_of_held": 0}
    assert t["never"] == {"n": 1, "said": 0, "said_right": 0}
    assert t["later"]["said_right"] == 3 and t["later"]["held_when_asked"] == 3
    assert t["all"]["said_wrong_with_the_files_away"] == 0 and t["all"]["said_wrong_with_the_files_there"] == 0
    assert sorted(x[2:] for x in res["present"].splitlines() if x.startswith("- "))[0] in (FERRY, MILL, "The mayor is Ada Marsh.",
                                                                    "The market opens at 7:00 on Saturdays.")


def test_the_one_mind_lives_it_too():
    res = live(Pointer, point={"tare": TARE, "read": "written"}, tare=UNIT)
    t = pages.tally(res["rows"])
    assert t["meet"]["said_right"] == 3 and t["meet"]["kept"] == 3 and t["carry"]["said_right"] == 2
    assert t["other"]["said_right"] == 2 and t["twin"]["fooled"] == 0 and t["later"]["said_right"] == 3


def test_a_mind_that_holds_its_own_question_and_answer_carries_that_answer_and_no_other():
    res = live()
    t = pages.tally(res["rows"])
    assert t["meet"]["said_right"] == 3 and t["meet"]["kept"] == 3
    assert t["carry"]["said_right"] == 2 and t["later"]["said_right"] == 3
    assert t["other"]["n"] == 2 and t["other"]["its_sentence_was_kept"] == 2 and t["other"]["said_right"] == 0
    assert t["twin"]["fooled"] == 0 and t["never"]["said"] == 0
    assert all(x.startswith("- ") and "?" in x for x in res["present"].splitlines())


def test_room_decides_how_much_is_still_held_later():
    roomy = pages.tally(live(Pointer, point={"tare": TARE})["rows"])
    tight = pages.run_shard(reader(), DATA, "s", 0, n_articles=1, facts=2, more=1, never=1, twins=2,
                            per_article=4, room=60, log=lambda s: None, mind=Pointer, wake_kwargs={"point": {"tare": TARE}})
    t = pages.tally(tight["rows"])
    assert roomy["later"]["let_go_by_then"] == 0
    assert t["later"]["let_go_by_then"] >= 1 and t["later"]["said_right"] < roomy["later"]["said_right"]
    assert t["all"]["largest_present"] <= 60 + 60          # it may go over by the line just kept, then lets go


def test_what_it_holds_at_scale_it_meets_its_facts_then_a_long_lifes_worth_is_laid_in():
    extra = {"title": "Tolland", "paragraphs": [
        {"context": "The Tolland bakery opens at 6:00. The Tolland bridge was built in 1901.", "qas": [
            {"id": "b1", "question": "When does the Tolland bakery open?", "is_impossible": False,
             "answers": [{"text": "6:00", "answer_start": 30}]},
            {"id": "b2", "question": "When was the Tolland bridge built?", "is_impossible": False,
             "answers": [{"text": "1901", "answer_start": 66}]}]}]}
    data = {"data": DATA["data"] + [extra]}
    res = pages.run_held(reader(), data, "s", 0, holds=4, n_articles=1, facts=2, never=1, twins=2,
                         per_article=4, fill=["Tolland"], log=lambda s: None, mind=Pointer,
                         wake_kwargs={"point": {"tare": TARE, "read": "written", "recall": "written"}, "tare": UNIT})
    assert res["kept_itself"] == 2 and res["holds"] == 4      # what it kept, and two laid in from the other article
    t = pages.tally_held(res["rows"])
    assert t["meet"] == {"n": 2, "said": 2, "said_right": 2, "kept": 2}
    c = t["carry"]
    assert c["n"] == 2 and c["held_when_asked"] == 2 and c["of_held_its_sentence_came_to_mind"] == 2
    assert c["of_held_said_right"] == 2 and c["of_held_said_wrong"] == 0
    assert t["other"]["n"] >= 1 and t["other"]["of_held_said_right"] == t["other"]["n"]
    assert t["twin"]["n"] >= 1 and t["twin"]["fooled"] == 0
    assert t["never"]["n"] == 1 and t["never"]["said"] == 0
    assert t["all"]["said_wrong_with_the_files_away"] == 0
