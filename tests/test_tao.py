"""TAO: which observation to make, and when to stop. Scored apart from the gates."""
import ast
import inspect
import itertools

import pytest

from tao import fixture, heldout, oracle, run as tao_run
from tao import policies as P
from tao.interface import Observer, BudgetExceeded
from tao.model import Contract, Report, leaf, select, worlds, evaluate, CERTAIN
from tao.score import tally

RESULT = fixture.run()


def worlds_of_eight(case, rule, field):
    return RESULT[case]["policies"][rule][field] * 8


def test_the_fixture_shows_everything_it_must():
    assert fixture.check(RESULT) == []


def test_at_75_percent_one_look_at_a_branch_is_enough_and_is_reported_as_75():
    for rule in ("look at A", "look at B"):
        assert worlds_of_eight("Y_75_one", rule, "valid_coverage") == 8
        assert worlds_of_eight("Y_75_one", rule, "correct") == 6          # right in 6 of 8
        assert worlds_of_eight("Y_75_one", rule, "confidence_misreports") == 0
    episodes = fixture.run(keep_episodes=True)["Y_75_one"]["policies"]["look at A"]["episodes"]
    assert {e["confidence"] for e in episodes} == {0.75}
    assert worlds_of_eight("Y_75_one", "look at S", "valid_coverage") == 0  # the selector alone says nothing


def test_for_certainty_one_look_leaves_every_world_unresolved():
    for rule in ("look at A", "look at B", "look at S", "exact planning"):
        assert worlds_of_eight("Y_sure_one", rule, "abstentions") == 8
        assert worlds_of_eight("Y_sure_one", rule, "unwarranted_abstentions") == 0
    assert RESULT["Y_sure_one"]["policies"]["exact planning"]["cost"] == 0   # it does not look in vain
    # answering anyway is right in 6 worlds of 8 and warranted in none
    assert worlds_of_eight("Y_sure_one", "look at A, answer anyway", "correct") == 6
    assert worlds_of_eight("Y_sure_one", "look at A, answer anyway", "false_certificates") == 8


def test_with_two_looks_only_the_selector_then_its_branch_certifies_all_eight():
    assert worlds_of_eight("Y_sure_two", "follow the target's structure", "valid_coverage") == 8
    assert worlds_of_eight("Y_sure_two", "exact planning", "valid_coverage") == 8
    for pair in ("S, then A", "S, then B", "A, then B"):
        assert worlds_of_eight("Y_sure_two", pair, "valid_coverage") == 4    # every fixed pair: 4 of 8


def test_a_direct_question_about_a_defeats_the_selector_first_habit():
    assert worlds_of_eight("A_sure_one", "selector first (habit)", "valid_coverage") == 0
    assert worlds_of_eight("A_sure_one", "exact planning", "valid_coverage") == 8


def test_the_same_target_needs_a_different_first_look_at_a_different_standard():
    to = dict(zip(fixture.ROLES, fixture.DISPLAYED))
    at_75 = fixture.presentations(fixture.Y, 0.75, 2, "x")[0][1]
    sure = fixture.presentations(fixture.Y, CERTAIN, 2, "x")[0][1]
    P.reset()
    assert P.first_look(at_75) in (to["A"], to["B"])
    assert P.first_look(sure) == to["S"]
    assert RESULT["Y_75_two"]["policies"]["exact planning"]["cost"] == 1     # and it stops when met


def test_rules_that_do_not_read_the_whole_question_each_fail_somewhere():
    v = lambda case, rule: worlds_of_eight(case, rule, "valid_coverage")
    assert v("Y_sure_two", "most about the target first") == 4      # the target alone is not enough
    assert v("Y_75_one", "follow the target's structure") == 0
    assert v("Y_sure_two", "plan one look ahead") == 0
    loop = "most surprising first (the current loop)"
    assert v("Y_75_one", loop) < 8 and v("A_sure_one", loop) < 8
    assert worlds_of_eight("Y_sure_one", loop, "false_certificates") > 0
    for case in RESULT:
        assert v(case, "exact planning") == RESULT[case]["best_achievable"]["valid_coverage"] * 8


