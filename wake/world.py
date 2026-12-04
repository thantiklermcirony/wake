"""The world: the folders you point Wake at. Plain text, searched by BM25.

No embeddings, no second model. Passages are stored word for word so that
a quote can be checked against them by string match.
"""
from __future__ import annotations

import json
import math
import os
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, asdict

TEXT_EXTS = (".txt", ".md", ".markdown", ".rst")
TARGET_WORDS = 120
MAX_WORDS = 180


def words(text: str) -> list:
    return re.findall(r"\w+", text.lower())


@dataclass
class Passage:
    id: str
    source: str
    text: str


def split_passages(text: str) -> list:
    """Paragraph-first splitting; long paragraphs are cut at sentence ends."""
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    pieces = []
    for p in paras:
        if len(p.split()) <= MAX_WORDS:
            pieces.append(p)
            continue
        sents = re.split(r"(?<=[.!?])\s+", p)
        cur = []
        for s in sents:
            if cur and len(" ".join(cur + [s]).split()) > MAX_WORDS:
                pieces.append(" ".join(cur))
                cur = []
            cur.append(s)
        if cur:
            pieces.append(" ".join(cur))
    out, cur = [], []
    for p in pieces:
        if cur and len(" ".join(cur + [p]).split()) > TARGET_WORDS:
            out.append("\n".join(cur))
            cur = []
        cur.append(p)
    if cur:
        out.append("\n".join(cur))
    return out


class World:
    K1, B = 1.5, 0.75

    def __init__(self):
        self.passages: list = []
        self._index = None

    # ------------------------------------------------------------ building
    def add_text(self, source: str, text: str) -> int:
        n0 = len(self.passages)
        for i, piece in enumerate(split_passages(text)):
            self.passages.append(Passage(f"{source}#{i}", source, piece))
        self._index = None
        return len(self.passages) - n0

    def add_folder(self, folder: str) -> int:
        added = 0
        known = {p.source for p in self.passages}
        for root, _dirs, files in os.walk(folder):
            for name in sorted(files):
                if not name.lower().endswith(TEXT_EXTS):
                    continue
                path = os.path.join(root, name)
                source = os.path.relpath(path, folder).replace(os.sep, "/")
                if source in known:
                    continue
                try:
                    with open(path, encoding="utf-8", errors="replace") as f:
                        added += self.add_text(source, f.read())
                except OSError:
                    continue
        return added

    def save(self, path: str) -> None:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            for p in self.passages:
                f.write(json.dumps(asdict(p), ensure_ascii=False) + "\n")

    @classmethod
    def load(cls, path: str) -> "World":
        w = cls()
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                w.passages = [Passage(**json.loads(line)) for line in f if line.strip()]
        return w

    # ------------------------------------------------------------- search
    def _build(self):
        postings = defaultdict(list)
        lengths = []
        for i, p in enumerate(self.passages):
            tf = Counter(words(p.text))
            lengths.append(sum(tf.values()))
            for term, n in tf.items():
                postings[term].append((i, n))
        avg = (sum(lengths) / len(lengths)) if lengths else 0.0
        self._index = (postings, lengths, avg)

    def search(self, query: str, k: int = 4) -> list:
        """Top-k passages for `query`, best first, as (Passage, score)."""
        if not self.passages:
            return []
        if self._index is None:
            self._build()
        postings, lengths, avg = self._index
        n = len(self.passages)
        scores = defaultdict(float)
        for term in set(words(query)):
            plist = postings.get(term)
            if not plist:
                continue
            idf = math.log(1.0 + (n - len(plist) + 0.5) / (len(plist) + 0.5))
            for i, tf in plist:
                denom = tf + self.K1 * (1 - self.B + self.B * lengths[i] / (avg or 1.0))
                scores[i] += idf * tf * (self.K1 + 1) / denom
        best = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))[:k]
        return [(self.passages[i], s) for i, s in best]
