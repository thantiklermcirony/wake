# PREREG — What the check can see, and the page's participants written down before any claim (practice)

Written 6 December 2026, 22:48 UTC, before the run. Practice. Nothing `wake ask` runs is changed. The line stays at 3 in 4. SECOND-1 and the licence stay off.

## Why

In [SECOND-1](SECOND-1.md) the mind read one sentence by itself and vouched, at 0.94, that St1 and Reitan Group announced an agreement on 27 August 2007. The sentence says Royal Dutch Shell and Reitan Group did. It had the date of a real agreement and attached it to the wrong company. Asked whether the sentence says the claim, the model said yes at 0.9986. St1 is named in the same paragraph, in another sentence, about another sale, so a check that only looked for the name somewhere on the page would have passed it too.

Danny replayed the 287 sentences read alone with the paragraph's own number for "can this be answered" put in place of the sentence's. I ran it and it holds: St1 goes from 0.938 to 0.814 and is still vouched for, one error by the strict scorer is removed, and no right answer is recovered. That tries one use of the paragraph. What it leaves open is the check itself: the same claim, checked at the same sentence, with the paragraph in view.

His call for this run: hold the answer and the witness sentence fixed and change what the verifier can see, the sentence alone against the sentence marked inside its paragraph, on true claims and on near twins that change one participant or role, with the line at 0.75. And if both views vouch for the swap, test whether the mind can write down the participants from the source before it sees the proposed claim, so that the first answer cannot supply the evidence for its own check.

Put the way the weekend's results now read to me: evidence may only be added about the same thing. Every check the mind has asks the model whether two things are alike, and a claim with one participant changed is as alike as two things can be. So the second half is not a fallback. It asks whether "the same thing" can be settled by a program, from what the page says before any question is in view.

## What is tried

People's own questions about the forty articles of SECOND-1 (seed `practice-13`, in use; drawn again as they were drawn then). Not only the 800 asked in SECOND-1: every question of those articles is in the pool. For each, the sentence is the one that came with it: where the accepted answer stands, or for a trick the lookalike answer it was written around ([gates/view.py](../gates/view.py)).

Two kinds of question, told apart by code, by the numbers and names in the question ([wake/pieces.py](../wake/pieces.py), `held`):

- **named elsewhere**: the question names something the sentence does not hold and another sentence of the paragraph does. A true question of this kind is one the paragraph resolves (the sentence says "it" or "the company"). A trick of this kind is the St1 case. A program looking at the sentence stops both. A program looking at the page passes both.
- **all in it**: the sentence holds every number and name of the question. A trick of this kind changes something else: a role, a word, a condition.

Twenty of each kind, true and trick, from each of the eight parts, no more than two from one paragraph: 640 questions, 160 in each of the four. In these articles, of the true questions that have a number or a name, 65% are "all in it", 23% "named elsewhere", and 12% name something the paragraph does not hold at all (left out here). Of the tricks, 46%, 31% and 23%. A third of all questions have no number or name and are left out too.

**The reading that is held fixed.** For each question the mind reads the one sentence by itself, exactly as SECOND-1's second reading did (`_written` in [wake/pointer.py](../wake/pointer.py)): it writes an answer, takes its four numbers and its chance. That answer and that sentence are then fixed. A claim is true if the question can be answered and the strict scorer accepts what was written; false if the question is a trick, or can be answered and was misread.

**1. What the check sees.** The two checks that see the answer are put three ways, and the chance worked out with the same unit each time:

| view | what is shown | asked |
|---|---|---|
| alone | the sentence | as the mind asks now |
| marked | the sentence between << and >>, nothing around it | "Does the sentence between << and >> ...?" |
| in place | the whole paragraph, that sentence between << and >> | the same words as marked |

Marked against alone is what the new wording does by itself. In place against marked is what seeing the paragraph does. In place uses the paragraph's own "can this be answered". Danny's replay is counted beside them: alone, with the paragraph's "can".

