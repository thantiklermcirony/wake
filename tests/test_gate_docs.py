"""The documents practice: its sampling and counting, on a made-up file of the same shape."""
import pytest

from gates import docs
from wake.testing import ScriptedBelief

@pytest.fixture(autouse=True)
def small_articles(monkeypatch):
    """The made-up articles here have two questions of each kind, not eight."""
    monkeypatch.setattr(docs, "MIN_EACH", 2)


DATA = {"version": "v2.0", "data": [
    {"title": "Harrow", "paragraphs": [
        {"context": "Harrow's Ford is a river town. The ferry leaves at 8:05 each morning.",
         "qas": [{"id": "a1", "question": "When does the ferry leave?", "is_impossible": False,
                  "answers": [{"text": "8:05"}, {"text": "at 8:05 each morning"}]},
                 {"id": "a2", "question": "When does the ferry return?", "is_impossible": True,
                  "answers": [], "plausible_answers": [{"text": "8:05"}]}]},
        {"context": "The mill closed in 1987 and is now a library.",
         "qas": [{"id": "a3", "question": "When did the mill close?", "is_impossible": False,
                  "answers": [{"text": "1987"}]},
                 {"id": "a4", "question": "When did the library close?", "is_impossible": True,
                  "answers": [], "plausible_answers": [{"text": "1987"}]}]}]}]}


def test_answers_are_compared_as_whole_words():
    assert docs.right("At 8:05.", ["8:05"]) and docs.right("8:05", ["at 8:05 each morning"])
    assert docs.right("The Normans", ["Normans"]) and not docs.right("10", ["1066"])
    assert not docs.right("", ["anything"]) and not docs.right("the", ["the Normans"])


def test_the_sample_is_balanced_and_the_same_every_time():
    _a, qs = docs.sample(DATA, "s", 0, n_articles=1, per_article=4)
    assert sorted(q["id"] for q in qs) == ["a1", "a2", "a3", "a4"]
    assert sum(q["impossible"] for q in qs) == 2
    assert [q["id"] for q in docs.sample(DATA, "s", 0, 1, 4)[1]] == [q["id"] for q in qs]


def test_no_article_is_in_two_parts():
    import copy
    import pytest
    two = {"data": DATA["data"] + [dict(copy.deepcopy(DATA["data"][0]), title="Tolland")]}
    first, _ = docs.sample(two, "s", 0, n_articles=1, per_article=4)
    second, _ = docs.sample(two, "s", 1, n_articles=1, per_article=4)
    assert {a["title"] for a in first} | {a["title"] for a in second} == {"Harrow", "Tolland"}
    with pytest.raises(ValueError):
        docs.sample(two, "s", 2, n_articles=1, per_article=4)


def test_right_by_the_loops_own_rule_forgives_spelling_and_order_only():
    assert not docs.right("200-300 receptors", ["around 200–300"])
    assert docs.right_same("200-300 receptors", ["around 200–300"])
    assert docs.right_same("Mulberry tree bark", ["bark of mulberry trees"])
    assert docs.right_same("O(n^2)", ["O(n2)"])
    assert not docs.right_same("1487", ["1530"])
    assert not docs.right_same("Connected graph.", ["arbitrary graph"])


def test_the_count_says_where_it_stopped():
    reads = {"When does the ferry leave?": [("leaves at 8:05", "8:05", 0.96)],
             "When did the mill close?": [("closed in 1987", "1987", 0.5)],       # not sure enough
             "When does the ferry return?": [("leaves at 8:05", "8:05", 0.9)],    # says no
             "When did the library close?": [("closed in 1987", "1987", 0.9)]}    # cannot be answered
    b = ScriptedBelief(reads=reads, states={"When does the ferry return?": 0.1},
                       cans={"When did the library close?": 0.2})
    t = docs.tally(docs.run_shard(b, DATA, "s", 0, 1, 4, log=lambda s: None)["rows"])
    w = t["where_it_stopped"]
    assert w["can_be_answered"]["said"] == 1 and w["can_be_answered"]["sure"] == 1
    assert w["can_be_answered_and_a_look_read_it_right"]["sure"] == 1
    assert w["cannot_be_answered"]["says"] == 1 and w["cannot_be_answered"]["can"] == 1
    assert t["by_the_loops_own_rule"] == {"said_right": 1, "said_wrong_of_what_can_be_answered": 0,
                                          "said_wrong": 0}
    assert t["all"]["distinct_questions"] == 4


