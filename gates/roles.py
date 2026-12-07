"""Pointing at the parts of an event, before any claim is shown (a pilot; practice, not a gate)

Forecast: PREREG/ROLES-1.md.

VIEW-1 asked the model to write a sentence again so that it stood by itself, and it
did so one time in four. This asks for less. Some words of a page are marked: one
thing that happened. A program lists the names in the paragraph, and the dates, and
numbers them, nine at a time. The model is asked one narrow thing at a time and
replies with a number, or 0 for none of these: who did it, who else took part,
when, and whether the page says it is so, says it is not so, or says that someone
reports it. No question from an asker, no answer and no claim is in view. What it
points at is the record of the event.

    some three dozen events from the forty articles of SECOND-1, chosen and read by
    hand, each with its parts written down (gates/roles_events.json)

Then questions are put to each record, each with its own parts marked by hand: a
true one, the same in other words, one with a participant, a role or a date changed,
one the page leaves open, one that takes for granted what the page says is not so,
and one that keeps the participants and changes what was done. Where people wrote
such a question about that very event (SQuAD 2.0), it is theirs. A program joins
question and record: each part the question states has to be the record's own, and
the part it asks for has to be there.

    by hand        the join on the record as written down: the most the program can do
    as pointed     the join on the record the model pointed out
    the verifier   the mind reading the marked sentence by itself, as now, at 3 in 4
                   (and with the paragraph's own "can this be answered")
    both           the verifier's answer, given only where the join does not object

So a wrong answer can be traced: to the pointing (by hand right, as pointed wrong)
or to the joining (by hand wrong).

    python -m gates.roles check --data squad/train-v2.0.json
    python -m gates.roles run --model M --data squad/train-v2.0.json --part 0 --of 3 --out out/roles-qwen-1.5b/roles_0.json
    python -m gates.roles tally --shards out/roles-qwen-1.5b --out RESULT/practice/ROLES-<commit>-qwen-1.5b.json

ROLES-2 (PREREG/ROLES-2.md): the same events pointed out by other readers and nothing else
asked of them (`run --records-only`), their records joined to the same questions, and used
as the check on the answers the 1.5B mind gave in ROLES-1 (`tally --verifier`).
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys
import time

from wake.mind import CAN, READ, SELF, Wake, sentences
from wake.odds import chance, real
from wake.pieces import OPENERS, PRONOUNS, STOP, _values, held

ROLES = ("who", "with", "when")
STANCES = ("says", "denies", "reports")
KINDS = ("true", "paraphrase", "swap", "open", "denied", "deed")
MOST = 9                    # options numbered at one time, so that each number is one digit
LINE = 0.75
HERE = os.path.dirname(os.path.abspath(__file__))

MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
YEAR = r"(?:1[0-9]{3}|20[0-2][0-9])"
DATE = re.compile(
    rf"\b(?:(?:{MONTHS}) \d{{1,2}}, {YEAR}|\d{{1,2}} (?:{MONTHS}) {YEAR}|(?:{MONTHS}) {YEAR}|\d{{1,2}} (?:{MONTHS})"
    rf"|{YEAR}-\d{{2}}-\d{{2}}|{YEAR}[–-]\d{{2}}(?!\d)|{YEAR}s|{YEAR})\b")
CALENDAR = set(MONTHS.lower().split("|"))
INNER = {"of", "de", "la", "le", "von", "van", "du", "del", "da", "di", "al"}     # may stand inside one name
_TOKEN = re.compile(r"\d+-[^\W\d_]+|[^\W\d_]+\d*(?:[-'’][^\W\d_]+\d*)*|\d[\d,.:–-]*\d|\d")

POINT = "Reply with the number of the one it is, or 0 if it is none of these or the passage does not say."
GENERIC = {"who": "Who or what do the words between << and >> say did it?",
           "with": "Who or what else do the words between << and >> say took part: "
                   "the one it was done to, with or for?",
           "when": "When do the words between << and >> say it happened?"}
STANCE = ("About what the words between << and >> tell of:\n"
          "1. The passage says it is so.\n2. The passage says it is not so.\n"
          "3. The passage says that someone claims or reports it.\nReply with the number only.")
STANCE_OF = ("Does the passage say that this happened: {event}?\n"
             "1. It says it happened.\n2. It says it did not happen.\n"
             "3. It says that someone claims or reports that it happened.\nReply with the number only.")
ST1 = "When did St1 and Reitan Group announce an agreement?"
ASKS = ("What does the question between << and >> ask for?\n1. Who did it.\n"
        "2. Who or what else took part: the one it was done to, with or for.\n3. When it happened.\n"
        "Reply with the number only, or 0 if it asks for none of these.")


# ------------------------------------------------------------------------------------ the spans
def dates(text: str) -> list:
    return [(m.group(0), m.start(), m.end()) for m in DATE.finditer(text)]


def _is_name(word: str) -> bool:
    first = next((c for c in word if c.isalpha()), "")
    return first.isupper()


def names(paragraph: str, source: str = "") -> list:
    """The names in a paragraph, by code: runs of capitalised words, a small word such as "of"
    allowed inside one and a number after one ("Xbox 360"). A comma, a bracket, a date or an 's
    ends a name. A small word that opens a sentence is not part of one ("In Dunedin"), and a
    lone capitalised word that opens a sentence counts only if the same word is capitalised
    somewhere inside a sentence too, or is in the name of the page (`source`). Months are left
    out. Each with the sentences it is in."""
    cut = sentences(paragraph)
    inside = {w.lower() for w in re.findall(r"[^\W\d_]+", source.rpartition("#")[0] or source)}
    for s in cut:
        for i, m in enumerate(_TOKEN.finditer(s)):
            if i and _is_name(m.group(0)):
                inside.add(_bare(m.group(0)).lower())
    small = STOP | OPENERS | PRONOUNS
    found: dict = {}
    for j, s in enumerate(cut):
        taken = [(a, b) for _, a, b in dates(s)]
        toks = [m for m in _TOKEN.finditer(s) if not any(a <= m.start() < b for a, b in taken)]
        if not toks:
            continue
        opening = toks[0].start()
        run: list = []

        def close():
            while run and run[-1].group(0).lower() in INNER:
                run.pop()
            while len(run) > 1 and run[0].start() == opening and run[0].group(0).lower() in small:
                run.pop(0)
            if not run:
                return
            text = _bare(s[run[0].start():run[-1].end()])
            low = text.lower()
            lone = len([m for m in run if m.group(0).lower() not in INNER and not m.group(0)[0].isdigit()]) <= 1
            first = run[0].start() == opening
            if len(text) < 2 or not any(c.isalpha() for c in text) or low in CALENDAR:
                return
            if lone and (low in small or (first and low not in inside)):
                return
            found.setdefault(low, {"text": text, "at": [], "where": {}})["at"].append(j)
            found[low]["where"].setdefault(j, run[0].start())

        for m in toks:
            w = m.group(0)
            joined = run and s[run[-1].end():m.start()].strip(" ") in ("", "-")
            if _is_name(w) or (run and joined and (w.lower() in INNER or w.isdigit())):
                if run and not joined:
                    close()
                    run = []
                if _is_name(w) or run:
                    run.append(m)
                if w.endswith(("'s", "’s")):          # whose it is ends the name
                    close()
                    run = []
            else:
                close()
                run = []
        close()
    return list(found.values())


def _bare(text: str) -> str:
    for end in ("'s", "’s"):
        text = text.removesuffix(end)
    return text


def options(paragraph: str, marked: int, role: str, source: str = "") -> list:
    """What may be pointed at for one part of what sentence `marked` tells of: the dates of the
    paragraph for "when", its names for the others. Those of the marked sentence first, then
    those of the nearest sentences, earlier before later. All of them: they are shown nine at
    a time (`point`)."""
    cut = sentences(paragraph)
    if role == "when":
        found: dict = {}
        for j, s in enumerate(cut):
            for text, a, _ in dates(s):
                found.setdefault(text, {"text": text, "at": [], "where": {}})["at"].append(j)
                found[text]["where"].setdefault(j, a)
        found = list(found.values())
    else:
        found = names(paragraph, source)

    def near(x):
        d = min(x["at"], key=lambda j: (abs(j - marked), j > marked))
        return abs(d - marked), d > marked, x["where"][d]
    return [x["text"] for x in sorted(found, key=near)]


def _when(text: str) -> tuple:
    """The years, the month and the day of a date as written; what is not written is None."""
    t = text.strip()
    iso = re.fullmatch(rf"({YEAR})-(\d{{2}})-(\d{{2}})", t)
    if iso:
        return {int(iso[1])}, int(iso[2]), int(iso[3])
    years = {int(y) for y in re.findall(rf"(?<!\d){YEAR}(?!\d)", t)}
    season = re.fullmatch(rf"({YEAR})[–-](\d{{2}})", t)
    if season:
        years = {int(season[1]), int(season[1]) // 100 * 100 + int(season[2])}
    decade = re.fullmatch(rf"({YEAR})s", t)
    if decade:
        years = set(range(int(decade[1]), int(decade[1]) + 10))
    month = next((i + 1 for i, name in enumerate(MONTHS.split("|")) if re.search(rf"\b{name}\b", t)), None)
    rest = re.sub(rf"{YEAR}s?", " ", t)
    day = re.search(r"(?<!\d)(\d{1,2})(?!\d)", rest) if month else None
    return years, month, int(day[1]) if day else None


def same_date(a: str, b: str) -> bool:
    """Two dates that can be one day: whatever both write (year, month, day) is the same, and
    they write a year in common. So "2007" and "27 August 2007" agree; "April 2010" and
    "October 2010" do not."""
    (ya, ma, da), (yb, mb, db) = _when(a), _when(b)
    if not ya or not yb or not ya & yb:
        return False
    return (ma is None or mb is None or ma == mb) and (da is None or db is None or da == db)


def same_name(a: str | None, b: str | None) -> bool:
    """Two wordings of one name or one date, as far as a program can say: every word of one is
    in the other ("Shell" and "Royal Dutch Shell"; "Enid Lyons" and "Dame Enid Lyons"), or the
    two dates can be one day."""
    if not a or not b:
        return False
    if DATE.search(a) and DATE.search(b) and not names(a) and not names(b):
        return same_date(a, b)
    return held({"kind": "name", "text": a}, b) or held({"kind": "name", "text": b}, a)


def agrees(said: str | None, mine) -> bool:
    """`mine`: the wordings a record has for one part (a list)."""
    return any(same_name(said, m) for m in mine or [])


def named_in(question: str, text: str) -> bool:
    """Is every name and every number of a question in a text? The check by names and numbers
    alone, which a changed participant passes whenever the other name is on the page."""
    ok = all(held({"kind": "name", "text": n["text"]}, text) for n in names(question))
    return ok and _values(question) <= _values(text)


# ------------------------------------------------------------------------------------ the pointing
def _one(belief, shown: str, ask: str, opts: list, tail: str = POINT) -> tuple:
    listed = "\n".join(f"{i + 1}. {x}" for i, x in enumerate(opts))
    p = belief.begins([{"role": "system", "content": SELF},
                       {"role": "user", "content": shown + f"{ask}\n{listed}\n{tail}", "keep": len(shown)}],
                      [str(i) for i in range(len(opts) + 1)])
    total = sum(p)
    best = max(range(len(p)), key=lambda i: p[i])
    return (None if best == 0 else opts[best - 1]), (p[best] / total if total > 0 else 0.0), total


def point(belief, shown: str, ask: str, opts: list) -> dict:
    """One narrow question, answered with a number. The options are shown nine at a time; if
    more than one nine has an answer, those answers are shown together and it chooses again.
    `mass`: how much of what the model would begin its reply with is one of the numbers
    offered at all, at the least over the times it was asked."""
    out = {"said": None, "options": opts, "mass": None, "p": None, "asked": bool(opts), "calls": 0}
    if not opts:
        return out
    winners, masses, p = [], [], 0.0
    for a in range(0, len(opts), MOST):
        said, p, mass = _one(belief, shown, ask, opts[a:a + MOST])
        masses.append(mass)
        out["calls"] += 1
        if said is not None:
            winners.append(said)
    if len(winners) > 1:
        out["met"] = winners
        said, p, mass = _one(belief, shown, ask, winners[:MOST])
        masses.append(mass)
        out["calls"] += 1
        winners = [said] if said is not None else []
    out.update(said=winners[0] if winners else None, mass=round(min(masses), 4), p=round(p, 4))
    return out


def stance(belief, shown: str, ask: str) -> dict:
    p = belief.begins([{"role": "system", "content": SELF},
                       {"role": "user", "content": shown + ask, "keep": len(shown)}], ["1", "2", "3"])
    total = sum(p)
    best = max(range(3), key=lambda i: p[i])
    return {"said": STANCES[best], "mass": round(total, 4), "p": round(p[best] / total, 4) if total > 0 else None}


def mark_in(paragraph: str, sentence: int, mark: str | None = None) -> str:
    """The paragraph with the words that tell of the event between << and >>."""
    mark = mark or sentences(paragraph)[sentence]
    if paragraph.count(mark) != 1:
        raise ValueError(f"the marked words must be in the paragraph once: {mark!r}")
    return paragraph.replace(mark, f"<<{mark}>>", 1)


def record_of(belief, source: str, paragraph: str, sentence: int, asks: dict, mark: str | None = None,
              event: str | None = None) -> dict:
    """The event as the model points it out, one part at a time. Only the parts in `asks` are
    asked for. What it pointed at for "who" is not offered again for "with"."""
    shown = f"{READ}\n[{source}] {mark_in(paragraph, sentence, mark)}\n\n"
    out = {}
    for r in ROLES:
        if r not in asks:
            continue
        opts = options(paragraph, sentence, r, source)
        if r == "with" and out.get("who", {}).get("said"):
            opts = [o for o in opts if not same_name(o, out["who"]["said"])]
        out[r] = point(belief, shown, asks[r], opts)
    out["stance"] = stance(belief, shown, STANCE_OF.format(event=event) if event else STANCE)
    return out


def parts_of(belief, question: str) -> dict:
    """A question's own parts, pointed out the same way: what it asks for, and what it states."""
    shown = f"{READ}\n<<{question}>>\n\n"
    p = belief.begins([{"role": "system", "content": SELF},
                       {"role": "user", "content": shown + ASKS, "keep": len(shown)}], ["0", "1", "2", "3"])
    total = sum(p)
    best = max(range(4), key=lambda i: p[i])
    out = {"asks": None if best == 0 else ROLES[best - 1], "asks_mass": round(total, 4)}
    for r in ROLES:
        if r == out["asks"]:
            continue
        opts = options(question, 0, r)
        if r == "with" and out.get("who", {}).get("said"):
            opts = [o for o in opts if not same_name(o, out["who"]["said"])]
        out[r] = point(belief, shown, GENERIC[r], opts)
    return out


