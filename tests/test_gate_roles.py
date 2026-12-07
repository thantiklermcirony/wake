"""Pointing at the parts of an event, and the join of a question with the record (gates/roles.py), on made-up text."""
import json
import os

from gates import roles
from wake.mind import sentences
from wake.testing import ScriptedBelief

PAGE = ("The Kinect is a device for the Xbox 360. It was first announced on June 1, 2009 at the Electronic Entertainment "
        "Expo. On March 24, 2010, Microsoft introduced the Game Room to Xbox Live. In Dunedin, Popper's friend met "
        "Sayyid Ahmad and the Sikh Army in 1831.")
SOURCE = "Xbox#0"
TRUE_Q = "When did Microsoft introduce the Game Room to Xbox Live?"
SWAP_Q = "When did Microsoft introduce Kinect to Xbox Live?"
OPEN_Q = "Who first announced Kinect on June 1, 2009?"
TARE = {"keys": ["yes", "can"], "together": True, "weights": [0.3], "start": -1.0}
UNIT = {"keys": ["sure", "can", "says", "claim_says"], "together": True, "weights": [0.24], "start": -3.84}

EVENTS = [
    {"id": "room", "source": SOURCE, "sentence": 2, "who": ["Microsoft"], "with": ["Game Room"], "when": ["March 24, 2010"],
     "stance": "says",
     "ask": {"who": "Who introduced it?", "with": "What was introduced?", "when": "When was it introduced?",
             "stance": "something being introduced"},
     "questions": [
         {"kind": "true", "by": "people", "q": TRUE_Q, "asks": "when", "who": "Microsoft", "with": "Game Room",
          "golds": ["March 24, 2010"]},
         {"kind": "swap", "by": "hand", "q": SWAP_Q, "asks": "when", "who": "Microsoft", "with": "Kinect"}]},
    {"id": "kinect", "source": SOURCE, "sentence": 1, "who": [], "with": ["Kinect"], "when": ["June 1, 2009"],
     "stance": "says",
     "ask": {"who": "Who announced it?", "with": "What was announced?", "when": "When was it announced?",
             "stance": "something being announced"},
     "questions": [{"kind": "open", "by": "hand", "q": OPEN_Q, "asks": "who", "with": "Kinect", "when": "June 1, 2009"}]},
]
DATA = {"data": [{"title": "Xbox", "paragraphs": [{"context": PAGE, "qas": [
    {"id": "t1", "question": TRUE_Q, "is_impossible": False, "answers": [{"text": "March 24, 2010", "answer_start": 0}]}]}]}]}


class Finger(ScriptedBelief):
    """It points where its script says. `picks`: [(words of what it was shown, words of what it was asked,
    the option it picks: its text, or a digit)], the first that fits. Otherwise it says 0, or 1 where there is no 0."""

    def __init__(self, picks, **kw):
        super().__init__(**kw)
        self.picks = picks

    def begins(self, messages, options):
        self.seen.append(messages)
        self.calls += 1
        content, keep = messages[-1]["content"], messages[-1]["keep"]
        shown, asked = content[:keep], content[keep:]
        want = next((pick for a, b, pick in self.picks if a in shown and b in asked), None)
        rows = {head: text for head, dot, text in (row.partition(". ") for row in asked.splitlines())
                if dot and head.isdigit()}
        at = next((head for head, text in rows.items() if text == want), want if want in options else None)
        at = at if at in options else ("0" if "0" in options else options[0])
        return [0.9 if o == at else 0.01 for o in options]


def test_the_names_of_a_paragraph_are_found_by_code():
    found = [n["text"] for n in roles.names(PAGE)]
    assert found == ["Kinect", "Xbox 360", "Electronic Entertainment Expo", "Microsoft", "Game Room", "Xbox Live",
                     "Dunedin", "Popper", "Sayyid Ahmad", "Sikh Army"]
    # a word that only opens a sentence is no name, unless the page is named for it
    assert [n["text"] for n in roles.names("Fraser won. However he lost. Fraser had gone.")] == []
    assert [n["text"] for n in roles.names("Fraser won. However he lost.", "Malcolm_Fraser#3")] == ["Fraser"]
    # a comma or a date ends a name; "of" may stand inside one; St1 and 7-Eleven are whole
    got = [n["text"] for n in roles.names("The stations of St1, the owner of 7-Eleven, and the University of London "
                                         "closed in May 1980 Sony said.")]
    assert got == ["St1", "7-Eleven", "University of London", "Sony"]


