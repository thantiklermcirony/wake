# Forecast for the eleventh practice: one unit in the loop, on articles nothing has touched

Written before the run, in the commit that starts its first part. Practice: nothing here is a bar or a gate's result.

## What is new

The tenth practice decided that the loop's hand-drawn lines give way to a chance ([NOTES.md](../NOTES.md)). Until now that was only counted afterwards, from rows of a loop that was still deciding by its lines. Here the loop itself does it: `Wake(tare=...)` in [wake/mind.py](../wake/mind.py) takes all four numbers for a reading, adds them as odds with the belief's one unit, and says the reading when its chance is the standard asked for. Nothing else changes: lines of its present and bare belief are judged as before.

The units are fixed in [gates/units.json](../gates/units.json), one for each belief, drawn on every row in hand (1.5B: what one bit is worth 0.249, start -3.99; 0.5B: 0.424, -4.78).

## The run, in two parts on the same questions

Twenty articles of the practice half, by the fixed seed `practice-11`, with every article an earlier practice used left out ([gates/seen_articles.json](../gates/seen_articles.json), after the mistake recorded in NOTES). 320 questions, half of them written as tricks, and 80 plain questions about other articles. Sure enough at 0.75, at most two pages.

| arm | belief | how it reads | part |
|---|---|---|---|
| qwen-1.5b.lines | 1.5B | written, checked against the three lines (the loop that passed the frozen runs) | first |
| qwen-1.5b.unit | 1.5B | written, said at the chance asked for | first |
| qwen-0.5b.unit | 0.5B | the same, in its own unit | first |
| pointing arms | both | a sentence pointed at and vouched for at the chance asked for | second, once the pointing study has given its tares |

A life in four practice towns (seed `practice-11`, both sets of kinds, a present of 2,000 characters, as in the frozen runs) is lived by the 1.5B model twice in the first part: with the lines, and with the unit.

The forecast for the second part is added to this file before that part starts. If the first part's results are known by then, it will say so.

## Forecast, first part: real documents

By the scorer (one accepted wording), as before.

| | 1.5B, lines | 1.5B, unit | 0.5B, unit |
|---|---|---|---|
| said right, of 160 that can be answered | 28 to 42% | 28 to 42% | 8 to 20% |
| wrong, of what it said | 12 to 26% | 8 to 22% | at most 25% |
| wrong, counted, against what the unit expected (the sum of 1 less the chance, over what it said) | | within 5 | within 4 |
| said something to a plain question about another article | at most 2 of 80 | at most 2 of 80 | at most 2 of 80 |

- The unit arm says fewer wrong things than the lines arm on the same questions, and no more than 8 fewer right ones. Counted afterwards on the tenth practice's rows the unit at 3 in 4 said 57 right and 10 wrong where the lines said 64 and 16. The loop itself should say a little more than that count, because where its chance is too low on one page it now reads the next.
- The 0.5B model with its own unit says at least 12 right answers, where under the 1.5B model's lines it said 1 in 160. This is the first time its unit is tried on articles it was not drawn on.
- Replayed on the lines arm's rows (every number is taken there), the unit orders right looks above wrong at 0.90 or more and loses no more than 0.45 bits a look.

## Forecast, first part: a life in the towns

The unit was drawn on looks at Wikipedia paragraphs, where one look in five reads the right answer. In the towns nearly every reading is right. So the start of the unit is wrong for the towns, in the cautious direction: replayed on the fourth frozen run's 390 accepted readings, all of them right, it gives a median chance of 0.93 and would have refused 8.

| | lines | unit |
|---|---|---|
| facts met for the first time, said right (of 48) | 44 to 48 | 41 to 48, and no more than 4 fewer than the lines |
| wrong, of everything said as known | at most 3 | at most 3 |
| files away, same question, right (of 48) | 43 to 48 | within 4 of the lines |
| a changed value corrected (of 16) | 14 to 16 | 13 to 16 |
| facts never met: could not tell (of 24) | 23 or 24 | 23 or 24 |