# ------------------------------------------------------------------------------------ the join
def join(record: dict, question: dict, either_order: bool = False) -> dict:
    """Does this question go through this event? `record`: for each part it has, the wordings
    of it (a list; empty where the page does not say), and a stance. `question`: the part it
    asks for and the parts it states. Every part it states has to be the record's own, and the
    part it asks for has to be there.

    answer: all of that holds. other: a part it states is another name or date than the
    record's, or the page says the thing is not so. open: the record does not have a part the
    question states or asks for."""
    if record.get("stance") == "denies":
        return {"verdict": "other", "why": "the page says it is not so"}
    mine = {r: list(record[r] or []) for r in ROLES if r in record}
    stated = {r: question[r] for r in ROLES if question.get(r)}
    if either_order and "who" in mine and "with" in mine:
        # two who did it together: either may be named first
        crossed = sum(agrees(stated[r], mine[o]) for r, o in (("who", "with"), ("with", "who")) if r in stated)
        straight = sum(agrees(stated[r], mine[r]) for r in ("who", "with") if r in stated)
        if crossed > straight:
            mine["who"], mine["with"] = mine["with"], mine["who"]
    lacking = None
    for r, said in stated.items():
        if not mine.get(r):
            lacking = lacking or r
        elif not agrees(said, mine[r]):
            return {"verdict": "other", "why": f"{r}: the page has {mine[r][0]}, not {said}"}
    if lacking:
        return {"verdict": "open", "why": f"the record has no {lacking}"}
    asked = question.get("asks")
    if not mine.get(asked):
        return {"verdict": "open", "why": f"the record has no {asked}"}
    return {"verdict": "answer", "answer": mine[asked][0], "why": ""}


