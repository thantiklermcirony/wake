"""The asker's bits. A chance needs the asker's mix, and no observer knows it beforehand.
But every time the mind puts a sentence in front of the asker, vouched for or handed over,
the asker can say yes or no. That is one bit from a view with another history. Does it
let the mind redraw where its unit starts, for this asker?

Replayed on rows in hand: each look has the sum of its witnesses' bits (through the unit)
and whether its sentence is the answer's. The mind keeps one number, delta, added to the
unit's start. After each yes or no it moves delta to where the yeses and noes so far are
most likely, held near zero by a prior (2 bits wide).

A study on records, with no model run. Three askers are played from the marks that came
with the questions: one whose questions all have answers, one who asks the mix the unit
was drawn on, and one who asks only tricks. Forecast: PREREG/ASKER-1.md. Count: NOTES.md.

    python -m gates.asker frozen=RESULT/READS-1_rows.jsonl
"""
import json, math, random, sys
from gates.docs import same_place

LN2 = math.log(2)
def sig(bits): return 1 / (1 + 2 ** -bits)

def looks_of(row):
    out = []
    for l in row["looked"]:
        if l.get("bits") is None or not l.get("sentence"): continue
        yes = (not row["impossible"]) and same_place(l["sentence"], row.get("answer_sentence"))
        out.append((l["bits"], yes))
    return out

def fit(pairs, sd=2.0):
    """delta (bits) most likely given (bits, yes) pairs, with a prior N(0, sd^2)."""
    d = 0.0
    for _ in range(30):
        g = -d / sd ** 2; h = -1 / sd ** 2
        for b, y in pairs:
            p = sig(b + d)
            g += (y - p) * LN2; h -= p * (1 - p) * LN2 * LN2
        step = g / h
        d -= step
        if abs(step) < 1e-6: break
    return d

def live(rows, learn, std=0.75, floor=0.1, seed=0):
    rng = random.Random(seed); rows = rows[:]; rng.shuffle(rows)
    d, pairs = 0.0, []
    c = {"asked": 0, "vouched": 0, "vouched_right": 0, "vouched_wrong": 0, "expected_wrong": 0.0,
         "handed": 0, "handed_right": 0, "yes": 0, "no": 0}
    half = {}
    for i, row in enumerate(rows):
        c["asked"] += 1
        shown = None; nearest = None
        for b, y in looks_of(row):
            ch = sig(b + d)
            if ch >= std: shown = ("vouch", b, y, ch); break
            if nearest is None or ch > nearest[3]: nearest = ("hand", b, y, ch)
        if shown is None and nearest is not None and nearest[3] >= floor: shown = nearest
        if shown is not None:
            kind, b, y, ch = shown
            if kind == "vouch":
                c["vouched"] += 1; c["vouched_right"] += y; c["vouched_wrong"] += (not y); c["expected_wrong"] += 1 - ch
            else:
                c["handed"] += 1; c["handed_right"] += y
            c["yes" if y else "no"] += 1
            if learn:
                pairs.append((b, y)); d = fit(pairs)
        if i + 1 == len(rows) // 2: half = dict(c)
    c["delta"] = round(d, 2); c["expected_wrong"] = round(c["expected_wrong"], 1)
    # the second half only: after it has heard this asker for a while
    c["second_half"] = {k: (round(c[k] - half.get(k, 0), 1) if isinstance(c[k], (int, float)) else None)
                        for k in ("vouched", "vouched_right", "vouched_wrong", "expected_wrong", "handed", "handed_right")}
    return c

def show(name, rows):
    ans = [r for r in rows if not r["impossible"] and not r.get("off_topic")]
    tr = [r for r in rows if r["impossible"] and not r.get("off_topic")]
    off = [r for r in rows if r.get("off_topic")]
    print(f"\n=== {name}: {len(ans)} can be answered, {len(tr)} tricks, {len(off)} about other articles")
    for label, pool in (("an asker whose questions all have answers", ans),
                        ("the mix the unit was drawn on", rows),
                        ("an asker who asks only tricks", tr)):
        for learn in (False, True):
            runs = [live(pool, learn, seed=s) for s in range(20)]
            m = lambda k, sub=None: sum((r[sub][k] if sub else r[k]) for r in runs) / len(runs)
            d = sum(r["delta"] for r in runs) / len(runs)
            print(f"  {label:42s} {'hears yes/no' if learn else 'fixed unit  '}: vouched {m('vouched'):5.1f} right {m('vouched_right'):5.1f} wrong {m('vouched_wrong'):4.1f} (expected {m('expected_wrong'):4.1f}) | handed {m('handed'):5.1f} right {m('handed_right'):5.1f} | delta {d:+.2f} bits"
                  f" || second half: vouched {m('vouched','second_half'):5.1f} right {m('vouched_right','second_half'):5.1f} wrong {m('vouched_wrong','second_half'):4.1f} (expected {m('expected_wrong','second_half'):4.1f})")

if __name__ == "__main__":
    # python -m gates.asker NAME=rows.jsonl [NAME=rows.jsonl ...]
    for arg in sys.argv[1:]:
        name, _, path = arg.partition("=")
        show(name, [json.loads(line) for line in open(path, encoding="utf-8")])
