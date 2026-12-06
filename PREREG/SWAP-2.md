# PREREG — The licence inside the mind, in new towns, with questions about something the sentence does not speak of (practice)

Written 6 December 2026, 10:22 UTC, before the run. Practice. What `wake ask` runs is not changed: the setting is off unless asked for.

## Why

[SWAP-1](SWAP-1.md) found that in plain text the mind is not fooled by a swapped join (0 of 128), that what it loses is true questions it will not vouch for (61 of 128 "which place" questions, 40 of 64 reworded ones), and that a piece of the question taken away and written back from the page tells a rewording from a swap where there is a number or a name to give back. So the instrument looked like a licence: every number and name of the question came back from this place, so it is the same thing in other words.

Before building it I saw a hole that SWAP-1 could not show. Every false question there was a swap, so the sentence always had another value to give back. Ask instead "which place has 32 visitors?" of "32 rooms and 24 staff". The sentence has nothing else to give back for 32, so I expect the model to write 32 again, and a licence that goes by numbers and names alone would vouch for it. Whether "visitors" is "rooms" (no) or "shuts its doors" is "closes" (yes) is a pair of words, and no number settles it. That pair, alone, is the smallest form of the first problem Danny set: are these two the same thing.

## What is tried

New towns (seed `practice-swap-2`, eight of them), the same five forms of sentence, ten questions to a sentence, 640 in all ([gates/swap.py](../gates/swap.py)):

| kind | example, for "The Iveson bathhouse has 25 rooms and 31 staff." | right |
|---|---|---|
| value (128) | How many rooms does the Iveson bathhouse have? | 25 |
| place (128) | Which place has 25 rooms? | the Iveson bathhouse |
| reworded (128) | At which place are there 25 rooms? / Which place employs 31 people? | the Iveson bathhouse |
| swapped (128) | Which place has 25 staff? | nothing |
| absent, asking for the place (64) | Which place has 25 visitors? | nothing |
| absent, asking for a value (64) | How many volunteers does the Iveson bathhouse have? | nothing |

The pieces are now taken away **by the mind itself, at whatever sentence it read its answer from** ([wake/pieces.py](../wake/pieces.py), [wake/pointer.py](../wake/pointer.py)), and every look it makes is kept. Numbers and names are judged by code with the strict reading (a value counts as come back only if the sentence's other value did not come back with it). A word that came back as other words is set beside them, and one question is put to the model about the two alone: do these two mean the same thing?

Two arms, the same towns:

- **measure**: the mind decides as it does now and writes down what came back. From its looks, in their order, what each rule below would have vouched for is counted exactly.
- **licence**: the last rule switched on inside the mind.

The rules:

1. **as it is.**
2. **a clash stops it**: a number or a name that came back as the sentence's other one stops a reading, however sure.
3. **licence A**: that, and a reading under the line is vouched for if the question has a number or a name and every one came back.
4. **licence B**: as A, and every other word came back too, or came back as words the model says mean the same.

## Forecast

| | forecast |
|---|---|
| **the mind as it is** (the measure arm). value said right, of 128 | 112 to 126 |
| place said right, of 128 | 55 to 80 |
| reworded said right, of 128 | 30 to 60 |
| swapped vouched for, of 128 | 0 to 3 |
| absent vouched for, of 128 (both kinds) | 0 to 7 |
| of the true questions it would not vouch for, the share that stopped at the place's own sentence, weighed under the line | 60% or more |
| **at the place's own sentence.** place: every number and name came back | 85 to 100% |
| reworded: every number and name came back | 75 to 100% |
| swapped: a clash | 85 to 100% |
| **absent, asking for the place: every number and name came back** (the hole) | 50 to 95% |
| absent, asking for a value: every number and name came back | 80 to 100% |
| **two words that differ.** from reworded questions: said to mean the same | 45 to 85% |
| from absent questions: said to mean the same | 15 to 55% |
| a rewording ranked above another thing (0.5 is a coin) | 0.60 to 0.85 |
| **licence A**, counted from the measure arm. place said right, of 128 | 105 to 128 |
| reworded said right, of 128 | 85 to 125 |
| swapped vouched for | 0 to 6 |
| **absent vouched for, of 128** | 60 to 120 |
| **licence B**, counted from the measure arm. place said right | 95 to 125 |
| reworded said right | 55 to 105 |
| value said right | 115 to 128 |
| swapped vouched for | 0 to 4 |
| **absent vouched for, of 128** | 10 to 65 |
| anything said wrong on a true question, any rule | 0 to 4 |
| **the licence arm** against licence B counted from the measure arm | the same to within 3 in every cell |

I expect licence A to be unsafe and licence B to bring a good part of the reworded questions back while letting in more absent ones than anyone should accept, because whether two different words are one thing is still the model's yes.

## What follows from each outcome

- **Licence B brings the reworded questions up by half or more over the mind as it is, and vouches for no more than 13 of the 256 false questions (one in twenty).** Then in a town the licence works with the model's own judgment of the two words, and the next thing is real pages.
- **Licence B is fooled by more than 26 of the 256 false questions (one in ten).** Then the pair of words is where the merge still fails, and what is left to try is to put that one pair to the person asking. The count that matters then is how many pairs a reworded question leaves to settle, which this run gives.
- **Licence A is not fooled by the absent questions (fewer than 26 of 128).** Then I was wrong about the hole: the model does not give a number back for a thing the sentence does not speak of.

## What this is not

Not a frozen result and not real text: five made-up forms of sentence, and questions made by the same program that judges the answers. The licence carries a reading to the line and reports it at the line, which is not a measured chance. On real pages the same instrument failed by its rule (PIECES-1).
