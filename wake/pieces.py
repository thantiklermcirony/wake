"""The pieces of a question, and what the page gives back when one is taken away.

A fact joins things: this number goes with that thing, this name with that
deed. A question states all of a join but one piece and asks for the piece
that is missing. Reading supplies it. The same act can be done to any other
piece: leave it out of the question, and with the sentence and the answer in
view let the model write what belongs there. What it writes is then compared
with what was asked by a program.

Numbers and names are what a rewording leaves alone, so for those a program can
say "the same" or "another" without anybody's opinion. For the other words it
cannot: "shuts its doors" for "closes" is a rewording, "visitors" for "rooms" is
another thing, and both are just two words that differ. For those the two
words are set side by side and one question is put about them alone.

Tried in practice only (gates/pieces.py, gates/swap.py; PREREG/PIECES-1.md,
SWAP-1.md, SWAP-2.md), and it has not earned a place: handed a clean answer in a
town it is nearly exact; on real pages it failed by its rule; inside the mind,
as a licence, it made the mind worse. The mind uses it only when asked to, with
point={"pieces": "measure"} (take the pieces away and write down what came
back; decide as before) or "licence" (see wake/pointer.py).
"""
from __future__ import annotations

import re

# Words that carry no content of their own. Fixed before the first count and not tuned after.
STOP = set("""a an the of in on at to for from by with and or but is are was were be been being
do does did has have had how what when where which who whom whose why that this these those it
its as into than then there their his her he she they them we you your i me my our us not no nor
so such can could would should may might must will shall many much most more some any each every
other also only just very about over under between during before after up down out off again
further both few own same too s t d ll m o re ve y name called known used first one two""".split())


def stem(word: str) -> str:
    for end in ("ing", "ed", "es", "s"):
        if len(word) > 4 and word.endswith(end):
            return word[:-len(end)]
    return word


MOST = 5                # pieces taken away from one question
GAP = "____"
JOINS = {"of", "the", "for", "and", "de", "la", "le", "von", "van", "du", "del", "da", "di", "al"}
ASKS = {"what", "which", "whose"}                   # the word after one of these is the kind of thing asked for
OPENERS = STOP | {"according", "besides", "along", "aside", "apart", "prior", "following", "despite",
                  "although", "while", "since", "until", "through", "among", "within", "without",
                  "because", "due", "per", "like", "unlike", "instead", "rather", "approximately",
                  "roughly", "besides", "today", "currently", "originally", "typically", "generally"}
PRONOUNS = {"he", "she", "it", "they", "him", "her", "them", "his", "hers", "its", "their", "theirs",
            "this", "that", "these", "those", "there", "here", "who", "whom", "which", "what", "one",
            "none", "nothing", "unknown", "blank", "n", "a", "not", "no", "yes"}
FILL = ("Some words of the question are left out, where the line is. Write the words that belong "
        "there, going only by what you have just read. Give those words only.")
SAME = "Do these two mean the same thing? Answer Yes or No."

_TOKEN = re.compile(r"\d[\d,.:]*\d(?:['’]?[a-z]{1,2})?|\d(?:['’]?[a-z]{1,2})?|[^\W\d_]+(?:[-'’][^\W\d_]+)*")


def _kind(text: str, first: bool) -> str | None:
    """number, name, word, or None for a word that carries nothing."""
    low = text.lower()
    if text[0].isdigit():
        return "number"
    if text[0].isupper() and low not in STOP and not (first and low in OPENERS) and len(text) > 1:
        return "name"
    if low in STOP or len(low) < 3:
        return None
    return "word"