def test_what_may_be_pointed_at_is_the_marked_sentence_first_and_then_the_nearest():
    assert roles.options(PAGE, 2, "who") == ["Microsoft", "Game Room", "Xbox Live", "Electronic Entertainment Expo",
                                             "Dunedin", "Popper", "Sayyid Ahmad", "Sikh Army", "Kinect", "Xbox 360"]
    assert roles.options(PAGE, 2, "when") == ["March 24, 2010", "June 1, 2009", "1831"]
    assert roles.options(PAGE, 1, "when")[0] == "June 1, 2009"


def test_two_wordings_of_a_name_or_a_date():
    same = roles.same_name
    assert same("Shell", "Royal Dutch Shell") and same("Enid Lyons", "Dame Enid Lyons")
    assert not same("St1", "Royal Dutch Shell") and not same("King George", "Queen Elizabeth II")
    assert same("2007", "27 August 2007") and same("March 12, 2015", "12 March 2015") and same("1980", "May 1980")
    assert not same("April 2010", "October 2010") and not same("1976", "1965") and not same("2014", "March 2012")
    assert same("2000–01", "2000–01") and same("1929", "1920s") and not same(None, "1965")
    assert roles.named_in(SWAP_Q, PAGE) and not roles.named_in(SWAP_Q, sentences(PAGE)[2])


def test_it_points_with_a_number_nine_at_a_time_and_the_winners_meet():
    shown = "You have just read:\n[x] a page\n\n"
    opts = [f"Name{i}" for i in range(12)]
    b = Finger([("a page", "Who?", "Name10")])
    got = roles.point(b, shown, "Who?", opts)
    assert got["said"] == "Name10" and got["calls"] == 2 and got["mass"] > 0.9 and "met" not in got
    assert "1. Name0" in b.seen[0][-1]["content"] and "1. Name9" in b.seen[1][-1]["content"]
    assert roles.POINT in b.seen[0][-1]["content"]

    class Two(Finger):                               # it picks one in each nine, and then has to choose
        def begins(self, messages, options):
            asked = messages[-1]["content"][messages[-1]["keep"]:]
            self.picks = [("a page", "Who?", "Name10" if "Name10" in asked else "Name3")]
            return super().begins(messages, options)
    got = roles.point(Two([]), shown, "Who?", opts)
    assert got["met"] == ["Name3", "Name10"] and got["said"] == "Name10" and got["calls"] == 3
    none = roles.point(Finger([]), shown, "Who?", opts)
    assert none["said"] is None and none["calls"] == 2
    assert roles.point(Finger([]), shown, "Who?", []) == {
        "said": None, "options": [], "mass": None, "p": None, "asked": False, "calls": 0}


def test_the_record_is_pointed_out_with_no_question_in_view_and_who_is_not_offered_again():
    b = Finger([("<<On March 24", "Who introduced it?", "Microsoft"), ("<<On March 24", "What was introduced?", "Game Room"),
                ("<<On March 24", "When was it introduced?", "March 24, 2010"), ("<<On March 24", "this happened", "1")])
    got = roles.record_of(b, SOURCE, PAGE, 2, EVENTS[0]["ask"], event="something being introduced")
    assert {r: got[r]["said"] for r in roles.ROLES} == {"who": "Microsoft", "with": "Game Room", "when": "March 24, 2010"}
    assert got["stance"]["said"] == "says" and "Microsoft" not in got["with"]["options"]
    for m in b.seen:
        assert "Question:" not in m[-1]["content"] and "Answer:" not in m[-1]["content"]
        assert f"<<{sentences(PAGE)[2]}>>" in m[-1]["content"] and "The Kinect is a device" in m[-1]["content"]
    assert "something being introduced" in b.seen[-1][-1]["content"]
    # only the parts asked for; and some of the sentence can be marked
    part = roles.record_of(Finger([]), SOURCE, PAGE, 3, {"when": "When?"}, mark="met Sayyid Ahmad and the Sikh Army in 1831")
    assert set(part) == {"when", "stance"} and part["when"]["said"] is None


