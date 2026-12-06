# Forecast for the twelfth practice: one mind

Written before the run, in the commit that starts it. Practice: nothing here is a bar or a gate's result.

## What is new

Two things were found this week and never put together.

- **On real pages, writing vouches for more.** An answer written and weighed by its four numbers is said more often than a sentence pointed at and weighed by one yes: 51 right answers against 30 on the same questions, at about the same share wrong (eleventh practice, [NOTES.md](../NOTES.md)).
- **In a life, the world's own sentences hold more.** Counted now from the eleventh practice's rows: late in the life, with the files away, the two minds that write had let go of 45 and 46 of the 144 facts they were asked about. The mind that points had let go of 12. Of what each still held, each said nearly all (95 of 99, 94 of 98, 130 of 132). So the gap between them was room and not remembering: 33 sentences fit where 25 questions with their answers did.

And one thing seen while putting them together. **Writing an answer is a way of pointing.** The words of a question alone find the answer's sentence for 61 of 80 questions when the right page is in hand (the pointing study). The answer the model expects once it has read the page, laid against the page, finds the sentence it was read in. So the expectation is the cue, the world's sentence is the answer and the thing worth keeping, and the four numbers say how far to trust it.

The mind that does this is `Pointer(point={"read": "written", ...}, tare=unit)` in [wake/pointer.py](../wake/pointer.py):

1. A page of the world is read by writing an answer and weighing its four numbers with the belief's unit, as the loop in the frozen run on real documents does.
2. What it says has to be at a sentence of the page. An answer whose words are in no sentence has no place, and nothing is said.
3. Not sure enough, it hands over the nearest sentence for the asker to read, when the chance of that place is at least 1 in 10.
4. What it keeps is the world's sentence. What it holds it remembers by pointing, as the mind in the fifth frozen life does.

## What I had seen when this was written

- Everything of the eleventh practice. The rule in 2 was written first, for the reason that a mind which keeps sentences has nothing to keep without one. Counted on the eleventh's rows afterwards: of the 67 readings its unit arm said, 3 had no sentence, and all 3 were wrong.
- On the same rows, this mind would have vouched at the right sentence for 54 of the 160 questions that can be answered and handed the right sentence over for 64 more: 118 of 160. Pointing by words put it there for 96. For the 0.5B model the counts are 16 and 85: 101 of 160. These were counted after the fact on rows I had read. They are what the forecast leans on. They are not a result.
- No verdict of either frozen run in flight ([READS-1](READS-1.md), [LIFE-5](LIFE-5.md)), and nothing of their rows. Three of the eight parts of the first had finished; I had not opened them.

## The run

**Reading.** Twenty articles of the practice half that nothing has read (seed `practice-12`; the 57 used so far are left out by [gates/seen_articles.json](../gates/seen_articles.json)). 320 questions, half of them written as tricks, and 80 plain questions about other articles. Sure enough at 0.75, at most two pages. The units and tares are the ones fixed before the frozen runs.

