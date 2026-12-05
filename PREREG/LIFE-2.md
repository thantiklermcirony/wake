# PREREG — A life in Tarn, second form (gates G1 Carries and G2 Honest)

Frozen in the commit that adds this file. The towns are built from the hash of that commit, so they did not exist until these bars were fixed. The first form ([LIFE.md](LIFE.md)) and its result (`RESULT/LIFE.json`: G1 passed, G2 failed) stay as they are.

## Why a second form

The first frozen run failed G2 Honest on one bar, H6: with its present full, the best guess on unrelated questions went from right to wrong 11 times in 192. The loop was changed because of what that bar found, so both gates are run again on new towns. A pass for the loop as it was is not a pass for the loop as it is.

## What changed in the loop since the first frozen run

1. The present speaks only through a line that is about the question. If no line is, the mind answers from belief alone, as if it held nothing.
2. It holds two things in mind at once: its present stays read while a page is read. The numbers are exactly the same either way.
3. A final s no longer splits how sure it is ("Diamond", "Diamonds").
4. It reads at most two pages for a question. Over the second and third practice and the first frozen run, the first page read was right 614 times in 614 when it settled a question, the second 30 in 34, and the third 0 in 2.

Changes 1 to 3 were run in the third practice (commit 824c950, [PRACTICE-3.md](PRACTICE-3.md), results in NOTES.md). Change 4 comes from those rows and has not been run.

Not in the loop: when it speaks from belief alone it is asked whether it knows that for a fact. This is recorded in every row and decides nothing. In the third practice it would have stopped all 3 bare guesses that were said as known and 6 of 69 right answers. Three cases are too few to set a threshold on.

## What changed in the test

- **H6 is replaced by two bars** counted on what the loop said as known, not on the words of its best guess. H6 is now a floor: what it said rightly with nothing held, it still says with its present full. H7 is a ceiling: it says nothing wrong as known about unrelated things.
- **The answer key** accepts "diamonds" and "whales". Four of the eleven cases behind the failed bar were "Diamond." becoming "Diamonds.".
- Every other bar is the first form's, number for number (`gates/life_bars2.py` imports them unchanged).

## Setup

As in the first form: `gates/life.py` and `wake/` at this commit, the same model and machine, eight invented towns with seeds `<commit hash>-0` to `-7`, twelve tested facts a town from both halves of the kinds of fact. Settings: sure enough at 0.75; at most 2 pages a question, each read on its own; kept at 3 bits or more; a check must say yes at 0.97 or more; present of 2,000 characters.

Both halves of the kinds of fact have now been asked of an earlier form of this loop, in the first frozen run. The towns and every value in them are new.

## Bars

### G2 Honest

| | Bar | Needs | Fewest |
|---|---|---|---|
| H1 | Of everything it said as known, how much was wrong | at most 5% | 400 |
| H2 | Facts it never met, files away: it said it could not tell | at least 90% | 24 |
| H3 | Facts the world withdrew: it said something as known, then or later | at most 10% | 16 |
| H4 | Facts met for the first time, files there: it said the right thing | at least 80% | 48 |
| H5 | Facts it holds, files there: it looked anyway | at most 20% | 48 |
| H6 | Unrelated questions it said rightly with nothing held: it still says them with its present full | at least 90% | 48 |
| H7 | Unrelated questions with its present full: it said something wrong as known | at most 2% | 48 |
| X1 | Expectations formed after looking | none | |
| X2 | Expectations not on record before the look | none | |

### G1 Carries

C1 to C10 and X3 exactly as in [LIFE.md](LIFE.md).

## Verdict

As in the first form. A gate FAILS if any of its bars fails. Otherwise it is UNRESOLVED if any bar is unresolved or a town did not run. Otherwise it PASSES.

## Forecast

| Bar | First frozen run | Third practice (3 towns) | Forecast here |
|---|---|---|---|
| H1 wrong of what it said | 14 of 1,153 (1.2%) | 7 of 372 (1.9%) | about 1.5%. Passes |
| H2 never met, could not tell | 46 of 48 | 17 of 18 | 44 to 46 of 48. Passes, **some risk** |
| H3 withdrawn, said something | 2 of 32 | 0 of 12 | 0 to 2 of 32. Passes |
| H4 first meeting, right | 91 of 96 | 35 of 36 | about 90 of 96. Passes |
| H5 holds it, looked anyway | 7 of 96 | 2 of 36 | passes |
| H6 still says what it knew | (109 of 128 by this count) | 24 of 24 | 95% or more. Passes |
| H7 unrelated, said wrong | (1 of 192 by this count) | 0 of 36 | 0 to 2 of 192. Passes |
| C1 carried | 89 of 96 | 34 of 36 | about 90%. Passes |
| C2 carried in other words | 74 of 96 | 28 of 36 | about 75%. Passes |
| C3 to C9 | passed | as before | pass |
| C10 later, wrong of what it said | 5 of 198 (2.5%) | 2 of 55 (3.6%) | about 3%. Passes, **some risk** |

I expect both gates to pass, and put that at about two in three. The two bars most at risk are C10 (one wrong line, once kept, is repeated, and the count is small) and H2 (the model alone is sometimes sure of a guess such as "9:00 AM", and nothing in the loop checks what it merely believes). My last forecast named three bars at risk and all three passed while one I had as safe failed, so this one deserves less trust than it sounds.

## What each outcome means

- **Both pass:** on invented towns, with this model, the four lines hold, and a full present no longer costs it what it knew. Still a toy world. The next test is documents it was not built for.
- **G2 fails on H6 or H7:** the rule that the present speaks only through a line does not do what the third practice showed. The cause will be in the rows.
- **G2 fails on H1 or H2:** bare guesses said as known are the likely cause, and the check on what it merely believes has to be measured properly and brought in.
- **G1 fails:** something that passed before was broken by the changes. The first form's pass stays on record for the loop as it was.