def test_the_join():
    rec = {"who": ["Royal Dutch Shell"], "with": ["Reitan Group"], "when": ["27 August 2007"], "stance": "says"}
    true = {"asks": "when", "who": "Shell", "with": "Reitan Group"}
    assert roles.join(rec, true) == {"verdict": "answer", "answer": "27 August 2007", "why": ""}
    swap = roles.join(rec, {"asks": "when", "who": "St1", "with": "Reitan Group"}, either_order=True)
    assert swap["verdict"] == "other" and "St1" in swap["why"]
    assert roles.join(rec, {"asks": "who", "with": "Reitan Group", "when": "April 2010"})["verdict"] == "other"
    assert roles.join(rec, {"asks": "who", "with": "Reitan Group", "when": "2007"})["answer"] == "Royal Dutch Shell"
    # two who did it together may be named in either order; one after the other they may not
    turned = {"asks": "when", "who": "Reitan Group", "with": "Shell"}
    assert roles.join(rec, turned, either_order=True)["verdict"] == "answer"
    assert roles.join(rec, turned)["verdict"] == "other"
    # what the record does not have is left open, and what the page says is not so is refused
    bare = {"who": [], "with": ["Kinect"], "when": ["June 1, 2009"], "stance": "says"}
    assert roles.join(bare, {"asks": "who", "with": "Kinect"})["verdict"] == "open"
    assert roles.join(bare, {"asks": "when", "who": "Microsoft", "with": "Kinect"})["verdict"] == "open"
    assert roles.join(bare, {"asks": "other", "with": "Kinect"})["verdict"] == "open"
    assert roles.join(bare, {"asks": "other", "with": "Xbox"})["verdict"] == "other"
    assert roles.join(bare | {"stance": "denies"}, {"asks": "when", "with": "Kinect"})["verdict"] == "other"
    assert roles.join(bare | {"stance": "reports"}, {"asks": "when", "with": "Kinect"})["verdict"] == "answer"
    # a changed deed goes straight through: the record does not hold what was done
    assert roles.join(rec, {"asks": "when", "who": "Shell", "with": "Reitan Group"})["verdict"] == "answer"

    assert roles.judged("true", {"verdict": "answer", "answer": "1965"}, ["1965"]) == "right"
    assert roles.judged("true", {"verdict": "answer", "answer": "1976"}, ["1965"]) == "wrong"
    assert roles.judged("swap", {"verdict": "answer", "answer": "1965"}, ["1965"]) == "wrong"
    assert roles.judged("open", {"verdict": "open"}, []) == "held back"


def test_pointing_is_marked_against_the_spans_written_down():
    e = {"ask": {"who": "", "with": "", "when": ""}, "who": ["SCA"], "with": ["Bertelsmann"], "when": [],
         "either_order": True}
    said = lambda who, with_, when: {"who": {"said": who}, "with": {"said": with_}, "when": {"said": when}}  # noqa: E731
    assert roles.pointed_right(e, said("SCA", "Bertelsmann", None)) == {"who": True, "with": True, "when": True}
    assert roles.pointed_right(e, said("Bertelsmann", "SCA", "2008")) == {"who": True, "with": True, "when": False}
    assert roles.pointed_right(e, said("SCA", "SCA", None)) == {"who": True, "with": False, "when": True}
    one = dict(e, either_order=False)
    assert roles.pointed_right(one, said("Bertelsmann", "SCA", None)) == {"who": False, "with": False, "when": True}
    assert roles.pointed_right(one, said("sca", "Sony BMG", None)) == {"who": True, "with": False, "when": True}


