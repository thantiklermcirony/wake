"""The counting for PREREG/SECOND-1.md (gates/second.py), on rows made by hand."""
from gates import second, swap


def look(own=False, said="Tarn", chance=0.3, stopped="chance", can=0.9, second_=False, alone=None):
    out = {"own_page": True, "own_sentence": own, "said": said, "right": None, "chance": chance,
           "acted_on": chance, "stopped": stopped, "licensed": False, "can": can, "second": second_}
    if second_:
        out["read_its_sentence_alone"] = own if alone is None else alone
    return out


def town_row(q, kind, looks, resolved=False, right=None, at=2, tokens=1000, shard=0):
    return {"shard": shard, "q": q, "kind": kind, "at": at, "looks": looks, "resolved": resolved,
            "right": right, "grounds": "read" if resolved else "none",
            "tokens": {"tokens_in": tokens - 100, "tokens_out": 100}}


OFF = [
    # drawn to the town's name, then another page: the sentence that answers is never weighed
    town_row("q1", "reworded", [look(), look(said="x", can=0.1)]),
    # right at the first reading: the same in both
    town_row("q2", "value", [look(own=True, said="37", chance=0.9, stopped=None)], resolved=True, right=True, tokens=600),
    # weighed at its sentence under the line, and then right on the next page (the fact is stated twice)
    town_row("q3", "place", [look(own=True, chance=0.5, can=0.2), look(own=False, said="The Calder library", chance=0.8, stopped=None)],
             resolved=True, right=True),
    # a swapped question: not fooled
    town_row("q4", "swapped", [look(own=False), look(own=False, can=0.1)]),
    # the world had no second page for this one
    town_row("q5", "place", [look()], tokens=600),
]
ON = [
    town_row("q1", "reworded", [look(), look(own=True, said="The Calder library", chance=0.8, stopped=None, second_=True)],
             resolved=True, right=True, tokens=800),
    town_row("q2", "value", [look(own=True, said="37", chance=0.9, stopped=None)], resolved=True, right=True, tokens=600),
    # the question pointed at another sentence here, which was read in place of the page that had it right
    town_row("q3", "place", [look(own=True, chance=0.5, can=0.2), look(own=False, said="x", chance=0.2, second_=True)], tokens=800),
    # and at its sentence alone the swapped question fooled it
    town_row("q4", "swapped", [look(own=False), look(own=True, said="The Calder library", chance=0.8, stopped=None, second_=True)],
             resolved=True, right=None, tokens=800),
    town_row("q5", "place", [look(), look(own=True, said="The Calder library", chance=0.6, second_=True)], tokens=800),
]


def cases(rows):
    return [second.of_town(r) for r in rows]


def test_the_three_counts_are_kept_apart():
    off, on = second.counts(cases(OFF)), second.counts(cases(ON))
    assert (off["that_can_be_answered"], off["found_the_right_sentence"], off["gave_the_right_answer"],
            off["vouched_for_a_false_one"]) == (4, 2, 2, 0)
    assert (on["found_the_right_sentence"], on["gave_the_right_answer"], on["vouched_for_a_false_one"]) == (4, 2, 1)
    assert on["right_of_what_it_vouched_for"] == round(2 / 3, 3)
    assert off["readings_a_question"] == 1.6 and on["readings_a_question"] == 1.8


def test_side_by_side_says_what_was_gained_and_what_was_lost():
    side = second.paired(cases(OFF), cases(ON))
    assert side["the_first_reading_was_the_same"] == 1.0
    assert side["the_right_sentence"] == {"with_it_and_not_without": 2, "without_it_and_not_with": 0, "net": 2}
    assert side["the_right_answer"]["with_it_and_not_without"] == 1 and side["the_right_answer"]["without_it_and_not_with"] == 1
    assert side["the_right_answer"]["a_coin_would_do_this"] == 0.75
    assert side["a_false_one"]["net"] == 1


