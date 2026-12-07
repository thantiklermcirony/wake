# PREREG — The same events pointed at by larger readers: is it the size or the act? (practice)

Written 7 December 2026, 05:38 UTC, before the run and after [ROLES-1](ROLES-1.md), whose rows I have read. Practice. Nothing `wake ask` runs is changed.

## Why

ROLES-1 gave two results that pull apart. A record of who, who else, when and whether, written by hand and joined to a question by a program, took away all five wrong answers the 1.5B mind gave on 123 questions and cost it one right one: 47 right and none wrong, against 48 and 5. And the 1.5B model could not make that record by pointing: 55 of the 75 parts the page has, none of 6 given as "he" or "It", "none" said for 1 of 11 parts the page does not give. With its record as the check the mind kept 26 right answers and 1 wrong.

What that does not say is why the pointing failed. If it is the size of the reader, there is a plain way on: a record is made once, when a page is first read, so a slower reader can make it and the small one can answer. If it is the act, a larger reader will not help and the act has to change. In the pointing study a larger reader chose the right sentence somewhat more often (65% at 1.5B, 80% at 7B) and used "none of these" better: whether it said none told a true question from a trick 0.90 of the time at 3B and 7B, and 0.72 at 1.5B. So there is reason to think size matters here. This run asks.

## What is tried

The 37 events of ROLES-1, the same spans, the same questions in the events' own words and the same-for-all wording, the same code ([gates/roles.py](../gates/roles.py), `run --records-only`). Nothing is changed in the act, the three faults of mine that ROLES-1 found included (an "it" in one question that can be read two ways; not offering "who else" what was taken for "who"; "Project Natal" marked wrong for Kinect), so that the readers can be set beside the 1.5B model line for line.

Four readers point out the records and are asked nothing else: Qwen2.5 0.5B, 3B and 7B, and Phi-3.5-mini (3.8B, another family). No reader answers a question here.

Each reader's records are then joined by the program to the same 123 questions, with the questions' parts as marked by hand. And each is used as the check on **the answers the 1.5B mind gave in ROLES-1**: an answer is given only where the reader's record does not object. That is the arrangement the result would be used in: one reader writes the record, the small mind answers.

## Known before the run

| the 1.5B mind's 48 right and 5 wrong answers, kept where the record does not object | right | wrong |
|---|---|---|
| the record written by hand | 47 | 0 |
| the record the 1.5B model pointed out | 26 | 1 |
| a record pointed out by the test model, which cannot read (0.2 MB) | 12 | 1 |

## Forecast

In the event's own words. The 1.5B column is what ROLES-1 counted.

| | 0.5B | 1.5B | 3B | Phi-3.5 | 7B |
|---|---|---|---|---|---|
| parts the page has, pointed right, of 75 | 38 to 52 | 55 | 48 to 62 | 54 to 67 | 58 to 70 |
| "he" and "It", of 6 | 0 to 1 | 0 | 1 to 4 | 2 to 5 | 3 to 6 |
| where the page does not say: it says none, of 11 | 0 to 4 | 1 | 5 to 10 | 3 to 8 | 4 to 9 |
| "someone reports it", of 5 | 0 to 1 | 0 | 0 to 3 | 0 to 3 | 1 to 4 |
| whole records right, of 37 | 3 to 10 | 12 | 12 to 22 | 13 to 24 | 16 to 27 |
| the same for all: right, every part, of 86 | 15 to 35 | 30 | 28 to 50 | 35 to 58 | 40 to 62 |
| the join alone: true and paraphrase right, of 63 | 15 to 28 | 31 | 28 to 42 | 30 to 44 | 34 to 48 |
| the join alone: swaps, open and denied answered, of 53 | 3 to 10 | 6 | 1 to 6 | 1 to 6 | 1 to 6 |
| **as the check on the 1.5B mind: right answers kept, of 48** | 14 to 26 | 26 | **24 to 36** | **27 to 39** | **30 to 42** |
| as the check: wrong answers let through, of 5 | 0 to 2 | 1 | 0 to 2 | 0 to 2 | 0 to 2 |

In a sentence: I expect size to help, most with "none" and with "he", and not enough. I expect the 7B reader's record to keep 30 to 42 of the 48, short of the 47 a right record keeps.

## What follows from each outcome

- **Some reader's record keeps 42 or more of the 48 right answers and lets through no more than one wrong one.** Then a larger reader can make the record when a page is first read. The next step is the one the other reader named, one event across four moments, with that reader writing the record once and the 1.5B mind answering, and the cost of the reading counted against ordinary retrieval.
- **The best keeps under 36.** Then size, at sizes that run on a plain machine, does not make the record, and the act has to change: a yes or no on whether the page gives the part at all, and a yes or no for each span, which is the act the mind's unit was made for.
- **Between 36 and 41.** Then neither, and what decides is which parts still fail: if it is "he" and "It" alone, that is one narrow step to add; if it is who did what to whom, it is the act.
- **The 7B reader does no better than the 3B.** Then it is not size.
- **No reader gets more than 2 of the 6 "he" and "It".** Then what a word stands for needs its own question, whatever else happens.

## What this is not

The same 37 events, chosen and marked by my hand, and I have read how the 1.5B model failed on each, so these ranges are not blind. The questions in the events' own words are still written by hand: this run does not touch who would write them. A 7B reader is 4.7 GB and slow on a plain machine; the seconds each record took on the test machines are in the record. Practice, on articles in use.
