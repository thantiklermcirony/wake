"""The loop, tested with a scripted stand-in for the model."""
import math

from wake import Wake, World, Present
from wake.mind import KEPT, EXPECTED, STILL_SO, CHANGED, LET_GO, READ, NOTES
from wake.testing import ScriptedBelief

Q = "When does the ferry leave?"
PARIS = "What is the capital of France?"


def world(ferry="The ferry leaves at 8:05 from the east pier."):
    w = World()
    w.add_text("ferry.txt", ferry)
    w.add_text("market.txt", "The market opens at 7:00 on Saturdays.")
    return w


def belief(**kw):
    kw.setdefault("knows", {Q: ("9:00", 0.2), PARIS: ("Paris", 0.99)})
    kw.setdefault("reads", {Q: [("leaves at 8:05", "8:05", 0.96),
                                ("leaves at 9:40", "9:40", 0.96)]})
    return ScriptedBelief(**kw)


def met_the_ferry():
    wake = Wake(belief(), world(), Present())
    wake.ask(Q, now=1000.0)
    return wake


# ---- 2 and 3: knows how sure it is; says so, or looks
def test_sure_enough_from_belief_says_so_without_looking():
    wake = Wake(belief(), world(), Present())
    r = wake.ask(PARIS)
    assert r.resolved and r.said == "Paris" and r.grounds == "belief"
    assert r.looked == [] and r.bits is None and wake.present.lines == []


def test_not_sure_enough_so_it_looks_and_what_it_learns_is_kept():
    wake = Wake(belief(), world(), Present())
    r = wake.ask(Q)
    assert (r.first, r.first_sure) == ("9:00", 0.2)
    assert [x["source"] for x in r.looked] == ["ferry.txt"]
    assert r.resolved and r.said == "8:05" and r.grounds == "read" and r.source == "ferry.txt"
    assert r.sentence == "The ferry leaves at 8:05 from the east pier."
    assert r.bits > 15 and r.events[0]["type"] == KEPT
    assert wake.present.text() == f"- {Q} 8:05"


def test_the_expectation_is_formed_before_anything_is_looked_at():
    b, w = belief(), world()
    seen = {}

    def on_expect(res):
        seen["touched"], seen["calls"], seen["first"] = w.touched, b.calls, res.first

    r = Wake(b, w, Present()).ask(Q, on_expect=on_expect)
    assert seen == {"touched": 0, "calls": 1, "first": "9:00"}
    assert r.looks_before_expecting == 0
    assert READ not in b.seen[0][-1]["content"]


def test_how_sure_it_must_be_decides_whether_it_looks():
    b = belief(knows={PARIS: ("Paris", 0.8)},
               reads={PARIS: [("capital of France is Paris", "Paris", 0.99)]})
    w = World()
    w.add_text("almanac.txt", "The capital of France is Paris.")
    easy = Wake(b, w, Present()).ask(PARIS, standard=0.75)
    strict = Wake(b, w, Present()).ask(PARIS, standard=0.95)
    assert easy.resolved and easy.looked == [] and easy.grounds == "belief"
    assert strict.resolved and len(strict.looked) == 1 and strict.grounds == "read"


def test_it_stops_looking_when_its_looks_run_out_and_says_it_cannot_tell():
    w = World()
    for i in range(6):
        w.add_text(f"n{i}.txt", f"Note {i}: the ferry was painted in year {1900 + i}.")
    r = Wake(belief(), w, Present(), looks=2).ask(Q)
    assert len(r.looked) == 2 and not r.resolved and r.grounds == "none"
    assert r.said == "9:00" and r.sure == 0.2


def test_each_page_is_read_on_its_own():
    w = World()
    w.add_text("paint.txt", "The ferry was painted green in May.")
    w.add_text("ferry.txt", "The ferry leaves at 8:05 from the east pier, and the ferry is old.")
    b = belief()
    r = Wake(b, w, Present()).ask(Q)
    reading = [m[-1]["content"] for m in b.seen if READ in m[-1]["content"]]
    assert r.resolved and r.said == "8:05" and r.source == "ferry.txt"
    assert all(text.count("\n[") == 1 for text in reading)          # one page in view each time


def test_with_nothing_to_look_at_it_says_it_cannot_tell():
    wake = Wake(belief(), None, Present())
    r = wake.ask(Q)
    assert not r.resolved and r.looked == [] and wake.present.lines == []


