# PREREG — Keep the least that brings it back (practice)

Written 6 December 2026, 04:54 UTC, before the run. Practice: nothing here is a gate's result. The setting is off unless asked for (`point={"keep": "least"}`), so what `wake ask` runs is not changed by this.

## Why

[ROOM-1.md](ROOM-1.md) counted everything the one mind keeps and found three measured ways to keep one fact, none right everywhere:

| what is kept | room for one fact, towns and real pages | brings the same question back |
|---|---|---|
| the sentence alone | about 57 and 170 characters | in the towns 47 of 48, on real pages half |
| the sentence, the question and the answer | about 125 and 250 | all of what it kept |
| the question and the answer in its own words (the first loop) | about 80 and 90 | nearly all |

With the room counted in full, a mind that always keeps the question answered 55 of 144 in the towns after its present was full, where one that kept the sentence alone had answered 133. On real pages the one that kept the sentence alone carried half.

A mind does not know beforehand whether it is in a town or on a real page. It can find out one fact at a time.

## The rule

At the moment it keeps something, with the page still there, it does once what remembering would do later: one yes and one can at the sentence alone, weighed with the tare for what it holds, and then the words read off the sentence alone ([wake/pointer.py](../wake/pointer.py), `_alone`). If it is sure enough and the words say what it said with the page in view, the sentence is kept alone. If not, the question and the answer are kept with it, as in ROOM-1. Three more questions to the model for each thing kept.

A thing weighed twice falls back under the line it cleared. So it is weighed the second time now, while the page is still there to fall back on.

Same four towns, same real pages, same room of 2,000 characters counted in full, the 1.5B model. Arms `qwen-1.5b.least`.

## Forecast

| | everything kept, counted (ROOM-1) | forecast |
|---|---|---|
| towns: first meetings, of 48 | 47 | 45 to 48 |
| towns: carried, same question | 47 | 44 to 48 |
| towns: other words | 37 | 33 to 40 |
| towns: a new value expected as the old one first, and said | 16 and 16 | 14 to 16 each |
| towns: **later, of 144** | 55 | **105 to 133** |
| towns: wrong, of everything said | 0 of 547 | at most 2 |
| real pages: carried, said right, of 96 | 15, and 2 wrong | 12 to 16, at most 3 wrong |
| real pages: held at the end, of 192 | 29 | 30 to 38 |
| real pages: later, said right | 28, and 1 wrong | 26 to 34, at most 3 wrong |
| real pages: a wrong answer from memory whose first reading was right | 0 | 0 or 1 |
| real pages: the second question, right, of those held | 6 of 16 | 25 to 55% |
| real pages: never met, said | 0 of 32 | 0 or 1 |

In the towns I expect nearly every sentence to stand alone, and on real pages about half.

## What each outcome means

- **Towns later comes back above 100 with nothing wrong, and real pages carry no less than ROOM-1:** the question is what the sentence alone would lose, and a mind can tell from inside when to keep it. That is the candidate for a frozen life with an honest room.
- **Real pages carry less than 12:** weighing a sentence alone at the moment it is kept does not foretell weighing it later among everything else held. Then the test has to be made among what is held, or the question is kept always.
- **Towns later stays low:** sentences there do not stand alone by this test though they are remembered by pointing 47 times in 48, and the rows will say which half of the test refuses them.

## Added 6 December, 05:28 UTC: the sixth frozen life's own eight towns, lived again. Written before this run

The first run is in ([NOTES.md](../NOTES.md)): every range above held, and in the four practice towns the count after its present was full came back from 55 to 131 of 144 with the room counted in full.

Those four towns are the ones this mind has been practised in all week. The eight towns of the sixth frozen life are spent (their rows have been read) and this mind was not built in them. There the mind as frozen, with its room counting only sentences, met 92 of 96, carried 92, found 64 in other words, corrected 31 of 32, said 257 of 288 rightly after its present was full, and said nothing wrong in 1,212. The same eight towns now, with the room counted in full and the least kept (`[life-again]`, arm `qwen-1.5b.least`). Practice: spent towns can test nothing as a gate.

| | the sixth frozen life (room counting sentences only) | forecast |
|---|---|---|
| first meetings, of 96 | 92 | 90 to 94 |
| carried, same question | 92 | 87 to 93 |
| other words (the frozen bar is 58) | 64 | 58 to 68 |
| a new value: the old one expected first | 31 of 32 | 28 to 32 |
| the new value said, at the change and afterwards | 31 and 31 | 28 to 32 each |
| still so, said afterwards | 39 of 40 | 34 to 40 |
| later, of 288 | 257 | **235 to 262** |
| wrong, of everything said | 0 of 1,212 | at most 3 |

If this holds, the pass of the sixth life survives an honest room, in practice. Then the next frozen life is this mind with this rule, and "stays small" can be put to it. The cells to watch are the ones a sentence standing alone could lose: carried, and said afterwards. The one loss in the first run was a reworded sentence after a change.