def test_the_sentences_read_alone_are_counted_by_what_came_of_them():
    alone = second.second_readings(cases(ON))
    can, cannot = alone["questions_that_can_be_answered"], alone["questions_that_cannot"]
    assert can["read_a_second_sentence"] == 3 and can["it_was_the_sentence_that_answers"] == 2
    assert can["vouched_for_there"] == 1 and can["and_right"] == 1 and can["and_wrong"] == 0
    assert can["first_reading_missed_it_and_the_second_was_at_it"] == 2 and can["of_those_vouched_for_and_right"] == 1
    assert cannot == {"questions": 1, "read_a_second_sentence": 1,
                      "it_was_the_sentence_the_question_was_built_on": 1, "vouched_for_there": 1}


def test_a_mind_that_stays_only_where_the_page_can_answer_is_counted_from_the_two():
    off, on = cases(OFF), cases(ON)
    gated = {c["id"]: c for c in second.where_the_page_can_answer(off, on)}
    # q3: the first reading said the page cannot answer (0.2), so it goes on to the next page and is right
    assert gated["0|q3"]["right"] and gated["0|q3"]["second"] is None
    # q1: it said the page can (0.9), so the second sentence is read and it is right
    assert gated["0|q1"]["right"] and gated["0|q1"]["second"]["vouched"]
    c = second.counts(list(gated.values()))
    assert c["gave_the_right_answer"] == 3 and c["vouched_for_a_false_one"] == 1


def test_one_reading_more_reads_the_sentence_and_then_the_next_page():
    off, on = cases(OFF), cases(ON)
    more = {c["id"]: c for c in second.one_reading_more(off, on)}
    assert more["0|q3"]["right"] and more["0|q3"]["readings"] == 3          # the sentence, then the page
    assert more["0|q1"]["right"] and more["0|q1"]["readings"] == 2          # vouched at the sentence
    assert more["0|q5"]["readings"] == 2                                    # there was no next page
    assert more["0|q3"]["tokens"] == 800 + 1000 - 600                       # less one first reading
    assert second.counts(list(more.values()))["gave_the_right_answer"] == 3


def test_where_both_made_as_many_readings_is_the_even_comparison():
    one = second.one_set(cases(OFF), cases(ON))
    even = one["where_both_made_as_many_readings"]
    assert even["as_it_is"]["questions"] == 4 and even["with_the_second_sentence"]["questions"] == 4    # not q5
    assert even["side_by_side"]["the_right_sentence"]["net"] == 1
    assert set(one["by_where_the_sentence_stands"]["as_it_is"]) == {"middle"}
    assert set(one["by_kind_of_question"]["with_the_second_sentence"]) == {"place", "reworded", "swapped", "value"}


def test_what_is_asked_of_it_on_real_pages():
    side = {"the_right_answer": {"net": 9, "a_coin_would_do_this": 0.03}, "a_false_one": {"net": 3}}
    assert second.asked_of_it({"side_by_side": side})["earns_a_frozen_run"]
    side["a_false_one"]["net"] = 4
    assert not second.asked_of_it({"side_by_side": side})["earns_a_frozen_run"]
    side = {"the_right_answer": {"net": 2, "a_coin_would_do_this": 0.4}, "a_false_one": {"net": 0}}
    assert not second.asked_of_it({"side_by_side": side})["earns_a_frozen_run"]


