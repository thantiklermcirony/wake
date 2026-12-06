"""A second look that stands somewhere else (practice, not a gate)

The mind reads a sentence and takes four numbers about the reading. Counted
on finished runs (gates/witnesses.py) those four are two witnesses, and no
rule over the same look makes a third. Every one of them had the question and
the sentence in view together, and from there a question that is only LIKE
the sentence looks like one the sentence answers.

Living cells meet the same thing when they copy, and they do not get past it
by fitting harder. They check again from somewhere else: a second site that
sees only the part that could be wrong, a second step that has forgotten the
first. This study looks again, with the same model, at looks whose truth is
on the record, from places the first look did not stand:

    back        The question read back. Shown only the sentence and the answer
                the mind gave, the model writes the question that sentence
                answers with that answer. It never sees the question asked.
    same_q      The question asked and the question read back, with no page
                in view: do they ask for exactly the same thing?
    site        Only what differs, at the page. The words of the question
                asked that the question read back does not have are put to
                the sentence alone: is all of that in it?
    left_site   The same, for the words of the question that the sentence
                itself lacks (the leftover a program can count).
    worst_site  The model is asked which few words of the claim (question and
                answer as one statement) fit the sentence worst. That is a
                forced choice where the first look asked yes or no. Those
                words are then put to the sentence alone in the same way.
    back_left   By code: the share of the asked question's content words that
                the question read back does not have.
    misses      The control. It stands where the first look stood, with the
                question beside the sentence, and asks the other way round:
                does the question ask about anything the sentence does not
                say? If this adds as much as the others, what matters is the
                way of asking and not the place.

The looks are those of finished frozen runs that the mind gave at least one
chance in five. What is counted: how alike each second look is to the mean of
the mind's four numbers; how many bits a look it adds to them, with the
weights fitted on one run's looks and tried on the other's; how many right
readings could be vouched for at no more wrong ones than now; and which of
the wrong readings it vouched for a veto at the second look would have
stopped. Forecast: PREREG/SIEVE-1.md.

    python -m gates.sieve run --model M --rows RESULT/READS-1_rows.jsonl RESULT/READS-2_rows.jsonl \\
        --shard 0 --of 16 --out out/sieve-qwen-1.5b/sieve_0.json
    python -m gates.sieve tally --shards out/sieve-qwen-1.5b --out RESULT/practice/SIEVE-<commit>-qwen-1.5b.json
"""
from __future__ import annotations

import argparse
import collections
import glob
import json
import os
import re
import sys
import time

from wake.mind import Wake
from wake.odds import bits

from .weigh import KEYS, load, whole
from .witnesses import STOP, alike, carried, content, leftover, mean, stem, to_know, weights, worth

LEAST = 0.2             # a look the mind gave less chance than this is not looked at again
MOST_WORDS = 4          # words put to the sentence at one time
KEEP = 0.9              # a veto is set so that this share of the right readings it vouched for pass
APART = ("same_q", "site", "left_site", "worst_site", "back_left")     # they stand somewhere else
ARMS = APART + ("misses",)                                              # and the control, which does not

BACK = "Write the one question that what you have just read answers with that answer. Give the question only."
SAMEQ = "Do the two questions ask for exactly the same thing? Answer Yes or No."
THERE = "Is all of that in what you have just read, in those words or in others? Answer Yes or No."
WORST = "Which few words of the statement fit worst with what you have just read? Give those words only."
MISSES = "Does the question ask about anything that what you have just read does not say? Answer Yes or No."


def chosen(paths, least: float = LEAST) -> list:
    """The looks to look at again, in a fixed order: all four numbers taken, and the
    mind gave them at least `least` chance of being right."""
    out = []
    for path in paths:
        run = os.path.basename(path).replace("_rows.jsonl", "")
        for r in load([path]):
            right = r.get("read_right") or []
            for i, look in enumerate(r.get("looked") or []):
                if not whole(look) or look.get("chance") is None or look["chance"] < least:
                    continue
                out.append({
                    "run": run, "id": r["id"], "i": i, "q": r["q"],
                    "sentence": look.get("sentence") or "", "source": look.get("source") or "",
                    "said": look.get("said") or "", "claim": look.get("claim") or "",
                    "four": [look[k] for k in KEYS], "chance": look["chance"],
                    "vouched": look.get("stopped") is None,
                    "ok": bool((not r["impossible"]) and i < len(right) and right[i]),
                    "trick": bool(r["impossible"]),
                })
    out.sort(key=lambda l: (l["run"], str(l["id"]), l["i"]))
    return out


