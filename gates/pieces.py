"""Does the page give the question back, whichever piece is taken away? (practice, not a gate)

A fact joins things: this number goes with that thing, this name with that
deed. A question states all of the join but one piece and asks for the piece
that is missing. Reading supplies it. Until now the mind has checked what it
read by asking whether the question and the sentence FIT, and counted on
finished runs every such check reads one meter: how alike the two are. A
rewording changes the words and keeps what is joined to what. A trick keeps
the words and changes one join ("19 buses" asked of a page that says
"19 routes, 53 buses"). Likeness cannot tell those apart, from wherever it
looks (gates/witnesses.py, gates/sieve.py).

The mind already knows how to read a join: it takes one piece of the question
away, the answer, and lets the page give it back in writing. It has only ever
done that to one piece. Here it is done to the others, on looks whose truth is
on the record:

    pieces      The numbers, the names and the other content words of the
                question, found by code. Each in turn is left out, and with
                the sentence and the answer in view the model writes the words
                that belong there. What it writes is compared with what was
                asked BY CODE. No yes or no is asked of the model anywhere.

                kept      the page gave the piece back
                changed   a number came back as another number, or a name as
                          another name: a clash a program can call
                unlike    other words came back (a rewording, or a difference;
                          a program cannot say which)
                silent    nothing came back, or only the answer again

    copy        The whole question written again "so that it agrees with what
                you have just read, changing only the words that do not": the
                same thing in one writing instead of several.

Numbers and names are what a rewording leaves alone, so that is where a
program can say "different" without the model's opinion.

What is counted: how often each kind of piece comes back, for right readings
and for tricks; what a clash is worth in bits a look, added to the mind's four
numbers, with the weights fitted on one frozen run's looks and tried on the
other's; what a veto on a clash would have stopped among what the mind
vouched for; and, for the wrong readings that differ from the page at one
place, whether the page's own word for that place is what came back.
Forecast: PREREG/PIECES-1.md.

    python -m gates.pieces run --model M --rows RESULT/READS-1_rows.jsonl RESULT/READS-2_rows.jsonl \\
        --shard 0 --of 16 --out out/pieces-qwen-1.5b/pieces_0.json
    python -m gates.pieces tally --shards out/pieces-qwen-1.5b --out RESULT/practice/PIECES-<commit>-qwen-1.5b.json
"""
from __future__ import annotations

import argparse
import collections
import glob
import json
import os
import re
import sys
import time

from wake.mind import Wake
from wake.odds import bits

from .sieve import _halves, _varying, chosen, most_right
from .witnesses import STOP, alike, carried, mean, stem, to_know, weights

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
COPY = ("Write the question again so that it agrees with what you have just read. Keep every word "
        "that already agrees, and change only the words that do not. Give the question only.")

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


def verdict(piece: dict, wrote: str, said: str = "") -> str:
    """What came back when a piece was taken away, by code: kept, changed, unlike or silent."""
    wrote = (wrote or "").strip().strip("_ .\"'“”")
    mine, theirs = _stems(piece["text"]) - STOP, _stems(wrote) - STOP - PRONOUNS
    if piece["kind"] == "number":
        asked, back = _digits(piece["text"]), _digits(wrote)
        if back:
            return "kept" if asked & back else "changed"
        return "silent" if not theirs else "unlike"
    if mine & theirs:
        # A name of several words has come back if its last word has ("Kennedy" for "President
        # Kennedy"). "Tyrrhenian Sea" for "Tyrrhenian Gulf" is another name.
        last = _stems(re.findall(r"[^\W\d_]+", piece["text"])[-1])
        if piece["kind"] != "name" or last & theirs or not (last - STOP):
            return "kept"
    if not theirs:
        return "silent"
    if said and theirs <= (_stems(said) - STOP):          # it only gave the answer again
        return "silent"
    if piece["kind"] == "name":
        short, long_ = sorted((piece["text"], wrote), key=len)
        if len(short) > 1 and short.isupper() and short == _initials(long_):
            return "kept"                                  # "US" and "United States"
        capitals = [w for w in re.findall(r"[^\W\d_]+", wrote) if w[0].isupper() and w.lower() not in STOP | PRONOUNS]
        return "changed" if capitals else "unlike"
    return "unlike"


def _values(text) -> set:
    """Numbers as whole things: 9:15 is one value, not a 9 and a 15."""
    return {re.sub(r"\D", "", m) for m in re.findall(r"\d[\d,.:]*\d|\d", text or "")}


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


