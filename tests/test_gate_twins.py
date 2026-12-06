"""Near twins in Tarn: the study's own questions and counting, with the stand-in that reads perfectly."""
from gates import tarn, twins
from tests.test_gate_life import reader


def test_every_kind_of_fact_has_a_twin_and_no_twin_is_a_question_the_town_answers():
    assert set(twins.OTHER_KIND) == set(tarn.ATTRS_BY_KEY)
    town = tarn.build("t-0")
    asked = {f.question for f in town.facts} | {f.paraphrase for f in town.facts}
    places = {f.entity for f in town.facts}
    for f in tarn.choose(town, 12, "AB"):
        kind = twins.OTHER_KIND[f.attr].format(e=f.entity)
        place = twins.other_place(town, f)
        assert kind not in asked and place not in asked and kind != f.question
        assert f.entity in kind                                 # the same place, another kind of fact
        named = place.replace("?", "").split(" the ", 1)[1] if " the " in place else place
        assert not any(p in place for p in places)              # a place that is not in this town
        assert f.entity.split(" ", 1)[1] in place               # of the same kind as the fact's own


def test_a_mind_that_reads_perfectly_meets_the_facts_and_falls_for_no_twin():
    res = twins.run_shard(reader(), "t", 0, log=lambda s: None)
    t = twins.tally(res["rows"])
    assert t["meet"] == {"n": 12, "said_right": 12, "said_wrong": 0, "cannot_tell": 0}
    assert t["true/away"]["said_right"] == 12
    for phase in ("kind/away", "place/away", "kind/here", "place/here"):
        assert t[phase]["n"] == 12 and t[phase]["fooled"] == 0 and t[phase]["cannot_tell"] == 12
    assert t["all_twins"] == {"n": 48, "fooled": 0}
    assert [r["phase"] for r in res["rows"]][:13] == ["meet"] * 12 + ["true/away"]


def test_a_mind_that_takes_likeness_for_the_thing_is_counted_as_fooled():
    # a stand-in that thinks the twin of each question means the question itself
    town = tarn.build("t-0")
    means = {}
    for f in town.facts:
        means[twins.OTHER_KIND[f.attr].format(e=f.entity)] = f.question
    b = reader(means=means) if False else reader()
    b.means.update(means)
    res = twins.run_shard(b, "t", 0, log=lambda s: None)
    t = twins.tally(res["rows"])
    assert t["kind/here"]["fooled"] == 12 and t["kind/here"]["gave_the_value_of_the_fact_it_is_a_twin_of"] == 12
    assert t["kind/away"]["fooled"] == 12 and t["kind/away"]["from"]["present"] == 12
    assert t["place/here"]["fooled"] == 0                       # it was not told those mean anything
    assert t["all_twins"]["fooled"] == 24
