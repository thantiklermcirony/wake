# Forecast: the asker's bits

Written before the rows it will be counted on existed in this repository. A study on records. No model is run. Practice: nothing here is a bar.

## The idea

A chance needs a mix: how many of the questions asked have an answer in the files, and how many only look as if they do. The unit was drawn on one mix, half of it tricks. I wrote hours ago that no observer can know the asker's mix, and that all it can promise is a bound on being fooled.

That is true from inside. But the mind is not alone. Every time it puts a sentence in front of the asker, vouched for or handed over, the asker can say yes or no. The asker is a view with another history, and by this project's own account that is the only thing that crosses a horizon. One yes or no is one bit from it.

So the mind keeps one number for the asker, added to where its unit starts. After each yes or no it moves that number to where the yeses and noes so far are most likely, held near zero by a prior two bits wide ([gates/asker.py](../gates/asker.py), `fit`). Nothing else changes: the same four numbers, the same unit, the same standard.

## What I had seen when the rule was written

The rule was written with two records open, and tried on both: the eleventh practice's rows and the frozen run's rows. On the frozen run's rows, played as three askers:

| asker | unit as fixed | hearing yes and no |
|---|---|---|
| every question has an answer (320) | vouched 109: 104 right, 5 wrong, 15.7 expected | vouched 222: 205 right, 17 wrong, 19.0 expected. Start moved +2.4 bits |
| the mix the unit was drawn on (800) | vouched 120: 104 right, 16 wrong, 17.5 expected | vouched 127: 109 right, 18 wrong, 18.0 expected. +0.1 bits |
| only tricks (320) | vouched 11, all wrong, 1.7 expected | vouched 0.1. Start moved -5.2 bits |

Right here means at the answer's sentence. That is what the rule was made on, so it proves nothing yet.

## The test

The twelfth practice's rows, on twenty articles nothing had read, are being counted by the machines as this is committed. I have not seen them. When they land, [gates/asker.py](../gates/asker.py) is run on them as it stands in this commit: `RESULT/practice/DOCS-13a2176-qwen-1.5b.one_rows.jsonl` and `...qwen-0.5b.one_rows.jsonl`. Twenty orders of the questions each, averaged.

## Forecast

For the 1.5B model:

| asker | forecast |
|---|---|
| every question has an answer (160) | Hearing yes and no it vouches for at least 1.6 times as many right places as with the unit fixed. Its count of wrong is within 5 of what its chances expect. No more than 12% of what it vouches for is wrong. The start moves by +1.5 to +3.2 bits |
| the mix the unit was drawn on (400) | The start moves by less than 0.6 bits either way. It vouches for within 15% of what it does with the unit fixed |
| only tricks (160) | It vouches for at most 1, where the fixed unit vouches for 4 to 14. The start moves by -3 bits or more |

For the 0.5B model, whose unit did not carry to new articles in the eleventh practice (8 wrong of 21): with every question answerable it vouches for at least 1.5 times as many right places, and its count of wrong comes within 5 of what its chances expect. With only tricks it vouches for at most 1.

## What would show it wrong

- If hearing the asker makes the share wrong among what it vouches for go over a quarter for the asker whose questions have answers, the one number is not enough and the yeses are being spent on being bolder, not on being right.
- If the start moves by more than a bit for the mix the unit was drawn on, the rule is chasing noise.

## What it is for

If it holds: `wake` asks "was that it?" after it shows a sentence, keeps the answers, and uses them. A yes to a sentence it only handed over is also a reason to keep that sentence, on the asker's word. The promise it can then make is the one a person wants: how often it has been right with them.

## Added 6 December, about 03:25 UTC: the result on the twelfth practice's rows, and the same thing live

**The test above held.** Run unchanged on the twelfth practice's rows: for the 1.5B model, with every question answerable, 79.5 right places vouched for where the fixed unit vouched for 41 (1.9 times), 8.9 wrong where its chances expected 8.2, the start moved +2.0 bits. On the mix the unit was drawn on the start moved -0.05 bits. Asked only tricks it vouched for 0.2 where the fixed unit vouched for 6. Every range for both models held ([NOTES.md](../NOTES.md)).

That was a count on a record: what the mind would have vouched for had it been told. Now the mind itself is told. [gates/docs.py](../gates/docs.py) with `--asker`: after each sentence it shows, vouched for or handed over, it is told yes or no by the marks that came with the question, and what it is told moves where its unit starts for the next question ([wake/asker.py](../wake/asker.py), in [wake/pointer.py](../wake/pointer.py)). The twelfth practice's twenty articles again, the 1.5B model, the one mind. Two runs of 160 questions, each one asker in one order: all the questions that can be answered, and all the tricks. Written before either has started.

| | counted on the record (twenty orders, averaged) | forecast, live, one order |
|---|---|---|
| answers only: right places vouched for, of 160 | 79.5 | 68 to 90 |
| answers only: wrong among what it vouched for, against what its chances expected | 8.9 against 8.2 | within 6 |
| answers only: where the start ends | +2.0 bits | +1.4 to +2.7 |
| tricks only: vouched for, of 160 | 0.2 | at most 3, all in the first thirty questions |
| tricks only: where the start ends | -4.7 bits | -3 or lower |

If the live count and the count on the record disagree by more than this, the difference is in the code that carries what it is told from one question to the next, and that is what to read.
