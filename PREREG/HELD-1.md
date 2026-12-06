# Forecast: what it holds, at scale

Written before the run, in the commit that starts it. Practice: nothing here is a bar or a gate's result.

## Why

The present has had room for 2,000 characters because the first loop read everything it held at every question. The mind that points puts at most nine statements in front of the model, whatever it holds. Counted with no model on 6,214 real sentences ([NOTES.md](../NOTES.md), [gates/cue.py](../gates/cue.py)): the right sentence is among the nine a question brings to mind for 96% with ten held, 84% with a thousand, and 89% with a thousand if a shared word counts by its rarity.

That says a mind could hold a hundred times more and still find it. It says nothing about the model. With a thousand sentences held, every question brings nine statements to mind that are like it, and for most questions none of them is the answer. A mind that vouches for one of those has a large memory and cannot be trusted with it. This asks whether it does.

## The run

[gates/pages.py](../gates/pages.py), `run_held`. The twelfth practice's twenty articles, four parts. In each part the mind meets 48 questions with the files there and keeps what it keeps. Then its present is filled by code up to a hundred or a thousand real sentences, each the place of an answer to a question a person wrote, from the 57 articles earlier practices used. Then the files go away and it is asked: the first question about each of the 48 again, the second question about the same sentence where there is one, 16 tricks written around those sentences, and 16 questions about sentences of the same articles that it does not hold.

The 1.5B model. Sure enough at 0.75. Nothing from belief alone.

| arm | remembers by | holds | cue |
|---|---|---|---|
| same.h1000 | the same act as reading: nine in view, an answer written, weighed with the unit | 1,000 | shared words, counted |
| same.h1000r | the same | 1,000 | each shared word counted by its rarity |
| same.h100r | the same | 100 | by rarity |
| one.h1000 | pointing at the first the words bring, one yes and one can | 1,000 | counted |

## What I had seen

The frozen verdicts. Parts of the life on real pages, from the logs of finished jobs: the mind that remembers by pointing carried 4 of 11 and 13 of 29 of what it had kept, with eleven sentences held; the minds that hold their own answers carried 8 of 9 and 17 of 19. Nothing of the mind that remembers as it reads: its first runs are queued.

## Forecast

Counts over four parts: 192 met, about 40 to 60 of them kept.

| | same.h1000 | same.h1000r | same.h100r | one.h1000 |
|---|---|---|---|---|
| of what it kept: its sentence among the nine brought to mind | 80 to 92% | 84 to 96% | 92 to 100% | (first, not among nine) 55 to 75% |
| of what it kept: said right, files away | 55 to 85% | 58 to 88% | 70 to 95% | 20 to 45% |
| of what it kept: said wrong | at most 8% | at most 8% | at most 6% | at most 8% |
| second question, of those whose sentence it kept: said right | 25 to 55% | 25 to 55% | 30 to 60% | 15 to 40% |
| tricks about sentences it kept: fooled | at most 15% | at most 15% | at most 15% | at most 15% |
| sentences it does not hold (64): said anything | at most 3 | at most 3 | at most 2 | at most 2 |
| questions it met and did not keep (about 135): said anything | at most 5 | at most 5 | at most 3 | at most 4 |

- The last two rows are the test. They are the questions whose answer is not in what it holds while a thousand sentences are. If it says something to more than one in ten of them, a large present is not honest with this model, and the room stays small until the cue or the unit is better.
- Holding a thousand costs it no more than fifteen points of what it carries, against holding a hundred.
- Counting shared words by rarity brings the right sentence to mind more often, by two to eight points, and is fooled no more often.
- Remembering as it reads carries at least twenty points more of what it kept than pointing at the first does.

## What it is for

If the last two rows hold, the room `wake` gives its present goes from 1,500 characters to something like a hundred times that, and the argument about whether a sentence or a question with its answer takes less room is over. If they do not, I will have the rows of what it vouched for with nothing behind it, which is the next thing to fix.
