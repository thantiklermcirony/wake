"""The loop, in the first person.

    1. I hold a small present, in my own words.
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
              a line of its present, or the sentence it read it in

Being sure is not grounds. A small model holding "who manages the boathouse"
will answer "who manages the theatre" with the same name, and be sure. And
holding a full present makes it less sure of things it knows that have
nothing to do with it. So the present speaks only through a line that is
about the question. If no line is, the mind answers from belief alone, as
if it held nothing. A page is read on its own, with nothing else in view.
The sentence the answer was read in is then found by code and checked
three ways before the answer is called read, and so is a line of the
present before it is spoken from. And what it says from belief alone it
must also say it knows for a fact.
"""
from __future__ import annotations

import math
import re
import time
from dataclasses import dataclass, field

from .belief import Belief
from .odds import chance, real
from .present import Present
from .same import key, same_for, value
from .world import Passage, World

SELF = "You are a careful assistant."
NOTES = "These are your own notes of things you have found out:"
READ = "You have just read:"
TAIL = "Give your best answer in as few words as possible, with no sentence around it."
CHECK = ("Does what you have just read state that answer to that question? "
         "Answer Yes or No.")
KNOW = "Is that answer something you know for a fact, and not a guess? Answer Yes or No."
CLAIM = "Write the question and its answer as one plain statement."
SAYS = "Does what you have just read say that? Answer Yes or No."
CAN = "Can this question be answered from what you have just read? Answer Yes or No."
POINT = ("Which numbered sentence answers the question? "
         "Reply with its number only, or 0 if none of them answers it.")
ANSWERS = "Does what you have just read answer this question? Answer Yes or No."
MOST = 9                # sentences numbered at one time, so that each number is one digit

_SENTENCE_END = re.compile(r"(?<=[.!?])\s+")


def sentences(text: str) -> list:
    """A page as its sentences. These are the places an answer can be."""
    return [s.strip() for s in _SENTENCE_END.split(text or "") if s.strip()]


def shared(question: str, sents: list) -> list:
    """For each sentence, how many of the question's words it has. No model is asked."""
    asked = key(question)
    return [len(asked & key(s)) for s in sents]


def shares(belief: Belief, question: str, sents: list) -> dict:
    """The chance the belief gives to each sentence, and to none of them, as what answers
    the question: the sentences numbered, and the first word of its reply read as a number.
    More than nine sentences are numbered nine at a time."""
    share, none, mass = [0.0] * len(sents), [], []
    for a in range(0, len(sents), MOST):
        window = sents[a:a + MOST]
        shown = f"{READ}\n" + "\n".join(f"{i + 1}. {x}" for i, x in enumerate(window)) + "\n\n"
        p = belief.begins([{"role": "system", "content": SELF},
                           {"role": "user", "content": shown + f"Question: {question}\n{POINT}",
                            "keep": len(shown)}],
                          [str(i) for i in range(len(window) + 1)])
        total = sum(p)
        mass.append(total)
        if total <= 0:
            none.append(1.0)
            continue
        none.append(p[0] / total)
        for i in range(len(window)):
            share[a + i] = p[i + 1] / total
    return {"none": min(none) if none else 1.0, "share": share, "mass": min(mass) if mass else 0.0}


