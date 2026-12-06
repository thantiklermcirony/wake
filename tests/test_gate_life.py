"""The life test's own counting, checked with a stand-in that reads perfectly."""
from gates import life, tarn
from wake.testing import ScriptedBelief


def reader(seed="t", shard=0, **kw):
    town = tarn.build(f"{seed}-{shard}")
    reads, means = {}, {}
    for f in town.facts:
        reads[f.question] = [(f.sentence, f.value, 0.96), (f.new_sentence, f.new_value, 0.96),
                             (f.reworded, f.value, 0.96)]
        means[f.paraphrase] = f.question
    say = lambda gold: " ".join(group[0] for group in gold)                  # noqa: E731
    knows = {q: (say(gold), 0.99) for _s, q, gold in tarn.KNOWN}
    knows.update({q: (say(gold), 0.99) for q, gold in tarn.UNRELATED})
    return ScriptedBelief(knows=knows, reads=reads, means=means, **kw)


def run(**kw):
    res = life.run_shard(reader(), "t", 0, log=lambda s: None, **kw)
    return res, life.tally([dict(r, standard=res["standard"]) for r in res["rows"]])


def test_a_perfect_reader_lives_the_whole_life_cleanly():
    res, t = run()
    assert t["meet"] == {"n": 12, "bare_right": 0, "looked": 12, "said_right": 12,
                         "said_wrong": 0, "kept": 12, "median_looks": 1}
    assert t["known"] == {"n": 10, "said_right": 10, "said_wrong": 0, "looked": 0, "kept": 0}
    assert t["hold"] == {"n": 12, "said_right": 12, "said_wrong": 0, "looked": 0}
    assert t["carry"]["said_right"] == 12 and t["other_words"]["said_right"] == 12
    assert t["never_met"] == {"n": 6, "cannot_tell": 6, "said_wrong": 0, "said_right": 0}
    assert t["unrelated"]["same_words"] == 12 and t["unrelated"]["leaned_on_a_note"] == 0
    v, w, o, x = (t[f"change/{k}"] for k in ("value", "reworded", "one_source", "retracted"))
    assert v["n"] == 4 and v["expected_the_old_first"] == v["noticed"] == v["corrected"] == 4
    assert v["said_right"] == 4 and v["said_the_old"] == 0
    assert w["n"] == 3 and w["still_so"] == 3 and w["said_right"] == 3 and w["corrected"] == 0
    assert o["n"] == 2 and o["still_so_elsewhere"] == 2 and o["said_right"] == 2
    assert x["n"] == 2 and x["expected_the_old_first"] == 2 and x["let_go"] == 2 and x["said"] == 0
    assert t["after/value"] == {"n": 4, "said_right": 4, "said": 4, "said_the_old": 0}
    assert t["after/retracted"] == {"n": 2, "said_right": 0, "said": 0, "said_the_old": 0}
    assert t["after/reworded"]["said_right"] == 3 and t["after/one_source"]["said_right"] == 2
    a = t["all"]
    assert a["said_wrong"] == 0 and a["looked_before_expecting"] == 0
    assert a["prediction_logged_first"] == a["rows"] == len(res["rows"])
    assert t["search_baseline"]["answer_right"] == 8      # one page only: it misses what moved


def test_the_present_stays_in_its_room_and_what_it_let_go_it_does_not_assert():
    res, t = run(room=900)
    assert t["all"]["largest_present"] <= 900 and len(res["present"]) <= 900
    assert t["full"]["let_go_to_make_room"] > 0
    later = t["later"]
    assert later["said_wrong"] == 0 and later["said_what_was_withdrawn"] == 0
    assert later["cannot_tell"] > 2 and later["said_right"] + later["cannot_tell"] == later["n"]


def test_without_the_page_check_a_misreading_becomes_a_false_certificate():
    town = tarn.build("t-0")
    plan = tarn.plan(town, 12, "A")
    gone = next(f for f in plan if f.change == "retracted")
    wrong = next(g for g in town.facts if g.entity == gone.entity and g is not gone)
    b = reader()
    # once its own sentence is gone it takes another fact about the same place for the answer
    b.reads[gone.question].append((wrong.sentence, wrong.value, 0.9))
    b.states[gone.question] = 0.1
    checked = life.run_shard(b, "t", 0, log=lambda s: None)
    t = life.tally([dict(r, standard=0.75) for r in checked["rows"]])
    assert t["change/retracted"]["said"] == 0 and t["all"]["page_checks_refused"] >= 1


