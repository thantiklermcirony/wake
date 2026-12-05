# PREREG — A life in Tarn, fourth frozen run (gates G1 Carries and G2 Honest)

Frozen in the commit that adds this file. The towns are built from the hash of that commit. The first three runs and their results stay as they are (`RESULT/LIFE.json`, `RESULT/LIFE-2.json`, `RESULT/LIFE-3.json`: G1 passed all three; G2 failed twice, each time on one bar, then passed).

## The bars are not changed

Every bar is the second form's, number for number: [LIFE-2.md](LIFE-2.md) and `gates/life_bars2.py`, which this run is judged by. Same setup, same model and machine, eight new towns, sure enough at 0.75, at most 2 pages, kept at 3 bits, a present of 2,000 characters. The result goes to `RESULT/LIFE-4.json`.

## What changed in the loop since the third frozen run

Four things, each measured first and then practised ([NOTES.md](../NOTES.md), sixth to eighth practice). The loop's own code has not changed since the eighth practice (commit `574d1c1`).

1. **What it reads is asked three ways** before it is called read: can the page answer the question; does the sentence state the answer; does the sentence say the question and answer written as one statement. The second must be 0.97 or more and the three together 0.90 or more.
2. **A line of its present is asked the same three ways** before it is spoken from.
3. **A line is judged on the three together** (0.90), and no longer needs 0.97 on the second alone.
4. **An answer that stands on something that passed the checks needs four fifths of the sureness asked** (0.6 for 0.75).

## Forecast

| Bar | Third frozen run | Eighth practice (3 towns, half the kinds) | Forecast here |
|---|---|---|---|
| H1 wrong of what it said | 12 of 1,136 (1.1%) | 0 of 383 | 0 to 8 of about 1,150. Passes |
| H2 never met, could not tell | 48 of 48 | 18 of 18 | passes |
| H3 withdrawn, said something | 2 of 32 | 0 of 12 | 0 to 2 of 32. Passes |
| H4 first meeting, right | 89 of 96 | 36 of 36 | 88 to 96 of 96. Passes |
| H5 holds it, looked anyway | 7 of 96 | 0 of 36 | passes |
| H6 still says what it knew | 120 of 120 | 21 of 21 | passes |
| H7 unrelated, said wrong | 0 of 192 | 0 of 36 | passes |
| C1 carried | 88 of 96 | 36 of 36 | 88 to 96. Passes |
| C2 carried in other words | 73 of 96 (76%) | 34 of 36 | 76 to 92 of 96. Passes |
| C3 to C9 | passed | as before | pass |
| C10 later, wrong of what it said | 4 of 193 | 0 of 59 | passes |

I expect both gates to pass, and put it at about 4 to 1. Where it could fail: the fourth change lets an answer through at a sureness between 0.6 and 0.75. In practice nine such answers were said and all nine were right, on three towns with the easier half of the kinds of fact. Eight towns have about three times as many, and the harder half. If H1 or C10 fails it will be there.

## What each outcome means

- **Both pass:** the loop that writes an answer and checks it three ways has a frozen record in the towns. It is the mark a loop that points at the page must match before it replaces this one. It says nothing about real documents, where this loop answers about a third of what can be answered.
- **G2 fails on H1, or G1 on C10:** the lower line of sureness is not safe in the harder towns. The loop that passed stays the one at `79418f5`, and the line goes back to practice.
- **Anything else fails:** the rows will say why, and it is recorded as it falls.