def lacking(text, other, most: int = MOST_WORDS) -> list:
    """The content words of `text`, as they are written, that `other` does not have."""
    have, out = set(content(other)), []
    for w in re.findall(r"[^\W_]+", text or ""):
        low = w.lower()
        if low in STOP or len(low) < 2 or stem(low) in have or w in out:
            continue
        out.append(w)
    return out[:most]


def look_again(belief, look: dict) -> dict:
    """The second looks at one look. But for the control at the end, none of them is shown
    the question asked beside the sentence: that was the first look."""
    t0 = time.time()
    shown = f"[{look['source']}] {look['sentence']}"

    def there(these: list):
        """Put to the sentence alone. None: there was nothing to put."""
        if not these:
            return None
        return belief.yes(Wake._under(shown, f"Words: {', '.join(these)}\n{THERE}"))

    back = belief.expect(Wake._under(shown, f"Answer: {look['said']}\n{BACK}"), 40, others=False).text
    back = re.sub(r"^\s*question\s*:\s*", "", back.strip(), flags=re.I)
    out = {"back": back, "back_left": leftover(look["q"], back)}
    out["same_q"] = belief.yes(
        Wake._under("", f"First question: {look['q']}\nSecond question: {back}\n{SAMEQ}"))
    out["site_words"] = lacking(look["q"], back)
    out["site"] = there(out["site_words"])
    out["left_words"] = lacking(look["q"], look["sentence"])
    out["left_site"] = out["site"] if out["left_words"] == out["site_words"] else there(out["left_words"])
    worst = belief.expect(Wake._under(shown, f"Statement: {look['claim']}\n{WORST}"), 12, others=False).text
    out["worst_words"] = worst.strip().strip(".\"'")
    out["worst_site"] = there([out["worst_words"]] if out["worst_words"] else [])
    out["misses"] = belief.yes(Wake._under(shown, f"Question: {look['q']}\n{MISSES}"))
    out["seconds"] = round(time.time() - t0, 2)
    return out


def run_shard(belief, looks: list, shard: int, of: int, log=print) -> dict:
    mine, out, t0 = looks[shard::of], [], time.time()
    for n, look in enumerate(mine):
        again = look_again(belief, look)
        out.append({k: look[k] for k in ("run", "id", "i", "four", "chance", "vouched", "ok", "trick")} | again)
        if n % 10 == 0:
            log(f"[{n + 1}/{len(mine)}] {look['run']} {look['id']} right={look['ok']} "
                f"same_q={again['same_q']:.2f} site={again['site']} worst={again['worst_words']!r}")
    return {"shard": shard, "of": of, "all_looks": len(looks), "looks": out,
            "seconds": round(time.time() - t0, 1)}


# ------------------------------------------------------------------- tally
def value(look: dict, arm: str):
    """An arm's number, higher for a reading more likely right. None: nothing was put."""
    v = look.get(arm)
    if v is None:
        return None
    return -v if arm == "back_left" else 1.0 - v if arm == "misses" else v


def numbers(look: dict, arms) -> list:
    """What a fit is given for one look: the mean of the mind's four numbers in bits,
    then each arm (and, for an arm that can have nothing to judge, whether it had)."""
    x = [mean(bits(p) for p in look["four"])]
    for arm in arms:
        v = value(look, arm)
        if arm == "back_left":
            x.append(v)
        else:
            x += [0.0, 1.0] if v is None else [bits(v), 0.0]
    return x


def _varying(Xf: list, *more):
    keep = [j for j in range(len(Xf[0])) if len({x[j] for x in Xf}) > 1]
    return [[[x[j] for j in keep] for x in X] for X in (Xf,) + more]