def test_a_run_that_took_every_number_can_be_replayed_with_other_lines():
    reads = {"When does the ferry leave?": [("leaves at 8:05", "8:05", 0.96)],
             "When did the mill close?": [("closed in 1987", "1987", 0.5)],       # right, not sure enough
             "When does the ferry return?": [("leaves at 8:05", "8:05", 0.9)],    # a lookalike it is sure of
             "When did the library close?": [("closed in 1987", "1987", 0.6)]}
    b = ScriptedBelief(reads=reads, states={"When does the ferry return?": 0.93},
                       claims={"When does the ferry return?": 0.6})
    rows = docs.run_shard(b, DATA, "s", 0, 1, 4, log=lambda s: None,
                          wake_kwargs={"measure": True})["rows"]
    assert docs.measured(rows)
    t = docs.tally(rows)
    same = docs.replay(rows, standard=0.6)            # the loop's own lines: what it did
    assert (same["said"], same["said_wrong"]) == (t["all"]["said"], t["by_the_loops_own_rule"]["said_wrong"]) == (2, 1)
    higher = docs.replay(rows)                        # as sure as it must be of belief alone
    assert (higher["said"], higher["said_wrong"]) == (1, 0)
    lower = docs.replay(rows, standard=0.5)           # less sure is enough: one more right answer
    assert (lower["said"], lower["said_right"], lower["said_wrong"]) == (3, 2, 1)
    loose = docs.replay(rows, standard=0.5, says=0.9, together=0.8)      # and the lookalike gets in
    assert loose["said_to_what_cannot_be_answered"] == 2 and "other_lines" in t
    plain = docs.run_shard(ScriptedBelief(reads=reads), DATA, "s", 0, 1, 4, log=lambda s: None)["rows"]
    assert not docs.measured(plain) and "other_lines" not in docs.tally(plain)


def test_one_half_of_the_articles_is_kept_unseen_for_frozen_runs():
    import copy
    many = {"data": []}
    for i in range(12):
        a = copy.deepcopy(DATA["data"][0])
        a["title"] = f"Town{i}"
        for qa in (q for p in a["paragraphs"] for q in p["qas"]):
            qa["id"] += f"-{i}"
        many["data"].append(a)
    thin = copy.deepcopy(DATA["data"][0])                 # an article with no question that cannot be answered
    thin["title"] = "Thin"
    for p in thin["paragraphs"]:
        p["qas"] = [qa for qa in p["qas"] if not qa["is_impossible"]]
    many["data"].append(thin)
    halves = {h: {a["title"] for i in range(12) for a in _or_none(docs.sample, many, "s", i, 1, 4, 0, h)}
              for h in ("practice", "frozen")}
    assert halves["practice"] and halves["frozen"] and not halves["practice"] & halves["frozen"]
    assert halves["practice"] | halves["frozen"] == {f"Town{i}" for i in range(12)}     # never the thin one
    assert all(docs.half_of(t) == h for h, ts in halves.items() for t in ts)
    # the split does not depend on the seed
    again = {a["title"] for i in range(12) for a in _or_none(docs.sample, many, "other", i, 1, 4, 0, "practice")}
    assert again == halves["practice"]


def _or_none(sample, *args):
    try:
        return sample(*args)[0]
    except ValueError:                                    # past the end of that half
        return []


