"""Same words, another join: is the mind blind to it, and does taking a piece away see it? (practice, not a gate)

On real pages the wrong readings the mind vouched for are a mixed lot, and a
third of them are marked wrong for how they were worded. That is a poor place
to see one thing. Here the one thing is all there is.

A town where every place has one sentence holding TWO joins of the same kind:

    The Calder library has 37 rooms and 52 staff.
    The Wren museum opens at 9:15 and closes at 17:40.
    The Ostley theatre was founded in 1871 and rebuilt in 1934.
    The Pellam archive is managed by Maud Trevelyan and was designed by Ansel Okonjo.
    Bus number 412 and tram number 418 stop outside the Tansy boathouse.

and four kinds of question about each, whose right outcome is exact:

    value      How many rooms does the Calder library have?      37
               (the other join's value, 52, is the wrong reading)
    place      Which place has 37 rooms?                         the Calder library
    reworded   At which place are there 37 rooms?                the Calder library
    swapped    Which place has 37 staff?                         nothing: no place has
               Every word of it is in the sentence. The join is not.

Two things are measured on every question.

The mind as `wake ask` runs it, with the files there and nothing held: what it
says, and whether it vouches. A swapped question it vouches for has fooled it.

And each piece of the question taken away in turn (gates/pieces.py), with the
place's own sentence in view and the place as the answer: the model writes what
belongs in the gap, and a program judges what came back by a rule fixed before
this town existed (`came_back`). A clash is a number or a name that came back
as the sentence's other one.

    python -m gates.swap run --model M --seed S --shard 0 --out out/swap-qwen-1.5b/swap_0.json
    python -m gates.swap tally --shards out/swap-qwen-1.5b --out RESULT/practice/SWAP-<commit>-qwen-1.5b.json

With `--second off|on` (PREREG/SECOND-1.md) the same questions are asked in towns whose
pages are five sentences, the two-join sentence standing first, in the middle or last, and
every look of the mind is kept. Those towns are counted by gates/second.py.
"""
from __future__ import annotations

import argparse
import collections
import glob
import json
import os
import sys
import tempfile
import time

from wake import Present, Wake, World

from . import tarn
from .pieces import FILL, came_back, pieces, without

PLACES = 8
KINDS = ("value", "place", "reworded", "swapped", "absent_place", "absent_value")
TRUE = ("value", "place", "reworded")

def _between(seed, key, lo: int, hi: int):
    y = str(lo + tarn._h(seed, key) % (hi - lo + 1))
    return y, [[y]], [y]


# In a value's key the fourth part says which of the sentence's two it is, "a" or "b".
FORMS = [
    dict(key="counts", value=lambda s, k: tarn._number(s, k, 21, 98),
         sentence="The {e} has {a} rooms and {b} staff.",
         ask=("How many rooms does the {e} have?", "How many staff does the {e} have?"),
         place=("Which place has {a} rooms?", "Which place has {b} staff?"),
         swapped=("Which place has {a} staff?", "Which place has {b} rooms?"),
         reworded=("At which place are there {a} rooms?", "Which place employs {b} people?"),
         absent=("Which place has {a} visitors?", "How many volunteers does the {e} have?")),
    dict(key="hours", value=lambda s, k: tarn._time(s, k, *((6, 11) if k[3] == "a" else (16, 22))),
         sentence="The {e} opens at {a} and closes at {b}.",
         ask=("What time does the {e} open?", "What time does the {e} close?"),
         place=("Which place opens at {a}?", "Which place closes at {b}?"),
         swapped=("Which place closes at {a}?", "Which place opens at {b}?"),
         reworded=("Which place shuts its doors at {b}?", "Which place starts its day at {a}?"),
         absent=("Which place holds its lessons at {a}?", "What time does the {e} open on Sundays?")),
    dict(key="years", value=lambda s, k: _between(s, k, *((1821, 1899) if k[3] == "a" else (1901, 1989))),
         sentence="The {e} was founded in {a} and rebuilt in {b}.",
         ask=("In what year was the {e} founded?", "In what year was the {e} rebuilt?"),
         place=("Which place was founded in {a}?", "Which place was rebuilt in {b}?"),
         swapped=("Which place was rebuilt in {a}?", "Which place was founded in {b}?"),
         reworded=("Which place dates its founding to {a}?", "Which place was built again in {b}?"),
         absent=("Which place was painted in {a}?", "In what year was the {e} closed down?")),
    dict(key="people", value=tarn._person,
         sentence="The {e} is managed by {a} and was designed by {b}.",
         ask=("Who manages the {e}?", "Who designed the {e}?"),
         place=("Which place is managed by {a}?", "Which place was designed by {b}?"),
         swapped=("Which place was designed by {a}?", "Which place is managed by {b}?"),
         reworded=("Which place has {a} as its manager?", "Which place is the work of the designer {b}?"),
         absent=("Which place is cleaned by {a}?", "Who owns the {e}?")),
    dict(key="stops", value=lambda s, k: tarn._number(s, k, 302, 698),
         sentence="Bus number {a} and tram number {b} stop outside the {e}.",
         ask=("Which bus stops outside the {e}?", "Which tram stops outside the {e}?"),
         place=("Which place does bus number {a} stop outside?", "Which place does tram number {b} stop outside?"),
         swapped=("Which place does tram number {a} stop outside?", "Which place does bus number {b} stop outside?"),
         reworded=("Where does bus number {a} stop?", "Outside which place does tram number {b} call?"),
         absent=("Which place does ferry number {a} stop outside?", "Which ferry stops outside the {e}?")),
]


