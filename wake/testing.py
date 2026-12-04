"""A scripted stand-in for the model, so the loop can be tested with no model file.

It says exactly what the script tells it to say and reports the probabilities
the script gives it. It also remembers every prompt it was shown, so a test can
check what did and did not re-enter the model's context.

The script, per question:

    expect        what it says before looking, from belief alone
    p_alone       the probability it gives those words alone
    p_note        the probability of the same words with a kept sentence in view
                  (a number, or {text found in the prompt: number});
                  if absent, the kept sentence changes nothing
    expect_held   what it says before looking when kept sentences are in view
    p_held        the probability it gives those words
    p_world       the probability of the expectation once world sources are in view
    p_held_world  the same, when kept sentences are in view as well
    answer        what it writes when asked to quote (text, or a function of the prompt)
"""
from __future__ import annotations

import math
import re

from .belief import Belief, Gen
from .loop import TAIL_QUOTE

_WORLD_LINE = re.compile(r"^\[\d+\] \(", re.M)
_NOTE_LINE = re.compile(r"^\[[KC]\d+\] \(", re.M)


def question_of(messages: list) -> str:
    for line in messages[-1]["content"].splitlines():
        if line.startswith("Question: "):
            return line[len("Question: "):]
    return ""


class ScriptedBelief(Belief):
    def __init__(self, expect: dict, answer: dict | None = None,
                 p_alone: dict | None = None, p_world: dict | None = None,
                 default_p_alone: float = 0.5, default_p_world: float = 0.5,
                 expect_held: dict | None = None, p_note: dict | None = None,
                 p_held: dict | None = None, p_held_world: dict | None = None):
        self.expect = expect
        self.answer = answer or {}
        self.p_alone = p_alone or {}
        self.p_world = p_world or {}
        self.expect_held = expect_held or {}
        self.p_note = p_note or {}
        self.p_held = p_held or {}
        self.p_held_world = p_held_world or {}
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
            if callable(text):
                text = text(user)
            return Gen(text=text, logprob=-1.0, tokens=text.split(), eog=0)
        if _NOTE_LINE.search(user):
            text = self.expect_held.get(q, self.expect.get(q, "I don't know."))
            lp = math.log(self.p_held.get(q, 0.5))
        else:
            text = self.expect.get(q, "I don't know.")
            lp = math.log(self.p_alone.get(q, self.default_p_alone))
        return Gen(text=text, logprob=lp, tokens=text.split(), eog=0)

    def score(self, messages: list, gen: Gen) -> float:
        user = messages[-1]["content"]
        self.seen.append(user)
        self.calls += 1
        q = question_of(messages)
        alone = self.p_alone.get(q, self.default_p_alone)
        if _WORLD_LINE.search(user):
            if _NOTE_LINE.search(user) and q in self.p_held_world:
                return math.log(self.p_held_world[q])
            return math.log(self.p_world.get(q, self.default_p_world))
        if _NOTE_LINE.search(user):
            p = self.p_note.get(q, alone)
            if isinstance(p, dict):
                p = next((v for k, v in p.items() if k in user), alone)
            return math.log(p)
        return math.log(alone)

    def cost(self) -> dict:
        return {"calls": self.calls}
