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
    assert r.resolved and b.calls == 1 and r.set_aside == 0


def test_what_it_merely_believes_can_be_asked_for_grounds_too():
    guess = {Q: ("9:00", 0.8)}
    unsure = Wake(ScriptedBelief(knows=guess, owns={Q: 0.1}), None, Present(), knows=0.9).ask(Q)
    assert unsure.knows == 0.1 and not unsure.resolved and unsure.grounds == "none"
    knows = Wake(ScriptedBelief(knows=guess, owns={Q: 0.99}), None, Present(), knows=0.9).ask(Q)
    assert knows.resolved and knows.grounds == "belief"
    unasked = Wake(ScriptedBelief(knows=guess, owns={Q: 0.1}), None, Present()).ask(Q)
    assert unasked.knows is None and unasked.resolved        # off unless asked for


def test_the_present_never_outgrows_its_room():
    w, knows, reads = World(), {}, {}
    for i in range(12):
        q = f"What is the code of locker {i}?"
        w.add_text(f"locker{i}.txt", f"Locker {i} has the code {7000 + i}.")
        knows[q] = ("0000", 0.5 ** (i + 2))                 # later ones surprise more
        reads[q] = [(f"code {7000 + i}", str(7000 + i), 0.96)]
    wake = Wake(ScriptedBelief(knows=knows, reads=reads), w, Present(room=200))
    let_go = []
    for i in range(12):
        r = wake.ask(f"What is the code of locker {i}?", now=1000.0)
        assert r.present_size <= 200
        let_go += [e["a"] for e in r.events if e["type"] == LET_GO]
    held = [x.a for x in wake.present.lines]
    assert held and set(held) | set(let_go) == {str(7000 + i) for i in range(12)}
    assert max(map(int, let_go)) < min(map(int, held))      # the least surprising went first


# ---- grounds: being sure is not the same as having grounds
THEATRE = "Who manages the theatre?"
BOATHOUSE = "Who manages the boathouse?"


def holding_the_boathouse(world=None, **kw):
    present = Present()
    present.keep(BOATHOUSE, "Ada Marsh", "boathouse.txt", "s1", bits=14.0, now=1000.0)
    b = ScriptedBelief(borrows={THEATRE: BOATHOUSE},
                       reads={THEATRE: [("theatre is managed by Ivo Lind", "Ivo Lind", 0.96)]})
    return Wake(b, world, present, **kw)


def test_a_note_about_something_else_is_set_aside_and_it_says_it_cannot_tell():
    wake = holding_the_boathouse()
    r = wake.ask(THEATRE)
    assert (r.first, r.first_sure) == ("Ada Marsh", 0.97)        # sure, and wrong
    assert r.note_checks[0]["q"] == BOATHOUSE and r.note_checks[0]["says"] == 0.05
    assert r.set_aside == 1 and r.leaned is None
    assert not r.resolved and r.said == "I don't know" and r.grounds == "none"
    assert len(wake.present.lines) == 1                          # set aside for this question only


def test_without_that_check_it_says_the_wrong_name_as_known():
    r = holding_the_boathouse(grounded=False).ask(THEATRE)
    assert r.resolved and r.said == "Ada Marsh" and r.grounds == "present"


def test_set_aside_then_it_looks_and_reads_the_right_page():
    w = World()
    w.add_text("theatre.txt", "The theatre is managed by Ivo Lind.")
    wake = holding_the_boathouse(w)
    r = wake.ask(THEATRE)
    assert r.set_aside == 1 and r.resolved and r.said == "Ivo Lind" and r.grounds == "read"
    assert [x.a for x in wake.present.lines] == ["Ada Marsh", "Ivo Lind"]


def test_what_it_reads_is_read_with_nothing_else_in_view():
    w = World()
    w.add_text("theatre.txt", "The theatre is managed by Ivo Lind.")
    wake = holding_the_boathouse(w)
    wake.ask(THEATRE)
    reading = [m for m in wake.belief.seen if READ in m[-1]["content"]]
    assert reading and all(NOTES not in m[0]["content"] for m in reading)


def test_the_same_value_by_chance_does_not_stop_it_saying_what_it_knows():
    spider = "How many legs does a spider have?"
    present = Present()
    present.keep("How many people work at the mill?", "8", "mill.txt", "s2", bits=9.0, now=1000.0)
    wake = Wake(ScriptedBelief(knows={spider: ("8", 0.99)}), None, present)
    r = wake.ask(spider)
    assert r.set_aside == 1 and r.resolved and r.said == "8" and r.grounds == "belief"
    assert wake.present.lines[0].used == 0


def test_a_line_asked_in_other_words_is_checked_and_holds():
    other = "At what time does the ferry go?"
    wake = met_the_ferry()
    wake.belief.means[other] = Q
    r = Wake(wake.belief, None, wake.present).ask(other)
    assert r.note_checks[0]["says"] == 0.99 and r.leaned == Q and r.set_aside == 0
    assert r.resolved and r.grounds == "present"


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