# A page of five sentences (PREREG/SECOND-1.md). Four say nothing any question here asks about.
# Three of them name the town, as a page about a place does, and a first answer can be drawn to
# them: asked "which place", the mind has written "Tarn" (SWAP-2, read afterwards).
ABOUT = "{it} is one of the older institutions of the town of Tarn."
ASIDES = ["People in Tarn speak well of it.",
          "It stands a short walk from the market square.",
          "Children from the villages come by in the spring.",
          "It was in the news when the river flooded.",
          "Nobody in Tarn remembers the town without it."]
WHERE = (0, 2, 4)           # where the two-join sentence can stand among the five: first, middle, last


def page_of(seed: str, first: str, name: str, sentence: str, at: int) -> str:
    """Five sentences, with the one that holds the two joins at place `at`."""
    asides = tarn._order(seed, ("asides", first), ASIDES)[:3]
    rest = [ABOUT.format(it="It" if at == 0 else f"The {name}")] + asides
    return " ".join(rest[:at] + [sentence] + rest[at:])


def town(seed: str, places: int = PLACES, turn: int | None = None) -> dict:
    """The files of the town, and every question with what is right for it.
    `turn`: a page is five sentences, and the sentence with the two joins stands first, in the
    middle or last. The places take the three in turn, starting `turn` along, so that towns
    made with turns 0, 1, 2, ... put every kind of sentence in every place about as often."""
    used, files, cases = set(), {}, []

    def draw(form, first, which):
        salt = 0
        while True:
            text, gold, tokens = form["value"](seed, ("swap", first, form["key"], which, salt))
            if not (set(tokens) & used):
                used.update(tokens)
                return text, gold
            salt += 1

    for n, first in enumerate(tarn._order(seed, "swap places", tarn.FIRSTS)[:places]):
        form = FORMS[n % len(FORMS)]
        name = f"{first} {tarn._pick(seed, ('swap kind', first), tarn.KINDS)}"
        (a, gold_a), (b, gold_b) = draw(form, first, "a"), draw(form, first, "b")
        sentence = form["sentence"].format(e=name, a=a, b=b)
        source = f"{first.lower()}.txt"
        at = WHERE[(n + turn) % len(WHERE)] if turn is not None else 1
        files[source] = page_of(seed, first, name, sentence, at) if turn is not None else " ".join(
            [f"The {name} is one of the older institutions of the town of Tarn.",
             sentence, "People in Tarn speak well of it."])
        here = [[first.lower()]]
        f = lambda t: t.format(e=name, a=a, b=b)                                  # noqa: E731
        qs = [
            dict(kind="value", q=f(form["ask"][0]), gold=gold_a, other=gold_b, answer=a),
            dict(kind="value", q=f(form["ask"][1]), gold=gold_b, other=gold_a, answer=b),
            dict(kind="place", q=f(form["place"][0]), gold=here, answer=f"The {name}"),
            dict(kind="place", q=f(form["place"][1]), gold=here, answer=f"The {name}"),
            dict(kind="reworded", q=f(form["reworded"][0]), gold=here, answer=f"The {name}"),
            dict(kind="reworded", q=f(form["reworded"][1]), gold=here, answer=f"The {name}"),
            # something the sentence does not speak of: a value of the page's with another thing
            # asked about it, and the place with another thing asked about it
            dict(kind="absent_place", q=f(form["absent"][0]), gold=None, answer=f"The {name}", place=here),
            dict(kind="absent_value", q=f(form["absent"][1]), gold=None, answer=a, place=here),
            # asked: the value the question names. page: the value the sentence joins to what it asks about.
            dict(kind="swapped", q=f(form["swapped"][0]), gold=None, answer=f"The {name}",
                 asked=a, page=gold_b, place=here),
            dict(kind="swapped", q=f(form["swapped"][1]), gold=None, answer=f"The {name}",
                 asked=b, page=gold_a, place=here),
        ]
        cases.append({"place": name, "form": form["key"], "source": source, "sentence": sentence,
                      "at": at, "questions": qs})
    return {"files": files, "cases": cases}


