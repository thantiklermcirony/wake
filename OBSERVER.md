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
- **Four numbers from one look are two witnesses, and no rule over them makes a third.** On the 2,993 looks of the two frozen runs on real documents, the four numbers are as alike as 1.93 independent ones would be. Taking the weakest of them (a veto), two of them and their product (a coincidence), the words of the question the sentence lacks, or the words that stand apart in it, each adds less than a hundredth of a bit to the plain sum. Another model of another family, shown the same page, is 0.82 alike and adds 0.016. **Seen** (counted on finished runs: `gates/witnesses.py`, NOTES 6 December). **Tried, and it added nothing** (SIEVE-1): the same model looking again from somewhere else, reading the question back from the sentence and the answer without seeing the question asked, and judging only what differs. Five such looks together: -0.013 bits a look, carried from one frozen run's looks to the other's.
- **It can find where a question and the page differ. It cannot say whether the difference matters.** Reading back gives the page's own version of the question ("prince Khuden" where "Emperor Khuden" was asked), and its surprise sits on the changed word for 16 of 20 tricks read by hand. But "the homestead laws" for "the Homestead Acts" differs at one place too, and is the same thing. Nothing the model reads off itself separates the two cases, from any place it has been stood. **Seen** three times (the pointing study, the fifth practice, SIEVE-1); the counts of "where" are small and by hand. A mismatch does not say which side is right: that takes a mark from another history. **Not yet tested:** handing over the difference, and not only the place, to the person asking; keeping their answer; the pages' own usage; a sameness that is known when it has carried.
- **It is a good witness and a poor judge.** Asked to write what the page says, the model does: the answer, the place, the question read back from the answer, the join a gap in the question belongs to ("Metrobus has 53 buses." where "19 buses" was asked). Asked for a verdict on its own reading, by any yes or no, from any place, it reads one meter: how alike the two things in front of it are, which a change of join leaves alone. A program can judge its testimony only where the comparison is exact: the same place, and perhaps the same number. **Seen** as a pattern across the pointing study, the fifth practice, SIEVE-1 and PIECES-1. **Not shown:** that testimony about each piece of a question can be turned into a check. The one try (PIECES-1) failed by the rule written for it.
- **In plain text it is not fooled by the same words joined another way. What it loses is the same thing in other words.** In eight towns where every sentence holds two joins ("32 rooms and 24 staff"), it vouched for none of 128 questions that swap them ("which place has 32 staff?") and said nothing wrong in 448. It also would not vouch for 61 of 128 true "which place" questions or 40 of 64 reworded ones. The large error, there, on real pages and in the lives, is on the side of not merging. A piece of the question taken away and written back from the page tells the two apart in a town when it is handed a clean answer: no clash in 320 true questions, the page's own value in 124 of 128 swapped ones. **Seen** in plain text (SWAP-1). **Tried inside the mind, as a licence, and it made the mind worse** (SWAP-2): the mind's own answer repeats what the question claims, the gap is written back from that, and 29 to 103 of 256 false questions were vouched for where the mind as it is vouched for one.
- **In plain text its own four numbers already tell a rewording from a change.** In those towns its chance ranks a right reading above a wrong or false one 0.986 of the time (0.919 on real pages). A reworded true question lands at 0.71 at the middle, a swapped one at 0.19, one about something absent at 0.11 or less. Of the readings it gave between 0.60 and 0.75 and so did not say, 92 in 100 were right. What it refuses there it refuses because of where the line is, and the line is the asker's to move. **Seen** (SWAP-2, counted after the run with no forecast). Nothing put beside the four numbers has done better than they do.
- **Two places are not two views if the same reader read both.** Counted on three records: when the model read the same answer off two different paragraphs, it was right in 15 of 61. Most were trick questions answered the same way twice. A second paragraph of the same article, read by the same model, is more of the same.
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
- **Seen** ([PREREG/POINT-1.md](PREREG/POINT-1.md), the pointing study): the place is picked by code. Counting shared words picks the answer's sentence for 61 of 80 questions on the right page. The models' own choice among numbered sentences picks it for 37, 52, 54, 64 and 64, from 0.5B to 7.6B. ~~The model's choice beats words, and by more as it grows.~~ **Struck:** it did not, for any of them.
- **Seen:** the model is then asked one thing, whether that sentence answers the question, and that one yes orders right places above wrong at 0.93 to 0.95 for the four larger models. That is what the four numbers of the loop that writes do. Nothing else read off the same model added to it.
- **Seen** (twelfth practice, and counted on the first frozen run on real documents): **the answer it expects is the cue to the place.** The words of a question find the answer's sentence for about six questions in ten. The answer a model writes with the page in view, laid against the page, finds the sentence it was read in. So writing is a way of pointing, and one mind does both: it writes, the place is found by code from what it wrote, four numbers say how far to trust it, and the world's sentence is what it shows and keeps. Counted that way the right sentence was in front of the asker for 74% of the frozen run's questions and 67% of the twelfth practice's, vouched for or handed over.
- **Seen, and it failed:** an answer expected *before* looking does not find the page. Added to the question's words it found the right paragraph first for 129 of 160 where the question alone found 130. What a mind expects with nothing in front of it is its own history, and that does not find what it has not met.
- **Seen:** for the 1.5B model, pointing does about as well as writing and checking, as forecast. ~~For larger models it does better.~~ **Struck:** at the loop's own count of wrong it did about half as well.
- ~~What a near twin leaves unexplained sits in one place, so the largest surprise of a single word tells a true question from a trick better than the total.~~ **Struck:** it did so for none of five models. Read by hand, the most surprising words do include the changed part in 16 of 20 tricks. So a model's surprise finds where a twin differs and cannot say whether the difference matters, because a true question has surprising words too.
- Built, and in practice now: `Wake(point=...)` in [wake/mind.py](wake/mind.py).
- **Seen** (tenth practice, by hand): the larger a model, the more freely it words a right answer, and the more of its right answers a scorer that compares wordings calls wrong (6 of 7 for the 3B model, 2 of 2 for the 7.6B). A place has no wording to compare.

