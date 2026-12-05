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