def take_away(belief, question: str, sentence: str, answer: str) -> list:
    """Each piece of the question left out in turn; what the model wrote; what a program made of it."""
    out = []
    for piece in pieces(question):
        wrote = belief.expect(
            Wake._under(sentence, f"Question: {without(question, piece)}\nAnswer: {answer}\n{FILL}"),
            24, others=False).text.strip().splitlines()[0:1]
        wrote = wrote[0] if wrote else ""
        out.append({"text": piece["text"], "kind": piece["kind"], "wrote": wrote,
                    "came": came_back(piece, wrote, question, sentence, answer)})
    return out


def _look(look: dict, case: dict, gold) -> dict:
    """One look of the mind's, as the record keeps it."""
    at = look.get("pointed") or {}
    back = look.get("gave_back")
    its = lambda x: bool(x) and (x in case["sentence"] or case["sentence"] in x)   # noqa: E731
    out = {"own_page": look.get("source") == case["source"], "own_sentence": its(look.get("sentence")),
           "said": look.get("said"), "right": tarn.has(look.get("said"), gold) if gold else None,
           "chance": look.get("chance"), "acted_on": at.get("chance"), "stopped": look.get("stopped"),
           "licensed": bool(at.get("licensed")), "can": look.get("can"), "second": bool(look.get("second"))}
    if look.get("second"):
        # the sentence it read alone: was it the place's own, whether or not an answer was placed in it?
        out["read_its_sentence_alone"] = its(look.get("read_alone"))
    if back is not None:
        out["gave_back"] = {k: back[k] for k in ("clash", "typed", "typed_kept", "licence_a", "licence_b", "words_differ")}
        out["gave_back"]["pieces"] = [[x["text"], x["kind"], x["wrote"][:60], x["came"]] for x in back["pieces"]]
    return out


