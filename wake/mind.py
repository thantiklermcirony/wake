"""The loop, in the first person.

    1. I hold a small present, in my own words. All of it is in view, always.
    2. I want to know something. I say what I expect, and I know how sure I am.
    3. If I am sure enough for the question, I say so. If not, I look where I
       expect the answer, and stop when I am sure enough, or say I can't tell.
    4. What a look taught me I fold into my present. When it is full, I let
       go of what I would miss least.

Nothing is consulted before the first expectation: it comes from the model
and the saved present only, so it is a real prediction.

Three things are measured, all in the model's own probabilities, and they
are not the same thing:

    sure      the share of what it might say that says the same thing
    bits      how much a look changed its mind about what it ended up saying
    grounds   whether what it is speaking from is about what was asked:
              the line of its present it leaned on, or the page it read

Being sure is not grounds. A small model holding "who manages the boathouse"
will answer "who manages the theatre" with the same name, and be sure. So a
line it leans on is checked against the question. If it is about something
else, the mind sets its notes aside and asks what it would say on its own.
And a page is read on its own, with nothing else in view, and checked the
same way before the answer is called read.
"""
from __future__ import annotations

import math
import time
from dataclasses import dataclass, field

from .belief import Belief
from .present import Present
from .same import same_for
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
    resolved: bool = False          # sure enough, with grounds, for the standard asked
    standard: float = 0.0
    grounds: str = "none"           # "belief", "present", "read" or "none"
    source: str | None = None       # where it read it, when it did
    first: str = ""                 # what it expected before anything else happened
    first_sure: float = 0.0
    looks_before_expecting: int = 0     # must be 0: the expectation did not look
    leaned: str | None = None       # the question of the line it spoke from, if it held up
    note_checks: list = field(default_factory=list)   # lines it checked against the question
    set_aside: int = 0              # 1 if the line it spoke from was about something else
    in_doubt: bool = False          # the line it spoke from was read somewhere that has changed
    looked: list = field(default_factory=list)    # one entry per page read, in order
    bits: float | None = None       # how much looking changed its mind; None if it did not look
    events: list = field(default_factory=list)    # what this did to the present
    present_size: int = 0
    seconds: float = 0.0
    cost: dict = field(default_factory=dict)


class Wake:
    def __init__(self, belief: Belief, world: World | None = None,
                 present: Present | None = None, standard: float = 0.75, looks: int = 3,
                 keep_bits: float = 3.0, grounded: bool = True, says: float = 0.97,
                 words: int = 24):
        self.belief = belief
        self.world = world              # None: there is nothing to look at
        self.present = present if present is not None else Present()
        self.standard = standard        # how sure it must be before it says so
        self.looks = looks              # how many pages it may read for one question, one at a time
        self.keep_bits = keep_bits      # a look must change its mind this much to be kept
        self.grounded = grounded        # check that what it speaks from is about the question
        self.says = says                # how firmly that check must say yes
        self.words = words

    # ------------------------------------------------------- what it sees
    def view(self, question: str, pages=(), aside=()) -> list:
        """What the model reads before it answers. Without a page: itself and
        all it holds (but for lines set aside). With a page: itself and that
        page only, because what it reads should not be coloured by what it holds."""
        ask = f"Question: {question}\n{TAIL}"
        if pages:
            shown = "\n".join(f"[{p.source}] {p.text}" for p in pages)
            return [{"role": "system", "content": SELF},
                    {"role": "user", "content": f"{READ}\n{shown}\n\n{ask}"}]
        notes = self.present.text(aside)
        return [{"role": "system", "content": SELF + (f"\n\n{NOTES}\n{notes}" if notes else "")},
                {"role": "user", "content": ask}]

    @staticmethod
    def check(question: str, answer: str, shown: list) -> list:
        """Is this (a line of the present, or pages) about what was asked?"""
        body = (f"{READ}\n" + "\n".join(shown)
                + f"\n\nQuestion: {question}\nAnswer: {answer}\n{CHECK}")
        return [{"role": "system", "content": SELF}, {"role": "user", "content": body}]

    def _lean(self, question: str, said, aside: list, res: Answer) -> tuple:
        """The line it is speaking from, and whether that line is about the question."""
        line = self.present.leaned(question, said.text, skip=aside)
        if line is None or line.q == question or not self.grounded:
            return line, True
        says = self.belief.yes(self.check(question, said.text,
                                          [f"[your notes] {line.q} {line.a}"]))
        res.note_checks.append({"q": line.q, "a": line.a, "said": said.text, "says": says})
        return line, says >= self.says

    def _stands(self, line) -> bool:
        """Does anywhere this line was read still stand unchanged? (A place the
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

        # Am I speaking from a line that is about something else? Then it is
        # not grounds: set my notes aside and ask what I would say on my own.
        said = first
        lean, about = self._lean(question, said, [], res)
        if lean is not None and not about:
            res.set_aside = 1
            lean = None
            said = self.belief.expect(self.view(question, aside=present.lines), self.words)
        res.leaned = lean.q if lean is not None else None

        # a glance: has anywhere I read this changed since?
        if world is not None:
            world.refresh()
        doubt = bool(lean is not None and world is not None and not self._stands(lean))
        res.in_doubt = doubt

        # 3. sure enough? If not, look where I expect the answer: one page at
        # a time, each read on its own, until one settles it or the looks run out.
        pages, settled, surest = [], None, None
        if world is not None and looks > 0 and (doubt or said.sure < standard):
            for page in world.pages(question, first=list(lean.where) if doubt else (),
                                    most=looks):
                seen = self.view(question, [page])
                if not self.belief.fits(seen, self.words + 8):
                    continue
                pages.append(page)
                read = self.belief.expect(seen, self.words)
                look = {"source": page.source, "said": read.text, "sure": read.sure,
                        "says": None}
                res.looked.append(look)
                if surest is None or read.sure > surest.sure:
                    surest = read
                if read.sure < standard:
                    continue
                if self.grounded:
                    look["says"] = self.belief.yes(self.check(
                        question, read.text, [f"[{page.source}] {page.text}"]))
                    if look["says"] < self.says:
                        continue
                settled, said = page, read
                break
            if settled is None and surest is not None:
                said = surest                           # its best guess from what it read
        if pages or doubt:
            res.resolved = settled is not None
            res.grounds = "read" if res.resolved else "none"
            res.source = settled.source if settled is not None else None
        else:
            res.resolved = said.sure >= standard
            res.grounds = ("present" if lean is not None else "belief") if res.resolved else "none"
        res.said, res.sure = said.text, said.sure

        # 4. fold in what the look taught me.
        if pages:
            # how much of what I expected at first already said this?
            prior = sum(p for text, p in [(first.text, first.p)] + list(first.others)
                        if same_for(question, text, said.text))
            if said.tokens:
                prior = max(prior, math.exp(self.belief.score(before, said.tokens)))
            res.bits = math.log2(max(said.sure, 1e-12) / max(prior, 1e-12))
        if res.resolved and settled is not None:
            src, stamp = settled.source, world.stamp(settled.source)
            if lean is not None and same_for(question, said.text, lean.a):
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
