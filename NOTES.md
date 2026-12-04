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