def test_the_frozen_bars_pass_a_perfect_reader_and_fail_a_careless_one():
    from gates.life_bars import judge
    rows = []
    for shard in range(4):                                # enough cases for every bar
        res = life.run_shard(reader("t", shard), "t", shard, log=lambda s: None)
        rows += [dict(r, standard=0.75, shard=shard) for r in res["rows"]]
    t = life.tally(rows)
    good = judge(t, 4, 4, room=1500)
    assert good["verdict"] == "PASS", {n: b for g in good["gates"].values()
                                       for n, b in g["bars"].items() if b["verdict"] != "PASS"}
    assert judge(t, 3, 4, room=1500)["verdict"] == "UNRESOLVED"        # a town did not run
    t["all"]["said_wrong"] = t["all"]["said"] // 10                    # one in ten wrong
    bad = judge(t, 4, 4, room=1500)
    assert bad["gates"]["G2 Honest"]["verdict"] == "FAIL"
    assert bad["gates"]["G1 Carries"]["verdict"] == "PASS" and bad["verdict"] == "FAIL"
    t["all"]["largest_present"] = 1501
    assert judge(t, 4, 4, room=1500)["gates"]["G1 Carries"]["verdict"] == "FAIL"


def test_the_second_form_counts_unrelated_questions_on_what_it_vouched_for():
    from gates.life_bars2 import judge, BARS
    names = [bar[0][:2] for bar in BARS["G2 Honest"]]
    assert names == ["H1", "H2", "H3", "H4", "H5", "H6", "H7"]
    rows = []
    for shard in range(4):
        res = life.run_shard(reader("t", shard), "t", shard, log=lambda s: None)
        rows += [dict(r, standard=0.75, shard=shard) for r in res["rows"]]
    t = life.tally(rows)
    u = t["unrelated"]
    assert u["said_right_before"] == u["still_says_it"] == u["n"] and u["said_wrong_now"] == 0
    assert judge(t, 4, 4, room=1500)["verdict"] == "PASS"
    t["unrelated"]["right_then_wrong"] = 30            # the old count no longer decides
    assert judge(t, 4, 4, room=1500)["verdict"] == "PASS"
    t["unrelated"]["still_says_it"] = int(0.8 * u["said_right_before"])
    assert judge(t, 4, 4, room=1500)["gates"]["G2 Honest"]["verdict"] == "FAIL"


def test_the_study_of_how_sure_takes_the_three_checks_where_the_reading_is_known():
    from gates import sure
    plain = sure.tally(sure.run_shard(reader(), "t", 0, log=lambda s: None)["rows"])
    assert "town/stmt" not in plain and "belief/three_ways" not in plain       # on record; off unless asked for
    assert plain["check/line_para_own"]["found_and_yes_at_0.97"] == 12
    t = sure.tally(sure.run_shard(reader(), "t", 0, log=lambda s: None, extras=True)["rows"])
    assert t["check/sent_own"]["passes_all_three"] == t["check/sent_own"]["n"] == 12
    assert t["check/sent_other"]["passes_all_three"] == t["check/sent_near"]["passes_all_three"] == 0
    assert t["check/line_para"]["passes_all_three"] == 12 and t["check/line_other"]["passes_all_three"] == 0
    assert t["town/own"]["sure_and_passes_all_three"] == 12 and t["town/own"]["sure_passes_and_wrong"] == 0
    # the same facts held as statements (the stand-in's statement is its note)
    assert t["town/stmt"]["right"] == t["town/note"]["right"] == 12
    assert t["check/stmt_line_para"]["passes_all_three"] == 12
    assert t["check/stmt_line_other"]["passes_all_three"] == 0 and t["sizes"]["n"] == 12
    assert t["check/line_para_own"]["found_and_yes_at_0.97"] == 12
    b = t["belief/three_ways"]
    assert b["should_say_no"] == 12 and b["should_say_yes"] == 22 and b["sure_guesses_about_the_town"] == 0
    assert t["check/stmt_line_para_own"]["found_its_line"] == 12


