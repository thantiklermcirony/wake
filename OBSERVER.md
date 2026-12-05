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
- **Seen:** the same in what it expects. Shown notes about places on one lane, a model carries their value to a place on another lane (seventh practice; tenth, by size).

So the loop is not a way of managing a model. It is the place the model is given to stand: a present that carries, a page in front of it, a question asked now.

## The horizon

The limit of what an observer can know is fixed by what it cannot tell apart. For a model that is a statement and its near twin. Three things follow, and each has been seen.

- **More of the same does not cross it.** Three checks by the same model saturate: weighed together, the small model's four numbers are worth about one witness (their weights add to between 0.99 and 1.2 in five fits). A second model with much the same history read the same wrong answer on 29 of 80 trick questions. **Seen** (ninth practice, read again).
- **Bigger is surer, and not for that reason more honest.** Carrying a value to the wrong lane goes 0.42, 0.67, 0.92 for one family at 0.5B, 1.5B and 3B. **Seen in logs** (tenth practice; the record is being written).
- **It has a ceiling it cannot pass alone.** Asked for nine in ten, the small model says almost nothing: 8 things to 320 questions. **Seen** (ninth practice, read again).

What crosses a horizon is a view with another history that breaks the sameness the observer is blind to. In this loop there are three, and none of them is a model:

1. **The page's own words at their place.** A wording can be like the answer. A place either is the place or is not.
2. **Time.** A thing read once is a reading. A thing met again, by another road, is something known.
3. **The person asking,** shown the sentence. A glance tells "physician" from "patient" where a model's yes does not.

## What that forces

### The answer is a place, not a wording

A question and its answer are one statement seen from two sides. Whoever wrote the page held all of it. Whoever asks holds all but one part. So nobody has to write the answer: it is on the page, or it is not here. A page of N sentences leaves N + 1 possibilities, and finding the answer in a folder of a few hundred pages is a matter of about ten bits.

- **Seen:** with no model at all, the sentence that shares the most words with the question is the answer's sentence 118 times in 160 (chance: 23%). The loop that writes an answer and checks it said 54 of those questions.
- **Seen:** counting how much of what a model might *write* says the same thing is a floor that falls as answers get longer (0.83 on right answers of one or two words, 0.55 on six or more). A choice among N + 1 has no such floor.
- **Forecast:** [PREREG/POINT-1.md](PREREG/POINT-1.md). Pointing does about as well as writing and checking for a 1.5B model, at one or two calls a page in place of five, and better for larger ones.
- Built, behind a setting, not yet practised: `Wake(point=...)` in [wake/mind.py](wake/mind.py).

### Being sure has one arithmetic and one unit for each observer

Shares add as odds, log2(p / (1 - p)), in bits: the same rule by which two speeds add under a ceiling. That fixes the shape and leaves one thing to measure for each model, which is what one of its bits is worth. With that unit a reading has a chance of being right, and the standard a person asks for can mean what it says.

- **Seen:** drawn on old articles and carried unchanged to new ones, asked for 3 in 4 the small model said 43 right and 6 wrong where its unit had expected 7.4 (ninth practice, read again).
- **Seen:** lines drawn for one model mean nothing for another. The 0.5B model's best reading is right 57% of the time and under the 1.5B model's lines it said 1 answer in 120.
- **Forecast:** [PREREG/PRACTICE-10.md](PREREG/PRACTICE-10.md): units fixed beforehand carry to new articles; and a line can be *promised* from counts alone, or it can be said that none can.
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
- **Not yet built:** a present of places. With pointing, speaking from memory and reading a page are one act (which of these few statements answers this, or none), so what bounds the mind is what is in view at once, not how much it has kept.

### A fact is known when it has carried

- **Not yet tested:** that a place met again by another road is worth more than the same place read once, and by how much. If it is, time is how this loop passes the ceiling of its model.

### The loop does the counting

- **Seen** (seventh practice; tenth in logs): no model so far gets surer with more cases the way a fair reasoner would, (k + 1) / (m + 2). Some copy, one grows surer and carries it to the wrong lane. So the count is the loop's to make, and it is one more number in the same arithmetic.
- **Not yet built.**

## What current practice gets wrong, read this way

- It asks an archive what is so here. That is where made-up answers come from, and no amount of the archive fixes it.
- It lets the answer be written when it was already written, and then has to check what it wrote.
- It reports no chance, or one in units that mean nothing outside the model that gave them.
- It has two outcomes where there are three, so what it cannot vouch for is either asserted or lost.
- It keeps nothing, so nothing is ever known, only read again.

## What would show this page to be wrong

- Pointing does much worse than writing and checking for the model it is meant for (POINT-1 says when it is dropped).
- A unit fixed beforehand does not carry to new articles (PRACTICE-10 says when).
- A larger model of the same family turns out to count, and to tell lanes apart, by itself: then a big enough archive does have a place to stand, and the loop is a convenience.
- A place met twice is worth no more than a place met once.