- Of the readings in the towns that the unit puts between 1 in 2 and 3 in 4 (and so does not say), at least 8 in 10 are right. That is what a start drawn in another world looks like from inside this one: the scale carries, the start does not. It is why an observer has to draw its unit where it stands ([OWN-1.md](OWN-1.md)).

## What it is for

- If the unit arm holds on real documents (wrong share in range, count within 5 of expected, nothing said off-topic) and the life with the unit matches the life with the lines to within the ranges above, the unit loop is the candidate for the first frozen run on real documents, on the half of the articles that has been kept back.
- If it fails on real documents here, where the counted-afterwards version held twice, the difference is in reading on to the next page, and that is looked at before anything is frozen.

## What would change the plan

- If more than 25% of what the 1.5B unit arm says is wrong by the scorer, the unit does not go to a frozen run.
- If the life with the unit says a wrong thing in more than 3 cases, or loses more than 8 first meetings to the lines, the unit stays out of the towns and the lines stay there.

## Added 6 December, about 00:25 UTC: the second part, pointing

Written before the second part starts and before the first part's record exists (its last jobs are still running; I have seen which jobs finished and nothing else). What I have seen: the pointing study ([POINT-1.md](POINT-1.md), recorded tonight) and the study of a unit of its own ([OWN-1.md](OWN-1.md)). Both are on the tenth practice's articles, which this run leaves out.

What those two say, in short, and what the forecast below rests on:

- **Choosing the sentence is best done by code.** The sentence sharing most words with the question was the answer's sentence for 61 of 80 questions on the right page. The models' own choice among numbered sentences: 37, 52, 54, 64 and 64 from 0.5B to 7.6B.
- **One yes-or-no at the chosen sentence orders right places above wrong at 0.93** for the 1.5B model, about what its four numbers do in the loop that writes. But its firmest yes is right only about three times in four on this mix, so asked for 3 in 4 it has little room: with the tare drawn on the study's own rows it vouches for 17 right places and 7 wrong ones. (Read by hand, 3 of those 7 are right answers on another page than the accepted one. The study's rule that only one place is right was too strict, and I wrote that rule.)
- **A unit the 1.5B model drew for itself, with its near twins, did as well on people's questions as the unit drawn on people's marks**: 0.361 bits lost a page against 0.349; asked for 3 in 4, 20 right and 9 wrong against 17 and 7. Without the twins: 27 and 17.

The tares for pointing are fixed in [gates/point_tares.json](../gates/point_tares.json), drawn on the study's rows.

| arm | belief | how the sentence is picked | its unit |
|---|---|---|---|
| qwen-1.5b.point-words | 1.5B | most words shared | from the study's marked rows (one yes-or-no) |
| qwen-1.5b.point-point | 1.5B | the model's own choice | the same kind |
| qwen-1.5b.point-own | 1.5B | most words shared | **drawn by the model itself on each part's own pages**, from forty questions and near twins it makes ([wake/unit.py](../wake/unit.py)) |
| qwen-0.5b.point-words | 0.5B | most words shared | from the study's marked rows (yes, and whether the page can answer) |
| qwen-0.5b.point-own | 0.5B | most words shared | drawn by itself |

A life in the same four towns is lived by the mind that points ([wake/pointer.py](../wake/pointer.py)), whose present holds only sentences as the world wrote them: once with the tare from the study, and once with a unit it draws for itself on the town's pages before it starts.

### Forecast: real documents

By the scorer on the words it reads off the sentence it vouches for, as for the written arms.

| | 1.5B, words | 1.5B, its own choice | 1.5B, its own unit | 0.5B, words | 0.5B, its own unit |
|---|---|---|---|---|---|
| said right, of 160 that can be answered | 14 to 28% | 10 to 24% | within 8 points of the words arm | 6 to 18% | at most 6% |
| wrong, of what it said | 15 to 34% | 15 to 36% | within 10 points of the words arm | at most 35% | at most 3 things |
| said something to a plain question about another article | at most 2 of 80 | at most 3 of 80 | at most 2 of 80 | at most 3 of 80 | at most 1 of 80 |
| the right sentence put in front of the asker, vouched for or handed over, of 160 | 50 to 70% | 40 to 62% | as the words arm, within 5 points | 45 to 68% | |
| tokens read a question (median), against the unit arm of the first part | under half | under two thirds | | | |

