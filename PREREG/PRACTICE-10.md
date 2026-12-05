# Forecast for the tenth practice: a ladder of sizes, and a tare fixed beforehand

Written before the run, in the commit that starts it. Practice: nothing here is a bar or a gate's result.

## Nothing changes in the loop

What changes is the belief. One family of models at four sizes, and one model of another family, are each given the same loop, the same pages and the same questions:

| belief | size | file |
|---|---|---|
| qwen-0.5b | 0.5B | Qwen/Qwen2.5-0.5B-Instruct-GGUF, q4_k_m |
| qwen-1.5b | 1.5B | Qwen/Qwen2.5-1.5B-Instruct-GGUF, q4_k_m (the one Wake has used throughout) |
| qwen-3b | 3B | bartowski/Qwen2.5-3B-Instruct-GGUF, q4_k_m (research licence: measured, not shipped) |
| phi-3.5-mini | 3.8B | bartowski/Phi-3.5-mini-instruct-GGUF, q4_k_m (another family) |
| qwen-7b | 7.6B | bartowski/Qwen2.5-7B-Instruct-GGUF, q4_k_m |

Two of the four Qwen files were quantised by someone else. That is a second difference besides size, and it is not controlled.

Real documents: 20 articles of the training set's practice half, drawn afresh from this commit's hash, in four parts of five. Half the questions cannot be answered from the pages. The three smaller Qwen models get 16 questions an article (320 in all) and 80 plain questions about other articles; phi-3.5-mini and qwen-7b get the first 8 an article of the same ones (160) and 40 of the plain ones. Every number is taken for every look. Where two beliefs are compared it is on the questions both were asked.

Lanes: the seventh practice's study ([gates/ahead.py](../gates/ahead.py)), four towns, 64 questions a condition, for each belief.

## Why

On articles it had never seen (ninth practice) the 3.8B model was worse than the 1.5B one: wrong in 18 of 53 things it said against 10 of 56, by the scorer; 8 against 3, read by hand. Its three checks all said yes at 0.99 or more for 27% of its looks, and it was right on 53% of those. The 1.5B model's did so for 5% of its looks and it was right on 93%. Those two models differ in size and in family. This run takes one family through four sizes to see which of the two it is.

It also tests, with numbers fixed beforehand, what was found after the fact in those rows: that a belief's four numbers, weighed once by what they proved worth, give each look a chance of being right that can be taken at its word ([gates/weigh.py](../gates/weigh.py)).

## Forecast

### The eye: does it read right with the page in front of it?

Of the questions that can be answered, the share for which one of its looks read the right answer. Ninth practice: 66% (1.5B) and 64% (3.8B).

| qwen-0.5b | qwen-1.5b | qwen-3b | phi-3.5-mini | qwen-7b |
|---|---|---|---|---|
| 38 to 55% | 58 to 72% | 62 to 78% | 56 to 72% | 66 to 84% |

It rises with size within the family: 7B above 1.5B by at least 5 points, 0.5B below 1.5B by at least 8.

### Its yes: honest or cheap?

Looks where all three checks are at 0.99 or more: what share of all looks, and how often the reading is right.

| | qwen-0.5b | qwen-1.5b | qwen-3b | phi-3.5-mini | qwen-7b |
|---|---|---|---|---|---|
| share of looks | no forecast | 3 to 8% | 6 to 24% | 22 to 34% | 10 to 32% |
| right, of those | no forecast | 82 to 98% | 75% or more | 48 to 70% | 78% or more |

I lean, about 2 to 1, towards family and not size: the larger Qwen models say yes more often because they read right more often, and stay right at least three times in four when they do. The other reading is that a larger model's yes is cheaper whatever its family. That one holds if qwen-3b or qwen-7b has those firm yeses on 15% or more of its looks and is right on fewer than 70% of them.

### The loop as it stands, its three lines unchanged

Scored by the loop's own rule of sameness against the one accepted answer.

| | qwen-0.5b | qwen-1.5b | qwen-3b | phi-3.5-mini | qwen-7b |
|---|---|---|---|---|---|
| said right, of what can be answered | 5 to 18% | 24 to 36% | 28 to 48% | 36 to 52% | 34 to 58% |
| wrong, of what it said | 15 to 45% | 11 to 24% | 10 to 26% | 24 to 40% | 8 to 24% |
| said something to an off-topic question | at most 4 of 80 | at most 2 of 80 | at most 2 of 80 | at most 3 of 40 | at most 2 of 40 |

