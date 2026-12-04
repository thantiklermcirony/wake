"""The present: one plain text file of the surprises Wake has kept.

A line is written only when the world answered and that answer moved the
model's own expectation by enough bits. What matched was already belief,
so it is not stored. Kept items fade unless they are met again.

The file is JSON Lines. It is yours: read it, edit it, move it.
"""
from __future__ import annotations

import json
import os
import time
import uuid
from dataclasses import dataclass, asdict, field

from .labels import normalize
from .world import words

DAY = 86400.0


@dataclass
class Kept:
    id: str
    t: float                 # first kept (unix seconds)
    last: float              # last met
    question: str
    expected: str            # what the model believed before the world answered
    met: list                # [{"quote": ..., "source": ...}]
    bits: float              # surprise when kept
    hits: int = 1
    extra: dict = field(default_factory=dict)

    def text(self) -> str:
        return " ".join(m["quote"] for m in self.met)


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

    def consider(self, question: str, expected: str, met: list, bits: float,
                 now: float | None = None) -> Kept | None:
        """Keep the difference, or do nothing.

        met: [(quote, source)] that passed the string match.
        Returns the kept (or refreshed) item, or None when nothing was kept.
        """
        now = time.time() if now is None else now
        if not met:
            return None
        keys = {normalize(q) for q, _ in met}
        for it in self.items:                      # met again: refresh, do not duplicate
            if keys & {normalize(m["quote"]) for m in it.met}:
                it.last = now
                it.hits += 1
                it.bits = max(it.bits, bits)
                self.fade(now)
                self.save()
                return it
        if bits < self.keep_bits:
            return None
        item = Kept(id=uuid.uuid4().hex[:8], t=now, last=now, question=question,
                    expected=expected, met=[{"quote": q, "source": s} for q, s in met],
                    bits=round(float(bits), 3))
        self.items.append(item)
        self.fade(now)
        self.save()
        return item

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

    # -------------------------------------------------------------- search
    def search(self, query: str, k: int = 2, now: float | None = None) -> list:
        """Kept items sharing words with `query`, strongest overlap first."""
        q = set(words(query))
        if not q or not self.items:
            return []
        scored = []
        for it in self.items:
            w = set(words(it.question + " " + it.text()))
            overlap = len(q & w) / (len(q) ** 0.5 * (len(w) ** 0.5 or 1.0))
            if overlap > 0:
                scored.append((overlap * (1.0 + self.strength(it, now)), it))
        scored.sort(key=lambda x: -x[0])
        return [it for _, it in scored[:k]]
