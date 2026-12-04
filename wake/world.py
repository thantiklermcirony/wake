"""The world: the folders you point Wake at. Plain text, searched by BM25.

No embeddings, no second model. Passages are stored word for word so that
a quote can be checked against them by string match.

The world is whatever the files say now. When a file changes, its passages
are read again; a snapshot that has gone stale is not the world.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, asdict

from .labels import match_key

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


def _sha(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8", "replace")).hexdigest()


class World:
    K1, B = 1.5, 0.75

    def __init__(self):
        self.passages: list = []
        self.roots: list = []      # folders this world was built from (absolute paths)
        self.files: dict = {}      # source -> {"root", "mtime", "size", "sha"}
        self.touched = 0           # how many times the world has been consulted
        self._index = None
        self._keys = None

    # ------------------------------------------------------------ building
    def add_text(self, source: str, text: str) -> int:
        """Add a source, or replace it if it is already there."""
        self.passages = [p for p in self.passages if p.source != source]
        n0 = len(self.passages)
        for i, piece in enumerate(split_passages(text)):
            self.passages.append(Passage(f"{source}#{i}", source, piece))
        self._index = self._keys = None
        return len(self.passages) - n0

    def remove(self, source: str) -> None:
        self.passages = [p for p in self.passages if p.source != source]
        self.files.pop(source, None)
        self._index = self._keys = None

    def _scan(self, root: str) -> tuple:
        """Read what is new or changed under `root`. Returns (passages added, sources seen)."""
        added, seen = 0, set()
        for dirpath, _dirs, names in os.walk(root):
            for name in sorted(names):
                if not name.lower().endswith(TEXT_EXTS):
                    continue
                path = os.path.join(dirpath, name)
                source = os.path.relpath(path, root).replace(os.sep, "/")
                meta = self.files.get(source)
                if meta is None and any(p.source == source for p in self.passages):
                    continue                      # the name belongs to text added by hand
                if meta is not None and meta["root"] != root:
                    continue                      # another folder already owns this name
                seen.add(source)
                try:
                    st = os.stat(path)
                    if meta and meta["mtime"] == st.st_mtime_ns and meta["size"] == st.st_size:
                        continue
                    with open(path, encoding="utf-8", errors="replace") as f:
                        text = f.read()
                except OSError:
                    continue
                sha = _sha(text)
                stamp = {"root": root, "mtime": st.st_mtime_ns, "size": st.st_size, "sha": sha}
                if meta and meta["sha"] == sha:
                    self.files[source] = stamp
                    continue
                added += self.add_text(source, text)
                self.files[source] = stamp
        return added, seen

    def add_folder(self, folder: str) -> int:
        root = os.path.abspath(folder)
        if root not in self.roots:
            self.roots.append(root)
        return self._scan(root)[0]

    def refresh(self) -> int:
        """Read the folders again. Returns how many files were new, changed or gone."""
        self.touched += 1
        changed = 0
        for root in self.roots:
            if not os.path.isdir(root):
                continue                          # the folder is away; what was read stands
            before = {s: m["sha"] for s, m in self.files.items() if m["root"] == root}
            _added, seen = self._scan(root)
            for source in before:
                if source not in seen:
                    self.remove(source)
                    changed += 1
            changed += sum(1 for s in seen
                           if s in self.files and before.get(s) != self.files[s]["sha"])
        return changed

    def save(self, path: str) -> None:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(json.dumps({"_meta": {"roots": self.roots, "files": self.files}},
                               ensure_ascii=False) + "\n")
            for p in self.passages:
                f.write(json.dumps(asdict(p), ensure_ascii=False) + "\n")

    @classmethod
    def load(cls, path: str) -> "World":
        w = cls()
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                for line in f:
                    if not line.strip():
                        continue
                    row = json.loads(line)
                    if "_meta" in row:
                        w.roots = list(row["_meta"].get("roots", []))
                        w.files = dict(row["_meta"].get("files", {}))
                    else:
                        w.passages.append(Passage(**row))
        return w

    # ----------------------------------------------------- the record's say
    def says(self, source: str, sentence: str):
        """Does `source` still contain `sentence`, word for word?

        True or False when the source is at hand; None when it is not, in
        which case nothing can be said either way.
        """
        self.touched += 1
        if self._keys is None:
            keys = defaultdict(list)
            for p in self.passages:
                keys[p.source].append(f" {match_key(p.text)} ")
            self._keys = dict(keys)
        have = self._keys.get(source)
        if have is None:
            return None
        want = f" {match_key(sentence)} "
        return any(want in k for k in have)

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
        self.touched += 1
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