### Being sure has one arithmetic and one unit for each observer

Shares add as odds, log2(p / (1 - p)), in bits: the same rule by which two speeds add under a ceiling. That fixes the shape and leaves one thing to measure for each model, which is what one of its bits is worth. With that unit a reading has a chance of being right, and the standard a person asks for can mean what it says.

- **Seen, with the numbers fixed first** ([PREREG/PRACTICE-10.md](PREREG/PRACTICE-10.md), tenth practice): a unit drawn on old articles and carried unchanged to seventeen new ones (three more in that run turned out to have been used before, and are left out here: see the correction in NOTES). Asked for 2 in 3, 3 in 4, 4 in 5 and 9 in 10, the 1.5B model was wrong 16, 11, 6 and 1 times where its unit had said 14.3, 10.0, 5.8 and 0.9.
- **Seen:** one number for a model is enough. Giving each of the four numbers its own weight gained 0.004 bits a look.
- **Seen:** lines drawn for one model mean nothing for another. The 0.5B model read the right answer for 63% of the questions, and under the 1.5B model's lines it said 1 answer in 160. In its own unit, asked for 3 in 4, it said 23 right and 2 wrong.
- **Seen:** a line can be *promised* from counts alone, or it can be said that none can. Of four lines promised for the 1.5B model, three kept their promise on the new articles and one broke by under a point (15.8 wrong in 100 where 15 was promised); for the 3.8B model none could be promised at 15 wrong in 100, and it was said so beforehand.
- **Seen, once** ([PREREG/OWN-1.md](PREREG/OWN-1.md)): the unit can be drawn where the observer stands, with nobody's marks. The 1.5B model wrote questions from sentences of its pages, was shown them with the page there and with the page gone, and made a near twin of each by changing one detail. The unit drawn from what it then said was as good on questions people wrote as a unit drawn from people's marks (0.361 bits lost a page against 0.349). Without the near twins it was much too sure. The 0.5B model's own unit came out too cautious: its twins fool it six times in ten.
- ~~So the unit can be drawn anywhere, by the observer alone.~~ **Struck** (eleventh practice and after): in the invented towns the same method gave a unit so cautious that it vouched for 14 first meetings in 48, and with the first fault mended, 7. A mind that makes a question from a sentence knows two things: that sentence answers it, and that sentence does not answer the near twin. About every other sentence it knows nothing, and I had marked the unknown as wrong. Where the world repeats itself, as a town does by design, that sinks the unit.
- **Seen, frozen** ([PREREG/READS-1.md](PREREG/READS-1.md)): on forty real articles nothing here had read, the unit expected 18 wrong answers among 123 and there were 21. Every range forecast for that run held.
- **The start of the unit belongs to whoever is asking, and they can give it.** A unit says what one bit of a model's sureness is worth. Where to start counting depends on how many of the questions asked have answers, and from inside that cannot be known. But the asker is there, and is a view with another history. **Seen** ([PREREG/ASKER-1.md](PREREG/ASKER-1.md), on rows the rule had not met): one number kept for the asker and moved by each yes or no to a sentence shown. With an asker whose questions all have answers the mind vouched for 80 right places where it had vouched for 41, and was wrong 8.9 times where its chances expected 8.2. With the mix the unit was drawn on nothing moved. With an asker who set only traps it stopped vouching. A person has not yet been the asker: the yeses and noes were read off marks.
- **Not yet tested:** an asker who changes, from questions that have answers to traps or back. Every yes and no is weighed the same however old it is, so the mind would be slow to notice. And a person has not been the asker yet: the yeses and noes so far were read off marks.
- **An observer can find where its horizon is from inside, and cannot cross it from there.** Making near twins and counting how often it is fooled locates the horizon: that is the unit. It sees no further for it: the same yes orders places no better with its own unit than with any other. **Tried and failed:** finding the start from looks it has no answer for (an old method for a changed share of right cases). It needs cases it knows the answer to, and it can make those.
- None of this is new to the world, and it should not be: fitting one scale to a model's scores is Platt's (1999), adding experts' odds is the logarithmic pool (Bordley 1982; Genest and Zidek 1986), and a line with a guaranteed share wrong is selective prediction (Geifman and El-Yaniv 2017; conformal risk control after them). What the view from inside adds is why it must be so (a ceiling and a fair rule of combination leave exactly one free unit) and that it belongs to the observer, not to a benchmark.

