"""How many witnesses are the mind's four numbers? (a count on finished runs; no model is run)

When the mind reads a sentence it takes four numbers about the reading
(sure, can, says, claim_says) and adds them, as odds, into one chance of
being right. Four numbers sound like four witnesses. This counts how many
they are, on looks whose truth is on the record, and whether any rule a
program can apply TO THE SAME LOOK tells it more than the plain sum does.

Every count here was forecast before it was made (NOTES.md, 6 December 2026,
"how many witnesses"). The rows are those of the two finished frozen runs on
real documents; nothing unseen is read.

What is counted

    alike      how alike the four numbers are (correlation, in bits), and how
               many independent witnesses that makes
    worth      of the bits there are to know about a look (was it read
               right?), how many each way of using the numbers gives:
               one number, the mean, each its own weight, the weakest of the
               four (a veto), the strongest, two of them and their product
               (a coincidence)
    margin     the gap between the answer written and the best different
               answer considered
    leftover   by code: the share of the question's content words the
               sentence does not have
    bonds      by code: two neighbouring content words of the question that
               are both in the sentence but apart there (same words,
               different connections)
    numbers    by code: a number in the question that the sentence lacks
    line       where right readings it would not vouch for sit, and what
               sliding the line would trade
    other      with --ladder: other beliefs on the same looks (the tenth
               practice): how alike two beliefs are, and what a second adds

    python -m gates.witnesses --rows RESULT/READS-1_rows.jsonl RESULT/READS-2_rows.jsonl \
        --ladder RESULT/practice/DOCS-5ed58ea --out RESULT/practice/WITNESSES.json
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import statistics
import sys

from wake.odds import bits, chance
from wake.same import same

from .weigh import KEYS, _solve, load, whole

LN2 = math.log(2.0)
STANDARD = 0.75         # the chance both frozen runs asked for before the mind said so
APART = 3               # content words between two neighbours before their bond counts as broken

# Words that carry no content of their own. Fixed before the first count and not tuned after.
STOP = set("""a an the of in on at to for from by with and or but is are was were be been being
do does did has have had how what when where which who whom whose why that this these those it
its as into than then there their his her he she they them we you your i me my our us not no nor
so such can could would should may might must will shall many much most more some any each every
other also only just very about over under between during before after up down out off again
further both few own same too s t d ll m o re ve y name called known used first one two""".split())


def words(text) -> list:
    return re.findall(r"[^\W_]+", (text or "").lower())


def stem(word: str) -> str:
    for end in ("ing", "ed", "es", "s"):
        if len(word) > 4 and word.endswith(end):
            return word[:-len(end)]
    return word


def content(text) -> list:
    """The words of a piece of text that carry something, in order, cut to their stems."""
    return [stem(w) for w in words(text) if w not in STOP and len(w) > 1]


def leftover(question, sentence) -> float:
    """The share of the question's content words that the sentence does not have."""
    q, s = content(question), set(content(sentence))
    return len([w for w in q if w not in s]) / max(len(q), 1)


def broken_bonds(question, sentence, apart: int = APART) -> int:
    """Neighbouring content words of the question that are both in the sentence, but
    more than `apart` content words from each other there."""
    q, where = content(question), {}
    for i, w in enumerate(content(sentence)):
        where.setdefault(w, []).append(i)
    n = 0
    for a, b in zip(q, q[1:]):
        if a != b and a in where and b in where:
            n += min(abs(x - y) for x in where[a] for y in where[b]) > apart
    return n


def missing_number(question, sentence) -> bool:
    """A number written in the question that is nowhere in the sentence."""
    there = set(re.findall(r"\d+", sentence or ""))
    return any(n not in there for n in re.findall(r"\d+", question or ""))


def margin(look: dict) -> float:
    """Bits between the answer it wrote and the best different answer it considered."""
    best = max([p for text, p in (look.get("others") or []) if not same(text, look.get("said") or "")],
               default=0.0)
    return math.log2(max(look["sure"], 1e-3) / max(best, 1e-3))


