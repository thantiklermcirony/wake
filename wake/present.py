"""The present: one plain text file of the surprises Wake has kept.

A line is written only when the world answered and that answer moved the
expectation by enough bits. What matched was already expected, so it is not
stored. Kept items fade unless they are met again.

The present is not a second place to search. It is part of what expects:
before Wake looks at the world, the kept items that bear on the question
are put in view and the expectation is formed from belief and present
together (see loop.py).

The file is JSON Lines. It is yours: read it, edit it, move it.
"""
from __future__ import annotations

import json
import os
import time
import uuid
from dataclasses import dataclass, asdict, field

from .labels import match_key
from .world import words

DAY = 86400.0
MAX_CUES = 8

# Words too common to associate one thing with another.
STOP = frozenset("""
a an the of in on at to for from by with and or but is are was were be been am do does did
has have had what which who whom whose when where why how many much it its this that these
those there here as not no can could would should will shall may might i you he she we they
my your his her our their me him us them
""".split())


def cue_words(text: str) -> set:
    return {w for w in words(text) if w not in STOP}


@dataclass
class Kept:
    id: str
    t: float                 # first kept (unix seconds)
    last: float              # last met
    question: str            # the question that first led to it
    expected: str            # what was expected before the world answered
    met: list                # [{"quote": ..., "source": ...}]
    bits: float              # surprise when kept
    hits: int = 1
    extra: dict = field(default_factory=dict)   # "cues": later questions that met it again

    def text(self) -> str:
        """The kept sentences, each once, however many sources say them."""
        seen, out = set(), []
        for m in self.met:
            k = match_key(m["quote"])
            if k not in seen:
                seen.add(k)
                out.append(m["quote"])
        return " ".join(out)

    def sources(self) -> list:
        """The sources that support it, each once. Two are independent evidence."""
        out = []
        for m in self.met:
            if m["source"] not in out:
                out.append(m["source"])
        return out

    def has(self, quote: str, source: str) -> bool:
        k = match_key(quote)
        return any(m["source"] == source and match_key(m["quote"]) == k for m in self.met)

    def cues(self) -> list:
        return [self.question] + list(self.extra.get("cues", []))


class Present:
    def __init__(self, path: str | None = None, keep_bits: float = 3.0,
                 half_life_days: float = 30.0, max_items: int = 2000,
                 floor_bits: float = 0.05):
        self.path = path
        self.keep_bits = keep_bits
        self.half_life = half_life_days * DAY
        self.max_items = max_items
        self.floor_bits = floor_bits
        self.items: list = []
        if path and os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                self.items = [Kept(**json.loads(line)) for line in f if line.strip()]

    # ------------------------------------------------------------ storage
    def save(self) -> None:
        if not self.path:
            return
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            for it in self.items:
                f.write(json.dumps(asdict(it), ensure_ascii=False) + "\n")
        os.replace(tmp, self.path)

    def stored_chars(self) -> int:
        return sum(len(it.text()) for it in self.items)

    # ------------------------------------------------------------- keeping
    def strength(self, item: Kept, now: float | None = None) -> float:
        now = time.time() if now is None else now
        return item.bits * 0.5 ** (max(now - item.last, 0.0) / self.half_life)

    def find(self, met: list) -> Kept | None:
        """The kept item that already holds one of these sentences, if any."""
        keys = {match_key(q) for q, _ in met}
        for it in self.items:
            if keys & {match_key(m["quote"]) for m in it.met}:
                return it
        return None

    def refresh(self, item: Kept, question: str, bits: float,
                now: float | None = None) -> Kept:
        """Met again: it stops fading, and the question that led back to it
        becomes one more way to recall it."""
        now = time.time() if now is None else now
        item.last = now
        item.hits += 1
        item.bits = max(item.bits, round(float(bits), 3))
        if question and match_key(question) not in {match_key(c) for c in item.cues()}:
            item.extra["cues"] = (list(item.extra.get("cues", [])) + [question])[-MAX_CUES:]
        self.fade(now)
        self.save()
        return item

    def get(self, item_id: str) -> Kept | None:
        return next((it for it in self.items if it.id == item_id), None)

    def add_support(self, item: Kept, quote: str, source: str) -> bool:
        """One more source says it. Returns False if that support was already there."""
        if item.has(quote, source):
            return False
        item.met.append({"quote": quote, "source": source})
        self.save()
        return True

    def drop_support(self, item: Kept, quote: str, source: str) -> bool:
        """One source no longer says it. The item goes only when nothing supports it.
        Returns True while the item still stands."""
        k = match_key(quote)
        item.met = [m for m in item.met
                    if not (m["source"] == source and match_key(m["quote"]) == k)]
        if not item.met:
            self.items = [it for it in self.items if it.id != item.id]
        self.save()
        return bool(item.met)

    def replace_supports(self, item: Kept, met: list, now: float | None = None) -> Kept:
        """The value stands but what supports it has changed."""
        now = time.time() if now is None else now
        item.extra.setdefault("earlier_support", []).extend(item.met)
        item.extra["earlier_support"] = item.extra["earlier_support"][-MAX_CUES:]
        item.met = [{"quote": q, "source": s} for q, s in met]
        item.last = now
        self.save()
        return item

    def keep(self, question: str, expected: str, met: list, bits: float,
             now: float | None = None) -> Kept | None:
        """Write a new item if the surprise was large enough."""
        now = time.time() if now is None else now
        if not met or bits < self.keep_bits:
            return None
        item = Kept(id=uuid.uuid4().hex[:8], t=now, last=now, question=question,
                    expected=expected, met=[{"quote": q, "source": s} for q, s in met],
                    bits=round(float(bits), 3))
        self.items.append(item)
        self.fade(now)
        self.save()
        return item

    def consider(self, question: str, expected: str, met: list, bits: float,
                 now: float | None = None) -> Kept | None:
        """Keep the difference, or do nothing.

        met: [(quote, source)] that passed the string match.
        Returns the kept (or refreshed) item, or None when nothing was kept.
        """
        if not met:
            return None
        old = self.find(met)
        if old is not None:
            return self.refresh(old, question, bits, now)
        return self.keep(question, expected, met, bits, now)

    def fade(self, now: float | None = None) -> int:
        """Drop what has faded below the floor, then the weakest beyond the budget."""
        now = time.time() if now is None else now
        before = len(self.items)
        self.items = [it for it in self.items if self.strength(it, now) >= self.floor_bits]
        if len(self.items) > self.max_items:
            self.items.sort(key=lambda it: -self.strength(it, now))
            self.items = self.items[: self.max_items]
            self.items.sort(key=lambda it: it.t)
        return before - len(self.items)

    def forget(self, item_id: str) -> bool:
        n = len(self.items)
        self.items = [it for it in self.items if it.id != item_id]
        self.save()
        return len(self.items) < n

    # -------------------------------------------------------------- recall
    def search(self, query: str, k: int = 2, now: float | None = None) -> list:
        """Kept items that share uncommon words with `query`, closest first.

        This is association only: it proposes. Whether a proposed item really
        bears on the question is decided by measurement, in the loop.
        """
        q = cue_words(query)
        if not q or not self.items:
            return []
        scored = []
        for it in self.items:
            w = cue_words(" ".join(it.cues()) + " " + it.text())
            shared = len(q & w)
            if shared:
                overlap = shared / (len(q) ** 0.5 * len(w) ** 0.5)
                scored.append((overlap, self.strength(it, now), it))
        scored.sort(key=lambda x: (-x[0], -x[1]))
        return [it for _, _, it in scored[:k]]
