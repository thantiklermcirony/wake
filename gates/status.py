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
    if "status" in bar:                       # three-valued bars (G1 onwards)
        mark = {"PASS": "pass", "FAIL": "FAIL", "UNRESOLVED": "unresolved"}[bar["status"]]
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


def _tao() -> str:
    """TAO is reported in its own section. It is not a gate and has no verdict here."""
    fx = os.path.join("RESULT", "TAO", "fixture.json")
    ho = os.path.join("RESULT", "TAO", "heldout.json")
    if not os.path.exists(fx):
        return ""
    with open(fx, encoding="utf-8") as f:
        fixture = json.load(f)
    out = ["", "## TAO: which observation to make, and when to stop", "",
           "A separate experiment with its own scorer. It is not a gate and has no part in any "
           "gate's verdict. It compares decision rules in a world small enough to work out "
           "exactly; it does not run the language model.", "",
           "Eight-world fixture (S, A, B; Y is A when S is 0, B when S is 1): "
           + ("**shows what it must.**" if fixture["shows_what_it_must"]
              else "**DOES NOT show what it must: " + "; ".join(fixture["differences"]) + "**"),
           "", "| Asked | Best achievable | Exact planning | Most about the target first | "
           "Most surprising first (the current loop) |", "|---|---|---|---|---|"]

    def cell(t):
        extra = (f", {t['false_certificates'] * 8:.2f} false certificates"
                 if t["false_certificates"] > 0 else "")
        return f"{t['valid_coverage'] * 8:.2f} of 8, cost {t['cost']:.2f}{extra}"

    for row in fixture["cases"].values():
        p = row["policies"]
        best = row["best_achievable"]
        out.append(f"| {row['asked']} | {best['valid_coverage'] * 8:g} of 8, cost {best['cost']:g} "
                   f"| {cell(p['exact planning'])} | {cell(p['most about the target first'])} "
                   f"| {cell(p['most surprising first (the current loop)'])} |")
    out += ["", "Each cell is the number of worlds, out of eight, in which the rule gave an answer "
            "that its own looks supported to the required standard. "
            f"Commit {str(fixture.get('commit', ''))[:7]}, {fixture.get('when_utc', '')}."]
    if os.path.exists(ho):
        with open(ho, encoding="utf-8") as f:
            h = json.load(f)
        out += ["", f"Held-out selector trees with unequal costs ({h['questions']} questions on "
                f"{h['instances']} trees drawn from the hash of commit {str(h.get('commit', ''))[:7]}"
                + ("; soundness checks clean" if not h["soundness_violations"]
                   else f"; **{len(h['soundness_violations'])} soundness violations**") + "):", "",
                "| Rule | Supported answer | Share of best | False certificate | Cost |",
                "|---|---|---|---|---|"]
        for name, t in h["all"].items():
            out.append(f"| {name} | {t['valid_coverage']:.3f} | {t['share_of_best_coverage']:.3f} "
                       f"| {t['false_certificates']:.3f} | {t['cost']:.2f} |")
        c = h["standard_changes_first_look"]
        out += ["", f"The required standard changed what exact planning looked at first in "
                f"{c['first_look_differs']} of {c['pairs_where_both_look']} cases. Forecasts and "
                "what would count against them are in `PREREG/TAO.md`."]
    return "\n".join(out) + "\n"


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
        verdict = f"**{r['verdict']}**" if "verdict" in r else (
            "**PASS**" if r.get("pass") else "**FAIL**")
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
                "in the model's own words only). Carrying and change are judged on the facts it "
                "kept by itself, each kind of change on a count fixed before the change; "
                "relevance is judged on every tested fact. A bar with too few cases to score is "
                "unresolved, and so is the gate. The world in G1 is an invented town of simple "
                "sentences; nothing here says how it does on real documents.")
    text = ("\n".join(lines) + "\n\n" + "\n\n".join(notes)).rstrip() + "\n" + _tao()
    with open("STATUS.md", "w", encoding="utf-8") as f:
        f.write(text)
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
