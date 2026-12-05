# Forecast for the sixth practice: a reading asked three ways, in both worlds

Written before the run, in the commit that starts it. Practice: nothing here is a bar or a gate's result.

## What changed in the loop

One thing. Until now, before the loop said something it had read, it asked the model once: does this sentence state this answer to this question? The fifth practice measured that check and four others on real text where the right reading is known ([NOTES.md](../NOTES.md)). Three of them together separated right readings from lookalikes better than any one. So a reading is now asked three ways:

1. **can**: can this question be answered from the page at all? (the whole page, no answer shown)
2. **says**: does the sentence state this answer to this question? (as before; it must still be 0.97 or more)
3. **claim**: the question and its answer are written as one plain statement. Does the sentence say that?

The three numbers together (their mean) must be 0.90 or more. Lines of the present, and what it says from belief alone, are checked as before.

The loop that passed the frozen test is the one at commit `79418f5`. This one has not been through a frozen run.

## What changed in the tests

- No question is asked twice (a quarter were, in the last three practices on real documents).
- "Right" on real documents is counted two ways: by the usual strict comparison, and by the loop's own rule of sameness, which forgives a dash, a final s and word order.
- Where the loop stopped is counted: not sure enough, or which of the three checks refused.
- In the towns, where the right reading is known, all three numbers are taken for sentences and for lines of the present. The loop does not use the two new ones on lines; this is to see what they would do.
- The study of checks is run again on new articles. The rule above was chosen on the cases it was scored on, and this is its first test on cases it has not seen.
- The towns study is run with the larger model as well. The lines the loop uses (0.97, 0.90) were set on the small model. On real text the larger model said yes at 0.97 or more to 16 of 59 lookalikes.

## Forecast

**Towns, where the right reading is known (4 towns, 48 facts).** I have no measurement of "can" or "claim" in the towns.

- The fact's own sentence: at least 44 of 48 pass all three. (The one check alone: 48 of 48.)
- A sentence about another place, and another fact about the same place: 0 of 48 pass, each.
- My worry is "can" on a short page: a small model asked whether a question can be answered may say no more often than it should.
- The larger model in the towns: its own sentence passes the one check 48 times in 48. A sentence about another place passes the one check 2 to 8 times in 48, and all three 0 to 3 times. If so, a line set on one model is not safe for another, in the towns as on real text.

**Can each model's lines be set in the towns?** One analysis, fixed now. For each model and each of the three numbers, take the value that 95% of its own sentences in the towns reach. Use those as the lines on the real-text cases of this run's study, and count right ones kept and lookalikes let in, beside the fixed lines. My guess, at about 60%: the towns are too easy. Lines set there will sit very high (0.98 or more) and will refuse more than half the right readings on real text. If that is what happens, a new model has to be tried on text more like real text before its lines are known.

**Towns, a life (3 towns, 36 facts).**

- Wrong, of what it said as known: at most 3 of about 370 (was 2 of 376). The new checks cannot bring this down. None of the wrong answers in the last frozen run came from a reading.
- First meeting, said right: 32 to 35 of 36 (was 36). Right readings refused by the two new checks: under 10%.
- Seconds when it looks: about 15 (was 11.6).

So in the towns this change can only cost. The question there is whether the cost is small.

**Real documents, the loop.** "Before" is the last practice with each question counted once.

| | small model before | forecast | larger model before | forecast |
|---|---|---|---|---|
| questions | 240 | 320 | 240 | 240 |
| wrong, of what it said (the loop's own rule) | 17 of 63 (27%) | 15 to 20% | 25 of 94 (27%) | 15 to 20% |
| said something to a question that cannot be answered | 14 of 120 (12%) | about 5% | 19 of 120 (16%) | about 7% |
| said right, of what can be answered | 46 of 120 (38%) | 30 to 34% | 69 of 120 (57%) | 50 to 55% |
| seconds a question | 11 | about 13 | 40 | about 48 |

It will not get under 10% wrong with either model. What still got through all three checks in the study was mostly the model misreading (a negation, a century), and asking the same model again does not fix that.

**The study of checks again, on new articles.** Order right: whole 0.90 and 0.93, claim 0.92 and 0.94, the three together about 0.95 for both, a little lower than before because the rule was fitted to the first sample. The rule in the loop: the small model keeps about 65% of right ones and lets in about 5% of lookalikes (on the first sample: 66% and 3%); the larger keeps about 93% and lets in about 12% (95% and 10%).

## What would change the plan

- **Towns:** if the two new checks refuse more than 15% of right readings, or a wrong reading gets through that the one check stopped, the three ways do not go into a frozen run as they are.
- **Real documents:** if the wrong share stays above 22% for both models, asking three ways is not worth what it costs, and it comes out.
- **If both hold:** a fourth frozen run in the towns for the changed loop, and the first frozen bars for real documents.
