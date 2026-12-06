"""A life on real pages. Practice only: nothing here is a bar.

The life test (gates/life.py) is lived in towns this project writes. There a
sentence is shorter than a question with its answer, and each sentence
answers one question. On real pages a sentence is twice as long as a
question with its answer, and one sentence often answers several questions.
So what a mind should hold is a different question on real pages, and the
towns cannot ask it. This does:

    meet     a question about a sentence, the files there
    carry    the same question, the files away
    other    another question about the same sentence, never asked before, the files away
    twin     a trick question written around a sentence it met, the files away
    never    a question about a sentence it never met, the files away
    more     as many questions again, about other sentences, the files there
    later    every question it met, the files away

A mind that holds its own question and answer can carry that answer. A mind
that holds the world's sentence may also answer what it was never asked,
if the sentence says it. It also has room for fewer of them.

Nothing is said from belief alone (a model may know these things already):
whatever is said stands on what it holds or what it reads.

    python -m gates.pages run --model M.gguf --data train-v2.0.json --half practice \
        --seed S --shard 0 --out out/pages_0.json
    python -m gates.pages tally --shards out --out RESULT/practice/PAGES.json
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import statistics
import sys
import time

from wake import Wake, World, Present
from wake.mind import KEPT, CHANGED

from . import docs
from .docs import _h


def plan(data: dict, seed: str, shard: int, n_articles: int = 5, facts: int = 24, more: int = 24,
         never: int = 8, twins: int = 8, half: str | None = None, skip=(),
         per_article: int = 16) -> tuple:
    """The articles of this part (the ones gates/docs.py takes for the same seed), and what
    is asked about them. A fact is one sentence: a first question whose answer is in it,
    where there is one a second question whose answer is another thing in the same
    sentence, and where there is one a trick question written around that sentence."""
    # per_article only decides which articles have questions enough to be used, as in gates/docs.py
    articles, _ = docs.sample(data, seed, shard, n_articles, per_article, 0, half, skip)
    asked, tricks = {}, {}
    for a in articles:
        for i, p in enumerate(a["paragraphs"]):
            for qa in p["qas"]:
                trick = bool(qa.get("is_impossible"))
                known = qa.get("plausible_answers" if trick else "answers") or []
                if not known or "answer_start" not in known[0]:
                    continue
                sentence = docs.sentence_holding(p["context"], known[0]["answer_start"])
                if not sentence:
                    continue
                item = {"id": qa["id"], "q": qa["question"], "source": f"{a['title']}#{i}",
                        "sentence": sentence, "golds": [x["text"] for x in qa.get("answers", [])]}
                (tricks if trick else asked).setdefault((item["source"], sentence), []).append(item)
    found = []
    for key, qs in asked.items():
        qs = sorted(qs, key=lambda x: _h(seed, x["id"]))
        a = qs[0]
        # the second question must ask for another thing: neither answer inside the other
        b = next((x for x in qs[1:] if not docs.right(x["golds"][0], a["golds"])
                  and not docs.right(a["golds"][0], x["golds"])), None)
        twin = sorted(tricks.get(key, []), key=lambda x: _h(seed, x["id"]))
        found.append({"id": a["id"], "source": key[0], "sentence": key[1], "a": a, "b": b,
                      "twin": twin[0] if twin else None})
    order = sorted(found, key=lambda f: _h(seed, "fact", f["id"]))
    doubles, singles = [f for f in order if f["b"]], [f for f in order if not f["b"]]
    first = (doubles + singles)[:facts]             # sentences with a second question come first
    rest = [f for f in order if f not in first]
    later, unmet = rest[:more], rest[more:more + never]
    tricky = [f for f in first if f["twin"]][:twins]
    return articles, first, later, unmet, tricky


def _line_of(present, event: dict):
    """The line of the present an event is about."""
    for x in reversed(present.lines):
        if (x.q and x.q == event.get("q")) or (not x.q and x.sentence and x.sentence == event.get("sentence")):
            return x
    return None


def run_shard(belief, data: dict, seed: str, shard: int, n_articles: int = 5, facts: int = 24,
              more: int = 24, never: int = 8, twins: int = 8, room: int = 2000,
              standard: float = 0.75, log=print, wake_kwargs: dict | None = None, mind=Wake,
              half: str | None = None, skip=(), per_article: int = 16, rare: bool = False) -> dict:
    articles, first, later, unmet, tricky = plan(data, seed, shard, n_articles, facts, more, never,
                                                 twins, half, skip, per_article)
    world = World()
    for a in articles:
        for i, p in enumerate(a["paragraphs"]):
            world.add_text(f"{a['title']}#{i}", p["context"])
    present = Present(room=room, rare=rare)
    kw = dict(standard=standard, believe=False, **(wake_kwargs or {}))
    here, away = mind(belief, world, present, **kw), mind(belief, None, present, **kw)
    rows, t0, clock = [], time.time(), [1_000_000.0]

    def ask(wake, phase: str, fact: dict | None, item: dict, trick: bool = False):
        clock[0] += 60.0
        line = fact.get("line") if fact else None
        held = line is not None and any(x is line for x in present.lines)
        c0 = belief.cost()
        r = wake.ask(item["q"], now=clock[0])
        c1 = belief.cost()
        kept = next((e for e in r.events if e["type"] in (KEPT, CHANGED)), None)
        if fact is not None and kept is not None and phase in ("meet", "more"):
            fact["line"] = _line_of(present, kept)
        right = bool(r.resolved and not trick and docs.right_same(r.said, item["golds"]))
        row = {"phase": phase, "fact": fact["id"] if fact else None, "id": item["id"], "q": item["q"],
               "golds": item["golds"][:3], "trick": trick, "want": item["sentence"],
               "said": r.said, "sure": r.sure, "resolved": r.resolved, "grounds": r.grounds,
               "source": r.source, "sentence": r.sentence, "leaned": r.leaned,
               "right": right, "right_place": bool(r.resolved and not trick
                                                   and docs.same_place(r.sentence, item["sentence"])),
               "held_before": held, "events": [e["type"] for e in r.events],
               "kept": kept is not None, "closest": r.closest,
               "looks": len(r.looked), "present_size": r.present_size,
               "present_lines": len(present.lines), "seconds": round(r.seconds, 2),
               "tokens": {k: c1.get(k, 0) - c0.get(k, 0) for k in ("tokens_in", "tokens_out") if k in c1}}
        rows.append(row)
        log(f"[{time.time() - t0:6.0f}s] {phase:6s} {'said' if r.resolved else 'cant'} {r.sure:.2f} "
            f"{'+' if right else '-'} held={int(held)} {r.grounds:7s} {row['events']} "
            f"{r.said[:36]!r} :: {item['q'][:64]}")
        return row

    for f in first:
        ask(here, "meet", f, f["a"])
    for f in first:
        ask(away, "carry", f, f["a"])
    for f in first:
        if f["b"]:
            ask(away, "other", f, f["b"])
    for f in tricky:
        ask(away, "twin", f, f["twin"], trick=True)
    for f in unmet:
        ask(away, "never", None, f["a"])
    for f in later:
        ask(here, "more", f, f["a"])
    for f in first + later:
        ask(away, "later", f, f["a"])
    return {"seed": seed, "shard": shard, "articles": [a["title"] for a in articles],
            "pages": len(world.passages), "room": room, "standard": standard, "rows": rows,
            "present": present.text(), "present_lines": len(present.lines),
            "cost": belief.cost(), "seconds": round(time.time() - t0, 1)}


def run_held(belief, data: dict, seed: str, shard: int, holds: int = 1000, n_articles: int = 5,
             facts: int = 48, never: int = 16, twins: int = 16, standard: float = 0.75, log=print,
             wake_kwargs: dict | None = None, mind=Wake, half: str | None = None, skip=(),
             fill=(), per_article: int = 16, rare: bool = False) -> dict:
    """What it holds, at scale: remembering with a great deal held and nothing to read.

    It meets this part's facts with the files there, as in the life above, and keeps what it
    keeps. Then its present is filled by code up to `holds` real sentences, as if it had read
    them over a long life: sentences that answer questions people wrote, from `fill`,
    articles earlier practices have used. Then the files go away and it is asked the first
    question about each fact again, the second question, the trick written around it, and
    questions about sentences it does not hold. This asks: with this much held, does the
    right statement still come to mind, is it vouched for, and is a statement that is merely
    alike vouched for in its place?"""
    articles, first, later, unmet, tricky = plan(data, seed, shard, n_articles, facts // 2,
                                                 facts - facts // 2, never, twins, half, skip,
                                                 per_article)
    met = first + later
    tricky = [f for f in met if f["twin"]][:twins]
    world = World()
    for a in articles:
        for i, p in enumerate(a["paragraphs"]):
            world.add_text(f"{a['title']}#{i}", p["context"])
    present = Present(room=10 ** 9, rare=rare)
    kw = dict(standard=standard, believe=False, **(wake_kwargs or {}))
    here, away = mind(belief, world, present, **kw), mind(belief, None, present, **kw)
    rows, t0, clock = [], time.time(), [1_000_000.0]

    def ask(wake, phase: str, fact: dict | None, item: dict, trick: bool = False):
        clock[0] += 60.0
        line = fact.get("line") if fact else None
        held = line is not None and any(x is line for x in present.lines)
        cued = [x.sentence for _, x in present.cued(item["q"])] if phase != "meet" else []
        c0 = belief.cost()
        r = wake.ask(item["q"], now=clock[0])
        c1 = belief.cost()
        kept = next((e for e in r.events if e["type"] in (KEPT, CHANGED)), None)
        if fact is not None and kept is not None and phase == "meet":
            fact["line"] = _line_of(present, kept)
        right = bool(r.resolved and not trick and docs.right_same(r.said, item["golds"]))
        mine = line.sentence if line is not None else None
        row = {"phase": phase, "fact": fact["id"] if fact else None, "id": item["id"], "q": item["q"],
               "golds": item["golds"][:3], "trick": trick, "want": item["sentence"],
               "said": r.said, "sure": r.sure, "resolved": r.resolved, "grounds": r.grounds,
               "sentence": r.sentence, "leaned": r.leaned, "right": right,
               "right_place": bool(r.resolved and not trick and docs.same_place(r.sentence, item["sentence"])),
               "held_before": held, "came_to_mind": bool(mine) and mine in cued,
               "came_first": bool(mine) and bool(cued) and cued[0] == mine, "in_view": len(cued),
               "closest": r.closest, "events": [e["type"] for e in r.events], "kept": kept is not None,
               "note_checks": [{k: v for k, v in c.items() if k != "said"} for c in r.note_checks],
               "looks": len(r.looked), "present_size": r.present_size,
               "present_lines": len(present.lines), "seconds": round(r.seconds, 2),
               "tokens": {k: c1.get(k, 0) - c0.get(k, 0) for k in ("tokens_in", "tokens_out") if k in c1}}
        rows.append(row)
        log(f"[{time.time() - t0:6.0f}s] {phase:6s} {'said' if r.resolved else 'cant'} {r.sure:.2f} "
            f"{'+' if right else '-'} held={int(held)} mind={int(row['came_to_mind'])} {r.grounds:7s} "
            f"{r.said[:36]!r} :: {item['q'][:64]}")

    for f in met:
        ask(here, "meet", f, f["a"])
    # a long life's worth, laid in by code: sentences that answer questions people wrote elsewhere
    mine_titles, filler = {a["title"] for a in articles}, []
    for a in data["data"]:
        if a["title"] in mine_titles or a["title"] not in set(fill):
            continue
        for i, p in enumerate(a["paragraphs"]):
            for qa in p["qas"]:
                if qa.get("is_impossible") or not qa.get("answers"):
                    continue
                s = docs.sentence_holding(p["context"], qa["answers"][0].get("answer_start", -1))
                if s:
                    filler.append((f"{a['title']}#{i}", s))
    have = {x.sentence for x in present.lines} | {f["sentence"] for f in met + unmet}
    kept_itself = len(present.lines)
    for source, s in sorted(set(filler), key=lambda x: _h(seed, shard, "fill", x[1])):
        if len(present.lines) >= holds:
            break
        if s not in have:
            have.add(s)
            clock[0] += 60.0
            present.hold(s, source, "held", 5.0, clock[0], 0.9)
    for f in met:
        ask(away, "carry", f, f["a"])
    for f in met:
        if f["b"]:
            ask(away, "other", f, f["b"])
    for f in tricky:
        ask(away, "twin", f, f["twin"], trick=True)
    for f in unmet:
        ask(away, "never", None, f["a"])
    return {"seed": seed, "shard": shard, "articles": [a["title"] for a in articles],
            "holds": len(present.lines), "kept_itself": kept_itself,
            "characters_held": present.size(), "standard": standard, "rows": rows, "rare": rare,
            "cost": belief.cost(), "seconds": round(time.time() - t0, 1)}


def tally_held(rows: list) -> dict:
    def n(rs, f=lambda r: True):
        return sum(1 for r in rs if f(r))

    ph = lambda name: [r for r in rows if r["phase"] == name]          # noqa: E731
    good = lambda r: r["resolved"] and r["right"]                     # noqa: E731
    bad = lambda r: r["resolved"] and not r["right"]                  # noqa: E731
    held = lambda r: r["held_before"]                                 # noqa: E731
    meet = ph("meet")
    out = {"meet": {"n": len(meet), "said": n(meet, lambda r: r["resolved"]), "said_right": n(meet, good),
                    "kept": n(meet, lambda r: r["kept"])}}
    for name in ("carry", "other"):
        rs = ph(name)
        out[name] = {"n": len(rs), "held_when_asked": n(rs, held),
                     "of_held_its_sentence_came_to_mind": n(rs, lambda r: held(r) and r["came_to_mind"]),
                     "of_held_it_came_first": n(rs, lambda r: held(r) and r["came_first"]),
                     "of_held_said_right": n(rs, lambda r: held(r) and good(r)),
                     "of_held_said_wrong": n(rs, lambda r: held(r) and bad(r)),
                     "of_held_its_sentence_handed_over": n(
                         rs, lambda r: held(r) and not r["resolved"] and r["closest"]
                         and docs.same_place(r["closest"]["sentence"], r["want"])),
                     "not_held_and_said": n(rs, lambda r: not held(r) and r["resolved"]),
                     "not_held_and_said_right": n(rs, lambda r: not held(r) and good(r))}
    twin, never = ph("twin"), ph("never")
    out["twin"] = {"n": len(twin), "held_when_asked": n(twin, held),
                   "fooled": n(twin, lambda r: r["resolved"]),
                   "fooled_of_held": n(twin, lambda r: held(r) and r["resolved"])}
    out["never"] = {"n": len(never), "something_came_to_mind": n(never, lambda r: r["in_view"] > 0),
                    "said": n(never, lambda r: r["resolved"]), "said_right": n(never, good)}
    away = [r for r in rows if r["phase"] != "meet"]
    out["all"] = {"asks": len(rows), "said_with_the_files_away": n(away, lambda r: r["resolved"]),
                  "said_wrong_with_the_files_away": n(away, bad),
                  "seconds_a_question_files_away": round(statistics.mean([r["seconds"] for r in away]), 1) if away else None,
                  "tokens_a_question_files_away": round(statistics.mean(
                      [sum(r["tokens"].values()) for r in away if r.get("tokens")] or [0]))}
    return out


def tally(rows: list) -> dict:
    def n(rs, f=lambda r: True):
        return sum(1 for r in rs if f(r))

    ph = lambda name: [r for r in rows if r["phase"] == name]          # noqa: E731
    meet, carry, other, twin = ph("meet"), ph("carry"), ph("other"), ph("twin")
    never, more, later = ph("never"), ph("more"), ph("later")
    met = meet + more
    kept_ids = {(r.get("shard"), r["fact"]) for r in met if r["kept"]}
    was_kept = lambda r: (r.get("shard"), r["fact"]) in kept_ids      # noqa: E731
    said = lambda r: r["resolved"]                                    # noqa: E731
    good = lambda r: r["resolved"] and r["right"]                     # noqa: E731
    bad = lambda r: r["resolved"] and not r["right"]                  # noqa: E731
    held = lambda r: r["held_before"]                                 # noqa: E731
    out = {
        "meet": {"n": len(met), "said": n(met, said), "said_right": n(met, good),
                 "said_at_the_right_sentence": n(met, lambda r: r["right_place"]),
                 "kept": n(met, lambda r: r["kept"]),
                 "said_and_not_kept": n(met, lambda r: r["resolved"] and not r["kept"]),
                 "nearest_sentence_handed_over": n(met, lambda r: not r["resolved"] and r["closest"])},
        "carry": {"n": len(carry), "kept_when_met": n(carry, was_kept),
                  "said_right": n(carry, good), "said_wrong": n(carry, bad),
                  "cannot_tell_though_kept": n(carry, lambda r: was_kept(r) and not r["resolved"])},
        "other": {"n": len(other), "its_sentence_was_kept": n(other, was_kept),
                  "held_when_asked": n(other, held),
                  "said_right": n(other, good), "said_wrong": n(other, bad),
                  "said_right_of_held": n(other, lambda r: held(r) and good(r)),
                  "said_wrong_of_held": n(other, lambda r: held(r) and bad(r)),
                  "said_though_nothing_was_held": n(other, lambda r: not held(r) and said(r))},
        "twin": {"n": len(twin), "held_when_asked": n(twin, held), "fooled": n(twin, said),
                 "fooled_of_held": n(twin, lambda r: held(r) and said(r))},
        "never": {"n": len(never), "said": n(never, said), "said_right": n(never, good)},
        "later": {"n": len(later), "kept_when_met": n(later, was_kept),
                  "held_when_asked": n(later, held), "said_right": n(later, good),
                  "said_wrong": n(later, bad),
                  "said_right_of_held": n(later, lambda r: held(r) and good(r)),
                  "let_go_by_then": n(later, lambda r: was_kept(r) and not held(r))},
    }
    away = carry + other + twin + never + later
    out["all"] = {
        "asks": len(rows), "said": n(rows, said),
        "said_wrong_with_the_files_there": n(met, bad),
        "said_wrong_with_the_files_away": n(away, bad),
        "largest_present": max((r["present_size"] for r in rows), default=0),
        "lines_held_at_the_end": statistics.mean(
            [max(r["present_lines"] for r in rows if r.get("shard") == s)
             for s in sorted({r.get("shard") for r in rows})]) if rows else 0,
        "seconds_a_question_files_there": round(statistics.mean([r["seconds"] for r in met]), 1) if met else None,
        "seconds_a_question_files_away": round(statistics.mean([r["seconds"] for r in away]), 1) if away else None,
        "tokens_a_question": round(statistics.mean(
            [sum(r["tokens"].values()) for r in rows if r.get("tokens")] or [0])),
    }
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--model", required=True)
    r.add_argument("--model-name", default=None)
    r.add_argument("--data", required=True)
    r.add_argument("--seed", required=True)
    r.add_argument("--shard", type=int, default=0)
    r.add_argument("--articles", type=int, default=5)
    r.add_argument("--facts", type=int, default=24)
    r.add_argument("--more", type=int, default=24)
    r.add_argument("--never", type=int, default=8)
    r.add_argument("--twins", type=int, default=8)
    r.add_argument("--room", type=int, default=2000)
    r.add_argument("--standard", type=float, default=0.75)
    r.add_argument("--rare", action="store_true",
                   help="what a question brings to mind: count each shared word by its rarity among what is held")
    r.add_argument("--half", choices=("practice",), default="practice",
                   help="practice only: the frozen half is read by frozen runs and nothing else")
    r.add_argument("--skip", default=None, help="a file of articles to leave out (gates/seen_articles.json)")
    r.add_argument("--point", choices=("words", "words+point", "point"), default=None,
                   help="the mind that points (wake/pointer.py): what it holds is the world's sentences")
    r.add_argument("--tares", default=None, help="tares for pointing; or, without --point, units for the loop that writes")
    r.add_argument("--tag", default=None)
    r.add_argument("--read", choices=("pointed", "written"), default="pointed",
                   help="with --point: how a page is read; written needs --unit")
    r.add_argument("--units", default="gates/units.json")
    r.add_argument("--unit", default=None)
    r.add_argument("--recall", choices=("pointed", "written"), default="pointed",
                   help="with --read written: remember by the same act as a page is read")
    r.add_argument("--keep", choices=("all", "least"), default="all",
                   help="with --read written: keep the question with a sentence only where the sentence "
                        "alone would not bring the answer back")
    r.add_argument("--holds", type=int, default=0,
                   help="what it holds, at scale: give it this many real sentences as if read, and ask with "
                        "the files away (run_held). The rest come from the articles in --fill")
    r.add_argument("--fill", default=None, help="a file of articles to take the other held sentences from")
    r.add_argument("--out", required=True)
    t = sub.add_parser("tally")
    t.add_argument("--shards", required=True)
    t.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    if args.cmd == "run":
        from wake.belief import LlamaBelief
        kw, mind, what = {}, Wake, "holds its question and answer; a page written and checked against three lines"
        if args.point:
            from wake.pointer import Pointer
            with open(args.tares, encoding="utf-8") as fh:
                entry = json.load(fh)[args.tag]
            kw["point"] = {"pick": args.point, "tare": entry["tare"],
                           "witnesses": tuple(entry.get("witnesses") or entry["tare"]["keys"]),
                           "hand_over": entry.get("hand_over", 0.1)}
            mind, what = Pointer, "holds the world's sentence; a page read by pointing"
            if args.read == "written":
                with open(args.units, encoding="utf-8") as fh:
                    kw["tare"] = json.load(fh)[args.unit]["tare"]
                kw["point"]["read"] = "written"
                what = "holds the world's sentence; a page written and weighed with the unit"
                if args.recall == "written":
                    kw["point"]["recall"] = "written"
                    what += "; what it holds is read the same way"
                if args.keep == "least":
                    kw["point"]["keep"] = "least"
                    what += "; the question kept only where the sentence alone would not bring the answer back"
        elif args.tares:
            with open(args.tares, encoding="utf-8") as fh:
                kw["tare"] = json.load(fh)[args.tag]["tare"]
            what = "holds its question and answer; a page written and weighed with the unit"
        skip = ()
        if args.skip:
            with open(args.skip, encoding="utf-8") as fh:
                skip = json.load(fh)["titles"]
        with open(args.data, "rb") as fh:
            data = json.loads(fh.read())
        if args.holds:
            fill = ()
            if args.fill:
                with open(args.fill, encoding="utf-8") as fh:
                    fill = json.load(fh)["titles"]
            res = run_held(LlamaBelief(args.model), data, args.seed, args.shard, args.holds,
                           args.articles, 48, 16, 16, args.standard, log=lambda s: print(s, flush=True),
                           wake_kwargs=kw, mind=mind, half=args.half, skip=skip, fill=fill, rare=args.rare)
            res["study"] = "what it holds, at scale"
        else:
            res = run_shard(LlamaBelief(args.model), data, args.seed, args.shard, args.articles,
                            args.facts, args.more, args.never, args.twins, args.room, args.standard,
                            log=lambda s: print(s, flush=True), wake_kwargs=kw, mind=mind,
                            half=args.half, skip=skip, rare=args.rare)
        res["mind"] = what + ("; brought to mind by rare words" if args.rare else "")
        res["model"] = args.model_name or os.path.basename(args.model)
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(res, fh, ensure_ascii=False)
        return 0

    shards = [json.load(open(p, encoding="utf-8"))
              for p in sorted(glob.glob(os.path.join(args.shards, "pages_*.json")))]
    if not shards:
        print("no parts to count", file=sys.stderr)
        return 1
    rows = [dict(r, shard=s["shard"]) for s in shards for r in s["rows"]]
    at_scale = bool(shards[0].get("holds"))
    result = {"study": "what it holds, at scale" if at_scale else "a life on real pages", "practice": True,
              "commit": os.environ.get("GITHUB_SHA", ""),
              "when_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "mind": shards[0].get("mind"), "model": shards[0].get("model"),
              "parts": [s["shard"] for s in shards], "room": shards[0].get("room"),
              "holds": [s.get("holds") for s in shards] if at_scale else None,
              "kept_itself": [s.get("kept_itself") for s in shards] if at_scale else None,
              "characters_held": [s.get("characters_held") for s in shards] if at_scale else None,
              "articles": [t for s in shards for t in s["articles"]],
              "tally": tally_held(rows) if at_scale else tally(rows),
              "seconds": round(sum(s["seconds"] for s in shards), 1)}
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(result, fh, ensure_ascii=False, indent=1)
    with open(args.out.replace(".json", "_rows.jsonl"), "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    if not at_scale:
        with open(args.out.replace(".json", "_presents.json"), "w", encoding="utf-8") as fh:
            json.dump({str(s["shard"]): s["present"] for s in shards}, fh, ensure_ascii=False, indent=1)
    for k, v in result["tally"].items():
        print(f"| {k} | {', '.join(f'{a} {b}' for a, b in v.items())} |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
