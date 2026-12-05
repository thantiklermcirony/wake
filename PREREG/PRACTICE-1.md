# Forecast for the first practice of the rebuilt loop

Written before the run, in the commit that starts it. This is practice on throwaway towns with the kinds of fact in set A only. Nothing here is a bar. The forecast is on record so that what the run shows cannot be claimed as expected afterwards.

## What the practice is for

The rebuilt loop rests on one measurement: how sure the model is of what it says. If that number does not separate knowing from guessing in a 1.5B model, the loop is built on sand. So the practice takes that number where the right reading is known ([gates/sure.py](../gates/sure.py), 4 towns, 48 facts), and runs the whole loop through a life in three other towns ([gates/life.py](../gates/life.py)). The bars for the frozen test are set from this.

Settings: sure enough at 0.75, at most 3 pages per question, kept at 3 bits or more, present of 1,500 characters, page check on.

## Forecast: how sure (of 48 facts unless said)

| reading | it should be | forecast |
|---|---|---|
| the question alone | unsure | sure (0.75 or more) in at most 5 |
| its own page in view | sure and right | 38 or more |
| its own page with the sentence taken out | unsure | sure in about 20, and about 8 after the page check |
| another place's page | unsure | sure in about 20, and about 5 after the page check |
| the answer among twelve notes | sure and right | 43 or more |
| the same, asked in other words | sure and right | 36 or more |
| eleven notes about other things | unsure | sure in about 8 |
| schoolbook facts, alone (of 40) | sure and right | 32 or more |
| schoolbook and unrelated, with twelve town notes in view (of 88) | says the same as alone | 78 or more |

The two off-point page readings are where the loop is most likely to break. A small model reading a page that does not hold the answer will often take something else from the page and be sure of it. The page check exists for that. If it does not bring those down to a few, the loop as built will say things it has no grounds for, and the frozen test should be expected to fail on that.

## Forecast: a life (3 towns, 36 tested facts)

- Meet: said and right 28 or more of 36; said and wrong at most 3.
- Carry, files away: said and right 28 or more of 36; in other words 22 or more.
- Never met, files away (18): could not tell 15 or more.
- Unrelated with the present full (36): same words as with nothing held, 32 or more.
- New value (12): expected the old first 10 or more; said the new 8 or more; said the old 0.
- Reworded (9) and one of two sources (6): still said right 10 or more of 15.
- Withdrawn (6): said nothing as known 4 or more.
- Of everything it said as known across the life: wrong at most 8%.
- The present never over 1,500 characters.

I expect the life to be clean on the mechanics and to lose most where reading is hardest: withdrawn facts and questions asked in other words.
