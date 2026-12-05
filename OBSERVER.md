# Wake, read from inside a bounded observer

[LAW.md](LAW.md) says what the loop does. This page says why it has to, what the practices have forced since, and what the next loop is. Every claim carries its standing: **seen** (with where), **forecast** (written down, run not yet in), or **not yet tested**. When a forecast fails it is struck here and the miss is kept in [NOTES.md](NOTES.md).

## Three things taken as given

1. **Everything real has a ceiling.** A share cannot pass 1. A present has a size. A look costs something.
2. **There is one fair way to combine things that have a ceiling**, and it is not adding them. They add in another coordinate, and no number of them reaches the ceiling.
3. **An observer is inside what it observes.** It has a place to stand, and a state is only what it still holds a moment later.

Nothing below needs more than these.

## A model is an archive with no place to stand

A language model is the compression of a great deal of writing, by many hands, from no time and no place in particular. What such a thing can know of two statements is how alike they are. What it cannot know is whether one of them is *this one, here*, because here needs a position and it has none.

- **Seen:** every wrong answer read by hand so far, in the invented towns and on real pages, is something like the thing asked taken for the thing asked: a page about a place like this one, a line about another place, a question one word away from the one the page answers (NOTES, every practice).
- **Seen:** the same in what it expects. Shown notes about places on one lane, a model carries their value to a place on another lane: 42, 67 and 92 times in 100 for one family at 0.5B, 1.5B and 3B (tenth practice). The 7.6B model of that family does so 14 times in 100, so this is a matter of degree and the largest one tried is much better at it.

So the loop is not a way of managing a model. It is the place the model is given to stand: a present that carries, a page in front of it, a question asked now.

## The horizon

The limit of what an observer can know is fixed by what it cannot tell apart. For a model that is a statement and its near twin. Three things follow, and each has been seen.

- **More of the same does not cross it.** A second model with much the same history read the same wrong answer on 29 of 80 trick questions, and adding its opinion bought almost nothing. A second page, a second way of comparing wordings and a second way of counting sureness bought nothing either. **Seen** (ninth practice, read again).
- ~~Weighed together, a model's four numbers are worth about one witness: their weights add to about 1.~~ **Struck.** That was the 1.5B model's number. In the tenth practice they add to 1.9 for the 0.5B model and 0.6 for the 3B. What was seen there instead, in one run: the more of the model's own wording a check looks at, the less it is worth. Whether it would say the same words again weighs most; whether the page can answer at all, asked before any answer is shown, comes next; whether the page says the claim as the model restated it weighs least, in all four Qwen models.
- **Bigger reads little better, and is surer for the same evidence.** From 0.5B to 7.6B in one family the share of questions read rightly goes from 65% to 75%. What one bit of the model's sureness is worth goes 0.42, 0.27, 0.13, 0.13. ~~Bigger is surer and not more honest.~~ **Struck** as a claim about size: a firm yes from the larger Qwen models was right 88 and 82 times in 100. It was right 64 times in 100 for the one model of another family, which is where the claim came from. **Seen** (tenth practice).
- **It has a ceiling it cannot pass alone.** Asked for nine in ten, the 1.5B model says almost nothing: 14 things to 272 questions, 13 of them right. **Seen** (tenth practice, with its unit fixed beforehand, on the articles that were new).

What crosses a horizon is a view with another history that breaks the sameness the observer is blind to. In this loop there are three, and none of them is a model:

1. **The page's own words at their place.** A wording can be like the answer. A place either is the place or is not.
2. **Time.** A thing read once is a reading. A thing met again, by another road, is something known.
3. **The person asking,** shown the sentence. A glance tells "physician" from "patient" where a model's yes does not.

## What that forces

### The answer is a place, not a wording

A question and its answer are one statement seen from two sides. Whoever wrote the page held all of it. Whoever asks holds all but one part. So nobody has to write the answer: it is on the page, or it is not here. A page of N sentences leaves N + 1 possibilities, and finding the answer in a folder of a few hundred pages is a matter of about ten bits.

- **Seen:** with no model at all, the sentence that shares the most words with the question is the answer's sentence 118 times in 160 (chance: 23%). The loop that writes an answer and checks it said 54 of those questions.
- **Seen:** counting how much of what a model might *write* says the same thing is a floor that falls as answers get longer (0.83 on right answers of one or two words, 0.55 on six or more). A choice among N + 1 has no such floor.
- **Forecast:** [PREREG/POINT-1.md](PREREG/POINT-1.md). Pointing does about as well as writing and checking for a 1.5B model, at one or two calls a page in place of five, and better for larger ones. The run is in progress.
- Built, behind a setting, not yet practised: `Wake(point=...)` in [wake/mind.py](wake/mind.py).
- **Seen** (tenth practice, by hand): the larger a model, the more freely it words a right answer, and the more of its right answers a scorer that compares wordings calls wrong (6 of 7 for the 3B model, 2 of 2 for the 7.6B). A place has no wording to compare.