def looks_of(rows: list) -> list:
    """Every look that has all four numbers: the numbers in bits, whether it was read
    right, and what a program would need to count the rest."""
    out = []
    for r in rows:
        right = r.get("read_right") or []
        for i, look in enumerate(r.get("looked") or []):
            if not whole(look):
                continue
            out.append({
                "id": r.get("id"), "q": r["q"], "sentence": look.get("sentence") or "",
                "source": look.get("source"),
                "b": [bits(look[k]) for k in KEYS],
                "ok": bool((not r["impossible"]) and i < len(right) and right[i]),
                "trick": bool(r["impossible"]),
                "vouched": look.get("stopped") is None and look.get("chance") is not None,
                "real": bits(look["chance"]) if look.get("chance") is not None else None,
                "margin": margin(look),
            })
    return out


# ------------------------------------------------------------- arithmetic
def mean(xs) -> float:
    xs = list(xs)
    return sum(xs) / len(xs) if xs else float("nan")


def alike(a: list, b: list) -> float:
    """Correlation of two lists of numbers."""
    ma, mb = mean(a), mean(b)
    va = sum((x - ma) ** 2 for x in a)
    vb = sum((y - mb) ** 2 for y in b)
    if not va or not vb:
        return float("nan")
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(va * vb)


def weights(X: list, y: list, steps: int = 80) -> list:
    """The weights (and a start, last) under which these numbers lose fewest bits on y."""
    X = [list(x) + [1.0] for x in X]
    k = len(X[0])
    w = [0.0] * k
    for _ in range(steps):
        g = [0.0] * k
        H = [[1e-6 if i == j else 0.0 for j in range(k)] for i in range(k)]
        for x, t in zip(X, y):
            p = chance(sum(a * b for a, b in zip(w, x)))
            d = (p - t) * LN2
            s = p * (1.0 - p) * LN2 * LN2
            for i in range(k):
                g[i] += d * x[i]
                for j in range(i, k):
                    H[i][j] += s * x[i] * x[j]
        for i in range(k):
            for j in range(i):
                H[i][j] = H[j][i]
        step = _solve(H, g)
        w = [a - b for a, b in zip(w, step)]
        if max(abs(b) for b in step) < 1e-9:
            break
    return w


def lost(X: list, y: list, w: list) -> float:
    """Bits lost a look when the chance these weights give is taken at its word."""
    t = 0.0
    for x, ok in zip(X, y):
        p = min(max(chance(sum(a * b for a, b in zip(w, list(x) + [1.0]))), 1e-9), 1 - 1e-9)
        t -= math.log2(p) if ok else math.log2(1 - p)
    return t / len(y)


def to_know(y: list) -> float:
    """Bits there are to know about a look, for someone who knows only how often looks are right."""
    p = mean(y)
    return 0.0 if p in (0.0, 1.0) else -(p * math.log2(p) + (1 - p) * math.log2(1 - p))


def worth(X: list, y: list) -> float:
    """Bits a look that these numbers give, of the bits there are to know (fitted on the same looks)."""
    return to_know(y) - lost(X, y, weights(X, y))


def carried(X0: list, y0: list, X1: list, y1: list) -> float:
    """The same, but the weights are fitted on one set of looks and tried on another."""
    return to_know(y1) - lost(X1, y1, weights(X0, y0))


def scaled(xs: list) -> list:
    m, s = mean(xs), statistics.pstdev(xs) or 1.0
    return [(x - m) / s for x in xs]


def _r(x, places: int = 3):
    return None if x is None or x != x else round(x, places)


