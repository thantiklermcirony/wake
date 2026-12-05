"""Do two short answers say the same thing?

"11:55" and "11:55 AM" do. "Bus 512" and "512" do. "1914" and "1915" do not.
One answer says the same as another when all of its words are among the
other's. Small words, the spelling of small numbers and a final s are ignored.

This is the only string matching Wake does on the model's words. It is used
to add up how much of what the model might say agrees with what it says,
and to tell "the world still says so" from "the world now says otherwise".
"""
from __future__ import annotations

import re

_WORD = re.compile(r"\d+(?:[:.,]\d+)*|[^\W\d_]+(?:['’][^\W\d_]+)*")
_SMALL = set("a an the of in at on to is it its was are be by for and or as that this "
             "about around roughly approximately there they he she "
             "how many much what when where which who whom whose why "
             "do does did has have had".split())
_NUMBERS = ("zero one two three four five six seven eight nine ten eleven twelve thirteen "
            "fourteen fifteen sixteen seventeen eighteen nineteen twenty").split()
_SPELT = {w: str(i) for i, w in enumerate(_NUMBERS)}


def key(text: str) -> frozenset:
    """The words of an answer that carry it."""
    out = set()
    for w in _WORD.findall((text or "").lower().replace("’", "'")):
        w = _SPELT.get(w, w)
        if w.replace(",", "").isdigit():
            w = w.replace(",", "")
        if w not in _SMALL:
            if w.isalpha() and len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
                w = w[:-1]                      # "diamonds" says the same as "diamond"
            out.add(w)
    return frozenset(out)


def same(a: str, b: str) -> bool:
    ka, kb = key(a), key(b)
    if not ka or not kb:
        return " ".join((a or "").lower().split()) == " ".join((b or "").lower().split())
    return ka <= kb or kb <= ka


def value(text: str, question: str) -> frozenset:
    """What an answer adds to its question: its words that the question lacks.
    "Ada Marsh manages the theatre", asked who manages the theatre, adds Ada Marsh."""
    k = key(text)
    return (k - key(question)) or k


def same_for(question: str, a: str, b: str) -> bool:
    """Do two answers to this question say the same thing?"""
    va, vb = value(a, question), value(b, question)
    if not va or not vb:
        return same(a, b)
    return va <= vb or vb <= va
