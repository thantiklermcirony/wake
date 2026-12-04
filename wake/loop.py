"""The loop: recall, expect, meet, measure, answer, keep.

Everything up to and including the expectation uses the saved state only:
belief and present. The world is not consulted until the expectation has
been formed and handed to the caller, so the prediction is a real one.

    0. Recall   kept items that share uncommon words with the question are
                proposed. Whether one speaks to the question is measured
                (relevance), not assumed.
    1. Expect   the model answers before looking: from belief alone, then
                with the relevant kept items in view. This is the initial
                prediction. Nothing outside has been consulted yet.
    2. Meet     the files are read again if they changed; the kept items the
                prediction relied on are put to their sources; the world is
                searched using the prediction.
    3. Measure  surprise: how much probability the prediction loses once the
                world has spoken, in bits.
    4. Answer   word-for-word quotes from named sources; labels by string
                match; warrant measured for every sentence shown.
    5. Keep     the present is brought into line with what was met.
    6. No self-feeding: the model's own unverified words never come back
       to it as facts.

Three things are measured and they are not the same thing:

    surprise    did the world move the expectation?          (decides what is new)
    relevance   does this sentence speak to this question?   (decides what is recalled)
    warrant     is the answer backed by a sentence that is in a standing
                source and speaks to the question?           (decides what is shown as known)
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field

from .belief import Belief, Gen, LN2
from .labels import (label, is_abstain, match_key, Span, MET, KEPT, EXPECTED, ABSTAIN)
from .present import Present
from .world import World

SYSTEM = "You are a careful assistant."
TAIL_SHORT = "Give your best answer in as few words as possible, with no sentence around it."
TAIL_QUOTE = ("Answer by copying, word for word and inside double quotes, the sentence "
              "or sentences from the sources that answer the question, each followed by "
              "its source number in square brackets. Add nothing that is not in the "
              "sources. If the sources do not contain the answer, say exactly: "
              "Not in the record.")
DECLINE = "Not in the record."
MAX_SUPPORTS = 4                           # supports recorded per kept item

# What meeting the world can do to something that was kept.
KEPT_NEW = "kept"                          # a new sentence was written to the present
MET_AGAIN = "met_again"                    # the world showed a kept sentence again
CORROBORATED = "corroborated"              # one more source supports a kept item
SOURCE_RETRACTED = "source_retracted"      # one source withdrew it; other support stands
SUPPORT_CHANGED = "support_changed"        # the value stands; the sentence backing it changed
VALUE_CHANGED = "value_changed"            # the record now says something else
RETRACTED = "retracted"                    # the record withdrew it and put nothing in its place


@dataclass
class Result:
    question: str
    expected: str                         # the initial prediction: belief and saved present only
    bare: str = ""                        # what belief alone would have said
    answer: str = ""                      # the answer after meeting the world
    spans: list = field(default_factory=list)
    sources: dict = field(default_factory=dict)   # source id -> {"name", "text", "kind"}
    surprise_bits: float | None = None    # None when there was nothing to measure against
    kept: object | None = None            # a NEW kept item, when something was kept
    refreshed: object | None = None       # an item already kept that the world showed again
    confirmed: bool = False               # the world made the expectation more likely
    recalled: list = field(default_factory=list)  # proposed kept items, with relevance_bits
    held: list = field(default_factory=list)      # the ones the prediction relied on
    world_touches_before_prediction: int = 0      # must be 0: the prediction did not look
    files_changed: int = 0                # files found new, changed or gone at this meeting
    events: list = field(default_factory=list)    # what the meeting did to the present
    let_go: list = field(default_factory=list)    # kept items that no longer stand at all
    warrant: dict = field(default_factory=dict)   # what backs the answer shown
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
        detail[sid] = {"name": n["name"], "text": n["text"], "kind": n["kind"],
                       "names": n.get("names") or [n["name"]]}
        if n.get("id"):
            detail[sid]["id"] = n["id"]
        lines.append(f"[{sid}] ({how}, from {n['name']}) {n['text']}")
    if not (world_src or kept_src):
        return "", world_src, kept_src, detail
    return "\n".join(lines), world_src, kept_src, detail


class Wake:
    def __init__(self, belief: Belief, world: World | None = None,
                 present: Present | None = None, k: int = 4, k_kept: int = 2,
                 k_recall: int = 3, relevant_bits: float = 3.0, confirm_bits: float = 1.0,
                 expect_tokens: int = 48, answer_tokens: int = 192):
        self.belief = belief
        self.world = world or World()
        self.present = present or Present()
        self.k, self.k_kept, self.k_recall = k, k_kept, k_recall
        self.relevant_bits = relevant_bits  # bits it must cost to decline, for a sentence to count
        self.confirm_bits = confirm_bits
        self.expect_tokens, self.answer_tokens = expect_tokens, answer_tokens

    # ------------------------------------------------------ the measurements
    def relevance(self, question: str, text: str, name: str = "present",
                  kind: str = "kept") -> float:
        """Does this one sentence speak to the question? In bits.

        The model is shown the sentence alone, as a record, and asked to
        quote what answers the question or else to decline. The number is
        how unlikely it finds declining: about 0 when the sentence has
        nothing to say to the question, large when it answers it.

        This is not surprise. An earlier version asked how far the sentence
        moved the model's bare answer, which mostly measured the arrival of
        a source and let unrelated sentences in (NOTES.md, 2026-12-05).
        """
        block = _block([], [{"kind": kind, "text": text, "name": name}])[0]
        lp = self.belief.score_text(_messages(question, block, TAIL_QUOTE), DECLINE)
        return -lp / LN2

    def _warrant(self, question: str, res: Result, known: dict) -> dict:
        """What backs the answer shown: for every sentence labelled Met or Kept,
        which standing sources say it and whether it speaks to the question."""
        supports = []
        for s in res.spans:
            if s.label not in (MET, KEPT):
                continue
            src = res.sources[s.sources[0]]
            key = match_key(s.quote)
            if key not in known:
                known[key] = self.relevance(question, s.quote, src["name"],
                                            "kept" if s.label == KEPT else "carried")
            if s.label == MET:
                seen = dict.fromkeys([src["name"]] + [d["name"] for d in res.sources.values()
                                                      if d["kind"] == "world"])
                names = [n for n in seen if self.world.says(n, s.quote)]
                standing = "met now"
            else:
                names = list(src.get("names") or [src["name"]])
                says = [self.world.says(n, s.quote) for n in names]
                standing = ("kept; its source still says it" if any(v for v in says)
                            else "kept; its source is not at hand")
            supports.append({"quote": s.quote, "label": s.label, "sources": names,
                             "standing": standing,
                             "relevance_bits": round(known[key], 3),
                             "on_point": known[key] >= self.relevant_bits})
        on_point = [x for x in supports if x["on_point"]]
        return {"supports": supports,
                "warranted": bool(on_point),
                "independent_sources": len({n for x in on_point for n in x["sources"]})}

    # -------------------------------------------------------------- recall
    def _recall(self, question: str, carried: list, now: float) -> list:
        """Proposals from the saved present. The world is not consulted."""
        notes, seen = [], set()
        for it in self.present.search(question, self.k_recall, now):
            notes.append({"kind": "kept", "id": it.id, "text": it.text(),
                          "name": ", ".join(it.sources()) or "present",
                          "names": it.sources()})
            seen.add(match_key(it.text()))
        for quote, name in carried:
            if match_key(quote) not in seen:
                seen.add(match_key(quote))
                notes.append({"kind": "carried", "id": None, "text": quote, "name": name})
        return notes

    # ----------------------------------------------------------------- ask
    def ask(self, question: str, carried: list | None = None,
            now: float | None = None, on_predict=None) -> Result:
        """Ask one question.

        on_predict, if given, is called with the Result as soon as the initial
        prediction exists and before the world has been consulted in any way,
        so the prediction can be put on record first.
        """
        t0 = time.time()
        now = t0 if now is None else now
        res = Result(question=question, expected="")
        touched = self.world.touched

        # 0. Recall, from the saved present only
        notes = self._recall(question, list(carried or []), now)

        # 1. Expect: belief alone, then with the kept items that speak to the question
        bare: Gen = self.belief.generate(_messages(question, "", TAIL_SHORT),
                                         max_tokens=self.expect_tokens)
        res.bare = bare.text
        relevance = {}
        for n in notes:
            n["relevance_bits"] = self.relevance(question, n["text"], n["name"], n["kind"])
            relevance[match_key(n["text"])] = n["relevance_bits"]
        res.recalled = [dict(n) for n in notes]
        held = sorted((n for n in notes if n["relevance_bits"] >= self.relevant_bits),
                      key=lambda n: -n["relevance_bits"])[: self.k_kept]
        if held:
            exp = self.belief.generate(_messages(question, _block([], held)[0], TAIL_SHORT),
                                       max_tokens=self.expect_tokens)
        else:
            exp = bare
        res.expected = exp.text
        res.held = [dict(n) for n in held]
        res.world_touches_before_prediction = self.world.touched - touched
        if on_predict is not None:
            on_predict(res)

        # 2. Meet. Only now is anything outside consulted.
        res.files_changed = self.world.refresh()
        for n in held:                      # what the prediction relied on is put to its source
            if n["kind"] != "kept":
                continue
            item = self.present.get(n["id"])
            n["supports"] = [] if item is None else [
                (dict(m), self.world.says(m["source"], m["quote"])) for m in item.met]
        withdrawn_any = any(v is False for n in held for _m, v in n.get("supports", []))
        standing = []
        for n in held:
            if n["kind"] != "kept" or not n.get("supports"):
                standing.append(n)
                continue
            left = [m for m, v in n["supports"] if v is not False]
            if left:                        # shown with only the support that still stands
                quotes = list(dict.fromkeys(m["quote"] for m in left))
                names = list(dict.fromkeys(m["source"] for m in left))
                standing.append({**n, "text": " ".join(quotes), "name": ", ".join(names),
                                 "names": names})
        query = question if is_abstain(exp.text) else f"{question} {exp.text}"
        hits = [p for p, _ in self.world.search(query, self.k)]
        reserve = max(self.answer_tokens, self.expect_tokens) + 8
        while True:
            block, world_src, kept_src, res.sources = _block(hits, standing)
            if not hits or self.belief.fits(_messages(question, block, TAIL_QUOTE), reserve):
                break
            hits = hits[:-1]      # too much to read at once: let go of the weakest passage

        if not world_src and not kept_src and not withdrawn_any:
            # the world is silent and nothing is held: the expectation stands, as what it is
            res.answer = exp.text
            res.spans = [Span(exp.text, ABSTAIN if is_abstain(exp.text) else EXPECTED)]
            res.seconds = time.time() - t0
            res.cost = self.belief.cost()
            return res

        # 3. Measure surprise: the same prediction, scored with what now stands in view
        if world_src or withdrawn_any:
            lp_after = self.belief.score(_messages(question, block, TAIL_SHORT), exp)
            res.surprise_bits = (exp.logprob - lp_after) / LN2
            res.confirmed = res.surprise_bits <= -self.confirm_bits

        # 4. Answer: quotes from named sources, labelled by string match
        if world_src or kept_src:
            ans = self.belief.generate(_messages(question, block, TAIL_QUOTE),
                                       max_tokens=self.answer_tokens)
            res.answer = ans.text
            res.spans = label(ans.text, world_src, kept_src)
        else:
            res.answer = DECLINE
            res.spans = [Span(DECLINE, ABSTAIN)]
        res.warrant = self._warrant(question, res, relevance)

        # 5. Bring the present into line with what was met
        self._reconcile(res, question, exp, held, now)
        res.seconds = time.time() - t0
        res.cost = self.belief.cost()
        return res

    # ------------------------------------------------------------ reconcile
    def _reconcile(self, res: Result, question: str, exp: Gen, held: list, now: float) -> None:
        """Surprise says whether the world moved the expectation. Warrant says which
        shown sentences are in a standing source and speak to the question. Only
        sentences with warrant can support anything that is kept."""
        bits = res.surprise_bits
        moved = bits is not None and bits >= self.present.keep_bits
        new = []                                # warranted sentences met in the world now
        for x in res.warrant.get("supports", []):
            if x["label"] == MET and x["on_point"]:
                new.extend((x["quote"], name) for name in x["sources"])
        used = set()

        def event(kind, item, **more):
            res.events.append({"type": kind, "item": item.id, "text": item.text(),
                               "sources": item.sources(), **more})

        for n in held:
            if n["kind"] != "kept" or not n.get("supports"):
                continue
            item = self.present.get(n["id"])
            if item is None:
                continue
            gone = [m for m, v in n["supports"] if v is False]
            left = [m for m, v in n["supports"] if v is not False]
            mine = {match_key(m["quote"]) for m in item.met}
            same = [x for x in new if match_key(x[0]) in mine]
            if left:
                for m in gone:                   # independent evidence is preserved
                    self.present.drop_support(item, m["quote"], m["source"])
                if gone:
                    event(SOURCE_RETRACTED, item, retracted=[m["source"] for m in gone])
                if same and bits is not None:
                    added = [s for q, s in same if self.present.add_support(item, q, s)]
                    res.refreshed = self.present.refresh(item, question, bits, now)
                    event(CORROBORATED if added else MET_AGAIN, item,
                          **({"added": added} if added else {}))
                    used.update(same)
                continue
            # every source that supported it has withdrawn it
            fresh = [x for x in new if x not in used]
            if fresh and not moved:
                was = item.text()
                self.present.replace_supports(item, fresh, now)
                res.refreshed = item
                event(SUPPORT_CHANGED, item, was=was)
                used.update(fresh)
            else:
                self.present.forget(item.id)
                res.let_go.append(item)
                event(VALUE_CHANGED if (fresh and moved) else RETRACTED, item)

        rest = [x for x in new if x not in used]
        if rest and bits is not None:
            old = self.present.find(rest)
            if old is not None:
                mine = {match_key(m["quote"]) for m in old.met}
                added = [s for q, s in rest if match_key(q) in mine
                         and self.present.add_support(old, q, s)]
                res.refreshed = self.present.refresh(old, question, bits, now)
                event(CORROBORATED if added else MET_AGAIN, old,
                      **({"added": added} if added else {}))
            elif moved:
                res.kept = self.present.keep(question, exp.text, rest, bits, now)
                if res.kept is not None:
                    event(KEPT_NEW, res.kept)
            else:
                # The world agreed with a prediction that rested on one kept item, and
                # showed a sentence that item does not hold yet: the same value, said
                # again elsewhere or in other words. That is one more support for it.
                solo = [n for n in held if n["kind"] == "kept"
                        and any(v is not False for _m, v in n.get("supports", []))]
                item = self.present.get(solo[0]["id"]) if len(solo) == 1 else None
                if item is not None and len(item.met) < MAX_SUPPORTS:
                    added = [s for q, s in rest[: MAX_SUPPORTS - len(item.met)]
                             if self.present.add_support(item, q, s)]
                    if added:
                        res.refreshed = self.present.refresh(item, question, bits, now)
                        event(CORROBORATED, item, added=added, in_other_words=True)


class Conversation:
    """Several questions in a row, without self-feeding.

    Only verified quotes from earlier turns can re-enter, and only when they
    speak to the new question. The model's own unverified sentences are shown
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
