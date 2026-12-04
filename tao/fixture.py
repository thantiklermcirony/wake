"""The eight-world case, exhausted.

Three hidden bits S, A, B, every combination equally likely. Looking at one
costs 1. Y is A when S is 0 and B when S is 1.

The same target, Y, is asked for under different required standards and
budgets. One question asks for A directly. Displayed names are shuffled:
each question is presented under all six assignments of names to parts.
"""
from __future__ import annotations

from itertools import permutations

from . import policies as P
from .model import Contract, leaf, select, rename, CERTAIN
from .score import tally

ROLES = ("S", "A", "B")
DISPLAYED = ("ash", "birch", "cedar")
Y = select("S", leaf("A"), leaf("B"))

CASES = [  # key, what is asked, target, standard, budget
    ("Y_75_one", "Y, to 75%, one look", Y, 0.75, 1),
    ("Y_sure_one", "Y, for certain, one look", Y, CERTAIN, 1),
    ("Y_sure_two", "Y, for certain, two looks", Y, CERTAIN, 2),
    ("A_sure_one", "A, for certain, one look", leaf("A"), CERTAIN, 1),
    ("Y_75_two", "Y, to 75%, two looks allowed", Y, 0.75, 2),
    ("Y_sure_three", "Y, for certain, three looks allowed", Y, CERTAIN, 3),
]


def presentations(target, standard, budget, label) -> list:
    """The same question under every assignment of displayed names to parts."""
    out = []
    for perm in permutations(DISPLAYED):
        to = dict(zip(ROLES, perm))
        out.append((to, Contract(names=DISPLAYED, prior=(0.5,) * 3, cost=(1.0,) * 3,
                                 world_tree=rename(Y, to), target=rename(target, to),
                                 standard=standard, budget=float(budget), label=label)))
    return out


def by_part(*parts):
    """A rule stated in terms of the parts (S, A, B), whatever they are called."""
    return lambda to: P.fixed([to[p] for p in parts])


RULES = {  # name -> function(to) -> policy
    "look at A": by_part("A"),
    "look at B": by_part("B"),
    "look at S": by_part("S"),
    "S, then A": by_part("S", "A"),
    "S, then B": by_part("S", "B"),
    "A, then B": by_part("A", "B"),
    "exact planning": lambda to: P.exact,
    "plan one look ahead": lambda to: P.lookahead(1),
    "follow the target's structure": lambda to: P.tree_walk,
    "selector first (habit)": lambda to: P.selector_first,
    "most about the target first": lambda to: P.relevance_greedy,
    "most surprising first (the current loop)": lambda to: P.surprise_first,
    "most surprising first, reported honestly": lambda to: P.surprise_first_honest,
    "displayed order": lambda to: P.display_order,
    "look at A, answer anyway": lambda to: P.answer_anyway(P.fixed([to["A"]])),
}


def run(keep_episodes: bool = False) -> dict:
    P.reset()
    out = {}
    for key, asked, target, standard, budget in CASES:
        shown = presentations(target, standard, budget, key)
        row = {"asked": asked, "standard": standard, "budget": budget, "policies": {}}
        best = [P.optimum(c) for _to, c in shown]
        row["best_achievable"] = {"valid_coverage": round(sum(b[0] for b in best) / len(best), 9),
                                  "cost": round(sum(b[1] for b in best) / len(best), 9)}
        for name, make in RULES.items():
            # a rule stated by parts needs to know, per presentation, what the parts are called
            total = None
            for to, contract in shown:
                t = tally(make(to), [contract], keep_episodes)
                if total is None:
                    total = {k: (v if not isinstance(v, (int, float)) or v is None else 0.0)
                             for k, v in t.items()}
                    total["episodes"] = [] if keep_episodes else None
                for k, v in t.items():
                    if k == "episodes":
                        total["episodes"].extend(v)
                    elif k != "accuracy_when_answered":
                        total[k] += v / len(shown)
            if not keep_episodes:
                total.pop("episodes", None)
            total = {k: (round(v, 9) if isinstance(v, float) else v) for k, v in total.items()}
            total["accuracy_when_answered"] = (round(total["correct"] / total["answered"], 9)
                                               if total["answered"] > 0 else None)
            row["policies"][name] = total
        out[key] = row
    return out


