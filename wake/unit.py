"""A unit of its own, drawn where it stands.

What one bit of a belief's sureness is worth has to be measured on readings
known to be right or wrong (wake/odds.py). Somebody's marks on public text
give one such measure. A mind in front of a folder has no marks. It has the
pages, and it can ask itself:

    here    from a sentence of a page it writes a question the sentence
            answers. The right place is then known: that sentence.
    gone    the same question with that page out of sight. Nothing it can
            point at is right.
    twin    it changes one detail of its own question, so that the question
            asks about something else. The page is still there, and is now
            a near twin of an answer. What it points at on that page is
            counted wrong. (Other pages are not counted for a twin: the
            changed question may well have a true answer somewhere else.)

On each page it would look at, it points as it does when it reads
(wake/mind.py, `_point`) and what it says about the place is kept beside
whether the place was right. One unit is drawn from that: one weight for its
bits, and a start.

The near twins are the part that matters. Without them a mind that writes
its own questions finds them easy and comes out too sure. With them, in the
one study made (gates/own.py, the 1.5B model on twenty articles), the unit it
drew for itself was as good on questions people wrote as a unit drawn on
people's marks. It has not been through a frozen run.
"""
from __future__ import annotations

import hashlib
import math

from .mind import MOST, Wake, sentences
from .odds import bits
from .present import Present
from .same import key

WRITE = "Write one question that this answers."
TWIN = ("Change one detail of this question (a name, a number, a place or a date) so that it asks "
        "about something else. Write only the new question.")
LEAST = 6               # a sentence needs this many words to have a question made from it


def _h(*parts) -> str:
    return hashlib.sha256("|".join(str(p) for p in parts).encode()).hexdigest()


def question_in(text: str) -> str:
    """The question in what a belief wrote when asked for one: the first line that has a
    question mark, without anything it put in front ("This passage answers the question:")
    and without quotation marks or asterisks around it. Empty if it wrote none."""
    for line in text.splitlines():
        if "?" not in line:
            continue
        q = line.split("?")[0]
        if ": " in q and len(q.rsplit(": ", 1)[1].split()) >= 3:
            q = q.rsplit(": ", 1)[1]
        return q.strip(" \t\"'*_`“”‘’") + "?"
    return ""


