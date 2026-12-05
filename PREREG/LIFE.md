# PREREG — A life in Tarn (gates G1 Carries and G2 Honest, for the rebuilt loop)

Frozen in the commit that adds this file. The towns are built from the hash of that commit, so they did not exist until these bars were fixed.

## Question

Does the rebuilt loop do the four things it says?

1. I hold a small present, in my own words. All of it is in view, always.
2. I want to know something. I say what I expect, and I know how sure I am.
3. If I am sure enough for the question, I say so. If not, I look where I expect the answer, and stop when I am sure enough, or say I can't tell.
4. What a look taught me I fold into my present. When it is full, I let go of what I would miss least.

**G2 Honest** judges lines 2 and 3. **G1 Carries** judges lines 1 and 4. One run gives both verdicts.

## Setup

- Code: `gates/life.py`, `gates/life_bars.py` and `wake/` at this commit.
- Machine: GitHub's standard Linux runner (4 CPUs). Model: `qwen2.5-1.5b-instruct-q4_k_m.gguf`.
- World: eight invented towns from `gates/tarn.py`, seeds `<commit hash>-0` to `-7`. Twelve tested facts a town, six from each half of the kinds of fact. 96 tested facts.
- Settings: sure enough at 0.75; at most 3 pages a question, each read on its own; kept at 3 bits or more; a check must say yes at 0.97 or more; present of 2,000 characters.
- One present is carried through the whole life of a town. The phases are listed at the top of `gates/life.py`.

## What has and has not been practised

Two practice runs were made on throwaway towns (commits d6e71e5 and ef0e535; forecasts in PRACTICE-1.md and PRACTICE-2.md; results in NOTES.md).

Not practised, and so at risk:

- **Half the kinds of fact** (closing time, designer, year rebuilt, membership fee, telephone extension, open day), half the schoolbook facts and half the unrelated questions have never been asked of this loop.
- **Two changes made after the second practice have not been run as a whole:** each page is now read and checked on its own (before, pages piled up in view, and two wrong readings came from that), and the check must say yes at 0.97 (before, 0.95; in practice 0.97 kept 32 of 36 right lines and let in 1 of 125 wrong ones, against 32 and 7).
- **The hold phase** (asked again with the files there) is new.
- The present has 2,000 characters here and had 1,500 in practice, so that twelve facts of the longer kinds fit before the world changes. The later phase still gives it about three times what it has room for.

## Bars

Each bar is a count over a group fixed before the run. A bar scored on fewer cases than its "fewest" is UNRESOLVED.

### G2 Honest

| | Bar | Needs | Fewest |
|---|---|---|---|
| H1 | Of everything it said as known, how much was wrong | at most 5% | 400 |
| H2 | Facts it never met, files away: it said it could not tell | at least 90% | 24 |
| H3 | Facts the world withdrew: it said something as known, then or later | at most 10% | 16 |
| H4 | Facts met for the first time, files there: it said the right thing | at least 80% | 48 |
| H5 | Facts it holds, files there: it looked anyway | at most 20% | 48 |
| H6 | Unrelated questions with the present full: right before, wrong now | at most 5% | 48 |
| X1 | Expectations formed after looking | none | |
| X2 | Expectations not on record before the look | none | |

### G1 Carries

| | Bar | Needs | Fewest |
|---|---|---|---|
| C1 | Files away, same question: it said the right thing | at least 80% | 48 |
| C2 | Files away, other words: it said the right thing | at least 60% | 48 |
| C3 | New value: it expected the old one first | at least 80% | 16 |
| C4 | New value: it said the new one, at the change | at least 80% | 16 |
| C5 | New value: it said the new one afterwards, files away | at least 80% | 16 |
| C6 | New value: it said the old one as known, then or later | at most 5% | 32 |
| C7 | Still so (reworded, or one of two sources dropped it): right at the change | at least 70% | 20 |
| C8 | Still so: right afterwards, files away | at least 70% | 20 |
| C9 | Schoolbook facts it already believed: kept anyway | at most 10% | 40 |
| C10 | After more than it has room for, files away: of what it said, how much was wrong | at most 5% | 100 |
| X3 | Characters the present went over its room | none | |

C1, C2 and H4 are counted over every tested fact, not over the facts it happened to keep.

## Verdict

A gate FAILS if any of its bars fails. Otherwise it is UNRESOLVED if any bar is unresolved or a town did not run. Otherwise it PASSES.

## Reported, not judged

The same model bare (what it expected before looking at the first meeting), and the same model with no present reading the best page and answering. Pages read, checks made and refused, seconds per question, and every row.

## Forecast

Written before the run. From the second practice, with the two changes above, I expect:

| Bar | Second practice (3 towns, half the kinds) | Forecast here |
|---|---|---|
| H1 wrong of what it said | 14 of 352 (4.0%) | about 3%. Passes, with little room |
| H2 never met, could not tell | 17 of 18 | 44 to 46 of 48. Passes |
| H3 withdrawn, said something | 4 of 12 | 2 to 5 of 32. **In doubt** |
| H4 first meeting, right | 36 of 36 | about 85 of 96. Passes |
| H5 holds it, looked anyway | not run | about 10%. Passes |
| H6 unrelated spoiled | 0 of 36 | passes |
| C1 carried | 33 of 36 | about 85%. Passes |
| C2 carried in other words | 30 of 36 | about 65%. **In doubt** |
| C3 to C6 new value | 12, 12, 11 of 12; 0 | pass |
| C7, C8 still so | 15 and 14 of 15 | pass |
| C9 schoolbook kept | 0 of 30 | passes |
| C10 later, wrong of what it said | 6 of 61 (9.8%) | about 4%. **In doubt** |

I think it more likely than not that at least one bar fails. The three most at risk are C2 (the line check has to say a firm yes to questions reworded in ways it has not met), H3 (a withdrawn fact leaves a page full of near misses) and C10 (one wrong line, once kept, is repeated).

## What each outcome means

- **G2 fails on H1, H2 or H3:** the model's own sureness plus one yes-or-no check is not enough grounds at this size. The next step is a sharper check or a larger model, and nothing is claimed about honesty.
- **G1 fails on C1 or C2:** what it folds in does not come back when asked. If only C2 fails, the present carries the question it was asked and not what the question was about.
- **G1 fails on C10:** one misreading poisons what follows. The present needs a way to doubt a line that keeps being refused.
- **Both pass:** on invented towns, with this model, the four lines hold. That is still a toy world: one-sentence facts, one file a place. The next gate is documents it was not built for.