def came_back(piece: dict, wrote: str, question: str, sentence: str, said: str = "") -> str:
    """What came back when a piece was taken away: the second rule, fixed after PIECES-1 and
    before it was used on anything (PREREG/SWAP-1.md). It knows that a whole statement may be
    written where a few words were asked for. A piece is KEPT if it is anywhere in what was
    written. It is CHANGED only if it is not, and what was written holds another number, or
    another name, that the sentence has and that neither the question nor the answer has: the
    page's own other value. Anything else is unlike (other words) or silent (nothing new)."""
    wrote = (wrote or "").strip().strip("_ .\"'“”")
    theirs = _stems(wrote) - STOP - PRONOUNS
    words_of = lambda t: re.findall(r"[^\W\d_]+", t or "")                 # noqa: E731
    if piece["kind"] == "number":
        back = _values(wrote)
        if _values(piece["text"]) & back:
            return "kept"
        if (back - _values(question) - _values(said)) & _values(sentence):
            return "changed"
        return "silent" if not theirs and not back else "unlike"
    mine = words_of(piece["text"])
    if piece["kind"] == "name":
        last = mine[-1]
        if any(_near(last, w) for w in words_of(wrote)):
            return "kept"
        short, long_ = sorted((piece["text"], wrote), key=len)
        if len(short) > 1 and short.isupper() and short == _initials(long_):
            return "kept"
        taken = {w.lower() for w in words_of(question) + words_of(said)}
        there = {w.lower() for w in words_of(sentence)}
        new = [w for w in words_of(wrote) if w[0].isupper() and w.lower() not in STOP | PRONOUNS | taken
               and w.lower() in there]
        if new:
            return "changed"
    elif (_stems(piece["text"]) - STOP) & theirs:
        return "kept"
    if not theirs or theirs <= (_stems(said) - STOP):
        return "silent"
    return "unlike"


def copied(question: str, again: str) -> dict:
    """The question written again to agree with the page, set beside the question asked:
    how much of it was left alone, and whether a number or a name was changed for another."""
    asked = [p for p in pieces(question, most=99)]
    there_stems, there_digits = _stems(again), _digits(again)
    new_digits = there_digits - _digits(question)
    new_names = {w for w in re.findall(r"[^\W\d_]+", again or "") if w[0].isupper() and w.lower() not in STOP | OPENERS
                 } - set(re.findall(r"[^\W\d_]+", question or ""))
    kept = clash = 0
    for p in asked:
        if p["kind"] == "number":
            ok = bool(_digits(p["text"]) & there_digits)
            clash += (not ok) and bool(new_digits)
        else:
            ok = bool((_stems(p["text"]) - STOP) & there_stems)
            clash += (not ok) and p["kind"] == "name" and bool(new_names)
        kept += ok
    return {"copy_kept": kept / len(asked) if asked else None, "copy_clash": int(clash > 0),
            "copy_same": int(bool(asked) and kept == len(asked))}


def look_again(belief, look: dict) -> dict:
    t0 = time.time()
    shown = f"[{look['source']}] {look['sentence']}"
    out = {"pieces": []}
    for piece in pieces(look["q"]):
        wrote = belief.expect(
            Wake._under(shown, f"Question: {without(look['q'], piece)}\nAnswer: {look['said']}\n{FILL}"),
            10, others=False).text.strip().splitlines()[0:1]
        wrote = wrote[0] if wrote else ""
        out["pieces"].append({"text": piece["text"], "kind": piece["kind"], "wrote": wrote,
                              "came": verdict(piece, wrote, look["said"])})
    again = belief.expect(
        Wake._under(shown, f"Question: {look['q']}\nAnswer: {look['said']}\n{COPY}"), 48, others=False).text
    out["copy"] = (again.strip().splitlines() or [""])[0]
    out.update(copied(look["q"], out["copy"]))
    out.update(summed(out["pieces"]))
    out["seconds"] = round(time.time() - t0, 2)
    return out


def summed(ps: list) -> dict:
    n = len(ps)
    came = collections.Counter(p["came"] for p in ps)
    typed = [p for p in ps if p["kind"] != "word"]
    return {"n_pieces": n, "n_typed": len(typed),
            "kept": came["kept"] / n if n else None,
            "typed_kept": sum(p["came"] == "kept" for p in typed) / len(typed) if typed else None,
            "clash": int(came["changed"] > 0), "unlike": came["unlike"] / n if n else None}


