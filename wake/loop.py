"""The loop: recall, expect, meet, measure, answer, keep.

    0. Recall   kept items that might bear on the question are proposed by
                shared words. Each is first put to the record again: if its
                file is at hand and no longer says it, it is let go.
    1. Expect   the model answers before looking: first from belief alone,
                then with the kept items that move that answer by enough
                bits in view. The expectation comes from belief and present
                together.
    2. Meet     the world is searched using that expectation.
    3. Measure  surprise = how much probability the expected answer loses
                once the world has spoken, in bits. It is measured against
                the expectation the present helped to form, so what was
                kept before does not surprise again.
    4. Answer   word-for-word quotes from named sources; labels by string match.
    5. Keep     only a large enough surprise is written to the present.
    6. No self-feeding: the model's own unverified words never come back
       to it as facts.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field

from .belief import Belief, Gen, LN2
from .labels import (label, is_abstain, match_key, Span, MET, KEPT, EXPECTED, ABSTAIN)
from .present import Present
from .world import World

SYSTEM = "You are a careful assistant."
TAIL_SHORT = "Give your best answer in one short sentence."
TAIL_QUOTE = ("Answer by copying, word for word and inside double quotes, the sentence "
              "or sentences from the sources that answer the question, each followed by "
              "its source number in square brackets. Add nothing that is not in the "
              "sources. If the sources do not contain the answer, say exactly: "
              "Not in the record.")


@dataclass
class Result:
    question: str
    expected: str                         # the answer before looking, from belief and present
    bare: str = ""                        # the answer before looking, from belief alone
    answer: str = ""                      # the answer after meeting the world
    spans: list = field(default_factory=list)
    sources: dict = field(default_factory=dict)   # source id -> {"name", "text", "kind"}
    surprise_bits: float | None = None    # None when the world was silent
    kept: object | None = None            # a NEW kept item, when something was kept
    refreshed: object | None = None       # an item already kept that the world showed again
    confirmed: bool = False               # the world made the expectation more likely
    recalled: list = field(default_factory=list)  # every proposed kept item, with moved_bits
    held: list = field(default_factory=list)      # the ones that entered the expectation
    let_go: list = field(default_factory=list)    # kept items the record no longer says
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


def _block(hits: list, notes: list) -> tuple:
    """The sources as the model reads them.

    hits: world passages. notes: kept or carried sentences, as dicts with
    "kind", "text", "name" (and "id" for kept items).
    Returns (text, world sources, kept sources, details by source id).
    """
    lines, world_src, kept_src, detail = ["Sources:"], {}, {}, {}
    for i, p in enumerate(hits, 1):
        sid = str(i)
        world_src[sid] = p.text
        detail[sid] = {"name": p.source, "text": p.text, "kind": "world"}
        lines.append(f"[{sid}] ({p.source}) {p.text}")
    nk = nc = 0
    for n in notes:
        if n["kind"] == "kept":
            nk += 1
            sid, how = f"K{nk}", "kept"
        else:
            nc += 1
            sid, how = f"C{nc}", "met earlier"
        kept_src[sid] = n["text"]
        detail[sid] = {"name": n["name"], "text": n["text"], "kind": n["kind"]}
        if n.get("id"):
            detail[sid]["id"] = n["id"]
        lines.append(f"[{sid}] ({how}, from {n['name']}) {n['text']}")
    if not (world_src or kept_src):
        return "", world_src, kept_src, detail
    return "\n".join(lines), world_src, kept_src, detail


class Wake:
    def __init__(self, belief: Belief, world: World | None = None,
                 present: Present | None = None, k: int = 4, k_kept: int = 2,
                 k_recall: int = 3, bear_bits: float = 3.0, confirm_bits: float = 1.0,
                 expect_tokens: int = 48, answer_tokens: int = 192):
        self.belief = belief
        self.world = world or World()
        self.present = present or Present()
        self.k, self.k_kept, self.k_recall = k, k_kept, k_recall
        self.bear_bits = bear_bits          # how far a kept item must move the bare answer
        self.confirm_bits = confirm_bits
        self.expect_tokens, self.answer_tokens = expect_tokens, answer_tokens

    # -------------------------------------------------------------- pieces
    def bearing(self, question: str, bare: Gen, text: str, name: str = "present",
                kind: str = "kept") -> float:
        """How far one kept sentence moves the model's bare answer, in bits.

        Positive: with the sentence in view the bare answer is less likely
        (the kept sentence argues against it). Negative: more likely.
        It is the same measure as surprise, pointed at the present.
        """
        block = _block([], [{"kind": kind, "text": text, "name": name}])[0]
        lp = self.belief.score(_messages(question, block, TAIL_SHORT), bare)
        return (bare.logprob - lp) / LN2

    def _recall(self, question: str, carried: list, now: float, res: Result) -> list:
        notes, seen = [], set()
        for it in self.present.search(question, self.k_recall + 4, now):
            if len(notes) >= self.k_recall:
                break
            # the record answers the present too: what its file no longer says is let go
            if any(self.world.says(m["source"], m["quote"]) is False for m in it.met):
                self.present.forget(it.id)
                res.let_go.append(it)
                continue
            name = it.met[0]["source"] if it.met else "present"
            notes.append({"kind": "kept", "id": it.id, "text": it.text(), "name": name})
            seen.add(match_key(it.text()))
        for quote, name in carried:
            if match_key(quote) not in seen:
                seen.add(match_key(quote))
                notes.append({"kind": "carried", "id": None, "text": quote, "name": name})
        return notes

    # ----------------------------------------------------------------- ask
    def ask(self, question: str, carried: list | None = None,
            now: float | None = None) -> Result:
        t0 = time.time()
        now = t0 if now is None else now
        res = Result(question=question, expected="")

        # 0. Recall what was kept, after the record has had its say about it
        notes = self._recall(question, list(carried or []), now, res)

        # 1. Expect: belief alone first, then with the kept items that bear on it
        bare: Gen = self.belief.generate(_messages(question, "", TAIL_SHORT),
                                         max_tokens=self.expect_tokens)
        res.bare = bare.text
        for n in notes:
            n["moved_bits"] = self.bearing(question, bare, n["text"], n["name"], n["kind"])
        res.recalled = [dict(n) for n in notes]
        held = sorted((n for n in notes if abs(n["moved_bits"]) >= self.bear_bits),
                      key=lambda n: -abs(n["moved_bits"]))[: self.k_kept]
        if held:
            exp = self.belief.generate(_messages(question, _block([], held)[0], TAIL_SHORT),
                                       max_tokens=self.expect_tokens)
        else:
            exp = bare
        res.expected = exp.text
        res.held = [dict(n) for n in held]

        # 2. Meet: search the world with the expectation
        query = question if is_abstain(exp.text) else f"{question} {exp.text}"
        hits = [p for p, _ in self.world.search(query, self.k)]
        reserve = max(self.answer_tokens, self.expect_tokens) + 8
        while True:
            block, world_src, kept_src, res.sources = _block(hits, held)
            if not hits or self.belief.fits(_messages(question, block, TAIL_QUOTE), reserve):
                break
            hits = hits[:-1]      # too much to read at once: let go of the weakest passage

        if not world_src and not kept_src:
            # the world is silent and nothing is held: the expectation stands, as what it is
            res.answer = exp.text
            res.spans = [Span(exp.text, ABSTAIN if is_abstain(exp.text) else EXPECTED)]
            res.seconds = time.time() - t0
            res.cost = self.belief.cost()
            return res

        # 3. Measure: the same expected answer, scored with the world in view
        if world_src:
            lp_world = self.belief.score(_messages(question, block, TAIL_SHORT), exp)
            res.surprise_bits = (exp.logprob - lp_world) / LN2
            res.confirmed = res.surprise_bits <= -self.confirm_bits

        # 4. Answer: quotes from named sources, labelled by string match
        ans = self.belief.generate(_messages(question, block, TAIL_QUOTE),
                                   max_tokens=self.answer_tokens)
        res.answer = ans.text
        res.spans = label(ans.text, world_src, kept_src)

        # 5. Keep the difference
        met = res.met()
        if met and res.surprise_bits is not None:
            old = self.present.find(met)
            if old is not None:
                res.refreshed = self.present.refresh(old, question, res.surprise_bits, now)
            else:
                res.kept = self.present.keep(question, exp.text, met,
                                             res.surprise_bits, now)
        res.seconds = time.time() - t0
        res.cost = self.belief.cost()
        return res


class Conversation:
    """Several questions in a row, without self-feeding.

    Only verified quotes from earlier turns can re-enter, and only when they
    bear on the new question. The model's own unverified sentences are shown
    to the person and then dropped.
    """

    def __init__(self, wake: Wake, max_carried: int = 4):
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