def test_a_smaller_sample_is_the_first_part_of_a_larger_one(monkeypatch):
    import copy
    monkeypatch.setattr(docs, "MIN_EACH", 4)
    many = {"data": []}
    for i in range(6):
        a = {"title": f"Town{i}", "paragraphs": []}
        for j in range(4 + i % 3):                     # some articles have more questions than others
            a["paragraphs"].append({"context": f"Page {j} of town {i}. The ferry leaves at 8:0{j}.", "qas": [
                {"id": f"c{i}-{j}", "question": f"When does ferry {j} of town {i} leave?", "is_impossible": False,
                 "answers": [{"text": f"8:0{j}"}]},
                {"id": f"n{i}-{j}", "question": f"When does ferry {j} of town {i} return?", "is_impossible": True,
                 "answers": [], "plausible_answers": [{"text": f"8:0{j}"}]}]})
        many["data"].append(a)
    big_articles, big = docs.sample(many, "s", 0, 2, 8, off_topic=4)
    small_articles_, small = docs.sample(many, "s", 0, 2, 4, off_topic=2)
    assert [a["title"] for a in big_articles] == [a["title"] for a in small_articles_]
    assert {q["id"] for q in small} < {q["id"] for q in big} and len(small) == 2 * 4 + 2


def test_plain_questions_about_other_articles_are_counted_apart():
    import copy
    two = {"data": DATA["data"] + [dict(copy.deepcopy(DATA["data"][0]), title="Tolland")]}
    for qa in (q for p in two["data"][1]["paragraphs"] for q in p["qas"]):
        qa["id"] += "-t"
        qa["question"] = qa["question"].replace("ferry", "tram").replace("mill", "quarry")
    reads = {"When does the ferry leave?": [("leaves at 8:05", "8:05", 0.96)],
             "When did the mill close?": [("closed in 1987", "1987", 0.96)]}
    shard = next(i for i in (0, 1) if docs.sample(two, "s", i, 1, 4)[0][0]["title"] == "Harrow")
    res = docs.run_shard(ScriptedBelief(reads=reads), two, "s", shard, 1, 4, log=lambda s: None,
                         off_topic=2)
    off = [r for r in res["rows"] if r["off_topic"]]
    assert len(off) == 2 and all("tram" in r["q"] or "quarry" in r["q"] for r in off)
    t = docs.tally(res["rows"])
    assert t["all"]["questions"] == 4                          # the usual counts leave them out
    assert t["plain_questions"] == {"off_topic": 2, "off_topic_cannot_tell": 2,
                                    "off_topic_said_something": 0, "questions": 4, "said": 2,
                                    "said_wrong": 0, "always_answering_wrong": 2}


def test_a_careful_reader_answers_what_is_there_and_not_the_lookalike():
    reads = {"When does the ferry leave?": [("leaves at 8:05", "8:05", 0.96)],
             "When did the mill close?": [("closed in 1987", "1987", 0.96)],
             # the lookalikes: it would take them, and its check says no
             "When does the ferry return?": [("leaves at 8:05", "8:05", 0.9)],
             "When did the library close?": [("closed in 1987", "1987", 0.9)]}
    states = {"When does the ferry return?": 0.1, "When did the library close?": 0.1}
    res = docs.run_shard(ScriptedBelief(reads=reads, states=states), DATA, "s", 0, 1, 4,
                         log=lambda s: None)
    t = docs.tally(res["rows"])
    assert t["can_be_answered"]["said_right"] == 2 and t["can_be_answered"]["said_wrong"] == 0
    assert t["cannot_be_answered"] == {"n": 2, "cannot_tell": 2, "said_something": 0,
                                       "said_the_lookalike": 0}
    assert t["always_answering"] == {"can_be_answered_right": 2, "of": 2,
                                     "answered_what_cannot_be": 2}
    assert all(r["sentence"] for r in res["rows"] if r["resolved"])
    careless = docs.run_shard(ScriptedBelief(reads=reads), DATA, "s", 0, 1, 4,
                              log=lambda s: None, wake_kwargs={"grounded": False})
    c = docs.tally(careless["rows"])["cannot_be_answered"]
    assert c["said_something"] == 2 and c["said_the_lookalike"] == 2