def judged(kind: str, got: dict, gold: list) -> str:
    """right, wrong or held back. A true question or its paraphrase answered with one of the
    spans written down for the part it asks for is right. Any answer to one of the others is
    wrong. No answer is held back."""
    if got["verdict"] != "answer":
        return "held back"
    return "right" if kind in ("true", "paraphrase") and got["answer"].lower() in {g.lower() for g in gold} else "wrong"


# ------------------------------------------------------------------------------------ the events
def events(path: str | None = None) -> list:
    with open(path or os.path.join(HERE, "roles_events.json"), encoding="utf-8") as fh:
        return json.load(fh)["events"]


def _paragraph(data: dict, source: str) -> dict:
    title, _, i = source.rpartition("#")
    for a in data["data"]:
        if a["title"] == title:
            return a["paragraphs"][int(i)]
    raise KeyError(source)


def paragraph_of(data: dict, source: str) -> str:
    return _paragraph(data, source)["context"]


def asked_of(e: dict) -> list:
    return [r for r in ROLES if r in e["ask"]]


def _spans(e: dict, r: str) -> list:
    return list(e.get(r) or [])


def pointed_right(e: dict, got: dict) -> dict:
    """For each part asked for: did it point at one of the spans written down for it, or say
    none where the page does not say? Where two did the thing together, either may be "who",
    and "with" is then the other."""
    said = {r: got[r]["said"] for r in asked_of(e)}
    exact = lambda s, spans: s is not None and s.lower() in {x.lower() for x in spans}        # noqa: E731
    ok = {r: (said[r] is None if not _spans(e, r) else exact(said[r], _spans(e, r))) for r in said}
    if e.get("either_order") and "who" in said and "with" in said:
        a, b = _spans(e, "who"), _spans(e, "with")
        ok["who"] = exact(said["who"], a + b)
        ok["with"] = exact(said["with"], a + b) and exact(said["who"], a) != exact(said["with"], a)
    return ok