def choose(world, n: int, seed: str = "") -> list:
    """Up to n sentences to make questions from, spread over the pages as evenly as they go."""
    pool = [(p, s) for p in world.passages for s in sentences(p.text) if len(s.split()) >= LEAST]
    pool.sort(key=lambda x: _h(seed, x[0].id, x[1]))
    most = max(1, -(-n // max(len(world.passages), 1)))         # no page gives more than its share
    taken, out = {}, []
    for p, s in pool:
        if taken.get(p.id, 0) < most:
            taken[p.id] = taken.get(p.id, 0) + 1
            out.append((p, s))
    out.sort(key=lambda x: _h(seed, "which", x[0].id, x[1]))
    return out[:n]


def draw(pairs: list, keys, steps: int = 80) -> dict | None:
    """One unit from (numbers, right) pairs: what a bit is worth, and the start. None if it
    cannot be drawn (too few, or all right, or all wrong)."""
    xs = [sum(bits(n[k]) for k in keys) for n, _ in pairs]
    ys = [1.0 if ok else 0.0 for _, ok in pairs]
    if len(xs) < 20 or sum(ys) < 3 or sum(ys) > len(ys) - 3:
        return None
    a, c = 0.0, 0.0
    for _ in range(steps):
        g0 = g1 = h00 = h01 = h11 = 0.0
        for x, y in zip(xs, ys):
            z = max(min(a * x + c, 30.0), -30.0)
            p = 1.0 / (1.0 + math.exp(-z))
            g0 += (p - y) * x
            g1 += p - y
            w = p * (1.0 - p)
            h00 += w * x * x
            h01 += w * x
            h11 += w
        h00 += 1e-6
        h11 += 1e-6
        det = h00 * h11 - h01 * h01
        if abs(det) < 1e-12:
            break
        da, dc = (h11 * g0 - h01 * g1) / det, (h00 * g1 - h01 * g0) / det
        a, c = a - da, c - dc
        if abs(da) + abs(dc) < 1e-9:
            break
    ln2 = math.log(2.0)
    return {"keys": list(keys), "together": True, "weights": [round(a / ln2, 4)],
            "start": round(c / ln2, 4), "looks": len(xs), "right": int(sum(ys))}


def own_unit(belief, world, pick: str = "words", witnesses=("yes",), n: int = 40,
             looks: int = 2, seed: str = "", log=None) -> dict:
    """The unit this belief draws for itself on these pages. Returns
    {"tare": ... or None, "made": questions made, "twins": ..., "looks": ..., "right": ...}."""
    mind = Wake(belief, world, Present(), point={"pick": pick, "witnesses": tuple(witnesses)})
    pairs, kinds, made, twins, wrote = [], [], 0, 0, []

    def see(kind: str, question: str, pages: list, source, sentence) -> list:
        said = []
        for page in pages:
            at = mind._point(question, page)
            if at["at"] is None or any(k not in at["witnesses"] for k in witnesses):
                continue
            right = bool(sentence) and page.source == source and at["sentence"] == sentence
            pairs.append((at["witnesses"], right))
            kinds.append("right place" if right else kind)
            said.append({"source": page.source, "sentence": at["sentence"], "right": right,
                         **{k: round(v, 4) for k, v in at["witnesses"].items()}})
        return said

    for page, sentence in choose(world, n, seed):
        q = question_in(belief.expect(mind._under(sentence, WRITE), 48, others=False).text)
        if not q or len(key(q)) < 2:
            continue
        made += 1
        ranked = world.pages(q, most=looks + 4)
        it = {"from": sentence, "question": q,
              "here": see("another sentence or page", q, ranked[:looks], page.source, sentence)}
        see("its page gone", q, [p for p in ranked if p.source != page.source][:looks], None, None)
        twin = question_in(belief.expect(mind._under("", f"Question: {q}\n{TWIN}"), 48,
                                         others=False).text)
        if twin and len(key(twin)) >= 2 and key(twin) != key(q):
            twins += 1
            it["twin"] = twin
            # A twin is counted only where it was made: on the page its question came from.
            # There the place it points at is known to be wrong. On any other page the changed
            # question may have a true answer (in a town, another place's opening time), and
            # counting that as wrong taught the mind its yes was worth nothing (NOTES.md).
            it["twin_seen"] = see("its near twin", twin,
                                  [p for p in world.pages(twin, most=looks) if p.source == page.source],
                                  None, None)
        wrote.append(it)
        if log is not None:
            log(f"made {made}: {q[:70]}")
    tare = draw(pairs, witnesses)
    return {"tare": tare, "made": made, "twins": twins, "looks": len(pairs),
            "right": sum(1 for _, ok in pairs if ok), "pick": pick, "witnesses": list(witnesses),
            "in_view_at_most": MOST, "at_each_standard": rates(pairs, kinds, tare),
            # what it wrote and what it then said, so that a person can read whether its near
            # twins were near twins (in the towns, the first time, nobody could: NOTES.md)
            "what_it_made": wrote}


def rates(pairs: list, kinds: list, tare: dict | None, standards=(0.67, 0.75, 0.9)) -> dict:
    """What the unit means in counts that need nobody's guess about what will be asked: at each
    standard, of the right places it met how many it would vouch for, and of each kind of
    wrong place (its own near twins above all) how many would get past it. A chance of being
    right depends on how often the asker asks about a near twin, which the mind cannot know.
    These rates are its own."""
    if not tare:
        return {}
    from .odds import chance, real
    out = {}
    for s in standards:
        row = {}
        for kind in ("right place", "its near twin", "its page gone", "another sentence or page"):
            mine = [n for (n, _), k in zip(pairs, kinds) if k == kind]
            row[kind] = f"{sum(1 for n in mine if chance(real(n, tare)) >= s)} of {len(mine)}"
        out[str(s)] = row
    return out
