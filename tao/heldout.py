"""Selector trees and unequal costs that were not used in development.

Everything is drawn from a seed by hashing. In the recorded held-out run
the seed is the hash of the commit that froze the forecasts (PREREG/TAO.md),
so none of these questions existed while the rules were being written.

One instance is a world of up to seven bits:
    a selector tree two or three levels deep, every node a different bit;
    up to two bits that have nothing to do with it (fair coins, so as
    surprising as a bit can be);
    a prior for each bit (half of them fair, the rest leaning);
    a cost of 1, 2 or 3 for looking at each.
Each instance is asked about twice (the whole tree, and one part of it),
at three standards and up to three budgets, and each question is shown
under two assignments of displayed names.
"""
from __future__ import annotations

import hashlib

from .model import Contract, leaf, select, rename, sources_in, CERTAIN

POOL = ("alder", "beech", "cherry", "dogwood", "elm", "fir", "ginkgo", "hazel",
        "ivy", "juniper", "kauri", "larch")
STANDARDS = (0.75, 0.9, CERTAIN)
LEANING = (0.2, 0.35, 0.65, 0.8)
MAX_BITS = 7


def _h(seed, *key) -> int:
    return int(hashlib.sha256("|".join([str(seed), *map(str, key)]).encode()).hexdigest(), 16)


def instance(seed: str, i: int) -> dict:
    """One world: its tree, its unrelated bits, priors and costs, by part name."""
    count = [0]

    def fresh():
        count[0] += 1
        return f"x{count[0] - 1}"

    def grow(depth, path):
        name = fresh()
        room = MAX_BITS - 2 - count[0]         # leave room for both branches below
        wants = depth > 0 and (path == "r" or _h(seed, i, "split", path) % 100 < 55)
        if not wants or room < 2:
            return leaf(name)
        return select(name, grow(depth - 1, path + "0"), grow(depth - 1, path + "1"))

    depth = 2 + _h(seed, i, "depth") % 2
    tree = grow(depth, "r")
    parts = sources_in(tree)
    extra = [fresh() for _ in range(min(_h(seed, i, "extra") % 3, MAX_BITS - len(parts)))]
    prior, cost = {}, {}
    for p in parts + extra:
        fair = p in extra or _h(seed, i, "fair", p) % 100 < 50
        prior[p] = 0.5 if fair else LEANING[_h(seed, i, "lean", p) % len(LEANING)]
        cost[p] = (1, 1, 1, 2, 2, 3)[_h(seed, i, "cost", p) % 6]
    subs = _subtrees(tree)[1:]
    part = subs[_h(seed, i, "part") % len(subs)]
    return {"i": i, "tree": tree, "part": part, "parts": parts, "extra": extra,
            "prior": prior, "cost": cost}


def _subtrees(tree) -> list:
    if tree[0] == "leaf":
        return [tree]
    return [tree] + _subtrees(tree[2]) + _subtrees(tree[3])


def _path_cost(tree, cost) -> float:
    """The most it can cost to follow the tree down to a value."""
    if tree[0] == "leaf":
        return cost[tree[1]]
    return cost[tree[1]] + max(_path_cost(tree[2], cost), _path_cost(tree[3], cost))


def budgets(target, cost) -> list:
    low = min(cost[n] for n in sources_in(target))
    full = _path_cost(target, cost)
    return sorted({float(low), float((low + full + 1) // 2), float(full)})


def questions(seed: str, n_instances: int, n_shown: int = 2) -> list:
    """Every question, each as a list of presentations (same question, names reassigned)."""
    out = []
    for i in range(n_instances):
        inst = instance(seed, i)
        every = inst["parts"] + inst["extra"]
        for kind, target in (("whole", inst["tree"]), ("part", inst["part"])):
            for budget in budgets(target, inst["cost"]):
                for standard in STANDARDS:
                    shown = []
                    for s in range(n_shown):
                        picked = sorted(POOL, key=lambda n: _h(seed, i, "name", s, n))[:len(every)]
                        to = dict(zip(every, picked))
                        names = tuple(sorted(picked))            # displayed in a fixed order
                        back = {v: k for k, v in to.items()}
                        shown.append(Contract(
                            names=names,
                            prior=tuple(inst["prior"][back[n]] for n in names),
                            cost=tuple(float(inst["cost"][back[n]]) for n in names),
                            world_tree=rename(inst["tree"], to),
                            target=rename(target, to),
                            standard=standard, budget=budget,
                            label=f"{i}/{kind}/b{budget:g}/s{standard:g}"))
                    out.append({"instance": i, "kind": kind, "standard": standard,
                                "budget": budget, "bits": len(every),
                                "tree_bits": len(inst["parts"]), "shown": shown,
                                "roles": [{v: k for k, v in zip(every, sorted(
                                    POOL, key=lambda n: _h(seed, i, "name", s, n))[:len(every)])}
                                    for s in range(n_shown)]})
    return out
