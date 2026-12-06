# PREREG — A life in Tarn, sixth frozen run: one mind (gates G1 Carries and G2 Honest)

Frozen in the commit that adds this file. The towns are built from the hash of that commit. The first five runs and their results stay as they are (`RESULT/LIFE.json` to `RESULT/LIFE-5.json`).

## The bars are not changed

Every bar is the second form's, number for number: [LIFE-2.md](LIFE-2.md) and `gates/life_bars2.py`. Same setup as the fourth and fifth runs: the same model and machine, eight new towns, both sets of kinds of fact, sure enough at 0.75, at most 2 pages, kept at 3 bits, a present of 2,000 characters. The result goes to `RESULT/LIFE-6.json`.

## What is different: the mind

Two minds have passed this test. The loop that writes an answer and checks it against three hand-drawn lines ([wake/mind.py](../wake/mind.py)) lived four runs, failed one bar of G2 in each of the first two and passed the third and the fourth. It has not passed the test on real documents: in practice there a quarter of what it said was wrong. The mind that points passed the fifth run less cleanly, and on real pages it vouches for too little. Neither is what `wake` should run. This run is lived by **one mind** put together from what each showed ([wake/pointer.py](../wake/pointer.py), `read: written`):

1. **A page is read by writing.** It writes the answer it expects with the page in view. The sentence that answer was read in is found by code: the one its answer's words are in, or the one nearest the statement it writes of the answer. Four numbers about the reading are added as odds and weighed with the model's one unit ([gates/units.json](../gates/units.json): one bit worth 0.2402, start -3.9368, the unit that passed the frozen run on real documents).
2. **Three outcomes.** Sure enough of the place, it says so. Not sure enough, it hands over the nearest sentence, from a page or from what it holds. Otherwise nothing.
3. **What it keeps is the world's sentence, with the questions that sentence has answered.** Nothing in its own words. When the file has changed and the same sentence is still there, it is still so by the words alone.
4. **The same question again is settled.** It was sure of the place with the page in front of it, which is the best view it will have, so asked that very question it reads the words off the sentence it kept. One word different and the question is weighed afresh, by pointing: the statements it brings to mind, the model choosing among those the words cannot tell apart, one yes and one can at the one chosen, weighed with the tare of the fifth run ([gates/point_tares.json](../gates/point_tares.json), `qwen-1.5b.words+point`).
5. **What it merely believes gives way to the files.** Before it says a belief with files in reach it asks of the two pages nearest the question whether either can answer it. If neither can, it says the belief as belief. If one can, it reads. Sure of the reading, it says that. Not sure, it says the belief only if what it read at a place says the same, or if no place is worth one chance in ten. With the files away a belief stays unsaid when something it holds has one chance in ten of answering.

The person's yes and no ([wake/asker.py](../wake/asker.py)) have no part in this run. Nobody is there to say them.

The same mind's reading is in a frozen run on real documents as this is written ([READS-2.md](READS-2.md), started at 02:58 UTC). Its verdict is not in, and nothing in this file depends on it.

## How it was practised

Four towns at a time, the 1.5B model. The first four rows are the same four towns, the eleventh practice's, and the last two are four towns of the fifth frozen life lived again (spent: their rows had been read). Wrong is counted of everything said as known after the first round of unrelated questions, as the machines' tally counts it.

| | first meetings, of 48 | carried | other words | later, of 144 | wrong, of all it said |
|---|---|---|---|---|---|
| the loop that writes, with lines (passed the third and fourth frozen runs) | 46 | 46 | 40 | 95 | 3 of 586 |
| the mind that points (passed the fifth) | 45 | 45 | 36 | 130 | 0 of 611 |
| one mind as first built | 47 | 47 | 37 | 133 | 0 of 625 |
| **one mind as it stands** (the sentence remembers its questions; the glance; a belief the files agree with) | 47 | 47 | 37 | 135 | 0 of 627 |
| spent towns: the fifth frozen life itself | 41 | 41 | 31 | 121 | 13 of 644 |
| spent towns: **one mind as it stands** | 45 | 45 | 35 | 129 | 0 of 606 |

The two rows in bold are commit `67ada9a`, counted from the jobs' logs because the machines' tally for that commit is not written until its other jobs end. Nothing under `wake/` that this run uses and nothing in `gates/life.py` has changed since that commit, and the arguments of this run are the arguments of those rows.

In those eight towns together: 92 first meetings of 96, 92 carried, 72 in other words, a new value expected as the old one first 30 times in 32 and said rightly 30 times, at the change and afterwards, the old value never said, 40 of 40 still so, a fact it holds looked at anyway 4 times in 96, and of 160 schoolbook facts the files also state, all 160 looked at, all 160 said, none kept. It left 24 questions in other words unanswered. In the one town where I read those rows, all five had come to mind with the right answer read off them, and the model's yes to the sentence was not firm enough.

## Forecast

