"""The arithmetic of being sure.

A share between 0 and 1 has a ceiling, and things with a ceiling do not add.
They add as odds: log2(p / (1 - p)), in bits. Two shares added that way
combine as two speeds do under a ceiling, (u + v) / (1 + uv) with u = 2p - 1,
and no number of them reaches 1.

That gives the shape. It does not give the unit. What one of a belief's bits
is worth has to be measured, once for each belief, on readings known to be
right or wrong (gates/weigh.py). The answer is a tare:

    {"keys": [...], "weights": [...], "start": b, "together": False}

With a tare, a handful of numbers about one reading become one number: its
chance of being right.
"""
from __future__ import annotations

import math

CEILING = 1e-3          # no share is taken as nearer 0 or 1 than this: about 10 bits


def bits(p: float, ceiling: float = CEILING) -> float:
    """A share as odds, in bits."""
    p = min(max(float(p), ceiling), 1.0 - ceiling)
    return math.log2(p / (1.0 - p))


def chance(z: float) -> float:
    """Odds in bits back to a share."""
    if z < -700:
        return 0.0
    return 1.0 / (1.0 + 2.0 ** -z)


def real(numbers: dict, tare: dict) -> float:
    """What these numbers are worth together, in bits that mean what they say:
    the odds that the reading they are about is right."""
    b = [bits(numbers[k]) for k in tare["keys"]]
    x = [sum(b)] if tare.get("together") else b
    return sum(w * v for w, v in zip(tare["weights"], x)) + tare["start"]