### Being sure has one arithmetic and one unit for each observer

Shares add as odds, log2(p / (1 - p)), in bits: the same rule by which two speeds add under a ceiling. That fixes the shape and leaves one thing to measure for each model, which is what one of its bits is worth. With that unit a reading has a chance of being right, and the standard a person asks for can mean what it says.

- **Seen, with the numbers fixed first** ([PREREG/PRACTICE-10.md](PREREG/PRACTICE-10.md), tenth practice): a unit drawn on old articles and carried unchanged to seventeen new ones (three more in that run turned out to have been used before, and are left out here: see the correction in NOTES). Asked for 2 in 3, 3 in 4, 4 in 5 and 9 in 10, the 1.5B model was wrong 16, 11, 6 and 1 times where its unit had said 14.3, 10.0, 5.8 and 0.9.
- **Seen:** one number for a model is enough. Giving each of the four numbers its own weight gained 0.004 bits a look.
- **Seen:** lines drawn for one model mean nothing for another. The 0.5B model read the right answer for 63% of the questions, and under the 1.5B model's lines it said 1 answer in 160. In its own unit, asked for 3 in 4, it said 23 right and 2 wrong.
- **Seen:** a line can be *promised* from counts alone, or it can be said that none can. Of four lines promised for the 1.5B model, three kept their promise on the new articles and one broke by under a point (15.8 wrong in 100 where 15 was promised); for the 3.8B model none could be promised at 15 wrong in 100, and it was said so beforehand.
- None of this is new to the world, and it should not be: fitting one scale to a model's scores is Platt's (1999), adding experts' odds is the logarithmic pool (Bordley 1982; Genest and Zidek 1986), and a line with a guaranteed share wrong is selective prediction (Geifman and El-Yaniv 2017; conformal risk control after them). What the view from inside adds is why it must be so (a ceiling and a fair rule of combination leave exactly one free unit) and that it belongs to the observer, not to a benchmark.

### Three outcomes, not two

At its ceiling an observer does not guess and does not go quiet. It hands the place to a second view.

- **Vouch:** sure enough of the place, it says what the sentence says and shows the sentence.
- **Hand over:** not sure enough, it shows the nearest place it found and says it has not vouched for it.
- **Nothing here.**

Counted from outside, showing a trick's lookalike sentence is a wrong answer. From inside, only vouching for it is. The loop that writes and checks throws the place away when it cannot vouch: of 105 questions for which one of its looks had read the right answer, it said 46.

- Built with the pointing loop. **Not yet tested:** how often the right place is put in front of the asker, and what a person's glance is worth.

### Only the difference is kept, and what is kept is where

The present holds what a look taught that was not expected. Read from inside, what it should hold is places: which sentence answered which kind of question, and whether that place still stands. The words stay in the world, one look away.

- **Seen** (third frozen run): what it kept, it carried, 88 times in 96 with the files gone.
- **Built, not yet run with a real model:** [wake/pointer.py](wake/pointer.py). Its present holds sentences as the world wrote them and nothing in its own words. A question brings to mind the few it holds that share words with it. Where the words cannot tell them apart the model chooses among them, and whether the one chosen answers is settled at that sentence. Speaking from memory and reading a page are then one act (which of these few statements answers this, or none), and what bounds the mind is what is in view at once. With a stand-in that reads perfectly it lives the whole test life in the same room, with nothing said wrongly.
- **Found on the way:** in the towns every sentence on a page shares the same words with the question, so likeness cannot pick one. It can only narrow.

### A fact is known when it has carried

- **Not yet tested:** that a place met again by another road is worth more than the same place read once, and by how much. If it is, time is how this loop passes the ceiling of its model.

### The loop does the counting

- **Seen** (seventh and tenth practices, five models): none gets surer with more cases the way a fair reasoner would, (k + 1) / (m + 2). The 7.6B model is as sure after one note as after eight. The 3B model does grow surer, and gives the same value to a place on another lane 92 times in 100. So the count is the loop's to make, and it is one more number in the same arithmetic.
- **Not yet built.**

## What current practice gets wrong, read this way

- It asks an archive what is so here. That is where made-up answers come from, and no amount of the archive fixes it.
- It lets the answer be written when it was already written, and then has to check what it wrote.
- It reports no chance, or one in units that mean nothing outside the model that gave them.
- It has two outcomes where there are three, so what it cannot vouch for is either asserted or lost.
- It keeps nothing, so nothing is ever known, only read again.

## What would show this page to be wrong

- Pointing does much worse than writing and checking for the model it is meant for (POINT-1 says when it is dropped).
- ~~A unit fixed beforehand does not carry to new articles.~~ It carried (tenth practice). It has not been tried on another kind of page, or in a frozen run.
- A larger model of the same family turns out to count, and to tell lanes apart, by itself: then a big enough archive does have a place to stand, and the loop is a convenience. Half of this happened: the 7.6B model tells lanes apart. It does not count.
- A place met twice is worth no more than a place met once.