### Three outcomes, not two

At its ceiling an observer does not guess and does not go quiet. It hands the place to a second view.

- **Vouch:** sure enough of the place, it says what the sentence says and shows the sentence.
- **Hand over:** not sure enough, it shows the nearest place it found and says it has not vouched for it.
- **Nothing here.**

Counted from outside, showing a trick's lookalike sentence is a wrong answer. From inside, only vouching for it is. The loop that writes and checks throws the place away when it cannot vouch: of 105 questions for which one of its looks had read the right answer, it said 46.

- **Seen:** the right sentence is put in front of the asker for two thirds to three quarters of questions that have an answer (107 of 160 on new articles; 237 of 320 counted on the frozen run's record), where the same mind vouches for a third. Word search alone does it for about six in ten, and shows a sentence for every question that has no answer. The mind showed one for 4 of 80 such questions and vouched for none.
- **Seen:** what a person's glance is worth is the line above this section: it moves the start of the unit, and a yes to a sentence only handed over is a reason to keep it.

### Only the difference is kept, and what is kept is where

The present holds what a look taught that was not expected. Read from inside, what it should hold is places: which sentence answered which kind of question, and whether that place still stands. The words stay in the world, one look away.

- **Seen** (third frozen run): what it kept, it carried, 88 times in 96 with the files gone.
- **Seen, frozen** ([PREREG/LIFE-5.md](PREREG/LIFE-5.md)): a mind that holds only the world's sentences passed both gates of the life, less cleanly than the loop that writes. With its present full it answered 253 of 288 where the other answered 189.
- ~~Because a sentence takes less room than a question and its answer.~~ **Struck for real pages:** that is so in the invented towns (55 characters against 79) and the other way round on Wikipedia (167 against 88). The towns flattered the sentence, and a test lived only in towns could not show it.
- **Seen** ([PREREG/PAGES-1.md](PREREG/PAGES-1.md), a life on real pages): what the sentence buys is the question nobody asked. Two minds that kept the world's sentence answered a second, never-asked question about it for 6 of 17 and 6 of 16 sentences they held. Two that kept their own question and answer managed 1 of 31 and 0 of 16. What it costs, remembered by pointing: they carried half to two thirds of what they kept, where the others carried nearly all.
- ~~What comes to mind should be read together, by the same act as a page, and that will carry more.~~ **Struck** (twelfth practice): weighed that way it found 30 of 48 facts asked in other words where pointing found 37, and on real pages carried 10 of 16 where pointing carried 8.
- **A thing weighed twice falls back under the line it cleared.** A reading is let in only if every number about it is near one. Weighed again from memory, with a little noise in each, what was chosen for clearing the line mostly sits just above it and comes out under. So a mind should not weigh again what it settled with the page in front of it. A kept sentence now remembers the questions it has answered, and the same question is read off it. Only a question it has not been asked is weighed.
- **A present has a size, and everything kept is in it.** **Seen, the hard way** (sixth frozen life): the questions kept with the sentences were not counted, and it held about 4,000 characters in a room of 2,000. Counted in full ([PREREG/ROOM-1.md](PREREG/ROOM-1.md)), what it still answered after its present was full went from 135 of 144 to 55, and nothing else moved. The loop that keeps its own question and answer answers 95 there, and a mind that kept the sentence and nothing else 133.
- **What was said with the page in view is not read again from memory.** A sentence out of its page is a poorer view than the page. Read off it a second time, four right answers came back in other words and were counted wrong. With the words kept beside the question, none did, and wrong answers from memory on real pages went from 9 in 57 to 3 in 46. The three left repeat a first reading that was already wrong: what it vouches for at 8 in 10 it remembers at 8 in 10.
- **Built, and practised once: keep the least that brings it back.** Three measured ways to keep one fact: the sentence alone (enough in the towns, where it brings its answer back 47 times in 48), the sentence with the question and the answer (needed on real pages, where the sentence alone brings back half), and the question and the answer with where they were read, the sentence left in the world (the first loop's line, and the smallest). Which one a fact needs can be found from inside at the moment it is kept, by weighing the sentence once from memory while the page is still there (the first two; letting the sentence go when room is short is not built).
- **The bound on a present is interference between things alike, and it is far off.** Counted with no model on 6,214 real sentences ([gates/cue.py](gates/cue.py)): with ten held the right one is among the nine a question brings to mind for 96%, with a thousand for 84%, and for 89% if a shared word counts by its rarity. Being first falls much faster (69% at a thousand). So the room the present was given, eleven real sentences, was a hundred times smaller than what bounds it, and what comes to mind should be read together and not one at a time. Whether a model stays honest with a thousand like things in view is [being asked](PREREG/HELD-1.md).
- **Built, first run with a real model in the eleventh practice:** [wake/pointer.py](wake/pointer.py). Its present holds sentences as the world wrote them and nothing in its own words. A question brings to mind the few it holds that share words with it. Where the words cannot tell them apart the model chooses among them, and whether the one chosen answers is settled at that sentence. Speaking from memory and reading a page are then one act (which of these few statements answers this, or none), and what bounds the mind is what is in view at once. With a stand-in that reads perfectly it lives the whole test life in the same room, with nothing said wrongly.
- **Found on the way:** in the towns every sentence on a page shares the same words with the question, so likeness cannot pick one. It can only narrow.

### The world outranks belief wherever the world speaks

What a model merely believes is its own history, and how sure it is of it cannot tell a known thing from a likeness of one.

- **Seen** (fifth frozen life): ten of thirteen wrong answers were beliefs said without a look, with the file about the very thing in reach: "founded in 1662", "opens at 9:00 AM". The second and third frozen runs lost six answers each the same way.
- **Seen:** no line on sureness mends it. "The sun sets in the evening" was said at 78 in 100 and is right. "The art school opens at 9:00 AM" was said at 77 and is wrong. Asked whether it knew, the model said yes to both.
- So before it says a belief with files in reach, it glances: can a page near the question answer it? If none can, the belief is said as belief. If one can, it reads. If what it reads says the same, two views agree and it is said. If not, the files have the word. **Seen so far** (four spent towns of the fifth frozen life, lived again): nothing wrong in 642 things said.

### Settle at the best view, and carry the settlement

An observer's views of one thing are not equally good. The page in front of it is a better view than a sentence remembered out of its page. The file in reach is a better view than what the model believes. The person looking at the sentence is a better view than the model's yes. So each thing should be settled at the moment the best view of it is there, and what is carried forward is the settlement: the place, the question, the answer, the chance. Not the evidence, to be weighed again from somewhere worse.

Read back, this is what the week's rules have in common, and each was found by a test failing first.

- **Seen:** vouched for with the page in view and weighed again from memory, half of what had cleared the line fell back under it. With the question kept as settled, all of it carried.
- **Seen:** the words read off the page and read a second time off the sentence alone came back different four times. With the words kept as said, none did.
- **Seen, frozen:** a belief said without a look, with the file in reach, was ten of thirteen wrong answers. Settled against the file first, none of 144 was wrong.
- **Seen on records:** a yes or no taken from the asker while the sentence is in front of them moves the start of the unit, and doubled what was vouched for while its count of its own errors stayed true.
- **Seen, once** ([PREREG/LEAST-1.md](PREREG/LEAST-1.md)): what to keep is decided the same way, with the page still there, by doing once what remembering would do later. With the room counted in full the towns came back from 55 of 144 to 131, and real pages held 34 where they had held 29. One sentence that stood alone when tested could not be picked out later from among the others like it.
- The other half: **when a better view comes back, settle again.** A file that has changed is looked at again before what was read in it is said (seen, in every frozen life). **Not built:** when a file changes, going through everything held from it. That is what thinking ahead is for a mind like this: not guessing an answer early, which finds nothing ([an answer expected before looking does not find the page](#the-answer-is-a-place-not-a-wording)), but knowing what will have to be asked again when the world moves.

### A fact is known when it has carried

- **Not yet tested:** that a place met again by another road is worth more than the same place read once, and by how much. If it is, time is how this loop passes the ceiling of its model.

### No belief counts, so nothing unmet is vouched for

- **Seen** (seventh and tenth practices, five models): none gets surer with more cases the way a fair reasoner would, (k + 1) / (m + 2). The 7.6B model is as sure after one note as after eight. The 3B model does grow surer, and gives the same value to a place on another lane 92 times in 100.
- I first read this as "the loop must do the counting". Read again from inside, expecting a place it has not met from places like it is likeness taken for the thing, with a count on it. The honest move is the third outcome: show the like cases as like cases, and conclude nothing from them. So there is nothing to build. What is asked of the loop is that an expectation of the unmet is never said as known, and in the last two frozen runs it said "I can't tell" for all 96 facts it had not met (in the two before, for 93 of 96).

## What current practice gets wrong, read this way

- It asks an archive what is so here. That is where made-up answers come from, and no amount of the archive fixes it.
- It lets the answer be written when it was already written, and then has to check what it wrote.
- It reports no chance, or one in units that mean nothing outside the model that gave them.
- It has two outcomes where there are three, so what it cannot vouch for is either asserted or lost.
- It keeps nothing, so nothing is ever known, only read again.

## What would show this page to be wrong

- ~~A unit fixed beforehand does not carry to new articles.~~ It carried (tenth practice). It has not been tried on another kind of page, or in a frozen run.
- A larger model of the same family turns out to count, and to tell lanes apart, by itself: then a big enough archive does have a place to stand, and the loop is a convenience. Half of this happened: the 7.6B model tells lanes apart. It does not count.
- ~~Pointing does much worse than writing and checking for the model it is meant for.~~ It did about as well (the pointing study). Whether the loop that points does is in practice now.
- A place met twice is worth no more than a place met once.