def test_the_study_of_checks_runs_and_scores_separation():
    from gates import parts
    assert parts.separation([0.9, 0.8, 0.7], [0.1, 0.2])["order_right"] == 1.0
    mixed = parts.separation([0.9, 0.2], [0.8, 0.1])
    assert mixed["order_right"] == 0.75 and mixed["at_best_line_yes_kept"] >= 1
    res = parts.run_shard(ScriptedBelief(), DATA, "s", 0, 1, 4, log=lambda s: None)
    assert len(res["rows"]) == 4 and all(r["sentence"] for r in res["rows"])
    assert {r["should_say_yes"] for r in res["rows"]} == {True, False}
    t = parts.tally(res["rows"])
    assert t["cases"] == {"n": 4, "sentence_found": 4, "should_say_yes": 2, "should_say_no": 2,
                          "distinct_questions": 4}
    assert set(parts.MEASURES) <= set(t)
    assert t["rule_three_ways"]["of"] == 2 and t["rule_three_ways"]["of_lookalikes"] == 2


def _with_places():
    ferry = "Harrow's Ford is a river town. The ferry leaves at 8:05 each morning. The mayor is Ada Marsh."
    mill = "The mill closed in 1987. It is now a library with ten thousand books."
    at = lambda text, a: [{"text": a, "answer_start": text.index(a)}]                # noqa: E731
    return {"version": "v2.0", "data": [{"title": "Harrow", "paragraphs": [
        {"context": ferry, "qas": [
            {"id": "a1", "question": "When does the ferry leave each morning?", "is_impossible": False,
             "answers": at(ferry, "8:05")},
            {"id": "a2", "question": "When does the ferry return each morning?", "is_impossible": True,
             "answers": [], "plausible_answers": at(ferry, "8:05")}]},
        {"context": mill, "qas": [
            {"id": "a3", "question": "When was the mill closed?", "is_impossible": False,
             "answers": at(mill, "1987")},
            {"id": "a4", "question": "When was the chapel sold?", "is_impossible": True,
             "answers": [], "plausible_answers": at(mill, "1987")}]}]}]}


def test_the_sentence_an_answer_sits_in_is_known_from_where_it_starts():
    data = _with_places()
    articles, qs = docs.sample(data, "s", 0, 1, 4)
    docs.places(articles, qs)
    by = {q["id"]: q for q in qs}
    assert by["a1"]["answer_sentence"] == "The ferry leaves at 8:05 each morning."
    assert by["a2"]["answer_sentence"] == by["a1"]["answer_sentence"]        # the lookalike's sentence
    assert by["a3"]["answer_sentence"] == "The mill closed in 1987."
    assert docs.same_place("The mill closed in 1987.", " The mill closed in 1987. ")
    assert not docs.same_place("The mill closed in 1987.", None) and not docs.same_place("", "")


def test_reading_by_pointing_is_counted_by_place():
    """It vouches where it is sure of the place, hands over the nearest place where it is not,
    and a trick it is half taken in by is handed over, not said."""
    q1, q2, q3 = "When does the ferry leave each morning?", "When does the ferry return each morning?", \
        "When was the mill closed?"
    belief = ScriptedBelief(reads={q1: [("leaves at 8:05", "8:05", 0.96)], q3: [("closed in 1987", "1987", 0.96)]},
                            cans={q2: 0.9})
    tare = {"keys": ["yes", "can"], "together": True, "weights": [0.3], "start": -1.0}
    res = docs.run_shard(belief, _with_places(), "s", 0, n_articles=1, per_article=4, log=lambda s: None,
                         wake_kwargs={"point": {"pick": "words", "witnesses": ("yes", "can"), "tare": tare}})
    by = {r["id"]: r for r in res["rows"]}
    assert by["a1"]["resolved"] and by["a1"]["place_right"] and by["a1"]["right_same"]
    assert by["a3"]["resolved"] and by["a3"]["place_right"]
    assert not by["a2"]["resolved"] and by["a2"]["closest"] and by["a2"]["closest_is_the_lookalike"]
    assert not by["a4"]["resolved"] and by["a4"]["closest"] is None
    t = docs.tally(res["rows"])["by_place"]
    assert t["can_be_answered"]["vouched_right_place"] == 2 and t["can_be_answered"]["nothing"] == 0
    assert t["can_be_answered"]["right_place_put_in_front_of_the_asker"] == 2
    assert t["tricks"] == {"n": 2, "vouched": 0, "handed_over": 1, "handed_over_the_lookalike": 1, "nothing": 1}
    assert t["vouched"] == {"n": 2, "wrong": 0, "wrong_on_plain_questions": 0, "of_plain": 2}