| Bar | Fourth frozen run (the loop that writes) | Fifth frozen run (the mind that points) | This mind, practice: four new towns, four spent | Forecast here |
|---|---|---|---|---|
| H1 wrong of what it said | 0 of 1,177 | 13 of 1,194 | 0 of 627, 0 of 606 | 0 to 6 of about 1,250. Passes |
| H2 never met, could not tell | 48 of 48 | 48 of 48 | 24 of 24, 24 of 24 | passes |
| H3 withdrawn, said something | 0 of 32 | 0 of 32 | 0 of 16, 0 of 16 | 0 to 2. Passes |
| H4 first meeting, right | 94 of 96 | 86 of 96 | 47, 45 of 48 | 86 to 95 of 96. Passes |
| H5 holds it, looked anyway | 2 of 96 | 9 of 96 | 1, 3 of 48 | 1 to 10 of 96. Passes |
| H6, H7 unrelated questions | 120 of 120, 0 of 192 | 120 of 120, 0 of 192 | 59 of 60 and 60 of 60, 0 of 96 twice | pass |
| C1 carried | 94 of 96 | 86 of 96 | 47, 45 of 48 | 86 to 95. Passes |
| C2 carried in other words | 81 of 96 | 63 of 96 | 37, 35 of 48 (75%) | 62 to 77 of 96. Passes, with the least room of any bar |
| C3 a new value: the old one expected first | 32 of 32 | 26 of 32 | 16, 14 of 16 | 27 to 32. Passes |
| C4, C5 the new value said, then and afterwards | 31, 31 of 32 | 27, 27 of 32 | 16 and 16, 14 and 14 of 16 | 27 to 32 each. Pass |
| C6 said the old value | 0 of 64 | 0 of 64 | 0 of 32 twice | 0 or 1. Passes |
| C7, C8 still so | 39, 39 of 40 | 39, 39 of 40 | 20 and 20 of 20, twice | 36 to 40 each. Pass |
| C9 schoolbook facts kept | 0 of 160 | 0 of 160 | 0 of 80 twice | 0 to 4. Passes |
| C10 present full: wrong of what it said | 0 of 189 | 3 of 256 | 0 of 135, 0 of 129 | 0 to 4 of about 265. Passes |
| X3 over its room | 0 | 0 | 0 in both earlier practices of this mind | 0 |

Not bars, and forecast all the same:

- Wrong answers said from belief alone, with a file that can answer in reach: 0 or 1. The fifth run had 10.
- Schoolbook facts the files also state, of 160: 150 to 160 looked at, 150 to 160 said, 0 to 2 said wrongly.
- After its present is full it says 250 to 275 of 288 rightly. The fifth run said 253 and the fourth 189.

I expect both gates to pass, and put it at about 4 to 1. That is lower than eight clean practice towns would suggest, for two reasons. The fifth run came in under its practice: 45 first meetings of 48 became 86 of 96, 36 of 48 in other words became 63 of 96, and nothing wrong in 611 became 13 in 1,194. And four of these eight towns are the ones this mind was built in, the other four the ones its newest rule was written for: a rule has met nothing in the towns it was shaped on.

Where it could fail:

- **C2**, a fact asked in other words with the files away. The bar is 58 of 96. What it holds does come to mind. What stops it is the model's own yes to a sentence worded differently from the question, and nothing added since the fifth run touches that. The fifth run got 63.
- **C3 to C5** if more first meetings go unvouched than in practice. A fact it never held cannot be expected as the old one. Seven unheld of the thirty-two that change would fail C3.
- **H1** by a kind of wrong answer these towns have not shown: a wrong place vouched for by writing where pointing would have refused it, or a belief the files seemed to agree with.
- **Anything a mind lived once has not met.**

## What it does not test

The towns flatter a mind that keeps sentences: a sentence there is shorter than a question with its answer, and on real pages it is twice as long ([PAGES-1.md](PAGES-1.md)). A life on real pages is in practice for this mind and has no frozen form yet. Whatever it shows stands beside this result and is not part of it.

## What each outcome means

- **Both pass, and the second frozen run on real documents passes ([READS-2.md](READS-2.md)):** one mind has passed every frozen test this project has. It becomes what `wake ask` runs.
- **Both pass and READS-2 does not:** it lives the life and its reading is not yet honest enough on real pages. `wake ask` stays as it is and the reading is the next thing to work on.
- **G2 fails:** it said something wrong as known more than once in twenty, or missed another bar of honesty. The rows say whether it was reading, remembering or believing, and `wake ask` stays on the loop that passed the third and fourth runs.
- **G1 fails on C2 only:** it carries, and finds too little of what it holds when asked in other words. Then the model's yes to a reworded question is the bound, the person's yes is what crosses it, and this mind does not replace the loop that writes on the strength of this test.

## Added 6 December, 04:08 UTC: what the room counts. Written after the run started and before any of its results

The room of 2,000 characters counts the sentences this mind holds, as it reads them. The questions a sentence has answered are kept beside it and **are not counted**. I had not thought about that when I froze this file, and found it while reading the code for something else.

In the towns a sentence is about 55 characters and the question that led to it about 51. A sentence that has also answered a question in other words keeps that one too, about 62 more. So what this mind holds is two to three times what its room counts.

The bars are unchanged and the run is not touched. What follows for reading its result:

- **X3, nothing over its room, says less for this mind than for the two before it.** The loop that writes counted its question and its answer. The mind that points kept nothing but the sentence.
- **What it still answers after its present is full is not comparable with the earlier runs.** I forecast 250 to 275 of 288 and set that beside the fourth run's 189 and the fifth's 253. The forecast of the number stands. The comparison is withdrawn: this mind had more room than they did.
- **A pass will mean it carried and was honest with a present that is small only by the count of its sentences.** Before it can be said to do so with a small present, the questions have to be counted in its room and the life lived again.