def run_shard(belief, looks: list, shard: int, of: int, log=print) -> dict:
    mine, out, t0 = looks[shard::of], [], time.time()
    for n, look in enumerate(mine):
        again = look_again(belief, look)
        out.append({k: look[k] for k in ("run", "id", "i", "four", "chance", "vouched", "ok", "trick")} | again)
        if n % 10 == 0:
            log(f"[{n + 1}/{len(mine)}] {look['run']} {look['id']} right={look['ok']} "
                + " ".join(f"{p['text']!r}->{p['wrote']!r}:{p['came']}" for p in again["pieces"])[:200])
    return {"shard": shard, "of": of, "all_looks": len(looks), "looks": out,
            "seconds": round(time.time() - t0, 1)}


# ------------------------------------------------------------------- tally
ARMS = {"clash": ("clash",), "kept": ("kept",), "typed_kept": ("typed_kept",),
        "pieces_together": ("clash", "kept", "typed_kept", "unlike"),
        "copy": ("copy_clash", "copy_kept"),
        "all": ("clash", "kept", "typed_kept", "unlike", "copy_clash", "copy_kept")}


def numbers(look: dict, keys) -> list:
    """What a fit is given for one look: the mean of the mind's four numbers in bits, then
    each of these (and, for one that can have nothing to count, whether it had)."""
    x = [mean(bits(p) for p in look["four"])]
    for k in keys:
        v = look.get(k)
        x += [0.0, 1.0] if v is None else [float(v), 0.0]
    return x


def carried_both_ways(looks: list, keys) -> float:
    total = n = 0.0
    for fit, test in _halves(looks):
        Xf, Xt = _varying([numbers(l, keys) for l in fit], [numbers(l, keys) for l in test])
        total += carried(Xf, [float(l["ok"]) for l in fit], Xt, [float(l["ok"]) for l in test]) * len(test)
        n += len(test)
    return total / n


def at_the_line(looks: list, keys) -> dict:
    out = collections.Counter()
    for fit, test in _halves(looks):
        Xf, Xt = _varying([numbers(l, keys) for l in fit], [numbers(l, keys) for l in test])
        w = weights(Xf, [float(l["ok"]) for l in fit])
        new = [sum(a * b for a, b in zip(w, x + [1.0])) for x in Xt]
        wrong_now = sum(1 for l in test if l["vouched"] and not l["ok"])
        out["right_vouched_now"] += sum(1 for l in test if l["vouched"] and l["ok"])
        out["wrong_vouched_now"] += wrong_now
        out["right_at_as_many_wrong_by_its_own_chance"] += most_right([(l["chance"], l["ok"]) for l in test], wrong_now)
        out["right_at_as_many_wrong_with_this"] += most_right(list(zip(new, [l["ok"] for l in test])), wrong_now)
    return dict(out)


def _kind_of(l: dict) -> str:
    return "right" if l["ok"] else "trick" if l["trick"] else "wrong_answerable"


def stopped(looks: list, flag: str, groups: dict) -> dict:
    """What a veto on this flag would have stopped, among what the mind vouched for."""
    out = collections.Counter()
    for l in looks:
        if not l["vouched"]:
            continue
        for k in [_kind_of(l)] + [g for g, ids in groups.items() if (l["run"], l["id"]) in ids]:
            out[k] += 1
            out[k + "_stopped"] += int(bool(l.get(flag)))
    return {k: out[k] for k in sorted(out)}


