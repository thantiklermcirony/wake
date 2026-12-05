"""The present: the small part of its history the mind still holds.

Every line is something the mind found out, in its own words: the question
it had and the answer it ended on. All of it is in view every time the mind
expects anything; nothing in it is searched for. It has a fixed size. When
it is full, what would be missed least is let go. The world still has it,
one look away.
"""
from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass, field, asdict

from .same import key, value

DAY = 86400.0


@dataclass
class Line:
    q: str                      # what I wanted to know
    a: str                      # what I ended up saying
    where: dict = field(default_factory=dict)   # source -> its stamp when I met it there
    bits: float = 0.0           # how much it changed my mind when I learned it
    met: float = 0.0            # when I last met it in the world
    last: float = 0.0           # when I last met it or answered from it
    used: int = 0               # how many times I have answered from it

    def text(self) -> str:
        return f"- {self.q} {self.a}"


class Present:
    def __init__(self, path: str | None = None, room: int = 1500,
                 half_life_days: float = 30.0):
        self.path = path
        self.room = room                    # characters, as the mind reads it
        self.half_life = half_life_days * DAY
        self.lines: list = []
        if path and os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                for row in f:
                    if row.strip():
                        self.lines.append(Line(**json.loads(row)))

    # ------------------------------------------------------------ reading
    def text(self, aside=()) -> str:
        """The present as the mind reads it, leaving out lines set aside."""
        skip = {id(x) for x in aside}
        return "\n".join(x.text() for x in self.lines if id(x) not in skip)

    def size(self) -> int:
        return len(self.text())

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
