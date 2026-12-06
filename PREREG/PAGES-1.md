# Forecast: a life on real pages

Written before the run, in the commit that starts it. Practice: nothing here is a bar or a gate's result.

## Why

Hours ago I was about to write that a present of the world's own sentences holds more than a present of questions and answers. In the towns it does: 33 sentences fit where 25 questions with their answers did, and that was the whole of the gap between the minds late in the life ([PRACTICE-12.md](PRACTICE-12.md)).

Then I measured a real page. In the towns a sentence is 55 characters and a question with its answer 79. On the eleventh practice's Wikipedia articles a sentence that holds an answer is 167 characters and the question with its answer 88. So in the same 2,000 characters there is room for 11 real sentences or 22 questions with their answers. **The towns flatter the sentence.** The life test is lived only in towns and cannot see this.

Real pages differ in a second way that runs the other way. One real sentence often answers several questions. A mind that kept its own question and answer has that answer. A mind that kept the sentence has everything the sentence says, asked for yet or not.

So what a mind should hold on real pages is an open question, and nothing in this project has asked it. [gates/pages.py](../gates/pages.py) asks it.

## The run

The twelfth practice's twenty articles (seed `practice-12`), in four parts. In each part a fact is one sentence of a page with a first question whose answer is in it, a second question whose answer is another thing in the same sentence, and where there is one a trick question people wrote around it.

| step | what is asked | files |
|---|---|---|
| meet | the first question, for 24 sentences | there |
| carry | the same question again | away |
| other | the second question, which it has never been asked | away |
| twin | the trick question about a sentence it met (8) | away |
| never | a question about a sentence it never met (8) | away |
| more | the first question for 24 more sentences | there |
| later | every first question so far (48) | away |

Sure enough at 0.75, at most two pages, a present of 2,000 characters. Nothing is said from belief alone, because a model may know these things already: what it says stands on what it holds or what it reads. The 1.5B model, four minds:

| mind | holds | reads a page by |
|---|---|---|
| lines | its question and answer | writing, checked against three lines (the loop that passed four frozen lives) |
| unit | its question and answer | writing, weighed with the unit |
| points | the world's sentence | pointing |
| one | the world's sentence | writing, weighed with the unit, said only at a sentence |

## What I had seen

Everything of the eleventh practice. Nothing of the twelfth, which is running. Of the two frozen runs ([READS-1](READS-1.md), [LIFE-5](LIFE-5.md)): that both had finished a minute before this was committed, and that the machines marked the reading run failed, which is either a bar not met or a job that broke. I had not opened either result, and no number of theirs is in this forecast.

## Forecast

Counts are over the four parts: 192 first meetings, 96 carried, 96 second questions, 32 tricks, 32 never met, 192 later.

| | lines | unit | points | one |
|---|---|---|---|---|
| meet: said right, of 192 | 50 to 80 | 50 to 78 | 25 to 50 | 48 to 78 |
| carry: said right, of those it kept | 85 to 100% | 85 to 100% | 65 to 95% | 45 to 80% |
| other: said right, of those whose sentence it still held | at most 10% | at most 10% | 25 to 55% | 25 to 55% |
| twin: fooled, of those whose sentence it still held | at most 3 | at most 3 | at most 3 | at most 3 |
| never: said anything, of 32 | at most 1 | at most 1 | at most 1 | at most 1 |
| later: said right, of 192 | 40 to 70 | 40 to 68 | 15 to 40 | 18 to 45 |
| later: let go by then, of what it kept | none | none | at most 15% | 15 to 40% |

What I expect, said plainly:

- **The second question is where the sentence pays.** The two minds that hold sentences answer at least five times as many never-asked questions as the two that hold their own answers, and at least a quarter of those whose sentence they hold.
- **The one mind carries less than I would like.** It finds a sentence with the answer it wrote and trusts it on four numbers. With the files away it has to find that sentence again from the question's words and trust it on one yes and one can. On real sentences that is a weaker witness than the one that let the sentence in. So I expect it to carry a smaller share of what it kept than the mind that holds its own answer does, and to have let go of a fifth or more of what it kept by the end, for want of room.
- **So on the questions it was asked, holding answers beats holding sentences on real pages, and on questions it was not asked it is the other way round.** If that is what comes back, the towns have been hiding a real trade, and the present needs rethinking for real pages before anything is frozen: the same act for remembering as for reading (written, weighed with the unit), room counted in something other than characters, or a shorter stretch of the world's words than a whole sentence.
- No mind says anything about a sentence it never met.