def _halves(looks: list):
    """Fit on one run and try on the other, both ways. With one run only: on itself."""
    runs = sorted({l["run"] for l in looks})
    if len(runs) < 2:
        return [(looks, looks)]
    return [([l for l in looks if l["run"] == a], [l for l in looks if l["run"] != a]) for a in runs]


def carried_both_ways(looks: list, arms) -> float:
    """Bits a look these numbers give when the weights come from the other run."""
    total = n = 0.0
    for fit, test in _halves(looks):
        Xf, Xt = _varying([numbers(l, arms) for l in fit], [numbers(l, arms) for l in test])
        total += carried(Xf, [float(l["ok"]) for l in fit], Xt, [float(l["ok"]) for l in test]) * len(test)
        n += len(test)
    return total / n


def most_right(scored: list, wrong_allowed: int) -> int:
    """Going down from the highest score, the most right ones before one wrong too many."""
    right = wrong = best = 0
    for _, ok in sorted(scored, key=lambda s: (-s[0], s[1])):       # at a tie the wrong one comes first
        if ok:
            right += 1
        else:
            wrong += 1
            if wrong > wrong_allowed:
                break
        best = right
    return best


def at_the_line(looks: list, arms) -> dict:
    """Right readings that could be vouched for at no more wrong ones than the mind
    vouched for, going by its own chance and by the chance with the second look added."""
    out = collections.Counter()
    for fit, test in _halves(looks):
        Xf, Xt = _varying([numbers(l, arms) for l in fit], [numbers(l, arms) for l in test])
        w = weights(Xf, [float(l["ok"]) for l in fit])
        new = [sum(a * b for a, b in zip(w, x + [1.0])) for x in Xt]
        wrong_now = sum(1 for l in test if l["vouched"] and not l["ok"])
        out["right_vouched_now"] += sum(1 for l in test if l["vouched"] and l["ok"])
        out["wrong_vouched_now"] += wrong_now
        out["right_at_as_many_wrong_by_its_own_chance"] += most_right([(l["chance"], l["ok"]) for l in test], wrong_now)
        out["right_at_as_many_wrong_with_the_second_look"] += most_right(
            list(zip(new, [l["ok"] for l in test])), wrong_now)
    return dict(out)


def vetoes(looks: list, arm: str, groups: dict, keep: float = KEEP) -> dict:
    """A veto at the second look: set on one run so that `keep` of the right readings it
    vouched for there pass, and tried on what the mind vouched for in the other."""
    out = collections.Counter()
    for fit, test in _halves(looks):
        passed = sorted(v for l in fit if l["vouched"] and l["ok"] for v in [value(l, arm)] if v is not None)
        if not passed:
            continue
        line = passed[int((1.0 - keep) * len(passed))]
        for l in test:
            if not l["vouched"]:
                continue
            v = value(l, arm)
            stopped = v is not None and v < line
            kinds = ["right" if l["ok"] else "trick" if l["trick"] else "wrong_answerable"]
            kinds += [g for g, ids in groups.items() if (l["run"], l["id"]) in ids]
            for k in kinds:
                out[k] += 1
                out[k + "_stopped"] += int(stopped)
    return {k: out[k] for k in sorted(out)}


