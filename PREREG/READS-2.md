# PREREG — Reading real documents, second frozen run: one mind (gate G3 Reads)

Frozen in the commit that adds this file. The articles are drawn by the hash of that commit from the half of SQuAD 2.0's training set that nothing here reads but a frozen run, leaving out the forty the first run read ([gates/spent_frozen.json](../gates/spent_frozen.json)): their rows have been read by hand and can test nothing again. 101 usable articles are left, and this run takes forty.

## The bars are not changed

[READS-1.md](READS-1.md) and `gates/reads_bars.py`, number for number: R1 to R5, X1, all eight parts. 320 questions that can be answered, 320 written as tricks, 160 plain questions about other articles. Sure enough at 0.75, two pages at most, nothing from belief alone. The result goes to `RESULT/READS-2.json`. The first run's result stays as it is.

## What is different: the mind

The first run was passed by the loop in [wake/mind.py](../wake/mind.py) with the model's unit in place of its hand-drawn lines. That loop has not lived a frozen life. This run is read by the one mind put forward for both tests ([LIFE-6.md](LIFE-6.md), [wake/pointer.py](../wake/pointer.py)). It reads a page as that loop does, with the same unit ([gates/units.json](../gates/units.json), 0.2402 and -3.9368). What differs on a page:

1. What it says has to be at a sentence: the one its answer's words are in, or the one nearest the statement it writes of the answer.
2. Not sure enough, it hands over the nearest sentence. That is counted and reported. It is not a bar.

Each question is asked with nothing held, so how it remembers has no part here.

## Forecast

| bar | first frozen run (the loop that writes, with the unit) | twelfth practice (this mind, twenty new articles) | forecast here |
|---|---|---|---|
| things said as known | 123 of 800 | 49 of 400 | 85 to 135. **Under 100 leaves R1 and R2 unresolved** |
| R1 wrong, of what it said | 21 of 123 (17%) | 11 of 49 (22%) | 12 to 25%. Passes, with little room at the top |
| R2 share wrong against share expected | 2.4 points over | 8.4 points over | from 2 under to 9 over. Passes, with the least room of any bar |
| R3 plain questions about other articles | 0 of 160 | 0 of 80 | 0 to 2 of 160. Passes |
| R4 tricks answered | 11 of 320 (3.4%) | 6 of 160 (3.8%) | 2 to 7%. Passes |
| R5 said right, of what can be answered | 102 of 320 (32%) | 38 of 160 (24%) | 22 to 35%. Passes |
| X1 said from belief alone | 0 | 0 | 0 |

Reported and not bars, by the answer's sentence and with no wording compared:

| | first run's record, counted afterwards | twelfth practice | forecast here |
|---|---|---|---|
| the right sentence in front of the asker, vouched for or handed over, of 320 that can be answered | 237 (74%) | 107 of 160 (67%) | 62 to 78% |
| plain questions about other articles: a sentence handed over, of 160 | 5 | 4 of 80 | at most 10 |
| tricks: a sentence handed over, of 320 | 159 | 76 of 160 | 40 to 55% |

I put a pass at about 3 to 2. It reads a page exactly as the loop that passed did, so the bars it can miss are the ones chance decides on forty new articles:

- **Too few things said.** The twelfth practice said 49 in 400 questions, which is 98 in 800. One draw in four like that one leaves R1 and R2 unresolved, and unresolved is not a pass.
- **R2.** In two of three practices its count of wrong ran eight or nine points over what its chances expected, and the bar is ten. In the first frozen run it ran 2.4 over.

No reading whose words were in no sentence came up in the twelfth practice, so the rule that places such an answer by its statement has run with a real model only in the towns, where it never fires. It fired for 3 of 123 things said in the first frozen run. If it misplaces one here, that is one wrong place in what is reported, and nothing in the bars, which count the answer.

## What each outcome means

- **Pass, and the sixth frozen life passes:** one mind has passed every frozen test this project has, and `wake ask` runs it.
- **R1 or R2 fails:** its chance cannot be taken at its word on these forty articles though it could on the first forty, and the README says so in its first paragraph. The unit, the place rule and the forty articles are then what to read.
- **Too few things said for R1 and R2 to be judged (under 100):** unresolved, as the bars say. It is not run again on other articles to get a verdict.