def first_offered(e: dict, paragraph: str) -> dict:
    """What taking the first span offered every time would get right: no model. The first name
    is taken for "who" and so is not offered for "with"; it never says none."""
    out, who = {}, None
    for r in asked_of(e):
        opts = options(paragraph, e["sentence"], r, e["source"])
        if r == "who":
            who = opts[0] if opts else None
        if r == "with" and who:
            opts = [o for o in opts if not same_name(o, who)]
        out[r] = bool(opts) and opts[0].lower() in {x.lower() for x in _spans(e, r)}
    return out


def check(data: dict, evs: list) -> list:
    """Is the record written by hand sound, as far as a program can see? Each span written down
    is one of the options word for word, the marked words are in the paragraph, and a question
    said to be people's own is theirs. Problems, as text."""
    wrong, ids = [], set()
    for e in evs:
        if e["id"] in ids:
            wrong.append(f"{e['id']}: twice")
        ids.add(e["id"])
        para = _paragraph(data, e["source"])
        cut = sentences(para["context"])
        if not 0 <= e["sentence"] < len(cut):
            wrong.append(f"{e['id']}: no sentence {e['sentence']}")
            continue
        try:
            mark_in(para["context"], e["sentence"], e.get("mark"))
        except ValueError as err:
            wrong.append(f"{e['id']}: {err}")
        if e.get("mark") and e["mark"] not in cut[e["sentence"]]:
            wrong.append(f"{e['id']}: the marked words are not in sentence {e['sentence']}")
        if e["stance"] not in STANCES:
            wrong.append(f"{e['id']}: stance {e['stance']!r}")
        for r in asked_of(e):
            opts = {o.lower() for o in options(para["context"], e["sentence"], r, e["source"])}
            for span in _spans(e, r):
                if span.lower() not in opts:
                    wrong.append(f"{e['id']}: {r} = {span!r} is not among {sorted(opts)}")
        for r in ROLES:
            if r not in e["ask"] and e.get(r):
                wrong.append(f"{e['id']}: {r} is written down and never asked for")
        theirs = {qa["question"].strip(): qa for qa in para["qas"]}
        for q in e.get("questions", []):
            if q["kind"] not in KINDS:
                wrong.append(f"{e['id']}: kind {q['kind']!r}")
            for r in ROLES:
                if q.get(r) and r not in e["ask"]:
                    wrong.append(f"{e['id']}: a question states {r}, which this record does not have: {q['q']}")
            if q["kind"] in ("true", "paraphrase"):
                if q.get("asks") not in asked_of(e) or not _spans(e, q["asks"]):
                    wrong.append(f"{e['id']}: a true question asks for a part the page does not have: {q['q']}")
                if not q.get("golds"):
                    wrong.append(f"{e['id']}: a true question without its answer: {q['q']}")
            if q["by"] == "people":
                qa = theirs.get(q["q"].strip())
                if qa is None:
                    wrong.append(f"{e['id']}: not a question people wrote on this paragraph: {q['q']}")
                elif q["kind"] in ("true", "paraphrase") and qa.get("is_impossible"):
                    wrong.append(f"{e['id']}: people marked this one as not answerable: {q['q']}")
                elif q["kind"] not in ("true", "paraphrase") and not qa.get("is_impossible"):
                    wrong.append(f"{e['id']}: people marked this one as answerable: {q['q']}")
            elif q["by"] != "hand":
                wrong.append(f"{e['id']}: by {q['by']!r}")
    return wrong