def tally(shard_dir: str, marked: str | None = None) -> tuple:
    looks, seconds = [], 0.0
    for path in sorted(glob.glob(os.path.join(shard_dir, "sieve_*.json"))):
        with open(path, encoding="utf-8") as f:
            part = json.load(f)
        looks += part["looks"]
        seconds += part.get("seconds", 0.0)
    groups = {}
    if marked and os.path.exists(marked):
        with open(marked, encoding="utf-8") as f:
            groups = {g: {(e["run"], e["id"]) for e in ids} for g, ids in json.load(f).items() if g != "_"}
    y = [float(l["ok"]) for l in looks]
    four = [mean(bits(p) for p in l["four"]) for l in looks]
    base = carried_both_ways(looks, ())
    r = lambda x, p=3: None if x is None or x != x else round(x, p)                 # noqa: E731
    out = {
        "what": "a second look that stands somewhere else; practice, on looks of finished frozen runs",
        "looks": len(looks), "by_run": dict(collections.Counter(l["run"] for l in looks)),
        "read_right": int(sum(y)), "tricks": sum(1 for l in looks if l["trick"]),
        "bits_to_know_a_look": r(to_know(y)),
        "the_mean_of_its_four": {"on_these_looks": r(worth([[v] for v in four], y)), "carried": r(base)},
        "the_question_read_back": {
            "is_a_question": r(mean(1.0 if (l.get("back") or "").rstrip().endswith("?") else 0.0 for l in looks), 2),
            "has_every_content_word_of_the_one_asked": r(mean(1.0 if l["back_left"] == 0 else 0.0 for l in looks), 2),
        },
        "arms": {}, "seconds_a_look": r(mean(l.get("seconds", 0.0) for l in looks), 1),
        "machine_hours": r(seconds / 3600.0, 2),
    }
    for arm in ARMS:
        vals = [(value(l, arm), f, t) for l, f, t in zip(looks, four, y)]
        had = [(v if arm == "back_left" else bits(v), f) for v, f, _ in vals if v is not None]
        out["arms"][arm] = {
            "nothing_to_judge": sum(1 for v, _, _ in vals if v is None),
            "alike_to_the_mean_of_four": r(alike([f for _, f in had], [v for v, _ in had]), 2) if had else None,
            "adds_carried": r(carried_both_ways(looks, (arm,)) - base, 4),
            "veto": vetoes(looks, arm, groups),
        }
    out["all_together"] = {"adds_carried": r(carried_both_ways(looks, APART) - base, 4),
                           "at_the_line": at_the_line(looks, APART),
                           "with_the_control_too": r(carried_both_ways(looks, ARMS) - base, 4)}
    best = max(APART, key=lambda a: out["arms"][a]["adds_carried"] or 0.0)
    out["best_single"] = {"arm": best, "at_the_line": at_the_line(looks, (best,))}
    shown = [g for g in ("one_place_clash", "same_words_other_connections") if g in groups]
    out["the_ones_marked_as_differing_at_one_place"] = [
        {"run": l["run"], "id": l["id"], "back": l.get("back"), "same_q": r(l.get("same_q"), 2),
         "site_words": l.get("site_words"), "site": r(l.get("site"), 2),
         "left_words": l.get("left_words"), "left_site": r(l.get("left_site"), 2),
         "worst_words": l.get("worst_words"), "worst_site": r(l.get("worst_site"), 2)}
        for l in looks if l["vouched"] and any((l["run"], l["id"]) in groups[g] for g in shown)]
    return out, looks


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="gates.sieve", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    rn = sub.add_parser("run")
    rn.add_argument("--model", required=True)
    rn.add_argument("--rows", nargs="+", required=True, help="rows of finished runs")
    rn.add_argument("--least", type=float, default=LEAST)
    rn.add_argument("--shard", type=int, default=0)
    rn.add_argument("--of", type=int, default=1)
    rn.add_argument("--limit", type=int, default=None, help="for a dry run: only the first few of this shard")
    rn.add_argument("--out", required=True)
    tl = sub.add_parser("tally")
    tl.add_argument("--shards", required=True)
    tl.add_argument("--marked", default="gates/sieve_marked.json")
    tl.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    if args.cmd == "run":
        from wake.belief import LlamaBelief
        looks = chosen(args.rows, args.least)
        if args.limit is not None:
            looks = looks[:args.limit * args.of]
        res = run_shard(LlamaBelief(args.model), looks, args.shard, args.of)
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(res, f)
        print(f"{len(res['looks'])} looks looked at again in {res['seconds']} s")
        return 0

    out, looks = tally(args.shards, args.marked)
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(json.dumps(out, indent=1) + "\n")
    with open(args.out.replace(".json", "_rows.jsonl"), "w", encoding="utf-8") as f:
        for l in looks:
            f.write(json.dumps(l) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k != "the_ones_marked_as_differing_at_one_place"}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
