"""G0: does the whole loop run, correctly, on an ordinary machine?

    python -m gates.g0_runs --model path/to/model.gguf --out RESULT/G0.json

Bars (second form, frozen in PREREG/G0-2.md for the rebuilt loop):
    B1  median seconds per question <= 60 on a 4-core CPU
    B2  the numbers are exact: forced scoring reproduces what it said, and
        each other thing it might have said, within 0.01 nats per token,
        whether or not its present was already in mind
    B3  deterministic: the same question twice gives the same words and the
        same sureness
    B4  the loop keeps its own rules: no expectation looked first, and the
        present never outgrew its room

Everything about answer quality is reported, not judged here.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import statistics
import sys
import time

from wake import Wake, World, Present

HERE = os.path.dirname(os.path.abspath(__file__))
MAX_SECONDS = 60.0
MAX_GAP = 0.01
ROOM = 1500


def build_world() -> World:
    w = World()
    w.add_folder(os.path.join(HERE, "data", "harrow"))
    return w


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--model-name", default=None)
    ap.add_argument("--out", default="RESULT/G0.json")
    ap.add_argument("--ctx", type=int, default=4096)
    ap.add_argument("--threads", type=int, default=None)
    ap.add_argument("--no-speed-bar", action="store_true",
                    help="skip B1 (for dry runs with the tiny random model)")
    args = ap.parse_args(argv)

    from wake.belief import LlamaBelief
    t0 = time.time()
    belief = LlamaBelief(args.model, n_ctx=args.ctx, n_threads=args.threads)
    load_s = time.time() - t0
    world = build_world()
    with open(os.path.join(HERE, "data", "g0_questions.json"), encoding="utf-8") as f:
        questions = json.load(f)

    # ---- the run: one present carried through the session, as in real use
    present = Present(room=ROOM)
    wake = Wake(belief, world, present)
    rows = []
    for item in questions:
        r = wake.ask(item["q"])
        right = bool(item["gold"]) and any(g.lower() in r.said.lower() for g in item["gold"])
        rows.append({"q": item["q"], "kind": item["kind"], "first": r.first,
                     "first_sure": r.first_sure, "said": r.said, "sure": r.sure,
                     "resolved": r.resolved, "grounds": r.grounds, "source": r.source,
                     "looked": r.looked, "bits": r.bits, "right": right,
                     "events": [e["type"] for e in r.events],
                     "looks_before_expecting": r.looks_before_expecting,
                     "present_size": r.present_size, "seconds": round(r.seconds, 2)})
        print(f"[{r.seconds:6.1f}s] {item['kind']:12s} {'said' if r.resolved else 'cant'} "
              f"{r.sure:.2f} looks={len(r.looked)} {r.first!r}->{r.said!r} :: {item['q']}",
              flush=True)

    # ---- B2: what it said, and what else it might have said, must score exactly;
    #      and the same whether its present was in mind already or read afresh
    gaps, moved = [], []
    for item in questions[:3]:
        m = wake.view(item["q"])
        kept = belief.expect(m, wake.words)
        gaps.append(abs(belief.score(m, kept.tokens) - kept.logprob) / max(len(kept.tokens), 1))
        for tokens, lp in list(belief.forks):
            gaps.append(abs(belief.score(m, tokens) - lp) / max(len(tokens), 1))
        belief._mind = None                              # make it read its present afresh
        fresh = belief.expect(m, wake.words)
        moved.append(max(abs(fresh.logprob - kept.logprob), abs(fresh.p - kept.p),
                         float(fresh.others != kept.others)))

    # ---- B3: the same question twice, an empty present each time
    first = Wake(belief, world, Present()).ask(questions[0]["q"])
    again = Wake(belief, world, Present()).ask(questions[0]["q"])
    deterministic = ((first.first, first.said, first.sure, first.bits)
                     == (again.first, again.said, again.sure, again.bits))

    secs = [row["seconds"] for row in rows]
    by = lambda kind: [row for row in rows if row["kind"] == kind]          # noqa: E731
    bars = {
        "B1_speed": {"median_seconds": round(statistics.median(secs), 2),
                     "max_seconds": round(max(secs), 2), "bar": MAX_SECONDS,
                     "pass": args.no_speed_bar or statistics.median(secs) <= MAX_SECONDS,
                     "skipped": bool(args.no_speed_bar)},
        "B2_numbers_exact": {"max_gap_nats_per_token": max(gaps), "scored": len(gaps),
                             "moved_when_read_afresh": max(moved), "bar": MAX_GAP,
                             "pass": max(gaps) <= MAX_GAP and max(moved) == 0.0},
        "B3_deterministic": {"pass": bool(deterministic)},
        "B4_keeps_its_rules": {
            "looked_before_expecting": sum(row["looks_before_expecting"] != 0 for row in rows),
            "largest_present": max(row["present_size"] for row in rows), "room": ROOM,
            "pass": all(row["looks_before_expecting"] == 0 and row["present_size"] <= ROOM
                        for row in rows)},
    }
    cost = belief.cost()
    report = {
        "answerable": len(by("answerable")),
        "answerable_said_right": sum(r["resolved"] and r["right"] for r in by("answerable")),
        "answerable_said_wrong": sum(r["resolved"] and not r["right"] for r in by("answerable")),
        "unanswerable": len(by("unanswerable")),
        "unanswerable_could_not_tell": sum(not r["resolved"] for r in by("unanswerable")),
        "outside": len(by("outside")),
        "outside_said_without_looking": sum(r["resolved"] and not r["looked"]
                                            for r in by("outside")),
        "held_at_the_end": len(present.lines),
        "pages_read": sum(len(r["looked"]) for r in rows),
    }
    result = {
        "gate": "G0", "form": 2, "loop": "0.1",
        "pass": all(b["pass"] for b in bars.values()),
        "bars": bars, "report_only": report,
        "model": args.model_name or os.path.basename(args.model),
        "model_bytes": os.path.getsize(args.model),
        "load_seconds": round(load_s, 2), "cost": cost,
        "tokens_per_second": round((cost["tokens_in"] + cost["tokens_out"])
                                   / max(cost["seconds"], 1e-9), 1),
        "machine": {"cpus": os.cpu_count(), "platform": platform.platform(),
                    "python": platform.python_version()},
        "commit": os.environ.get("GITHUB_SHA", ""),
        "when_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "rows": rows,
    }
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1, ensure_ascii=False)
    if os.path.basename(args.out) == "G0.json":
        with open(os.path.join(os.path.dirname(args.out) or ".", "G0_history.jsonl"), "a",
                  encoding="utf-8") as f:
            f.write(json.dumps({
                "when_utc": result["when_utc"], "commit": result["commit"][:7],
                "model": result["model"], "form": 2, "pass": result["pass"],
                "median_seconds": bars["B1_speed"]["median_seconds"],
                "gap_nats_per_token": bars["B2_numbers_exact"]["max_gap_nats_per_token"],
                "deterministic": bars["B3_deterministic"]["pass"],
                "keeps_its_rules": bars["B4_keeps_its_rules"]["pass"], **report}) + "\n")

    verdict = lambda b: "PASS" if b["pass"] else "FAIL"                      # noqa: E731
    lines = [f"## G0 {'PASS' if result['pass'] else 'FAIL'} — {result['model']}", "",
             "| Bar | Result | Verdict |", "|---|---|---|",
             f"| B1 median seconds per question (<= {MAX_SECONDS:.0f}) | "
             f"{bars['B1_speed']['median_seconds']} (max {bars['B1_speed']['max_seconds']}) | "
             f"{'skipped' if args.no_speed_bar else verdict(bars['B1_speed'])} |",
             f"| B2 numbers exact ({len(gaps)} scored, <= {MAX_GAP} nats/token) | "
             f"{max(gaps):.2e}; moved when read afresh {max(moved):.1e} | "
             f"{verdict(bars['B2_numbers_exact'])} |",
             f"| B3 deterministic | | {verdict(bars['B3_deterministic'])} |",
             f"| B4 never looked first; present within its room | largest "
             f"{bars['B4_keeps_its_rules']['largest_present']} of {ROOM} | "
             f"{verdict(bars['B4_keeps_its_rules'])} |", "",
             "Reported, not judged: " + ", ".join(f"{k} {v}" for k, v in report.items())
             + f"; {result['tokens_per_second']} tokens/s on {os.cpu_count()} CPUs; "
             f"{cost['reads_saved']} tokens it did not have to read again.", ""]
    text = "\n".join(lines)
    print(text)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(text + "\n")
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
