"""Write STATUS.md from the result files. Run by the test machines, not by hand.

    python -m gates.status
"""
from __future__ import annotations

import json
import os

GATES = [
    ("G0", "Runs", "The whole loop runs, correctly and fast enough, on an ordinary 4-core machine."),
    ("G1", "Carries", "What it keeps changes what it expects: surprise is paid once, a kept fact stands without the world, and a withdrawn one is let go."),
    ("G2", "Honest", "Met is far more accurate than Expected, and almost nothing false is labelled Met."),
    ("G3", "A life from surprises", "Keeping only surprises does nearly as well as keeping everything, on a fifth of the text."),
    ("G4", "Stays free", "A planted early error survives at most half as often as in the bare model."),
    ("G5", "Pays for surprise", "At least 30% fewer tokens at the same score."),
    ("G6", "Anyone can", "Ten non-programmers each get a Met answer from their own folder within ten minutes."),
]


def _detail(key: str, bar: dict) -> str:
    if not bar.get("judged", True):
        mark = "reported only"
    else:
        mark = "skipped" if bar.get("skipped") else ("pass" if bar.get("pass") else "FAIL")
    extra = ""
    if "median_seconds" in bar:
        extra = f" ({bar['median_seconds']}s median)"
    elif "max_gap_nats_per_token" in bar:
        extra = f" ({bar['max_gap_nats_per_token']:.1e} nats/token)"
    elif "met_quotes" in bar:
        extra = f" ({bar['met_quotes']} quotes)"
    elif "hits" in bar:
        extra = f" ({bar['hits']} of {bar['n']})"
    elif "second_median_bits" in bar:
        extra = f" ({bar['second_median_bits']} bits after {bar['first_median_bits']})"
    return f"{key}: {mark}{extra}"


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
        if r.get("assessable") is False:
            verdict = "**CANNOT BE JUDGED**"
        detail = [_detail(key, bar) for key, bar in (r.get("bars") or {}).items()]
        tail = f"{r.get('model', '')}, {r.get('machine', {}).get('cpus', '?')} CPUs, " \
               f"{r.get('when_utc', '')}, commit {str(r.get('commit', ''))[:7]}"
        lines.append(f"| {gid} {name} | {question} | {verdict} | {'; '.join(detail)}. {tail} |")
        ro = r.get("report_only")
        if gid == "G0" and ro:
            notes.append(
                f"G0 also reported, without judging it: {ro['answerable_with_correct_met']} of "
                f"{ro['answerable_total']} answerable questions got a correct Met quote, and "
                f"{ro['unanswerable_abstained']} of {ro['unanswerable_total']} unanswerable "
                "questions were declined. Ten questions prove nothing about quality; that is G2.")
        if gid == "G1" and ro:
            fm = ro["first_meeting"]
            notes.append(
                f"G1 also reported, without judging it: {ro['kept_at_first_meeting']} of "
                f"{ro['facts']} facts were kept at the first meeting "
                f"({fm['met_sentence_with_answer']} answers showed the right sentence, "
                f"{fm['declined']} were wrongly declined, {fm['answered_in_own_words_only']} were "
                "in the model's own words only). The bars are judged on the facts it kept by "
                "itself. The world in G1 is an invented town of simple sentences; nothing here "
                "says how it does on real documents.")
    text = ("\n".join(lines) + "\n\n" + "\n\n".join(notes)).rstrip() + "\n"
    with open("STATUS.md", "w", encoding="utf-8") as f:
        f.write(text)
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