def pieces(question: str, most: int = MOST) -> list:
    """The pieces of a question that can be taken away, by code: each number, each name
    (neighbouring capitals are one name, "Gulf of Palermo" too), and the other content
    words. The word that says what kind of thing is asked for ("what YEAR") is left in.
    Numbers and names first, then the longest words, at most `most`; in the question's order."""
    toks = [(m.group(), m.start(), m.end()) for m in _TOKEN.finditer(question or "")]
    kinds = [_kind(t, i == 0) for i, (t, _, _) in enumerate(toks)]
    for i, (t, _, _) in enumerate(toks[:-1]):
        if t.lower() in ASKS and kinds[i + 1] == "word":
            kinds[i + 1] = None
    out, i = [], 0
    while i < len(toks):
        k = kinds[i]
        if k is None:
            i += 1
            continue
        j = i
        if k == "name":                               # run on through neighbouring capitals
            while True:
                if j + 1 < len(toks) and kinds[j + 1] == "name" and toks[j + 1][1] - toks[j][2] <= 2:
                    j += 1
                elif (j + 2 < len(toks) and toks[j + 1][0].lower() in JOINS and kinds[j + 2] == "name"
                      and toks[j + 2][1] - toks[j][2] <= len(toks[j + 1][0]) + 2):
                    j += 2
                else:
                    break
        out.append({"text": question[toks[i][1]:toks[j][2]], "kind": k, "at": [toks[i][1], toks[j][2]]})
        i = j + 1
    typed = [p for p in out if p["kind"] != "word"]
    rest = sorted((p for p in out if p["kind"] == "word"), key=lambda p: -len(p["text"]))
    keep = (typed + rest)[:most]
    return sorted(keep, key=lambda p: p["at"][0])


def without(question: str, piece: dict) -> str:
    return question[:piece["at"][0]] + GAP + question[piece["at"][1]:]


def _stems(text) -> set:
    return {stem(w.lower()) for w in re.findall(r"[^\W\d_]+", text or "") if len(w) > 1}


def _digits(text) -> set:
    return {re.sub(r"\D", "", m) for m in re.findall(r"\d[\d,.]*\d|\d", text or "")}


def _initials(text) -> str:
    return "".join(w[0] for w in re.findall(r"[^\W\d_]+", text or "") if w[0].isupper())


def _values(text) -> set:
    """Numbers as whole things: 9:15 is one value, not a 9 and a 15."""
    return {re.sub(r"\D", "", m) for m in re.findall(r"\d[\d,.:]*\d|\d", text or "")}


def held(piece: dict, text: str) -> bool:
    """Does a text hold this number or name of a question? By code: a number as a whole value,
    a name by each of its words (a final s or ed apart, or one letter). No model is asked, so
    "the company" does not hold "Shell": that takes knowing what the words stand for."""
    if piece["kind"] == "number":
        return _values(piece["text"]) <= _values(text)
    have = _stems(text)
    for w in re.findall(r"[^\W\d_]+", piece["text"]):
        low = w.lower()
        if len(low) < 2 or low in JOINS:
            continue
        if not (low in have or stem(low) in have or any(_near(low, h) for h in have)):
            return False
    return True


def _near(a: str, b: str) -> bool:
    """The same word but for one letter (a misspelt name)."""
    a, b = a.lower(), b.lower()
    if a == b:
        return True
    if min(len(a), len(b)) < 4 or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    short, long_ = sorted((a, b), key=len)
    return any(long_[:i] + long_[i + 1:] == short for i in range(len(long_)))


