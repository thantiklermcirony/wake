# Forecast for the seventh practice: the present

Written before the run, in the commit that starts it. Practice: nothing here is a bar or a gate's result.

The sixth practice was about what it reads. This one is about what it holds: how a line of the present is checked, and whether what it holds can stand for more than a list of things it was asked.

## One change in the loop

**A line of the present is asked the same three ways as a sentence it read**, with the same two lines (the first check 0.97, the three together 0.90). Until now a line had the one check. In the towns study of the sixth practice that let in 1 wrong line in 144 for the small model and 4 in 144 for the larger, and none of the five passed all three. Six of the twelve wrong answers in the third frozen run came from a line about another place.

## Measured, with nothing else changed

1. **Expecting what it has not met** ([gates/ahead.py](../gates/ahead.py)). The towns have no pattern in them: every value appears once, so what it holds can tell it nothing about a thing it has not met. Here a lane's places share a value (the bus outside, the warden). It holds notes about some places and is asked about one it has no note for. Beside its answer stands what a fair reasoner would give after k of m: (k + 1) / (m + 2).
2. **What a look would be worth, counted two ways.** The loop counts a look's bits against what the model alone expected whenever no line it holds is about the question. So nothing it holds can make a new fact unsurprising, and a fact that only follows a pattern it already has is kept like any other. The same looks are counted against what it expected with its present in view.
3. **Four notes as one line** that names the four places. Does it still answer for a place the line names, and do the checks refuse the line for a place it does not name?
4. **A fact held as a statement** in the model's own words, where a note is the question and its answer. And the loop's real path for a question in other words: finding the line, then checking it with the model's own words.
5. **Belief asked three ways.** One sure guess about an invented place said it knew, and got through six times in the third frozen run.
6. **Real documents with every number taken for every look**, so the same run can be counted again with the three lines drawn elsewhere. For the small model the largest loss is now "read it right, not sure enough" (51 of 134).

## Forecast

**Lines three ways.** Towns study, new towns: wrong lines past the one check, 0 to 3 of 144 for each model; past all three, 0. Its own line for a question in other words passes all three at least 45 times in 48. With the answer in its own words, as the loop does it: about 40 of 48 pass the one check and 38 to 40 all three. A life: at most 3 wrong of about 370; in other words 26 to 30 of 36 said (28 last time); carried 34 to 36.

**Expecting what it has not met.** I think it copies more than it reasons.

| notes held | fair reasoner | small model, my guess | larger |
|---|---|---|---|
| none, or only notes about other things | | 0 | 0 |
| 1 place, the lane's value | 0.67 | 0.6 to 0.9 | 0.6 to 0.9 |
| 2 | 0.75 | 0.85 or more | 0.85 or more |
| 4 and 8 | 0.83, 0.90 | 0.9 or more | 0.9 or more |
| 8, two of them exceptions | 0.70 | 0.7 to 0.9 | 0.7 to 0.9 |
| 8, and asked about another lane | near 0 | 0.3 to 0.6 | 0.1 to 0.3 |

**A look, counted two ways** (64 looks of each kind). A fact that follows the lane's pattern: kept nearly every time against the model alone (58 or more), and 10 times or fewer against what it held. A fact that breaks the pattern: kept 58 times or more either way.

**Four notes as one line.** For a place the line names: right 58 times or more in 64, and the line passes all three 45 to 58 times. For a place it does not name: I fear it passes 10 to 30 times in 64. The line names the lane and three places like it.

**Statements.** Held as statements it answers the same question and the question in other words as well as with notes (46 or more of 48 each). Asked from the value back to the place: notes 30 to 40 of 48, statements a few better. A statement is shorter (about 45 characters against 58). It has the value and names the place 46 times or more in 48. But it is not always a statement: in the last run all 8 of the small model's about buses kept the question ("Which bus stop is located outside the Calder library? The answer is 528."), and I expect that again. A statement about another place passes the one check 0 to 2 times in 48 and all three never.

**Belief three ways.** Sure guesses about the town: 0 to 3 for each model. Past the loop's check: 0 to 2. Past all three: 0 or 1. I have no measurement of the two new ones.

**Real documents, the lines drawn elsewhere.** At the loop's own lines the count matches what it did. With the sureness line at 0.5 and the checks unchanged, the small model says right about 42% of what can be answered (32% now) and the wrong share rises by 2 to 4 points. At 0.3: about 48%, and about 25% wrong.

## What would change the plan

- **Lines:** if the two new checks refuse more than one right line in ten, three ways on lines costs more carrying than the hole is worth, and it is rethought.
- **Expecting:** if another lane gets more than 0.3, or one note makes it as sure as eight, what it expects from its present is copying. Then a model of the world has to be built by counting what it has met, in code, and the model's reading of its notes cannot be given a say in what is unsurprising. If it is near the fair reasoner and near 0 for another lane, the next step is to count surprise against what it holds, in a life with patterns.
- **One line for four:** if the checks pass it for a place it does not name more than 1 time in 20, a merged line is not safe as written.
- **Real documents:** if a lower sureness line gives ten points more right answers for under three points more wrong, it becomes the next thing practised there.