def test_a_page_that_does_not_state_the_answer_does_not_settle_it():
    who = "Who runs the ferry?"
    w = World()
    w.add_text("ferry.txt", "The ferry was designed by Ada Marsh.")
    script = dict(knows={}, reads={who: [("designed by Ada Marsh", "Ada Marsh", 0.9)]},
                  states={who: 0.1})
    checked = Wake(ScriptedBelief(**script), w, Present()).ask(who)
    assert not checked.resolved and checked.looked[0]["says"] == 0.1
    unchecked = Wake(ScriptedBelief(**script), w, Present(), grounded=False).ask(who)
    assert unchecked.resolved and unchecked.said == "Ada Marsh"     # the false certificate


# ---- 1: the present is small, in its own words, and always all there
def test_what_was_kept_answers_next_time_without_looking_even_with_the_files_away():
    wake = met_the_ferry()
    again = wake.ask(Q, now=2000.0)
    assert again.resolved and again.said == "8:05" and again.grounds == "present"
    assert again.looked == [] and wake.present.lines[0].used == 1
    away = Wake(wake.belief, None, wake.present).ask(Q)
    assert away.resolved and away.said == "8:05" and away.grounds == "present"


def test_it_carries_to_the_same_question_in_other_words():
    other = "At what time does the ferry go?"
    wake = met_the_ferry()
    wake.belief.means[other] = Q
    r = Wake(wake.belief, None, wake.present).ask(other)
    assert r.resolved and r.said == "8:05" and r.grounds == "present"


def test_the_first_expectation_is_formed_with_the_whole_present_in_view():
    wake = met_the_ferry()
    n = len(wake.belief.seen)
    wake.ask(PARIS)
    system = wake.belief.seen[n][0]["content"]
    assert NOTES in system and f"- {Q} 8:05" in system


def test_a_line_of_the_present_is_asked_three_ways_too():
    """A line about something similar can pass one check. It has to pass all three."""
    other = "When does the ferry return?"
    for cans, held_up in (({}, True), ({other: 0.1}, False)):
        wake = met_the_ferry()                      # it holds "When does the ferry leave? 8:05"
        wake.belief.borrows[other] = Q              # and gives that answer to a similar question
        wake.belief.states[other] = 0.99            # the one check says yes
        wake.belief.cans.update(cans or {other: 0.99})
        r = Wake(wake.belief, None, wake.present).ask(other)
        check = r.note_checks[0]
        assert r.first == "8:05" and check["says"] in (0.99, None)
        assert check["passes"] is held_up and (r.leaned is not None) is held_up
        assert r.resolved is held_up and r.set_aside == (0 if held_up else 1)


def test_a_line_needs_the_three_together_and_not_a_firm_yes_on_one():
    """In the towns the old check's own line at 0.97 refused right lines and stopped
    no wrong one that the three together did not. A sentence off a page still needs it."""
    other = "When does the first ferry go?"
    wake = met_the_ferry()
    wake.belief.means[other] = Q                    # it reads this as the question its note answers
    wake.belief.states[Q] = 0.93                    # and hesitates a little on two of the three
    r = Wake(wake.belief, None, wake.present).ask(other)
    check = r.note_checks[0]
    assert check["says"] == 0.93 and check["together"] >= 0.9 and check["passes"]
    assert r.resolved and r.grounds == "present" and r.said == "8:05"
    # the same hesitation about a sentence it has just read is not enough
    staff, w, reads = _staff()
    read = Wake(ScriptedBelief(reads=reads, states={staff: 0.93}), w, Present()).ask(staff)
    assert not read.resolved and read.looked[0]["stopped"] == "says"


def test_an_answer_that_passed_three_checks_needs_less_sureness_of_its_words():
    """Sureness counts wordings, so it is a floor. With a line or a sentence asked
    three ways behind an answer, four fifths of the standard is enough."""
    staff, w, _ = _staff()
    fairly = {staff: [("staff of 97 people", "97 people.", 0.65)]}
    r = Wake(ScriptedBelief(reads=fairly), w, Present()).ask(staff)
    assert r.resolved and r.grounds == "read" and (r.sure, r.standard) == (0.65, 0.75)
    barely = {staff: [("staff of 97 people", "97 people.", 0.55)]}
    assert not Wake(ScriptedBelief(reads=barely), w, Present()).ask(staff).resolved
    # the old line, when asked for
    assert not Wake(ScriptedBelief(reads=fairly), w, Present(), leeway=1.0).ask(staff).resolved
    # a stricter question is stricter about what it reads too
    assert not Wake(ScriptedBelief(reads=fairly), w, Present()).ask(staff, standard=0.9).resolved
    # and belief alone gets none of this
    alone = Wake(ScriptedBelief(knows={staff: ("97 people.", 0.65)}), None, Present()).ask(staff)
    assert not alone.resolved and alone.knows is None


