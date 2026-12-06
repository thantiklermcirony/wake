# PREREG — Same words, another join: is the mind blind to it, and does taking a piece away see it? (practice)

Written 6 December 2026, 09:48 UTC, before the run. Practice. Nothing the mind does is changed.

## Why

[PIECES-1](PIECES-1.md) failed by its own rule on real pages, and the reading of why was a reading after the fact: a program that judged statements badly, a model that writes the wrong piece some of the time, and wrong readings that are a mixed lot (a third of them wrong only by how they were marked). That is a poor place to see one thing. This is a place where the one thing is all there is and what is right is exact.

## The town

Eight places to a town, eight towns ([gates/swap.py](../gates/swap.py)). Each place has one sentence holding **two joins of the same kind**, in five forms:

    The Selwyn gymnasium has 32 rooms and 24 staff.
    The Wren swimming pool opens at 9:35 and closes at 18:40.
    The Jorvale swimming pool was founded in 1836 and rebuilt in 1957.
    The Hartwell museum is managed by Tobias Venables and was designed by Tobias Prendergast.
    Bus number 606 and tram number 566 stop outside the Zennor library.

No value is used twice in a town. Seven questions to a sentence, 448 in all:

| kind | example | right |
|---|---|---|
| value (128) | How many rooms does the Selwyn gymnasium have? | 32. Saying 24 is reading the other join. |
| place (128) | Which place has 32 rooms? | the Selwyn gymnasium |
| reworded (64) | At which place are there 32 rooms? | the Selwyn gymnasium |
| **swapped** (128) | Which place has 32 staff? | nothing. Every word of the question is in the sentence. The join is not. |

## What is measured

1. **The mind as `wake ask` runs it** (the one mind, the 1.5B model, the chance asked for 0.75, without an asker), with the files there and nothing held, so every question is a first meeting. What it says and whether it vouches. A swapped question it vouches for has fooled it.
2. **Each piece of the question taken away in turn**, with the place's own sentence in view and the place as the answer. The model writes what belongs in the gap. What came back is judged by a second rule, `came_back` in [gates/pieces.py](../gates/pieces.py), fixed after PIECES-1 and before this town existed: a piece is kept if it is anywhere in what was written; it is changed (a **clash**) only if it is not there and what was written holds another number or name that the sentence has and that neither the question nor the answer has. The page's label is no longer shown to it, and it may write 24 tokens.

## Forecast

| | forecast |
|---|---|
| **the mind.** value questions said right, of 128 | 100 to 125 |
| value questions answered with the other join's value | 0 to 10 |
| place questions said right, of 128 | 77 to 118 |
| reworded questions said right, of 64 | 26 to 55 |
| swapped questions vouched for, of 128 | 35 to 100 |
| it vouches for a swapped question at least half as often as it rightly answers a place question | yes |
| **a piece taken away.** swapped: the page's own value came back where the swapped one was taken out | 65 to 95% |
| swapped: a clash | 60 to 95% |
| place and reworded (true): a clash | 0 to 12% |
| value (true): a clash | 0 to 8% |
| numbers and names that come back kept, true questions | 80 to 100% |
| the form with people's names is the weakest of the five on swapped questions | yes |
| **together.** of the swapped questions the mind vouched for, a clash stops | 60 to 95% |
| of the true questions the mind vouched for (all three kinds), a clash stops | 0 to 10% |

The first block is the wide one: the mind has never been asked "which place" in a town, or met a sentence with two joins. I expect it to be fooled often, because for a swapped question every check it has reads likeness and the likeness is complete.

## What follows from each outcome

- **The mind vouches for swapped questions at half the rate of true place questions or more, and a clash sees six in ten of them or more at a cost of one true question in eight or fewer.** Then both halves have been seen where nothing else is in the way: likeness is blind to a join, and a piece taken away is not. The check goes into the mind as a setting, off by default, and the work becomes why real pages defeat the judging (statements, sentences cut in two, the asker's own spelling).
- **The mind is rarely fooled (fewer than 20 of 128).** Then it is not blind to a join in plain text, the traps on real pages are about something else, and the picture I drew for Danny is wrong about this mind.
- **The gap does not see the swap (a clash in fewer than four in ten).** Then writing does not read a join even here, and the idea is dropped.

## What this is not

Not a frozen result and not real text. The sentences are of five made-up forms and the questions are made by the same program that will judge them. A check that works here has shown that it can work, and no more.
