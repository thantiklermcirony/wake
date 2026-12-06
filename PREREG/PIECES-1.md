# PREREG — Does the page give the question back, whichever piece is taken away? (practice)

Written 6 December 2026, 09:27 UTC, before the run. Practice: nothing here is a gate's result and nothing the mind does is changed. The looks are the same 787 as in [SIEVE-1](SIEVE-1.md): those of the two finished frozen runs on real documents that the mind gave at least one chance in five.

## Why

SIEVE-1 added nothing, and I had built it on the wrong thing. I had written that what a fact is lies in its connections and not in its parts, and then tested parts: the words of the question that the sentence lacks, put to the model with a yes or no. Danny pointed it out, with another reader's replay of the frozen rows that showed the same: taking the shared words away removes the very evidence that matters. In "which transit has 19 buses", asked of a page that says "19 routes, 53 buses", every word is on the page. What is not on the page is the join.

A rewording changes the words and keeps what is joined to what. A trick keeps the words and changes one join. Every check the mind has reads how alike the question and the sentence are, and likeness is the same under a change of join. That is a blind symmetry in the sense of the observer page, and it is why four witnesses, a fifth asked the other way round, three more from other places and a second model were all one witness.

The mind already has an instrument that is not blind to a join. Reading takes one piece of the question away, the answer, and lets the page give it back in writing. It has only ever been done to that one piece. **A fact is what the page gives back whichever piece is taken away.** Numbers and names are what a rewording leaves alone, so for those a program can say "different" without the model's opinion.

## What is tried

For each look ([gates/pieces.py](../gates/pieces.py)):

- **Pieces.** The numbers, the names and the other content words of the question are found by code (at most five; numbers and names first). Each in turn is left out of the question. With the sentence and the mind's answer in view, the model writes the words that belong in the gap. What it writes is compared with what was asked by code: **kept** (the piece came back), **changed** (a number came back as another number, a name as another name: a **clash**), **unlike** (other words came back: a rewording or a difference, and a program cannot say which), **silent** (nothing, or only the answer again).
- **Copy.** In one writing: "Write the question again so that it agrees with what you have just read. Keep every word that already agrees, and change only the words that do not." Set beside the question asked by code.

No yes or no is asked of the model anywhere. 69% of the looks have a number or a name in the question; there are 3.9 pieces a look.

## What is counted

- What comes back, by kind of piece, for right readings, for wrong readings on questions that have an answer, and for tricks.
- How often a look has a clash, for each of those.
- What the numbers are worth in bits a look, added to the mean of the mind's four, **carried** from one run's looks to the other's (the mean of four alone: 0.224).
- What a veto on a clash would have stopped among the 228 readings the mind vouched for, by the runs' marking and by my classes ([gates/sieve_marked.json](../gates/sieve_marked.json), fixed before SIEVE-1).
- For the ten wrong readings I classed as differing from the page at one place: read from the record, whether the page's own word for that place is what came back.

## Forecast

| | forecast |
|---|---|
| seconds a look | 4 to 9 |
| numbers that come back, right readings | 60 to 85% |
| names that come back, right readings | 60 to 85% |
| other words that come back, right readings | 35 to 60% |
| numbers that come back, tricks | 40 to 70% |
| names that come back, tricks | 50 to 75% |
| looks with a clash: right readings | 5 to 15% |
| looks with a clash: tricks | 15 to 35% |
| looks with a clash: wrong, on questions that have an answer | 10 to 30% |
| alike to the mean of four: the share of pieces kept | 0.25 to 0.50 |
| alike to the mean of four: a clash | -0.30 to -0.10 |
| adds, carried, bits a look: a clash | +0.003 to +0.025 |
| the share kept | +0.003 to +0.030 |
| everything from the pieces together | +0.005 to +0.035 |
| the copy | -0.003 to +0.015 |
| pieces and copy together | +0.005 to +0.040 |
| right readings at no more than 30 wrong, with the pieces (201 by its own chance) | 199 to 218 |
| a veto on a clash, among the vouched: right ones stopped, of 198 | 6 to 24 |
| tricks stopped, of 17 | 3 to 7 |
| wrong ones on questions that have an answer stopped, of 13 | 1 to 4 |
| my class "one word differs in the same place", of 7 | 2 to 4 |
| "same words, other connections", of 3 | 1 to 2 |
| "a careful person would too", of 7 | 0 to 2 |
| "marking", of 12 | 0 to 2 |
| the copy leaves every piece alone: right readings | 30 to 60% |
| the copy leaves every piece alone: tricks | 20 to 50% |
| the copy changes a number or a name: right readings | 2 to 10% |
| the copy changes a number or a name: tricks | 8 to 25% |
| of the ten differing at one place, the page's own word for that place came back | 4 to 7 |
| "19" taken out of "what transit has 19 buses": what comes back | 53 |

One case will be missed by the way pieces are cut and is not counted against the idea: "Emperor Khuden" is one name to the program, and a name of several words counts as come back when its last word has.

I have forecast too much for every add-on tonight. What is different here is the instrument: writing, compared by code, where every earlier check was a yes or no.

## What follows from each outcome

- **A veto on a clash stops a quarter or more of the wrong readings the mind vouched for (8 or more of 30) and no more than one right one in twenty (10 or fewer of 198).** Then the page does give a join back at this size. The check goes into the mind as a setting, off by default, and is practised on practice articles it has not seen before anything frozen is spent on it.
- **A clash is no commoner among tricks than among right readings (less than one and a half times).** Then writing does not read a join here either, and what is left is a reader with another history: the person asking, the pages' own usage, time.
- **Between.** Say which kind of piece carried it (numbers or names), what the false clashes were, and whether a cleaner cut of the pieces is worth one more practice.

## What this is not

Not a frozen result. The looks were chosen by the mind's own chance and their rows had been read, including by me when I classed the wrong ones. The pieces are cut by a simple program that will cut some questions badly. And one run on one model says nothing yet about questions whose pieces are spread over several sentences, which is where most of a person's own questions live.
