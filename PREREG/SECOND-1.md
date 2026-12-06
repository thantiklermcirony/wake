# PREREG — Where the question itself points: one more sentence of the same page (practice)

Written 6 December 2026, 20:55 UTC, before the run. Practice. What `wake ask` runs is not changed: the setting is off unless asked for. The line stays at 3 in 4. The licence stays off.

## Why

After [SWAP-2](SWAP-2.md) I wrote that in plain text the mind's own four numbers already tell a rewording from a change, and that what it loses is the line. Danny read the pushed rows and found what that averaged away. I checked his counts against the rows and they hold.

- Pair each true reworded question with the false question that uses the same name or number in another role. The mind ranks the true one higher in 108 of 128 pairs, not 98.6%: my figure ranked only readings that were already at the right sentence.
- In 17 of the 20 pairs it gets the wrong way round, it reached the right page and never weighed the sentence that answers the question. Where both readings were at that sentence the true one won 77 of 80 (83 of 86 by my matching of sentences).
- Lowering the line to 0.60 releases 97 right and 9 wrong in the towns. On the two frozen runs on real documents it releases 91 right and 43 wrong by his replay (96 to 100 right and 36 or 37 wrong by mine, depending on which readings are counted). The line is not the thing to move.

The mechanism, read in the rows. The mind reads a page by writing an answer and then finds the sentence that answer was read in ([`sentence_of`](../wake/mind.py)). Asked "Which place employs 52 people?" with the page in view, it wrote "Tarn", the name of the town, which stands in the sentences around the one that matters. The sentence found from "Tarn" is a sentence about the town, and that is what was weighed. 54 of the 256 true "which place" and reworded questions never had the answering sentence weighed: 49 from a wrong first answer, 5 from a right answer placed in another sentence.

Danny's call for this run, which is what is built here: hold the line at 0.75; give the mind one additional candidate sentence from the same page; choose it from the question and the page with the first answer hidden; keep the verifier as it is; compare at equal reading cost, on fresh towns and on real pages, with the supporting sentence's position varied; and count three things apart: whether it found the right sentence, whether it gave the right answer, and whether it vouched for a false one. In his words, the licence "fed an answer back into the check and counted the echo as evidence", and this asks instead whether the mind "can recover by looking at a different part of the world it already has in view".

## What is tried

One setting of the mind, `point={"second": True}` ([wake/pointer.py](../wake/pointer.py), `_other_place`):

1. A page is read as now: an answer is written with the page in view, the sentence it was read in is found, the four numbers are weighed with the unit, and it is vouched for at 3 in 4 or more.
2. If it is not vouched for, the question is asked where it points on that page, the way a place is chosen everywhere else in the mind: the sentence sharing the most of the question's words, and among several that share as many, the belief pointing. The answer just written is not shown to that choice.
3. If that is a sentence other than the one just weighed, it is read by itself, as a page of one sentence, with the same four numbers, the same unit and the same line. The first answer is not shown to this reading either.
4. If it is the same sentence, nothing more is read on this page and the next page is read as now.
5. The sentence read alone takes the place of the next page. Two readings at most, with the setting or without it.

Three choices in that, made before any result, and why.

- **Chosen by words, with the belief only breaking ties.** The pointing study counted it: on the answer's own page, the sentence sharing most words with the question was the answer's sentence for 61 of 80 questions, the 1.5B model's own choice among numbered sentences for 52, and the choice of a model five times its size for 64.
- **Nothing more where the question points at the sentence already weighed.** The other design would read the runner-up there, a sentence the question does not point at, and give up the next page for it. Looking again at the same sentence was measured in [SIEVE-1](SIEVE-1.md) from five other standpoints, and together they added nothing (-0.013 of a bit).
- **Cost is counted in readings, and tokens are counted beside it.** A sentence read alone is a much shorter reading than a page, so at two readings each the mind with the setting should read fewer tokens.

Two minds, the same questions ([gates/second.py](../gates/second.py) sets them side by side):

- **off**: the one mind as the second frozen run on real documents had it.
- **on**: the same with the setting.