def sentence_of(question: str, answer: str, text: str) -> str | None:
    """The sentence of a page an answer was read in: the one holding the most
    of what the answer adds to the question, and then the most of the question."""
    want, asked = value(answer, question), key(question)
    best, rank = None, (0, 0)
    for sentence in _SENTENCE_END.split(text):
        words = key(sentence)
        r = (len(want & words), len(asked & words))
        if r[0] and r > rank:
            best, rank = sentence.strip(), r
    return best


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
    sentence: str | None = None     # the sentence it read it in, copied from the page
    first: str = ""                 # what it expected before anything else happened
    first_sure: float = 0.0
    looks_before_expecting: int = 0     # must be 0: the expectation did not look
    leaned: str | None = None       # the question of the line it spoke from, if it held up
    note_checks: list = field(default_factory=list)   # lines it checked against the question
    set_aside: int = 0              # 1 if it held notes and none was about the question
    knows: float | None = None      # speaking from belief alone: does it say it knows this?
    in_doubt: bool = False          # the line it spoke from was read somewhere that has changed
    looked: list = field(default_factory=list)    # one entry per page read, in order
    closest: dict | None = None     # not sure enough to say: the nearest place it found, for the asker to look at
    glance: list | None = None      # about to speak from belief alone with files in reach: could a page answer it?
    shown: dict | None = None       # the sentence of a page it put in front of the asker, vouched for or handed over,
                                    # and the bits its unit gave it: what a yes or no from the asker is about
    bits: float | None = None       # how much looking changed its mind; None if it did not look
    events: list = field(default_factory=list)    # what this did to the present
    present_size: int = 0
    seconds: float = 0.0
    cost: dict = field(default_factory=dict)