# ------------------------------------------------------------------ counts
def count(looks: list) -> dict:
    y = [1.0 if l["ok"] else 0.0 for l in looks]
    B = [l["b"] for l in looks]
    cols = [[b[i] for b in B] for i in range(len(KEYS))]
    avg = [mean(b) for b in B]
    out = {"looks": len(looks), "read_right": int(sum(y)), "bits_to_know_a_look": _r(to_know(y))}

    pair = {f"{KEYS[i]}~{KEYS[j]}": alike(cols[i], cols[j])
            for i in range(len(KEYS)) for j in range(i + 1, len(KEYS))}
    n = len(KEYS)
    out["alike"] = {
        "each_pair": {k: _r(v, 2) for k, v in pair.items()},
        "mean_of_pairs": _r(mean(pair.values()), 2),
        # the participation ratio of the correlation matrix: n*n over the sum of its squares
        "witnesses_in_effect": _r(n * n / (n + 2 * sum(v * v for v in pair.values())), 2),
        "of": n,
    }

    w = weights([[a] for a in avg], y)
    base = worth([[a] for a in avg], y)
    sure, yes = cols[0], [mean(b[1:]) for b in B]
    product = [a * b for a, b in zip(scaled(sure), scaled(yes))]
    low, high = [min(b) for b in B], [max(b) for b in B]
    out["worth"] = {
        "each_alone": {k: _r(worth([[v] for v in cols[i]], y)) for i, k in enumerate(KEYS)},
        "each_alone_weight": {k: _r(weights([[v] for v in cols[i]], y)[0], 2) for i, k in enumerate(KEYS)},
        "mean_of_four": _r(base),
        "mean_of_four_weight_and_start": [_r(w[0], 2), _r(w[1], 2)],
        "each_its_own_weight": _r(worth(B, y)),
        "sure_and_mean_of_three": _r(worth(list(zip(sure, yes)), y)),
        "weakest_alone": _r(worth([[v] for v in low], y)),
        "strongest_alone": _r(worth([[v] for v in high], y)),
        "weakest_adds_to_mean": _r(worth(list(zip(avg, low)), y) - base, 4),
        "product_adds_to_the_two": _r(worth(list(zip(sure, yes, product)), y)
                                      - worth(list(zip(sure, yes)), y), 4),
        "which_is_weakest": {k: _r(mean(1.0 if b.index(min(b)) == i else 0.0 for b in B), 2)
                             for i, k in enumerate(KEYS)},
    }

    def beside(name: str, xs: list) -> dict:
        return {"alike_to_mean_of_four": _r(alike(avg, xs), 2),
                "alone": _r(worth([[x] for x in xs], y)),
                "adds_to_mean": _r(worth(list(zip(avg, xs)), y) - base, 4)}

    gap = [l["margin"] for l in looks]
    left = [leftover(l["q"], l["sentence"]) for l in looks]
    bond = [1.0 if broken_bonds(l["q"], l["sentence"]) else 0.0 for l in looks]
    out["margin"] = dict(beside("margin", gap), alike_to_sure=_r(alike(sure, gap), 2))
    out["leftover"] = dict(beside("leftover", left),
                           mean_when_read_right=_r(mean(x for x, t in zip(left, y) if t), 2),
                           mean_when_not=_r(mean(x for x, t in zip(left, y) if not t), 2))
    out["bonds"] = dict(beside("bonds", bond), share_of_looks=_r(mean(bond)))

    line = bits(STANDARD)
    kinds = {"right": lambda l: l["ok"], "wrong_answerable": lambda l: not l["ok"] and not l["trick"],
             "trick": lambda l: l["trick"]}
    held = [l for l in looks if l["real"] is not None]
    vouched = [l for l in held if l["vouched"]]
    quiet_right = [line - l["real"] for l in held if l["ok"] and not l["vouched"]]
    over_wrong = [l["real"] - line for l in vouched if not l["ok"]]
    out["line"] = {
        "standard": STANDARD, "in_bits": _r(line),
        "vouched": {k: sum(1 for l in vouched if f(l)) for k, f in kinds.items()},
        "right_not_vouched_median_bits_under": _r(statistics.median(quiet_right), 2) if quiet_right else None,
        "right_not_vouched_within_2_bits": _r(mean(1.0 if d <= 2 else 0.0 for d in quiet_right), 2),
        "wrong_vouched_median_bits_over": _r(statistics.median(over_wrong), 2) if over_wrong else None,
        "wrong_vouched_within_1.5_bits": _r(mean(1.0 if d <= 1.5 else 0.0 for d in over_wrong), 2),
        "sliding_the_line": {f"{d}_bits_lower": {k: sum(1 for l in held if l["real"] >= line - d and f(l))
                                                 for k, f in kinds.items()} for d in (0, 1, 2)},
        "by_code_among_the_vouched": {
            k: {"looks": len(v),
                "mean_share_left_over": _r(mean(leftover(l["q"], l["sentence"]) for l in v), 2),
                "nothing_left_over": _r(mean(1.0 if leftover(l["q"], l["sentence"]) == 0 else 0.0 for l in v), 2),
                "a_broken_bond": _r(mean(1.0 if broken_bonds(l["q"], l["sentence"]) else 0.0 for l in v), 2),
                "a_number_missing": sum(1 for l in v if missing_number(l["q"], l["sentence"]))}
            for k, f in kinds.items() for v in [[l for l in vouched if f(l)]]},
    }
    return out


