"""What the check can see, and the page's participants written down first (gates/view.py), on made-up text."""
from gates import view
from wake import Present
from wake.pieces import held
from wake.pointer import Pointer
from wake.testing import ScriptedBelief

SHELL = ("In October 2010 the stations in Finland were sold to St1. On 27 August 2007, Royal Dutch Shell and "
         "Reitan Group announced an agreement to re-brand 269 stations. It later sold them.")
DEAL = "On 27 August 2007, Royal Dutch Shell and Reitan Group announced an agreement to re-brand 269 stations."
TRUE_Q = "When did Royal Dutch Shell and Reitan Group announce an agreement?"
TRICK_Q = "When did St1 and Reitan Group announce an agreement?"
TARE = {"keys": ["yes", "can"], "together": True, "weights": [0.3], "start": -1.0}
UNIT = {"keys": ["sure", "can", "says", "claim_says"], "together": True, "weights": [0.24], "start": -3.84}

DATA = [{"title": "Shell", "paragraphs": [{"context": SHELL, "qas": [
    {"id": "t1", "question": TRUE_Q, "is_impossible": False, "answers": [{"text": "27 August 2007", "answer_start": SHELL.index("27 August")}]},
    {"id": "f1", "question": TRICK_Q, "is_impossible": True, "answers": [],
     "plausible_answers": [{"text": "27 August 2007", "answer_start": SHELL.index("27 August")}]},
    {"id": "t2", "question": "What did the company later do with the stations Reitan Group re-branded?", "is_impossible": False,
     "answers": [{"text": "sold them", "answer_start": SHELL.index("sold them")}]},
    {"id": "x1", "question": "When was the agreement announced?", "is_impossible": False,
     "answers": [{"text": "27 August 2007", "answer_start": SHELL.index("27 August")}]},
    {"id": "x2", "question": "When did Exxon and Reitan Group announce an agreement?", "is_impossible": True, "answers": [],
     "plausible_answers": [{"text": "27 August 2007", "answer_start": SHELL.index("27 August")}]}]}]}]


def test_a_program_can_say_whether_a_sentence_holds_a_name_or_a_number():
    st1, reitan = view.typed(TRICK_Q)[0], [p for p in view.typed(TRICK_Q) if p["text"] == "Reitan Group"][0]
    assert not held(st1, DEAL) and held(reitan, DEAL) and held(st1, SHELL)
    assert held({"text": "269", "kind": "number"}, DEAL) and not held({"text": "26", "kind": "number"}, DEAL)
    assert held({"text": "Cardinals", "kind": "name"}, "the number of cardinal electors")
    assert not held({"text": "Shell", "kind": "name"}, "the company sold them")        # that takes knowing what it stands for


def test_the_two_kinds_are_told_apart_by_code():
    assert view.kind_of(TRUE_Q, DEAL, SHELL) == "all in it"
    assert view.kind_of(TRICK_Q, DEAL, SHELL) == "named elsewhere"                       # the St1 case
    assert view.kind_of("When was the agreement announced?", DEAL, SHELL) is None        # no name or number
    assert view.kind_of("When did Exxon and Reitan Group announce an agreement?", DEAL, SHELL) is None   # named nowhere


def test_the_questions_are_drawn_by_kind_and_truth_with_the_sentence_that_came_with_them():
    its = view.items(DATA, "s", each=5)
    got = {(i["id"], i["kind"], i["trick"]) for i in its}
    assert got == {("t1", "all in it", False), ("f1", "named elsewhere", True), ("t2", "named elsewhere", False)}
    f1 = next(i for i in its if i["id"] == "f1")
    assert f1["sentence"] == DEAL and f1["accepted"] == ["27 August 2007"]
    assert view.marked(SHELL, DEAL).count("<<") == 1 and f"<<{DEAL}>>" in view.marked(SHELL, DEAL)


