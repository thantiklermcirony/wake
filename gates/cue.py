"""How much can a mind hold before likeness stops finding it? No model: the cue alone.

Hold N real sentences (each the answer sentence of a question people wrote). Ask a question
whose sentence is held. Is that sentence among the nine the question's words bring to mind?
Is it the first? Only practice-half articles that earlier practices have already used
(gates/seen_articles.json) are read. A study, not a gate. The count is in NOTES.md.

    python -m gates.cue squad/train-v2.0.json
"""
import json, random, sys, statistics as st
from gates import docs
from wake.present import _cue

data = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "squad/train-v2.0.json"))
seen = set(json.load(open("gates/seen_articles.json"))["titles"])
pool = []          # (article, question, its sentence)
for a in data["data"]:
    if a["title"] not in seen: continue
    for p in a["paragraphs"]:
        for qa in p["qas"]:
            if qa.get("is_impossible") or not qa.get("answers"): continue
            s = docs.sentence_holding(p["context"], qa["answers"][0]["answer_start"])
            if s: pool.append((a["title"], qa["question"], s))
by_sentence = {}
for t, q, s in pool: by_sentence.setdefault(s, (t, q))
items = [(t, q, s) for s, (t, q) in by_sentence.items()]
print("articles", len(seen), "sentences with a question", len(items), "mean chars", round(st.mean(len(s) for _, _, s in items)))
cues = {s: _cue(s) for _, _, s in items}

def trial(held, probes, rng):
    top1 = top9 = none = 0
    for t, q, s in probes:
        want = _cue(q)
        scored = [(len(want & cues[h]), rng.random(), h) for h in held]
        scored = [x for x in scored if x[0] > 0]
        scored.sort(reverse=True)
        first9 = [h for _, _, h in scored[:9]]
        top1 += bool(first9) and first9[0] == s
        top9 += s in first9
        none += not scored
    n = len(probes)
    return top1 / n, top9 / n, none / n

rng = random.Random(7)
print("\nmixed: N sentences drawn from all the articles")
for N in (10, 30, 100, 300, 1000, 3000, len(items)):
    r1, r9 = [], []
    for rep in range(5 if N < len(items) else 1):
        sample = rng.sample(items, N)
        probes = rng.sample(sample, min(300, N))
        a, b, _ = trial([s for _, _, s in sample], probes, rng)
        r1.append(a); r9.append(b)
    print(f"  holds {N:5d} sentences ({N*170//1000:4d}k chars): its sentence comes first {100*st.mean(r1):3.0f}%   among nine {100*st.mean(r9):3.0f}%")

print("\none subject: N sentences all from the same article (the hardest case: everything is alike)")
by_article = {}
for t, q, s in items: by_article.setdefault(t, []).append((t, q, s))
big = [v for v in by_article.values() if len(v) >= 150]
print("  articles with 150 or more such sentences:", len(big))
for N in (10, 30, 100, 150):
    r1, r9 = [], []
    for art in big:
        sample = rng.sample(art, N)
        a, b, _ = trial([s for _, _, s in sample], sample, rng)
        r1.append(a); r9.append(b)
    print(f"  holds {N:4d} sentences of one article: first {100*st.mean(r1):3.0f}%   among nine {100*st.mean(r9):3.0f}%")

# The same, with each shared word counted by how rare it is among what is held: its bits.
import math
def trial_bits(held, probes, rng):
    df = {}
    for h in held:
        for w in cues[h]: df[w] = df.get(w, 0) + 1
    n = len(held)
    bits = {w: math.log2((n + 1) / d) for w, d in df.items()}
    inv = {}
    for h in held:
        for w in cues[h]: inv.setdefault(w, []).append(h)
    top1 = top9 = 0
    for t, q, s in probes:
        score = {}
        for w in _cue(q):
            for h in inv.get(w, ()): score[h] = score.get(h, 0.0) + bits[w]
        ranked = sorted(score, key=lambda h: (-score[h], rng.random()))[:9]
        top1 += bool(ranked) and ranked[0] == s
        top9 += s in ranked
    return top1 / len(probes), top9 / len(probes)

print("\nmixed, each shared word counted by its rarity among what is held (bits)")
rng = random.Random(7)
for N in (10, 30, 100, 300, 1000, 3000, len(items)):
    r1, r9 = [], []
    for rep in range(5 if N < len(items) else 1):
        sample = rng.sample(items, N)
        probes = rng.sample(sample, min(300, N))
        a, b = trial_bits([s for _, _, s in sample], probes, rng)
        r1.append(a); r9.append(b)
    print(f"  holds {N:5d} sentences: first {100*st.mean(r1):3.0f}%   among nine {100*st.mean(r9):3.0f}%")
print("one subject, by rarity")
for N in (10, 30, 100, 150):
    r1, r9 = [], []
    for art in big:
        sample = rng.sample(art, N)
        a, b = trial_bits([s for _, _, s in sample], sample, rng)
        r1.append(a); r9.append(b)
    print(f"  holds {N:4d} sentences of one article: first {100*st.mean(r1):3.0f}%   among nine {100*st.mean(r9):3.0f}%")