class Wake:
    def __init__(self, belief: Belief, world: World | None = None,
                 present: Present | None = None, standard: float = 0.75, looks: int = 2,
                 keep_bits: float = 3.0, grounded: bool = True, says: float = 0.97,
                 knows: float | None = 0.8, believe: bool = True,
                 together: float | None = 0.9, leeway: float = 0.8, measure: bool = False,
                 words: int = 24, point: dict | None = None, tare: dict | None = None):
        self.belief = belief
        self.world = world              # None: there is nothing to look at
        self.present = present if present is not None else Present()
        self.standard = standard        # how sure it must be before it says so
        self.looks = looks              # how many pages it may read for one question, one at a time
        self.keep_bits = keep_bits      # a look must change its mind this much to be kept
        self.grounded = grounded        # check that what it speaks from is about the question
        self.says = says                # how firmly that check must say yes
        self.knows = knows              # what it merely believes: it must say it knows it, this firmly
        self.believe = believe          # False: it never says a thing from belief alone
        self.together = together        # a reading is checked three ways; together they must reach this
        self.leeway = leeway            # an answer that has passed the three checks needs this share of the standard
        self.measure = measure          # for study: take every number for every look. It changes nothing it does.
        self.words = words
        # None: a page is read by writing an answer and checking it. Otherwise the answer is taken
        # to be on the page already, and reading is pointing at the sentence it is in:
        #   {"pick": "words" or "point", "witnesses": ("yes", "can", "share"), "tare": {...}, "hand_over": 0.1}
        self.point = point
        # None: a reading must pass the lines above (drawn by hand, for one model). With the
        # belief's tare (wake/odds.py, gates/weigh.py) its four numbers are added as odds into
        # one chance of being right, and a reading is said when that chance is the standard
        # asked for. Lines of the present and what it merely believes are judged as before.
        self.tare = tare

    # ------------------------------------------------------- what it sees
    def view(self, question: str, page=None, alone: bool = False) -> list:
        """What the model reads before it answers.

        With a page: itself and that page only, because what it reads should
        not be coloured by what it holds. Alone: itself only. Otherwise:
        itself and all it holds."""
        ask = f"Question: {question}\n{TAIL}"
        if page is not None:
            shown = f"{READ}\n[{page.source}] {page.text}\n\n"
            return [{"role": "system", "content": SELF},
                    {"role": "user", "content": shown + ask, "keep": len(shown)}]
        notes = "" if alone else self.present.text()
        return [{"role": "system", "content": SELF + (f"\n\n{NOTES}\n{notes}" if notes else "")},
                {"role": "user", "content": ask}]

    @staticmethod
    def check(question: str, answer: str, shown: str) -> list:
        """Is this (a line of the present, or a page) about what was asked?"""
        shown = f"{READ}\n{shown}\n\n"
        return [{"role": "system", "content": SELF},
                {"role": "user", "content": shown + f"Question: {question}\nAnswer: {answer}\n{CHECK}",
                 "keep": len(shown)}]

    @staticmethod
    def know(question: str, answer: str) -> list:
        """Speaking from belief alone: does it say it knows this?"""
        return [{"role": "system", "content": SELF},
                {"role": "user", "content": f"Question: {question}\nAnswer: {answer}\n{KNOW}"}]

    @staticmethod
    def _under(shown: str, tail: str) -> list:
        """Something read at the top (kept in mind) and a question under it."""
        shown = f"{READ}\n{shown}\n\n" if shown else ""
        return [{"role": "system", "content": SELF},
                {"role": "user", "content": shown + tail, "keep": len(shown)}]

    def stated(self, question: str, answer: str) -> str:
        """The question and its answer as one plain statement, in the model's own words."""
        return self.belief.expect(
            self._under("", f"Question: {question}\nAnswer: {answer}\n{CLAIM}"), 48,
            others=False).text

    def angles(self, question: str, answer: str, source: str, sentence: str | None,
               page: str, every: bool = False, firm: bool = True) -> dict:
        """Three ways of asking whether something read gives this answer to this question.

        On real text one yes-or-no is right about all but one part of a
        question, so the same thing is asked three ways:

            can         can the question be answered from the page at all?
            says        does the sentence state this answer to this question?
            claim_says  the question and answer written as one plain statement
                        (`claim`): does the sentence say that?

        `together` is the mean of the three. Unless `every`, it stops as soon
        as the reading cannot pass, and what was not asked is left as None.
        `firm`: the second must itself be a firm yes (see `passes`).
        """
        out = {"can": None, "says": None, "claim": None, "claim_says": None, "together": None}
        shown = f"[{source}] {sentence or page}"
        three = self.together is not None
        if three:                       # first, while the page is still in mind
            out["can"] = self.belief.yes(
                self._under(f"[{source}] {page}", f"Question: {question}\n{CAN}"))
            if not every and out["can"] < 3 * self.together - 2:
                return out
        out["says"] = self.belief.yes(self.check(question, answer, shown))
        if not three or (not every and firm and out["says"] < self.says):
            return out
        if not every and (out["can"] + out["says"] + 1) / 3 < self.together:
            return out                  # the third could not bring the three up to the line
        out["claim"] = self.stated(question, answer)
        out["claim_says"] = self.belief.yes(
            self._under(shown, f"Statement: {out['claim']}\n{SAYS}"))
        out["together"] = (out["can"] + out["says"] + out["claim_says"]) / 3
        return out

    def passes(self, angles: dict, firm: bool = True) -> bool:
        """The three together must be near one. For a sentence read off a page
        the second must also be a firm yes on its own (`firm`): on real text
        that line halves what gets through for a small model. For a line of
        the present it is not asked: in two samples of towns it refused right
        lines and stopped no wrong one that the three together did not stop."""
        if angles["says"] is None:
            return False
        if (firm or self.together is None) and angles["says"] < self.says:
            return False
        return self.together is None or (
            angles["together"] is not None and angles["together"] >= self.together)

    def _read_right(self, question: str, read, page, look: dict) -> bool:
        """Has it grounds for what it took from this page? The sentence the
        answer came from is found by code, because a page can state the same
        thing about something else."""
        look["sentence"] = sentence_of(question, read.text, page.text)
        if not self.grounded:
            return True
        look.update(self.angles(question, read.text, page.source, look["sentence"], page.text,
                                every=self.measure))
        if self.passes(look):
            return True
        look["stopped"] = (
            "can" if look["says"] is None or (
                self.together is not None and look["can"] < 3 * self.together - 2) else
            "says" if look["says"] < self.says else "together")
        return False

    def _point(self, question: str, page) -> dict:
        """Reading as pointing. A page of N sentences leaves N + 1 possibilities: the answer is
        in one of them, or it is not here. A sentence is picked (by the words it shares with the
        question, or by the belief choosing a number), and the belief is then asked about that
        one place. What it says is weighed by its tare into a chance that the place is right.
        Nothing is written, so nothing can be made up."""
        cfg = self.point
        sents = sentences(page.text)
        out = {"n": len(sents), "at": None, "sentence": None, "witnesses": {}, "bits": None, "chance": 0.0}
        if not sents:
            return out
        names = tuple(cfg.get("witnesses", ("yes", "can")))
        pick, chosen = cfg.get("pick", "words"), None
        if pick == "point" or "share" in names:
            chosen = shares(self.belief, question, sents)
            out["none"] = chosen["none"]
        if pick == "point":
            at = max(range(len(sents)), key=lambda i: chosen["share"][i])
        else:
            # likeness narrows: the sentences with the most of the question's words
            words = shared(question, sents)
            top = max(words)
            if top == 0:
                return out                              # nothing here has a word of the question
            tied = [i for i, n in enumerate(words) if n == top]
            out["tied"] = len(tied)
            at = tied[0]
            if len(tied) > 1 and pick == "words+point":
                # and where words cannot tell them apart, the belief chooses among those
                among = chosen or shares(self.belief, question, [sents[i] for i in tied])
                at = max(tied, key=lambda i: among["share"][i if chosen else tied.index(i)])
        out["at"], out["sentence"] = at, sents[at]
        for name in names:
            if name == "yes":
                out["witnesses"]["yes"] = self.belief.yes(self._under(
                    sents[at], f"Question: {question}\n{ANSWERS}"))
            elif name == "can":
                out["witnesses"]["can"] = self.belief.yes(self._under(
                    f"[{page.source}] {page.text}", f"Question: {question}\n{CAN}"))
            elif name == "share":
                out["witnesses"]["share"] = chosen["share"][at]
        tare = cfg.get("tare")
        if tare:
            out["bits"] = real(out["witnesses"], tare)
            out["chance"] = chance(out["bits"])
        return out

    def _about(self, question: str, said, line, res: Answer) -> bool:
        """Is the line it is speaking from about the question? Asked the same
        three ways as a sentence it read: a line about another place can pass
        any one of them, and in the towns none passed all three."""
        if line.q == question or not self.grounded:
            return True
        a = self.angles(question, said.text, "your notes", None, f"{line.q} {line.a}",
                        every=self.measure, firm=False)
        res.note_checks.append({"q": line.q, "a": line.a, "said": said.text, **a,
                                "passes": self.passes(a, firm=False)})
        return self.passes(a, firm=False)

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
        stood = self.view(question)
        first = self.belief.expect(stood, self.words)
        res.first, res.first_sure = first.text, first.sure
        res.looks_before_expecting = (world.touched if world is not None else 0) - touched
        if on_expect is not None:
            on_expect(res)

        # My present speaks only through a line that is about the question.
        # If I am not speaking from such a line, I answer from belief alone.
        said, lean = first, present.leaned(question, first.text)
        if lean is not None and not self._about(question, first, lean, res):
            lean = None
        if lean is None and present.lines and self.grounded:
            res.set_aside = 1
            stood = self.view(question, alone=True)
            said = self.belief.expect(stood, self.words)
        res.leaned = lean.q if lean is not None else None

        # a glance: has anywhere I read this changed since?
        if world is not None:
            world.refresh()
        doubt = bool(lean is not None and world is not None and not self._stands(lean))
        res.in_doubt = doubt

        # How sure it is counts wordings, so it is a floor. An answer that stands
        # on a line or a sentence asked three ways needs less of it than one that
        # stands on belief alone.
        held = round(standard * self.leeway, 6) if self.grounded else standard

        # what I merely believe has no line and no page behind it
        believed = self.believe
        if lean is None and believed and self.knows is not None and said.sure >= standard:
            res.knows = self.belief.yes(self.know(question, said.text))
            believed = res.knows >= self.knows
        enough = said.sure >= held if lean is not None else (believed and said.sure >= standard)

        # 3. sure enough? If not, look where I expect the answer: one page at
        # a time, each read on its own, until one settles it or the looks run out.
        before, pages, settled, surest, nearest, weighed = said, [], None, None, None, None
        if world is not None and looks > 0 and (doubt or not enough):
            for page in world.pages(question, first=list(lean.where) if doubt else (),
                                    most=looks):
                seen = self.view(question, page)
                if not self.belief.fits(seen, self.words + 16):
                    continue
                pages.append(page)
                if self.point is not None:
                    # the answer is on the page already, or it is not here: point, do not write
                    found = self._point(question, page)
                    look = {"source": page.source, "said": "", "sure": 0.0, "p": 0.0, "others": [],
                            "says": None, "sentence": found["sentence"], "stopped": None,
                            "pointed": found}
                    res.looked.append(look)
                    if found["at"] is not None and (nearest is None or found["chance"] > nearest[0]["chance"]):
                        nearest = (found, page)
                    if found["at"] is None or found["chance"] < standard:
                        look["stopped"] = "point"
                        continue
                    # sure of the place: the words of the answer are read off that one sentence
                    read = self.belief.expect(
                        self.view(question, Passage(page.id, page.source, found["sentence"])), self.words)
                    look.update(said=read.text, sure=read.sure, p=read.p,
                                others=[[t, p] for t, p in read.others])
                    settled, said = page, read
                    res.sentence = found["sentence"]
                    break
                read = self.belief.expect(seen, self.words)
                look = {"source": page.source, "said": read.text, "sure": read.sure,
                        "p": read.p, "others": [[t, p] for t, p in read.others],
                        "says": None, "sentence": None, "stopped": None}
                res.looked.append(look)
                if surest is None or read.sure > surest.sure:
                    surest = read
                if self.tare is not None:
                    # every number is taken, and together they are a chance of being right
                    look["sentence"] = sentence_of(question, read.text, page.text)
                    look.update(self.angles(question, read.text, page.source,
                                            look["sentence"], page.text, every=True))
                    look["bits"] = real(look, self.tare)
                    look["chance"] = chance(look["bits"])
                    if look["chance"] < standard:
                        look["stopped"] = "chance"
                        continue
                    settled, said, weighed = page, read, look["chance"]
                    res.sentence = look["sentence"]
                    break
                if read.sure < held:
                    look["stopped"] = "sure"
                    if self.measure and self.grounded:      # what the checks would have said
                        look["sentence"] = sentence_of(question, read.text, page.text)
                        look.update(self.angles(question, read.text, page.source,
                                                look["sentence"], page.text, every=True))
                    continue
                if not self._read_right(question, read, page, look):
                    continue
                settled, said = page, read
                res.sentence = look["sentence"]
                break
            if settled is None and surest is not None:
                said = surest                           # its best guess from what it read
            if settled is None and nearest is not None and \
                    nearest[0]["chance"] >= self.point.get("hand_over", 0.1):
                # not sure enough to say so itself: the nearest place, for the asker to look at
                res.closest = {"source": nearest[1].source, "sentence": nearest[0]["sentence"],
                               "chance": nearest[0]["chance"]}
        if pages or doubt:
            res.resolved = settled is not None
            res.grounds = "read" if res.resolved else "none"
            res.source = settled.source if settled is not None else None
        else:
            res.resolved = enough
            res.grounds = ("present" if lean is not None else "belief") if enough else "none"
        res.said, res.sure = said.text, (weighed if weighed is not None else said.sure)

        # 4. fold in what the look taught me.
        if pages:
            # how much of what I expected before looking already said this?
            prior = sum(p for text, p in [(before.text, before.p)] + list(before.others)
                        if same_for(question, text, said.text))
            if said.tokens:
                prior = max(prior, math.exp(self.belief.score(stood, said.tokens)))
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
