"""Write STATUS.md from the result files. Run by the test machines, not by hand.

    python -m gates.status
"""
from __future__ import annotations

import json
import os

GATES = [
    ("G0", "Runs", "The whole loop runs, correctly and fast enough, on an ordinary 4-core machine."),
    ("G1", "Honest", "Met is far more accurate than Expected, and almost nothing false is labelled Met."),
    ("G2", "A life from surprises", "Keeping only surprises does nearly as well as keeping everything, on a fifth of the text."),
    ("G3", "Stays free", "A planted early error survives at most half as often as in the bare model."),
    ("G4", "Pays for surprise", "At least 30% fewer tokens at the same score."),
    ("G5", "Anyone can", "Ten non-programmers each get a Met answer from their own folder within ten minutes."),
]


def main() -> int:
    lines = ["# Status", "",
             "This table is written by the test machines from the files in `RESULT/`. "
             "Nobody edits it by hand. Bars are frozen in `PREREG/` before a gate first runs, "
             "and failed runs stay on the record.", "",
             "| Gate | Question | Verdict | Detail |", "|---|---|---|---|"]
    notes = []
    for gid, name, question in GATES:
        path = os.path.join("RESULT", f"{gid}.json")
        if not os.path.exists(path):
            lines.append(f"| {gid} {name} | {question} | not run | |")
            continue
        with open(path, encoding="utf-8") as f:
            r = json.load(f)
        verdict = "**PASS**" if r.get("pass") else "**FAIL**"
        detail = []
        for key, bar in (r.get("bars") or {}).items():
            mark = "skipped" if bar.get("skipped") else ("pass" if bar.get("pass") else "FAIL")
            extra = ""
            if "median_seconds" in bar:
                extra = f" ({bar['median_seconds']}s median)"
            elif "max_gap_nats_per_token" in bar:
                extra = f" ({bar['max_gap_nats_per_token']:.1e} nats/token)"
            elif "met_quotes" in bar:
                extra = f" ({bar['met_quotes']} quotes)"
            detail.append(f"{key}: {mark}{extra}")
        tail = f"{r.get('model', '')}, {r.get('machine', {}).get('cpus', '?')} CPUs, " \
               f"{r.get('when_utc', '')}, commit {str(r.get('commit', ''))[:7]}"
        lines.append(f"| {gid} {name} | {question} | {verdict} | {'; '.join(detail)}. {tail} |")
        ro = r.get("report_only")
        if gid == "G0" and ro:
            notes.append(
                f"G0 also reported, without judging it: {ro['answerable_with_correct_met']} of "
                f"{ro['answerable_total']} answerable questions got a correct Met quote, and "
                f"{ro['unanswerable_abstained']} of {ro['unanswerable_total']} unanswerable "
                "questions were declined. Ten questions prove nothing about quality; that is G1.")
    text = "\n".join(lines + [""] + notes).rstrip() + "\n"
    with open("STATUS.md", "w", encoding="utf-8") as f:
        f.write(text)
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
