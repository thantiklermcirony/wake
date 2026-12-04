"""The only door between a policy and the hidden world.

A policy is handed an Observer. It can ask what the sources are called,
what looking at one costs and how much budget is left, and it can look.
Every look is written to the trace. The Observer keeps no attribute that
holds the hidden world.
"""
from __future__ import annotations

from .model import Contract, EPS


class BudgetExceeded(Exception):
    pass


class Observer:
    __slots__ = ("contract", "observe", "_trace", "_state")

    def __init__(self, contract: Contract, world: dict):
        trace, state = [], {"spent": 0.0, "refused": 0}

        def observe(name: str) -> int:
            if name not in contract.names:
                raise KeyError(name)
            cost = contract.c(name)
            if state["spent"] + cost > contract.budget + EPS:
                state["refused"] += 1
                raise BudgetExceeded(name)
            state["spent"] += cost
            value = world[name]
            trace.append((name, value))
            return value

        self.contract = contract
        self.observe = observe
        self._trace = trace
        self._state = state

    @property
    def trace(self) -> tuple:
        return tuple(self._trace)

    @property
    def spent(self) -> float:
        return self._state["spent"]

    @property
    def remaining(self) -> float:
        return self.contract.budget - self._state["spent"]

    @property
    def refused(self) -> int:
        return self._state["refused"]

    def can_afford(self, name: str) -> bool:
        return self.contract.c(name) <= self.remaining + EPS
