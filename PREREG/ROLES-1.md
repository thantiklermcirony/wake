# PREREG — Pointing at the parts of an event before any claim is shown (a pilot; practice)

Written 7 December 2026, 05:12 UTC, before the run. Practice. Nothing `wake ask` runs is changed. The line stays at 3 in 4. SECOND-1 and the licence stay off.

## Why

[VIEW-1](VIEW-1.md) asked two things. Whether showing the check more of the page stops a claim with one participant changed: it made the check stricter and no sharper. And whether the model could write a sentence again so that it stood by itself, names in place of "it" and "he", before any claim was in view: it wrote the marked sentence one time in four, so that half said nothing.

Danny's other reader then looked at the rows and found what a names-and-numbers check is worth: of 24 pairs of a right claim and a trick at the very same sentence, it passed both in 14. A changed participant passes whenever the other name is somewhere on the page. Their call, which this run follows: change what Wake produces. Have it point at the parts of an event in the source, one short answer at a time, and let a program check whether a question's parts belong to that event. Keep the claim hidden. Count every part asked for, and mark whether the reply was a span it was offered apart from whether it was the right one. Put a record checked by hand beside it, so a failure can be put down to the pointing or to the joining. And the method has to do better than the sentence-only verifier on harder cases, the sentence SECOND-1 actually read in the St1 case among them.

Danny's own point the same afternoon: a model can say anything, and what it lacks is the edge of what it may say. Here the reply is one of ten digits, and one of the ten means "none of these". The run measures whether a 1.5B model uses that edge: whether it says 0 where the page does not say.

Three instruments that had this model rewrite something have failed on real text, each for a reason of mine (the first line taken in OWN-1, what counted as a changed name in PIECES-1, the sentence written again in VIEW-1). Pointing with a number is the narrow act that has worked (`shares` in [wake/mind.py](../wake/mind.py)). This is that act, put to a new use. It is a pilot of whether the act is performed, on a few dozen events, not a measure of how often.

## What is tried

**The events.** 37 things that happened, each in a sentence of its own, in 27 paragraphs of 15 of the forty articles of SECOND-1 (`practice-13`, in use). I chose and read each by hand and wrote down ([gates/roles_events.json](../gates/roles_events.json)): the words that tell of it (a sentence, or one clause of it where the sentence tells of two things), the spans a reader would point at for **who** did it, **who else** took part (the one it was done to, with or for) and **when**, and whether the page **says it is so** (28), **says it is not so** (4) or **says that someone reports it** (5). A part the page does not give is written down as empty: the sentence does not say who signed, who appointed him, when they met. A part that makes no sense for an event is not asked for.

**The spans.** A program lists the names of the paragraph (runs of capitalised words) and its dates ([gates/roles.py](../gates/roles.py), `names`, `dates`). Those of the marked sentence come first, then those of the nearest sentences. They are shown nine at a time, numbered. If more than one nine gets an answer, those answers are shown together and the model chooses again. So every name of the paragraph can be pointed at, and the reply is always one digit. I fitted the program to these paragraphs by hand and it is not what is tested. It misses a name that only ever opens a sentence ("Fraser" in one paragraph, where "who" is therefore not asked for).

**The pointing.** The paragraph is shown with the event's words between << and >>. No question from an asker, no answer and no claim is in view. One part is asked for at a time and the first word of the reply is read as a number: the span, or 0 for "none of these, or the passage does not say". What was pointed at for "who" is not offered again for "who else". Then one question with three answers: the passage says it happened, says it did not, or says that someone claims or reports it.

Each event is asked two ways. **In its own words**, by hand: "Who made the acquisition?", "What was acquired?", "When was the acquisition made?". And **the same way as every other event**: "Who or what do the words between << and >> say did it?", "Who or what else … took part: the one it was done to, with or for?", "When … did it happen?". The second needs no hand. The gap between the two is what tailoring is worth.

**The questions.** 123 questions are put to the records, each with the part it asks for and the parts it states marked by hand. 38 are people's own questions on that paragraph (SQuAD 2.0), word for word; 85 I wrote.

| kind | | n | people's | mine |
|---|---|---|---|---|
| true | the page answers it | 33 | 18 | 15 |
| paraphrase | the same in other words | 30 | 1 | 29 |
| swap | a participant, a role or a date changed for another | 39 | 12 | 27 |
| open | asks for a part the page does not give | 10 | 2 | 8 |
| denied | takes for granted what the page says is not so | 4 | 1 | 3 |
| deed | participants and date kept, what was done changed | 7 | 4 | 3 |

The swap of the St1 case is among them, at the sentence SECOND-1 read: "When did St1 and Reitan Group announce an agreement?". So are "On what date did CBS Records acquire SCA?" (people's; buyer and bought changed places, both names in the sentence) and "In what year did Sayyid Ahmad defeat the Sikh Army near Balakot?" (mine; winner and loser changed places).

**The join.** A program, no model. Every part the question states has to be the record's own (a name by its words, "Shell" for "Royal Dutch Shell"; a date if the two can be one day, "2007" for "27 August 2007"), and the part it asks for has to be there. Then the answer is that part. If a stated part is another name or date, or the page says the thing is not so: no answer. If the record lacks a part the question states or asks for: no answer.

**What is compared**, on the same 123 questions:

- **by hand**: the join on the record as I wrote it. The most the program can do.
- **as pointed**: the join on the record the model pointed out.
- **on both sides**: the same, with the question's own parts pointed out by the model too (what it asks for, one of three; what it states, from the question's own names and dates).
- **the verifier**: the mind as it is, reading the marked sentence by itself (`_written`, as in SECOND-1 and VIEW-1), answering at 3 in 4. And the same with the paragraph's own "can this be answered", the comparison arm Danny's reader asked for.
- **both**: the verifier's answer, given only where the join as pointed does not object.