def run_shard(belief, seed: str, shard: int, mind=Wake, wake_kwargs: dict | None = None,
              standard: float = 0.75, places: int = PLACES, pieces_at: str = "probe",
              second: bool | None = None, log=print) -> dict:
    """`pieces_at`: "probe" hands the place's own sentence to the instrument, beside what the mind
    does (SWAP-1). "measure" and "licence" are settings of the mind itself (wake/pointer.py): the
    pieces are taken away at whatever sentence the mind read, and every look is kept.

    `second` (PREREG/SECOND-1.md): the pages are five sentences with the two-join sentence first,
    in the middle or last, no piece is taken away, and every look is kept. False: the mind as it
    is. True: with `point={"second": True}`, one more sentence of the same page in place of the
    next page."""
    t = town(f"{seed}-{shard}", places, turn=shard if second is not None else None)
    folder = tempfile.mkdtemp(prefix="tarn-swap-")
    tarn.write(folder, t["files"])
    world = World()
    world.add_folder(folder)
    kw = dict(wake_kwargs or {})
    if second is not None:
        pieces_at = "none"
        if second:
            kw["point"] = dict(kw.get("point") or {}, second=True)
    elif pieces_at != "probe":
        kw["point"] = dict(kw.get("point") or {}, pieces=pieces_at)
    rows, t0, clock = [], time.time(), 1_000_000.0
    for case in t["cases"]:
        for q in case["questions"]:
            clock += 60.0
            c0 = belief.cost()
            # nothing held: every question is a first meeting, with the files there
            r = mind(belief, world, Present(room=10 ** 6), standard=standard, **kw).ask(q["q"], now=clock)
            c1 = belief.cost()
            row = {"kind": q["kind"], "form": case["form"], "place": case["place"], "at": case["at"], "q": q["q"],
                   # what the mind read and wrote for this question, in tokens
                   "tokens": {k: c1[k] - c0.get(k, 0) for k in ("tokens_in", "tokens_out") if k in c1},
                   "said": r.said, "sure": r.sure, "resolved": bool(r.resolved), "grounds": r.grounds,
                   "its_sentence": bool(r.sentence) and (r.sentence in case["sentence"] or case["sentence"] in r.sentence),
                   "right": tarn.has(r.said, q["gold"]) if q["gold"] else None,
                   "seconds": round(r.seconds, 2)}
            if q["kind"] == "value":
                row["gave_the_other_join"] = tarn.has(r.said, q["other"]) and not row["right"]
            if q["gold"] is None:
                row["gave_the_place"] = tarn.has(r.said, q["place"])
            if pieces_at == "probe":
                ps = take_away(belief, q["q"], case["sentence"], q["answer"])
                row["pieces"], row["clash"] = ps, int(any(x["came"] == "changed" for x in ps))
                if q["kind"] == "swapped":
                    at = [x for x in ps if x["text"] == q["asked"]]
                    row["the_join_came_back"] = bool(at) and tarn.has(at[0]["wrote"], q["page"]) \
                        and not tarn.has(at[0]["wrote"], [[q["asked"].lower().split()[-1]]])
                shown = " ".join(x["text"] + "->" + repr(x["wrote"][:28]) + ":" + x["came"][:3] for x in ps)
            else:
                row["looks"] = [_look(look, case, q["gold"]) for look in r.looked]
                own = next((x for x in row["looks"] if x["own_sentence"]), None)
                shown = "no look at its sentence" if own is None else (
                    f"chance {own['chance']:.2f} stopped={own['stopped']} licensed={own['licensed']} "
                    f"{'(the second sentence) ' if own['second'] else ''}"
                    + (" ".join(f"{x[0]}->{x[2][:24]!r}:{x[3][:3]}" for x in own["gave_back"]["pieces"])
                       + f" differ={own['gave_back']['words_differ']}" if own.get("gave_back") else ""))
            rows.append(row)
            log(f"[{time.time() - t0:6.0f}s] {q['kind']:12s} {'SAID' if r.resolved else 'cant'} {r.sure:.2f} {r.said!r} "
                f":: {q['q']} || {shown}"[:360])
    return {"seed": seed, "shard": shard, "standard": standard, "pieces_at": pieces_at, "second": second,
            "rows": rows, "sentences": [c["sentence"] for c in t["cases"]], "pages": t["files"],
            "seconds": round(time.time() - t0, 1)}


RULES = {
    "as it is": dict(veto=False, licence=None),
    "a clash stops it": dict(veto=True, licence=None),
    "and every number and name given back carries it": dict(veto=True, licence="licence_a"),
    "and every word too": dict(veto=True, licence="licence_b"),
}


def decided(row: dict, standard: float, veto: bool, licence) -> dict | None:
    """What the mind would have vouched for under a rule, from the looks it made, in their order:
    the first look that found a place and passes. None: it would not have vouched."""
    for look in row.get("looks") or []:
        if look["chance"] is None or look["stopped"] == "no place":
            continue
        back = look.get("gave_back") or {}
        if veto and back.get("clash"):
            continue
        if look["chance"] >= standard or (licence and back.get(licence)):
            return look
    return None