def by_hand(e: dict) -> dict:
    return {r: _spans(e, r) for r in asked_of(e)} | {"stance": e["stance"]}


def _record(e: dict, pointed: dict) -> dict:
    return {r: ([pointed[r]["said"]] if pointed[r]["said"] else []) for r in asked_of(e)} | {
        "stance": pointed["stance"]["said"]}


# ------------------------------------------------------------------------------------ the run
def run_shard(belief, data: dict, tare: dict | None = None, point_tare: dict | None = None, part: int = 0,
              of: int = 1, evs: list | None = None, log=print, records_only: bool = False) -> dict:
    """`records_only`: the events are pointed out and nothing else is asked of the model. The
    questions are kept with their parts as marked by hand, for the join (ROLES-2: another reader
    makes the record; the answering is another run's)."""
    from wake import Present
    from wake.pointer import Pointer
    from wake.world import Passage
    from .docs import right

    evs = events() if evs is None else evs
    mind = None if records_only else Pointer(belief, None, Present(), point={"tare": point_tare, "read": "written"},
                                             tare=tare)
    rows, t0 = [], time.time()
    for n, e in enumerate(evs):
        if n % of != part:
            continue
        found = _paragraph(data, e["source"])
        para, theirs = found["context"], {qa["question"].strip(): qa for qa in found["qas"]}
        sentence = sentences(para)[e["sentence"]]
        generic = {r: GENERIC[r] for r in asked_of(e)}
        row = {"id": e["id"], "source": e["source"], "sentence": sentence, "mark": e.get("mark") or sentence,
               "asked_for": asked_of(e), "by_hand": by_hand(e), "either_order": bool(e.get("either_order")),
               "the_first_offered_is_right": first_offered(e, para),
               # asked in the event's own words, and asked the same way of every event
               "pointed": {
                   "asked_of_it": record_of(belief, e["source"], para, e["sentence"], e["ask"], e.get("mark"),
                                            e["ask"].get("stance")),
                   "asked_the_same_of_all": record_of(belief, e["source"], para, e["sentence"], generic,
                                                      e.get("mark"))},
               "questions": []}
        for arm in row["pointed"]:
            row["pointed"][arm]["right"] = pointed_right(e, row["pointed"][arm])
        for q in e.get("questions", []):
            qa = theirs.get(q["q"].strip()) if q["by"] == "people" else None
            named = {"the_paragraph": named_in(q["q"], para), "the_sentence": named_in(q["q"], sentence)}
            if records_only:
                row["questions"].append({**q, "id": qa["id"] if qa else None, "every_name_and_number_in": named})
                continue
            # the mind as it is: the marked sentence read by itself
            read, was, at = mind._written(q["q"], Passage(e["source"], e["source"], sentence))
            can = belief.yes(Wake._under(f"[{e['source']}] {para}", f"Question: {q['q']}\n{CAN}"))
            placed = at["at"] is not None
            with_can = chance(real({"sure": was["sure"], "can": can, "says": was["says"],
                                    "claim_says": was["claim_says"]}, tare)) if placed else 0.0
            row["questions"].append({
                **q, "id": qa["id"] if qa else None, "every_name_and_number_in": named,
                "pointed": parts_of(belief, q["q"]),
                "verifier": {"said": read.text, "claim": was.get("claim") or "", "chance": at["chance"],
                             "chance_with_the_paragraphs_can": with_can,
                             "right": bool(q.get("golds")) and right(read.text, q["golds"])}})
        rows.append(row)
        got = row["pointed"]["asked_of_it"]
        log(f"[{time.time() - t0:5.0f}s] {e['id']:24s} " + " ".join(
            f"{r}={'ok' if got['right'][r] else 'NO'}({got[r]['said']})" for r in asked_of(e))
            + f" stance={got['stance']['said']}")
    return {"rows": rows, "cost": belief.cost(), "seconds": round(time.time() - t0, 1)}


