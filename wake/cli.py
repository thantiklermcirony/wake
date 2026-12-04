"""Command line.

    wake add  <folder>            point Wake at a folder of text files
    wake ask  "question"          expect, meet, answer with labels, keep the difference
    wake present                  show what it has kept (and --forget ID)
    wake status                   where things are and how big they are

State lives in ./.wake unless WAKE_HOME is set. The model file is given with
--model or the WAKE_MODEL environment variable.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

from .labels import MET, KEPT, EXPECTED, ABSTAIN, GLUE
from .loop import Wake
from .present import Present
from .world import World

COLORS = {MET: "\033[32m", KEPT: "\033[36m", EXPECTED: "\033[33m", ABSTAIN: "\033[2m"}
RESET = "\033[0m"


def home() -> str:
    return os.environ.get("WAKE_HOME") or os.path.join(os.getcwd(), ".wake")


def paths() -> tuple:
    h = home()
    return os.path.join(h, "world.jsonl"), os.path.join(h, "present.jsonl")


def render(result, color: bool = True) -> str:
    def paint(text, lab):
        return f"{COLORS[lab]}{text}{RESET}" if color and lab in COLORS else text

    out = [paint(f"Expected (before looking): {result.expected}", EXPECTED)]
    if result.surprise_bits is None:
        out.append("The world was silent on this, so the expectation stands, unverified.")
        return "\n".join(out)
    out.append("")
    for s in result.spans:
        if s.label == GLUE:
            continue
        if s.label in (MET, KEPT):
            names = ", ".join(result.sources[i]["name"] for i in s.sources)
            tag = "Met" if s.label == MET else "Kept"
            out.append(paint(f'{tag}: "{s.quote}"  ({names})', s.label))   # the source's own sentence
        elif s.label == ABSTAIN:
            out.append(paint(s.text.strip(), ABSTAIN))
        else:
            note = "  (in quote marks, but found in no source)" if s.claimed_quote else ""
            out.append(paint(f"Expected, unverified: {s.text.strip()}{note}", EXPECTED))
    out.append("")
    bits = result.surprise_bits
    if result.kept is not None:
        verdict = "kept"
    elif result.confirmed:
        verdict = "the world agreed; nothing new to keep"
    else:
        verdict = "not kept"
    out.append(f"Surprise: {bits:+.1f} bits ({verdict}).  {result.seconds:.1f}s")
    return "\n".join(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="wake", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add", help="add a folder of text files to the world")
    a.add_argument("folder")
    q = sub.add_parser("ask", help="ask a question")
    q.add_argument("question")
    q.add_argument("--model", default=os.environ.get("WAKE_MODEL"))
    q.add_argument("--ctx", type=int, default=4096)
    q.add_argument("--json", action="store_true", help="print the full result as JSON")
    p = sub.add_parser("present", help="show or edit what has been kept")
    p.add_argument("--forget", metavar="ID")
    sub.add_parser("status", help="show where state lives and how big it is")
    args = ap.parse_args(argv)
    world_path, present_path = paths()

    if args.cmd == "add":
        world = World.load(world_path)
        n = world.add_folder(args.folder)
        world.save(world_path)
        print(f"Added {n} passages. The world now holds {len(world.passages)}.")
        return 0

    if args.cmd == "present":
        present = Present(present_path)
        if args.forget:
            print("Forgotten." if present.forget(args.forget) else "No such item.")
            return 0
        if not present.items:
            print("Nothing kept yet.")
        for it in present.items:
            when = time.strftime("%Y-%m-%d", time.localtime(it.t))
            for m in it.met:
                print(f"{it.id}  {when}  {it.bits:+.1f} bits  \"{m['quote']}\"  ({m['source']})")
            print(f"          expected before: {it.expected}")
        return 0

    if args.cmd == "status":
        world, present = World.load(world_path), Present(present_path)
        print(f"home     {home()}")
        print(f"world    {len(world.passages)} passages")
        print(f"present  {len(present.items)} kept, {present.stored_chars()} characters")
        return 0

    if args.cmd == "ask":
        if not args.model:
            print("Give a model file with --model or WAKE_MODEL (any GGUF).", file=sys.stderr)
            return 2
        from .belief import LlamaBelief
        belief = LlamaBelief(args.model, n_ctx=args.ctx)
        wake = Wake(belief, World.load(world_path), Present(present_path))
        result = wake.ask(args.question)
        if args.json:
            print(json.dumps({
                "question": result.question, "expected": result.expected,
                "answer": result.answer, "surprise_bits": result.surprise_bits,
                "kept": getattr(result.kept, "id", None),
                "spans": [{"text": s.text, "label": s.label,
                           "sources": [result.sources[i]["name"] for i in s.sources]}
                          for s in result.spans],
                "seconds": result.seconds, "cost": result.cost}, indent=1))
        else:
            print(render(result, color=sys.stdout.isatty()))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
