"""The present: the small part of its history the mind still holds.

Every line is something the mind found out, in its own words: the question
it had and the answer it ended on. All of it is in view when the mind forms
its first expectation; nothing in it is searched for. It speaks only through
a line that is about the question. It has a fixed size. When it is full,
what would be missed least is let go. The world still has it, one look away.

The mind that points (wake/pointer.py) keeps something smaller: the world's
own sentence, as it read it, and nothing of its own wording. A question
brings a few of those to mind by the words they share (`cued`), and whether
one of them answers it is settled at the statement.
"""
from __future__ import annotations

import json
import re
import math
import os
import time
from dataclasses import dataclass, field, asdict

from .same import key, value

DAY = 86400.0


def as_asked(question: str) -> str:
    """A question as it was asked, less its case, spacing and marks. Two questions are the same
    question only if this is the same: one word different and it is weighed afresh."""
    return " ".join(re.findall(r"[^\W_]+", (question or "").lower()))


def _cue(text: str) -> set:
    """The words of a text as a cue: its carrying words, with a possessive ending dropped
    ("the ferry's departure" brings to mind what is held about the ferry)."""
    return {w[:-2] if w.endswith(("'s", "\u2019s")) else w for w in key(text)}


@dataclass
class Line:
    q: str                      # what I wanted to know
    a: str                      # what I ended up saying
    where: dict = field(default_factory=dict)   # source -> its stamp when I met it there
    bits: float = 0.0           # how much it changed my mind when I learned it
    met: float = 0.0            # when I last met it in the world
    last: float = 0.0           # when I last met it or answered from it
    used: int = 0               # how many times I have answered from it
    sentence: str = ""          # the world's own words, where I read them (the mind that points keeps
                                # only this: no question, no answer of its own wording)
    chance: float = 0.0         # how sure I was of the place when I read it
    seen: int = 1               # how many times I have met it in the world
    asked: dict = field(default_factory=dict)   # the questions this sentence has answered, each with how
                                # sure I was that it did. The asker's words, as they were asked: the
                                # sentence is the world's, and so is the question.
    said: dict = field(default_factory=dict)    # what I said to each of those questions, in the words I
                                # said it. Asked the same again, I say the same: it is not read twice.

    def answers(self, question: str, chance: float, said: str | None = None, only: bool = False) -> None:
        """This sentence has answered this question, this surely, in these words.
        `only`: the sentence has changed, and what its old words answered is gone with them."""
        k = as_asked(question)
        if only:
            self.asked, self.said = {}, {}
        self.asked[k] = max(self.asked.get(k, 0.0), chance)
        if said:
            self.said[k] = said

    def text(self) -> str:
        """The line as the mind reads it, and so as its room counts it: everything kept is in it.
        (Until 6 December 2026 the questions kept with a sentence were left out of the count, and
        the sixth frozen life was lived that way: PREREG/LIFE-6.md, the addition.)"""
        if self.q:
            return f"- {self.q} {self.a}"
        kept = "".join(f"\n  ? {q}" + (f" > {self.said[q]}" if self.said.get(q) else "")
                       for q in self.asked)
        return f"- {self.sentence}{kept}"


