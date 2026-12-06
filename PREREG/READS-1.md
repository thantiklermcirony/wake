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

Added 6 December 2026, about 00:55 UTC, in the commit that starts the run. Nothing above this line was changed.

**The loop that writes an answer and says it at the chance asked for**: `Wake(tare=...)` in [wake/mind.py](../wake/mind.py). For every page it reads it takes four numbers (how surely it would say the same words again; whether the page can answer the question at all; whether the sentence states this answer; whether the sentence says the question and answer written as one statement), adds them as odds, weighs the sum with the belief's one unit, and says the reading if its chance is 0.75 or more. It was practised in the eleventh practice's first part ([NOTES.md](../NOTES.md)).

**The unit** is fixed in [gates/units.json](../gates/units.json): one bit worth 0.2402, start -3.9368, drawn on every row in hand for this model (two sets of dev articles and the ninth, tenth and eleventh practices: 2,875 looks). It is the eleventh practice's unit (0.2492, -3.99) drawn again with that practice's rows added.

**Why this loop and not another.** On the eleventh practice's questions the hand-drawn lines were wrong in 26% of what they said, which would fail R1. The unit loop was wrong in 24%. Pointing is still in practice and I expect it to do worse at this standard.

### Forecast

| | Eleventh practice (the loop itself) | Each practice tried with a unit drawn on the others | Forecast here |
|---|---|---|---|
| R1 wrong, of what it said | 16 of 67 (24%) | 13% over five sets; 6%, 11%, 11%, 11% and 21% one by one | 11 to 23%. Passes |
| R2 share wrong against share expected | 24% against 15% | 13% against 15.5% | between 4 points under and 8 over. Passes |
| R3 plain questions about other articles | 0 of 80 | | 0 to 2 of 160. Passes |
| R4 tricks answered | 8 of 160 (5%) | | 3 to 8%. Passes |
| R5 said right, of what can be answered | 51 of 160 (32%) | 24%, 31% and 33% on the three practices | 23 to 36%. Passes |

I expect a pass and put it at about 3 to 1. The ways it does not:

- **R1 or R2 by a few points.** On the eleventh practice's twenty articles it was wrong in 24% and nine points over what it expected, one point inside each bar. Forty articles should lie nearer the middle of the five sets than twenty did. If they lie where the eleventh did, it fails.
- **Too few cases.** R1 and R2 need 100 things said. On a draw like the eleventh practice's it says about 134 to 800 questions, and on one like the ninth's about 90, which would leave both unresolved. About 1 in 7.
- **R5** on a draw like the ninth practice's (24% said) is close to its bar of 20% and should still pass.

Read by hand afterwards, I expect between a third and a half of what the scorer calls wrong on questions that can be answered to be right answers in other words, as in the tenth practice. That is reported and changes nothing in the verdict.