def came_back(piece: dict, wrote: str, question: str, sentence: str, said: str = "",
              only: bool = False) -> str:
    """What came back when a piece was taken away: the second rule, fixed after PIECES-1 and
    before it was used on anything (PREREG/SWAP-1.md). It knows that a whole statement may be
    written where a few words were asked for. A piece is KEPT if it is anywhere in what was
    written. It is CHANGED only if it is not, and what was written holds another number, or
    another name, that the sentence has and that neither the question nor the answer has: the
    page's own other value. Anything else is unlike (other words) or silent (nothing new).

    `only` (added before SWAP-2, after four swaps in SWAP-1 were missed because the whole
    sentence was written): a number or name counts as kept only if the sentence's OTHER values
    did not come back with it. If they did, the writing does not say which goes with what was
    asked, and the answer is "both"."""
    wrote = (wrote or "").strip().strip("_ .\"'“”")
    theirs = _stems(wrote) - STOP - PRONOUNS
    words_of = lambda t: re.findall(r"[^\W\d_]+", t or "")                 # noqa: E731
    if piece["kind"] == "number":
        back = _values(wrote)
        other = (back - _values(question) - _values(said)) & _values(sentence)
        if _values(piece["text"]) & back:
            return "both" if only and other else "kept"
        if other:
            return "changed"
        return "silent" if not theirs and not back else "unlike"
    mine = words_of(piece["text"])
    if piece["kind"] == "name":
        last = mine[-1]
        taken = {w.lower() for w in words_of(question) + words_of(said)}
        there = {w.lower() for w in words_of(sentence)}
        new = [w for w in words_of(wrote) if w[0].isupper() and w.lower() not in STOP | PRONOUNS | taken
               and w.lower() in there]
        short, long_ = sorted((piece["text"], wrote), key=len)
        if any(_near(last, w) for w in words_of(wrote)) or (
                len(short) > 1 and short.isupper() and short == _initials(long_)):
            return "both" if only and new else "kept"
        if new:
            return "changed"
    elif (_stems(piece["text"]) - STOP) & theirs:
        return "kept"
    if not theirs or theirs <= (_stems(said) - STOP):
        return "silent"
    return "unlike"


def others(wrote: str, question: str, said: str = "") -> str:
    """The content words of what was written that neither the question nor the answer has,
    in the order written: what the page put where a word of the question was taken out."""
    taken = _stems(question) | _stems(said)
    as_written = {w.lower() for w in re.findall(r"[^\W_]+", f"{question} {said}")}
    out = []
    for w in re.findall(r"[^\W_]+", wrote or ""):
        low = w.lower()
        if low in STOP or low in PRONOUNS or len(low) < 2 or low in as_written or stem(low) in taken or w in out \
                or any(c.isdigit() for c in w):
            continue
        out.append(w)
    return " ".join(out[:4])


def given_back(belief, under, question: str, sentence: str, said: str) -> dict:
    """Each piece of the question taken away in turn and written back with only the sentence
    and the answer in view. `under(shown, tail)` builds what the model reads (the mind's own).

    Numbers and names are judged by code (`came_back`, the strict reading). A word that came
    back as other words is set beside them, and one question is put about the two alone:
    do they mean the same thing?

        clash       a number or a name came back as the sentence's other one
        licence_a   there is a number or a name in the question, and every one came back
        licence_b   that, and every other word came back too, or came back as words the
                    model says mean the same
    """
    out = []
    for piece in pieces(question):
        lines = belief.expect(
            under(sentence, f"Question: {without(question, piece)}\nAnswer: {said}\n{FILL}"),
            24, others=False).text.strip().splitlines()
        wrote = lines[0] if lines else ""
        entry = {"text": piece["text"], "kind": piece["kind"], "wrote": wrote,
                 "came": came_back(piece, wrote, question, sentence, said, only=True)}
        if piece["kind"] == "word" and entry["came"] == "unlike":
            entry["other"] = others(wrote, question, said)
            entry["same"] = belief.yes(under(
                "", f"First: {piece['text']}\nSecond: {entry['other']}\n{SAME}")) if entry["other"] else None
        out.append(entry)
    typed = [p for p in out if p["kind"] != "word"]
    rest = [p for p in out if p["kind"] == "word"]
    a = bool(typed) and all(p["came"] == "kept" for p in typed)
    b = a and all(p["came"] == "kept" or (p["came"] == "unlike" and (p.get("same") or 0.0) >= 0.5) for p in rest)
    return {"pieces": out, "clash": any(p["came"] == "changed" for p in typed),
            "typed": len(typed), "typed_kept": sum(p["came"] == "kept" for p in typed),
            "words_differ": [[p["text"], p.get("other"), p.get("same")] for p in rest if p["came"] == "unlike"],
            "licence_a": a, "licence_b": b}