Two sets of questions:

- **Towns** (seed `practice-second-1`, eight towns, 640 questions; [gates/swap.py](../gates/swap.py) `--second`). The same five forms of two-join sentence and the same ten questions to a sentence as SWAP-2: 128 asking for a value, 128 asking which place, 128 asking which place in other words, 128 swapped, 64 + 64 about something the sentence does not speak of. A page is now five sentences. Four say nothing any question asks about, and up to three of those name the town. The sentence that answers stands first, in the middle or last, in turn, so that every form stands in every place (21, 22 and 21 pages).
- **Real pages** (seed `practice-13`, the practice half of the SQuAD training articles; [gates/docs.py](../gates/docs.py) `--second`). Forty articles that no practice has read: every article in either list of [gates/seen_articles.json](../gates/seen_articles.json) is left out, and none is in the frozen half. 800 questions with the mix of the frozen runs: 320 that can be answered, 320 written to look answerable, 160 about other articles. The annotated sentence stands first in its paragraph for 96 of the 320, inside for 156, last for 56, and is the whole paragraph for 12.

What is counted, for each mind on each set:

- **Found the right sentence**: for a question that can be answered, one of its readings was at the sentence that answers it (the two-join sentence of the place; the annotated sentence of the paragraph). A sentence read alone counts whether or not an answer was placed in it.
- **Gave the right answer**: it vouched, and what it said is right (in towns by the value or the place; on real pages by the scorer the frozen runs use).
- **Vouched for a false one**: it vouched for a wrong answer, or for anything at all where there is no answer.

Then side by side, question by question: what the setting gained and what it lost. By where the answering sentence stands. And the sentences read alone, counted by themselves: how many, how many were the right sentence, how many were vouched for, right and wrong.

Two more minds are counted from the two arms without being run. This is exact if the first reading of a page is the same in both arms, which is reported.

- **Only where the page can answer**: the second sentence is read only where the first reading's own number for "can this page answer the question" is 1 in 2 or more. Otherwise the next page.
- **One reading more**: the second sentence, and then the next page as well. Three readings at most, so not at equal cost in readings. Its tokens are an estimate.

## What the frozen rows already say

Read before writing the forecast, without a model: the rows of the two finished frozen runs on real documents, whose articles are spent, and the paragraphs of those articles. Exploration. It is here because it is where my forecast comes from.

Where the 640 questions that can be answered went:

| | questions | |
|---|---|---|
| said right | 194 | 30% |
| said wrong | 17 | 3% |
| **at the annotated sentence, read right, and under the line** | **252** | **39%** |
| at the annotated sentence, read wrong, under the line | 56 | 9% |
| its paragraph read, the annotated sentence never weighed | 45 | 7% |
| its paragraph never read | 76 | 12% |

So on real pages the loss this run goes after is the 7%. The largest is still a right reading at the right sentence that is not vouched for (middle chance 0.53).

What the setting could reach and what it would cost there, by the rule above:

- Of 42 questions whose paragraph was the first page read and whose annotated sentence was not weighed, the question's words point at the annotated sentence alone for 23 and at it among others for 5.
- 17 right answers were vouched for on the second page. For 13 of them a second sentence would have been read in its place.
- A second sentence would have been read for 643 of the 1,393 questions not vouched for at the first reading: 179 that can be answered, 255 tricks (63 of them at the sentence the trick was built on) and 209 about other articles.
- The first reading's "can" divides these. At 1 in 2 or more: 25 of the 28 it could reach, 8 of the 13 it would lose, and 257 of the 643 sentences read (8 of the 209 for questions about other articles).

In the towns of this run, without a model: the question's words point at the answering sentence alone for 367 of the 384 true questions and at it among others for 17. For the 256 false questions they point at the sentence the question was built on, alone for 230 and among others for 26. So wherever a first answer is drawn away, true question or false, the sentence read alone will nearly always be that one.

## Forecast

**Towns** (640 questions, 384 that can be answered).

