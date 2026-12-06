"""The mind that points.

The loop in wake/mind.py lets the model write an answer and then checks what
it wrote. This one takes the answer to be written already: on a page, or in
something it kept. So it has one act, for what it holds and for what it
reads alike:

    of these few statements, which answers the question, or none?

    1. I hold statements: sentences as the world put them, where I read
       them, how sure I was of each, how many times I have met it, and the
       questions it has answered. Nothing I hold is in my own words.
    2. I want to know something. The statements I hold that share words with
       the question come to mind. If one of them answers it, I say what it
       says. If none does, I say what I expect from belief alone.
    3. If I am not sure enough, I look: one page at a time, pointing at the
       sentence the answer is in, until I am sure of a place or the looks
       run out. If I am still not sure, I hand over the nearest place.
    4. The sentence a look taught me I keep, as it stands. When I hold too
       much, I let go of what I would miss least.

Likeness is only the cue: it brings a few statements into view, never more
than nine. Where the words cannot tell them apart the belief chooses among
them. Whether the one chosen is the answer is settled at the statement, by
asking the belief about that one place and weighing what it says with the
belief's own tare (wake/odds.py). The words of an answer are read off one
sentence with nothing else in view, after the place is settled, so nothing
can be made up and two places cannot be mixed.

Remembering and reading are the same act here. The present is a short page
in the world's own words, and it is read the way any page is.

One setting changes how a page of the world is read, and nothing else:
`point={"read": "written", ...}` with the belief's unit given as `tare`. The
mind then reads a page as the loop in wake/mind.py does with a unit: it
writes an answer, takes its four numbers, and says the reading at the chance
asked for. What it keeps is still the world's own sentence, the one the
answer was read in, found by code: the sentence that holds the words its
answer adds to the question, or, where no sentence holds them ("Yes", or
"Belgium" for "King of the Belgians"), the sentence nearest the statement it
writes of its answer. If no sentence shares a word with that statement there
is no place, and nothing is said. What it holds it still remembers by
pointing.

With `point={"recall": "written", ...}` as well, remembering is that same
act and no other: the few statements a question brings to mind are put in
front of it together as a short page, it writes its answer, and the
statement that answer was read in is weighed with the same unit. Then the
answer it expects is the cue to the place in what it holds, as it is on a
page. (In practice. The mind in the fifth frozen life remembers by pointing.)

What it merely believes has nothing behind it, so the world outranks it
wherever the world speaks. With files in reach it glances first: can any of
the pages nearest the question answer it? If none can, it says what it
believes, as belief. If one can, it reads as it would for anything else.
Sure of what it read, it says that. Not sure of it, it still says what it
believed if what it read at a place on the page says the same (two views,
one thing), or if no place is worth even one chance in ten. Otherwise the
belief stays unsaid. In the fifth frozen life ten of thirteen wrong answers
were beliefs said with the file about the very thing lying unread (NOTES.md).

When the file a statement came from has changed, the mind looks again, and
if the same sentence is still there it is still so, by the words alone.

One more setting, tried in practice only and off unless asked for:
`point={"pieces": ...}` (wake/pieces.py). At a sentence it has read an answer
from, each piece of the question is taken away in turn and written back with
only that sentence and the answer in view, and a program judges what came
back. "measure" writes that down and decides as before. "licence" also acts
on it: if a number or a name came back as the sentence's other one, the
reading is not vouched for, however sure the four numbers were; and if every
piece came back (a word may come back as other words that mean the same), a
reading under the line is carried to the line and vouched for there.
Tried in eight towns (PREREG/SWAP-2.md) and it made the mind worse: it
vouched for 29 of 256 false questions where the mind without it vouched for
one. It is kept only so that practice can be run again. Do not turn it on.

And one more, tried in practice and off unless asked for:
`point={"second": True}`. A page read by writing is weighed at the sentence
its answer was read in. The first answer can be drawn to the wrong part of a
page (asked "which place", it wrote the name of the town), and the sentence
that answers the question is then never weighed. With this setting, when a
reading is not vouched for, the question is asked where it points on the same
page, as a place is chosen anywhere else: by the words it shares with a
sentence, and among several by the belief pointing. The answer just read is
not shown to the choice or to the reading. If that is a sentence other than
the one just weighed, it is read by itself, in place of the next page. If it
is the same sentence, there is nothing more here and the next page is read as
before. The four numbers and the line are as they were.
Tried in eight towns and on forty real articles (PREREG/SECOND-1.md). In the
towns it found every sentence the mind had missed, and two of ten cleared the
line. On real pages it found six and gave up thirteen that the next page
would have found, eleven of them read right. Of the four sentences read
alone that it vouched for, one was a trick taken at 0.94. It is kept so that
the practice can be run again. Do not turn it on.

Where this has been in a frozen run. The mind that points lived the fifth
frozen life and passed. With `read: written` and the unit, the one mind
passed the second frozen run on real documents (PREREG/READS-2.md) and the
sixth frozen life (PREREG/LIFE-6.md, commit 0121287). In that life its room
counted the sentences it kept and not the questions kept with them. Since
then everything kept is counted, the words it said are kept with each
question so that the same question is not read twice, and a question
answered from memory is not kept (PREREG/ROOM-1.md): practised, not frozen.
"""
from __future__ import annotations