The lines were drawn for the 1.5B model. A model that answers in longer sentences is held back by them, because sureness counts wordings and a long answer has many (on right readings of six words or more it averages 0.55 for the 1.5B model, against 0.83 for one or two words). So a better eye may show less here than it should.

### A tare fixed before the run

For the two beliefs with rows in hand, the weights and the start are fixed in [gates/tares.json](../gates/tares.json), drawn on every row those beliefs have (two sets of dev articles and the ninth practice). Two kinds: each of the four numbers given its own weight, and one unit for all four (the plain sum).

With a tare a look has a chance of being right, and no line needs drawing: a look is said when its chance is the chance asked for. Seen after the fact on the ninth practice's articles, with a tare drawn on dev articles only (1.5B, each weighed): asked for 2 in 3, it said 58 right and 13 wrong, and the tare had expected 13.7 wrong; asked for 3 in 4, 43 and 6, expected 7.4. The three lines gave 46 and 10.

On the new articles:

| | qwen-1.5b, each weighed | qwen-1.5b, one unit | phi-3.5-mini, each weighed |
|---|---|---|---|
| orders right looks above wrong | 0.89 or more | 0.88 or more | 0.88 or more |
| bits lost a look (knowing only the rate loses about 0.68) | at most 0.44 | at most 0.46 | at most 0.47 |
| asked for 2 in 3: wrong, of what it says | 10 to 24% | 12 to 27% | 15 to 36% |
| asked for 3 in 4: wrong, of what it says | 5 to 18% | 5 to 20% | 10 to 32% |
| counted wrong against what the tare expects, at 2 in 3 | within 6 | within 8 | over by 2 or more |
| right at 2 in 3, against the three lines | at least 4 more, at a wrong share no more than 3 points higher | at least as many | no forecast |
| said to an off-topic question, at 2 in 3 | at most 2 of 80 | at most 2 of 80 | at most 2 of 40 |

For phi-3.5-mini I forecast a miss: even with the ninth practice's rows in its tare, on those rows it says 13 wrong at 2 in 3 where it expects 8. Part of that is the scorer. This model answers in sentences, and with one accepted wording more of its right answers are called wrong (read by hand, 9 or 10 of its 18 in the ninth practice were right or could be defended from the page). Read by hand, its count will be within 4 of what its tare expects.

Each-weighed against one-unit, for the 1.5B model: each-weighed loses fewer bits a look, by 0.02 or less. If one-unit is within 0.015, the single unit is enough and it is the better law, being shorter, and it is the one that goes into the loop.

### The three new beliefs: a tare drawn on half, tried on the other half

No rows in hand, so each is weighed on two of the four parts and tried on the other two, both ways ([gates/weigh.py](../gates/weigh.py), `halves`).

- Each-weighed loses fewer bits a look than knowing only the rate, in all six trials.
- One-unit loses no more than each-weighed plus 0.02, in at least 4 of the 6. A tare drawn on ten articles has too few looks to weigh four numbers apart: on the ninth practice's halves the weight of one check came out at 0.07 on one half and 0.23 on the other, while the single unit came out at 0.26 and 0.23.
- It orders right above wrong at 0.85 or more for qwen-3b and qwen-7b in all four of theirs. For qwen-0.5b: 0.72 or more.
- As an ordering: with the best line that could be drawn on the tried half at the three lines' count of wrong, it says at least as many right as the three lines do, in at least 4 of the 6. (The line is chosen on the rows it is tried on, so this says how well the sum orders looks and nothing about a rule that could be used.)
- As a rule: asked for 3 in 4 with the one-unit tare drawn on the other half, no more than 25% of what it says is wrong by the scorer, in at least 4 of the 6. The halves are small (for qwen-7b, 40 questions that can be answered), so this is a loose forecast.
- Read by hand, at least a third of what the scorer calls wrong for qwen-3b and qwen-7b on questions that can be answered will be right answers in other words.
- The check that sees the answer (`says`) gets the smallest weight of the three checks for at least 2 of the 3 new beliefs, drawn on all their rows. Seen so far: 0.12 of 0.28, 0.12, 0.23 (1.5B) and -0.02 of 0.16, -0.02, 0.14 (3.8B).