| | forecast |
|---|---|
| **as it is.** found the right sentence, of 384 | 300 to 350 |
| gave the right answer, of 384 | 170 to 225 |
| vouched for a false one, of 640 | 0 to 4 |
| readings a question | 1.5 to 1.75 (a town often has no second page with a word of the question) |
| **with the second sentence.** found the right sentence, of 384 | 370 to 384 |
| right answers it has and the mind as it is has not | 10 to 42 |
| right answers the mind as it is has and it has not | 0 to 4 |
| vouched for a false one, more than as it is | 0 to 3 |
| where the first reading missed the sentence and one was read alone: it was the right sentence | 90% or more |
| of those, vouched for and right | 20 to 55% |
| readings a question, more than as it is | 0.02 to 0.25 |
| the first reading the same in both arms | 97% or more |
| counted only where both made as many readings: the gain in right answers | at least half of the whole gain |
| **by where the sentence stands.** with the setting, found the right sentence | within 4 points of each other, first, middle and last |
| as it is, found the right sentence least often | where it stands in the middle (a guess from how such models attend; I would not be surprised to be wrong) |

**Real pages** (800 questions, 320 that can be answered).

| | forecast |
|---|---|
| **as it is.** found the right sentence, of 320 | 235 to 272 |
| gave the right answer, of 320 | 80 to 112 |
| vouched for a false one, of 800 | 8 to 26 |
| **with the second sentence.** found the right sentence: with it and not without | 8 to 24 |
| without it and not with | 6 to 20 |
| **right answers: with it and not without** | 2 to 10 |
| **without it and not with** | 3 to 11 |
| **the net in right answers** | -8 to +4 |
| **a false one: the net** | 0 to +12 |
| questions for which a second sentence is read, of 800 | 250 to 400 |
| of the 320 that can be answered | 60 to 120, and for 6 to 20 of them it is the annotated sentence |
| sentences read alone that were vouched for, all kinds | 6 to 25, and 40 to 75% of them right |
| readings a question | the same in both to within 0.05 |
| tokens a question | 10 to 35% fewer with the setting |
| the first reading the same in both arms | 97% or more |
| found the right sentence, by where it stands (first, inside, last) | no place differs between the arms by more than 8 points |
| **counted, only where the page can answer:** second sentences read, of 800 | 90 to 180 |
| the net in right answers | -5 to +5 |
| a false one: the net | -1 to +8 |
| **counted, one reading more:** the net in right answers | +1 to +10 |
| a false one: the net | +1 to +14 |
| tokens a question | 5 to 20% more than as it is |

In a sentence: in the towns it finds the sentence nearly every time and gives more right answers with hardly a false one more. On real pages, at equal cost, I expect about as many right answers as now, bought and sold one for one, and a few more false ones, because the sentence read alone replaces a second page that is worth about as much, and is read for many questions that have no answer.

### Added 6 December 2026, 21:12 UTC, while the run is under way and before any of it has been read

One count the three above leave out, and it is the one that matters once somebody is there to say yes or no. The mind hands over the nearest place it found when it will not vouch, and an asker's yes moves where its unit starts: with an asker whose questions have answers, right places vouched for went from 41 to 78 of 160 (ASKER-1, live). So with a person there, most of the 39% comes back, and what is left is whether the right sentence ever reaches them. In the second frozen run it did for 242 of 320 questions that can be answered: 94 vouched for, 148 handed over. The other 78 are the losses of finding: the paragraph, the sentence in it, the reading of it.

**The right sentence in front of the asker** (vouched for at it, or handed over as the nearest place), counted from the rows of both arms:

| | forecast |
|---|---|
| real pages, as it is, of 320 | 225 to 255 |
| real pages, with the second sentence: the net | -8 to +8 |
| real pages: questions that cannot be answered for which something is handed over, of 480, with it against without | within 20 of each other |
| towns, as it is, of 384 | 285 to 345 |
| towns, with the second sentence, of 384 | 360 to 384 |

### Added 6 December 2026, 21:36 UTC, while the run is under way

