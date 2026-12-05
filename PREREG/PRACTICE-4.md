# Forecast for the fourth practice, and the first on real documents

Written before the run, in the commit that starts it. Nothing here is a bar.

## What changed since the second frozen run

1. **Grounds at the sentence.** After reading a page, the sentence the answer was read in is found by code (the one holding the most of what the answer adds to the question), and the check is put to that sentence alone. The second frozen run failed on two facts read off a page that lists entries about different places: the page did state the answer, about something else. The sentence is also what is shown to the person asking, copied from the page.
2. **What it says from belief alone it must also say it knows for a fact**, at 0.8. Over the third practice and the second frozen run this would have stopped all 9 wrong answers given from belief alone (one guess, "9:00 AM", in three towns) and 22 of 453 right ones.
3. A way to tell it to say nothing from belief alone (`believe=False`, `--only-files`), for questions about what a set of documents says.

Neither 1 nor 2 has been run in the loop.

## Forecast: the sentence check, where the answer is known (48 facts)

| the sentence shown | should say | forecast (yes at 0.97) |
|---|---|---|
| the fact's own sentence | yes | 44 or more |
| the same, question in other words | yes | 40 or more |
| the same kind of fact about another place | no | at most 2 |
| another fact about the same place | no | at most 2 |

## Forecast: a life (3 towns, 36 tested facts)

- Wrong, of everything it says as known: about 1%, at most 2.5%.
- No bare guess said as known.
- Withdrawn facts: said something in at most 1 of 12 counts.
- First meeting: right 33 or more of 36. At risk: the sentence check may turn away more true readings than the page check did.
- One of two sources: still right 5 or more of 6.
- Carried 31 or more of 36; in other words 24 or more.
- Schoolbook facts said as known: 26 or more of 30 (some will now be looked up first).

## Forecast: documents it was not built for

SQuAD 2.0: Wikipedia paragraphs with questions people wrote about them. Half of the questions used cannot be answered from the paragraphs and were written to look as if they could. 320 questions over about twenty articles; the loop has every paragraph of five articles as its world each time, an empty present, and is told to say nothing from belief alone. See [gates/docs.py](../gates/docs.py).

I have no measurement of this loop on real text. My guesses:

| | forecast |
|---|---|
| can be answered (160): its paragraph is the first page read | about 65% |
| can be answered: said right | about 40% |
| can be answered: said wrong | about 6% |
| can be answered: could not tell | about 54% |
| cannot be answered (160): could not tell | about 80% |
| cannot be answered: said something | about 20% |
| of everything it said as known: wrong | 35 to 40% |
| the same model always answering: right on what can be answered | about 55%; and it answers all 160 that cannot be |

I expect this to be far worse than the invented towns: real paragraphs put several things that look alike side by side, which is the hole the towns found, and the questions were written to exploit exactly that. If the forecast is right, the loop is not ready for real documents, and this run will say where it breaks.