import math
import time

from .mind import (ANSWERS, CAN, CHANGED, EXPECTED, KEPT, LET_GO, MOST, STILL_SO,
                   Answer, Wake, sentence_of, sentences, shared, shares)
from .odds import chance, real
from .pieces import given_back
from .belief import Said
from .present import as_asked
from .same import key, same_for, value
from .world import Passage


def among(question: str, answer: str, held: list) -> str | None:
    """The one of these sentences an answer was read in: the one holding the most of what the
    answer adds to the question, and then the most of the question (as `sentence_of` on a page)."""
    want, asked = value(answer, question), key(question)
    best, rank = None, (0, 0)
    for sentence in held:
        words = key(sentence)
        r = (len(want & words), len(asked & words))
        if r[0] and r > rank:
            best, rank = sentence, r
    return best


class Pointer(Wake):
    def __init__(self, belief, world=None, present=None, point: dict | None = None, asker=None, **kw):
        # what the person has said yes and no to (wake/asker.py): it moves where the unit starts
        # for a page read by writing. None: the unit is used as it was drawn.
        self.asker = asker
        if not point or not point.get("tare"):
            raise ValueError("the mind that points needs a tare for its belief (gates/weigh.py)")
        point = dict(point)
        point.setdefault("pick", "words+point")
        point.setdefault("witnesses", tuple(point["tare"]["keys"]))
        if "written" in (point.get("read"), point.get("recall")) and not kw.get("tare"):
            raise ValueError("to read or remember by writing, the mind needs the belief's unit (tare=...)")
        super().__init__(belief, world, present, point=point, **kw)

    def _written(self, question: str, page, held: list | None = None) -> tuple:
        """A page read by writing an answer and weighing its four numbers with the belief's
        unit (as wake/mind.py does), and the sentence the answer was read in. Returns
        (what it read, a look for the record, the place as `_point` would give it).
        `held`: the page is a few statements it holds, and the place is one of them."""
        place = (lambda q, a: among(q, a, held)) if held is not None else \
                (lambda q, a: sentence_of(q, a, page.text))
        read = self.belief.expect(self.view(question, page), self.words)
        look = {"source": page.source, "said": read.text, "sure": read.sure, "p": read.p,
                "others": [[t, p] for t, p in read.others], "says": None, "stopped": None,
                "sentence": place(question, read.text)}
        look.update(self.angles(question, read.text, page.source, look["sentence"], page.text,
                                every=True))
        if look["sentence"] is None and look.get("claim"):
            # its words are in no sentence: the place is the sentence nearest its statement of the answer
            look["sentence"] = place("", look["claim"])
            look["placed_by"] = "statement" if look["sentence"] else None
        look["unit_bits"] = real(look, self.tare)
        # the unit was drawn on one mix of questions. What this asker has said yes and no to moves
        # its start for pages of the world (not for what the mind holds: that is another mix)
        move = self.asker.move if self.asker is not None and held is None else 0.0
        look["bits"] = look["unit_bits"] + move
        look["chance"] = chance(look["bits"])
        at = {"n": None, "at": 0 if look["sentence"] else None, "sentence": look["sentence"],
              "witnesses": {k: look[k] for k in self.tare["keys"]}, "bits": look["bits"],
              "unit_bits": look["unit_bits"],
              "chance": look["chance"] if look["sentence"] else 0.0, "read": "written"}
        look["pointed"] = at
        return read, look, at

    def _other_place(self, question: str, page, taken: str | None) -> str | None:
        """Where the question itself points on a page, if that is not where it has just been.

        A page read by writing is weighed at the sentence its answer was read in (`taken`). A
        wrong answer is read in the wrong sentence, and the one that answers the question is then
        never weighed (PREREG/SECOND-1.md). So the place is chosen once more as a place is chosen
        anywhere else, from the question and the page alone: the sentences sharing the most of the
        question's words, and among several the belief pointing. The answer just read is not shown
        and plays no part.

        None: the question points nowhere else on this page. Either nothing here has a word of
        it, or the one sentence with the most of its words is the one already weighed."""
        sents = sentences(page.text)
        if len(sents) < 2:
            return None                             # a page of one sentence has been read whole
        pick = self.point.get("pick", "words")
        if pick == "point":
            chosen = shares(self.belief, question, sents)
            at = max(range(len(sents)), key=lambda i: chosen["share"][i])
            return None if sents[at] == taken else sents[at]
        words = shared(question, sents)
        top = max(words)
        if top == 0:
            return None
        tied = [i for i, n in enumerate(words) if n == top and sents[i] != taken]
        if not tied:
            return None
        at = tied[0]
        if len(tied) > 1 and pick == "words+point":
            chosen = shares(self.belief, question, [sents[i] for i in tied])
            at = tied[max(range(len(tied)), key=lambda i: chosen["share"][i])]
        return sents[at]

    # ------------------------------------------------- what it holds
    def _weigh(self, question: str, sentence: str, source: str, share: float | None) -> tuple:
        """What the belief says about one statement it holds, and the chance that makes."""
        out = {}
        for name in self.point["tare"]["keys"]:
            if name == "yes":
                out["yes"] = self.belief.yes(self._under(sentence, f"Question: {question}\n{ANSWERS}"))
            elif name == "can":
                out["can"] = self.belief.yes(self._under(f"[{source}] {sentence}",
                                                         f"Question: {question}\n{CAN}"))
            elif name == "share":
                out["share"] = share if share is not None else 0.5
        return out, chance(real(out, self.point["tare"]))

    def _alone(self, question: str, sentence: str, source: str, said: str, standard: float) -> bool:
        """Would this sentence, alone and from memory, bring the same answer back?

        Asked only with `point={"keep": "least"}`, at the moment something is kept, while the page
        is still there to fall back on. It is the act of remembering done once in advance: the one
        yes and the one can at the sentence, weighed with the tare for what it holds, and then the
        words read off the sentence alone. If it is sure enough and the words say the same, the
        sentence is all that needs keeping. If not, the question and the answer are kept with it.
        (A thing weighed twice falls back under the line it cleared: so weigh it the second time
        now. PREREG/LEAST-1.md.)"""
        if self.point.get("keep") != "least":
            return False
        _, sure = self._weigh(question, sentence, source, None)
        if sure < standard:
            return False
        again = self.belief.expect(self.view(question, Passage("held", source, sentence)), self.words)
        return same_for(question, again.text, said)

    def _recall(self, question: str, standard: float, res: Answer) -> tuple:
        """Does a statement it holds answer the question? Returns (line, what it says, chance)."""
        # Has it been asked this very question, and answered it from a statement it still holds?
        # Then that is settled already: it was sure of the place with the page in front of it, which
        # is the best view it will ever have. Weighing it again from memory can only lose it. (On real
        # pages a mind that weighed afresh each time carried half of what it had kept: NOTES.md.)
        before = self.present.answered(question)
        if before is not None and before.asked[as_asked(question)] >= standard:
            sure = before.asked[as_asked(question)]
            source = next(iter(before.where), "notes")
            res.note_checks.append({"sentence": before.sentence, "in_view": 1, "asked_before": True,
                                    "chance": sure, "passes": True})
            words = before.said.get(as_asked(question))
            if words:
                # and it says what it said then. Read a second time, a right answer came back in other
                # words often enough to be counted wrong on real pages ("uranium acetate" for "uranyl
                # acetate"). What was said is state: it carries, and the model is not asked.
                return before, Said(text=words, p=sure), sure
            read = self.belief.expect(self.view(question, Passage("held", source, before.sentence)),
                                      self.words)
            return before, read, sure
        cued = self.present.cued(question, MOST)
        if not cued:                                # nothing it holds is like the question:
            return None, None, 0.0                  # nothing comes to mind, and the model is not asked
        held = [x for _, x in cued]
        if self.point.get("recall") == "written":
            # the same act as reading a page: what comes to mind is a short page in the world's words
            page = Passage("held", "what I hold", " ".join(x.sentence for x in held))
            read, look, at = self._written(question, page, [x.sentence for x in held])
            line = next((x for x in held if x.sentence == at["sentence"]), None)
            res.note_checks.append({"sentence": at["sentence"], "in_view": len(held), "said": read.text,
                                    **{k: look[k] for k in self.tare["keys"]},
                                    "chance": at["chance"], "passes": at["chance"] >= standard})
            if line is None or at["chance"] < standard:
                return None, None, at["chance"]
            return line, read, at["chance"]
        tied = [i for i, (n, _) in enumerate(cued) if n == cued[0][0]]
        at, share, pick = 0, None, self.point["pick"]
        if pick == "point" or "share" in self.point["tare"]["keys"]:
            chosen = shares(self.belief, question, [x.sentence for x in held])
            if pick == "point" or (pick == "words+point" and len(tied) > 1):
                at = max(range(len(held)) if pick == "point" else tied,
                         key=lambda i: chosen["share"][i])
            share = chosen["share"][at]
        elif pick == "words+point" and len(tied) > 1:
            # the words cannot tell these apart: the belief chooses among them
            among = shares(self.belief, question, [held[i].sentence for i in tied])
            at = tied[max(range(len(tied)), key=lambda i: among["share"][i])]
        line = held[at]
        source = next(iter(line.where), "notes")
        numbers, sure = self._weigh(question, line.sentence, source, share)
        res.note_checks.append({"sentence": line.sentence, "in_view": len(held), "tied": len(tied),
                                **numbers, "chance": sure, "passes": sure >= standard})
        if sure < standard:
            return None, None, sure
        # the words for this question, read off the one statement
        read = self.belief.expect(self.view(question, Passage("held", source, line.sentence)),
                                  self.words)
        return line, read, sure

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

        # 2. what I expect. Nothing is looked at.
        lean, said, sure = self._recall(question, standard, res)
        stood = self.view(question, alone=True)
        if lean is None:
            res.set_aside = 1 if res.note_checks else 0
            said = self.belief.expect(stood, self.words)
            sure = said.sure
        res.first, res.first_sure = said.text, sure
        res.leaned = lean.sentence if lean is not None else None
        res.looks_before_expecting = (world.touched if world is not None else 0) - touched
        if on_expect is not None:
            on_expect(res)

        # a glance: has anywhere I read this changed since?
        if world is not None:
            world.refresh()
        doubt = bool(lean is not None and world is not None and not self._stands(lean))
        res.in_doubt = doubt

        believed, glanced = False, False
        if lean is not None:
            enough = True                           # a statement I hold answers it
        else:                                       # what I merely believe has nothing behind it
            believed = self.believe and said.sure >= standard
            if believed and self.knows is not None:
                res.knows = self.belief.yes(self.know(question, said.text))
                believed = res.knows >= self.knows
            floor = self.point.get("hand_over", 0.1)
            if believed and any(c["chance"] >= floor for c in res.note_checks):
                believed = False                    # something I hold may answer it: belief stays quiet
            enough = believed
            if believed and world is not None and looks > 0 and self.point.get("glance", True):
                # the world outranks belief wherever the world speaks: can a page in reach answer this?
                res.glance = []
                for page in world.pages(question, most=looks):
                    if not self.belief.fits(self.view(question, page), self.words + 16):
                        continue
                    can = self.belief.yes(self._under(f"[{page.source}] {page.text}",
                                                      f"Question: {question}\n{CAN}"))
                    res.glance.append({"source": page.source, "can": can})
                glanced = any(g["can"] >= 0.5 for g in res.glance)
                enough = not glanced                # a page can answer it: read, as for anything else

        # 3. sure enough? If not, look: one page at a time, pointing.
        before, pages, settled, found, nearest = said, [], None, None, None
        if world is not None and looks > 0 and (doubt or not enough):
            for page in world.pages(question, first=list(lean.where) if doubt else (), most=looks):
                if len(res.looked) >= looks:
                    break                               # every reading it was given has been made
                if not self.belief.fits(self.view(question, page), self.words + 16):
                    continue
                pages.append(page)
                if doubt and lean.sentence in sentences(page.text):
                    # the very sentence is still there: still so, by the words alone
                    found = {"n": None, "at": None, "sentence": lean.sentence, "witnesses": {},
                             "bits": None, "chance": sure, "still_there": True}
                    res.looked.append({"source": page.source, "said": said.text, "sure": sure,
                                       "p": 1.0, "others": [], "says": None,
                                       "sentence": lean.sentence, "stopped": None, "pointed": found})
                    settled = page
                    break
                if self.point.get("read") == "written":
                    # written, weighed with the unit, and the sentence it was read in is the place
                    passage, second = page, False
                    while True:
                        read, look, at = self._written(question, passage)
                        if second:
                            # another sentence of the page just read, with nothing else in view
                            look["second"], look["read_alone"] = True, passage.text
                        res.looked.append(look)
                        clash = False
                        if self.point.get("pieces") and at["at"] is not None:
                            # each piece of the question taken away and written back from that
                            # sentence (wake/pieces.py). "measure" writes it down and decides as before.
                            back = look["gave_back"] = given_back(self.belief, self._under, question,
                                                                  look["sentence"], read.text)
                            if self.point["pieces"] == "licence":
                                if back["clash"]:
                                    # the sentence gave another number or name back: not this join
                                    clash, at["chance_read"], at["chance"] = True, at["chance"], 0.0
                                elif back["licence_b"] and at["chance"] < standard:
                                    # every piece came back: the same join in other words. It is
                                    # carried to the line and no further.
                                    at["licensed"], at["chance_read"], at["chance"] = True, at["chance"], standard
                        if at["at"] is not None and (nearest is None or at["chance"] > nearest[0]["chance"]):
                            nearest = (at, page)
                        if at["at"] is not None and at["chance"] >= standard:
                            settled, said, found = page, read, at
                            break
                        look["stopped"] = ("clash" if clash else "chance") if at["at"] is not None else "no place"
                        other = None
                        if self.point.get("second") and not second and len(res.looked) < looks:
                            # where the question itself points on this page, if that is somewhere
                            # else: read by itself, in place of the next page.
                            other = self._other_place(question, page, look["sentence"])
                        if other is None:
                            break
                        passage, second = Passage(page.id, page.source, other), True
                    if settled is not None:
                        break
                    continue
                at = self._point(question, page)
                look = {"source": page.source, "said": "", "sure": 0.0, "p": 0.0, "others": [],
                        "says": None, "sentence": at["sentence"], "stopped": None, "pointed": at}
                res.looked.append(look)
                if at["at"] is not None and (nearest is None or at["chance"] > nearest[0]["chance"]):
                    nearest = (at, page)
                if at["at"] is None or at["chance"] < standard:
                    look["stopped"] = "point"
                    continue
                read = self.belief.expect(
                    self.view(question, Passage(page.id, page.source, at["sentence"])), self.words)
                look.update(said=read.text, sure=read.sure, p=read.p,
                            others=[[t, p] for t, p in read.others])
                settled, said, found = page, read, at
                break
            if settled is None and nearest is not None and \
                    nearest[0]["chance"] >= self.point.get("hand_over", 0.1):
                res.closest = {"source": nearest[1].source, "sentence": nearest[0]["sentence"],
                               "chance": nearest[0]["chance"]}
        if found is not None and settled is not None and found.get("unit_bits") is not None:
            res.shown = {"kind": "vouched", "source": settled.source, "sentence": found["sentence"],
                         "bits": found["unit_bits"]}
        elif settled is None and nearest is not None and res.closest is not None \
                and nearest[0].get("unit_bits") is not None:
            res.shown = {"kind": "handed over", "source": nearest[1].source,
                         "sentence": nearest[0]["sentence"], "bits": nearest[0]["unit_bits"]}
        # it believed, glanced, and read. Did what it read at a place on a page say the same?
        agreed = next((x for x in res.looked if glanced and settled is None and not doubt
                       and x.get("sentence") and x.get("said")
                       and same_for(question, x["said"], before.text)), None)
        if agreed is not None:
            # two views say one thing: what it believed, and what it read off the page with the page
            # in view. It was not sure of the reading alone, and it does not need to be.
            res.resolved, res.grounds, res.closest, res.shown = True, "belief", None, None
            res.source, res.sentence = agreed["source"], agreed["sentence"]
        elif glanced and settled is None and not doubt and (
                nearest is None or nearest[0]["chance"] < self.point.get("hand_over", 0.1)):
            # it read, and no place is worth even one chance in ten: what it believes is said, as belief
            res.resolved, res.grounds, res.closest = True, "belief", None
        elif pages or doubt:
            res.resolved = settled is not None
            res.grounds = "read" if res.resolved else "none"
            res.source = settled.source if settled is not None else None
            res.sentence = found["sentence"] if found is not None else None
            sure = found["chance"] if found is not None else sure
        else:
            res.resolved = enough
            res.grounds = ("present" if lean is not None else "belief") if enough else "none"
            res.sentence = lean.sentence if lean is not None and enough else None
        if not res.resolved and res.closest is None and res.note_checks:
            # nothing it could look at settled it: the nearest statement it holds, for the asker to read
            near = max(res.note_checks, key=lambda c: c["chance"])
            if near.get("sentence") and near["chance"] >= self.point.get("hand_over", 0.1):
                res.closest = {"source": "what I hold", "sentence": near["sentence"],
                               "chance": near["chance"]}
        res.said, res.sure = said.text, sure

        # 4. fold in what the look taught me.
        if pages:
            # how much of what I expected before looking already said this?
            prior = sum(p for text, p in [(before.text, before.p)] + list(before.others)
                        if same_for(question, text, said.text))
            if said.tokens and lean is None:
                prior = max(prior, math.exp(self.belief.score(stood, said.tokens)))
            res.bits = math.log2(max(said.sure, 1e-12) / max(prior, 1e-12))
        if res.resolved and settled is not None:
            src, stamp = settled.source, world.stamp(settled.source)
            if lean is not None and same_for(question, said.text, before.text):
                # the world still says it, here or in other words: the statement is as it stands now
                moved = src not in lean.where
                lean.where = {s: v for s, v in lean.where.items() if world.stamp(s) == v}
                lean.where[src] = stamp
                lean.met = lean.last = now
                lean.seen += 1
                lean.sentence, lean.chance = found["sentence"], max(lean.chance, found["chance"])
                if as_asked(question) in lean.asked or not self._alone(question, lean.sentence, src,
                                                                       said.text, standard):
                    lean.answers(question, found["chance"], said.text)
                res.events.append({"type": STILL_SO, "q": question, "a": said.text, "source": src,
                                   "sentence": lean.sentence, "was_in_doubt": doubt, "moved": moved})
            elif doubt:
                was, old = before.text, lean.sentence
                lean.where, lean.bits = {src: stamp}, max(res.bits, 0.0)
                lean.sentence, lean.chance, lean.seen = found["sentence"], found["chance"], 1
                lean.asked, lean.said = {}, {}            # what the old words answered is gone with them
                if not self._alone(question, lean.sentence, src, said.text, standard):
                    lean.answers(question, found["chance"], said.text)
                lean.met = lean.last = now
                res.events.append({"type": CHANGED, "q": question, "was": was, "a": said.text,
                                   "source": src, "sentence": lean.sentence, "was_sentence": old})
            elif res.bits >= self.keep_bits:
                line = present.hold(found["sentence"], src, stamp, res.bits, now, found["chance"])
                if as_asked(question) in line.asked or not self._alone(question, line.sentence, src,
                                                                       said.text, standard):
                    line.answers(question, found["chance"], said.text)
                res.events.append({"type": KEPT, "q": question, "a": said.text, "source": src,
                                   "sentence": line.sentence, "bits": res.bits})
            else:
                res.events.append({"type": EXPECTED, "source": src})
        elif doubt:
            present.let_go(lean)
            res.events.append({"type": LET_GO, "q": question, "a": before.text,
                               "sentence": lean.sentence,
                               "why": "where it was read has changed and it could not be met again"})
        elif lean is not None and res.resolved:
            lean.used += 1
            lean.last = now
            # It answered this from a statement it holds. The question is not kept with the statement:
            # asked again it is weighed again from memory, by the same act and from the same view, and
            # everything kept has to fit in the room. Only what was settled with the page in view, the
            # better view, is kept as settled.
        for line in present.fit(now):
            res.events.append({"type": LET_GO, "q": "", "a": "", "sentence": line.sentence,
                               "why": "to make room"})
        present.save()

        res.present_size = present.size()
        res.seconds = time.time() - t0
        res.cost = self.belief.cost()
        return res