class Present:
    def __init__(self, path: str | None = None, room: int = 1500,
                 half_life_days: float = 30.0, rare: bool = False):
        self.path = path
        self.room = room                    # characters, as the mind reads it
        self.rare = rare                    # a shared word counts by how rare it is among what is held
        self.half_life = half_life_days * DAY
        self.lines: list = []
        if path and os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                for row in f:
                    if row.strip():
                        self.lines.append(Line(**json.loads(row)))

    # ------------------------------------------------------------ reading
    def text(self) -> str:
        """The present as the mind reads it."""
        return "\n".join(x.text() for x in self.lines)

    def size(self) -> int:
        """How much it holds, in characters, as the mind reads it."""
        return len(self.text())

    def cued(self, question: str, most: int = 9) -> list:
        """What a question brings to mind: the few statements it holds that share most words
        with the question, the more recent first among equals. Likeness is only the cue.
        Whether one of them answers the question is settled afterwards, at the statement.
        Returns (words shared, line) pairs, most alike first."""
        want, ranked = _cue(question), []
        cues = [(x, _cue(x.sentence)) for x in self.lines if x.sentence]
        worth = None
        if self.rare:
            # a word nearly everything held has in it brings nothing particular to mind: each shared
            # word counts by its bits of rarity among what is held. Measured with no model on 6,214
            # real sentences: the right one was among nine for 80% this way and 74% by counting.
            seen = {}
            for _, words in cues:
                for w in words:
                    seen[w] = seen.get(w, 0) + 1
            worth = {w: math.log2((len(cues) + 1) / n) for w, n in seen.items()}
        for x, words in cues:
            shared = want & words
            n = (round(sum(worth[w] for w in shared), 6) if worth else len(shared)) if shared else 0
            if n:
                ranked.append((n, x.last, x))
        ranked.sort(key=lambda t: t[:2], reverse=True)
        return [(n, x) for n, _, x in ranked[:most]]

    def leaned(self, question: str, said: str, skip=()):
        """The line the mind was speaking from when it said `said`, if any: a
        line whose answer holds what `said` adds to the question. A line for
        this very question comes first, then the one whose question is nearest."""
        va, want, out = value(said, question), key(question), None
        skip = {id(x) for x in skip}
        for x in self.lines:
            vb = value(x.a, question)
            if id(x) in skip or not va or not vb or not (va <= vb or vb <= va):
                continue
            rank = (x.q == question, len(want & key(x.q)), x.last)
            if out is None or rank > out[0]:
                out = (rank, x)
        return out[1] if out else None

    def weight(self, line: Line, now: float | None = None) -> float:
        """What would be missed if it went: what it taught, fading while unused."""
        now = time.time() if now is None else now
        return line.bits * 0.5 ** (max(now - line.last, 0.0) / self.half_life)

    # ------------------------------------------------------------ writing
    def keep(self, q: str, a: str, source: str | None, stamp, bits: float,
             now: float | None = None) -> Line:
        now = time.time() if now is None else now
        where = {source: stamp} if source else {}
        for x in self.lines:
            if x.q == q:                        # the same question: this is its answer now
                x.a, x.where, x.bits, x.met, x.last = a, where, bits, now, now
                return x
        line = Line(q=q, a=a, where=where, bits=bits, met=now, last=now)
        self.lines.append(line)
        return line

    def hold(self, sentence: str, source: str | None, stamp, bits: float,
             now: float | None = None, chance: float = 0.0, question: str | None = None,
             said: str | None = None) -> Line:
        """Keep a statement as the world put it. Held already, it has been met again.
        `question`: what was asked that it answered, kept with it. `said`: the words it was
        answered in, kept with the question."""
        now = time.time() if now is None else now
        for x in self.lines:
            if not x.q and x.sentence == sentence:
                if source:
                    x.where[source] = stamp
                x.bits, x.chance = max(x.bits, bits), max(x.chance, chance)
                x.met = x.last = now
                x.seen += 1
                if question:
                    x.answers(question, chance, said)
                return x
        line = Line(q="", a="", where={source: stamp} if source else {}, bits=bits, met=now,
                    last=now, sentence=sentence, chance=chance)
        if question:
            line.answers(question, chance, said)
        self.lines.append(line)
        return line

    def answered(self, question: str):
        """The statement that has answered this very question before, if it holds one: the one
        it was surest of, and then the one met most lately."""
        key = as_asked(question)
        had = [x for x in self.lines if x.sentence and key in x.asked]
        return max(had, key=lambda x: (x.asked[key], x.met)) if had else None

    def let_go(self, line: Line) -> None:
        self.lines = [x for x in self.lines if x is not line]

    def fit(self, now: float | None = None) -> list:
        """Let go of what would be missed least until the present fits its room."""
        gone = []
        while self.lines and self.size() > self.room:
            weakest = min(self.lines, key=lambda x: (self.weight(x, now), x.last))
            self.let_go(weakest)
            gone.append(weakest)
        return gone

    def save(self) -> None:
        if not self.path:
            return
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            for x in self.lines:
                f.write(json.dumps(asdict(x), ensure_ascii=False) + "\n")
        os.replace(tmp, self.path)
