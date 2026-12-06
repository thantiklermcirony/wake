"""A unit of its own, drawn where the mind stands: tested with a stand-in that makes its own questions."""
from tests.test_gate_own import DATA, Maker
from wake import World
from wake.odds import chance, real
from wake.unit import choose, draw, own_unit, question_in


def world(articles=3):
    w = World()
    for a in DATA["data"][:articles]:
        for i, p in enumerate(a["paragraphs"]):
            w.add_text(f"{a['title']}#{i}", p["context"])
    return w


def test_sentences_are_chosen_evenly_over_the_pages_and_the_same_way_each_time():
    w = world()
    a, b = choose(w, 18, "s"), choose(w, 18, "s")
    assert a == b and len(a) == 18 and len({p.id for p, _ in a}) == 18          # one a page: there are 18 pages
    more = choose(w, 30, "s")
    per = {}
    for p, _ in more:
        per[p.id] = per.get(p.id, 0) + 1
    assert len(more) == 30 and max(per.values()) <= 2
    assert all(len(s.split()) >= 6 for _, s in more)
    assert choose(w, 18, "another") != a


def test_one_unit_is_drawn_from_right_and_wrong_looks():
    firm = [({"yes": 0.99}, True)] * 30 + [({"yes": 0.99}, False)] * 10
    weak = [({"yes": 0.2}, False)] * 58 + [({"yes": 0.2}, True)] * 2
    t = draw(firm + weak, ("yes",))
    assert t["keys"] == ["yes"] and t["together"] and t["looks"] == 100 and t["right"] == 32
    assert abs(chance(real({"yes": 0.99}, t)) - 0.75) < 0.01          # its yes is worth what it was right
    assert abs(chance(real({"yes": 0.2}, t)) - 2 / 60) < 0.01
    assert draw(firm[:10], ("yes",)) is None                           # too few to draw anything from
    assert draw([({"yes": 0.9}, True)] * 40, ("yes",)) is None         # nothing wrong to weigh it against


def test_the_mind_draws_its_own_unit_from_questions_and_near_twins_it_makes():
    b = Maker()
    got = own_unit(b, world(), "words", ("yes",), n=18, seed="s")
    assert got["made"] == 18 and got["twins"] == 18 and got["looks"] > 60 and got["right"] >= 12
    t = got["tare"]
    assert t is not None and t["keys"] == ["yes"] and t["weights"][0] > 0
    # the stand-in says yes at 0.97 to right places and to its own near twins alike, so the
    # unit it draws makes that yes worth what it was right, which is well short of sure
    assert 0.2 < chance(real({"yes": 0.97}, t)) < 0.8
    assert chance(real({"yes": 0.04}, t)) < 0.05
    # and what that means with no guess about what will be asked: its own two rates
    at = got["at_each_standard"]["0.75"]
    assert set(at) == {"right place", "its near twin", "its page gone", "another sentence or page"}
    assert at["right place"].endswith(f"of {got['right']}") and at["its near twin"].split(" of ")[1] != "0"
    # the stand-in cannot tell its near twins from the real thing, so at 3 in 4 it vouches for neither
    assert at["right place"].startswith("0 of") and at["its near twin"].startswith("0 of")


def test_a_belief_that_writes_no_question_draws_no_unit():
    class Mute(Maker):
        def expect(self, messages, max_tokens=24, others=True):
            from wake.belief import Said
            return Said(text="I would rather not.", tokens=[])
    got = own_unit(Mute(), world(), "words", ("yes",), n=12, seed="s")
    assert got["made"] == 0 and got["tare"] is None and got["looks"] == 0


def test_the_question_is_found_in_whatever_was_written_around_it():
    assert question_in("This passage answers the question:\n**What are the seasonal rhythms of reindeer?**") == \
        "What are the seasonal rhythms of reindeer?"
    assert question_in("No question here.") == ""


def test_a_twin_is_counted_only_on_the_page_its_question_came_from():
    b = Maker()
    got = own_unit(b, world(), "words", ("yes",), n=18, seed="s")
    for it in got["what_it_made"]:
        made_on = {x["source"] for x in it["here"] if x["right"]}
        for x in it.get("twin_seen", []):
            assert not x["right"]
            # every twin look is on the page the question was made from (when that page was looked at)
            assert not made_on or x["source"] in made_on