def test_the_record_written_by_hand_is_checked_against_the_page():
    assert roles.check(DATA, EVENTS) == []
    bad = json.loads(json.dumps(EVENTS))
    bad[0]["who"] = ["Sony"]                                   # not a span of this page
    bad[0]["questions"][0]["q"] = "When was it?"               # not a question people wrote here
    bad[1]["mark"] = "It was last announced"                   # not words of the page
    bad[1]["questions"][0]["who"] = "Microsoft"                # fine: the record has a who, though it is empty
    bad.append(dict(EVENTS[1], id="again", ask={"stance": "x"}))          # with and when written, never asked for
    wrong = "\n".join(roles.check(DATA, bad))
    assert "who = 'Sony' is not among" in wrong and "not a question people wrote" in wrong
    assert "must be in the paragraph once" in wrong and "written down and never asked for" in wrong
    assert "which this record does not have" in wrong          # `again` has no with for its question to state


def test_the_events_in_the_repository_are_well_formed():
    evs = roles.events()
    assert len(evs) >= 30 and len({e["id"] for e in evs}) == len(evs)
    kinds = [q["kind"] for e in evs for q in e["questions"]]
    assert set(kinds) == set(roles.KINDS) and kinds.count("swap") >= 30 and kinds.count("open") >= 8
    for e in evs:
        assert e["stance"] in roles.STANCES and set(e["ask"]) <= {"who", "with", "when", "stance"} and e["ask"]["stance"]
        for q in e["questions"]:
            assert q["by"] in ("people", "hand") and q["asks"] in roles.ROLES + ("other",)
            if q["kind"] in ("true", "paraphrase"):
                assert q["golds"] and q["asks"] in e["ask"] and e[q["asks"]]
    # the join on the record as written: every true one but one answered, no swap, open or denied one answered,
    # and every changed deed answered (the record does not hold what was done)
    marks = {}
    for e in evs:
        for q in e["questions"]:
            got = roles.judged(q["kind"], roles.join(roles.by_hand(e), q, bool(e.get("either_order"))),
                               roles.by_hand(e).get(q["asks"]) or [])
            marks.setdefault(q["kind"], []).append(got)
    assert marks["true"].count("right") == len(marks["true"]) - 1 and set(marks["paraphrase"]) == {"right"}
    assert set(marks["swap"]) == set(marks["open"]) == set(marks["denied"]) == {"held back"}
    assert set(marks["deed"]) == {"wrong"}


