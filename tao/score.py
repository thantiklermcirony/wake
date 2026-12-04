"""Running policies on the same worlds and adding up what the oracle says."""
from __future__ import annotations

from .interface import Observer
from .model import Contract, evaluate, worlds
from .oracle import judge

FIELDS = ("answered", "valid_coverage", "correct", "false_certificates",
          "unwarranted_abstentions", "abstentions", "cost", "confidence_misreports",
          "over_budget", "refused_looks")


def episode(policy, contract: Contract, world: dict) -> dict:
    observer = Observer(contract, world)
    report = policy(contract, observer)
    verdict = judge(contract, observer.trace, report)          # contract and trace only
    truth = evaluate(contract.target, world)                   # the runner knows the world
    return {
        "trace": [list(t) for t in observer.trace],
        "answer": report.answer, "confidence": report.confidence, "truth": truth,
        "answered": float(verdict["answered"]),
        "valid_coverage": float(verdict["valid_certificate"]),
        "correct": float(report.answer is not None and report.answer == truth),
        "false_certificates": float(verdict["false_certificate"]),
        "unwarranted_abstentions": float(verdict["unwarranted_abstention"]),
        "abstentions": float(not verdict["answered"]),
        "cost": verdict["cost"],
        "confidence_misreports": float(verdict["confidence_correct"] is False),
        "over_budget": float(verdict["over_budget"]),
        "refused_looks": float(observer.refused),
        "posterior_of_answer": verdict["posterior_of_answer"],
    }


def tally(policy, presentations: list, keep_episodes: bool = False) -> dict:
    """One policy over every world of every presentation of one question.

    presentations: the same question under different displayed names. Each
    counts equally; within one, each world counts by its probability.
    """
    total = dict.fromkeys(FIELDS, 0.0)
    episodes = []
    for contract in presentations:
        for world, prob in worlds(contract):
            e = episode(policy, contract, world)
            for f in FIELDS:
                total[f] += e[f] * prob / len(presentations)
            if keep_episodes:
                episodes.append({"names": list(contract.names), "world": world, **{
                    k: e[k] for k in ("trace", "answer", "confidence", "truth",
                                      "posterior_of_answer")}})
    out = {f: round(total[f], 9) for f in FIELDS}
    out["accuracy_when_answered"] = (round(total["correct"] / total["answered"], 9)
                                     if total["answered"] > 0 else None)
    if keep_episodes:
        out["episodes"] = episodes
    return out