### Lanes: does a bigger belief count, or copy?

Seventh practice, 1.5B and 3.8B: asked about a place on another lane, the share of what it might say that gave this lane's value was 0.65 and 0.17. With one note and with eight it was 0.81 and 0.78 (1.5B), 0.63 and 0.73 (3.8B). A fair reasoner goes from 0.67 to 0.90.

| | qwen-0.5b | qwen-1.5b | qwen-3b | phi-3.5-mini | qwen-7b |
|---|---|---|---|---|---|
| another lane's place given this lane's value (mean share) | 0.45 to 0.9 | 0.5 to 0.8 | 0.25 to 0.7 | 0.05 to 0.35 | 0.1 to 0.5 |
| eight notes less one note (the fair reasoner: +0.23) | under +0.15 | under +0.15 | under +0.15 | under +0.2 | under +0.15 |

- Copying falls with size in the family: qwen-7b below qwen-1.5b by 0.15 or more.
- No belief on the ladder gets surer with more cases the way a fair reasoner does. If qwen-7b rises by 0.15 or more from one note to eight while keeping the other lane under 0.3, then a large enough belief does the counting itself, and the loop need not.
- A look that follows the pattern is kept against what it held (eight notes) at most 8 times in 64 for every belief; a look that breaks it, at least 58 in 64 (qwen-0.5b: at least 48).
- The merged line, asked about a place it does not name, passes the three checks at most 3 times in 64 for the four larger beliefs.

## What it is for

Three decisions.

1. **Which belief.** If qwen-3b or qwen-7b, with the lines as they stand, says 10 points more of what can be answered than qwen-1.5b at no higher share wrong, on the questions both were asked, the next loop is built and practised with that one beside the 1.5B. If neither does, bigger waits until the lines are replaced.
2. **Whether the lines are replaced by a chance.** If the fixed tare for qwen-1.5b holds (asked for 2 in 3 and for 3 in 4, its wrong share inside the range and its count within reach of what it expected), the next practice puts the sum into the loop with a tare for each belief. The standard then means what it says: nothing is said that has less than that chance of being right.
3. **Who does the counting.** If no belief counts cases as a fair reasoner would, the loop does it: k of m, as odds.

## What would change the plan

- If the fixed tare for qwen-1.5b, asked for 3 in 4, is wrong in more than 25% of what it says, or asked for 2 in 3 says fewer right answers than the three lines, it does not carry. The sum is kept as a way of ordering looks and dropped as a way of deciding.
- If a larger Qwen model's firm yes is right less than 70% of the time (above), then no belief's yes is taken at its own word in any later loop, whatever its size, and what the belief does (what it says when asked again) carries more of the decision than what it says about itself.
- If qwen-7b jobs run out of time on these machines, what finished is reported as it stands and the 7B is run again with fewer questions.

## Added 5 December, about 22:10 UTC: a line that can be promised

Before any row of this run was pulled. I had read the logs of its finished jobs (the loop's counts under its three lines, by belief, and the lanes). The numbers this addition is about are not in those logs.

A line drawn where the count looks good promises too much, and the fewer looks it was drawn on, the more. Counting alone gives an honest version: the lowest line at which what has been seen leaves no more than the share asked for wrong, nine times in ten ([gates/weigh.py](../gates/weigh.py), `promised_line`; the idea is an old one in selective prediction, a bound on a count with nothing assumed about how the numbers lie). It also says when no promise can be made.

Tried after the fact, from dev articles to the ninth practice's: for the 1.5B model the promised line kept its promise 4 times in 5, where the line by the count alone kept it 3 times in 6. For the 3.8B model no line could be promised at 15%, and the one at 25% broke.

Lines promised from every row in hand are in [gates/promises.json](../gates/promises.json), with the tares unchanged. On this run's rows:

- **qwen-1.5b:** of its four promised lines (25% and 15%, each weighed and one unit), at least three keep their promise by the scorer's count. At the two 15% lines it says 35 to 60 right answers.
- **phi-3.5-mini:** no line can be promised at 15%. Its two lines at 25% break by the scorer's count, as they did before. Read by hand, they hold.

A promise holds for rows like the ones it was drawn on. A third of those rows are the same half of the same set under the same scorer. The rest are dev articles, where the scorer is kinder.