def test_a_full_present_does_not_blur_what_it_knows():
    """Holding notes about other things makes a small model less sure of what it
    knows. If no line it holds is about the question, it answers from belief alone."""
    wake = met_the_ferry()
    wake.belief.blurred[PARIS] = ("Lyon", 0.4)
    r = wake.ask(PARIS)
    assert (r.first, r.first_sure) == ("Lyon", 0.4)          # what the notes did to it
    assert r.set_aside == 1 and r.leaned is None
    assert r.resolved and r.said == "Paris" and r.grounds == "belief" and r.looked == []
    alone = wake.belief.seen[-1][0]["content"]
    assert NOTES not in alone


def test_holding_nothing_it_asks_itself_once():
    b = belief()
    r = Wake(b, None, Present()).ask(PARIS)
    assert r.resolved and r.set_aside == 0
    assert b.calls == 2                 # one expectation, and "do I know that for a fact?"


def test_what_it_merely_believes_can_be_asked_for_grounds_too():
    guess = {Q: ("9:00", 0.8)}
    unsure = Wake(ScriptedBelief(knows=guess, owns={Q: 0.1}), None, Present(), knows=0.9).ask(Q)
    assert unsure.knows == 0.1 and not unsure.resolved and unsure.grounds == "none"
    knows = Wake(ScriptedBelief(knows=guess, owns={Q: 0.99}), None, Present(), knows=0.9).ask(Q)
    assert knows.resolved and knows.grounds == "belief"
    unasked = Wake(ScriptedBelief(knows=guess, owns={Q: 0.1}), None, Present(), knows=None).ask(Q)
    assert unasked.knows is None and unasked.resolved        # it can be turned off


def test_it_can_be_told_to_say_nothing_from_belief_alone():
    w = World()
    w.add_text("almanac.txt", "The capital of France is Paris.")
    b = belief(reads={PARIS: [("capital of France is Paris", "Paris", 0.99)]})
    r = Wake(b, w, Present(), believe=False).ask(PARIS)
    assert r.first == "Paris" and len(r.looked) == 1 and r.grounds == "read"
    away = Wake(belief(), None, Present(), believe=False).ask(PARIS)
    assert not away.resolved and away.grounds == "none"


def test_the_check_is_put_to_the_sentence_it_read_it_in():
    """A page can state the same thing about something else. The sentence the
    answer came from is found by code and shown; the check sees only that."""
    staff = "How many people work at the Tolland art school?"
    w = World()
    w.add_text("register.txt", "Entries copied from the register. The Varley museum has a staff "
               "of 97 people. The Tolland art school stands at 12 Mill Lane.")
    b = ScriptedBelief(reads={staff: [("staff of 97 people", "97 people.", 0.97)]},
                       states={staff: 0.1})                 # a careful reader says no to it
    r = Wake(b, w, Present()).ask(staff)
    assert r.looked[0]["sentence"] == "The Varley museum has a staff of 97 people."
    assert not r.resolved and r.sentence is None
    shown = [m[-1]["content"] for m in b.seen if "Does what you have just read" in m[-1]["content"]]
    assert shown and "Varley museum" in shown[0] and "Mill Lane" not in shown[0]


def _staff():
    staff = "How many people work at the Varley museum?"
    w = World()
    w.add_text("register.txt", "Entries copied from the register. The Varley museum has a staff "
               "of 97 people. The Tolland art school stands at 12 Mill Lane.")
    return staff, w, {staff: [("staff of 97 people", "97 people.", 0.97)]}


def test_what_it_read_is_asked_three_ways_before_it_is_said():
    """Can the page answer the question; does the sentence state the answer;
    does the sentence say the question and answer written as one statement."""
    staff, w, reads = _staff()
    b = ScriptedBelief(reads=reads)
    r = Wake(b, w, Present()).ask(staff)
    look = r.looked[0]
    assert r.resolved and r.grounds == "read"
    assert look["can"] == look["says"] == look["claim_says"] == 0.99 and look["together"] >= 0.9
    assert look["claim"] == f"{staff} 97 people."
    asked = [m[-1]["content"] for m in b.seen]
    can = [c for c in asked if "Can this question be answered" in c]
    stated = [c for c in asked if "Statement: " in c]
    assert len(can) == 1 and "Mill Lane" in can[0] and "Answer: " not in can[0]     # the whole page, no answer
    assert len(stated) == 1 and "Varley museum has a staff" in stated[0] and "Mill Lane" not in stated[0]