def belief():
    """It reads the date off the sentence for either question, and says yes to every check: the St1 failure."""
    return ScriptedBelief(reads={TRUE_Q: [("27 August 2007", "27 August 2007", 0.95)],
                                 TRICK_Q: [("27 August 2007", "27 August 2007", 0.95)]})


def test_the_minds_own_reading_of_the_sentence_alone_is_held_fixed_and_checked_with_more_in_view():
    b = belief()
    mind = Pointer(b, None, Present(), point={"tare": TARE, "read": "written"}, tare=UNIT)
    it = next(i for i in view.items(DATA, "s", each=5) if i["id"] == "f1")
    out = view.look(mind, it)
    assert out["said"] == "27 August 2007" and out["placed"]
    assert set(out["chance"]) == {"alone", "marked", "in_place", "alone_with_the_paragraphs_can"}
    assert out["chance"]["alone"] >= 0.75 and out["chance"]["in_place"] >= 0.75          # both views vouch for the swap
    seen = [m[-1]["content"] for m in b.seen]
    assert any(view.CHECK_M in c and f"<<{DEAL}>>" in c and "sold to St1" in c for c in seen)     # in place
    assert any(view.CHECK_M in c and f"<<{DEAL}>>" in c and "sold to St1" not in c for c in seen)  # marked, alone


def test_the_sentence_is_written_again_with_no_claim_in_view():
    b = ScriptedBelief(guess=("It later sold them.", 0.9))
    out = view.stands_alone(b, "Shell#0", SHELL, "It later sold them.")
    shown = b.seen[-1][-1]["content"]
    assert "<<It later sold them.>>" in shown and "Question:" not in shown and "Answer:" not in shown
    assert out == "It later sold them."


def row(kind, trick, right, alone, in_place, lacks_alone, lacks_sentence=()):
    return {"kind": kind, "trick": trick, "right": right, "took_the_lookalike": trick,
            "chance": {"alone": alone, "marked": alone, "in_place": in_place, "alone_with_the_paragraphs_can": alone},
            "says": {v: 0.9 for v in view.VIEWS}, "claim_says": {v: 0.9 for v in view.VIEWS},
            "not_in_the_sentence": list(lacks_sentence), "not_in_it_written_alone": list(lacks_alone), "lost_in_writing": []}


def test_the_count_keeps_true_claims_tricks_and_misreadings_apart():
    rows = [row("named elsewhere", False, True, 0.8, 0.9, [], ["Shell"]),      # true, the name resolved in writing
            row("named elsewhere", True, False, 0.9, 0.9, ["St1"], ["St1"]),   # the St1 case: vouched for in both views
            row("named elsewhere", False, False, 0.3, 0.2, ["Shell"], ["Shell"]),
            row("all in it", False, True, 0.9, 0.7, []),
            row("all in it", True, False, 0.2, 0.1, [])]
    t = view.tally(rows)
    sees = t["what_the_check_sees"]
    assert sees["named elsewhere: false, a trick"]["alone"]["vouched_for"] == 1
    assert sees["named elsewhere: false, a trick"]["in_place"]["vouched_for"] == 1
    assert sees["both kinds: true"]["n"] == 2 and sees["both kinds: true"]["in_place"]["vouched_for"] == 1
    assert sees["named elsewhere: false, misread"]["n"] == 1
    # 0.8 and 0.9 against 0.9, 0.3 and 0.2: four wins, one loss, one tie
    assert t["true_above_false"]["both kinds"]["alone"] == 0.75
    wrote = t["written_before_any_claim"]
    assert wrote["named elsewhere: true"]["written_alone_it_holds_them"] == 1
    assert wrote["named elsewhere: false, a trick"]["written_alone_it_holds_them"] == 0
    asked = t["with_the_names_asked_for"]
    assert asked["named elsewhere: false, a trick"] == {"vouched_for_alone": 1, "and_still_vouched_for": 0}
    assert asked["both kinds: true"] == {"vouched_for_alone": 2, "and_still_vouched_for": 2}
    assert t["tricks_answered_with_the_lookalike"] == {"named elsewhere": [1, 1], "all in it": [1, 1]}
