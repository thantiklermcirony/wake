"""Write STATUS.md from what the test machines put in RESULT/.

    python -m gates.status
"""
from __future__ import annotations

import glob
import json
import os



# What has to be read with a result, wherever that result is shown.
READ_WITH = {
    "RESULT/LIFE-6.json": (
        "Read with this result: the room of 2,000 characters counted the sentences this mind kept and not "
        "the questions kept with them, about 2,200 characters more at the end of a town. That was found "
        "while the run was under way and written into the forecast file before any result existed "
        "(`PREREG/LIFE-6.md`, the addition). The bars of honesty are untouched by it. X3, nothing over its "
        "room, passed by a count that left out half of what was held, so \"stays small\" is not shown for "
        "this mind."),
}

def _load(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _latest(pattern):
    paths = [p for p in glob.glob(pattern) if not p.endswith(("_presents.json",))]
    best = None
    for p in paths:
        d = _load(p)
        if d and (best is None or d.get("when_utc", "") > best.get("when_utc", "")):
            best = dict(d, _path=p)
    return best


def _counts(t: dict) -> str:
    return ", ".join(f"{k} ({_counts(v)})" if isinstance(v, dict) else f"{k} {v}"
                     for k, v in t.items())


def _table(tally: dict) -> list:
    lines = ["| part | counts |", "|---|---|"]
    for name, t in tally.items():
        lines.append(f"| {name} | {_counts(t)} |")
    return lines


def main() -> int:
    out = ["# Status", "",
           "Written by the test machines. Nothing here is typed by hand.", "",
           "## The rebuilt loop (Wake 0.1)", ""]
    g0 = _load("RESULT/G0.json")
    if g0 and g0.get("form") == 2:
        b = g0["bars"]
        out += [f"**G0 Runs: {'PASS' if g0['pass'] else 'FAIL'}** "
                f"(commit {g0['commit'][:7]}, {g0['model']}). "
                f"Median {b['B1_speed']['median_seconds']} s per question; numbers exact to "
                f"{b['B2_numbers_exact']['max_gap_nats_per_token']:.1e} nats per token; "
                f"deterministic {b['B3_deterministic']['pass']}; "
                f"keeps its rules {b['B4_keeps_its_rules']['pass']}.", ""]
    else:
        out += ["G0 Runs: not yet run on the rebuilt loop.", ""]
    shown = False
    for title, path in (("seventh frozen run, the one mind with its room counted in full", "RESULT/LIFE-7.json"),
                        ("sixth frozen run, the one mind", "RESULT/LIFE-6.json"),
                        ("fifth frozen run, the mind that points", "RESULT/LIFE-5.json"),
                        ("fourth frozen run", "RESULT/LIFE-4.json"),
                        ("third frozen run", "RESULT/LIFE-3.json"),
                        ("second frozen run", "RESULT/LIFE-2.json"),
                        ("first frozen run", "RESULT/LIFE.json")):
        life = _load(path)
        if not life:
            continue
        if shown:                      # an earlier run: the verdicts only
            gates = "; ".join(f"{g} {v['verdict']}" for g, v in (life.get("gates") or {}).items())
            out += [f"A life in Tarn, {title} (commit {life['commit'][:7]}): "
                    f"**{life.get('verdict')}** ({gates}). Record: `{path}`.", ""]
            if path in READ_WITH:
                out += [READ_WITH[path], ""]
            continue
        shown = True
        out += [f"**A life in Tarn, {title}: {life.get('verdict')}** "
                f"(commit {life['commit'][:7]}, {life['towns']} towns).", ""]
        if path in READ_WITH:
            out += [READ_WITH[path], ""]
        for gate, g in (life.get("gates") or {}).items():
            out += [f"**{gate}: {g['verdict']}**", "", "| bar | result | needs | verdict |",
                    "|---|---|---|---|"]
            for name, bar in g["bars"].items():
                out.append(f"| {name} | {bar['got']} of {bar['of']} | {bar['needs']} | "
                           f"{bar['verdict']} |")
            out.append("")
        out += _table(life["tally"]) + [""]
    if not shown:
        out += ["A life in Tarn (the frozen test): not yet run.", ""]
    any_reads = False
    for title, path in (("second frozen run, the one mind", "RESULT/READS-2.json"),
                        ("first frozen run, the loop that writes with its unit", "RESULT/READS-1.json")):
        reads = _load(path)
        if not reads:
            continue
        any_reads = True
        out += [f"**Real documents, {title} (gate G3 Reads): {reads.get('verdict')}** "
                f"(commit {reads['commit'][:7]}, {reads['parts']} parts, kept-back articles).", ""]
        for gate, g in (reads.get("gates") or {}).items():
            out += ["| bar | result | needs | verdict |", "|---|---|---|---|"]
            for name, bar in g["bars"].items():
                out.append(f"| {name} | {bar['got']} of {bar['of']} | {bar['needs']} | "
                           f"{bar['verdict']} |")
            out.append("")
    if not any_reads:
        out += ["Real documents (gate G3 Reads, the frozen test): not yet run.", ""]
    real = ("Wikipedia paragraphs; half the questions cannot be answered from them. "
            "Practice runs are for finding faults. They are never a gate's result.")
    town = ("Throwaway invented towns. Practice runs are for finding faults. "
            "They are never a gate's result.")
    for title, pattern, about in (
            ("Practice: documents it was not built for (SQuAD 2.0)", "RESULT/practice/DOCS-*.json", real),
            ("Practice: which check has grounds on real text", "RESULT/practice/PARTS-*.json", real),
            ("Practice: how sure is it, where the right reading is known?",
             "RESULT/practice/SURE-*.json", town),
            ("Practice: does what it holds let it expect what it has not met?",
             "RESULT/practice/AHEAD-*.json", town),
            ("Practice: is the answer already on the page, and can it point at it?",
             "RESULT/practice/POINT-*.json", real)):
        docs = [dict(d, _path=p) for p in sorted(glob.glob(pattern)) for d in [_load(p)] if d]
        if not docs:
            continue
        newest = max(d.get("when_utc", "") for d in docs)
        commit = next(d["commit"] for d in docs if d.get("when_utc", "") == newest)
        out += [f"### {title}", "", about, ""]
        for d in docs:
            if d.get("commit") == commit:
                out += [f"`{d['_path']}`, belief: {', '.join(d.get('model') or ['qwen-1.5b'])}", ""]
                out += _table(d["tally"]) + [""]
    d = _latest("RESULT/practice/LIFE-*.json")
    if d:
        out += ["### Practice: a life in Tarn", "",
                f"Latest practice run: `{d['_path']}` ({d['towns']} towns). {town}", ""]
        out += _table(d["tally"]) + [""]
    out += ["## On record: the first loop (Wake 0.0.2, the code at commit `1dfc5b8`)", ""]
    g1 = _load("RESULT/G1.json")
    if g1:
        bars = g1.get("bars", {})
        count = lambda v: sum(1 for b in bars.values() if b.get("status") == v)   # noqa: E731
        out += [f"G1 Carries, first frozen run (commit {g1.get('commit', '')[:7]}): "
                f"**{g1.get('verdict', 'FAIL')}**. {count('FAIL')} bars failed, "
                f"{count('UNRESOLVED')} unresolved, {count('PASS')} passed. "
                "The loop was rebuilt after this; see NOTES.md.", ""]
    hist = "RESULT/G0_history.jsonl"
    if os.path.exists(hist):
        with open(hist, encoding="utf-8") as f:
            runs = [json.loads(x) for x in f if x.strip()]
        old = [r for r in runs if r.get("form") != 2]
        out += [f"G0 Runs on the first loop: {sum(bool(r['pass']) for r in old)} of {len(old)} "
                "runs passed (every run is in `RESULT/G0_history.jsonl`).", ""]
    tao = _load("RESULT/TAO/heldout.json")
    if tao:
        out += ["## TAO (a separate experiment, not a gate)", "",
                "What should decide where to look and when to stop. Its record is in "
                "`RESULT/TAO/` and its forecasts in `PREREG/TAO.md`. It has no part in any "
                "gate's verdict.", ""]
    with open("STATUS.md", "w", encoding="utf-8") as f:
        f.write("\n".join(out).rstrip() + "\n")
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