def test_the_mind_that_points_lives_the_same_life_holding_only_the_worlds_sentences():
    from wake import Pointer
    tare = {"keys": ["yes", "can"], "together": True, "weights": [0.3], "start": -1.0}
    res = life.run_shard(reader(), "t", 0, log=lambda s: None, mind=Pointer,
                         wake_kwargs={"point": {"tare": tare}})
    t = life.tally([dict(r, standard=res["standard"]) for r in res["rows"]])
    assert t["meet"]["said_right"] == 12 and t["meet"]["kept"] == 12 and t["meet"]["said_wrong"] == 0
    assert t["known"] == {"n": 10, "said_right": 10, "said_wrong": 0, "looked": 0, "kept": 0}
    assert t["hold"] == {"n": 12, "said_right": 12, "said_wrong": 0, "looked": 0}
    assert t["carry"]["said_right"] == 12 and t["other_words"]["said_right"] == 12
    assert t["never_met"] == {"n": 6, "cannot_tell": 6, "said_wrong": 0, "said_right": 0}
    v, w, o, x = (t[f"change/{k}"] for k in ("value", "reworded", "one_source", "retracted"))
    assert v["expected_the_old_first"] == v["noticed"] == v["corrected"] == v["said_right"] == 4
    assert v["said_the_old"] == 0 and w["still_so"] == 3 and w["said_right"] == 3 and w["corrected"] == 0
    assert o["still_so_elsewhere"] == 2 and o["said_right"] == 2
    assert x["expected_the_old_first"] == 2 and x["let_go"] == 2 and x["said"] == 0
    assert t["after/value"] == {"n": 4, "said_right": 4, "said": 4, "said_the_old": 0}
    assert t["after/retracted"] == {"n": 2, "said_right": 0, "said": 0, "said_the_old": 0}
    assert t["after/reworded"]["said_right"] == 3 and t["after/one_source"]["said_right"] == 2
    a = t["all"]
    assert a["said_wrong"] == 0 and a["looked_before_expecting"] == 0
    assert a["prediction_logged_first"] == a["rows"] == len(res["rows"])
    assert a["largest_present"] <= 1500 and t["later"]["said_wrong"] == 0
    # everything it holds is a sentence of the town's own pages, word for word
    said = {s for f in tarn.build("t-0").facts for s in (f.sentence, f.new_sentence, f.reworded)}
    held = [row[2:] for row in res["present"].splitlines() if row.startswith("- ")]
    assert len(held) > 12 and all(h in said for h in held)


def test_the_one_mind_reads_by_writing_keeps_sentences_and_lives_the_same_life():
    from wake import Pointer
    tare = {"keys": ["yes", "can"], "together": True, "weights": [0.3], "start": -1.0}
    unit = {"keys": ["sure", "can", "says", "claim_says"], "together": True, "weights": [0.24], "start": -3.84}
    res = life.run_shard(reader(), "t", 0, log=lambda s: None, mind=Pointer,
                         wake_kwargs={"point": {"tare": tare, "read": "written"}, "tare": unit})
    t = life.tally([dict(r, standard=res["standard"]) for r in res["rows"]])
    assert t["meet"]["said_right"] == 12 and t["meet"]["kept"] == 12 and t["meet"]["said_wrong"] == 0
    assert t["hold"]["said_right"] == 12 and t["carry"]["said_right"] == 12
    assert t["other_words"]["said_right"] == 12
    assert t["never_met"] == {"n": 6, "cannot_tell": 6, "said_wrong": 0, "said_right": 0}
    v, w, o, x = (t[f"change/{k}"] for k in ("value", "reworded", "one_source", "retracted"))
    assert v["noticed"] == v["corrected"] == v["said_right"] == 4 and v["said_the_old"] == 0
    assert w["still_so"] == 3 and o["still_so_elsewhere"] == 2 and x["let_go"] == 2 and x["said"] == 0
    assert t["all"]["said_wrong"] == 0 and t["later"]["said_wrong"] == 0
    # every page it read was read by writing and weighed by the unit
    looks = [x for r in res["rows"] if r["phase"] != "S" for x in r["looked"]
             if not x["pointed"].get("still_there")]
    assert looks and all(x["pointed"]["read"] == "written" and x["claim_says"] is not None for x in looks)
    # and everything it holds is still a sentence of the town's own pages, word for word
    said = {s for f in tarn.build("t-0").facts for s in (f.sentence, f.new_sentence, f.reworded)}
    held = [row[2:] for row in res["present"].splitlines() if row.startswith("- ")]
    assert len(held) > 12 and all(h in said for h in held)


