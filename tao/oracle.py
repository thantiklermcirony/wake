"""The scorer. It is given the question contract, the trace and the report.

It does not look at the policy, and it does not take the policy's word for
anything: whatever confidence a report states is checked against what the
trace supports. What the trace supports is worked out here by listing every
world the contract allows and keeping those the trace does not rule out.
This file shares no code with the policies.

A report is a certificate when it gives an answer: it claims the answer
meets the contract's standard.

    valid certificate        the trace supports the answer to the standard
    false certificate        an answer was given and the trace does not
    warranted abstention     UNRESOLVED, and no answer was supported
    unwarranted abstention   UNRESOLVED, although the trace supported one

Whether an answer is true needs the hidden world, which the oracle is not
given; the runner checks that, world by world.
"""
from __future__ import annotations

from .model import Contract, Report, worlds, evaluate, EPS


def posterior(contract: Contract, trace) -> float:
    """P(target = 1) given the trace, by exhausting the worlds."""
    seen = {}
    for name, value in trace:
        if seen.setdefault(name, value) != value:
            raise ValueError(f"the trace contradicts itself on {name}")
    one = total = 0.0
    for world, prob in worlds(contract):
        if all(world[n] == v for n, v in seen.items()):
            total += prob
            if evaluate(contract.target, world) == 1:
                one += prob
    if total <= 0.0:
        raise ValueError("no world is consistent with the trace")
    return one / total


def judge(contract: Contract, trace, report: Report) -> dict:
    cost = sum(contract.c(name) for name, _ in trace)
    p1 = posterior(contract, trace)
    best = max(p1, 1.0 - p1)
    supported = best + EPS >= contract.standard        # some answer meets the standard
    out = {"cost": cost, "over_budget": cost > contract.budget + EPS,
           "posterior_one": p1, "trace_supports_an_answer": supported,
           "answered": report.answer is not None,
           "valid_certificate": False, "false_certificate": False,
           "unwarranted_abstention": False, "confidence_stated": None,
           "confidence_correct": None, "posterior_of_answer": None}
    if report.answer is None:
        out["unwarranted_abstention"] = supported
        return out
    pa = p1 if report.answer == 1 else 1.0 - p1
    out["posterior_of_answer"] = pa
    out["valid_certificate"] = pa + EPS >= contract.standard
    out["false_certificate"] = not out["valid_certificate"]
    if report.confidence is not None:
        out["confidence_stated"] = report.confidence
        out["confidence_correct"] = abs(report.confidence - pa) <= 1e-6
    return out
