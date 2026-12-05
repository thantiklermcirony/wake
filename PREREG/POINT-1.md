# Forecast: is the answer already on the page, and can the belief point at it?

Written 2026-12-05, about 20:40 UTC, while the tenth practice (commit 5ed58ea) was running and before any of its rows had been pulled or read. Committed then (`f867868`, with two dated additions in `a863409` and `d33a8d7`). Pushed about 21:55 UTC, while that run was still going, with the workflow changed so that a push no longer stops a run. Between the last of those commits and the push I read the logs of the tenth practice's finished jobs (counts by size, on the lanes and on documents). Nothing in this file was changed after that except this paragraph. Practice: nothing here is a bar or a gate's result.

## The idea

A question and its answer are one statement seen from two sides. Whoever wrote the page held all of it. Whoever asks holds all of it but one part. So nobody has to write the answer. It is on the page already, and what is left is to point at the sentence it is in, or to say that no sentence here is it.

That bounds what can happen: a page of N sentences leaves N + 1 possibilities. The loop as it stands does not use the bound. It lets the model write an answer in its own words, counts how much of what it might write says the same thing (a floor, because wordings are without number: on right answers of six words or more it averages 0.55), finds the sentence afterwards by matching words, and then asks the model three yes-or-no questions about it. A scorer then has to compare the words with an accepted wording, and about half of what it calls wrong is right.

With the bound, nothing is written, so nothing can be made up. The shares over N + 1 possibilities add to one, so sureness is exact and not a floor. Right is exact too: the sentence that holds the accepted answer, or none.

Three instruments are measured ([gates/point.py](../gates/point.py)), each read off the model's own probabilities, with nothing in the loop changed:

- **point**: the page with its sentences numbered, the question under it, and "which numbered sentence answers the question, or 0 if none does?" The chance of each number as the first word of the reply. One reading of the page.
- **asked**: each sentence on its own, then "write one question that this answers". How surprised is the model, in bits, by the question that was in fact asked? Against the same with nothing read, that is how many bits of the question the sentence accounts for. Nothing is asked of the model here. It is used as a meter.
- **yes**: one sentence and the question: "does what you have just read answer this question?"

And where an answer is known, **back**: the sentence, and "X is the answer to a question about what you have just read; write that question": the surprise of the question that was asked.

The questions are the tenth practice's own (the same seed): for each belief 80 that can be answered, 80 tricks and 40 about other articles, on the two pages the loop looks at and on the question's own page where that is not one of the two. So pointing can be set beside the loop question by question.

## Forecast

### Pointing at the right sentence, on the question's own page

Share of the questions that can be answered.

| | qwen-0.5b | qwen-1.5b | qwen-3b | phi-3.5-mini | qwen-7b |
|---|---|---|---|---|---|
| point picks the answer's sentence | 30 to 62% | 58 to 82% | 68 to 90% | 66 to 90% | 76 to 95% |
| asked picks it (fewest bits) | 55 to 80% | 62 to 85% | 64 to 88% | 62 to 88% | 66 to 90% |

Pointing gets better with size. The meter depends on size much less. For the two smallest beliefs the meter picks the sentence at least as often as pointing does; for the 7B pointing is ahead.

### Saying none where none is right

Share of pages where point gives 0 more than any sentence.

| | qwen-0.5b | qwen-1.5b | qwen-3b | phi-3.5-mini | qwen-7b |
|---|---|---|---|---|---|
| a trick question, on its own page | 0 to 25% | 8 to 45% | 20 to 60% | 25 to 65% | 35 to 75% |
| a question about another article | 5 to 60% | 40 to 90% | 60 to 97% | 60 to 97% | 75 to 100% |
| a page that is not the question's own | 5 to 55% | 35 to 85% | 50 to 92% | 50 to 92% | 65 to 97% |

Written freely, the 1.5B model almost never says its notes do not cover something (6 times in 384). I expect it to use the 0 when it is one of the choices put in front of it, and I am not sure of it.

### Telling a true question from a trick, at the sentence

The answer's sentence for a question that can be answered, against the lookalike's sentence for a trick. 0.5 is a coin. In the fifth practice, on dev articles, the loop's checks had 0.88 to 0.92 for the 1.5B model, and writing the question back had 0.71.

| qwen-1.5b | forecast |
|---|---|
| point: not none | 0.68 to 0.86 |
| yes | 0.72 to 0.88 |
| asked: fewest bits | 0.52 to 0.70 |
| back: fewest bits | 0.58 to 0.76 |

So I forecast that the meter is the weakest of these on tricks: a trick was written from the same sentence and shares nearly all of its words, so the sentence accounts for nearly all of it. If asked or back orders at 0.80 or more for any belief, I am wrong, and counting bits can stand in for asking yes or no.

Read by hand, 20 tricks (1.5B): for at least 10, one of the three tokens of the question that surprise the model most, given the lookalike's sentence, is in the part of the question that was changed.

### Ordering pages where the pick is right above all the rest

Every page measured, for the 1.5B model.

| | forecast |
|---|---|
| point: the share on its pick | 0.80 to 0.92 |
| asked: bits of the question its best sentence accounts for | 0.72 to 0.88 |
| yes, at the sentence point picks | 0.80 to 0.92 |
| point and yes together | 0.84 to 0.94, and no worse than either alone |

