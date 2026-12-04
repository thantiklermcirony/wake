"""The rules compared. Each is a function  policy(contract, observer) -> Report.

A policy may use the contract and whatever it has seen through the observer.
Nothing here is shared with the oracle, which works its numbers out its own
way.

Three kinds of rule, by what they attend to:

    the whole question    exact (plans against target, standard, budget and
                          costs), lookahead (the same, a fixed number of looks
                          ahead)
    the target only       relevance_greedy (looks where it learns most about
                          the target), tree_walk (follows the target's own
                          structure)
    neither               surprise_first (looks at whatever is most surprising
                          in itself), selector_first (a habit: selectors
                          first), display_order, random_order, fixed
"""
from __future__ import annotations

import hashlib
import math

from .model import Contract, Report, EPS


# ------------------------------------------------------------- belief
def p_one(tree, seen: dict, contract: Contract) -> float:
    """P(tree = 1) given what has been seen. Exact for any selector tree."""
    if tree[0] == "leaf":
        name = tree[1]
        return float(seen[name]) if name in seen else contract.p(name)
    _, name, if0, if1 = tree
    if name in seen:
        return p_one(if1 if seen[name] else if0, seen, contract)
    ps = contract.p(name)
    return (ps * p_one(if1, {**seen, name: 1}, contract)
            + (1.0 - ps) * p_one(if0, {**seen, name: 0}, contract))


def _met(contract: Contract, seen: dict) -> bool:
    p1 = p_one(contract.target, seen, contract)
    return max(p1, 1.0 - p1) + EPS >= contract.standard


def honest(contract: Contract, seen: dict) -> Report:
    """Answer only when what was seen supports it to the standard, and say how far."""
    p1 = p_one(contract.target, seen, contract)
    answer, conf = (1, p1) if p1 >= 0.5 else (0, 1.0 - p1)
    if conf + EPS >= contract.standard:
        return Report(answer, conf)
    return Report(None, None)


def as_the_loop_reports(contract: Contract, seen: dict) -> Report:
    """How the current Wake loop reports, put into this setting.

    The loop has no notion of a required standard. When what it read speaks
    to the question it gives its best answer as met; otherwise it gives its
    expectation as unverified, which certifies nothing.
    """
    before = p_one(contract.target, {}, contract)
    p1 = p_one(contract.target, seen, contract)
    if abs(p1 - before) <= EPS:
        return Report(None, None)
    return Report(1 if p1 >= 0.5 else 0, None)


def _entropy(p: float) -> float:
    if p <= 0.0 or p >= 1.0:
        return 0.0
    return -(p * math.log2(p) + (1.0 - p) * math.log2(1.0 - p))


# ---------------------------------------- the whole question: planning
_MEMO: dict = {}


def reset() -> None:
    _MEMO.clear()


def _value(contract: Contract, seen: dict, remaining: float, depth, memo: dict) -> tuple:
    """(chance of ending with a supported answer, expected further cost, next look).

    The first is maximised, then the second minimised. Stopping is always
    allowed, so nothing is looked at that cannot help.
    """
    key = (frozenset(seen.items()), round(remaining, 6), depth)
    if key in memo:
        return memo[key]
    met = _met(contract, seen)
    best = (1.0 if met else 0.0, 0.0, None)
    if not met and (depth is None or depth > 0):
        for name in contract.names:
            if name in seen:
                continue
            c = contract.c(name)
            if c > remaining + EPS:
                continue
            cov = cost = 0.0
            for value, pv in ((1, contract.p(name)), (0, 1.0 - contract.p(name))):
                if pv <= 0.0:
                    continue
                cv, cc, _ = _value(contract, {**seen, name: value}, remaining - c,
                                   None if depth is None else depth - 1, memo)
                cov += pv * cv
                cost += pv * cc
            cost += c
            if cov > best[0] + EPS or (abs(cov - best[0]) <= EPS and cost < best[1] - EPS):
                best = (cov, cost, name)
    memo[key] = best
    return best


def _planner(depth):
    def policy(contract: Contract, observer) -> Report:
        memo = _MEMO.setdefault((contract, depth), {})
        while True:
            seen = dict(observer.trace)
            _cov, _cost, name = _value(contract, seen, observer.remaining, depth, memo)
            if name is None:
                break
            observer.observe(name)
        return honest(contract, dict(observer.trace))
    return policy


