# Forecast: can a belief draw its own unit from its own pages?

Written before the run, in the commit that starts it. Practice: nothing here is a bar or a gate's result. No row of this study exists yet. The rows it is set beside (the pointing study, [POINT-1.md](POINT-1.md)) are not recorded yet and I have not read that run's logs.

## Why

The tenth practice showed that a belief's sureness can be taken at its word once it is read in the belief's own unit: one number for what a bit is worth, and a start ([NOTES.md](../NOTES.md)). Every unit so far was drawn on questions people wrote and other people marked. Someone who downloads Wake has a folder and a model file. Nobody has marked anything, the model may be one this project never measured, and the folder is not Wikipedia. A unit drawn on a benchmark belongs to the benchmark.

An observer can only draw its unit where it stands. So it asks itself. From a sentence of a page the belief writes a question the sentence answers, and the right place is then known with nobody marking it. Three kinds of case are made ([gates/own.py](../gates/own.py)):

- **here**: the pages the loop would look at for that question. On the page it came from the right place is its sentence. On any other page there is none.
- **gone**: the same with that page taken out of the world. There is no right place.
- **twin**: the belief changes one detail of its own question so that it asks about something else. The page it came from is still there and is now a near twin of an answer. No place is counted right.

The twin is the part that comes from the inside view. What an observer cannot tell from the thing asked is where its horizon is. Every wrong answer in this project so far has been a near twin taken for the thing. So the observer makes near twins on purpose and measures what its yes is worth on them.

The idea of making questions from text and keeping the ones that come back to the same place is the world's (round-trip consistency, used to make training questions). Using it to draw a unit, and trying that unit against marked questions on the same pages, is what is tested here.

## The run

The twenty articles of the tenth practice (same seed), eight sentences an article, one a paragraph: 160 questions made by each arm. On each page looked at, the belief is asked what the loop that points would ask: its share for each numbered sentence, and yes or no at every sentence some way of picking would take.

| arm | belief | asked to write |
|---|---|---|
| qwen-1.5b | 1.5B | "Write one question that this answers." |
| qwen-1.5b.ownwords | 1.5B | the same, "in words of your own, not the words you have just read" |
| qwen-0.5b | 0.5B | the first |

A unit is drawn from what each arm made, for each way of picking a sentence (most words shared; the belief's own choice; words first and the belief among ties), with and without the twins. Each is then tried on the questions people wrote about the same articles: the pointing study's rows for that belief, 160 that can be answered, 160 written as tricks, and plain questions about other articles. Beside it goes the unit drawn on those marked rows themselves.

Which sentences it ranks above which does not depend on the unit, since a unit is one scale and one start. What is tested is only whether the chances mean what they say.

## Forecast

For the 1.5B model, plain wording, unless said.

**What it makes.**

- It writes a question for at least 150 of the 160 sentences (0.5B: at least 120), and a twin that differs from it for at least 120 (0.5B: at least 80).
- Its questions are easier than people's. At least 6 in 10 of a question's carrying words are the sentence's own (median). The page it came from is among the two looked at for 90% or more (people's questions in the tenth practice: 87.5%). On that page, most-words-shared picks its sentence for 85% or more (people's questions: 74%).
- Asked for words of its own, it takes fewer of the sentence's words, but not many fewer: the median share falls by less than 0.2.

**Its yes.**

- At the sentence a question was made from: 0.9 or more for at least 7 in 10.
- With the page gone, at whatever sentence is picked: under 0.5 for at least 7 in 10.
- On a twin, at the pick on the page it came from: 0.5 or more for at least 4 in 10. It is fooled by its own near twins often. That is why they are made.

**The unit it draws, tried on people's questions.** Picking by words, asked for 3 in 4.

| | forecast |
|---|---|
| drawn with the twins: wrong, of the places it vouches for | 30 to 50% (the unit would say about 20%) |
| drawn without the twins: wrong | 38 to 60%, and more than with them |
| the unit drawn on the marked rows themselves: wrong | 15 to 30% |
| bits lost a page, own unit with twins, over the marked unit's | 0.02 to 0.15 more |

So I expect a miss: the unit it draws for itself is too sure, because a question it writes from a sentence is easier than a question a person writes about a page. I expect the twins to close part of the gap and not all of it. About 1 in 4 that with the twins it comes out usable (no more than 30% wrong when asked for 3 in 4).

- The 0.5B model's own unit is no further off than the 1.5B model's (the difference between its wrong share and the marked unit's is within 10 points of the 1.5B model's difference). If drawing one's own unit works at all, it should not need a big model.
- Words of its own: within 8 points of the plain arm, either way. I do not expect the wording to matter much.

## What it is for

- If the unit drawn with twins is no more than 30% wrong when asked for 3 in 4, on people's questions, for the 1.5B model: `wake` gets a step that draws the unit on the folder it is pointed at, for whatever model it is given, and that step is practised inside the loop next.
- If it is too sure by about the same amount in every arm (the start is off by the same number of bits, within half a bit), a fixed allowance may be enough, and that is the next study.
- Otherwise units stay drawn on marked public text, one for each model this project has measured, and the README says that a model it has not measured has no unit.

## What would change the plan

- If the belief cannot make twins (fewer than half differ from the question, or its yes is under 0.5 on nearly all of them), the twin is dropped and only the plain result stands.
- If the unit drawn on the marked rows themselves is more than 30% wrong at 3 in 4 on those same rows, the witnesses are too weak for pointing whatever the unit, and that is a finding about pointing, not about this study.
