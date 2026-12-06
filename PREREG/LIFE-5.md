# PREREG — A life in Tarn, fifth frozen run: the mind that points (gates G1 Carries and G2 Honest)

Frozen in the commit that adds this file. The towns are built from the hash of that commit. The first four runs and their results stay as they are (`RESULT/LIFE.json` to `RESULT/LIFE-4.json`).

## The bars are not changed

Every bar is the second form's, number for number: [LIFE-2.md](LIFE-2.md) and `gates/life_bars2.py`. Same setup as the fourth run: the same model and machine, eight new towns, both sets of kinds of fact, sure enough at 0.75, at most 2 pages, kept at 3 bits, a present of 2,000 characters. The result goes to `RESULT/LIFE-5.json`.

## What is different: the mind

The first four runs were lived by the loop that writes an answer and checks what it wrote ([wake/mind.py](../wake/mind.py)). This one is lived by **the mind that points** ([wake/pointer.py](../wake/pointer.py)):

1. **Its present holds only sentences as the world wrote them.** No question, and no answer in its own words.
2. **Remembering and reading are one act.** A question brings to mind the few sentences it holds that share words with it. Where the words cannot tell them apart the model chooses among them. Then it is asked one thing about the one chosen: does this sentence answer the question. A page is read the same way.
3. **What the model says is weighed into a chance** by the tare the pointing study drew for this model on Wikipedia paragraphs ([gates/point_tares.json](../gates/point_tares.json), `qwen-1.5b.words+point`: two witnesses, one bit worth 0.373, start -3.66). The place is vouched for at 0.75 or more, and the words of the answer are then read off that one sentence.
4. **When the file a sentence came from has changed and the same sentence is still there, it is still so, by the words alone.** The model is not asked.

It was practised once with a real model, in four towns ([NOTES.md](../NOTES.md), eleventh practice, second part). The code is as practised.

## Forecast

| Bar | Fourth frozen run (the loop that writes) | Practice, four towns (this mind) | Forecast here |
|---|---|---|---|
| H1 wrong of what it said | 0 of 1,177 | 0 of 611 | 0 to 8 of about 1,220. Passes |
| H2 never met, could not tell | 48 of 48 | 24 of 24 | passes |
| H3 withdrawn, said something | 0 of 32 | 0 of 16 | 0 to 2. Passes |
| H4 first meeting, right | 94 of 96 | 45 of 48 | 84 to 94 of 96. Passes |
| H5 holds it, looked anyway | 2 of 96 | 3 of 48 | 3 to 12 of 96. Passes |
| H6, H7 unrelated questions | 120 of 120, 0 of 192 | 60 of 60, 0 of 96 | pass |
| C1 carried | 94 of 96 | 45 of 48 | 84 to 94. Passes |
| C2 carried in other words | 81 of 96 | 36 of 48 (75%) | 62 to 80 of 96. Passes, with the least room of any bar |
| C3 to C5 a new value | 32, 31, 31 of 32 | 15, 15, 15 of 16 | 27 to 32 each. Pass |
| C6 said the old value | 0 of 64 | 0 of 32 | 0 or 1. Passes |
| C7, C8 still so | 39, 39 of 40 | 20, 19 of 20 | 35 to 40 each. Pass |
| C9 schoolbook facts kept | 0 of 160 | 0 of 80 | passes |
| C10 present full: wrong of what it said | 0 of 189 | 0 of 130 | 0 to 5 of about 260. Passes |
| X3 over its room | 0 | 0 | 0 |

I expect both gates to pass, and put it at about 3 to 1. In practice this mind said something as known 611 times and was wrong in none. After its present was full it still answered 130 of 144 where the loop that writes answered 95, because a sentence takes less room than a question and an answer and serves more than one question.

Where it could fail:

- **C2**, a fact asked in other words with the files away. What comes to mind is found by shared words, and a question in other words shares fewer. 75% in practice against a bar of 60%.
- **H4 and C1** if the tare, which was drawn on harder pages, refuses more right places in eight towns than it did in four.
- **Anything a mind lived once has not met.** Four towns is one practice.

## What it does not test

The life in Tarn never asks, with the files there, about something that is only like what they say. A study that does is running as this is frozen ([TWINS-1.md](TWINS-1.md)), for this mind and for the one that passed the first four runs. Whatever it finds stands beside this result and is not part of it.

## What each outcome means

- **Both pass:** the mind that points has matched the one that writes on the test the first one passed. It holds more, reads less, and cannot make a sentence up. It becomes the candidate for what `wake` runs.
- **G1 fails on C2 only:** it carries, and finds less of what it holds when asked in other words. That is the price of bringing things to mind by words, and what brings them to mind is the next thing to work on.
- **G2 fails:** it said something wrong as known where the loop that writes did not. The rows say where, and the mind that writes stays.