def test_one_firm_yes_is_not_enough():
    staff, w, reads = _staff()
    doubts = Wake(ScriptedBelief(reads=reads, claims={staff: 0.5}), w, Present()).ask(staff)
    look = doubts.looked[0]
    assert look["says"] == 0.99 and look["claim_says"] == 0.5 and look["together"] < 0.9
    assert not doubts.resolved and doubts.grounds == "none"
    cannot = ScriptedBelief(reads=reads, cans={staff: 0.3})
    r = Wake(cannot, w, Present()).ask(staff)
    assert not r.resolved and r.looked[0]["can"] == 0.3
    assert r.looked[0]["says"] is None          # it could not pass, so nothing more was asked
    assert not any("Statement: " in m[-1]["content"] for m in cannot.seen)


def test_asking_three_ways_can_be_turned_off():
    staff, w, reads = _staff()
    b = ScriptedBelief(reads=reads, claims={staff: 0.1}, cans={staff: 0.1})
    r = Wake(b, w, Present(), together=None).ask(staff)
    assert r.resolved and r.looked[0]["says"] == 0.99 and r.looked[0]["can"] is None


def test_for_study_every_number_is_taken_and_nothing_it_does_changes():
    staff, w, reads = _staff()
    unsure = {staff: [("staff of 97 people", "97 people.", 0.5)]}
    for script in (dict(reads=reads), dict(reads=reads, cans={staff: 0.3}),
                   dict(reads=reads, states={staff: 0.5}), dict(reads=unsure)):
        plain = Wake(ScriptedBelief(**script), w, Present()).ask(staff)
        studied = Wake(ScriptedBelief(**script), w, Present(), measure=True).ask(staff)
        assert (plain.resolved, plain.said, plain.grounds) == (studied.resolved, studied.said, studied.grounds)
        assert [x["stopped"] for x in plain.looked] == [x["stopped"] for x in studied.looked]
        assert all(x["together"] is not None for x in studied.looked)


def test_the_three_ways_can_be_measured_without_a_verdict():
    staff, w, reads = _staff()
    wake = Wake(ScriptedBelief(reads=reads, cans={staff: 0.3}), w, Present())
    page = w.passages[0]
    a = wake.angles(staff, "97 people.", page.source, "The Varley museum has a staff of 97 people.",
                    page.text, every=True)
    assert a["can"] == 0.3 and a["says"] == 0.99 and a["claim_says"] == 0.99
    assert abs(a["together"] - (0.3 + 0.99 + 0.99) / 3) < 1e-9 and not wake.passes(a)


# ---- 4: what a look taught it is folded in; the rest is not
def test_meeting_what_it_expected_keeps_nothing():
    b = belief(knows={PARIS: ("Paris", 0.6)},
               reads={PARIS: [("capital of France is Paris", "Paris", 0.98)]})
    w = World()
    w.add_text("almanac.txt", "The capital of France is Paris.")
    wake = Wake(b, w, Present())
    r = wake.ask(PARIS)
    assert r.resolved and len(r.looked) == 1 and r.events[0]["type"] == EXPECTED
    assert math.isclose(r.bits, math.log2(0.98 / 0.6)) and wake.present.lines == []


def test_a_right_guess_it_was_unsure_of_is_kept_once_read():
    who = "Who runs the ferry?"
    b = ScriptedBelief(knows={who: ("Ada Marsh", 0.05)},
                       reads={who: [("run by Ada Marsh", "Ada Marsh", 0.98)]})
    w = World()
    w.add_text("ferry.txt", "The ferry is run by Ada Marsh.")
    wake = Wake(b, w, Present())
    r = wake.ask(who)
    assert r.events[0]["type"] == KEPT and math.isclose(r.bits, math.log2(0.98 / 0.05))


def test_a_guess_that_was_never_settled_never_enters_the_present():
    w = World()
    w.add_text("market.txt", "The market opens at 7:00 on Saturdays.")
    wake = Wake(belief(), w, Present())
    r = wake.ask(Q)
    assert not r.resolved and wake.present.lines == []


# ---- the world changes
def test_when_the_world_says_otherwise_the_present_is_corrected():
    wake = met_the_ferry()
    wake.world.add_text("ferry.txt", "The ferry leaves at 9:40 from the east pier.")
    r = wake.ask(Q, now=2000.0)
    assert r.first == "8:05" and r.in_doubt                 # it expected what it held
    assert r.resolved and r.said == "9:40" and r.grounds == "read"
    assert r.events[0] == {"type": CHANGED, "q": Q, "was": "8:05", "a": "9:40",
                           "source": "ferry.txt"}
    assert wake.present.text() == f"- {Q} 9:40"
    looked_with = wake.belief.seen[1][0]["content"]         # the doubted line was set aside
    assert "8:05" not in looked_with


