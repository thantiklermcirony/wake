import json

from wake.present import Present, DAY

MET = [("The ferry was moved to 8:05 in March.", "notice.txt")]


def test_keeps_only_a_large_enough_surprise(tmp_path):
    p = Present(str(tmp_path / "present.jsonl"), keep_bits=3.0)
    assert p.consider("When is the ferry?", "At 7:40.", MET, bits=1.2, now=0.0) is None
    assert p.items == []
    item = p.consider("When is the ferry?", "At 7:40.", MET, bits=5.5, now=0.0)
    assert item is not None and len(p.items) == 1
    assert item.expected == "At 7:40."
    assert item.met[0] == {"quote": MET[0][0], "source": "notice.txt"}


def test_nothing_is_kept_without_a_verified_quote():
    p = Present(keep_bits=3.0)
    assert p.consider("q", "e", [], bits=20.0, now=0.0) is None


def test_met_again_refreshes_instead_of_duplicating():
    p = Present(keep_bits=3.0)
    first = p.consider("When is the ferry?", "At 7:40.", MET, bits=5.0, now=0.0)
    again = p.consider("Ferry time?", "At 8:05.", MET, bits=0.1, now=10 * DAY)
    assert again is first
    assert len(p.items) == 1 and first.hits == 2 and first.last == 10 * DAY


def test_kept_items_fade_unless_met_again():
    p = Present(keep_bits=3.0, half_life_days=30.0, floor_bits=0.5)
    it = p.consider("q", "e", MET, bits=4.0, now=0.0)
    assert abs(p.strength(it, now=30 * DAY) - 2.0) < 1e-9
    assert p.fade(now=60 * DAY) == 0           # 1.0 bit left, above the floor
    assert p.fade(now=120 * DAY) == 1          # 0.25 bits left, gone
    assert p.items == []


def test_budget_drops_the_weakest():
    p = Present(keep_bits=1.0, max_items=2)
    p.consider("q1", "e", [("alpha beta gamma delta", "a")], bits=2.0, now=0.0)
    p.consider("q2", "e", [("epsilon zeta eta theta", "b")], bits=9.0, now=0.0)
    p.consider("q3", "e", [("iota kappa lambda mu", "c")], bits=5.0, now=0.0)
    assert sorted(it.bits for it in p.items) == [5.0, 9.0]


def test_the_file_is_plain_readable_lines(tmp_path):
    path = tmp_path / "present.jsonl"
    p = Present(str(path), keep_bits=3.0)
    p.consider("When is the ferry?", "At 7:40.", MET, bits=5.0, now=0.0)
    lines = path.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 1
    row = json.loads(lines[0])
    assert row["met"][0]["quote"] == MET[0][0] and row["expected"] == "At 7:40."
    assert len(Present(str(path)).items) == 1  # and it loads back


def test_search_and_forget():
    p = Present(keep_bits=1.0)
    it = p.consider("When is the ferry?", "At 7:40.", MET, bits=5.0, now=0.0)
    p.consider("Who runs the mill?", "Nobody.", [("The mill is now a library.", "m")], bits=4.0, now=0.0)
    assert p.search("ferry time", k=1, now=0.0)[0] is it
    assert p.search("zebra", now=0.0) == []
    assert p.forget(it.id) is True and len(p.items) == 1


def test_a_new_question_that_meets_it_again_becomes_a_way_to_recall_it():
    p = Present(keep_bits=3.0)
    it = p.consider("When is the ferry?", "At 7:40.", MET, bits=5.0, now=0.0)
    assert p.search("first boat of the day", now=0.0) == []
    p.consider("What time is the first boat of the day?", "At 8:05.", MET, bits=0.0, now=1.0)
    assert it.extra["cues"] == ["What time is the first boat of the day?"]
    assert p.search("first boat of the day", now=1.0) == [it]
    p.consider("What time is the first boat of the day?", "At 8:05.", MET, bits=0.0, now=2.0)
    assert len(it.extra["cues"]) == 1                 # the same question is not added twice


def test_common_words_do_not_associate():
    p = Present(keep_bits=1.0)
    p.consider("When is the ferry?", "At 7:40.", MET, bits=5.0, now=0.0)
    assert p.search("What is the capital of France?", now=0.0) == []


def test_closest_association_comes_first_whatever_its_strength():
    p = Present(keep_bits=1.0)
    weak = p.consider("Who runs the Calder library?", "e",
                      [("The Calder library is run by Maud Trevelyan.", "a")], bits=4.0, now=0.0)
    p.consider("Who runs the Wren museum?", "e",
               [("The Wren museum is run by Ivo Lindqvist.", "b")], bits=40.0, now=0.0)
    assert p.search("Who runs the Calder library?", k=1, now=0.0) == [weak]


def test_find_keep_and_refresh_are_separate_steps():
    p = Present(keep_bits=3.0)
    assert p.find(MET) is None
    assert p.keep("q", "e", MET, bits=2.9, now=0.0) is None
    it = p.keep("q", "e", MET, bits=3.0, now=0.0)
    assert p.find(MET) is it
    assert p.find([("the ferry was moved to 8:05 in march", "elsewhere")]) is it   # same words
    assert p.refresh(it, "q", bits=0.0, now=5.0).hits == 2 and it.bits == 3.0