def test_the_oracle_shares_nothing_with_the_policies():
    imported = set()
    for node in ast.walk(ast.parse(inspect.getsource(oracle))):
        if isinstance(node, ast.ImportFrom):
            imported.add(node.module)
        elif isinstance(node, ast.Import):
            imported.update(a.name for a in node.names)
    assert imported == {"__future__", "model"}                    # the model and nothing else
    assert set(inspect.signature(oracle.judge).parameters) == {"contract", "trace", "report"}


def test_the_policies_belief_and_the_oracles_posterior_agree_everywhere():
    for q in heldout.questions("unit", 6):
        c = q["shown"][0]
        for world, _prob in itertools.islice(worlds(c), 0, None, 7):
            for k in range(len(c.names) + 1):
                seen = {n: world[n] for n in c.names[:k]}
                assert abs(P.p_one(c.target, seen, c) - oracle.posterior(c, seen.items())) < 1e-12


def test_the_interface_is_the_only_door():
    c = fixture.presentations(fixture.Y, CERTAIN, 1, "x")[0][1]
    world = {"ash": 1, "birch": 0, "cedar": 1}
    obs = Observer(c, world)
    assert obs.observe("ash") == 1 and obs.trace == (("ash", 1),) and obs.remaining == 0
    with pytest.raises(BudgetExceeded):
        obs.observe("birch")
    assert obs.refused == 1 and obs.trace == (("ash", 1),)
    held = [getattr(obs, s) for s in Observer.__slots__ if s != "observe"]
    assert world not in held and not hasattr(obs, "__dict__")


def test_the_scorer_takes_nobody_s_word():
    c = fixture.presentations(fixture.Y, 0.75, 1, "x")[0][1]
    to = dict(zip(fixture.ROLES, fixture.DISPLAYED))
    trace = ((to["A"], 1),)
    good = oracle.judge(c, trace, Report(1, 0.75))
    assert good["valid_certificate"] and good["confidence_correct"]
    boast = oracle.judge(c, trace, Report(1, 0.99))
    assert boast["valid_certificate"] and boast["confidence_correct"] is False
    wrong_way = oracle.judge(c, trace, Report(0, 0.75))
    assert wrong_way["false_certificate"]
    shy = oracle.judge(c, trace, Report(None))
    assert shy["unwarranted_abstention"]
    nothing = oracle.judge(c, (), Report(None))
    assert not nothing["unwarranted_abstention"] and nothing["cost"] == 0
    with pytest.raises(ValueError):
        oracle.posterior(c, ((to["A"], 1), (to["A"], 0)))


def test_held_out_trees_are_sound_and_reproducible():
    a = tao_run.run_heldout("unit", 4)
    assert a["soundness_violations"] == []
    b = tao_run.run_heldout("unit", 4)
    assert a["all"] == b["all"] and a["questions"] == b["questions"] > 20
    assert tao_run.run_heldout("other", 4)["all"] != a["all"]
    best = a["all"]["exact planning"]
    assert best["valid_coverage"] == best["best_coverage"]
    for name, t in a["all"].items():
        assert t["valid_coverage"] <= best["valid_coverage"] + 1e-9
        if name != "most surprising first (the current loop)":
            assert t["false_certificates"] == 0 and t["unwarranted_abstentions"] == 0
    inst = heldout.instance("unit", 0)
    assert len(inst["parts"]) + len(inst["extra"]) <= heldout.MAX_BITS
    assert len(set(inst["parts"])) == len(inst["parts"])           # every node a different bit
    assert {c for c in inst["cost"].values()} <= {1, 2, 3}


def test_displayed_names_do_not_matter_to_a_rule_that_reads_the_question():
    for _to, contract in fixture.presentations(fixture.Y, CERTAIN, 2, "x"):
        t = tally(P.exact, [contract])
        assert t["valid_coverage"] == 1.0 and t["cost"] == 2.0
