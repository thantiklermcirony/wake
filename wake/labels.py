"""Labels are assigned by string match, never by a model's opinion.

Only the words inside a quote that is found, word for word, in a named
source are MET (or KEPT, when the source is the present). Everything the
model writes outside such a quote is EXPECTED: its own words, unverified.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

MET = "met"            # verbatim quote found in a world source
KEPT = "kept"          # verbatim quote found in the present
EXPECTED = "expected"  # the model's own words, unverified
ABSTAIN = "abstain"    # the model says the record does not contain the answer
GLUE = "glue"          # punctuation and citation marks only

MIN_QUOTE_WORDS = 3

_ABSTAIN_RE = re.compile(r"\b(not in the record|i (do not|don't|dont) know)\b", re.I)
_TRANS = str.maketrans({
    "“": '"', "”": '"', "„": '"', "«": '"', "»": '"',
    "‘": "'", "’": "'", "–": "-", "—": "-", " ": " ",
})
_QUOTE_RE = re.compile(r'"([^"]+)"')
_GLUE_RE = re.compile(r"^[\s\W\d]*(\[[^\]]{0,12}\][\s\W]*)*$")


def normalize(text: str) -> str:
    """Whitespace and quote-mark normalisation used on both sides of a match."""
    return re.sub(r"\s+", " ", text.translate(_TRANS)).strip()


def is_abstain(text: str) -> bool:
    return bool(_ABSTAIN_RE.search(text.translate(_TRANS)))


@dataclass
class Span:
    text: str
    label: str
    sources: list = field(default_factory=list)   # ids of sources containing the quote
    quote: str = ""                               # the quoted words, without marks
    claimed_quote: bool = False                   # in quote marks but found in no source


def _find(quote: str, sources: dict) -> list:
    """Ids of the sources that contain `quote` word for word."""
    q = normalize(quote).strip(" .,;:!?")
    q = re.sub(r"^(\.\.\.|…)\s*|\s*(\.\.\.|…)$", "", q)
    if len(q.split()) < MIN_QUOTE_WORDS:
        return []
    variants = {q}
    if q[:1].isalpha():
        variants.add(q[0].swapcase() + q[1:])     # a quote may start mid-sentence
    return [sid for sid, text in sources.items()
            if any(v in normalize(text) for v in variants)]


def label(answer: str, world_sources: dict, kept_sources: dict | None = None) -> list:
    """Split `answer` into spans and label each one.

    world_sources / kept_sources map a source id to its full text.
    """
    kept_sources = kept_sources or {}
    text = answer.translate(_TRANS)
    spans, pos = [], 0

    def outside(chunk: str):
        if not chunk.strip():
            return
        if _GLUE_RE.match(chunk):
            spans.append(Span(chunk, GLUE))
        elif is_abstain(chunk):
            spans.append(Span(chunk, ABSTAIN))
        else:
            spans.append(Span(chunk, EXPECTED))

    for m in _QUOTE_RE.finditer(text):
        outside(text[pos:m.start()])
        quote = m.group(1)
        in_world = _find(quote, world_sources)
        in_kept = _find(quote, kept_sources)
        if in_world:
            spans.append(Span(m.group(0), MET, in_world, quote))
        elif in_kept:
            spans.append(Span(m.group(0), KEPT, in_kept, quote))
        else:
            spans.append(Span(m.group(0), EXPECTED, [], quote, claimed_quote=True))
        pos = m.end()
    outside(text[pos:])
    return spans


def verified(spans: list) -> list:
    """(quote, source ids, label) for every span that passed the match."""
    return [(s.quote, s.sources, s.label) for s in spans if s.label in (MET, KEPT)]
