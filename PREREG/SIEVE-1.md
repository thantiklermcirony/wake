# PREREG — A second look that stands somewhere else (practice)

Written 6 December 2026, 08:25 UTC, before the run. Practice: nothing here is a gate's result, and nothing the mind does is changed by it. The looks are those of the two finished frozen runs on real documents (READS-1 and READS-2), whose rows have been read and whose articles are spent.

## Why

Counted on those rows ([gates/witnesses.py](../gates/witnesses.py), NOTES 6 December): the four numbers the mind takes about a reading are as alike as 1.93 independent ones. A veto by the weakest, a product of two, the words of the question the sentence lacks and the words that stand apart in it each add less than a hundredth of a bit to the plain sum. Another model of another family, shown the same page, is 0.82 alike and adds 0.016. Every one of those witnesses had the question and the sentence in view together, and from there a question that is only like the sentence looks like one it answers.

Living cells meet the same thing when they copy and do not get past it by fitting harder. They check again from somewhere else: a second site that sees only the part that could be wrong (the double sieve), a second step that has forgotten the first (kinetic proofreading), a scan for the one place where a pair does not sit flat (mismatch repair). Each check multiplies the one before because it does not stand where the first stood.

Read one by one, about a third of the 34 wrong readings the mind vouched for in those runs differ from the page at one place (seven by one word, three by how the same words are joined). That is the kind a second look aimed at one place could see. The classes are mine, by eye, fixed before this run in [gates/sieve_marked.json](../gates/sieve_marked.json).

## What is tried

The same 1.5B model looks again at each look the mind gave at least one chance in five: 787 looks, 443 read right, 224 on trick questions, 0.989 bits to know about each. But for one control, no second look puts the question asked beside the sentence. Code: [gates/sieve.py](../gates/sieve.py).

| second look | where it stands |
|---|---|
| `back` | The question read back. Shown only the sentence and the answer the mind gave, the model writes the question that sentence answers with that answer. It never sees the question asked. |
| `same_q` | The question asked and the question read back, no page in view: do they ask for exactly the same thing? |
| `site` | Only what differs, at the page: the words of the question asked that the question read back does not have, put to the sentence alone. Is all of that in it? |
| `left_site` | The same, for the words of the question that the sentence itself lacks, found by code. |
| `worst_site` | A forced choice where the first look asked yes or no: which few words of the claim fit the sentence worst? Those words are then put to the sentence alone. |
| `back_left` | By code: the share of the asked question's content words that the question read back does not have. |
| `misses` | **The control.** It stands where the first look stood, the question beside the sentence, and asks the other way round: does the question ask about anything the sentence does not say? If this adds as much as the others, what matters is the way of asking and not the place. |

## What is counted

- How alike each second look is to the mean of the mind's four numbers (correlation, in bits).
- What each adds to that mean, in bits a look, **carried**: the weights are fitted on one run's looks and tried on the other's, both ways. On these looks the mean of four alone gives 0.224 carried.
- At the line: how many right readings could be vouched for at no more wrong ones than the mind vouched for (30). Going by the mind's own chance with the best cut, that is 201 (it vouched for 198 at the line it was given).
- A veto at each second look, set on one run so that nine in ten of the right readings vouched for there pass, tried on what the mind vouched for in the other: which wrong ones it stops, by the runs' marking and by my classes.

## Forecast

| | forecast |
|---|---|
| the question read back ends with a question mark | 90% of looks or more |
| it has every content word of the question asked | 5 to 20% |
| seconds a look on the test machines | 8 to 25 |
| alike to the mean of four: `same_q` | 0.15 to 0.45 |
| `site` | 0.05 to 0.35 |
| `left_site` | 0.15 to 0.50 |
| `worst_site` | 0.00 to 0.30 |
| `back_left` | -0.45 to -0.15 |
| `misses`, the control (turned so that higher is better) | 0.40 to 0.75 |
| adds, carried, bits a look: `same_q` | +0.005 to +0.030 |
| `site` | +0.002 to +0.020 |
| `left_site` | +0.002 to +0.020 |
| `worst_site` | -0.002 to +0.012 |
| `back_left` | -0.002 to +0.010 |
| `misses`, the control | -0.002 to +0.012 |
| the five that stand somewhere else, together | +0.010 to +0.045 |
| and they add more than the control does alone | yes |
| the one that adds most | `same_q` |
| right readings at no more than 30 wrong, with the five together (201 by its own chance) | 198 to 225 |
| veto at `site`: tricks stopped, of 17 | 3 to 7 |
| wrong ones on questions that have an answer stopped, of 13 | 1 to 4 |
| my class "one word differs in the same place", stopped, of 7 | 2 to 5 |
| my class "same words, other connections", stopped, of 3 | 0 to 2 |
| my class "a careful person would too", stopped, of 7 | 0 to 2 |
| my class "marking", stopped, of 12 | 0 to 2 |

I have forecast too much for every add-on counted so far, so these ranges are set low. What I think most likely: the five together add between one and three hundredths of a bit, more than any rule at the same look did, and too little by itself to move the line.

## What follows from each outcome

- **The five together add 0.03 or more, and right readings at no more wrong ones rise by a tenth or more (221 or more).** The single second look that adds most goes into the mind as a setting, off by default, and is practised on practice articles it has not seen before anything frozen is spent on it.
- **The five together add less than 0.01.** At this size the model is not made a second witness to its own reading by moving where it stands. What is left is a reader with another history: the person asking, or a larger model as the second reader (which added 0.06 at the same look).
- **Between.** Say which place did the work, and whether one cleaner form of it is worth one more practice.
- **The control adds as much as the best of the five.** Then the gain, whatever its size, came from asking the other way round and not from standing somewhere else, and the reading from living cells has not been borne out here.

## What this is not

It is not a frozen result and it earns no gate. The looks were chosen by the mind's own chance, so nothing here says what a second look does for readings the mind gave almost no chance. The second reader is the same model. The classes of the 34 are one reader's. And the picture from living cells is a reason to try this, not evidence for it.
