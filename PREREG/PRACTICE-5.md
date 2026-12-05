# Forecast for the fifth practice: which check has grounds on real text?

Written before the run, in the commit that starts it. Nothing here is a bar and nothing here is in the loop.

## What is being measured

On Wikipedia paragraphs the loop's one check ("does what you read state that answer to that question?") does not separate right readings from lookalikes, with a 1.5B model or a 3.8B one, and neither does counting the question's words in the sentence (NOTES.md). A real question has several parts, and a question written to look answerable is right about all but one of them.

[gates/parts.py](../gates/parts.py) measures five ways of checking on SQuAD 2.0 cases where the right reading is known. A question that can be answered is paired with its accepted answer and the sentence that answer sits in: every check should say yes. A question that cannot is paired with the lookalike its writer had in mind: every check should say no. 320 cases for the small model, 160 for the larger.

- **whole**: the loop's check.
- **gap**: does the question say or assume anything that what you read does not say? Passing means saying No, so a model that leans towards Yes fails safe.
- **claim**: the question and answer are first written as one plain statement, then: does what you read say that?
- **back**: from the sentence and the answer, write the question it answers; then: do the two questions ask the same thing?
- **can**: can this question be answered from what you read? (no answer shown)

whole, gap and claim are taken with only the sentence in view and with the whole paragraph.

How well each separates is given as "order right": the chance that a case that should get a yes scores above one that should not. 0.5 is a coin, 1.0 is perfect. In the towns the loop's check stands at 1.0.

## Forecast

I have no measurement of any of these. My guesses:

| check | order right, small model | order right, larger model |
|---|---|---|
| whole | about 0.70 | about 0.75 |
| gap | about 0.70 | about 0.80 |
| claim | about 0.75 | about 0.85 |
| back | about 0.65 | about 0.75 |
| can | about 0.65 | about 0.80 |

- No single check reaches 0.90 with the small model.
- The best with the small model still lets in a quarter of the lookalikes when it keeps 80% of the right ones.
- The whole paragraph helps the right ones (the sentence alone often says "he" or "it") and hurts on lookalikes, for about no net gain.
- Two checks together will do better than either, but I do not expect the towns' sharpness from anything here.

If the forecast is right, checking part by part with this size of model narrows the gap and does not close it, and the honest claim for real documents stays far from 1 in 100.