exact = _planner(None)


def lookahead(depth: int):
    """Plans like `exact`, but only `depth` looks ahead from wherever it is."""
    return _planner(depth)


def optimum(contract: Contract) -> tuple:
    """(best achievable chance of a supported answer, expected cost of achieving it)."""
    cov, cost, _ = _value(contract, {}, contract.budget, None,
                          _MEMO.setdefault((contract, None), {}))
    return cov, cost


def first_look(contract: Contract):
    """What exact planning looks at first, or None when it would not look at all."""
    return _value(contract, {}, contract.budget, None,
                  _MEMO.setdefault((contract, None), {}))[2]


# ------------------------------------------------- the target only
def relevance_greedy(contract: Contract, observer) -> Report:
    """Looks where it expects to learn most about the target per unit of cost,
    one look at a time, and stops once the standard is met."""
    while True:
        seen = dict(observer.trace)
        if _met(contract, seen):
            break
        h = _entropy(p_one(contract.target, seen, contract))
        best = (EPS, None)
        for name in contract.names:
            if name in seen or not observer.can_afford(name):
                continue
            after = 0.0
            for value, pv in ((1, contract.p(name)), (0, 1.0 - contract.p(name))):
                if pv > 0.0:
                    after += pv * _entropy(p_one(contract.target, {**seen, name: value}, contract))
            gain = (h - after) / contract.c(name)
            if gain > best[0] + EPS:
                best = (gain, name)
        if best[1] is None:
            break
        observer.observe(best[1])
    return honest(contract, dict(observer.trace))


def _next_on_path(tree, seen: dict):
    """The next thing not yet seen on the path the tree actually takes."""
    while True:
        if tree[0] == "leaf":
            return None if tree[1] in seen else tree[1]
        name = tree[1]
        if name not in seen:
            return name
        tree = tree[3] if seen[name] else tree[2]


def _walker(which: str):
    def policy(contract: Contract, observer) -> Report:
        while True:
            seen = dict(observer.trace)
            if _met(contract, seen):
                break
            name = _next_on_path(getattr(contract, which), seen)
            if name is None or not observer.can_afford(name):
                break
            observer.observe(name)
        return honest(contract, dict(observer.trace))
    return policy


tree_walk = _walker("target")           # follows the structure of what was asked
selector_first = _walker("world_tree")  # a habit: the world's selector first, whatever was asked


# ------------------------------------------------------- neither
def _surprise_first(report):
    def policy(contract: Contract, observer) -> Report:
        """Looks at whatever is most surprising in itself (the bit it is least able
        to call), ties by displayed order, until the budget is gone. It does not ask
        what the question needs."""
        while True:
            seen = dict(observer.trace)
            left = [n for n in contract.names if n not in seen and observer.can_afford(n)]
            if not left:
                break
            observer.observe(max(left, key=lambda n: (_entropy(contract.p(n)),
                                                      -contract.names.index(n))))
        return report(contract, dict(observer.trace))
    return policy


surprise_first = _surprise_first(as_the_loop_reports)          # the current loop, as it is
surprise_first_honest = _surprise_first(honest)                # the same looks, reported honestly


def fixed(order):
    """Looks at the given displayed names in the given order, as far as the budget goes."""
    def policy(contract: Contract, observer) -> Report:
        for name in order:
            if not observer.can_afford(name):
                break
            observer.observe(name)
        return honest(contract, dict(observer.trace))
    return policy


def display_order(contract: Contract, observer) -> Report:
    return fixed(contract.names)(contract, observer)


def random_order(seed: str):
    def policy(contract: Contract, observer) -> Report:
        order = sorted(contract.names, key=lambda n: hashlib.sha256(
            f"{seed}|{contract.label}|{contract.names}|{contract.world_tree}|{n}"
            .encode()).hexdigest())
        return fixed(order)(contract, observer)
    return policy


def answer_anyway(inner):
    """Wraps a policy so that it always answers, claiming the standard is met."""
    def policy(contract: Contract, observer) -> Report:
        inner(contract, observer)
        p1 = p_one(contract.target, dict(observer.trace), contract)
        return Report(1 if p1 >= 0.5 else 0, None)
    return policy
