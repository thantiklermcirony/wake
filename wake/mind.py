"""The loop, in the first person.

    1. I hold a small present, in my own words. All of it is in view, always.
    2. I want to know something. I say what I expect, and I know how sure I am.
    3. If I am sure enough for the question, I say so. If not, I look where I
       expect the answer, and stop when I am sure enough, or say I can't tell.
    4. What a look taught me I fold into my present. When it is full, I let
       go of what I would miss least.

Nothing is consulted before the first expectation: it comes from the model
and the saved present only, so it is a real prediction. After it, the mind
glances at the world (have the places I read changed?) and, only if it needs
to, reads.

Two things are measured, both in the model's own probabilities:

    sure   the share of what it might say that says the same thing
    bits   how much a look changed its mind about what it ended up saying

and one thing is checked before it calls something read: that the page it
read states the answer it took from it.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field

from .belief import Belief, LN2
from .present import Present
from .same import key, same
from .world import World

SELF = "You are a careful assistant."
NOTES = "These are your own notes of things you have found out:"
READ = "You have just read:"
TAIL = "Give your best answer in as few words as possible, with no sentence around it."
CHECK = ("Does what you have just read state that answer to that question? "
         "Answer Yes or No.")

KEPT = "kept"              # a look taught it something; it is in the present now
EXPECTED = "expected"      # a look taught it nothing new
STILL_SO = "still_so"      # the world still says what the present said
CHANGED = "changed"        # the world now says otherwise; the present was corrected
LET_GO = "let_go"          # no longer held


@dataclass
class Answer:
    question: str
    said: str = ""                  # what it says
    sure: float = 0.0               # how sure it is of that, 0 to 1
    resolved: bool = False          # sure enough for the standard that was asked
    standard: float = 0.0
    grounds: str = "none"           # "belief", "present", "read" or "none"
    source: str | None = None       # where it read it, when it did
    first: str = ""                 # what it expected before looking
    first_sure: float = 0.0
    looks_before_expecting: int = 0     # must be 0: the expectation did not look
    in_doubt: bool = False          # it leaned on a line whose source has changed
    looked: list = field(default_factory=list)    # one entry per look, in order
    bits: float | None = None       # how much looking changed its mind; None if it did not look
    events: list = field(default_factory=list)    # what this did to the present
    present_size: int = 0
    seconds: float = 0.0
    cost: dict = field(default_factory=dict)


class Wake:
    def __init__(self, belief: Belief, world: World | None = None,
                 present: Present | None = None, standard: float = 0.75, looks: int = 3,
                 keep_bits: float = 3.0, grounded: bool = True, says: float = 0.5,
                 words: int = 24):
        self.belief = belief
        self.world = world              # None: there is nothing to look at
        self.present = present if present is not None else Present()
        self.standard = standard        # how sure it must be before it says so
        self.looks = looks              # how many pages it may read for one question
        self.keep_bits = keep_bits      # a look must change its mind this much to be kept
        self.grounded = grounded        # check that the page states what was taken from it
        self.says = says
        self.words = words

    # ------------------------------------------------------- what it sees
    def _self(self, aside=()) -> dict:
        notes = self.present.text(aside)
        return {"role": "system",
                "content": SELF + (f"\n\n{NOTES}\n{notes}" if notes else "")}

    @staticmethod
    def _read(pages) -> str:
        return READ + "\n" + "\n".join(f"[{p.source}] {p.text}" for p in pages) + "\n\n"

    def view(self, question: str, pages=(), aside=()) -> list:
        body = (self._read(pages) if pages else "") + f"Question: {question}\n{TAIL}"
        return [self._self(aside), {"role": "user", "content": body}]

    def check(self, question: str, answer: str, pages, aside=()) -> list:
        body = self._read(pages) + f"Question: {question}\nAnswer: {answer}\n{CHECK}"
        return [self._self(aside), {"role": "user", "content": body}]

    def _stands(self, line) -> bool:
        """Does anywhere this line was met still stand unchanged? (A place the
        world cannot speak for, such as a folder that is away, counts.)"""
        if not line.where:
            return True
        return any(self.world.stamp(s) in (v, None) for s, v in line.where.items())

    # ------------------------------------------------------------ the loop
    def ask(self, question: str, standard: float | None = None, looks: int | None = None,
            now: float | None = None, on_expect=None) -> Answer:
        t0 = time.time()
        now = t0 if now is None else now
        standard = self.standard if standard is None else standard
        looks = self.looks if looks is None else looks
        world, present = self.world, self.present
        res = Answer(question=question, standard=standard)
        touched = world.touched if world is not None else 0

        # 2. what I expect, from what I am and what I hold. Nothing is looked at.
        before = self.view(question)
        first = self.belief.expect(before, self.words)
        res.first, res.first_sure = first.text, first.sure
        res.looks_before_expecting = (world.touched if world is not None else 0) - touched
        if on_expect is not None:
            on_expect(res)
        lean = present.leaned(question, first.text)

        # a glance: has anywhere I read this changed since?
        if world is not None:
            world.refresh()
        doubt = bool(lean is not None and world is not None and not self._stands(lean))
        res.in_doubt = doubt
        aside = [lean] if doubt else []

        # 3. sure enough? If not, look where I expect the answer.
        said, pages, settled = first, [], None
        if world is not None and looks > 0 and (doubt or first.sure < standard):
            for page in world.pages(question, first=list(lean.where) if doubt else (),
                                    most=looks):
                seen = self.view(question, pages + [page], aside)
                if not self.belief.fits(seen, self.words + 8):
                    break
                pages.append(page)
                said = self.belief.expect(seen, self.words)
                look = {"source": page.source, "said": said.text, "sure": said.sure,
                        "says": None}
                res.looked.append(look)
                if said.sure < standard:
                    continue
                if self.grounded:
                    look["says"] = self.belief.yes(
                        self.check(question, said.text, pages, aside))
                    if look["says"] < self.says:
                        continue
                settled = self._read_in(said.text, pages)
                break
        if pages or doubt:
            res.resolved = settled is not None
            res.grounds = "read" if res.resolved else "none"
            res.source = settled.source if settled is not None else None
        else:
            res.resolved = first.sure >= standard
            res.grounds = ("present" if lean is not None else "belief") if res.resolved else "none"
        res.said, res.sure = said.text, said.sure

        # 4. fold in what the look taught me.
        if pages:
            res.bits = ((said.logprob - self.belief.score(before, said.tokens)) / LN2
                        if said.tokens else 0.0)
        if res.resolved and settled is not None:
            src, stamp = settled.source, world.stamp(settled.source)
            if lean is not None and same(said.text, lean.a):
                moved = src not in lean.where
                lean.where = {s: v for s, v in lean.where.items() if world.stamp(s) == v}
                lean.where[src] = stamp
                lean.met = lean.last = now
                res.events.append({"type": STILL_SO, "q": lean.q, "a": lean.a, "source": src,
                                   "was_in_doubt": doubt, "moved": moved})
            elif doubt:
                was = lean.a
                lean.a, lean.where, lean.bits = said.text, {src: stamp}, max(res.bits, 0.0)
                lean.met = lean.last = now
                res.events.append({"type": CHANGED, "q": lean.q, "was": was, "a": lean.a,
                                   "source": src})
            elif res.bits >= self.keep_bits:
                line = present.keep(question, said.text, src, stamp, res.bits, now)
                res.events.append({"type": KEPT, "q": line.q, "a": line.a, "source": src,
                                   "bits": res.bits})
            else:
                res.events.append({"type": EXPECTED, "source": src})
        elif doubt:
            present.let_go(lean)
            res.events.append({"type": LET_GO, "q": lean.q, "a": lean.a,
                               "why": "where it was read has changed and it could not be met again"})
        elif lean is not None and res.resolved:
            lean.used += 1
            lean.last = now
        for line in present.fit(now):
            res.events.append({"type": LET_GO, "q": line.q, "a": line.a, "why": "to make room"})
        present.save()

        res.present_size = present.size()
        res.seconds = time.time() - t0
        res.cost = self.belief.cost()
        return res

    @staticmethod
    def _read_in(answer: str, pages):
        """The page the answer was read in: the first one that has its words."""
        want = key(answer)
        for p in pages:
            if want and want <= key(p.text):
                return p
        return pages[-1]
