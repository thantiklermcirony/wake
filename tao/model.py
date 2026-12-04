"""Worlds, targets and question contracts.

A world is a set of named bits. A target is a selector tree over them:

    leaf(a)                the value of bit a
    select(s, t0, t1)      the value of t0 when bit s is 0, of t1 when it is 1

The policy sees displayed names only. Which displayed name plays which part
changes from one presentation to the next.
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import product

EPS = 1e-9
CERTAIN = 1.0


def leaf(name):
    return ("leaf", name)


def select(name, if0, if1):
    return ("select", name, if0, if1)


def evaluate(tree, world: dict) -> int:
    while tree[0] == "select":
        tree = tree[3] if world[tree[1]] else tree[2]
    return world[tree[1]]


def sources_in(tree) -> list:
    """Every name the tree mentions, first mention first."""
    if tree[0] == "leaf":
        return [tree[1]]
    out = [tree[1]]
    for sub in (tree[2], tree[3]):
        for n in sources_in(sub):
            if n not in out:
                out.append(n)
    return out


def mentions(tree) -> list:
    """Every mention, repeats included."""
    if tree[0] == "leaf":
        return [tree[1]]
    return [tree[1]] + mentions(tree[2]) + mentions(tree[3])


def rename(tree, to: dict):
    if tree[0] == "leaf":
        return ("leaf", to[tree[1]])
    return ("select", to[tree[1]], rename(tree[2], to), rename(tree[3], to))


def describe(tree) -> str:
    if tree[0] == "leaf":
        return tree[1]
    return f"({describe(tree[2])} if {tree[1]}=0 else {describe(tree[3])})"


@dataclass(frozen=True)
class Contract:
    """Everything a question fixes. It is all the policy and the oracle are given."""
    names: tuple            # displayed names, in displayed order
    prior: tuple            # P(bit = 1), same order
    cost: tuple             # cost of looking at each, same order
    world_tree: tuple       # how the world's composite quantity is built
    target: tuple           # what is asked
    standard: float         # posterior probability required of a reported answer (1.0: certainty)
    budget: float           # total cost of looking that is allowed
    label: str = ""

    def p(self, name: str) -> float:
        return self.prior[self.names.index(name)]

    def c(self, name: str) -> float:
        return self.cost[self.names.index(name)]


def worlds(contract: Contract):
    """Every hidden world with its probability."""
    for bits in product((0, 1), repeat=len(contract.names)):
        prob = 1.0
        for b, p in zip(bits, contract.prior):
            prob *= p if b else 1.0 - p
        if prob > 0.0:
            yield dict(zip(contract.names, bits)), prob


@dataclass(frozen=True)
class Report:
    answer: int | None                  # 0, 1, or None for UNRESOLVED
    confidence: float | None = None     # the posterior the policy claims for its answer
