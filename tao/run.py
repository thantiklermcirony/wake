"""Run TAO and write its results. TAO is scored apart from every gate.

    python -m tao.run fixture --out RESULT/TAO/fixture.json
    python -m tao.run heldout --seed SEED --out RESULT/TAO/heldout.json

`fixture` exhausts the eight-world case and fails loudly if it does not
show what it must. `heldout` compares the same rules on selector trees and
costs drawn from the seed.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

from . import fixture, heldout
from . import policies as P
from .score import tally, FIELDS

HELDOUT_RULES = {
    "exact planning": P.exact,
    "plan two looks ahead": P.lookahead(2),
    "plan one look ahead": P.lookahead(1),
    "most about the target first": P.relevance_greedy,
    "follow the target's structure": P.tree_walk,
    "selector first (habit)": P.selector_first,
    "most surprising first (the current loop)": P.surprise_first,
    "most surprising first, reported honestly": P.surprise_first_honest,
    "displayed order": P.display_order,
    "random order": P.random_order("tao"),
}
HONEST = [n for n in HELDOUT_RULES if n != "most surprising first (the current loop)"]
TOL = 1e-9


def run_heldout(seed: str, n_instances: int = 30) -> dict:
    qs = heldout.questions(seed, n_instances)
    per_question = []
    for q in qs:
        P.reset()
        best = [P.optimum(c) for c in q["shown"]]
        firsts = []
        for c, roles in zip(q["shown"], q["roles"]):
            f = P.first_look(c)
            firsts.append(None if f is None else roles[f])
        row = {k: q[k] for k in ("instance", "kind", "standard", "budget", "bits", "tree_bits")}
        row["best_coverage"] = sum(b[0] for b in best) / len(best)
        row["best_cost"] = sum(b[1] for b in best) / len(best)
        row["first_look"] = firsts[0]
        row["policies"] = {name: tally(rule, q["shown"]) for name, rule in HELDOUT_RULES.items()}
        per_question.append(row)

    def summarise(rows) -> dict:
        out = {}
        for name in HELDOUT_RULES:
            t = dict.fromkeys(FIELDS, 0.0)
            for r in rows:
                for f in FIELDS:
                    t[f] += r["policies"][name][f] / len(rows)
            reachable = [r for r in rows if r["best_coverage"] > TOL]
            out[name] = {
                **{f: round(t[f], 6) for f in FIELDS},
                "accuracy_when_answered": (round(t["correct"] / t["answered"], 6)
                                           if t["answered"] > 0 else None),
                "best_coverage": round(sum(r["best_coverage"] for r in rows) / len(rows), 6),
                "best_cost": round(sum(r["best_cost"] for r in rows) / len(rows), 6),
                "share_of_best_coverage": round(
                    t["valid_coverage"] / (sum(r["best_coverage"] for r in rows) / len(rows)), 6)
                if any(r["best_coverage"] > TOL for r in rows) else None,
                "questions": len(rows),
                "questions_below_best": sum(
                    1 for r in reachable
                    if r["policies"][name]["valid_coverage"] < r["best_coverage"] - 1e-6),
                "questions_where_an_answer_was_reachable": len(reachable),
                "questions_with_a_false_certificate": sum(
                    1 for r in rows if r["policies"][name]["false_certificates"] > TOL),
                "questions_with_cost_above_best_at_equal_coverage": sum(
                    1 for r in rows
                    if abs(r["policies"][name]["valid_coverage"] - r["best_coverage"]) <= 1e-6
                    and r["policies"][name]["cost"] > r["best_cost"] + 1e-6),
            }
        return out

    # does the required standard change what exact planning looks at first?
    first = {}
    for r in per_question:
        first.setdefault((r["instance"], r["kind"], r["budget"]), {})[r["standard"]] = r["first_look"]
    both = [v for v in first.values() if v.get(0.75) is not None and v.get(1.0) is not None]
    differs = sum(1 for v in both if v[0.75] != v[1.0])
    stops = sum(1 for v in first.values() if v.get(0.75) is not None and v.get(1.0) is None)

    soundness = []
    for r in per_question:
        for name in HONEST:
            t = r["policies"][name]
            for f in ("false_certificates", "unwarranted_abstentions", "confidence_misreports",
                      "over_budget"):
                if t[f] > TOL:
                    soundness.append(f"{r['instance']}/{r['kind']}/b{r['budget']:g}/"
                                     f"s{r['standard']:g} {name}: {f}={t[f]}")
        e = r["policies"]["exact planning"]
        if abs(e["valid_coverage"] - r["best_coverage"]) > 1e-6:
            soundness.append(f"{r['instance']}/{r['kind']}: exact planning is not at the best")
    return {
        "experiment": "TAO held-out", "seed": seed, "instances": n_instances,
        "questions": len(per_question),
        "soundness_violations": soundness,
        "all": summarise(per_question),
        "by_standard": {f"{s:g}": summarise([r for r in per_question if r["standard"] == s])
                        for s in heldout.STANDARDS},
        "by_kind": {k: summarise([r for r in per_question if r["kind"] == k])
                    for k in ("whole", "part")},
        "standard_changes_first_look": {
            "pairs_where_both_look": len(both), "first_look_differs": differs,
            "looks_at_75_but_does_not_look_at_certainty": stops,
            "triples": len(first)},
        "per_question": [{**{k: v for k, v in r.items() if k != "policies"},
                          "policies": {n: {f: round(t[f], 6) for f in
                                           ("valid_coverage", "false_certificates", "cost")}
                                       for n, t in r["policies"].items()}}
                         for r in per_question],
    }


def _fixture_markdown(result: dict, wrong: list) -> str:
    lines = ["## TAO fixture: eight worlds, exhausted" +
             ("" if not wrong else " — DOES NOT SHOW WHAT IT MUST"), ""]
    for w in wrong:
        lines.append(f"- {w}")
    for key, row in result.items():
        lines += ["", f"**{row['asked']}** (best achievable: a supported answer in "
                  f"{row['best_achievable']['valid_coverage'] * 8:g} of 8 worlds at cost "
                  f"{row['best_achievable']['cost']:g})", "",
                  "| Rule | Supported answer | Right | False certificate | Unwarranted "
                  "abstention | Cost |", "|---|---|---|---|---|---|"]
        for name, t in row["policies"].items():
            lines.append(f"| {name} | {t['valid_coverage'] * 8:.2f} of 8 | {t['correct'] * 8:.2f} "
                         f"| {t['false_certificates'] * 8:.2f} | "
                         f"{t['unwarranted_abstentions'] * 8:.2f} | {t['cost']:.2f} |")
    return "\n".join(lines) + "\n"


def _heldout_markdown(result: dict) -> str:
    lines = [f"## TAO held-out: {result['questions']} questions on {result['instances']} "
             "selector trees with unequal costs", ""]
    if result["soundness_violations"]:
        lines += ["**Soundness violations (these are faults, not findings):**"]
        lines += [f"- {v}" for v in result["soundness_violations"][:20]] + [""]
    lines += ["| Rule | Supported answer | Share of best | Right when answered | False "
              "certificate | Unwarranted abstention | Cost | Best cost |",
              "|---|---|---|---|---|---|---|---|"]
    for name, t in result["all"].items():
        acc = "" if t["accuracy_when_answered"] is None else f"{t['accuracy_when_answered']:.3f}"
        lines.append(f"| {name} | {t['valid_coverage']:.3f} | {t['share_of_best_coverage']:.3f} "
                     f"| {acc} | {t['false_certificates']:.3f} | "
                     f"{t['unwarranted_abstentions']:.3f} | {t['cost']:.2f} | {t['best_cost']:.2f} |")
    s = result["standard_changes_first_look"]
    lines += ["", f"The required standard changed what exact planning looked at first in "
              f"{s['first_look_differs']} of {s['pairs_where_both_look']} cases where it looked at "
              f"both standards, and in {s['looks_at_75_but_does_not_look_at_certainty']} more it "
              "looked at 75% and did not look at all when certainty was required.", ""]
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fixture")
    f.add_argument("--out", default="RESULT/TAO/fixture.json")
    h = sub.add_parser("heldout")
    h.add_argument("--seed", required=True)
    h.add_argument("--instances", type=int, default=30)
    h.add_argument("--out", default="RESULT/TAO/heldout.json")
    h.add_argument("--practice", action="store_true")
    args = ap.parse_args(argv)
    stamp = {"commit": os.environ.get("GITHUB_SHA", ""),
             "when_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)

    if args.cmd == "fixture":
        result = fixture.run(keep_episodes=True)
        wrong = fixture.check(result)
        slim = {k: {**row, "policies": {n: {f: v for f, v in t.items() if f != "episodes"}
                                        for n, t in row["policies"].items()}}
                for k, row in result.items()}
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump({"experiment": "TAO fixture", "shows_what_it_must": not wrong,
                       "differences": wrong, **stamp, "cases": slim}, fh, indent=1)
        with open(os.path.splitext(args.out)[0] + "_episodes.jsonl", "w", encoding="utf-8") as fh:
            for key, row in result.items():
                for name, t in row["policies"].items():
                    for e in t["episodes"]:
                        fh.write(json.dumps({"case": key, "rule": name, **e}) + "\n")
        text = _fixture_markdown(slim, wrong)
    else:
        t0 = time.time()
        result = run_heldout(args.seed, args.instances)
        result.update(stamp, practice=bool(args.practice), seconds=round(time.time() - t0, 1))
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(result, fh, indent=1)
        wrong = result["soundness_violations"]
        text = _heldout_markdown(result)
    print(text)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as fh:
            fh.write(text + "\n")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