def test_the_same_fact_in_new_words_is_still_so():
    wake = met_the_ferry()
    wake.world.add_text("ferry.txt", "From the east pier the ferry leaves at 8:05 sharp.")
    r = wake.ask(Q, now=2000.0)
    e = r.events[0]
    assert r.resolved and r.said == "8:05" and r.in_doubt
    assert e["type"] == STILL_SO and e["was_in_doubt"] and not e["moved"]
    line = wake.present.lines[0]
    assert line.where == {"ferry.txt": wake.world.stamp("ferry.txt")} and line.met == 2000.0
    assert wake.ask(Q, now=3000.0).looked == []             # and it is trusted again


def test_when_one_place_drops_it_and_another_still_says_it_it_is_kept():
    wake = met_the_ferry()
    wake.world.add_text("register.txt", "Register entry: the ferry leaves at 8:05 daily.")
    wake.world.add_text("ferry.txt", "The ferry is painted green.")
    r = wake.ask(Q, now=2000.0)
    e = r.events[0]
    assert [x["source"] for x in r.looked] == ["ferry.txt", "register.txt"]
    assert r.resolved and r.said == "8:05" and e["type"] == STILL_SO and e["moved"]
    assert list(wake.present.lines[0].where) == ["register.txt"]


def test_when_the_world_no_longer_says_it_it_is_let_go_and_not_asserted():
    wake = met_the_ferry()
    wake.world.add_text("ferry.txt", "The ferry is painted green.")
    r = wake.ask(Q, now=2000.0)
    assert r.first == "8:05" and not r.resolved and r.grounds == "none"
    assert r.events[0]["type"] == LET_GO and wake.present.lines == []
    assert r.said != "8:05"


def test_when_the_file_is_gone_it_is_let_go():
    wake = met_the_ferry()
    wake.world.remove("ferry.txt")
    r = wake.ask(Q, now=2000.0)
    assert not r.resolved and r.events[0]["type"] == LET_GO and wake.present.lines == []


def test_an_unchanged_source_is_not_read_again():
    wake = met_the_ferry()
    wake.world.add_text("market.txt", "The market now opens at 6:30.")   # another file changed
    r = wake.ask(Q, now=2000.0)
    assert r.resolved and not r.in_doubt and r.looked == []


# ---- with a tare, the standard is a chance of being right
UNIT = {"keys": ["sure", "can", "says", "claim_says"], "together": True, "weights": [0.24], "start": -3.84}


def test_with_a_tare_a_reading_is_said_when_its_chance_is_the_standard_asked_for():
    r = Wake(belief(), world(), Present(), tare=UNIT).ask(Q)
    look = r.looked[0]
    # all four numbers were taken, and added as odds: 0.24 x (4.6 + 3 x 6.6) - 3.84 = about 2 bits
    assert all(look[k] is not None for k in ("can", "says", "claim_says"))
    assert math.isclose(look["chance"], 1 / (1 + 2 ** -look["bits"])) and 0.78 < look["chance"] < 0.83
    assert r.resolved and r.said == "8:05" and r.grounds == "read" and r.sure == look["chance"]
    assert [e["type"] for e in r.events] == [KEPT]


def test_with_a_tare_a_weak_check_lowers_the_chance_instead_of_stopping_it_outright():
    # the page is thought only half likely to hold an answer: 0 bits from that check
    b = belief(cans={Q: 0.5})
    r = Wake(b, world(), Present(), tare=UNIT).ask(Q)
    assert not r.resolved and r.looked[0]["stopped"] == "chance" and 0.5 < r.looked[0]["chance"] < 0.65
    easy = Wake(belief(cans={Q: 0.5}), world(), Present(), tare=UNIT).ask(Q, standard=0.55)
    assert easy.resolved and easy.said == "8:05"            # asked for less, it says so
    lines = Wake(belief(cans={Q: 0.5}), world(), Present()).ask(Q, standard=0.55)
    assert not lines.resolved                               # the hand-drawn lines stop it whatever is asked


def test_with_a_tare_nothing_is_said_at_a_standard_the_belief_cannot_reach():
    r = Wake(belief(), world(), Present(), tare=UNIT).ask(Q, standard=0.9)
    assert not r.resolved and all(x["stopped"] == "chance" for x in r.looked)
