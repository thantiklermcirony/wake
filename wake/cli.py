"""Command line.

    wake add  <folder>            point Wake at a folder of text files
    wake ask  "question"          say what it expects; look only if it needs to
    wake present                  show what it holds (and --forget N)
    wake status                   where things are and how big they are

State lives in ./.wake unless WAKE_HOME is set. The model file is given with
--model or the WAKE_MODEL environment variable.

Which mind answers. WAKE_MIND=lines is the loop in wake/mind.py with its
hand-drawn lines, which passed four frozen lives. WAKE_MIND=one is the mind
in wake/pointer.py: it reads a page by writing an answer and weighing it
with the model's unit, says it only at a sentence, hands the nearest
sentence over when it is not sure, keeps the world's sentence, and glances
at the files before it says what it merely believes. It needs a unit on
record for the model (wake/units.json) and falls back to the lines without
one. The default is whichever has passed every frozen test: see MIND below.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from dataclasses import asdict

from .mind import Wake, KEPT, STILL_SO, CHANGED, LET_GO
from .present import Present
from .world import World


MIND = "lines"         # what `wake ask` runs unless WAKE_MIND says otherwise (see the note above)
ROOM = {"lines": 1500, "one": 1500}     # characters the present may hold, for each mind


def unit_for(model: str | None) -> dict | None:
    """The numbers on record for a model, found by its file's name: what one bit of its
    sureness is worth when it reads a page (`unit`) and when it is asked whether one
    statement answers a question (`holds`). None: nothing is on record for it."""
    name = os.path.basename(model or "").lower()
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "units.json")
    try:
        with open(here, encoding="utf-8") as f:
            table = json.load(f)["beliefs"]
    except (OSError, ValueError, KeyError):
        return None
    return next((e for e in table if any(k in name for k in e["files"])), None)


def mind_for(belief, world, present, model: str | None, only_files: bool = False,
             which: str | None = None) -> tuple:
    """The mind that answers, and what to tell the person about it. Returns (mind, note)."""
    which = (which or os.environ.get("WAKE_MIND") or MIND).lower()
    entry = unit_for(model) if which == "one" else None
    if which == "one" and entry is None:
        note = ("No unit is on record for this model, so I am using lines drawn by hand for another one. "
                "Take how sure I say I am with care.")
        return Wake(belief, world, present, believe=not only_files), note
    if which != "one":
        return Wake(belief, world, present, believe=not only_files), None
    from .pointer import Pointer
    # what it holds in its own words, from the loop with the lines, is not something this mind can
    # stand on: a statement has to be the world's own sentence
    old = [x for x in present.lines if not x.sentence]
    for x in old:
        present.let_go(x)
    note = (f"Let go of {len(old)} notes in my own words from an earlier version. I now keep only sentences "
            f"as the files wrote them.") if old else None
    point = {"pick": "words+point", "tare": entry["holds"], "read": "written", "hand_over": 0.1}
    return Pointer(belief, world, present, point=point, tare=entry["unit"],
                   believe=not only_files), note


def home() -> str:
    return os.environ.get("WAKE_HOME") or os.path.join(os.getcwd(), ".wake")


def paths() -> tuple:
    h = home()
    return os.path.join(h, "world.jsonl"), os.path.join(h, "present.jsonl")


def pct(x: float) -> str:
    return f"{round(100 * x)}%"


def render(r) -> str:
    out = []
    if r.resolved:
        out.append(f"{r.said}   (sure: {pct(r.sure)})")
        if r.sure < r.standard:
            out.append("Sure of the words less than was asked; what it stands on passed three checks.")
        if r.grounds == "read":
            out.append(f'Read in {r.source}: "{r.sentence}"' if r.sentence
                       else f"Read in {r.source}.")
            out.append(f"Before looking I expected: {r.first} ({pct(r.first_sure)} sure).")
        elif r.grounds == "present":
            out.append(f'From what I hold: "{r.sentence}"' if r.sentence and r.leaned == r.sentence
                       else "From what I hold. Nothing was read.")
        elif r.glance:
            names = ", ".join(dict.fromkeys(g["source"] for g in r.glance))
            out.append(f"From belief alone. I glanced at {names}: nothing there answers it.")
        else:
            out.append("From belief alone. Nothing was read.")
    elif r.closest:
        # not sure enough to say so itself: it hands over the place, and the asker is the second view
        out.append(f"I can't tell.   (I only say so at {pct(r.standard)})")
        out.append(f'The nearest I found, in {r.closest["source"]}: "{r.closest["sentence"]}"')
        out.append(f"I put it at {pct(r.closest['chance'])} that this answers it. Look for yourself.")
    else:
        out.append(f"I can't tell.   (best guess: {r.said}, {pct(r.sure)} sure; "
                   f"I only say so at {pct(r.standard)})")
        names = list(dict.fromkeys(x["source"] for x in r.looked))
        out.append(f"Looked in: {', '.join(names)}." if names else "There was nowhere to look.")
    for e in r.events:
        if e["type"] == KEPT:
            out.append(f"Kept. It changed my mind by {e['bits']:.1f} bits.")
        elif e["type"] == CHANGED:
            out.append(f"The world has changed: I held {e['was']}; it is now {e['a']}.")
        elif e["type"] == STILL_SO and e["was_in_doubt"]:
            out.append("Where I read it had changed, so I looked again. It is still so.")
        elif e["type"] == LET_GO:
            what = f"{e['q']} {e['a']}".strip() or e.get("sentence", "")
            out.append(f"Let go: {what}  ({e['why']})")
    out.append(f"{r.seconds:.1f}s")
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="wake", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add", help="add a folder of text files to the world")
    a.add_argument("folder")
    q = sub.add_parser("ask", help="ask a question")
    q.add_argument("question")
    q.add_argument("--sure", type=float, default=None,
                   help="how sure it must be before it says so, 0 to 1 (default 0.75)")
    q.add_argument("--looks", type=int, default=None, help="pages it may read (default 2)")
    q.add_argument("--only-files", action="store_true",
                   help="say nothing from belief alone: only what it holds or reads")
    q.add_argument("--model", default=os.environ.get("WAKE_MODEL"))
    q.add_argument("--ctx", type=int, default=4096)
    q.add_argument("--json", action="store_true", help="print the full result as JSON")
    p = sub.add_parser("present", help="show or edit what it holds")
    p.add_argument("--forget", metavar="N", type=int)
    sub.add_parser("status", help="show where state lives and how big it is")
    args = ap.parse_args(argv)
    world_path, present_path = paths()

    if args.cmd == "add":
        world = World.load(world_path)
        n = world.add_folder(args.folder)
        world.save(world_path)
        print(f"Added {n} pages. The world now holds {len(world.passages)}.")
        return 0

    if args.cmd == "present":
        present = Present(present_path)
        if args.forget is not None:
            if 1 <= args.forget <= len(present.lines):
                present.let_go(present.lines[args.forget - 1])
                present.save()
                print("Forgotten.")
            else:
                print("No such line.")
            return 0
        if not present.lines:
            print("It holds nothing yet.")
        for i, x in enumerate(present.lines, 1):
            when = time.strftime("%Y-%m-%d", time.localtime(x.met))
            print(f"{i:3d}  {x.q} {x.a}" if x.q else f"{i:3d}  {x.sentence}")
            print(f"       read in {', '.join(x.where) or 'nowhere'} on {when}; "
                  f"{x.bits:.1f} bits; answered from {x.used} times")
        return 0

    if args.cmd == "status":
        world, present = World.load(world_path), Present(present_path)
        print(f"home     {home()}")
        print(f"world    {len(world.passages)} pages")
        print(f"present  {len(present.lines)} lines, {present.size()} of {present.room} characters")
        return 0

    if args.cmd == "ask":
        if not args.model:
            print("Give a model file with --model or WAKE_MODEL (any GGUF).", file=sys.stderr)
            return 2
        from .belief import LlamaBelief
        belief = LlamaBelief(args.model, n_ctx=args.ctx)
        world = World.load(world_path)
        which = (os.environ.get("WAKE_MIND") or MIND).lower()
        present = Present(present_path, room=ROOM.get(which, 1500))
        wake, note = mind_for(belief, world, present, args.model, args.only_files, which)
        before = dict(world.stamps)
        result = wake.ask(args.question, standard=args.sure, looks=args.looks)
        if world.stamps != before:
            world.save(world_path)
        if args.json:
            print(json.dumps(asdict(result), indent=1))
        else:
            print(render(result) + (f"\n{note}" if note else ""))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
