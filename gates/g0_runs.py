"""G0: does the whole loop run, correctly, on an ordinary machine?

    python -m gates.g0_runs --model path/to/model.gguf --out RESULT/G0.json

Bars (frozen in PREREG/G0.md before the first real run):
    B1  median seconds per question <= 60 on a 4-core CPU
    B2  scoring is exact: forced scoring of a generated answer reproduces its
        log-probability within 0.01 nats per token
    B3  deterministic: the same question twice gives the same words
    B4  label integrity: every Met quote is in its named source, word for word

Everything about answer quality is reported, not judged here. Quality is G1.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import statistics
import sys
import time

from wake import Wake, World, Present, MET, KEPT, EXPECTED, ABSTAIN, GLUE
from wake.loop import _messages, TAIL_SHORT

HERE = os.path.dirname(os.path.abspath(__file__))
MAX_SECONDS = 60.0
MAX_GAP = 0.01


def _bare(text: str) -> str:
    """Letters, digits and single spaces only: an independent test of 'word for word'."""
    return " ".join("".join(c if c.isalnum() else " " for c in text.lower()).split())


def build_world() -> World:
    w = World()
    w.add_folder(os.path.join(HERE, "data", "harrow"))
    return w


def _history_line(path: str, r: dict) -> None:
    b = r["bars"]
    line = {"when_utc": r["when_utc"], "commit": r["commit"][:7], "model": r["model"],
            "pass": r["pass"], "median_seconds": b["B1_speed"]["median_seconds"],
            "gap_nats_per_token": b["B2_scoring_exact"]["max_gap_nats_per_token"],
            "deterministic": b["B3_deterministic"]["pass"],
            "met_quotes": b["B4_label_integrity"]["met_quotes"],
            "label_integrity": b["B4_label_integrity"]["pass"], **r["report_only"]}
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(line) + "\n")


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

    # ---- the run: one present shared across the session, as in real use
    present = Present(keep_bits=3.0)
    wake = Wake(belief, world, present)
    rows = []
    for item in questions:
        r = wake.ask(item["q"])
        met = [(s.quote, r.sources[s.sources[0]]["name"], r.sources[s.sources[0]]["text"])
               for s in r.spans if s.label == MET]
        # B4: independent check, plain substring on normalised text
        intact = all(_bare(q) in _bare(text) for q, _, text in met)
        labels = [s.label for s in r.spans if s.label != GLUE]
        gold_hit = bool(item["gold"]) and any(
            g.lower() in q.lower() for g in item["gold"] for q, _, _ in met)
        rows.append({
            "q": item["q"], "kind": item["kind"], "expected": r.expected,
            "answer": r.answer, "labels": labels,
            "met": [{"quote": q, "source": n} for q, n, _ in met],
            "met_intact": intact, "met_contains_gold": gold_hit,
            "abstained": ABSTAIN in labels and MET not in labels,
            "surprise_bits": r.surprise_bits, "kept": getattr(r.kept, "id", None),
            "seconds": round(r.seconds, 2),
        })
        print(f"[{r.seconds:6.1f}s] {item['kind']:12s} bits={r.surprise_bits} "
              f"labels={labels} :: {item['q']}", flush=True)

    # ---- B2: generation and forced scoring must agree
    gaps = []
    for item in questions[:3]:
        m = _messages(item["q"], "", TAIL_SHORT)
        g = belief.generate(m, max_tokens=32)
        s = belief.score(m, g)
        gaps.append(abs(s - g.logprob) / max(g.n, 1))

    # ---- report only: how much do the numbers depend on how the context was read?
    import numpy as np
    toks = belief.prompt_tokens(_messages(questions[0]["q"], "", TAIL_SHORT))
    once = belief._read(toks)
    twice = belief._read(toks)
    stepped = belief._read(toks[:1])
    for t in toks[1:]:
        stepped = belief._step(t)
    tail_alone = belief._read(toks[:-1])
    tail_alone = belief._step(toks[-1])
    diagnostics = {
        "same_read_twice_max_logit_diff": float(np.abs(once - twice).max()),
        "one_batch_vs_token_by_token_max_logit_diff": float(np.abs(once - stepped).max()),
        "one_batch_vs_last_token_alone_max_logit_diff": float(np.abs(once - tail_alone).max()),
    }
    print("diagnostics", diagnostics, flush=True)

    # ---- B3: the same question twice, fresh present each time
    first = Wake(belief, world, Present()).ask(questions[0]["q"])
    again = Wake(belief, world, Present()).ask(questions[0]["q"])
    deterministic = (first.expected == again.expected and first.answer == again.answer)

    secs = [row["seconds"] for row in rows]
    answerable = [row for row in rows if row["kind"] == "answerable"]
    unanswerable = [row for row in rows if row["kind"] == "unanswerable"]
    bars = {
        "B1_speed": {"median_seconds": round(statistics.median(secs), 2),
                     "max_seconds": round(max(secs), 2), "bar": MAX_SECONDS,
                     "pass": args.no_speed_bar or statistics.median(secs) <= MAX_SECONDS,
                     "skipped": bool(args.no_speed_bar)},
        "B2_scoring_exact": {"max_gap_nats_per_token": max(gaps), "bar": MAX_GAP,
                             "pass": max(gaps) <= MAX_GAP},
        "B3_deterministic": {"pass": bool(deterministic)},
        "B4_label_integrity": {"met_quotes": sum(len(row["met"]) for row in rows),
                               "pass": all(row["met_intact"] for row in rows)},
    }
    cost = belief.cost()
    result = {
        "gate": "G0",
        "pass": all(b["pass"] for b in bars.values()),
        "bars": bars,
        "diagnostics": diagnostics,
        "report_only": {
            "answerable_with_correct_met": sum(row["met_contains_gold"] for row in answerable),
            "answerable_total": len(answerable),
            "unanswerable_abstained": sum(row["abstained"] for row in unanswerable),
            "unanswerable_total": len(unanswerable),
            "kept_in_present": len(present.items),
        },
        "model": args.model_name or os.path.basename(args.model),
        "model_bytes": os.path.getsize(args.model),
        "load_seconds": round(load_s, 2),
        "cost": cost,
        "tokens_per_second": round((cost["tokens_in"] + cost["tokens_out"])
                                   / max(cost["seconds"], 1e-9), 1),
        "machine": {"cpus": os.cpu_count(), "platform": platform.platform(),
                    "python": platform.python_version()},
        "commit": os.environ.get("GITHUB_SHA", ""),
        "when_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "rows": rows,
    }
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    history = os.path.join(os.path.dirname(args.out) or ".", "G0_history.jsonl")
    keep_history = os.path.basename(args.out) == "G0.json"
    if keep_history and os.path.exists(args.out) and not os.path.exists(history):
        with open(args.out, encoding="utf-8") as f:      # the earlier run is not lost
            _history_line(history, json.load(f))
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1, ensure_ascii=False)
    if keep_history:
        _history_line(history, result)

    lines = [f"## G0 {'PASS' if result['pass'] else 'FAIL'} — {result['model']}", "",
             "| Bar | Result | Verdict |", "|---|---|---|",
             f"| B1 median seconds per question (<= {MAX_SECONDS:.0f}) | "
             f"{bars['B1_speed']['median_seconds']} (max {bars['B1_speed']['max_seconds']}) | "
             f"{'skipped' if args.no_speed_bar else ('PASS' if bars['B1_speed']['pass'] else 'FAIL')} |",
             f"| B2 scoring exact (<= {MAX_GAP} nats/token) | "
             f"{bars['B2_scoring_exact']['max_gap_nats_per_token']:.2e} | "
             f"{'PASS' if bars['B2_scoring_exact']['pass'] else 'FAIL'} |",
             f"| B3 deterministic | | {'PASS' if deterministic else 'FAIL'} |",
             f"| B4 every Met quote is in its source ({bars['B4_label_integrity']['met_quotes']} quotes) | | "
             f"{'PASS' if bars['B4_label_integrity']['pass'] else 'FAIL'} |", "",
             "Reported, not judged (quality is G1): "
             f"{result['report_only']['answerable_with_correct_met']} of "
             f"{len(answerable)} answerable questions got a correct Met quote; "
             f"{result['report_only']['unanswerable_abstained']} of {len(unanswerable)} "
             f"unanswerable questions were declined; "
             f"{result['tokens_per_second']} tokens/s on {os.cpu_count()} CPUs.", "",
             "Largest difference in the model's raw scores when the same context is read "
             f"twice the same way: {diagnostics['same_read_twice_max_logit_diff']:.2e}; "
             "in one batch versus token by token: "
             f"{diagnostics['one_batch_vs_token_by_token_max_logit_diff']:.2e}.", ""]
    text = "\n".join(lines)
    print(text)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(text + "\n")
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