### Beside the loop, on the same questions

The loop's answers come from the tenth practice's rows, which I have not seen. An answer the loop said counts as right if the scorer accepts its words, or if the sentence it read them in is the answer's sentence. Pointing gets the best line that can be drawn at the loop's own count of wrong, which favours pointing a little.

| right answers at the loop's count of wrong, as a multiple of the loop's | qwen-1.5b | qwen-3b and qwen-7b |
|---|---|---|
| all questions (two in five are tricks) | 0.6 to 1.4 | 0.8 to 1.8 |
| plain questions (none are tricks) | 0.8 to 1.6 | 1.1 to 2.2 |

For the 1.5B model I expect pointing to do about as well as the loop, with one call to the model for a page where the loop makes five. For the larger beliefs I expect it to do better, because the loop's floor of sureness holds back a model that answers in sentences and a choice among N + 1 does not.

One more number, got by joining the two sets of rows look by look: point's share added, as odds, to the loop's four numbers (weighed on half the articles, tried on the other half). For qwen-1.5b it loses fewer bits a look than the four alone in both halves. I am about 3 to 2 on this.

## What it is for

- If pointing does at least 0.9 times as well as the loop for qwen-1.5b on plain questions, it becomes the loop's first step in the next practice: point, then read the answer off the one sentence pointed at, then check. It is cheaper, it cannot make words up, and its count is exact.
- If it also adds to the four numbers, its share goes into the sum beside them.
- If the meter (asked) picks the sentence as often as I forecast, it is kept as a second way of choosing where to look, one that asks the model nothing.

## What would drop it

- Pointing under 0.6 times the loop for qwen-1.5b on plain questions, or the 1.5B model picking the answer's sentence under half the time on its own page: a model this small cannot choose among numbered sentences, and the loop keeps writing and checking.
- The meter picking the sentence less often than pointing for every belief and ordering pages under 0.72: dropped.

## Added about 20:42 UTC the same day, still before any result of this study or of the tenth practice

Counted with no model at all, on the ninth practice's 160 questions that can be answered: the sentence of the question's page that shares the most words with the question is the answer's sentence 118 times (74%). Picking at random would be right 23% of the time. Through the loop's own two looks it is 107. The loop said 54 of those questions, 49 of them from the answer's sentence.

So the bound does most of the choosing before any model is used. What words cannot do is know when no sentence is it: a trick question shares the page's words, and that is the one thing a model is needed for.

I had not counted this when I wrote the ranges above, and the lower ends of two of them (58% for point with the 1.5B model, 62% for asked) are below what words alone do. They stay as written. The study now also records the pick by words. Added to the forecast:

- Words alone pick the answer's sentence for 66 to 80% of the new questions (the same count for every belief, since no model is used).
- For qwen-1.5b, point picks it more often than words do. I am about 3 to 2 on this. If it does not, then with a model this small the choosing is better done by code, and the model is asked one thing only: does the chosen sentence answer the question.
- For qwen-3b, phi-3.5-mini and qwen-7b, point picks it more often than words do, by 5 points or more.
- Yes, put to the sentence that words pick, through the loop's looks on plain questions (1.5B): 0.7 to 1.5 times the loop's right answers at the loop's count of wrong.

## Added about 21:32 UTC the same day: the same study read from inside a bounded observer

Still before any result of this study. Of the tenth practice I have seen which jobs have finished, and nothing else.

The forecasts above reason from outside: how many words a trick shares with its sentence, how well a small model chooses. Read from inside, by the programme's own horizon law, the prediction is of another kind.

- A belief is an archive with no position. Likeness is all it has. Its horizon is what it cannot tell apart: a statement and its near twin. Every wrong answer so far sits there.
- More of the same does not cross a horizon. So three checks by the same belief saturate, a second belief with the same history falls for the same tricks, and a bigger belief is surer and no more honest. All three have been seen already. Weighed together, the small model's four numbers come to about one witness: their weights add to between 0.99 and 1.2 in five fits.
- Sameness is a ceiling, and likeness flattens near a ceiling. What tells same from similar is what is left over, and where it sits. A trick is a true question with one part changed, which is the framework's own kind of test: structure under perturbation. So, given the sentence it was built from, what a trick leaves unexplained should sit in one place, and what a true question leaves should be spread thin.

Forecast from that, on the answer's sentence against the lookalike's:

- The largest surprise of any one token orders true above trick better than the total bits do, by 0.03 or more, for at least 4 of the 5 beliefs.
- For qwen-1.5b it reaches 0.66 or more. I am about even on 0.70.

If the single token orders no better than the total, then at the grain of tokens the leftover has no shape this meter can see, and difference has to be read another way. That would not touch the horizon reading, which rests on what has been seen already.

What crosses a horizon is a view with another history that breaks the blind symmetry. In this loop there are three, and none of them is a model: the page's own words at their place (pointing gives a place, where writing gives a wording); time (a fact met again); and the person asking, shown the sentence. So what this study is for is narrower than I wrote above: to find the place cheaply and exactly, and to measure how much of the last doubt is left for the second view.