What I had read of the run by then: twenty-one log lines of one town of the arm without the setting, to see that the job was sound. Nothing of the arm with the setting, nothing of real pages, and no count.

Danny checked the 242 of 320 on the rows of the second frozen run and separated two things I had folded together. I ran his counts and they hold.

- Of the 78 questions where the annotated sentence never reached the asker, the mind had weighed it for 19, and for 13 of those it had read wording the scorer accepts. (For 11 nothing was handed over because its chance was under the floor of 1 in 10, for 5 another sentence was nearer, and 3 were vouched for somewhere else.) The other 59 never had it weighed: 38 never read the paragraph and 21 read it.
- Of the 148 handed over at the annotated sentence, 113 had a reading there that the strict scorer accepts and 35 did not. And the asker's study counted places: its 41 to 78 of 160 is right places vouched for. I called that "right answers" when I told him, which it is not. By the strict scorer 70 of the 83 answers it vouched for were right.
- Showing one more sentence it had already read, at the same floor, would have put 55 more passages in front of the asker to recover 5 annotated sentences.

So finding the sentence, reading it rightly, vouching for it and showing it are four things, and the counts above keep only the first apart. His question for this run: when the setting finds a sentence the mind as it is did not, how often does a right answer come of it, and if it does not, where does it stop? Counted from the rows of both arms ([gates/second.py](../gates/second.py), `stages`), for questions that can be answered.

| real pages | forecast |
|---|---|
| newly found with the setting (as above) | 8 to 24 |
| of those, read right at that sentence (the strict scorer on what was read there) | 50 to 80% |
| of those, vouched for and right | 10 to 40% of the newly found |
| of those read right and not vouched for, handed over to the asker | 60% or more |
| found only without the setting (as above) | 6 to 20 |
| of those, vouched for and right, without it | 25 to 55% |
| the right sentence shown with a right reading of it: the net with the setting | -8 to +8 |

| towns | forecast |
|---|---|
| newly found with the setting | 20 to 85 |
| of those, read right at that sentence | 85% or more |
| of those, vouched for and right | 20 to 55% |

What I expect it to say: on real pages the setting does reach the evidence and mostly reads it rightly, and it stops where every other reading stops, at the line. The finds it gives up with the second page stop at the same place at about the same rate, which is why I expect the two to cancel.

## What is asked of it

Written into the count ([gates/second.py](../gates/second.py), `asked_of_it`), on real pages at two readings:

1. More right answers with the setting than without, by more than a coin would give one time in ten (a sign test on the questions whose outcome changed).
2. No more than one further false one for every three further right ones, which is what the line of 3 in 4 promises.

Both: the next step is a frozen run on articles of the kept-back half. Either one not met: it stays off, and what `wake ask` runs does not change. **I forecast that it will not meet them.**

## What follows from each outcome

- **Towns gain, real pages meet both conditions.** I was wrong about the reach on real pages, and the frozen run is next.
- **Towns gain, real pages about level, as forecast.** The loss Danny found is real and is cured where it was found. On real pages it is the small loss, and a second page is worth as much as a second sentence. Then the counted minds say whether a cheaper rule for when to stay on a page is worth a run of its own, and the 39% is the thing in front of us again: a right reading at the right sentence that the four numbers cannot tell from a wrong one.
- **Towns do not gain** (fewer than 10 further right answers). Then the mechanism is not the one I read in the rows, or a sentence read alone is weighed worse than a sentence read on its page, and the sentences read alone say which.
- **False ones rise by more than 12 on real pages.** Then a sentence read alone is easier to be fooled by than a page, which is worth knowing before anything else is built on single sentences. (What the mind holds is remembered that way.)

## What this is not

Not a frozen result. The towns were built after reading where the mind fails in towns like them, and their filler sentences name the town because that is what drew it away, so a gain there shows that the mechanism is the one read and little more. The rule "only where the page can answer" was picked after looking at the frozen rows, so on the new pages it is still exploration. The two counted minds were not run. One model at one size. The scorer on real pages calls some right answers wrong for their wording (about a third of the wrong ones read by hand in earlier runs), the same for both arms.
