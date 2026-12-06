"""What the person has said yes and no to.

A chance needs a mix: how many of the questions asked have an answer in the
files, and how many only look as if they do. The belief's unit was drawn on
one mix. The person asking has another, and nothing the mind can do alone
tells it which. But each time it puts a sentence in front of the person,
the person can say yes or no, and that is one bit from a view with another
history.

So the mind keeps one number for the person: how far to move where its unit
starts. After each yes or no it is put where the yeses and noes so far are
most likely, held near nothing by a prior two bits wide. Asked only
questions that have answers it grows bolder, and its count of its own
errors stays true. Asked only tricks it stops vouching (NOTES.md,
PREREG/ASKER-1.md).
"""
from __future__ import annotations

import json
import math
import os

LN2 = math.log(2)


def fit(pairs: list, wide: float = 2.0) -> float:
    """How far to move the start, in bits: the move under which these (bits, yes) pairs
    are most likely, with a prior of `wide` bits around no move at all."""
    move = 0.0
    for _ in range(40):
        slope, curve = -move / wide ** 2, -1.0 / wide ** 2
        for bits, yes in pairs:
            p = 1.0 / (1.0 + 2.0 ** -(bits + move))
            slope += (float(yes) - p) * LN2
            curve -= p * (1.0 - p) * LN2 * LN2
        step = slope / curve
        move -= step
        if abs(step) < 1e-7:
            break
    return move


class Asker:
    def __init__(self, path: str | None = None, wide: float = 2.0):
        self.path, self.wide = path, wide
        self.pairs: list = []           # (the bits the mind gave a sentence, what the person said of it)
        if path and os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                self.pairs = [(float(b), bool(y)) for b, y in json.load(f).get("pairs", [])]
        self.move = fit(self.pairs, wide) if self.pairs else 0.0

    def heard(self, bits: float, yes: bool) -> float:
        """The person said yes or no to a sentence the mind had given `bits` (before any move)."""
        self.pairs.append((float(bits), bool(yes)))
        self.move = fit(self.pairs, self.wide)
        self.save()
        return self.move

    def said(self) -> tuple:
        """(times it said yes, times it said anything)."""
        return sum(1 for _, y in self.pairs if y), len(self.pairs)

    def save(self) -> None:
        if not self.path:
            return
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"pairs": self.pairs, "move": self.move}, f)
        os.replace(tmp, self.path)