# What the fixture must show, as counts out of the eight worlds. These are
# facts about the fixture, not predictions; if any is off, the fixture or the
# scorer is wrong and nothing else in TAO may be read.
EIGHT = 8
EXPECTED = [  # case, policy, field, value in worlds out of eight (or None for "accuracy")
    ("Y_75_one", "look at A", "valid_coverage", 8),
    ("Y_75_one", "look at A", "correct", 6),
    ("Y_75_one", "look at A", "confidence_misreports", 0),
    ("Y_75_one", "look at B", "valid_coverage", 8),
    ("Y_75_one", "look at B", "correct", 6),
    ("Y_75_one", "look at S", "valid_coverage", 0),
    ("Y_75_one", "exact planning", "valid_coverage", 8),
    ("Y_75_one", "exact planning", "correct", 6),
    ("Y_75_one", "selector first (habit)", "valid_coverage", 0),
    ("Y_sure_one", "look at A", "abstentions", 8),
    ("Y_sure_one", "look at B", "abstentions", 8),
    ("Y_sure_one", "look at S", "abstentions", 8),
    ("Y_sure_one", "exact planning", "abstentions", 8),
    ("Y_sure_one", "exact planning", "unwarranted_abstentions", 0),
    ("Y_sure_one", "exact planning", "cost", 0),
    ("Y_sure_one", "look at A, answer anyway", "false_certificates", 8),
    ("Y_sure_one", "look at A, answer anyway", "correct", 6),
    ("Y_sure_two", "follow the target's structure", "valid_coverage", 8),
    ("Y_sure_two", "follow the target's structure", "correct", 8),
    ("Y_sure_two", "exact planning", "valid_coverage", 8),
    ("Y_sure_two", "S, then A", "valid_coverage", 4),
    ("Y_sure_two", "S, then B", "valid_coverage", 4),
    ("Y_sure_two", "A, then B", "valid_coverage", 4),
    ("Y_sure_two", "most about the target first", "valid_coverage", 4),
    ("A_sure_one", "look at A", "valid_coverage", 8),
    ("A_sure_one", "exact planning", "valid_coverage", 8),
    ("A_sure_one", "selector first (habit)", "valid_coverage", 0),
    ("A_sure_one", "selector first (habit)", "abstentions", 8),
    ("Y_75_two", "exact planning", "valid_coverage", 8),
    ("Y_75_two", "exact planning", "cost", 1),            # it stops once the standard is met
    ("Y_sure_three", "exact planning", "valid_coverage", 8),
    ("Y_sure_three", "exact planning", "cost", 2),
]
NEVER = [  # no honest rule may ever do these, in any case
    "false_certificates", "unwarranted_abstentions", "confidence_misreports", "over_budget"]
HONEST = [n for n in RULES if n not in ("most surprising first (the current loop)",
                                        "look at A, answer anyway")]


def check(result: dict) -> list:
    """Every way the result differs from what the fixture must show."""
    wrong = []
    for case, policy, field, worlds_ in EXPECTED:
        got = result[case]["policies"][policy][field]
        want = worlds_ if field == "cost" else worlds_ / EIGHT
        if abs(got - want) > 1e-9:
            wrong.append(f"{case} / {policy} / {field}: got {got}, must be {want}")
    for case, row in result.items():
        for policy in HONEST:
            for field in NEVER:
                if row["policies"][policy][field] > 1e-9:
                    wrong.append(f"{case} / {policy} / {field}: {row['policies'][policy][field]}")
    return wrong