- **I expect pointing to do worse than the written loop with its unit at this standard**: fewer right answers and a higher share wrong. One yes-or-no is one witness. The written loop has four numbers. What pointing buys is the place, the cost, and a third outcome.
- The unit the 1.5B model draws for itself: one bit worth between 0.5 and 1.4 in at least three of the four parts (the marked one is 0.74), and the forty questions give it at least 150 looks with 20 or more right.
- The 0.5B model's own unit is too cautious, as in the study, and it vouches for almost nothing.

### Forecast: a life in the towns, the mind that points

The tare from the study was drawn where one look in seven is right. In the towns nearly every reading is right, and a right reading there gets a yes of about 0.995, where this tare wants 0.993 or more from two witnesses at once.

| | tare from the study | a unit of its own, drawn in the town |
|---|---|---|
| facts met for the first time, said right (of 48) | 26 to 42 | 30 to 46, and at least as many as the other |
| wrong, of everything said as known | at most 3 | at most 4 |
| files away, same question, right (of 48) | 20 to 40 | 22 to 44 |
| files away, other words, right (of 48) | 14 to 34 | 14 to 36 |
| a changed value corrected (of 16) | 8 to 15 | 8 to 15 |
| facts never met: could not tell (of 24) | 23 or 24 | 22 to 24 |

- **I expect the mind that points to fall short of the frozen bars with the study's tare** (first meetings under 80%), by being too cautious and not by being wrong.
- About even that drawing its unit in the town gets it 4 or more first meetings beyond that. It turns on whether the near twins it makes there fool it. A twin about another place should not. A twin that changes "weekdays" to "weekends" on the same sentence should.
- Where every sentence of a page shares the same words with the question, the model has to choose among them, and the study says a 1.5B model chooses the right numbered sentence two times in three on Wikipedia. Town sentences are plainer. If it chooses wrongly here, the place is refused and nothing wrong is said.

### What it is for

- If a pointed arm says at least as many right answers as the unit arm with no higher share wrong, pointing replaces writing for reading a page, and goes to its own frozen run.
- If it does worse, as I expect, the written loop with its unit is the one put forward for [the frozen run on real documents](READS-1.md), and pointing stays where it is cheaper and needed: the third outcome, and the present of sentences.
- If the unit the model draws for itself does as well as the marked one here, on pages it was drawn on and questions it never saw, then `wake` draws its unit on the folder it is given, for whatever model it is given.
- The life says whether the mind that points can replace the one that passed four frozen runs. It has to match it before it does.

## Added 6 December, about 01:20 UTC: the unit drawn in the town, again, with a near twin counted only where it was made

Written before this run. What I have seen: the second part's records, in which the mind that points with a unit of its own said 14 of 48 first meetings and nothing wrong; and, from the logs of the finished jobs of the near-twins study ([TWINS-1.md](TWINS-1.md)), that the same mind with the study's tare was fooled by none of 192 twins made by code, and the loop that writes by 4.

So the near twins the model made for itself in the towns cannot have been what fooled it. Asked to change one detail of a question about one place, it will often name another place, and in a town another place has an answer to the same question on its own page. I counted every such look as wrong. That was a mistake in [wake/unit.py](../wake/unit.py), and I had even written it down as something that would happen "now and then". In a town it happens most of the time.

The change: a twin is counted only on the page its question was made from, where what it points at is known to be wrong. On Wikipedia this changes almost nothing (recounted on the study's rows: one bit worth 0.89 with a start of -4.44 where it was 0.95 and -4.82, and the same 20 right and 9 wrong on people's questions).

The same four towns, the same mind, the same forty sentences.

- First meetings said right: 36 to 46 of 48 (it was 14).
- Wrong, of everything said as known: at most 4.
- The units: one bit worth more than 0.7 in at least three of the four towns (they were 0.52 to 0.59), or a start above -3.5.
- If it is still under 30 first meetings, the labels were not the cause, or not the only one, and what it wrote is on record this time to be read.