## Known before the run (no model)

| | |
|---|---|
| parts asked for | 86: who 33, who else 20, when 33 |
| of those, the page does not say | 11: who 6, when 5 |
| named only outside the marked words ("he", "It") | 6 |
| taking the first span offered every time would be right for | 54 of 86: who 16, who else 12, when 26 |
| swaps with every name and number somewhere in the paragraph | 37 of 39 |
| swaps with every name and number in the marked sentence itself | 9 of 39 |
| **by hand**: true and paraphrase answered right | 62 of 63 |
| by hand: swaps, open and denied answered | 0 of 53 |
| by hand: deed answered (wrongly) | 7 of 7 |

The one true question lost by hand is "What refused to appoint a slaveholder as a missionary?": the record says the appointing is not so, and cannot tell a question about the refusing from one about the appointing. That and the seven are one limit, known beforehand: **the record holds who, with whom, when and whether. It does not hold what was done.** A question that keeps the participants and changes the deed goes straight through this join. The seven are there so that nobody reads a good result on swaps as more than it is.

The by-hand result is as clean as it is partly because one hand wrote the records and the questions' parts.

## Forecast

**The pointing, asked in the event's own words** (86 parts).

| | forecast |
|---|---|
| the reply would begin with a number it was offered (half its weight or more) | 80 to 86 of 86 |
| **right, every part** | **60 to 74 of 86** (first offered: 54) |
| where the page has it (75): who 27, who else 20, when 28 | 19 to 25, 13 to 18, 24 to 28 |
| named only outside the marked words (6) | 2 to 5 |
| **where the page does not say (11): it says none** | **2 to 6** |
| it says so: it happened (28), it did not (4), someone reports it (5) | 24 to 28, 2 to 4, 1 to 4 |
| whole records right, every part and the stance | 12 to 24 of 37 |
| surer where it is right than where it is wrong (0.5 is a coin) | 0.60 to 0.85 |

**Asked the same way of every event.**

| | forecast |
|---|---|
| right, every part | 45 to 64 of 86, and 6 to 22 fewer than in its own words |
| who, who else, when | 14 to 22 of 33, 7 to 14 of 20, 23 to 29 of 33 |
| it says so: it happened, it did not, someone reports it | 23 to 28, 0 to 2, 0 to 3 |

**The questions.**

| | by hand (known) | as pointed | the verifier | both |
|---|---|---|---|---|
| true and paraphrase answered right, of 63 | 62 | **38 to 52** | 10 to 26 | 7 to 22 |
| swaps answered, of 39 | 0 | **0 to 6** | 1 to 6 | 0 to 2 |
| the St1 question answered | no | no | yes | no |
| open answered, of 10 | 0 | 4 to 8 | 0 to 3 | 0 to 2 |
| denied answered, of 4 | 0 | 0 to 2 | 0 to 2 | 0 to 1 |
| deed answered, of 7 | 7 | 4 to 7 | 0 to 3 | 0 to 3 |

| | forecast |
|---|---|
| true questions lost by the pointing (by hand right, as pointed not) | 10 to 24 |
| wrong answers let through by the pointing (swap, open, denied) | 4 to 13 |
| the verifier with the paragraph's "can": right, against the verifier alone | within 4 |
| on both sides: what the question asks for, pointed right | 85 to 115 of 123 |
| on both sides: true and paraphrase answered right | 24 to 44 of 63 |
| on both sides: swaps answered | 0 to 8 of 39 |

In a sentence: I expect the model to point well at what is there and badly at what is not. So the join stops the changed participants, gives two or three times the right answers the verifier does at this line, and answers most of the open questions wrongly, because the model fills a part the page left empty.

## What follows from each outcome

- **Parts that are there pointed right 64 of 75 or more, and "none" said 7 of 11 or more.** Then a record can be made by pointing and kept. The next step is the one the reader named: one event across four moments (learned, asked afresh, one participant revised, asked for now and for then), with the total work set beside ordinary retrieval.
- **Parts that are there pointed well, "none" said 5 of 11 or fewer.** Then the reply has an edge and the model does not use it. The next run asks for the edge by itself first: a yes or no, "does the passage say who …?", which is the act the mind's unit was made for, and points only after a yes.
- **In its own words beats the same-for-all by 10 parts or more.** Then the question has to come from the event's words, and something has to write it. The asker's "write one question that this answers" is the one writing act that has worked; a short table of questions by kind of deed is the other way.
- **Parts that are there pointed right under 45 of 75.** Then pointing among names fails at this size, and what is left is one yes or no for each span, or a larger reader.
- **The verifier answers no more than one swap, and the join as pointed answers as many.** Then at this line the join stops nothing the verifier lets through, and its worth, if any, is the right answers the verifier holds back.
- **On both sides falls well below as pointed.** Then the question's parts are the next gap, apart from the page's.

## What this is not

Not a frozen result, and not a rate. I picked the 37 events from articles already in use, I wrote 85 of the 123 questions knowing the method, and I wrote every record. The span finder was fitted to these paragraphs. The questions in the event's own words were written by hand, so the first arm is not something the mind can do yet. Reading the first word of the reply as a number is not what the model would write if left to it; the weight on the numbers offered says how far apart the two are. The three parts do not hold what was done (above). One model at one size.