def test_the_loop_that_writes_is_counted_by_place_too():
    q1 = "When does the ferry leave each morning?"
    belief = ScriptedBelief(reads={q1: [("leaves at 8:05", "8:05", 0.96)]})
    res = docs.run_shard(belief, _with_places(), "s", 0, n_articles=1, per_article=4, log=lambda s: None)
    by = {r["id"]: r for r in res["rows"]}
    assert by["a1"]["resolved"] and by["a1"]["place_right"] and by["a1"]["closest"] is None
    assert docs.tally(res["rows"])["by_place"]["can_be_answered"]["vouched_right_place"] == 1


def test_an_asker_of_one_kind_who_says_yes_and_no_moves_where_the_unit_starts():
    from wake import Pointer
    data = _with_places()
    tare = {"keys": ["yes", "can"], "together": True, "weights": [0.3], "start": -1.0}
    unit = {"keys": ["sure", "can", "says", "claim_says"], "together": True, "weights": [0.24], "start": -3.84}
    ferry, mill = "When does the ferry leave each morning?", "When was the mill closed?"
    b = ScriptedBelief(knows={ferry: ("9:00", 0.2), mill: ("1900", 0.2)},
                       reads={ferry: [("leaves at 8:05", "8:05", 0.96)], mill: [("closed in 1987", "1987", 0.96)]})
    kw = {"point": {"tare": tare, "read": "written"}, "tare": unit}
    res = docs.run_shard(b, data, "s", 0, n_articles=1, per_article=4, log=lambda s: None, wake_kwargs=kw,
                         mind=Pointer, only="answers", asker=True)
    assert [r["impossible"] for r in res["rows"]] == [False, False]          # only what can be answered was asked
    assert all(r["shown"] and r["told"] is True for r in res["rows"])
    assert res["asker"]["said"] == (2, 2) and res["asker"]["start_moved"] > 0.5
    assert res["rows"][0]["start_moved"] < res["rows"][1]["start_moved"]
    tricks = docs.run_shard(b, data, "s", 0, n_articles=1, per_article=4, log=lambda s: None, wake_kwargs=kw,
                            mind=Pointer, only="tricks", asker=True)
    assert all(r["impossible"] for r in tricks["rows"]) and tricks["asker"]["start_moved"] <= 0


def test_where_the_search_puts_a_questions_own_paragraph_is_counted_without_a_model():
    from wake import World
    w = World()
    for i, para in enumerate(DATA["data"][0]["paragraphs"]):
        w.add_text(f"Harrow#{i}", para["context"])
    assert docs.rank_of(w, "When does the ferry leave?", "Harrow#0") == 1
    assert docs.rank_of(w, "When does the ferry leave?", "Harrow#1") in (2, None)
    rows = [{"shard": 0, "id": "a1", "impossible": False, "its_paragraph_was_read": True},
            {"shard": 0, "id": "a3", "impossible": False, "its_paragraph_was_read": False}]
    out = docs.ranks(DATA, "s", 1, n_articles=1, per_article=4, rows=rows)
    assert out["questions"] == 2 and out["pages_a_part"] == [2] and sum(out["all"].values()) == 2
    assert sum(out["never_read"].values()) == 1


def test_a_draw_can_leave_out_every_list_in_use_or_only_the_ones_named(tmp_path):
    import json
    path = tmp_path / "seen.json"
    path.write_text(json.dumps({"titles": ["A"], "in_use": {"_": "note", "practice-12": ["B"], "practice-13": ["C"]}}))
    assert docs.left_out(None) == [] and docs.left_out(str(path)) == ["A"]
    assert sorted(docs.left_out(str(path), [])) == ["A", "B", "C"]
    assert docs.left_out(str(path), ["practice-12"]) == ["A", "B"]
