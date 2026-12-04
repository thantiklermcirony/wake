"""The loop: expect, meet, measure, answer, keep.

    1. Expect   the model writes its answer before looking.
    2. Meet     the world is searched using that expectation.
    3. Measure  surprise = how much probability the model's own expected
                answer loses once the world has spoken, in bits.
    4. Answer   word-for-word quotes from named sources; labels by string match.
    5. Keep     only a large enough surprise is written to the present.
    6. No self-feeding: the model's own unverified words never come back
       to it as facts.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field

from .belief import Belief, Gen, LN2
from .labels import (label, is_abstain, verified, Span, MET, KEPT, EXPECTED, ABSTAIN)
from .present import Present
from .world import World

SYSTEM = "You are a careful assistant."
TAIL_SHORT = ("Answer in one short sentence. "
              "If you do not know, say exactly: I don't know.")
TAIL_QUOTE = ("Answer by copying, word for word and inside double quotes, the sentence "
              "or sentences from the sources that answer the question, each followed by "
              "its source number in square brackets. Add nothing that is not in the "
              "sources. If the sources do not contain the answer, say exactly: "
              "Not in the record.")


@dataclass
class Result:
    question: str
    expected: str                         # the answer before looking
    answer: str = ""                      # the answer after meeting the world
    spans: list = field(default_factory=list)
    sources: dict = field(default_factory=dict)   # source id -> {"name", "text", "kind"}
    surprise_bits: float | None = None    # None when the world was silent
    kept: object | None = None            # the Kept item, when something was kept
    confirmed: bool = False               # the world made the expectation more likely
    seconds: float = 0.0
    cost: dict = field(default_factory=dict)

    def met(self) -> list:
        """(quote, source name) for every span verified against the world."""
        out = []
        for s in self.spans:
            if s.label == MET:
                out.append((s.quote, self.sources[s.sources[0]]["name"]))
        return out

    def carried(self) -> list:
        """What may re-enter a later turn as fact: verified quotes only."""
        out = []
        for s in self.spans:
            if s.label in (MET, KEPT):
                out.append((s.quote, self.sources[s.sources[0]]["name"]))
        return out


def _messages(question: str, sources_block: str, tail: str) -> list:
    body = (sources_block + "\n\n" if sources_block else "") + f"Question: {question}\n{tail}"
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": body}]


class Wake:
    def __init__(self, belief: Belief, world: World | None = None,
                 present: Present | None = None, k: int = 4, k_kept: int = 2,
                 confirm_bits: float = 1.0, expect_tokens: int = 48,
                 answer_tokens: int = 192):
        self.belief = belief
        self.world = world or World()
        self.present = present or Present()
        self.k, self.k_kept = k, k_kept
        self.confirm_bits = confirm_bits
        self.expect_tokens, self.answer_tokens = expect_tokens, answer_tokens

    def ask(self, question: str, carried: list | None = None,
            now: float | None = None) -> Result:
        t0 = time.time()
        now = t0 if now is None else now
        # 1. Expect: answer before looking
        m_alone = _messages(question, "", TAIL_SHORT)
        exp: Gen = self.belief.generate(m_alone, max_tokens=self.expect_tokens)
        res = Result(question=question, expected=exp.text)

        # 2. Meet: search the world with the expectation
        query = question if is_abstain(exp.text) else f"{question} {exp.text}"
        hits = [p for p, _ in self.world.search(query, self.k)]
        kept_hits = self.present.search(question, self.k_kept, now)
        carried = list(carried or [])
        reserve = max(self.answer_tokens, self.expect_tokens) + 8
        while True:
            lines, world_src, kept_src, res.sources = ["Sources:"], {}, {}, {}
            for i, p in enumerate(hits, 1):
                sid = str(i)
                world_src[sid] = p.text
                res.sources[sid] = {"name": p.source, "text": p.text, "kind": "world"}
                lines.append(f"[{sid}] ({p.source}) {p.text}")
            for j, (quote, name) in enumerate(carried, 1):
                sid = f"C{j}"
                kept_src[sid] = quote
                res.sources[sid] = {"name": name, "text": quote, "kind": "carried"}
                lines.append(f"[{sid}] (met earlier, from {name}) {quote}")
            for j, it in enumerate(kept_hits, 1):
                sid = f"K{j}"
                kept_src[sid] = it.text()
                name = it.met[0]["source"] if it.met else "present"
                res.sources[sid] = {"name": name, "text": it.text(), "kind": "kept", "id": it.id}
                lines.append(f"[{sid}] (kept, from {name}) {it.text()}")
            if not (world_src or kept_src):
                break
            if self.belief.fits(_messages(question, "\n".join(lines), TAIL_QUOTE), reserve):
                break
            # too much for the model to read at once: let go of the weakest source
            if hits:
                hits = hits[:-1]
            elif carried:
                carried = carried[:-1]
            else:
                kept_hits = kept_hits[:-1]

        if not world_src and not kept_src:
            # the world is silent: the expectation stands, labelled as what it is
            res.answer = exp.text
            res.spans = [Span(exp.text, ABSTAIN if is_abstain(exp.text) else EXPECTED)]
            res.seconds = time.time() - t0
            res.cost = self.belief.cost()
            return res
        block = "\n".join(lines)

        # 3. Measure: the same expected answer, scored with the world in view
        lp_alone = exp.logprob
        lp_world = self.belief.score(_messages(question, block, TAIL_SHORT), exp)
        res.surprise_bits = (lp_alone - lp_world) / LN2
        res.confirmed = res.surprise_bits <= -self.confirm_bits

        # 4. Answer: quotes from named sources, labelled by string match
        ans = self.belief.generate(_messages(question, block, TAIL_QUOTE),
                                   max_tokens=self.answer_tokens)
        res.answer = ans.text
        res.spans = label(ans.text, world_src, kept_src)

        # 5. Keep the difference
        met = res.met()
        if met:
            res.kept = self.present.consider(question, exp.text, met,
                                             res.surprise_bits, now)
        res.seconds = time.time() - t0
        res.cost = self.belief.cost()
        return res


class Conversation:
    """Several questions in a row, without self-feeding.

    Only verified quotes from earlier turns re-enter as sources. The model's
    own unverified sentences are shown to the person and then dropped.
    """

    def __init__(self, wake: Wake, max_carried: int = 6):
        self.wake = wake
        self.max_carried = max_carried
        self.turns: list = []

    def carried(self) -> list:
        seen, out = set(), []
        for r in reversed(self.turns):
            for quote, name in r.carried():
                if quote not in seen:
                    seen.add(quote)
                    out.append((quote, name))
        return out[: self.max_carried]

    def ask(self, question: str, now: float | None = None) -> Result:
        r = self.wake.ask(question, carried=self.carried(), now=now)
        self.turns.append(r)
        return r
