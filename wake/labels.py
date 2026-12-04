"""Labels are assigned by string match, never by a model's opinion.

The model points; the record speaks.

When the model's answer contains words that are found, word for word, in a
named source (three or more inside quote marks, or any run of five or more),
that part of the answer is MET, and what is shown for it is the complete
sentence from the source, copied by this code and not by the model. KEPT is
the same test against the present. Everything else the model writes is
EXPECTED: its own words, unverified.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

MET = "met"            # points at a sentence in a world source
KEPT = "kept"          # points at a sentence in the present
EXPECTED = "expected"  # the model's own words, unverified
ABSTAIN = "abstain"    # the model says the record does not contain the answer
GLUE = "glue"          # punctuation and citation marks only

MIN_QUOTE_WORDS = 3    # inside explicit quote marks
MIN_RUN_WORDS = 5      # anywhere else

_ABSTAIN_RE = re.compile(r"\b(not in the record|i (do not|don't|dont) know)\b", re.I)
_TRANS = str.maketrans({
    "“": '"', "”": '"', "„": '"', "«": '"', "»": '"',
    "‘": "'", "’": "'", "–": "-", "—": "-", " ": " ",
})
_QUOTE_RE = re.compile(r'"([^"]+)"')
_GLUE_RE = re.compile(r"^[\s\W\d]*(\[[^\]]{0,12}\][\s\W]*)*$")
_CITE_RE = re.compile(r"^\W*\[[^\]]{0,12}\]\W*$")
_SENT_END_RE = re.compile(r"[.!?][\"')\]]*(?=\s|$)")
_EDGE = "\"'()[]{}<>.,;:!?*_`"


def normalize(text: str) -> str:
    """Whitespace and quote-mark normalisation used on both sides of a match."""
    return re.sub(r"\s+", " ", text.translate(_TRANS)).strip()


def _key(word: str) -> str:
    """The form in which two words are compared: case and edge punctuation ignored."""
    return word.strip(_EDGE).lower()


def match_key(text: str) -> str:
    """A text reduced to its words, for telling whether two quotes are the same."""
    return " ".join(k for k in (_key(w) for w in normalize(text).split()) if k)


def is_abstain(text: str) -> bool:
    return bool(_ABSTAIN_RE.search(text.translate(_TRANS)))


@dataclass
class Span:
    text: str                                     # what the model wrote
    label: str
    sources: list = field(default_factory=list)   # ids of the sources pointed at
    quote: str = ""                               # the complete source sentence(s), copied by code
    claimed_quote: bool = False                   # in quote marks but found in no source


class _Source:
    """A source prepared for matching: its sentences and its words."""

    def __init__(self, text: str):
        self.norm = normalize(text)
        self.sents = []                           # (char_start, char_end)
        start = 0
        for m in _SENT_END_RE.finditer(self.norm):
            self.sents.append((start, m.end()))
            start = m.end() + 1
        if start < len(self.norm):
            self.sents.append((start, len(self.norm)))
        self.words = []                           # (key, char_start, char_end)
        for m in re.finditer(r"\S+", self.norm):
            k = _key(m.group(0))
            if k:
                self.words.append((k, m.start(), m.end()))
        self.keys = [w[0] for w in self.words]
        self.index = {}
        for i in range(len(self.keys) - MIN_RUN_WORDS + 1):
            self.index.setdefault(tuple(self.keys[i:i + MIN_RUN_WORDS]), []).append(i)

    def sentences_covering(self, a: int, b: int) -> str:
        """The complete sentences that overlap characters [a, b)."""
        hit = [s for s in self.sents if s[0] < b and s[1] > a]
        if not hit:
            return self.norm[a:b]
        return self.norm[hit[0][0]:hit[-1][1]]

    def find_quote(self, quote: str):
        """Character range of an explicit quote, or None."""
        q = normalize(quote).strip(" .,;:!?")
        q = re.sub(r"^(\.\.\.|…)\s*|\s*(\.\.\.|…)$", "", q)
        if len(q.split()) < MIN_QUOTE_WORDS:
            return None
        variants = [q] + ([q[0].swapcase() + q[1:]] if q[:1].isalpha() else [])
        for v in variants:                        # a quote may start mid-sentence
            at = self.norm.find(v)
            if at >= 0:
                return at, at + len(v)
        return None


def _runs(chunk: str, sources: dict) -> list:
    """Runs of MIN_RUN_WORDS or more in `chunk` that appear word for word in a source.

    Returns [(char_start, char_end, source id, source sentence text)], left to right.
    """
    words = []
    for m in re.finditer(r"\S+", chunk):
        k = "" if _CITE_RE.match(m.group(0)) else _key(m.group(0))
        words.append((k, m.start(), m.end()))
    keys = [w[0] for w in words]
    runs, i, n = [], 0, len(words)
    while i <= n - MIN_RUN_WORDS:
        gram = tuple(keys[i:i + MIN_RUN_WORDS])
        best = (0, None, 0)                       # length, source id, position in source
        if all(gram):
            for sid, src in sources.items():
                for pos in src.index.get(gram, ()):
                    length = MIN_RUN_WORDS
                    while (i + length < n and pos + length < len(src.keys)
                           and keys[i + length] and keys[i + length] == src.keys[pos + length]):
                        length += 1
                    if length > best[0]:
                        best = (length, sid, pos)
        length, sid, pos = best
        if length:
            src = sources[sid]
            sentence = src.sentences_covering(src.words[pos][1], src.words[pos + length - 1][2])
            runs.append((words[i][1], words[i + length - 1][2], sid, sentence))
            i += length
        else:
            i += 1
    return runs


def label(answer: str, world_sources: dict, kept_sources: dict | None = None) -> list:
    """Split `answer` into spans and label each one.

    world_sources / kept_sources map a source id to its full text. World
    sources are tried first, so a sentence found in both is MET.
    """
    world = {sid: _Source(t) for sid, t in world_sources.items()}
    kept = {sid: _Source(t) for sid, t in (kept_sources or {}).items()}
    both = {**world, **kept}
    text = answer.translate(_TRANS)
    spans, pos = [], 0

    def add(model_text: str, sid: str, sentence: str):
        lab = MET if sid in world else KEPT
        back = len(spans) - 1
        while back >= 0 and spans[back].label == GLUE:
            back -= 1
        last = spans[back] if back >= 0 else None
        if last and last.label == lab and last.sources == [sid] and last.quote == sentence:
            # two pointers at the same sentence: show it once
            last.text += "".join(s.text for s in spans[back + 1:]) + model_text
            del spans[back + 1:]
            return
        spans.append(Span(model_text, lab, [sid], sentence))

    def plain(chunk: str):
        if not chunk.strip():
            return
        if _GLUE_RE.match(chunk):
            spans.append(Span(chunk, GLUE))
        elif is_abstain(chunk):
            spans.append(Span(chunk, ABSTAIN))
        else:
            spans.append(Span(chunk, EXPECTED))

    def outside(chunk: str):
        at = 0
        for start, end, sid, sentence in _runs(chunk, both):
            plain(chunk[at:start])
            add(chunk[start:end], sid, sentence)
            at = end
        plain(chunk[at:])

    for m in _QUOTE_RE.finditer(text):
        outside(text[pos:m.start()])
        found = None
        for sid, src in both.items():
            where = src.find_quote(m.group(1))
            if where:
                found = (sid, src.sentences_covering(*where))
                break
        if found:
            add(m.group(0), *found)
        else:
            spans.append(Span(m.group(0), EXPECTED, [], m.group(1), claimed_quote=True))
        pos = m.end()
    outside(text[pos:])
    return spans


def verified(spans: list) -> list:
    """(source sentence, source ids, label) for every span that passed the match."""
    return [(s.quote, s.sources, s.label) for s in spans if s.label in (MET, KEPT)]
