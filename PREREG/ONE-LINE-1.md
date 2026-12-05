# Forecast: one line where the loop has five

Written 2026-12-05 about 18:40 UTC, while the ninth practice (commit 626cfe4) was still running and before any of its rows had been pulled or read. Committed before they were pulled. An analysis of rows that run was already making; nothing in the loop changes.

## The idea

The loop decides whether to say something it read with three separate lines: sureness at least 0.6, the second check at least 0.97, the three checks together (their plain mean) at least 0.90. Counting the standard and the line for belief it has five. Each was drawn by hand on a sample. They do not carry from one model to another.

All four numbers are bounded: each has a ceiling at 1. Bounded things do not add. Averaging them, or cutting each one separately, treats them as if they did. The fair way to combine bounded evidence about one thing is to add it in the coordinate where it does add: as odds. For a number p that is log2(p / (1 - p)), in bits. Two confidences combined this way follow the same rule as two velocities in relativity: (u + v) / (1 + uv), with u = 2p - 1.

So: add the four as odds (each capped at 0.001 from 0 and 1, about 10 bits), and draw one line.

## What the rows already in hand say

Two runs on dev articles took every number for every look (d0b19e5, 574d1c1). On those, for the small model:

- the one number orders right readings above wrong ones as well as or better than every other single number tried (0.910 and 0.906);
- with one line it gives 10 wrong where the loop's three lines give 8, at the same 66 right; and 10 where they give 13, at the same 69 right. The three lines were tuned on these articles. The one number was not;
- how often a look is right rises with the bits the same way on both sets: 35% and 39% at 10 to 15 bits, 58% and 56% at 15 to 20, 78% and 80% at 20 to 25, 96% and 93% at 25 to 30. One curve fits both: P = 1 / (1 + 2^-(0.18 E - 2.55)).

For the larger model the one number does as well as the three lines (6 against 7 wrong, 12 against 12), but its curve is not the small model's: it needs about 30 bits where the small one needs 19.

## Forecast for the new articles (training set, practice half, one accepted answer each)

Small model:

1. The one number orders right above wrong at 0.87 or more, and within 0.01 of the best other single number.
2. Right, by bits: 25 to 45% at 10 to 15; 45 to 65% at 15 to 20; 65 to 85% at 20 to 25; 85 to 98% at 25 to 30. A little lower than dev, because one accepted answer calls more right answers wrong.
3. The dev curve, unchanged, loses at most 0.56 bits a look (0.48 on dev).
4. The one line fixed now at 18.9 bits: 12 to 24% of what it says is wrong, with at least as many right answers as the loop's three lines give on the same rows less 5, and at most 4 more wrong.

Larger model, line fixed now at 29.7 bits: right answers within 8 of the three lines', wrong within 4.

## What would kill it

If right does not rise with the bits; or if for the small model the fixed line gives more than 30% wrong, or 15 fewer right answers than the three lines. Then the one line is something these 35 dev articles made, and it is dropped.