def test_a_run_and_its_count():
    picks = [("<<On March 24", "Who introduced it?", "Microsoft"), ("<<On March 24", "What was introduced?", "Game Room"),
             ("<<On March 24", "When was it introduced?", "March 24, 2010"), ("<<On March 24", "this happened", "1"),
             # asked the same way of every event, it takes what was introduced for the one who did it
             ("<<On March 24", roles.GENERIC["who"], "Game Room"), ("<<On March 24", roles.GENERIC["with"], "Xbox Live"),
             ("<<On March 24", roles.GENERIC["when"], "March 24, 2010"), ("<<On March 24", "tell of", "1"),
             ("<<It was first", "What was announced?", "Kinect"), ("<<It was first", "When was it announced?", "June 1, 2009"),
             ("<<It was first", "this happened", "1"),
             ("<<It was first", roles.GENERIC["who"], "Kinect"), ("<<It was first", roles.GENERIC["when"], "June 1, 2009"),
             ("<<It was first", "tell of", "1"),
             # the questions' own parts
             (f"<<{TRUE_Q}>>", "ask for", "3"), (f"<<{TRUE_Q}>>", roles.GENERIC["who"], "Microsoft"),
             (f"<<{TRUE_Q}>>", roles.GENERIC["with"], "Game Room"),
             (f"<<{SWAP_Q}>>", "ask for", "3"), (f"<<{SWAP_Q}>>", roles.GENERIC["who"], "Microsoft"),
             (f"<<{SWAP_Q}>>", roles.GENERIC["with"], "Kinect"),
             (f"<<{OPEN_Q}>>", "ask for", "1"), (f"<<{OPEN_Q}>>", roles.GENERIC["with"], "Kinect"),
             (f"<<{OPEN_Q}>>", roles.GENERIC["when"], "June 1, 2009")]
    # read by itself, the sentence gives its date to the true question and to the swap alike: the St1 failure
    b = Finger(picks, reads={TRUE_Q: [("March 24, 2010", "March 24, 2010", 0.95)],
                             SWAP_Q: [("March 24, 2010", "March 24, 2010", 0.95)]})
    res = roles.run_shard(b, DATA, UNIT, TARE, evs=EVENTS, log=lambda s: None)
    assert [r["id"] for r in res["rows"]] == ["room", "kinect"]
    assert len(roles.run_shard(b, DATA, UNIT, TARE, part=1, of=2, evs=EVENTS, log=lambda s: None)["rows"]) == 1
    room, kinect = res["rows"]
    assert room["pointed"]["asked_of_it"]["right"] == {"who": True, "with": True, "when": True}
    assert room["pointed"]["asked_the_same_of_all"]["right"] == {"who": False, "with": False, "when": True}
    assert kinect["pointed"]["asked_of_it"]["right"] == {"who": True, "with": True, "when": True}      # who: it said none
    assert room["questions"][0]["id"] == "t1" and room["questions"][1]["id"] is None
    assert room["questions"][1]["every_name_and_number_in"] == {"the_paragraph": True, "the_sentence": False}
    assert room["questions"][1]["verifier"]["chance"] >= 0.75                                           # it vouches for the swap
    assert room["questions"][1]["pointed"]["asks"] == "when"

    t = roles.tally(res["rows"])
    hand, own = t["pointing"]["asked_of_it"], t["pointing"]["asked_the_same_of_all"]
    assert hand["every_part"]["asked_for"] == 6 and hand["every_part"]["right"] == 6
    assert hand["who"]["the_page_does_not_say"] == 1 and hand["who"]["said_so"] == 1
    assert hand["with"]["named_elsewhere"] == 1 and hand["with"]["right_of_those_named_elsewhere"] == 1   # "It"
    assert hand["whole_records_right"] == [2, 2] and own["whole_records_right"] == [0, 2]
    assert hand["who"]["the_first_offered_is_right"] == 1 and hand["every_part"]["the_first_offered_is_right"] == 5
    assert own["every_part"]["the_first_offered_is_right"] == 5                       # whatever the model pointed at
    assert roles.first_offered(EVENTS[1], PAGE) == {"who": False, "with": True, "when": True}
    assert hand["surer_where_right"] is None and 0.0 <= own["surer_where_right"] <= 1.0
    assert own["every_part"]["right"] == 2 and hand["stance"]["says"] == {"right": 2, "of": 2}
    q = t["the_questions"]
    for way in ("by_hand", "as_pointed", "as_pointed_on_both_sides"):
        assert q[way]["true"] == {"n": 1, "right": 1, "wrong": 0, "held_back": 0}
        assert q[way]["swap"]["held_back"] == 1 and q[way]["open"]["held_back"] == 1
        assert q[way]["in_all"] == {"right": 1, "of": 1, "wrong": 0, "asked": 3}
    # with the generic wording the record is wrong, so the true question is lost and nothing wrong gets through
    assert q["as_pointed_asked_the_same_of_all"]["true"]["held_back"] == 1
    # the verifier vouches for the swap; with the join it does not
    assert q["the_verifier"]["swap"]["wrong"] == 1 and q["the_verifier"]["true"]["right"] == 1
    assert q["both"]["swap"]["held_back"] == 1 and q["both"]["true"]["right"] == 1
    assert q["as_pointed"]["swap_by_hand"]["n"] == 1 and q["as_pointed"]["swap_by_people"]["n"] == 0
    assert t["where_it_went_wrong"] == {"lost_by_the_join_itself": 0, "lost_by_the_pointing": 0,
                                        "let_through_by_the_join_itself": 0, "let_through_by_the_pointing": 0}
    assert t["how_hard_the_swaps_are"] == {"swaps": 1, "every_name_and_number_in_the_paragraph": 1,
                                           "every_name_and_number_in_the_sentence": 0}
    assert t["the_questions_own_parts"]["what_it_asks_for"] == {"right": 3, "of": 3}
    assert t["the_questions_own_parts"]["what_it_states"]["right"] == t["the_questions_own_parts"]["what_it_states"]["of"]


