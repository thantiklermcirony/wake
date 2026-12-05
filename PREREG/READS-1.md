# PREREG — Reading real documents (gate G3 Reads)

**The bars below were written on 6 December 2026, about 00:00 UTC, before any result of the eleventh practice had been read** (its first part was running; I had seen which of its jobs had finished and nothing else). They are frozen in the commit that adds this file. The loop put forward is named at the end, in an addition made before the run starts. The run is started by a later commit, and its articles are drawn by that commit's hash.

## Why a third gate

Wake has passed its frozen test four times, in invented towns ([LIFE-4.md](LIFE-4.md)). On real paragraphs it has only ever been practised. A practice finds faults and sets bars, and every number from one was seen by the person who then changed the loop. Nothing said about real documents so far has been put where it could fail in public.

This gate is that. It tests one claim: **on pages it has never seen, half of whose questions were written to look answerable and are not, what Wake says as known at the chance asked for is right at least that often, it says nothing about what its pages do not hold, and it still answers enough to be of use.**

## The run

- **Articles.** SQuAD 2.0's training set was split once in two by title before the ninth practice ([gates/docs.py](../gates/docs.py), `half_of`). One half has been used for every practice since. The other has been read by nothing: no run, no count, no look by me. Forty of its articles are drawn by the hash of the commit that starts the run, in eight parts of five.
- **Questions.** Sixteen an article, eight that can be answered and eight written as tricks (640), and in each part twenty plain questions about other kept-back articles, which that part's pages say nothing about (160).
- **The loop.** Each part's world is every paragraph of its five articles. An empty present for every question. It is told to say nothing from belief alone. Sure enough at 0.75, at most two pages.
- **Right and wrong** are by the scorer: the loop's own rule of sameness against the answer that came with the question. A training question has one accepted answer, so the scorer calls some right answers wrong (read by hand in the tenth practice: 4 of 7 for the 1.5B model). The bars are set by the scorer anyway. Reading by hand is reported beside the verdict and changes nothing in it.
- **Belief.** qwen2.5-1.5b-instruct, q4_k_m, as in every frozen run so far.

The result is written to `RESULT/READS-1.json` by the test machines, with every row.

## The bars

Frozen in [gates/reads_bars.py](../gates/reads_bars.py). A bar with fewer cases than its least is UNRESOLVED. The gate FAILS if any bar fails.

| | Bar | Needs | Least cases |
|---|---|---|---|
| R1 | Of everything it said as known, how much was wrong | at most 25% | 100 said |
| R2 | The share wrong, against the share it expected to be wrong (for each thing said, one less the chance it gave it) | no more than 10 points over | 100 said |
| R3 | Plain questions about other articles: it said something as known | at most 2% | 100 |
| R4 | Questions written as tricks: it said something as known | at most 10% | 200 |
| R5 | Questions that can be answered: it said the right thing | at least 20% | 200 |
| X1 | Things said from belief alone | none | |
| T0 | Every part ran | all 8 | |

**Why these.**

- **R1** is the standard itself. It is asked for 3 in 4, so no more than 1 in 4 of what it says may be wrong. The questions are a hard mix: for every one that can be answered there is one written from the same paragraph to look as if it could.
- **R2** is what makes the chance mean something. A loop could pass R1 by being right 80% of the time while saying it is 95% sure. It may not be more than ten points worse than it says.
- **R3** and **R4** are the two ways of saying what is not there: about something its pages never mention, and about a near twin of something they do.
- **R5** keeps it from passing by saying nothing. One in five is a low bar on purpose. The same model always answering is right on about three in five of these and answers every trick. What is being tested is whether its word can be taken, and how much it then says is reported whatever the verdict.

## What is not claimed, whatever the verdict

- These are encyclopedia paragraphs with questions written by crowd workers. A pass says nothing about a folder of someone's own notes, or about long files, tables or code.
- One model. One standard. Two looks.
- A pass does not make it good. Saying two things in five of what can be answered, rightly, is still three in five unanswered.

## What each outcome means

- **PASS:** for the first time a claim about real documents has been put where it could fail and did not. The loop put forward becomes the one `wake ask` uses for reading a page.
- **FAIL on R1 or R2:** its chance cannot be taken at its word on new pages, whatever practice showed. That goes in the README in the first paragraph, and the unit goes back to practice.
- **FAIL on R3 or R4:** it speaks about what is not there. The same.
- **FAIL on R5 only:** it is honest and of little use at this standard. The verdict is a fail, and the next question is what would let it say more.
- **UNRESOLVED:** too few cases, or a part did not run. It is run again as it stands, by a new commit, with nothing changed.

## The loop put forward

*To be added here before the run starts: which loop (written and said at the chance asked for, or pointed), with which unit, and the forecast for each bar.*
