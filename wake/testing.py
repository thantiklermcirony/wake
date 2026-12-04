"""A scripted stand-in for the model, so the loop can be tested with no model file.

It says exactly what the script tells it to say and reports the log-probabilities
the script gives it. It also remembers every prompt it was shown, so a test can
check what did and did not re-enter the model's context.
"""
from __future__ import annotations

import math

from .belief import Belief, Gen
from .loop import TAIL_QUOTE


def question_of(messages: list) -> str:
    for line in messages[-1]["content"].splitlines():
        if line.startswith("Question: "):
            return line[len("Question: "):]
    return ""


class ScriptedBelief(Belief):
    def __init__(self, expect: dict, answer: dict | None = None,
                 p_alone: dict | None = None, p_world: dict | None = None,
                 default_p_alone: float = 0.5, default_p_world: float = 0.5):
        """expect / answer map a question to the text the model will produce
        before and after looking. p_alone / p_world map a question to the
        probability the model gives its own expected answer without and with
        the sources in view."""
        self.expect = expect
        self.answer = answer or {}
        self.p_alone = p_alone or {}
        self.p_world = p_world or {}
        self.default_p_alone, self.default_p_world = default_p_alone, default_p_world
        self.seen: list = []          # every user prompt shown to the model
        self.calls = 0

    def generate(self, messages: list, max_tokens: int = 64) -> Gen:
        user = messages[-1]["content"]
        self.seen.append(user)
        self.calls += 1
        q = question_of(messages)
        if TAIL_QUOTE in user:
            text = self.answer.get(q, "Not in the record.")
            return Gen(text=text, logprob=-1.0, tokens=text.split(), eog=0)
        text = self.expect.get(q, "I don't know.")
        lp = math.log(self.p_alone.get(q, self.default_p_alone))
        return Gen(text=text, logprob=lp, tokens=text.split(), eog=0)

    def score(self, messages: list, gen: Gen) -> float:
        self.seen.append(messages[-1]["content"])
        self.calls += 1
        q = question_of(messages)
        return math.log(self.p_world.get(q, self.default_p_world))

    def cost(self) -> dict:
        return {"calls": self.calls}