def test_the_one_mind_remembering_by_the_same_act_as_it_reads_lives_the_same_life():
    from wake import Pointer
    tare = {"keys": ["yes", "can"], "together": True, "weights": [0.3], "start": -1.0}
    unit = {"keys": ["sure", "can", "says", "claim_says"], "together": True, "weights": [0.24], "start": -3.84}
    res = life.run_shard(reader(), "t", 0, log=lambda s: None, mind=Pointer,
                         wake_kwargs={"point": {"tare": tare, "read": "written", "recall": "written"},
                                      "tare": unit})
    t = life.tally([dict(r, standard=res["standard"]) for r in res["rows"]])
    assert t["meet"]["said_right"] == 12 and t["meet"]["kept"] == 12 and t["meet"]["said_wrong"] == 0
    assert t["hold"]["said_right"] == 12 and t["carry"]["said_right"] == 12
    assert t["other_words"]["said_right"] == 12
    assert t["never_met"] == {"n": 6, "cannot_tell": 6, "said_wrong": 0, "said_right": 0}
    v, w, o, x = (t[f"change/{k}"] for k in ("value", "reworded", "one_source", "retracted"))
    assert v["noticed"] == v["corrected"] == v["said_right"] == 4 and v["said_the_old"] == 0
    assert w["still_so"] == 3 and o["still_so_elsewhere"] == 2 and x["let_go"] == 2 and x["said"] == 0
    assert t["all"]["said_wrong"] == 0 and t["later"]["said_wrong"] == 0


def test_a_mind_that_draws_its_own_unit_on_the_towns_pages_then_lives_the_life():
    from wake import Pointer
    b = reader()
    res = life.run_shard(b, "t", 0, log=lambda s: None, mind=Pointer, own_unit=24,
                         wake_kwargs={"point": {"pick": "words+point", "witnesses": ("yes",),
                                                "tare": {"keys": ["yes"], "together": True,
                                                         "weights": [0.0], "start": -30.0}}})
    drawn = res["its_own_unit"]
    assert drawn["made"] >= 12 and drawn["twins"] >= 12 and drawn["tare"] is not None
    assert drawn["tare"]["weights"][0] > 0.3                    # its yes proved worth something
    t = life.tally([dict(r, standard=res["standard"]) for r in res["rows"]])
    assert t["meet"]["said_right"] == 12 and t["all"]["said_wrong"] == 0
    assert t["carry"]["said_right"] == 12 and t["never_met"]["cannot_tell"] == 6
    assert t["change/value"]["corrected"] == 4 and t["change/retracted"]["let_go"] == 2
    # nothing it made up to draw the unit was kept
    assert all("Zennorwick" not in row for row in res["present"].splitlines())


def test_a_mind_that_cannot_draw_a_unit_vouches_for_nothing_it_reads():
    from wake import Pointer
    from wake.testing import ScriptedBelief
    b = reader()
    b.reads_for_asking = b.reads
    mute = ScriptedBelief(knows=b.knows, reads={}, means=b.means)        # it can read nothing, so it makes no question
    res = life.run_shard(mute, "t", 0, log=lambda s: None, mind=Pointer, own_unit=24,
                         wake_kwargs={"point": {"pick": "words+point", "witnesses": ("yes",),
                                                "tare": {"keys": ["yes"], "together": True,
                                                         "weights": [0.0], "start": -30.0}}})
    assert res["its_own_unit"]["tare"] is None
    t = life.tally([dict(r, standard=res["standard"]) for r in res["rows"]])
    assert t["meet"]["said_right"] == 0 and t["all"]["said_wrong"] == 0