def test_a_real_page_is_counted_by_the_annotated_sentence():
    want = "The treaty was signed in 1648 at Osnabruck."
    row = {"id": "a1", "shard": 3, "impossible": False, "off_topic": False, "resolved": True, "right": True,
           "answer_sentence": want, "answer_sentence_at": [2, 3], "place_right": True,
           "tokens": {"tokens_in": 900, "tokens_out": 60},
           "looked": [{"sentence": "It ended the war.", "said": "the war", "chance": 0.2, "can": 0.8, "stopped": "chance"},
                      {"sentence": want, "read_alone": want, "second": True, "said": "1648", "chance": 0.9, "stopped": None}]}
    c = second.of_page(row)
    assert c["true"] and c["found"] and c["right"] and not c["false"] and c["where"] == "last"
    assert c["second"] == {"at_it": True, "chance": 0.9, "vouched": True} and c["group"] == "can be answered"
    # the same question asked again in another part, as one about another article, is another question
    again = second.of_page(dict(row, shard=5, impossible=True, off_topic=True))
    assert c["id"] != again["id"] and again["group"] == "about another article"
    trick = dict(row, id="t1", impossible=True, right=False, answer_sentence_at=[0, 3])
    t = second.of_page(trick)
    assert not t["true"] and t["false"] and not t["right"] and t["group"] == "a trick" and t["where"] == "first"


def test_a_town_of_five_sentences_puts_the_two_join_sentence_first_in_the_middle_and_last():
    from wake.mind import sentences
    seen = set()
    for turn in range(3):
        t = swap.town(f"a-town-{turn}", turn=turn)
        for c in t["cases"]:
            page = sentences(t["files"][c["source"]])
            assert len(page) == 5 and page[c["at"]] == c["sentence"]
            assert page[0].startswith("The ") or c["at"] == 0
            seen.add((c["form"], c["at"]))
    assert {at for _, at in seen} == {0, 2, 4} and len(seen) == 15            # every kind in every place
    # and the towns of the earlier studies are as they were: three sentences, the middle one its own
    old = swap.town("practice-swap-2-0")
    assert all(len(sentences(old["files"][c["source"]])) == 3 and c["at"] == 1 for c in old["cases"])


def test_stage_by_stage_follows_a_newly_found_sentence_to_where_it_stops():
    off = {"0|" + r["q"]: second.stages_of_town(dict(r, its_sentence=bool(r["resolved"]))) for r in OFF if r["kind"] in second.TRUE}
    on = {"0|" + r["q"]: second.stages_of_town(dict(r, its_sentence=bool(r["resolved"]))) for r in ON if r["kind"] in second.TRUE}
    # q5 as the rows above have it: found alone at 0.6, under the line, and that reading was right
    on["0|q5"]["read_right_there"] = True
    s = second.stage_by_stage(off, on)
    assert s["newly_found_with_it"]["n"] == 2 and s["found_only_without_it"]["n"] == 0        # q1 and q5
    assert s["newly_found_with_it"]["vouched_for_and_right"] == 1                             # q1
    assert s["where_the_newly_found_stopped"]["vouched_for_and_right"] == 1
    assert sum(s["where_the_newly_found_stopped"].values()) == 2
    assert s["in_all"]["found"] == {"as_it_is": 2, "with_it": 4, "with_it_and_not_without": 2, "without_it_and_not_with": 0}
    # q3 was vouched for and right on the next page without the setting, and not with it
    assert s["in_all"]["vouched_for_and_right"]["without_it_and_not_with"] == 1


def test_a_real_page_is_followed_by_the_strict_scorer_on_what_was_read_at_the_sentence():
    want = "The treaty was signed in 1648 at Osnabruck."
    base = {"id": "a1", "impossible": False, "golds": ["1648"], "answer_sentence": want, "right": False,
            "resolved": False, "place_right": False, "closest_right": True}
    read = dict(base, looked=[{"sentence": "It ended the war.", "said": "the war"},
                              {"sentence": want, "read_alone": want, "second": True, "said": "in 1648"}])
    st = second.stages_of_page(read)
    assert st == {"found": True, "read_right_there": True, "vouched_for_and_right": False,
                  "shown": True, "shown_with_a_right_reading": True}
    missed = dict(base, closest_right=False, looked=[{"sentence": "It ended the war.", "said": "1648"}])
    assert second.stages_of_page(missed)["found"] is False and second.stages_of_page(missed)["read_right_there"] is False