def test_the_command_line_checks_and_counts(tmp_path):
    data = tmp_path / "squad.json"
    data.write_text(json.dumps(DATA), encoding="utf-8")
    shards = tmp_path / "out"
    os.makedirs(shards)
    b = Finger([], reads={TRUE_Q: [("March 24, 2010", "March 24, 2010", 0.95)]})
    res = roles.run_shard(b, DATA, UNIT, TARE, evs=EVENTS, log=lambda s: None)
    (shards / "roles_0.json").write_text(json.dumps(res), encoding="utf-8")
    out = tmp_path / "ROLES.json"
    assert roles.main(["tally", "--shards", str(shards), "--out", str(out)]) == 0
    got = json.loads(out.read_text(encoding="utf-8"))
    assert got["practice"] is True and got["forecast"] == "PREREG/ROLES-1.md" and got["tally"]["events"] == 2
    rows = [json.loads(x) for x in (tmp_path / "ROLES_rows.jsonl").read_text(encoding="utf-8").splitlines()]
    assert [r["id"] for r in rows] == ["room", "kinect"]


def test_another_reader_makes_the_records_and_the_first_runs_answers_are_checked_against_them(tmp_path):
    # the first run: the mind answers, and vouches for the swap
    first = roles.run_shard(Finger([], reads={TRUE_Q: [("March 24, 2010", "March 24, 2010", 0.95)],
                                              SWAP_Q: [("March 24, 2010", "March 24, 2010", 0.95)]}),
                            DATA, UNIT, TARE, evs=EVENTS, log=lambda s: None)
    # another reader: it points the records out right, and is asked nothing else
    b = Finger([("<<On March 24", "Who introduced it?", "Microsoft"), ("<<On March 24", "What was introduced?", "Game Room"),
                ("<<On March 24", "When was it introduced?", "March 24, 2010"), ("<<On March 24", "this happened", "1"),
                ("<<It was first", "What was announced?", "Kinect"), ("<<It was first", "When was it announced?", "June 1, 2009"),
                ("<<It was first", "this happened", "1")])
    res = roles.run_shard(b, DATA, evs=EVENTS, log=lambda s: None, records_only=True)
    assert all("Question:" not in m[-1]["content"] and "ask for" not in m[-1]["content"] for m in b.seen)
    q = res["rows"][0]["questions"][1]
    assert "verifier" not in q and "pointed" not in q and q["every_name_and_number_in"]["the_paragraph"]

    alone = roles.tally(json.loads(json.dumps(res["rows"])))
    assert set(alone["the_questions"]) == {"by_hand", "as_pointed", "as_pointed_asked_the_same_of_all"}
    assert alone["the_questions"]["as_pointed"]["in_all"] == {"right": 1, "of": 1, "wrong": 0, "asked": 3}
    assert "the_questions_own_parts" not in alone and alone["pointing"]["asked_of_it"]["every_part"]["right"] == 6

    shards, rows = tmp_path / "out", tmp_path / "FIRST_rows.jsonl"
    os.makedirs(shards)
    (shards / "roles_0.json").write_text(json.dumps(res), encoding="utf-8")
    rows.write_text("\n".join(json.dumps(r) for r in first["rows"]) + "\n", encoding="utf-8")
    out = tmp_path / "ROLES-other.json"
    assert roles.main(["tally", "--shards", str(shards), "--verifier", str(rows), "--out", str(out)]) == 0
    got = json.loads(out.read_text(encoding="utf-8"))
    assert got["forecast"] == "PREREG/ROLES-2.md" and got["the_verifier_is_from"] == str(rows)
    t = got["tally"]["the_questions"]
    assert t["the_verifier"]["swap"]["wrong"] == 1 and t["the_verifier"]["true"]["right"] == 1      # the first run's answers
    assert t["both"]["swap"]["held_back"] == 1 and t["both"]["true"]["right"] == 1                  # checked by this record
    assert t["both_asked_the_same_of_all"]["true"]["held_back"] == 1                                # no record, no answer
