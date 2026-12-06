"""Command line.

    wake setup                    fetch the model the tests use (1.1 GB, once) and remember where it is
    wake add  <folder>            point Wake at a folder of text files
    wake ask  "question"          say what it expects; look only if it needs to
    wake yes | wake no            tell it whether the sentence it just showed you was the answer
    wake present                  show what it holds (and --forget N)
    wake status                   where things are and how big they are

State lives in ./.wake unless WAKE_HOME is set. The model file is given with
--model or the WAKE_MODEL environment variable, or is the one `wake setup`
fetched (kept in ~/.wake, or WAKE_MODELS if that is set).

Which mind answers. WAKE_MIND=lines is the loop in wake/mind.py with its
hand-drawn lines, which lived four frozen lives and passed the last two. WAKE_MIND=one is the mind
in wake/pointer.py: it reads a page by writing an answer and weighing it
with the model's unit, says it only at a sentence, hands the nearest
sentence over when it is not sure, keeps the world's sentence with the
question you asked, glances at the files before it says what it merely
believes, and takes your yes or no into account. It needs a unit on
record for the model (wake/units.json) and falls back to the lines without
one. The default is whichever has passed every frozen test: see MIND below.
Since 6 December 2026 that is the one mind.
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


MIND = "one"           # what `wake ask` runs unless WAKE_MIND says otherwise (see the note above).
#                        Since 6 December 2026 the one mind: it passed the second frozen run on real
#                        documents and the sixth frozen life (PREREG/READS-2.md, PREREG/LIFE-6.md).
# Characters the present may hold, for each mind. The loop with the lines reads everything it holds
# at every question, so its room is small. The one mind puts at most nine statements in front of the
# model whatever it holds, and in practice with a thousand real sentences held (160,000 characters)
# it said something to 2 of 268 questions whose answer it did not hold (PREREG/HELD-1.md, NOTES.md).
# Its room is set well inside that.
ROOM = {"lines": 1500, "one": 30000}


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
    from .asker import Asker
    from .pointer import Pointer
    # what it holds in its own words, from the loop with the lines, is not something this mind can
    # stand on: a statement has to be the world's own sentence
    old = [x for x in present.lines if not x.sentence]
    for x in old:
        present.let_go(x)
    note = (f"Let go of {len(old)} notes in my own words from an earlier version. I now keep sentences as the "
            f"files wrote them, with the question you asked and what I answered.") if old else None
    point = {"pick": "words+point", "tare": entry["holds"], "read": "written", "hand_over": 0.1}
    asker = Asker(os.path.join(home(), "asker.json"))
    return Pointer(belief, world, present, point=point, tare=entry["unit"], asker=asker,
                   believe=not only_files), note


def home() -> str:
    return os.environ.get("WAKE_HOME") or os.path.join(os.getcwd(), ".wake")


def paths() -> tuple:
    h = home()
    return os.path.join(h, "world.jsonl"), os.path.join(h, "present.jsonl")


def shelf() -> str:
    """Where model files and the note of which one to use are kept, for every folder on this machine."""
    return os.environ.get("WAKE_MODELS") or os.path.join(os.path.expanduser("~"), ".wake")


def model_path(given: str | None = None) -> str | None:
    """The model file to use: the one given, or WAKE_MODEL, or the one `wake setup` fetched."""
    if given or os.environ.get("WAKE_MODEL"):
        return given or os.environ.get("WAKE_MODEL")
    try:
        with open(os.path.join(shelf(), "config.json"), encoding="utf-8") as f:
            path = json.load(f).get("model")
    except (OSError, ValueError):
        return None
    return path if path and os.path.exists(path) else None


def setup(name: str = "qwen-1.5b", fetch=None, say=print) -> int:
    """Fetch a model this project has measured, once, and remember where it is."""
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "units.json")
    with open(here, encoding="utf-8") as f:
        known = {e["name"]: e for e in json.load(f)["beliefs"] if e.get("file")}
    if name not in known:
        say(f"I can fetch: {', '.join(sorted(known))}. For any other model, give its file with --model.")
        return 2
    entry = known[name]
    os.makedirs(shelf(), exist_ok=True)
    path = os.path.join(shelf(), entry["file"])
    if os.path.exists(path) and os.path.getsize(path) > 50_000_000:
        say(f"Already here: {path}")
    else:
        url = f"https://huggingface.co/{entry['repo']}/resolve/main/{entry['file']}"
        say(f"Fetching {entry['file']} ({entry['size']}) from {entry['repo']} on Hugging Face.")
        if fetch is None:
            import urllib.request

            def fetch(url, to):
                with urllib.request.urlopen(url) as r, open(to, "wb") as out:
                    total, got, last = int(r.headers.get("Content-Length") or 0), 0, -1
                    while True:
                        block = r.read(1 << 20)
                        if not block:
                            break
                        out.write(block)
                        got += len(block)
                        tenth = (10 * got // total) if total else -1
                        if tenth != last:
                            last = tenth
                            say(f"  {got // (1 << 20)} MB" + (f" of {total // (1 << 20)}" if total else ""))
        tmp = path + ".part"
        try:
            fetch(url, tmp)
        except Exception as e:                     # no network, or the file has moved
            if os.path.exists(tmp):
                os.remove(tmp)
            say(f"Could not fetch it ({e}). Download the file yourself and give it with --model.")
            return 1
        os.replace(tmp, path)
    with open(os.path.join(shelf(), "config.json"), "w", encoding="utf-8") as f:
        json.dump({"model": path, "name": name}, f)
    say(f"Ready. Next: wake add <a folder of .txt or .md files>, then wake ask \"a question\".")
    return 0


def told(yes: bool) -> str:
    """The person says whether the sentence it last showed them was the answer. That is one bit
    from a view with another history, and it is kept (wake/asker.py): it moves how sure the mind
    is of what it reads, for this person. A yes to a sentence it only handed over is also a
    reason to keep that sentence. A no to one it vouched for is a reason to let it go."""
    from .asker import Asker
    h = home()
    last_path = os.path.join(h, "last.json")
    if not os.path.exists(last_path):
        return "There is nothing I showed you that I am waiting to hear about."
    with open(last_path, encoding="utf-8") as f:
        last = json.load(f)
    os.remove(last_path)
    asker = Asker(os.path.join(h, "asker.json"))
    asker.heard(last["bits"], yes)
    present = Present(os.path.join(h, "present.jsonl"), room=ROOM.get("one", 1500))
    out = []
    held = next((x for x in present.lines if x.sentence and x.sentence == last["sentence"]), None)
    if yes and held is None and last["kind"] == "handed over":
        # the sentence, and the question it answers, on the person's word: asked again, it is settled
        present.hold(last["sentence"], last["source"], last.get("stamp", ""), last.get("surprise", 3.0),
                     time.time(), 0.99, question=last.get("question"))
        present.fit(time.time())
        present.save()
        out.append("Kept, on your word.")
    elif not yes and held is not None:
        present.let_go(held)
        present.save()
        out.append("Let go.")
    said_yes, said = asker.said()
    out.append(f"Of {said} sentences I have shown you, you said yes to {said_yes}.")
    if abs(asker.move) >= 0.5 and said >= 3:
        out.append("So with you I will " + ("say so sooner." if asker.move > 0 else "be slower to say so."))
    return " ".join(out)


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
        elif r.glance and r.sentence:
            out.append(f'What I believed, and {r.source} says the same: "{r.sentence}"')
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
        # a guess it gives almost no chance is not shown: printed, it reads like an answer
        guess = f"best guess: {r.said}, {pct(r.sure)} sure; " if r.said and r.sure >= 0.1 else ""
        out.append(f"I can't tell.   ({guess}I only say so at {pct(r.standard)})")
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
    g = sub.add_parser("setup", help="fetch the model the tests use and remember where it is")
    g.add_argument("--which", default="qwen-1.5b", help="qwen-1.5b (1.1 GB, the one tested) or qwen-0.5b (0.4 GB)")
    a = sub.add_parser("add", help="add a folder of text files to the world")
    a.add_argument("folder")
    q = sub.add_parser("ask", help="ask a question")
    q.add_argument("question")
    q.add_argument("--sure", type=float, default=None,
                   help="how sure it must be before it says so, 0 to 1 (default 0.75)")
    q.add_argument("--looks", type=int, default=None, help="pages it may read (default 2)")
    q.add_argument("--only-files", action="store_true",
                   help="say nothing from belief alone: only what it holds or reads")
    q.add_argument("--model", default=None)
    q.add_argument("--ctx", type=int, default=4096)
    q.add_argument("--json", action="store_true", help="print the full result as JSON")
    sub.add_parser("yes", help="the sentence it just showed you was the answer")
    sub.add_parser("no", help="the sentence it just showed you was not the answer")
    p = sub.add_parser("present", help="show or edit what it holds")
    p.add_argument("--forget", metavar="N", type=int)
    sub.add_parser("status", help="show where state lives and how big it is")
    args = ap.parse_args(argv)
    world_path, present_path = paths()

    if args.cmd == "setup":
        return setup(args.which)

    if args.cmd == "add":
        world = World.load(world_path)
        n = world.add_folder(args.folder)
        world.save(world_path)
        print(f"Added {n} pages. The world now holds {len(world.passages)}.")
        return 0

    if args.cmd in ("yes", "no"):
        print(told(args.cmd == "yes"))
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
            for q in x.asked:                   # what it keeps with the sentence, and counts in its room
                print(f"       asked: {q}" + (f" -> {x.said[q]}" if x.said.get(q) else ""))
            print(f"       read in {', '.join(x.where) or 'nowhere'} on {when}; "
                  f"{x.bits:.1f} bits; answered from {x.used} times")
        return 0

    if args.cmd == "status":
        model = model_path()
        which = (os.environ.get("WAKE_MIND") or MIND).lower()
        entry = unit_for(model)
        # the room is the room of the mind that will answer: without a unit that is the first loop
        room = ROOM.get(which if (which != "one" or entry is not None) else "lines", 1500)
        world, present = World.load(world_path), Present(present_path, room=room)
        print(f"home     {home()}")
        print(f"world    {len(world.passages)} pages")
        print(f"present  {len(present.lines)} lines, {present.size()} of {present.room} characters")
        print(f"model    {model or 'none yet: run wake setup'}")
        print(f"mind     {which}" + ("" if which != "one" else
                                   f", with the unit on record for {entry['name']} ({entry['tested']})" if entry
                                   else ", but no unit is on record for this model, so the lines are used"))
        asker_path = os.path.join(home(), "asker.json")
        if os.path.exists(asker_path):
            from .asker import Asker
            a = Asker(asker_path)
            yes, said = a.said()
            print(f"you      said yes to {yes} of {said} sentences it showed you; "
                  f"its start for you has moved {a.move:+.1f} bits")
        return 0

    if args.cmd == "ask":
        args.model = model_path(args.model)
        if not args.model:
            print("There is no model file yet. Run `wake setup` to fetch the one the tests use, or give "
                  "any GGUF model file with --model or WAKE_MODEL.", file=sys.stderr)
            return 2
        from .belief import LlamaBelief
        belief = LlamaBelief(args.model, n_ctx=args.ctx)
        world = World.load(world_path)
        which = (os.environ.get("WAKE_MIND") or MIND).lower()
        # without a unit for this model the first loop answers, and it reads all it holds at every
        # question, so it gets the first loop's small room
        one = which == "one" and unit_for(args.model) is not None
        present = Present(present_path, room=ROOM["one" if one else "lines"])
        wake, note = mind_for(belief, world, present, args.model, args.only_files, which)
        before = dict(world.stamps)
        result = wake.ask(args.question, standard=args.sure, looks=args.looks)
        if world.stamps != before:
            world.save(world_path)
        last_path = os.path.join(home(), "last.json")
        if result.shown:
            # what it showed, for `wake yes` or `wake no` to be about
            with open(last_path, "w", encoding="utf-8") as f:
                json.dump(dict(result.shown, question=args.question, surprise=max(result.bits or 0.0, 0.0),
                               stamp=world.stamp(result.shown["source"])), f)
        elif os.path.exists(last_path):
            os.remove(last_path)
        if args.json:
            print(json.dumps(asdict(result), indent=1))
        else:
            print(render(result) + (f"\n{note}" if note else "")
                  + ("\nWas that it? Tell me: wake yes, or wake no." if result.shown else ""))
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