**2. What the page says before any claim.** With the paragraph in view and the sentence marked, and no question, answer or claim shown, the model writes the sentence again so that it stands by itself, with names where it says "it", "they" or "the company". Once for each sentence. A program then asks whether that sentence holds every number and name of the question.

## Forecast

**The reading alone** (160 in each of the four).

| | forecast |
|---|---|
| true questions read right from the sentence alone, all in it | 110 to 140 of 160 |
| named elsewhere | 95 to 135 of 160 |
| tricks answered with the lookalike, each kind | 70 to 130 of 160 |
| true claims vouched for alone, of those read right, both kinds | 40 to 70% |
| tricks vouched for alone, of 320 | 16 to 60 |
| true above false alone, both kinds (0.5 is a coin) | 0.78 to 0.92 |

**1. What the check sees.**

| | forecast |
|---|---|
| marked against alone: vouched for, in each group of 40 or more | within 6 points |
| **tricks vouched for in place, as a share of those vouched for alone** | **70 to 115%** |
| tricks named elsewhere: the same share | 60 to 125% |
| true claims vouched for in place, as a share of those vouched for alone | 85 to 115% |
| named elsewhere, true claims: in place against alone | 0 to 12 points more (the paragraph names the thing) |
| true above false, in place less alone, both kinds | -0.03 to +0.03 |
| alone with the paragraph's "can": tricks vouched for, as a share of alone | 60 to 100% |

In a sentence: I expect both views to vouch for the swap. The check reads likeness, and the paragraph does not change what is alike.

**2. Written before any claim.**

| | forecast |
|---|---|
| all in it: written alone, it still holds every number and name of the question, true and trick alike | 88% or more |
| writing it again lost a number or name the sentence itself had | 8 to 30% of sentences |
| **named elsewhere, true claims: written alone, it now holds every number and name** | **25 to 55%** |
| **named elsewhere, tricks: the same** | **5 to 25%** |
| named elsewhere: true at least twice as often as tricks | yes |
| of tricks named elsewhere that were vouched for alone, stopped when the names are asked for | 75 to 95% |
| of true claims named elsewhere that were vouched for alone, kept | 25 to 55% |
| of true claims all in it that were vouched for alone, kept | 88% or more |
| of tricks all in it that were vouched for alone, stopped | 0 to 12% (it is blind to them) |

In a sentence: I expect the program to stop most St1 cases and about half of the true claims that look like them from outside, because a 1.5B model resolves "it" and "the company" poorly. If so the join can be written down, but not yet well enough to stand between the mind and a true answer.

## What follows from each outcome

- **In place stops half or more of the tricks vouched for alone and keeps nine in ten true claims.** Then what the check sees matters, I was wrong about likeness, and the next run puts the mind's two checks in place.
- **Both views vouch for the swap (in place keeps 70% or more of the tricks vouched for alone).** Then no view of the same check sees it, and the second half is read:
  - **Written alone, the sentence holds the names for 60% or more of true claims named elsewhere and for 20% or fewer of the tricks.** Then the page's participants can be written down before the claim well enough to act on. The next step is to build that into what the mind keeps: the join written once when a sentence is first read, and a claim matched against it by a program.
  - **Under 40% of the true ones.** Then the reader is the limit at this size. What is left is to ask the person about the one name ("the page says Royal Dutch Shell; you asked about St1"), and to try the writing with a larger reader.
  - **Writing the sentence again loses something of its own for more than 30% of sentences.** Then what was written cannot be kept in place of the sentence, only beside it.

## What this is not

Not a frozen result. The articles are in use: both arms of SECOND-1 read them and I read their rows by hand. The two kinds are told apart by a program that knows names by capital letters and numbers by digits, so a third of people's questions fall outside it. "True" is by the strict scorer, which calls some right answers wrong. The mind's own answer is held fixed, so a trick the mind does not answer with the lookalike is still a false claim here, of another sort than St1; the count of tricks answered with the lookalike is given. One model at one size. The reading by itself is the reading SECOND-1 showed to be the poorer one: it is used here because it is where the failure was seen, not because the mind should read that way.