## What would change my mind

- If the one mind carries 85% or more of what it kept and is fooled by no more tricks than the others, the worry above is wrong and it goes forward as it is.
- If the minds that hold sentences answer fewer than one in ten second questions, a held sentence is not worth its length on real pages, and the present goes back to questions and answers there.
- If any mind is fooled by a third or more of the tricks about sentences it holds, remembering has a hole that reading does not, and that comes first.

## Added 6 December, about 02:08 UTC: a fifth mind, which remembers by the same act as it reads

Written before any result of this study was seen. The four minds above are still running. What I have seen since the forecast above: both frozen verdicts, and from the logs of the twelfth practice the one mind's life in four towns (47 of 48 first meetings, 37 of 48 in other words, 133 of 144 later, nothing wrong).

The worry written above is that the one mind lets a sentence in on four numbers and has to find it again on one yes and one can. The fifth mind takes that away. The few statements a question brings to mind are put in front of it together as a short page. It writes its answer, the statement that answer was read in is found by code, and the same four numbers are weighed with the same unit. Reading a page and remembering are then one act with one unit (`point={"read": "written", "recall": "written"}`, arm `qwen-1.5b.same`, token `[pages-same]`).

| | one (forecast above) | same |
|---|---|---|
| meet: said right, of 192 | 48 to 78 | the same as `one`, within 4 (it reads a page the same way) |
| carry: said right, of those it kept | 45 to 80% | 80 to 100% |
| other: said right, of those whose sentence it still held | 25 to 55% | 30 to 60% |
| twin: fooled, of those whose sentence it still held | at most 3 | at most 3 |
| never: said anything, of 32 | at most 1 | at most 1 |
| later: said right, of 192 | 18 to 45 | 28 to 55 |

- It carries more of what it kept than the one mind does, by 15 points or more.
- It is slower with the files away: five things asked of the model for each thing remembered, where pointing asks three.
- If it is fooled by more tricks than the one mind, that is the cost of seeing several statements at once, and the count will show it.

## Added 6 December, about 03:05 UTC: the fifth mind missed, and why; the sentence now remembers what it was asked

Written before this run. What I have seen: the whole of the first run from the logs of its sixteen jobs (in [NOTES.md](../NOTES.md) once the machines have written the record), and two of the four parts of the fifth mind, the one that remembers by the same act as it reads.

**The fifth mind's forecast missed.** I said it would carry 80 to 100% of what it kept. In two parts it carried 5 of 10, and later 9 of 22. No better than pointing.

Why, as far as the logs show. To be let in, a reading needs all four of its numbers near one. A sentence that got in at 76 in 100 with the page in front of the mind is weighed again from memory, with other things in view and a little noise in each number, and comes out at 70. What was chosen for clearing a line falls back under it when measured again. That is not a fault in how it remembers. It is what weighing the same thing twice does, and I should have seen it.

The two minds that hold their own question and answer do not have this, because they hold the question. Asked it again, they are not deciding anything.

**So the sentence now remembers the questions it has answered** ([wake/present.py](../wake/present.py), `asked`; [wake/pointer.py](../wake/pointer.py)). It still holds nothing in its own words: the sentence is the world's and the question is the asker's. Asked that very question again, the place is settled already, at the chance it had with the page in front of it, and all the model does is read the words off the sentence. One word different and it is weighed afresh as before.

The same mind otherwise, with the glance and the rule that a belief the files agree with is said. Arm `qwen-1.5b.same` again, token `[pages-same]`.

| | fifth mind as it was, two parts | forecast now, four parts |
|---|---|---|
| carry: said, of those it kept | 5 of 10 | 90 to 100% |
| carry: said right, of those it kept (a wrong reading kept is carried wrong) | | 80 to 98% |
| other: the second question, said right, of those whose sentence it held | 2 of 10 | 20 to 50% |
| twin: fooled, of those whose sentence it held | 0 of 3 | at most 2 |
| never: said anything, of 32 | 0 of 16 | at most 1 |
| later: said right, of 192 | 9 of 96 | 30 to 42 |

If it carries nine in ten of what it kept and still answers a fifth or more of the questions nobody asked, the trade the first run found is gone: it carries like a mind that holds answers and it holds what they cannot.