def tally(shard_dir: str, marked: str | None = None) -> tuple:
    looks, seconds = [], 0.0
    for path in sorted(glob.glob(os.path.join(shard_dir, "pieces_*.json"))):
        with open(path, encoding="utf-8") as f:
            part = json.load(f)
        looks += part["looks"]
        seconds += part.get("seconds", 0.0)
    groups = {}
    if marked and os.path.exists(marked):
        with open(marked, encoding="utf-8") as f:
            groups = {g: {(e["run"], e["id"]) for e in ids} for g, ids in json.load(f).items() if g != "_"}
    r = lambda x, p=3: None if x is None or x != x else round(x, p)                 # noqa: E731
    y = [float(l["ok"]) for l in looks]
    four = [mean(bits(p) for p in l["four"]) for l in looks]
    base = carried_both_ways(looks, ())
    by_kind = {k: [l for l in looks if _kind_of(l) == k] for k in ("right", "wrong_answerable", "trick")}

    def came_back(ls: list) -> dict:
        ps = [p for l in ls for p in l["pieces"]]
        out = {}
        for kind in ("number", "name", "word"):
            mine = [p for p in ps if p["kind"] == kind]
            c = collections.Counter(p["came"] for p in mine)
            out[kind] = {"pieces": len(mine), **{k: r(c[k] / len(mine), 2) if mine else None
                                                 for k in ("kept", "changed", "unlike", "silent")}}
        return out

    out = {
        "what": "does the page give the question back, whichever piece is taken away; practice, on looks of finished frozen runs",
        "looks": len(looks), "by_run": dict(collections.Counter(l["run"] for l in looks)),
        "read_right": int(sum(y)), "tricks": len(by_kind["trick"]),
        "bits_to_know_a_look": r(to_know(y)), "the_mean_of_its_four_carried": r(base),
        "pieces_a_look": r(mean(l["n_pieces"] for l in looks), 2),
        "looks_with_a_number_or_a_name": r(mean(1.0 if l["n_typed"] else 0.0 for l in looks), 2),
        "what_came_back": {k: came_back(v) for k, v in by_kind.items()},
        "a_clash": {k: {"looks": len(v), "share": r(mean(float(l["clash"]) for l in v), 3)} for k, v in by_kind.items()},
        "the_copy": {k: {"left_every_piece_alone": r(mean(float(l["copy_same"]) for l in v), 2),
                         "changed_a_number_or_a_name": r(mean(float(l["copy_clash"]) for l in v), 3)}
                     for k, v in by_kind.items()},
        "alike_to_the_mean_of_four": {
            k: r(alike([f for f, l in zip(four, looks) if l.get(k) is not None],
                       [float(l[k]) for l in looks if l.get(k) is not None]), 2)
            for k in ("clash", "kept", "typed_kept", "unlike", "copy_clash", "copy_kept")},
        "adds_carried": {name: r(carried_both_ways(looks, keys) - base, 4) for name, keys in ARMS.items()},
        "at_the_line": {name: at_the_line(looks, ARMS[name]) for name in ("clash", "pieces_together", "all")},
        "a_veto_on_a_clash": stopped(looks, "clash", groups),
        "a_veto_on_a_clash_in_the_copy": stopped(looks, "copy_clash", groups),
        "seconds_a_look": r(mean(l.get("seconds", 0.0) for l in looks), 1),
        "machine_hours": r(seconds / 3600.0, 2),
    }
    shown = [g for g in ("one_place_clash", "same_words_other_connections") if g in groups]
    out["the_ones_marked_as_differing_at_one_place"] = [
        {"run": l["run"], "id": l["id"], "copy": l.get("copy"),
         "pieces": [[p["text"], p["wrote"], p["came"]] for p in l["pieces"]]}
        for l in looks if l["vouched"] and any((l["run"], l["id"]) in groups[g] for g in shown)]
    return out, looks


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="gates.pieces", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    rn = sub.add_parser("run")
    rn.add_argument("--model", required=True)
    rn.add_argument("--rows", nargs="+", required=True, help="rows of finished runs")
    rn.add_argument("--shard", type=int, default=0)
    rn.add_argument("--of", type=int, default=1)
    rn.add_argument("--limit", type=int, default=None, help="for a dry run: only the first few of this shard")
    rn.add_argument("--out", required=True)
    tl = sub.add_parser("tally")
    tl.add_argument("--shards", required=True)
    tl.add_argument("--marked", default="gates/sieve_marked.json")
    tl.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    if args.cmd == "run":
        from wake.belief import LlamaBelief
        looks = chosen(args.rows)
        if args.limit is not None:
            looks = looks[:args.limit * args.of]
        res = run_shard(LlamaBelief(args.model), looks, args.shard, args.of)
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(res, f)
        print(f"{len(res['looks'])} looks, each piece taken away in turn, in {res['seconds']} s")
        return 0

    out, looks = tally(args.shards, args.marked)
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(json.dumps(out, indent=1) + "\n")
    with open(args.out.replace(".json", "_rows.jsonl"), "w", encoding="utf-8") as f:
        for l in looks:
            f.write(json.dumps(l) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "the_ones_marked_as_differing_at_one_place"}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