def ladder(prefix: str, same_look: str = "source", mine: str = "qwen-1.5b",
           others=("qwen-0.5b", "phi-3.5-mini", "qwen-3b", "qwen-7b"), trio=("phi-3.5-mini", "qwen-7b")) -> dict:
    """Other beliefs on the same looks. `same_look` says what makes two looks the same:
    "source", the same page shown for the same question (each belief then reads it its
    own way), or "sentence", stricter: both settled on the same sentence of it."""
    def by_look(tag):
        path = f"{prefix}-{tag}_rows.jsonl"
        if not os.path.exists(path):
            return {}
        return {(l["id"], l[same_look]): l for l in looks_of(load([path]))}

    me, out = by_look(mine), {"mine": mine, "pairs": {}}
    them = {t: by_look(t) for t in others}
    for t, theirs in them.items():
        keys = sorted(k for k in me if k in theirs)
        if len(keys) < 30:
            continue
        y = [1.0 if me[k]["ok"] else 0.0 for k in keys]
        a = [mean(me[k]["b"]) for k in keys]
        b = [mean(theirs[k]["b"]) for k in keys]
        alone = worth([[v] for v in a], y)
        out["pairs"][t] = {"looks_shared": len(keys), "alike": _r(alike(a, b), 2), "mine_alone": _r(alone),
                           "theirs_alone": _r(worth([[v] for v in b], y)),
                           "second_adds": _r(worth(list(zip(a, b)), y) - alone)}
    keys = sorted(k for k in me if all(k in them.get(t, {}) for t in trio))
    if len(keys) >= 30:
        y = [1.0 if me[k]["ok"] else 0.0 for k in keys]
        a = [mean(me[k]["b"]) for k in keys]
        b, c = ([mean(them[t][k]["b"]) for k in keys] for t in trio)
        best_one = max(worth([[me[k]["b"][i]] for k in keys], y) for i in range(len(KEYS)))
        wrong = sorted((v, k) for v, k, t in zip(a, keys, y) if not t)
        top = [k for _, k in wrong[-max(1, round(0.15 * len(wrong))):]]     # most sure, and wrong
        rank = sorted(b)
        out["three_on_the_same_looks"] = {
            "looks_shared": len(keys), "bits_to_know_a_look": _r(to_know(y)),
            "mine_best_single_number": _r(best_one), "mine_four": _r(worth([[v] for v in a], y)),
            f"with_{trio[0]}": _r(worth(list(zip(a, b)), y)), f"with_{trio[1]}": _r(worth(list(zip(a, c)), y)),
            "with_both": _r(worth(list(zip(a, b, c)), y)),
            f"where_mine_is_most_sure_and_wrong_{trio[0]}_sits_at_percentile": _r(statistics.median(
                100.0 * sum(1 for v in rank if v <= mean(them[trio[0]][k]["b"])) / len(rank) for k in top), 0),
        }
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="gates.witnesses", description=__doc__.split("\n\n")[0])
    ap.add_argument("--rows", nargs="+", required=True, help="rows of finished runs")
    ap.add_argument("--ladder", default=None, help="prefix of a practice's rows, one file for each belief")
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)
    looks = looks_of(load(args.rows))
    out = {"what": "how many witnesses the mind's four numbers are; counted on finished runs, no model run",
           "rows": [os.path.basename(p) for p in args.rows], **count(looks)}
    if args.ladder:
        out["other_beliefs"] = {"rows": os.path.basename(args.ladder),
                                "same_page_for_the_same_question": ladder(args.ladder, "source"),
                                "same_sentence_of_it": ladder(args.ladder, "sentence")}
    text = json.dumps(out, indent=1)
    if args.out:
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