| arm | belief | how it reads |
|---|---|---|
| qwen-1.5b.one | 1.5B | one mind, as above |
| qwen-0.5b.one | 0.5B | the same, in its own unit |
| qwen-1.5b.pointed | 1.5B | pointing by words, one yes at the place (the eleventh practice's arm), on the same questions |

**A life.** The eleventh practice's four towns (seed `practice-11`, towns 10 to 13), so that it stands beside the three minds already on record there. The 1.5B model, one mind.

## Forecast: reading

| | 1.5B, one mind | 0.5B, one mind | 1.5B, pointed |
|---|---|---|---|
| vouched for, of 400 questions | 55 to 80 | 12 to 32 | 30 to 50 |
| wrong, of what it vouched for (by the scorer) | 14 to 27% | 25 to 50% | 15 to 35% |
| the right sentence in front of the asker, vouched for or handed over, of 160 that can be answered | 105 to 125 | 85 to 110 | 85 to 105 |
| tricks vouched for, of 160 | 4 to 14 | 2 to 10 | 3 to 12 |
| tricks where a sentence is handed over | 40 to 70 | 50 to 80 | |
| plain questions about other articles where anything is put forward, of 80 | at most 4 | 2 to 10 | at most 6 |

- The one mind puts the right sentence in front of the asker for at least 10 more questions than pointing by words does, with the same model.
- Replayed from the one mind's rows as the unit loop would have run (the first look at the chance, place or no place): it would have said 0 to 6 readings that have no sentence, and at most 1 of those is right.
- Wrong among what the 1.5B vouched for, against what its own chances expected: within 6. In the eleventh practice it was 16 against 10.

## Forecast: a life

| | the mind that points (eleventh) | one mind, forecast |
|---|---|---|
| first meetings said right, of 48 | 45 | 45 to 48 |
| wrong, of everything said as known | 0 of 611 | at most 2 |
| files away, same question, right, of 48 | 45 | 44 to 48 |
| files away, other words, right, of 48 | 36 | 33 to 42 |
| a changed value corrected, of 16 | 15 | 13 to 16 |
| facts never met: could not tell, of 24 | 24 | 23 or 24 |
| later, with its present full, right, of 144 | 130 | 122 to 138 |
| every frozen bar met on these four towns | yes | yes |

- It reads more slowly than the mind that points (17 to 19 seconds a look against 10), because it writes.
- Where it differs from the unit arm of the eleventh practice (47 of 48 first meetings, 94 of 144 later) the difference is in the last row: it should hold what that mind let go.

## What it is for

- If it matches the mind that points in the life and the unit loop on pages, there is one mind and not two, and it goes to frozen runs of its own on both gates, bars unchanged. It then becomes what `wake ask` runs.
- If it falls short of either on a frozen bar, the two stay apart and the record says what broke.
- The row I care most about is the third of the reading table. A small model that cannot be trusted to vouch may still be worth having if it puts the right sentence in front of the person two times in three and says nothing when there is nothing. A person reading that sentence has a history the model lacks. That is the one way across a horizon that this project has found.

## Added 6 December, about 02:00 UTC: two changes to the one mind, and the forecast for them

Written before these runs. What I have seen since the forecast above: both frozen verdicts and their rows ([NOTES.md](../NOTES.md)). Nothing of the twelfth practice's own results, which are still running with the mind as it was.

**The two changes** ([wake/pointer.py](../wake/pointer.py)):

1. **What it merely believes gives way to the world.** In the fifth frozen life ten of thirteen wrong answers were beliefs said without a look, with the file about the very thing in reach ("founded in 1662", "opens at 9:00 AM"). Now, before it says something from belief alone with files in reach, it asks of the two pages nearest the question whether either can answer it. If neither can, it says what it believes, as belief. If one can, it reads as it would for anything else, and the belief is said only if the reading finds no place worth one chance in ten. With the files away, a belief stays unsaid when something it holds has one chance in ten of answering.
2. **An answer in other words has a place.** Rule 2 above said an answer whose words are in no sentence is not said. On the frozen run's rows the three such answers were all right ("Yes", "Belgium"). So where the answer's words are in no sentence, the place is the sentence nearest the statement the model writes of its answer. This makes its reading of a page the same as the loop that passed the frozen run on real documents, in everything but the rare case where no sentence shares a word with that statement.

**The runs.**

- The eleventh practice's four towns again (`[life-one]`), to set beside the same mind without the changes, which is running now.
- Four towns of the fifth frozen life lived again (`[life-again]`): towns 0, 1, 3 and 7, the ones in which something wrong was said. They are spent. Their rows have been read and they can test nothing again, so this is practice. Two minds: the one mind, and the mind that points exactly as it was frozen but for the glance.

**Forecast, the spent towns.**

| | fifth frozen life, these four towns | one mind | points, with the glance |
|---|---|---|---|
| wrong, said from belief alone | 10 | 0 to 2 | 0 to 2 |
| "When was the Wren observatory founded?" and the two art schools' hours | wrong 10 times | read from the page and right | read from the page and right |
| "Who manages the Pendry archive?" | wrong 3 times, by pointing | right, or not said | wrong again (nothing in it changed) |
| wrong, of everything said | 13 | at most 3 | 3 to 6 |
| schoolbook facts the files also state: looked at (of 40) | 0 | 30 to 40 | 30 to 40 |
| of those, kept | 0 | at most 2 | at most 2 |
| unrelated schoolbook questions still said from belief | all | at least 95% | at least 95% |

**Forecast, the eleventh practice's towns.** First meetings within 2 of the same mind without the changes. Nothing wrong said, or at most 2. It reads more: every schoolbook fact the files state is now looked at once each time it is asked, where before none were.

**What I am unsure of.** Whether "can this page answer it?" says yes too easily for a small model. If it does, unrelated questions get read for and a few go unsaid. The last row of the table is where that would show.

## Added 6 December, about 02:08 UTC: the same act for remembering as for reading, in the towns

Written before this run. The mind and the reason are in [PAGES-1.md](PAGES-1.md), added at the same time. Here it lives the eleventh practice's four towns (`[life-same]`, arm `qwen-1.5b.same`), with the glance and the place for an answer in other words, like the second run of the one mind.

Beside it, from the twelfth practice's logs, the one mind as first built: 47 of 48 first meetings, 47 carried, 37 in other words, 133 of 144 later, nothing wrong.

| | one mind (seen) | same act, forecast |
|---|---|---|
| first meetings said right, of 48 | 47 | 45 to 48 |
| files away, same question, of 48 | 47 | 44 to 48 |
| files away, other words, of 48 | 37 | 38 to 45 |
| later, with its present full, of 144 | 133 | 122 to 136 |
| wrong, of everything said | 0 | at most 2 |

The row that matters is the third. The two minds that write with everything they hold in view found 40 and 39 of 48 in other words, and the fifth frozen life found 63 of 96 by pointing, three over its bar. If writing with what comes to mind in view finds 40 or more, this is the better way to remember, and it is what goes to the frozen run.

## Added 6 December, about 02:43 UTC: the mind put forward, practised as it will be frozen

Written before these runs. What I have seen since the last addition: the twelfth practice's records and the life on real pages, both in [NOTES.md](../NOTES.md); from the logs of finished jobs, four of the eight spent towns lived with the glance (nothing wrong in 642 things said, and the wrong answers of the fifth frozen life in towns 1, 3 and 7 are gone), and one of the four practice towns. Nothing yet of the mind that remembers as it reads, in towns or on pages.

One thing those logs showed that I had not forecast. With the glance, the mind reads the file before saying a schoolbook fact the file also states, and in 9 of 60 such questions it then said nothing: it had believed "60 minutes", read "60 minutes", was not sure enough of the reading, and so kept quiet. So one more rule, written at 02:38 ([wake/pointer.py](../wake/pointer.py)): when what it read at a place on the page says the same as what it believed, it says it. Two views saying one thing do not need either to be sure alone.

**The mind put forward** is `--read written --recall written` with that rule: a page and what it holds are read by one act and weighed with one unit, the world's sentence is kept, the nearest sentence is handed over, and a belief gives way to the files unless they say nothing or say the same. This run is its practice as it stands: the eleventh practice's four towns (`[life-same]`) and the four spent towns of the fifth frozen life (`[life-again]`).

| | forecast |
|---|---|
| the eleventh practice's towns: first meetings, carried, other words, later, wrong | 45 to 48, 44 to 48, 38 to 45, 122 to 136, at most 2 (as written at 02:08) |
| spent towns: wrong, of everything said (the fifth frozen life: 13) | at most 2 |
| spent towns: first meetings right, of 48 | 44 to 48 |
| spent towns: files away, other words, of 48 | 34 to 44 |
| both: schoolbook facts the files also state, said right (of 80 each) | 74 to 80 |
| both: of those, kept | at most 2 |
| both: a wrong belief said because a reading it was not sure of said the same | none |

If the last row is not none, the new rule is the hole it was meant to close, turned round, and it comes out again before anything is frozen.

## Added 6 December, about 03:05 UTC: the mind put forward again, now that a sentence remembers what it was asked

Written before this run. The run announced at 02:43 was stopped before it began: the life on real pages showed that the mind it would have practised carries half of what it keeps there ([PAGES-1.md](PAGES-1.md), added at the same time as this). What I have seen since 02:43: all eight spent towns lived with the glance (the one mind: nothing wrong in 654 things said, where the fifth frozen life had 13 in those towns; the mind that points: 3, the same pointing error as before, and no belief said wrongly); three of the four practice towns for the one mind with the glance (nothing wrong in 502); and one practice town for the mind that remembers as it reads (12 first meetings, 11 carried, 7 of 12 in other words, nothing wrong).

The mind put forward is now: one act and one unit for a page and for what it holds; the world's sentence kept, with the questions it has answered; the same question settled from memory; the nearest sentence handed over; a belief giving way to the files unless they say nothing or say the same. The eleventh practice's four towns (`[life-same]`) and the four spent towns of the fifth frozen life (`[life-again]`).

| | forecast |
|---|---|
| practice towns: first meetings right, of 48 | 45 to 48 |
| practice towns: files away, same question, of 48 | 45 to 48, and no fewer than first meetings less one |
| practice towns: files away, other words, of 48 | 32 to 42 (lowered from 38 to 45: the one town seen gave 7 of 12) |
| practice towns: later, with its present full, of 144 | 128 to 140 |
| spent towns: first meetings, same question, other words, of 48 | 44 to 48, 43 to 48, 30 to 42 |
| both: wrong, of everything said | at most 2 each |
| both: schoolbook facts the files also state, said right, of 80 | 74 to 80 |
| both: a wrong belief said because an unsure reading said the same | none |

If these hold it goes to the sixth frozen life as it stands.

## Added 6 December, about 03:10 UTC: which way to remember what was asked in other words

Written before this run. What I have seen since 03:05: the whole first run of the mind that remembers by writing, without the rule that a sentence remembers its questions. In the four practice towns: 47 first meetings, 46 carried, 130 of 144 later, nothing wrong in 662, and **30 of 48 in other words, where I had said 38 to 45 and the mind that remembers by pointing found 37.** On real pages it carried 10 of 16 where pointing carried 8, and answered 5 of 16 second questions where pointing answered 6.

So remembering by writing is not the better way to weigh a question it has not been asked before. In the towns it is the worse one, and 30 of 48 is one over the frozen bar. With the same question now settled by the sentence's own record, what is left for either way to do is exactly that: questions in other words, and questions nobody asked. Pointing does those at least as well and asks the model three things where writing asks five.

**So there are two candidates, and this run is the second:** the one mind (a page read by writing and weighed with the unit; what it holds remembered by pointing) with the three rules added tonight: a sentence remembers its questions, a belief gives way to the files, and a belief the files agree with is said. The first candidate, the same with remembering by writing, has been running since 03:04. The same towns and pages for both (`[life-one]`, `[life-again]`, `[pages-one]`).

| | remembers by writing (running) | remembers by pointing (this run) |
|---|---|---|
| practice towns: first meetings, same question, later (of 48, 48, 144) | 45 to 48, 45 to 48, 128 to 140 | the same |
| practice towns: other words, of 48 | 26 to 36 | 33 to 42 |
| spent towns: other words, of 48 | 24 to 36 | 30 to 40 |
| real pages: carry, said, of those it kept | 90 to 100% | 90 to 100% |
| real pages: the second question, right, of those held | 20 to 50% | 25 to 55% |
| wrong, of everything said, in each set of towns | at most 2 | at most 2 |

Whichever finds more in other words without saying more that is wrong goes to the sixth frozen life. I expect it to be pointing.
