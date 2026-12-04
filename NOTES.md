# Notes

A dated log of what was seen and what was changed because of it. Anything changed after looking at results is marked post hoc. Observations from a handful of questions are not evidence of anything.

## 2026-12-04 — first G0 run (commit 3f39e55)

G0 passed on GitHub's standard 4-CPU runner with `qwen2.5-1.5b-instruct-q4_k_m.gguf`:

- B1 7.2 s median per question (bar 60 s), about 78 tokens per second
- B2 scoring gap 1.9e-4 nats per token (bar 0.01)
- B3 deterministic
- B4 label integrity held (1 Met quote)

Seen in the ten rows, reported and not judged:

1. The model answered "I don't know." before looking for nine of ten questions, including "What is the capital of France?". The instruction that allowed "I don't know" made this small model decline things it knows.
2. In three of the six answerable questions the model copied the right source sentence, or part of it, without quote marks, so the label was Expected. One answer was a correct paraphrase. Two answerable questions were wrongly declined.
3. Surprise was 1.1 to 6.8 bits on the six answerable questions and at most 0.01 bits on the two unanswerable ones. Ten questions; an observation only.
4. On "How many days are there in a week?" the model's correct expectation lost 1.5 bits once four irrelevant passages were in view.

Changed because of this (post hoc, before G1 is frozen):

- **Labels now point instead of quote.** Where the model repeats a source word for word (three or more words inside quote marks, or any run of five or more), that part is Met and the text shown is the complete source sentence, copied by code. This catches copying without quote marks, and a fragment can no longer hide the rest of its sentence (a dropped "not", a dropped qualifier).
- **The expectation is a best guess.** The before-looking prompt no longer invites "I don't know".
- **G0 history.** Each run adds a line to `RESULT/G0_history.jsonl`.

Not changed: the G0 bars, the questions, the world, the model.

## 2026-12-04 — second G0 run FAILED (commit 7788c66)

After the two changes above, G0 failed on the same machine type and model:

- B1 9.2 s median: pass
- **B2 scoring gap 0.0176 nats per token (bar 0.01): FAIL**
- **B3 the same question twice gave different words: FAIL**
- B4 label integrity held (4 Met sentences): pass

Reported, not judged: 4 of 6 answerable questions got a correct Met sentence, 2 answerable questions were wrongly declined, 2 of 2 unanswerable questions were declined. The before-looking answers were now real guesses ("departs at 8:00 AM", "holds 10,000 books", "Paris"), and surprise was 16 to 54 bits on the answerable questions against 0.9 to 7.1 bits on the others.

What failed is the machinery, not the idea, and it had to be fixed before anything else (the rule in PREREG/G0.md):

- The wrapper reused whatever context the model had read last and decoded only the part that differed. On the real, quantised model the resulting numbers depended on how the context had been built up. The first run did not show it because every before-looking answer was four tokens long.
- The tiny random test model did not show it either, in 32-bit floats or in 4-bit and 8-bit quantisation. The test suite therefore had a hole: it could not catch this class of fault.

Changed:

- Every `generate` and `score` now starts from an empty memory and reads its whole prompt from the first token. Nothing carries over between calls. This costs one extra reading of the sources per question.
- G0 now also reports, without judging, how far the model's raw scores move when the same context is read twice the same way, and when it is read in one batch versus token by token. That tests the explanation above instead of assuming it.

Not changed: the G0 bars. If B2 or B3 fails again, the explanation is wrong.

## 2026-12-04 — third G0 run passed (commit 0731eae)

With every read starting from an empty memory:

- B1 13.5 s median per question (the sources are now read twice): pass
- B2 scoring gap exactly 0: pass
- B3 deterministic: pass
- B4 label integrity held (2 Met sentences): pass

The explanation was tested and held, and the size of the effect was larger than expected. On this model and machine:

- reading the same context twice the same way moved the raw scores by exactly 0;
- reading it in one batch versus token by token moved the worst-affected score by 0.92;
- reading all but the last token in one batch and the last token alone moved it by 0.81.

So the runtime's numbers depend on how a context is fed in, far beyond rounding noise, and are exactly repeatable when it is fed the same way. Two consequences:

- Any later speed-up that reuses a context (gate G4) has to reproduce the same batching, or surprise stops being a well-defined number.
- The tiny random test model shows almost none of this (1e-6). It tests the plumbing, not the numerics of a real quantised model. Only the real-model gate catches it.

Answer quality on the ten questions, reported and not judged, was 1 of 6, then 4 of 6, then 2 of 6 answerable questions with a correct Met sentence across the three runs. Between the second and third runs no prompt changed, only how the context was read. A 1.5-billion-parameter model's answers are that fragile. In all three runs every sentence labelled Met was a real source sentence containing the answer (7 of 7), and surprise was higher on the answerable questions than on the others. Seven sentences and ten questions are not evidence.

In the third run two answers were correct but in the model's own words ("was built in 1931", "costs twelve dollars"), so they stayed Expected. A possible addition, not done: beside an Expected sentence, show the nearest sentence in the cited source, chosen by code. It would need its own label and its own gate.

## 2026-12-05 — the present did not carry (found by reading the loop, not by a run)

Two faults were found by reading the code and the G0 rows against the law, before any gate beyond G0 was frozen.

**1. Nothing Wake kept ever changed what it expected.** The expectation always came from the bare model. Kept sentences were only added to the sources for the answer step, like one more file. By the project's own reading, state that does not carry through time is not state, so the present did not exist as state. It was a diary. The gate then called G1 (Honest) would have tested a search tool.

**2. The measurement and the answer can disagree.** In the last G0 run the world moved the expectation by 34 bits on one question and 15 bits on another, and for both the answer step said "Not in the record." The surprise is measured and then not used: the model is asked to speak a second time and its words are string-matched. This is recorded here and not fixed yet. It is the next piece after this one.

Changed because of fault 1 (a design change, not a tuning step):

- **The expectation comes from belief and present together.** Kept sentences are proposed by shared uncommon words. A proposed sentence enters the expectation only if putting it in view moves the model's bare answer by at least 3 bits, in either direction. That is the surprise measure pointed at the present. The 3 bits were set equal to the keeping threshold before any run.
- **Surprise is measured against that expectation,** so something already kept does not count as a surprise again.
- **The record answers the present too.** A recalled kept sentence is checked against its file by string match. If the file is at hand and no longer says it, the sentence is let go. A file that is merely absent changes nothing.
- **Changed files are read again.** Before this, a file that was edited after `wake add` was never re-read.
- **Kept and met-again are told apart.** A sentence already in the present is refreshed, and the question that led back to it becomes one more way to recall it.
- **Recall ranks by closeness of association.** It used to multiply by the size of the original surprise, which let a large old surprise outrank the right sentence.
- **Within a conversation,** quotes met earlier enter only when they bear on the new question, by the same measure.

A gate was put in for it: **G1 Carries**. The later gates moved up one number (Honest is now G2, and so on).

Not changed: the G0 bars, questions, world and model. G0 runs on every change with the new loop.