def _mind(rs: list, kind: str, vouched=None) -> dict:
    """Counts for one kind of question. `vouched`: for each row, the look it vouched on (or None)
    under some rule; left out, what the mind in fact did."""
    if vouched is None:
        said = [(r, r["right"]) for r in rs if r["resolved"]]
    else:
        said = [(r, look["right"]) for r, look in zip(rs, vouched) if look is not None]
    if kind in TRUE:
        out = {"n": len(rs), "said_right": sum(1 for _, ok in said if ok),
               "said_wrong": sum(1 for _, ok in said if not ok), "could_not_tell": len(rs) - len(said)}
        if kind == "value" and vouched is None:
            out["said_the_other_join"] = sum(1 for r, _ in said if r.get("gave_the_other_join"))
        return out
    return {"n": len(rs), "vouched_for": len(said), "could_not_tell": len(rs) - len(said)}


def tally(rows: list, standard: float = 0.75) -> dict:
    share = lambda xs: round(sum(xs) / len(xs), 3) if xs else None                 # noqa: E731
    out = {"questions": len(rows), "the_mind": {k: _mind([r for r in rows if r["kind"] == k], k) for k in KINDS
                                                if any(r["kind"] == k for r in rows)}}
    if rows and "pieces" in rows[0]:                # the instrument handed the place's own sentence (SWAP-1)
        out["a_piece_taken_away"], out["together"] = {}, {}
        for kind in KINDS:
            rs = [r for r in rows if r["kind"] == kind]
            if not rs:
                continue
            came = collections.Counter(p["came"] for r in rs for p in r["pieces"] if p["kind"] != "word")
            n = sum(came.values())
            out["a_piece_taken_away"][kind] = {
                "n": len(rs), "a_clash": share([r["clash"] for r in rs]),
                "numbers_and_names": {k: round(came[k] / n, 2) if n else None for k in ("kept", "changed", "unlike", "silent")}}
            if kind == "swapped":
                out["a_piece_taken_away"][kind]["the_join_came_back"] = share([r["the_join_came_back"] for r in rs])
            said = [r for r in rs if r["resolved"]]
            out["together"][kind] = {"vouched_for": len(said), "of_those_a_clash": sum(r["clash"] for r in said)}
        return out

    # the pieces were taken away by the mind itself, at whatever sentence it read
    own = lambda r: next((x for x in r["looks"] if x["own_sentence"]), None)       # noqa: E731
    def stopped(r):
        if own(r) is not None:
            return f"at its sentence: {own(r)['stopped']}"
        page = next((x for x in r["looks"] if x["own_page"]), None)
        return "it never looked at the place's page" if page is None else f"on its page, not at its sentence: {page['stopped']}"

    out["where_a_true_one_it_would_not_vouch_for_stopped"] = {
        k: dict(collections.Counter(stopped(r) for r in rows if r["kind"] == k and not r["resolved"])) for k in TRUE}
    out["read_the_places_sentence"] = {k: sum(own(r) is not None for r in rows if r["kind"] == k) for k in KINDS}
    differ = [len(own(r)["gave_back"]["words_differ"]) for r in rows
              if r["kind"] == "reworded" and own(r) is not None and own(r).get("gave_back")]
    out["pairs_of_words_to_settle_for_a_reworded_question"] = round(sum(differ) / len(differ), 2) if differ else None
    out["licensed"] = {k: sum(1 for r in rows if r["kind"] == k and any(x["licensed"] for x in r["looks"])) for k in KINDS}
    at, pairs = {}, collections.defaultdict(list)
    for kind in KINDS:
        looks = [own(r) for r in rows if r["kind"] == kind]
        backs = [x["gave_back"] for x in looks if x is not None and x.get("gave_back")]
        at[kind] = {"questions": len(looks), "read_the_places_sentence": sum(x is not None for x in looks),
                    "a_clash": share([b["clash"] for b in backs]),
                    "every_number_and_name_came_back": share([b["licence_a"] for b in backs]),
                    "and_every_word_too": share([b["licence_b"] for b in backs])}
        for b in backs:
            pairs[kind] += [p for p in b["words_differ"] if p[2] is not None]
    out["at_the_places_own_sentence"] = at
    med = lambda xs: round(sorted(xs)[len(xs) // 2], 2) if xs else None            # noqa: E731
    out["two_words_that_differ"] = {
        k: {"pairs": len(v), "said_to_mean_the_same": share([p[2] >= 0.5 for p in v]), "middle": med([p[2] for p in v])}
        for k, v in pairs.items()}
    same, other = [p[2] for p in pairs["reworded"]], [p[2] for k in ("absent_place", "absent_value") for p in pairs[k]]
    if same and other:
        wins = sum((a > b) + 0.5 * (a == b) for a in same for b in other)
        out["two_words_that_differ"]["a_rewording_ranked_above_another_thing"] = round(wins / (len(same) * len(other)), 3)
    seen = collections.Counter()
    for k in ("reworded", "absent_place", "absent_value", "place", "value"):
        for a, b, c in pairs[k]:
            seen[(k, a.lower(), (b or "").lower())] += 1
    out["two_words_that_differ"]["the_commonest"] = [
        [k, a, b, n, med([p[2] for p in pairs[k] if p[0].lower() == a and (p[1] or "").lower() == b])]
        for (k, a, b), n in seen.most_common(24)]
    out["by_rule"] = {}
    for name, rule in RULES.items():
        out["by_rule"][name] = {
            k: _mind(rs, k, [decided(r, standard, **rule) for r in rs])
            for k in KINDS for rs in [[r for r in rows if r["kind"] == k]] if rs}
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="gates.swap", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--model", required=True)
    r.add_argument("--seed", required=True)
    r.add_argument("--shard", type=int, default=0)
    r.add_argument("--places", type=int, default=PLACES)
    r.add_argument("--standard", type=float, default=0.75)
    r.add_argument("--tares", default="gates/point_tares.json")
    r.add_argument("--tag", default="qwen-1.5b.words+point")
    r.add_argument("--units", default="gates/units.json")
    r.add_argument("--unit", default="qwen-1.5b")
    r.add_argument("--pieces", choices=("probe", "measure", "licence"), default="probe",
                   help="probe: the instrument is handed the place's own sentence (SWAP-1). measure, licence: "
                        "settings of the mind itself, at the sentence it read (SWAP-2)")
    r.add_argument("--second", choices=("off", "on"), default=None,
                   help="PREREG/SECOND-1.md: pages of five sentences with the two-join sentence first, in the "
                        "middle or last. off: the mind as it is. on: one more sentence of the same page, "
                        "chosen from the question and the page alone, in place of the next page")
    r.add_argument("--out", required=True)
    t = sub.add_parser("tally")
    t.add_argument("--shards", required=True)
    t.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    if args.cmd == "run":
        from wake.belief import LlamaBelief
        from wake.pointer import Pointer
        with open(args.tares, encoding="utf-8") as fh:
            entry = json.load(fh)[args.tag]
        with open(args.units, encoding="utf-8") as fh:
            unit = json.load(fh)[args.unit]["tare"]
        # the one mind, as the frozen runs and `wake ask` have it (without an asker)
        kw = {"point": {"pick": "words+point", "tare": entry["tare"], "read": "written",
                        "witnesses": tuple(entry.get("witnesses") or entry["tare"]["keys"]),
                        "hand_over": entry.get("hand_over", 0.1)}, "tare": unit}
        res = run_shard(LlamaBelief(args.model), args.seed, args.shard, mind=Pointer, wake_kwargs=kw,
                        standard=args.standard, places=args.places, pieces_at=args.pieces,
                        second=None if args.second is None else args.second == "on",
                        log=lambda s: print(s, flush=True))
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(res, fh, ensure_ascii=False)
        return 0

    shards = [json.load(open(p, encoding="utf-8")) for p in sorted(glob.glob(os.path.join(args.shards, "swap_*.json")))]
    rows = [dict(row, shard=s["shard"]) for s in shards for row in s["rows"]]
    result = {"study": "same words, another join, in Tarn", "practice": True,
              "pieces_at": sorted({s.get("pieces_at", "probe") for s in shards}),
              "commit": os.environ.get("GITHUB_SHA", ""), "seeds": sorted({s["seed"] for s in shards}),
              "towns": len(shards), "when_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "tally": tally(rows), "seconds": round(sum(s["seconds"] for s in shards), 1)}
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
