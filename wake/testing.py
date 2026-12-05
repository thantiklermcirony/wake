"""A scripted stand-in for the model, so the loop can be tested with no model file.

It reads what the loop shows it, the same way the real model would, and says
what its script says about that:

    knows   {question: (answer, probability)}    what it says from belief alone
    reads   {question: [(text, answer, probability), ...]}
            what it says when a page in view contains `text` (first match wins)
    states  {question: probability}   how likely it is to agree that a page
            states the answer it gave (default: 0.95 if the page contains the
            answer's words, else 0.05)
    means   {another wording: question}   questions it takes to be the same

A note in its present that answers the question (in either wording) is said
back with probability `p_note`. Anything else gets `guess`.
It remembers every prompt it was shown.
"""
from __future__ import annotations

import math

from .belief import Belief, Said
from .mind import NOTES, READ
from .same import key


def parse(messages: list) -> dict:
    system, user = messages[0]["content"], messages[-1]["content"]
    notes = {}
    if NOTES in system:
        for row in system.split(NOTES, 1)[1].splitlines():
            if row.startswith("- ") and "?" in row:
                q, a = row[2:].split("?", 1)
                notes[q.strip() + "?"] = a.strip()
    pages, question, answer = [], "", None
    for row in user.splitlines():
        if row.startswith("["):
            pages.append(row.split("] ", 1)[1] if "] " in row else row)
        elif row.startswith("Question: "):
            question = row[len("Question: "):]
        elif row.startswith("Answer: "):
            answer = row[len("Answer: "):]
    return {"notes": notes, "pages": pages if READ in user else [], "question": question,
            "answer": answer}


class ScriptedBelief(Belief):
    def __init__(self, knows: dict | None = None, reads: dict | None = None,
                 states: dict | None = None, means: dict | None = None,
                 p_note: float = 0.97, guess: tuple = ("I don't know", 0.2)):
        self.knows, self.reads = knows or {}, reads or {}
        self.states, self.means = states or {}, means or {}
        self.p_note, self.guess = p_note, guess
        self.seen: list = []
        self.calls = 0

    def _would_say(self, messages: list) -> tuple:
        v = parse(messages)
        q = self.means.get(v["question"], v["question"])
        for text, answer, p in self.reads.get(q, []):
            if any(text in page for page in v["pages"]):
                return answer, p
        for wording in (v["question"], q):
            if wording in v["notes"]:
                return v["notes"][wording], self.p_note
        return self.knows.get(q, self.guess)

    def expect(self, messages: list, max_tokens: int = 24) -> Said:
        self.seen.append(messages)
        self.calls += 1
        text, p = self._would_say(messages)
        return Said(text=text, tokens=text.split(), logprob=math.log(p), p=p)

    def score(self, messages: list, tokens: list) -> float:
        self.seen.append(messages)
        self.calls += 1
        text, p = self._would_say(messages)
        return math.log(p) if text.split() == list(tokens) else math.log(2.0 ** -20)

    def yes(self, messages: list) -> float:
        self.seen.append(messages)
        self.calls += 1
        v = parse(messages)
        q = self.means.get(v["question"], v["question"])
        if q in self.states:
            return self.states[q]
        want = key(v["answer"] or "")
        return 0.95 if want and any(want <= key(page) for page in v["pages"]) else 0.05

    def cost(self) -> dict:
        return {"calls": self.calls}
