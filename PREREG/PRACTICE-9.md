# Forecast for the ninth practice: real documents it has never seen

Written before the run, in the commit that starts it. Practice: nothing here is a bar or a gate's result.

## Nothing changes in the loop

What changes is the articles. Every practice on real documents so far used the 35 articles of SQuAD's dev set, and three lines in the loop were drawn on them (0.97 on the second check, 0.90 on the three together, four fifths of the sureness asked). A frozen run needs articles this project has not seen, as the frozen towns are built from a hash nobody chose.

SQuAD's training set has 442 articles. They are split once in two, by title and nothing else ([gates/docs.py](../gates/docs.py), `half_of`). This run, and any later practice, reads one half. The other half is read only by a frozen run.

One thing makes these numbers not comparable with the earlier ones. A training question has one accepted answer, where a dev question has three or more. Right and wrong are checked by comparing words, so more right answers will be called wrong here.

## Forecast

| | small, dev, last run | forecast | larger, dev, last run | forecast |
|---|---|---|---|---|
| said right, of what can be answered | 43% | 34 to 42% | 59% | 48 to 58% |
| wrong, of what it said (half the questions tricks) | 16% | 15 to 23% | 20% | 17 to 26% |
| said something to an off-topic question | 0 of 80 | at most 2 of 80 | 2 of 40 | at most 3 of 40 |
| wrong, of what it said to plain questions | 1 of 70 | 3 to 9% | 4 of 51 | 6 to 14% |

Read by hand, at least half of the small model's "wrong" answers to plain questions will be right answers that the one accepted wording does not match.

Counted again on these rows, the sureness line at 0.6 against 0.75 adds at least 8 right answers for at most 3 wrong (small) and at least 4 for at most 3 (larger).

## What it is for

The first frozen bars for real documents, with plain questions and trick questions counted apart, set a little outside what this run and the dev runs gave and then run on the half kept back.

## What would change the plan

If, for the small model on these articles, more than 25% of what it says on the trick set is wrong, or more than 10% of what it says to plain questions, then lines drawn on 35 articles do not carry to new ones. That would mean more practice on this half before any bars.