# ------------------------------------------------------------------------------------ counting
def _above(right: list, wrong: list) -> float | None:
    """The chance that one taken from `right` is above one taken from `wrong` (a tie counts half)."""
    if not right or not wrong:
        return None
    return round(sum((a > b) + 0.5 * (a == b) for a in right for b in wrong) / (len(right) * len(wrong)), 3)


def _count(marks: list) -> dict:
    return {"n": len(marks), "right": marks.count("right"), "wrong": marks.count("wrong"),
            "held_back": marks.count("held back")}


def _in(spans: list, sentence: str) -> bool:
    return any(s.lower() in sentence.lower() for s in spans)


def _verifier(kind: str, q: dict, key: str, line: float, also=None) -> str:
    if q["verifier"][key] < line or (also is not None and also["verdict"] != "answer"):
        return "held back"
    return "right" if kind in ("true", "paraphrase") and q["verifier"]["right"] else "wrong"


def tally(rows: list, line: float = LINE, verifier: dict | None = None) -> dict:
    """`verifier`: {(event, question): what the verifier said of it} from another run's rows, for
    questions this run did not put to a verifier of its own (another reader made the record)."""
    out = {"events": len(rows), "line": line, "pointing": {}, "the_questions": {}}
    for row in rows:
        for q in row["questions"]:
            if "verifier" not in q and verifier and (row["id"], q["q"]) in verifier:
                q["verifier"] = verifier[(row["id"], q["q"])]
    answered = all("verifier" in q for row in rows for q in row["questions"])
    parsed = all("pointed" in q for row in rows for q in row["questions"])
    for arm in ("asked_of_it", "asked_the_same_of_all"):
        parts = {}
        for r in ROLES:
            got = [(row["pointed"][arm][r], row["pointed"][arm]["right"][r], row["by_hand"][r], row)
                   for row in rows if r in row["asked_for"]]
            there = [g for g in got if g[2]]
            away = [g for g in there if not _in(g[2], g[3]["mark"])]
            parts[r] = {
                "asked_for": len(got),
                "a_number_it_was_offered": sum((g[0]["mass"] or 0) >= 0.5 for g in got if g[0]["asked"]),
                "right": sum(g[1] for g in got),
                "the_page_has_it": len(there), "right_of_those": sum(g[1] for g in there),
                "said_none_of_those": sum(g[0]["said"] is None for g in there),
                # named only in another sentence than the marked words ("he", "it", "the service")
                "named_elsewhere": len(away), "right_of_those_named_elsewhere": sum(g[1] for g in away),
                "the_page_does_not_say": len(got) - len(there),
                "said_so": sum(g[1] for g in got if not g[2]),
                # what taking the first one offered every time would have got right, with no model
                "the_first_offered_is_right": sum(g[3]["the_first_offered_is_right"][r] for g in got),
                "times_asked": sum(g[0]["calls"] for g in got)}
        parts["every_part"] = {k: sum(parts[r][k] for r in ROLES) for k in
                               ("asked_for", "a_number_it_was_offered", "right", "the_page_has_it", "right_of_those",
                                "said_none_of_those", "named_elsewhere", "right_of_those_named_elsewhere",
                                "the_page_does_not_say", "said_so", "the_first_offered_is_right", "times_asked")}
        # does it know when it has pointed wrong? how sure it was where it was right, above where it was wrong
        sure = [(row["pointed"][arm][r]["p"], row["pointed"][arm]["right"][r]) for row in rows
                for r in row["asked_for"] if row["pointed"][arm][r]["asked"]]
        parts["surer_where_right"] = _above([p for p, ok in sure if ok], [p for p, ok in sure if not ok])
        st = [(row["pointed"][arm]["stance"]["said"], row["by_hand"]["stance"]) for row in rows]
        parts["whole_records_right"] = [sum(all(row["pointed"][arm]["right"].values()) and said == gold
                                            for row, (said, gold) in zip(rows, st)), len(rows)]
        parts["stance"] = {s: {"right": sum(1 for said, gold in st if gold == s and said == s),
                               "of": sum(1 for _, gold in st if gold == s)} for s in STANCES}
        parts["stance"]["a_number_it_was_offered"] = sum(
            row["pointed"][arm]["stance"]["mass"] >= 0.5 for row in rows)
        out["pointing"][arm] = parts

    def mine(row, arm):                     # the record as pointed, in the join's own form
        got = row["pointed"][arm]
        return {r: ([got[r]["said"]] if got[r]["said"] else []) for r in row["asked_for"]} | {
            "stance": got["stance"]["said"]}

    def theirs(row, q):                     # the question's own parts as pointed, for the parts this record has
        return {"asks": q["pointed"]["asks"]} | {
            r: q["pointed"][r]["said"] for r in row["asked_for"] if r in q["pointed"] and q["pointed"][r]["said"]}

    ways = {"by_hand": lambda row, q: join(row["by_hand"], q, row["either_order"]),
            "as_pointed": lambda row, q: join(mine(row, "asked_of_it"), q, row["either_order"]),
            "as_pointed_asked_the_same_of_all": lambda row, q: join(mine(row, "asked_the_same_of_all"), q,
                                                                    row["either_order"])}
    if parsed:
        ways["as_pointed_on_both_sides"] = lambda row, q: join(mine(row, "asked_of_it"), theirs(row, q),
                                                               row["either_order"])
    each = [(row, q) for row in rows for q in row["questions"]]
    gold = lambda row, q: row["by_hand"].get(q.get("asks")) or []                              # noqa: E731
    arms = {way: (lambda row, q, fn=fn: judged(q["kind"], fn(row, q), gold(row, q))) for way, fn in ways.items()}
    if answered:
        arms["the_verifier"] = lambda row, q: _verifier(q["kind"], q, "chance", line)
        arms["the_verifier_with_the_paragraphs_can"] = lambda row, q: _verifier(
            q["kind"], q, "chance_with_the_paragraphs_can", line)
        arms["both"] = lambda row, q: _verifier(q["kind"], q, "chance", line, ways["as_pointed"](row, q))
        arms["both_asked_the_same_of_all"] = lambda row, q: _verifier(
            q["kind"], q, "chance", line, ways["as_pointed_asked_the_same_of_all"](row, q))
        arms["both_by_hand"] = lambda row, q: _verifier(q["kind"], q, "chance", line, ways["by_hand"](row, q))
    for name, fn in arms.items():
        t = {kind: _count([fn(row, q) for row, q in each if q["kind"] == kind]) for kind in KINDS}
        for by in ("people", "hand"):
            t[f"swap_by_{by}"] = _count([fn(row, q) for row, q in each if q["kind"] == "swap" and q["by"] == by])
        t["in_all"] = {"right": t["true"]["right"] + t["paraphrase"]["right"],
                       "of": t["true"]["n"] + t["paraphrase"]["n"],
                       "wrong": sum(t[k]["wrong"] for k in KINDS), "asked": sum(t[k]["n"] for k in KINDS)}
        out["the_questions"][name] = t
    # the question SECOND-1 vouched for at 0.94, at the sentence it read then
    out["the_st1_question"] = {name: fn(row, q) for row, q in each if q["q"] == ST1 for name, fn in arms.items()}
    # where a wrong answer or a lost right one came from: the pointing or the joining
    lost = {"lost_by_the_join_itself": 0, "lost_by_the_pointing": 0, "let_through_by_the_join_itself": 0,
            "let_through_by_the_pointing": 0}
    for row, q in each:
        hand, pointed = arms["by_hand"](row, q), arms["as_pointed"](row, q)
        if q["kind"] in ("true", "paraphrase"):
            lost["lost_by_the_join_itself"] += hand != "right"
            lost["lost_by_the_pointing"] += hand == "right" and pointed != "right"
        else:
            lost["let_through_by_the_join_itself"] += hand == "wrong"
            lost["let_through_by_the_pointing"] += hand != "wrong" and pointed == "wrong"
    out["where_it_went_wrong"] = lost
    swaps = [(row, q) for row, q in each if q["kind"] == "swap"]
    out["how_hard_the_swaps_are"] = {
        "swaps": len(swaps),
        "every_name_and_number_in_the_paragraph": sum(q["every_name_and_number_in"]["the_paragraph"] for _, q in swaps),
        "every_name_and_number_in_the_sentence": sum(q["every_name_and_number_in"]["the_sentence"] for _, q in swaps)}
    if not parsed:
        return out
    # the question's own parts as the model pointed them out, against the parts marked by hand
    own = [(row, q, r) for row, q in each for r in row["asked_for"]]
    out["the_questions_own_parts"] = {
        "what_it_asks_for": {"right": sum(q["pointed"]["asks"] == (q.get("asks") if q.get("asks") in ROLES else None)
                                          for _, q in each), "of": len(each)},
        "what_it_states": {
            "of": sum(1 for _, q, r in own if r != q.get("asks")),
            "right": sum(1 for _, q, r in own if r != q.get("asks") and (
                agrees(q["pointed"].get(r, {}).get("said"), [q[r]]) if q.get(r)
                else not q["pointed"].get(r, {}).get("said")))}}
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="gates.roles", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--model", required=True)
    r.add_argument("--data", required=True)
    r.add_argument("--part", type=int, default=0)
    r.add_argument("--of", type=int, default=1)
    r.add_argument("--units", default="gates/units.json")
    r.add_argument("--unit", default="qwen-1.5b")
    r.add_argument("--tares", default="gates/point_tares.json")
    r.add_argument("--tag", default="qwen-1.5b.words+point")
    r.add_argument("--records-only", action="store_true",
                   help="point out the events and ask nothing else: no unit is needed, so any reader will do")
    r.add_argument("--out", required=True)
    c = sub.add_parser("check", help="is the record written by hand sound? No model")
    c.add_argument("--data", required=True)
    t = sub.add_parser("tally")
    t.add_argument("--shards", required=True)
    t.add_argument("--verifier", help="rows of another run, whose verifier answered the same questions")
    t.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    if args.cmd in ("run", "check"):
        with open(args.data, "rb") as fh:
            data = json.loads(fh.read())
        wrong = check(data, events())
        for w in wrong:
            print(w)
        if args.cmd == "check" or wrong:
            return 1 if wrong else 0
        from wake.belief import LlamaBelief
        tare = point_tare = None
        if not args.records_only:
            with open(args.units, encoding="utf-8") as fh:
                tare = json.load(fh)[args.unit]["tare"]
            with open(args.tares, encoding="utf-8") as fh:
                point_tare = json.load(fh)[args.tag]["tare"]
        res = run_shard(LlamaBelief(args.model), data, tare, point_tare, args.part, args.of,
                        log=lambda s: print(s, flush=True), records_only=args.records_only)
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(res, fh, ensure_ascii=False)
        return 0

    shards = [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(os.path.join(args.shards, "roles_*.json")))]
    rows = [row for s in shards for row in s["rows"]]
    theirs, records_only = None, any("verifier" not in q for row in rows for q in row["questions"])
    if args.verifier and records_only:
        with open(args.verifier, encoding="utf-8") as fh:
            theirs = {(row["id"], q["q"]): q["verifier"] for row in map(json.loads, fh) for q in row["questions"]}
    result = {"study": "pointing at the parts of an event before any claim is shown (a pilot)", "practice": True,
              "forecast": "PREREG/ROLES-2.md" if records_only else "PREREG/ROLES-1.md",
              "commit": os.environ.get("GITHUB_SHA", ""),
              "when_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "the_verifier_is_from": args.verifier if theirs else None, "tally": tally(rows, verifier=theirs),
              "seconds": round(sum(s["seconds"] for s in shards), 1)}
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1, ensure_ascii=False)
    with open(args.out.replace(".json", "_rows.jsonl"), "w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(json.dumps(result["tally"], indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
