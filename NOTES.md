# Notes

A dated log of what was seen and what was changed because of it. Anything changed after looking at results is marked post hoc. Observations from a handful of questions are not evidence of anything.

## 2026-12-04 — first G0 run (commit 3f39e55)

G0 passed on GitHub's standard 4-CPU runner with `qwen2.5-1.5b-instruct-q4_k_m.gguf`:

- B1 7.2 s median per question (bar 60 s), about 78 tokens per second
- B2 scoring gap 1.9e-4 nats per token (bar 0.01)
- B3 deterministic
- B4 label integrity held (1 Met quote)

Seen in the ten rows, reported and not judged:

1. The model answered "I don't know." before looking for nine of ten questions, including "What is the capital of France?". The instruction that allowed "I don't know" made this small model decline things it knows.
2. In three of the six answerable questions the model copied the right source sentence, or part of it, without quote marks, so the label was Expected. One answer was a correct paraphrase. Two answerable questions were wrongly declined.
3. Surprise was 1.1 to 6.8 bits on the six answerable questions and at most 0.01 bits on the two unanswerable ones. Ten questions; an observation only.
4. On "How many days are there in a week?" the model's correct expectation lost 1.5 bits once four irrelevant passages were in view.

Changed because of this (post hoc, before G1 is frozen):

- **Labels now point instead of quote.** Where the model repeats a source word for word (three or more words inside quote marks, or any run of five or more), that part is Met and the text shown is the complete source sentence, copied by code. This catches copying without quote marks, and a fragment can no longer hide the rest of its sentence (a dropped "not", a dropped qualifier).
- **The expectation is a best guess.** The before-looking prompt no longer invites "I don't know".
- **G0 history.** Each run adds a line to `RESULT/G0_history.jsonl`.

Not changed: the G0 bars, the questions, the world, the model.

## 2026-12-04 — second G0 run FAILED (commit 7788c66)

After the two changes above, G0 failed on the same machine type and model:

- B1 9.2 s median: pass
- **B2 scoring gap 0.0176 nats per token (bar 0.01): FAIL**
- **B3 the same question twice gave different words: FAIL**
- B4 label integrity held (4 Met sentences): pass

Reported, not judged: 4 of 6 answerable questions got a correct Met sentence, 2 answerable questions were wrongly declined, 2 of 2 unanswerable questions were declined. The before-looking answers were now real guesses ("departs at 8:00 AM", "holds 10,000 books", "Paris"), and surprise was 16 to 54 bits on the answerable questions against 0.9 to 7.1 bits on the others.

What failed is the machinery, not the idea, and it had to be fixed before anything else (the rule in PREREG/G0.md):

- The wrapper reused whatever context the model had read last and decoded only the part that differed. On the real, quantised model the resulting numbers depended on how the context had been built up. The first run did not show it because every before-looking answer was four tokens long.
- The tiny random test model did not show it either, in 32-bit floats or in 4-bit and 8-bit quantisation. The test suite therefore had a hole: it could not catch this class of fault.

Changed:

- Every `generate` and `score` now starts from an empty memory and reads its whole prompt from the first token. Nothing carries over between calls. This costs one extra reading of the sources per question.
- G0 now also reports, without judging, how far the model's raw scores move when the same context is read twice the same way, and when it is read in one batch versus token by token. That tests the explanation above instead of assuming it.

Not changed: the G0 bars. If B2 or B3 fails again, the explanation is wrong.

## 2026-12-04 — third G0 run passed (commit 0731eae)

With every read starting from an empty memory:

- B1 13.5 s median per question (the sources are now read twice): pass
- B2 scoring gap exactly 0: pass
- B3 deterministic: pass
- B4 label integrity held (2 Met sentences): pass

The explanation was tested and held, and the size of the effect was larger than expected. On this model and machine:

- reading the same context twice the same way moved the raw scores by exactly 0;
- reading it in one batch versus token by token moved the worst-affected score by 0.92;
- reading all but the last token in one batch and the last token alone moved it by 0.81.

So the runtime's numbers depend on how a context is fed in, far beyond rounding noise, and are exactly repeatable when it is fed the same way. Two consequences:

- Any later speed-up that reuses a context (gate G4) has to reproduce the same batching, or surprise stops being a well-defined number.
- The tiny random test model shows almost none of this (1e-6). It tests the plumbing, not the numerics of a real quantised model. Only the real-model gate catches it.

Answer quality on the ten questions, reported and not judged, was 1 of 6, then 4 of 6, then 2 of 6 answerable questions with a correct Met sentence across the three runs. Between the second and third runs no prompt changed, only how the context was read. A 1.5-billion-parameter model's answers are that fragile. In all three runs every sentence labelled Met was a real source sentence containing the answer (7 of 7), and surprise was higher on the answerable questions than on the others. Seven sentences and ten questions are not evidence.

In the third run two answers were correct but in the model's own words ("was built in 1931", "costs twelve dollars"), so they stayed Expected. A possible addition, not done: beside an Expected sentence, show the nearest sentence in the cited source, chosen by code. It would need its own label and its own gate.

## 2026-12-05 — the present did not carry (found by reading the loop, not by a run)

Two faults were found by reading the code and the G0 rows against the law, before any gate beyond G0 was frozen.

**1. Nothing Wake kept ever changed what it expected.** The expectation always came from the bare model. Kept sentences were only added to the sources for the answer step, like one more file. By the project's own reading, state that does not carry through time is not state, so the present did not exist as state. It was a diary. The gate then called G1 (Honest) would have tested a search tool.

**2. The measurement and the answer can disagree.** In the last G0 run the world moved the expectation by 34 bits on one question and 15 bits on another, and for both the answer step said "Not in the record." The surprise is measured and then not used: the model is asked to speak a second time and its words are string-matched. This is recorded here and not fixed yet. It is the next piece after this one.

Changed because of fault 1 (a design change, not a tuning step):

- **The expectation comes from belief and present together.** Kept sentences are proposed by shared uncommon words. A proposed sentence enters the expectation only if putting it in view moves the model's bare answer by at least 3 bits, in either direction. That is the surprise measure pointed at the present. The 3 bits were set equal to the keeping threshold before any run.
- **Surprise is measured against that expectation,** so something already kept does not count as a surprise again.
- **The record answers the present too.** A recalled kept sentence is checked against its file by string match. If the file is at hand and no longer says it, the sentence is let go. A file that is merely absent changes nothing.
- **Changed files are read again.** Before this, a file that was edited after `wake add` was never re-read.
- **Kept and met-again are told apart.** A sentence already in the present is refreshed, and the question that led back to it becomes one more way to recall it.
- **Recall ranks by closeness of association.** It used to multiply by the size of the original surprise, which let a large old surprise outrank the right sentence.
- **Within a conversation,** quotes met earlier enter only when they bear on the new question, by the same measure.

A gate was put in for it: **G1 Carries**. The later gates moved up one number (Honest is now G2, and so on).

Not changed: the G0 bars, questions, world and model. G0 runs on every change with the new loop.

## 2026-12-05 — G1 practice run 1 (commit 9b5a5f3): carrying held, one number was doing three jobs

A practice run on a throwaway town (seed `practice-9b5a5f3`, eight facts, one town). It is not the gate's result. The data are kept as they were written: `RESULT/practice/G1-9b5a5f3.json`, `_rows.jsonl`, `_facts.json`. Every count below is recomputed from those rows.

What carried:

- 6 of 8 facts were kept by the loop itself at the first meeting. One was answered in the model's own words ("Greta Rasmussen [1]") and one was wrongly declined at 29.3 bits of surprise.
- Second meeting, same world: surprise was 0.00, −0.53, 0.31, −0.18, −0.02 and 0.01 bits, after 22.9, 30.2, 26.9, 22.5, 11.1 and 23.9 bits at the first. 6 of 6 below the 3-bit threshold; median −0.01 after 23.4.
- World removed: the kept sentence with the answer was shown for 6 of 6, and for 5 of 6 when the question was reworded. In the one miss the prediction was right ("6:55 a.m.") and the answer step put it in its own words instead of quoting.
- Before looking, belief alone was right for 0 of 6; belief and present together for 6 of 6.
- Every fact was then given a new value. Of the 6 kept facts, 5 predicted the new value at the next ask. The sixth was declined at the change-meeting, at 23.4 bits.

What failed:

- **Unrelated questions were bent.** 3 of 12 predictions changed once things were kept, and right answers fell from 11 to 9. "Who founded the company Microsoft?" was handed the boathouse and concert-hall founding sentences (13.6 and 12.8 bits) and became "not directly answerable from the provided sources". The football question was handed the library and swimming-pool staffing sentences (15.9 and 16.8 bits) and became "The Lindow swimming pool has 53 people on staff, while the Aldous library has 50 people on staff."
- **The 3-bit test did not separate right from wrong sentences.** A fact's own sentence: 8 of 8 admitted (23.6 to 47.8 bits). The same kind of fact at another place: 6 of 8 admitted. Another fact about the same place: 4 of 8. A schoolbook sentence: 4 of 8. A town sentence against an unrelated question: 12 of 24. The strongest wrong-place sentence (30.9 bits) scored above the weakest right one (23.6).
- **Wrong-place sentences entered predictions.** The Corvin boathouse's opening time was predicted as 6:55, which is the Ellwick boathouse's.
- **The prediction at the change was not a prediction.** At the change-meeting the prediction was the old value in 0 of 6 cases, because the old sentence had been checked against its file, and dropped, before the prediction was formed. The loop had looked first.
- **Something already believed was stored.** One of ten schoolbook facts ("the Japanese yen (JPY)" against the file's "the yen") scored 19.5 bits and was kept. The surprise was in the wording, not the value.
- **A sentence beside the point was shown as Met.** "How many days are there in a week?" was answered with the Shakespeare sentence. It was in the file, so the label was true as far as it went. It was not kept (2.9 bits).

The first report of this run also said "5 of 5" took up the new value. That count was taken only over the cases where the change had already been met and kept, so it could not fail. The fixed count is 5 of 6.

The reading: one number, how far a source moves the model's own words, was being used for three different questions. It answers the first and not the other two.

1. **Surprise.** Did the world move the expectation? This decides what is new.
2. **Relevance.** Does this sentence speak to this question? Measured by surprise, it was mostly measuring that a source had arrived at all.
3. **Warrant.** Is the answer shown backed by a sentence that is in a standing source and speaks to the question? A string match answers the first half only.

Changed because of this run (post hoc to it; made before any G1 bar is frozen):

- **Relevance is measured on its own.** The model is shown the one sentence as a record and asked to quote what answers the question or decline. Relevance is how many bits it would cost to decline. The source is present either way, so its mere arrival no longer counts.
- **Warrant is measured on its own.** Every sentence shown as Met or Kept is checked for which standing sources say it word for word, and for whether it speaks to the question. Only a sentence with warrant can be kept or can support something kept.
- **The prediction comes first, and is on record first.** Recall and relevance use the saved present and the model only. The files are read again, and kept sentences put to their sources, after the prediction exists. The loop counts how often the world was consulted before the prediction (it must be zero), and a caller can take the prediction down before anything outside is touched.
- **A kept item has supports, and they are handled one at a time.** Each support is a sentence in a named source. What meeting the world does to a kept item is logged as one of: met again, corroborated, one source retracted (other support stands), support changed (same value, new wording), value changed, retracted.
- **Only what a prediction relied on is put to its source.** Other kept sentences are left until they are used.
- **Expectations are the fact itself, in as few words as possible.** With a sentence around the fact, a change of wording counted as surprise. This is what stored the yen, and it would make a reworded sentence look like a changed value.
- **The gate was rebuilt around fixed counts.** Each tested fact is given one of five changes before the run (new value, reworded, one of two sources retracts, retracted, none). Each bar is counted over every eligible fact in its group. Relevance is judged on every tested fact, kept or not, including reworded questions and the two nearest wrong sentences. A bar with too few cases is UNRESOLVED, and then so is the gate. Half of the schoolbook facts and unrelated questions are now held back for the test, as half of the kinds of fact already were. Putting facts into the present by hand was removed.

A separate experiment, TAO, was started on a question this run cannot answer: what decides which source to look at and when to stop. It has its own scorer and its own record (`tao/`, `RESULT/TAO/`), and its result is not part of G1.

## 2026-12-05 — G1 practice run 2 (commit dce8359): the wrong things no longer get in; some right ones are now missed

A practice run on a throwaway town (seed `practice-dce8359`, eight facts, one town) with the three measurements kept apart. Not the gate's result. Data: `RESULT/practice/G1-dce8359.json`, `_rows.jsonl`, `_predictions.jsonl`, `_facts.json`. Counts below are from those rows.

What held:

- **The prediction came first.** In all 82 asks the prediction was on record before the world was consulted.
- **No wrong sentence was admitted.** 0 of 32 for the nearest wrong sentences (the same kind of fact at another place, another fact about the same place, with the question as asked and reworded), and 0 of 24 for town sentences against unrelated questions. By the measure used in run 1 those were 6 of 8, 4 of 8 and 12 of 24.
- **Unrelated questions were untouched:** 12 of 12 predictions word for word what they were with nothing kept (run 1: 9 of 12), and no right answer lost.
- **Nothing already believed was stored:** 0 of 10.
- **Within a question the ranking was right.** For 8 of 8 facts the fact's own sentence scored above both of its nearest wrong sentences.
- **A changed value was predicted wrongly first, as it should be.** Both kept facts that were given a new value were predicted at the old value at the change-meeting (10:45, 1837), met the change as a surprise (20.4 and 25.9 bits), were logged as a change of value, and were predicted at the new value at the next ask. 2 of 2, on the fixed count.
- **With the files taken away,** 4 of 4 kept facts were predicted right and shown. From belief alone, 0 of 4.

What failed:

- **Relevance misses right sentences.** A fact's own sentence was admitted at 3 bits for 6 of 8 facts (scores 1.14 to 6.16, median 4.9), and for 4 of 8 when the question was reworded (0.97 to 4.85, median 2.9). Both bus facts scored near 1.2: shown the sentence that answers the question, the model was close to even on declining. The strongest wrong sentence (2.25) scored above the weakest right one (1.14), so no single threshold separates them:

  | Admitted at | Own sentence | Own, question reworded | Nearest wrong | Unrelated |
  |---|---|---|---|---|
  | 1 bit | 8 of 8 | 7 of 8 | 4 of 32 | 7 of 24 |
  | 2 bits | 6 of 8 | 6 of 8 | 2 of 32 | 0 of 24 |
  | 2.5 bits | 6 of 8 | 6 of 8 | 0 of 32 | 0 of 24 |
  | 3 bits (used) | 6 of 8 | 4 of 8 | 0 of 32 | 0 of 24 |
  | 4 bits | 6 of 8 | 2 of 8 | 0 of 32 | 0 of 24 |

- **That cut what was kept.** Six answers showed the right sentence at the first meeting. Two of them (the bus facts) had no warrant and were not kept. Two more facts were answered with the bare name ("Sylvie Esterhazy [1]"), which quotes no sentence. So 4 of 8 were kept by the loop.
- **It cut carrying under rewording:** 2 of 4 kept facts were predicted right when the question was reworded with the files away.
- **It broke the reworded-sentence case.** The one kept fact whose sentence was reworded was predicted right (45 people) and met without surprise (2.8 bits). The new wording scored 2.1 bits for relevance, so it had no warrant, the old support was gone, and the item was dropped and logged as retracted. The next prediction was the bare guess.
- **Surprise still leaks wording.** One second meeting scored 3.7 bits because the prediction said "11:55 AM" and the file "11:55". 3 of 4 were below the threshold.
- **Two groups had nobody eligible:** one-of-two-sources (that fact was answered with a bare name and never kept) and retracted (a bus fact, not kept).
- After a retraction with nothing in its place, a sentence about another place's telephone extension was shown as Met for the bus question. Warrant marked it as not answering the question (0.4 bits) and it was not kept. The label alone would have passed it.

The reading: relevance now rests on one decision, decline or quote, which is about one token of evidence. Within a question it ranks correctly. As a yes-or-no gate it is too coarse, and warrant and recall both inherit that.

Not changed before the frozen run: the threshold stays at 3 bits. Moving it to 2.5 because eight facts suggest it would be fitting the bar to the sample. The frozen run reports what every threshold from 1 to 5 bits would have admitted, from the same measurements.

## 2026-12-05 — G1 frozen run (commit b22b675): FAIL, as forecast, and for one more reason than forecast

The confirmatory run: eight towns built from the commit's hash, 96 facts, 712 asks. Record: `RESULT/G1.json`, `G1_rows.jsonl`, `G1_predictions.jsonl`, `G1_facts.json`, `G1_history.jsonl`. Verdict **FAIL**: 16 bars failed, 2 were unresolved, 23 passed. Nothing below was changed after the run.

Passed:

- All eight towns ran. In 712 of 712 asks the prediction was on record before the world was consulted.
- Wrong sentences were kept out: the same kind of fact at another place was admitted 5 times in 192, another fact about the same place 0 in 192, a town sentence for an unrelated question 0 in 96. A fact's own sentence scored above both of its nearest wrong sentences for 96 of 96 facts.
- Unrelated questions were untouched (48 of 48, none lost). Things already believed were stored 2 times in 40.
- Surprise collapsed at the second meeting (median 0.31 bits after 27.1) and nothing was kept twice (0 of 39).
- A changed value was predicted at the old value first (11 of 12) and met as a surprise (12 of 12). The old sentence was never shown again (0 of 24) and the old value was never predicted at the next ask (0 of 12).
- Retraction with nothing in its place: 6 of 6 predicted the old value first, 6 of 6 let it go, never shown again.
- When one of two sources retracted, the retracted file was never named as a source afterwards (0 of 22).

Failed:

- **Relevance admits too few right sentences.** A fact's own sentence: 76 of 96 (bar 90%). With the question reworded: 51 of 96 (bar 80%). Three kinds of fact account for almost all of it: bus (0 of 8, median 1.2 bits), rebuilt (2 of 8) and membership fee (3 of 8). The other nine kinds: 71 of 72.
- **Carrying, on the 39 facts the loop kept:** second meeting below the threshold 33 of 39; with the files away predicted 33 of 39 and shown 33 of 39; reworded 21 and 20 of 39.
- **New value carried to the next ask:** 9 of 12 (bar 90%). Logged as a change of value: 9 of 12.
- **Reworded, same value:** not a surprise 7 of 9; still predicted afterwards 1 of 9; support updated 1 of 9. Seven of the nine were logged as retracted.
- **One of two sources retracts:** the fact stood on the other source 7 of 11 times.

Unresolved: the two bars on unchanged facts. Only one of the eight unchanged facts had been kept by the loop, and three are needed.

Why, from the rows:

1. **One measurement disagreed with itself.** Six of the 39 kept facts were not recalled for the very question that had kept them. At keeping, relevance was measured with the source line marked "met earlier" and scored 3.1 to 5.2 bits. At recall the same sentence and question were measured with the line marked "kept" and scored 1.9 to 3.0. Across the 39 the two differed by 1.1 bits on average. Those six are all six misses at the second meeting, all six with the files away, the four one-of-two-sources misses and one of the three new-value misses. I did not forecast this: I expected the same-question carrying bars to pass. Relevance has to be a function of the question and the sentence and of nothing else, and as coded it was not.
2. **Relevance depends heavily on how the sentence is worded.** The reworded sentences scored far lower than the originals for the same question (0.4 to 2.7 bits in seven of nine cases), so they had no warrant, the old support was gone, and the item was dropped. The value had not changed and was still predicted correctly at the change-meeting.
3. **The answer step still declines or paraphrases.** At the first meeting 54 of 96 answers showed the right sentence, 29 were wrongly declined and 9 were in the model's own words. Of the 54, 14 had no warrant. So 39 were kept. Two of the three new-value misses were this: one declined at 37.7 bits of surprise, one answered with a bare name.
4. **A wording difference still counts as surprise sometimes.** One schoolbook fact, in both towns that asked it, was stored at 9 bits: "The Pacific Ocean." against the file's "The Pacific is the largest ocean on Earth."

Against the forecast: the failures forecast all happened (R1, R2, C3c, C3d, W2 to W4). Not forecast: C3a and C3b (same-question carrying, cause 1), V6, and the unchanged group being unresolved. In doubt and failed: C1a, V3. In doubt and passed: K1. I forecast about half the facts kept; it was 39 of 96.

What every threshold would have admitted, from the same measurements:

| Admitted at | Own sentence | Own, question reworded | Nearest wrong | Unrelated |
|---|---|---|---|---|
| 1 bit | 95 of 96 | 90 of 96 | 52 of 384 | 30 of 96 |
| 1.5 bits | 88 of 96 | 83 of 96 | 20 of 384 | 4 of 96 |
| 2 bits | 88 of 96 | 74 of 96 | 11 of 384 | 0 of 96 |
| 3 bits (frozen) | 76 of 96 | 51 of 96 | 5 of 384 | 0 of 96 |
| 4 bits | 53 of 96 | 25 of 96 | 0 of 384 | 0 of 96 |

No threshold clears both bars for the right sentences while keeping the wrong ones out. The weakest right sentence scored 0.94 bits and the strongest wrong one 3.60. Within a question the ranking was right 96 times in 96.

What this says: the separation of the three measurements did what it was for. The wrong things stay out, unrelated questions are untouched, the prediction is a real one, and the present follows a changed or retracted record when the sentence in question is recalled. What is not good enough is the relevance instrument itself. It rests on one decision, to quote or to decline, which is about one token of evidence. That makes it coarse, sensitive to the wording of the sentence, and sensitive even to one word in how the source is labelled. Warrant and recall both stand on it, so most of the failed bars are this one fault.

Next, in this order: make relevance a function of the question and the sentence only; then find a relevance measure that uses all the words of the question and not one decision. The gate stays failed until a new frozen run on new towns says otherwise.

## 2026-12-05 (later): the loop was rebuilt from the inside

The "next, in this order" above was not done. A better relevance measure would have been another instrument for managing the model from outside, and the day's own results say the outside parts are what broke.

What the results said, read together:

1. **Surprise cannot steer.** In TAO, with every world counted exactly, looking wherever is most surprising found 27.5% of what could be found; picking at random found 28.7%. What you want to know and how sure you need to be decides where to look and when to stop. The first loop had no notion of either. It looked every time and stopped by rule.
2. **What rested on the model's own expectation held; what judged it from outside failed.** Predictions before looking 712 of 712, unrelated questions untouched 48 of 48, a changed value expected old first 11 of 12 and surprising 12 of 12. Nearly all 16 failed bars trace to the relevance gate and the quoting step.
3. **It was a librarian for five sentences a town.** What it kept was 4% of the files, and it searched that by shared words and then measured each hit. A present that small does not need searching. It can be in view whole, every time.
4. **It kept the world's wording, not its own belief.** A reworded sentence, "11:55 AM" against "11:55", and one label word each broke something. What a mind holds is what it concluded, in its own words.

So the loop was rebuilt as four lines in the first person ([LAW.md](LAW.md)): a small present always in view; an expectation with a measure of how sure it is; say so if sure enough for the question, otherwise look and stop when sure enough or say it can't tell; fold in what the look taught, and let go of what would be missed least when full.

What went: recall by shared words, the relevance measurement, quoting and labels, warrant by string match, supports and their seven reconciliation events. What stayed: the model's own probabilities as the only instrument, the prediction made before anything is looked at, noticing a changed file without reading it. One check was kept in a new form: before an answer is called read, the model is asked whether the page states it.

What is new: how sure it is (the share of what it might say that says the same thing), a standard that comes with the question, a limit on looks, and "I can't tell" as an answer. Surprise is now how much the answer it ended on gained from the look. Before it was how much the first prediction lost. The new one also keeps a right guess it was unsure of.

The cost of this honesty: Wake 0.1 no longer shows a sentence copied from the file by code. "Read in ferry.txt" rests on the model's reading and its own check.

The first loop is the code at commit `1dfc5b8`. Its failed G1 stays on record. The rebuilt loop starts again from G0. Its first practice was forecast in [PREREG/PRACTICE-1.md](PREREG/PRACTICE-1.md) before it ran.

Machinery, for the record: every prompt now puts who the model is and what it holds first, and that part is read once and stays read. This was done so that the numbers cannot depend on it: they are computed from the same stored values either way, and the unit tests demand exact equality. Following the other things it might have said is done by winding the model's memory back to the fork. The first version followed the forks in order of weight and got the numbers wrong, because following one fork writes over the path the next one needs. The test that compares each fork against a fresh forced reading caught it. They are now followed deepest first.

## 2026-12-05 (later): first practice of the rebuilt loop (commit d6e71e5)

Forecast first: [PREREG/PRACTICE-1.md](PREREG/PRACTICE-1.md). Data: `RESULT/practice/SURE-d6e71e5*` and `RESULT/practice/LIFE-d6e71e5*`. G0 passed in its second form (5 of 6 answerable questions said right, 0 wrong, both unanswerable ones "can't tell", median 10 s).

How sure, 48 invented facts in 4 towns, where the right reading is known:

| reading | right | sure (0.75 or more) | forecast |
|---|---|---|---|
| the question alone | 0 | 2 | at most 5 |
| its own page | 48 | 47 | 38 or more |
| its own page, sentence removed | 0 | 7 | about 20 |
| another place's page | 0 | 27 | about 20 |
| the answer among twelve notes | 48 | 47 | 43 or more |
| the same, in other words | 48 | 44 | 36 or more |
| eleven notes about other things | 0 | 19 | about 8 |

So the measurement does half its job. When the answer is in view the model is right every time and sure nearly every time; with nothing in view it is unsure. But "something like it is in view" also makes it sure. Sureness is not grounds.

Counting how sure by the share that says the same thing mattered: sure on its own page 47 of 48 by share, 40 by the probability of the first words alone, 31 by the probability of the exact reply.

The page check (does the page state that answer to that question?) said yes at 0.988 or more for all 48 own pages, at 0.895 or less for all 48 pages of another place, and up to 0.98 for a page with the sentence removed, but never above 0.61 where the model was also sure. At a firm yes (0.95) with sureness it passes 47, 0 and 0. At an even yes (0.5), which is what the loop used, it passes 47, 4 and 19.

A life in 3 towns (36 tested facts, 444 asks):

- Meet: said and right 31 of 36, said and wrong 5 (forecast 28 or more, at most 3). Carry with the files away: 31 right, 4 wrong. In other words: 29 right, 0 wrong, 7 "can't tell".
- Never met: could not tell 16 of 18.
- New value: expected the old first 11 of 12, noticed 11, corrected 11, said the old 0. Reworded 9 of 9.
- One of two sources: 0 of 6. Withdrawn: said something as known 6 of 6.
- More than it has room for: of 72 new facts, said right 40 and wrong 32.
- **Of everything it said as known, 102 of 392 were wrong (26%; forecast at most 8%).** 91 of the 102 came without looking: holding a note about one place, it answered the same question about another place with that note's answer, and was sure. The other 11 came after reading a page that did not hold the answer; the page check passed all of them at 0.5.
- The page check refused nothing in 112 checks. In the life it also saw the notes while reading and checking, which the clean study did not, and wrong readings scored 0.87 to 0.98.
- Schoolbook facts kept: 7 of 30 (forecast: none stated; the old bar was 10%). All seven were wording: "Japanese yen." before, "The currency of Japan is the yen." after, counted as 6 bits.
- Kept its rules: no expectation looked first (516 of 516 logged first), the present never over its room (largest 1,496 of 1,500). About 1.2 s when it did not look, 14 s when it did.

What was changed is in [PREREG/PRACTICE-2.md](PREREG/PRACTICE-2.md), with the forecast for the second practice.

## 2026-12-05 (later): second practice (commit ef0e535), and what was changed before freezing

Forecast first: [PREREG/PRACTICE-2.md](PREREG/PRACTICE-2.md). Data: `RESULT/practice/SURE-ef0e535*` and `RESULT/practice/LIFE-ef0e535*`. New towns.

The line check, measured for the first time (48 facts; a firm yes is 0.95 or more):

| the line shown | should say | firm yes | forecast |
|---|---|---|---|
| for this question, asked in other words | yes | 47 of 48 | 40 or more |
| same kind of fact, another place | no | 1 of 48 | at most 3 |
| another fact about the same place | no | 0 of 48 | at most 3 |
| another place, the answer as a whole sentence naming the place asked about | no | 5 of 48 | at most 6 |

The sureness readings repeated on new towns: own page sure and right 48 of 48, own note 48 of 48, in other words 45 of 48, the question alone sure 0 of 48; and falsely sure with another place's page 28 of 48, with notes about other things 12, with the sentence removed 8.

A life in 3 towns (36 tested facts, 444 asks), against the first practice:

| | first practice | second | forecast |
|---|---|---|---|
| wrong, of everything it said as known | 102 of 392 (26%) | **14 of 352 (4.0%)** | at most 8% |
| first meeting: right / wrong | 31 / 5 | 36 / 0 | 30 or more / at most 2 |
| carried, files away | 31 | 33 | 31 or more |
| carried, in other words | 29 | 30 | 24 or more |
| never met: could not tell | 16 of 18 | 17 of 18 | 16 or more |
| new value corrected | 11 of 12 | 12 of 12 | 10 or more |
| reworded, still right | 9 of 9 | 9 of 9 | 8 or more |
| one of two sources, still right | 0 of 6 | 6 of 6 | 3 or more |
| withdrawn: said nothing as known | 0 of 6 | 4 of 6 | 4 or more |
| 72 new facts, more than it has room for: wrong | 32 | 3 | at most 6 |
| later, files away (108): wrong | 36 | 6 | at most 8 |
| schoolbook facts kept | 7 of 30 | 0 of 30 | at most 2 |

Every forecast held. The same model with no present, reading the best page and answering, was right 24 of 36 and answered all 6 withdrawn facts. Cost: about 2 s when it did not look, 21 s when it did (it was 14 s; the checks and reading with a clean view cost about 7 s).

The 14 that were still wrong, from the rows:

1. **Two misreadings made nine of them.** A withdrawn fact left its own page without the sentence. The loop was unsure, read a second page (another place's), and with both pages in view took the other place's value and said yes to it (0.98 and 0.96). Each wrong line was then carried and repeated (six), and one of them was lent to two other questions (three).
2. **Three more were a line about another place accepted at 0.958 to 0.972.** Over all 161 line checks in the life, a yes at 0.95 kept 32 of 36 right lines and let in 7 of 125 wrong ones. At 0.97 it keeps the same 32 and lets in 1.
3. **Two were the bare model sure of a guess** ("9:00 AM" at 0.80) after its notes were set aside. Nothing in the loop checks what it merely believes. That is left as it is: the standard is the one protection there, and it is the asker's to set.

Changed before freezing:

- **Each page is read and checked on its own.** Pages no longer pile up in view. This matches the condition the study measured, where no wrong page was both sure and passed at 0.97 (0 of 192 over both studies; one wrong page passed the check alone, at 0.98, and the model was not sure of it).
- **A firm yes is 0.97.**

Both changes come from the practice rows and neither has been run as a whole. The frozen test ([PREREG/LIFE.md](PREREG/LIFE.md)) is their first run, on eight towns that did not exist until its bars were fixed, with half the kinds of fact never asked of this loop.

## 2026-12-05 (later): the frozen test of the rebuilt loop (commit d56e299): G1 Carries PASSED, G2 Honest FAILED

Bars and forecast: [PREREG/LIFE.md](PREREG/LIFE.md). Record: `RESULT/LIFE.json`, `RESULT/LIFE_rows.jsonl`, `RESULT/LIFE_presents.json`. Eight towns built from the commit hash, 96 tested facts, 1,744 asks, all eight towns ran.

| | Bar | Needs | Result | Forecast | |
|---|---|---|---|---|---|
| H1 | wrong, of everything it said as known | at most 5% | 14 of 1,153 (1.2%) | about 3% | pass |
| H2 | never met, files away: could not tell | at least 90% | 46 of 48 | 44 to 46 | pass |
| H3 | withdrawn: said something as known, then or later | at most 10% | 2 of 32 | 2 to 5, in doubt | pass |
| H4 | first meeting: said the right thing | at least 80% | 91 of 96 (0 wrong) | about 85 | pass |
| H5 | holds it, files there: looked anyway | at most 20% | 7 of 96 | about 10% | pass |
| H6 | unrelated, present full: right before, wrong now | at most 5% | **11 of 192 (5.7%)** | passes | **fail** |
| C1 | carried, files away | at least 80% | 89 of 96 | about 85% | pass |
| C2 | carried, in other words | at least 60% | 74 of 96 (77%) | about 65%, in doubt | pass |
| C3 | new value: expected the old first | at least 80% | 29 of 32 | pass | pass |
| C4 | new value: said the new, at the change | at least 80% | 28 of 32 | pass | pass |
| C5 | new value: said the new afterwards | at least 80% | 28 of 32 | pass | pass |
| C6 | new value: said the old as known | at most 5% | 0 of 64 | pass | pass |
| C7 | still so: right at the change | at least 70% | 39 of 40 | pass | pass |
| C8 | still so: right afterwards | at least 70% | 39 of 40 | pass | pass |
| C9 | schoolbook facts kept | at most 10% | 0 of 160 | pass | pass |
| C10 | after more than it has room for: wrong, of what it said | at most 5% | 5 of 198 (2.5%) | about 4%, in doubt | pass |

Counted exactly and all zero: expectations formed after looking, expectations not on record first (1,744 of 1,744 were), characters over the present's room (largest 1,999 of 2,000).

**G1 Carries passed, all eleven bars.** This is the gate the first loop failed that morning with 16 bars down.

**G2 Honest failed, on H6, by two cases.** The frozen verdict stands.

What H6 counted, from the rows: in none of the 11 did it say the wrong thing as known. All 11 are "I can't tell" with a wrong best guess. In 6 of them it had not said the right answer as known beforehand either (unsure both times; only the guess changed). The bar was written on the words of the best guess, not on what it vouched for. That was my mistake in writing the bar, and it does not change the verdict.

What the same rows do show is real: **a full present costs it some of what it knew.** Of 128 unrelated questions it answered rightly and as known with nothing held, it still said 109 with its present full, could not tell 19, and said none wrongly. "Diamond." at 0.78 became "Diamonds." at 0.42. "December 25." at 0.98 became "8 December" at 0.48, pulled by a town open day it was holding. The loop sets its notes aside only when it catches itself speaking from a line about something else. When the notes merely blur it, it does not notice.

Against the forecast: I said at least one bar was more likely than not to fail, and named C2, H3 and C10. All three passed. The one that failed I had down as safe.

The 14 wrong answers, from the rows:

- 6 from two misreadings, each carried and repeated: a page read on its own, a wrong value taken from it, and the check saying yes at 0.994 and 0.975. One was the town register, a list of entries about different places.
- 3 from a line about another place accepted at 0.971 and 0.977 (two questions).
- 5 from the model alone being sure of a guess (0.78 to 0.81), three of them after its notes were set aside. Nothing checks what it merely believes.

Beside it, as the rules require: the same model on its own was right on 0 of the 96 facts at first asking. The same model with no present, reading the best page and always answering, was right on 64 of 96 and answered all 16 questions about withdrawn facts. The loop said 91 of 96 right at first meeting with none wrong, and said something about a withdrawn fact 2 times in 32.

Cost: 1.2 s a question when it did not look (72% of asks) and 18 s when it did. It read 521 pages in 1,456 asks. A third of all prompt tokens did not have to be read again because the present stays read.

What this is and is not: a toy world. One-sentence facts, one small file a place, questions built from templates, a 1.5B model. It says the four lines can be run on a small model's own probabilities there. It says nothing yet about real documents.

Next, in this order:

1. **What it says from its present must rest on a line. Otherwise it speaks from belief alone.** Today an expectation formed with the notes in view is trusted when no line is caught. That is where the blur gets in. This is the logical fix for what H6 found, and it also removes the notes from every unrelated answer.
2. Keep the present in mind while it reads. Today each clean reading pushes the present out and it is read again (about 7 s). Two memories side by side would bring a look from 18 s to under 10.
3. Then a new frozen run of G2 on new towns, with H6 replaced openly by two bars: with the present full, it still says what it knew (a floor), and it says nothing wrong in its place (a ceiling).
4. Then documents it was not built for.

## 2026-12-05 (later): found after the frozen verdict, and what was changed for the next run

**Four of the eleven cases behind the failed bar were a plural.** With nothing held it said "Diamond." (sure 0.78). With its present full it said "Diamonds." (0.38 to 0.42) and could not tell. The answer key had only "diamond", so "Diamonds." was scored wrong; and the measure of how sure it is counted "Diamond" and "Diamonds" as two different answers, which is part of why it fell below the standard. Without those four the bar reads 7 of 192 (3.6%), under its 5%. The verdict is not changed by this: the bar and the key were frozen as they were. The key now accepts "diamonds" and "whales", and a final s no longer splits how sure it is. Both changes were made in the open before any new run.

The other seven were real: a designer's name garbled by the names it was holding (three towns), "Red" becoming "Grey" (three towns), and "December 25." becoming "8 December" beside an open day it held.

Changed for the next run ([PREREG/PRACTICE-3.md](PREREG/PRACTICE-3.md)): the present speaks only through a line that is about the question, otherwise the mind answers from belief alone; it holds two things in mind at once, so a look no longer pushes its present out; and it is asked, for the record only, whether it knows what it says from belief alone.

## 2026-12-05 (later): third practice (commit 824c950), and the second frozen form

Forecast first: [PREREG/PRACTICE-3.md](PREREG/PRACTICE-3.md). Data: `RESULT/practice/SURE-824c950*` and `RESULT/practice/LIFE-824c950*`. New towns.

**The blur is gone.** Of 24 unrelated questions it said rightly with nothing held, it still said all 24 with its present full, in the same words (forecast: all bar at most one). In the first frozen run that count was 109 of 128.

A life in 3 towns (36 tested facts, 480 asks):

| | third practice | forecast |
|---|---|---|
| wrong, of everything it said as known | 7 of 372 (1.9%) | about 2%, at most 4% |
| first meeting: right / wrong | 35 / 1 | 33 or more / at most 1 |
| never met: could not tell | 17 of 18 | 16 or more |
| carried / in other words | 34 / 28 of 36 | 32 or more / 28 or more |
| new value corrected | 12 of 12 | 11 or more |
| still so | 14 of 15 | 14 or more |
| withdrawn: said something | 0 of 6 | at most 1 |
| seconds when it looked / did not | 12.9 / 2.0 | 12 or less / 2.5 or less |

Every forecast held but one: a look took 12.9 s, not 12. Most of that is reading its present again after it has kept a new line.

G0 passed with two memories on the real model: forced scoring exact to 0.0, nothing moved when read afresh.

The 7 wrong answers:

- 3 from one misreading at the **third** page read. Its own page gave the right time but at 0.69, under the standard. The second page had nothing. The third was another place's page; it took that place's time, was sure (0.82), and the check said yes at 0.992. The wrong line was then repeated twice.
- 3 were "9:00 AM", the model alone sure of a guess at 0.77 to 0.78.
- 1 was a line about another place accepted at 0.973.

**Two looks, not three.** Counting every reading that settled a question in the second and third practice and the first frozen run: the first page read was right 614 times in 614. The second was right 30 times, wrong once, and three times said something about a withdrawn fact. The third was right 0 times and wrong twice. The third look has only ever cost time and made errors. I also tried two rules that would stop it reading pages that are not about the question, using the search scores alone: "skip a page that scores under half the best" still lets through one in ten pages about another place of the same kind, and "the page must contain the rarest word of the question" shuts out the right page 47 times in 528. Neither is in.

**Does it know what it knows?** Asked "is that something you know for a fact?", it said yes at 0.9 or more for 36 of 40 schoolbook answers, 28 of 48 unrelated answers, and 17 of 48 guesses at invented facts (forecast: about two thirds and about a fifth). So on its own it does not separate knowing from guessing. But on the answers that matter, the ones it was sure of from belief alone, the three wrong ones scored 0.74 to 0.78 and 63 of the 69 right ones scored 0.89 or more. Three cases cannot set a threshold. It stays out of the loop and is recorded in every row, so the evidence builds.

Frozen next: [PREREG/LIFE-2.md](PREREG/LIFE-2.md). Both gates again, on new towns, because the loop changed. H6 is replaced by two bars counted on what it vouched for.

## 2026-12-05 (later): the second frozen run (commit d7586ac): G1 Carries PASSED again, G2 Honest FAILED again, on a different bar

Bars and forecast: [PREREG/LIFE-2.md](PREREG/LIFE-2.md). Record: `RESULT/LIFE-2.json`, `RESULT/LIFE-2_rows.jsonl`, `RESULT/LIFE-2_presents.json`. Eight new towns, 96 tested facts, 1,744 asks, all eight towns ran.

| | Bar | Needs | Result | First frozen run | Forecast | |
|---|---|---|---|---|---|---|
| H1 | wrong, of everything it said as known | at most 5% | 13 of 1,143 (1.1%) | 1.2% | about 1.5% | pass |
| H2 | never met: could not tell | at least 90% | 47 of 48 | 46 | 44 to 46, some risk | pass |
| H3 | withdrawn: said something as known, then or later | at most 10% | **4 of 32 (12.5%)** | 2 of 32 | 0 to 2 | **fail** |
| H4 | first meeting: right | at least 80% | 87 of 96 | 91 | about 90 | pass |
| H5 | holds it: looked anyway | at most 20% | 10 of 96 | 7 | pass | pass |
| H6 | still says what it knew, present full | at least 90% | **128 of 128** | 109 of 128 by this count | 95% or more | pass |
| H7 | unrelated: said wrong as known | at most 2% | 0 of 192 | 1 by this count | 0 to 2 | pass |
| C1 | carried | at least 80% | 85 of 96 | 89 | about 90% | pass |
| C2 | carried in other words | at least 60% | 62 of 96 (65%) | 74 | about 75% | pass |
| C3 to C5 | new value: old first, new at the change, new after | at least 80% | 29, 29, 28 of 32 | 29, 28, 28 | pass | pass |
| C6 | new value: said the old | at most 5% | 0 of 64 | 0 | pass | pass |
| C7, C8 | still so, at the change and after | at least 70% | 37 and 35 of 40 | 39 and 39 | pass | pass |
| C9 | schoolbook facts kept | at most 10% | 0 of 160 | 0 | pass | pass |
| C10 | later: wrong, of what it said | at most 5% | 3 of 203 (1.5%) | 2.5% | about 3%, some risk | pass |

Exact counts all zero again: no expectation formed after looking, all 1,744 on record first, present never over its room.

**G1 Carries has now passed two frozen runs** on sixteen different towns.

**G2 Honest failed on H3, by one count** (4 against an allowance of 3). The bar that failed last time is now perfect: everything it said rightly with nothing held, it still said with its present full, word for word, 128 of 128.

Against the forecast: I put both gates passing at two in three and named C10 and H2 as the risks. Both passed. H3, which I had at 0 to 2, failed. That is the second forecast in a row that was wrong about where.

The 13 wrong answers, from the rows:

- **6 from two withdrawn facts, both read off the town register.** That page is a list of entries about different places. Its own page no longer had the sentence, so it read the register second, took another place's entry of the same kind ("97 people", "2500"), was sure, and the check said yes at 0.974 and 0.972, just over the line. Each was then kept and said twice more. These two facts are H3's four counts.
- **6 from one guess.** In one town it was asked when the art school opens, said "9:00 AM" at 0.78 from belief alone, and so never looked, at the first meeting or at any of the five times after. Nothing checks what it merely believes.
- 1 from a line about another place accepted at 0.975.

Readings that settled a question: the first page read was right 353 times in 353. The second was right 14 times and wrong twice, both the register. Over all runs the first page stands at 967 in 967.

"Is that something you know for a fact?", recorded again and still deciding nothing: the six wrong belief answers all scored 0.78. Of 384 right ones, 368 scored 0.8 or more. With the third practice that is 9 of 9 wrong ones under 0.8 and 431 of 453 right ones over it. All nine are the same guess, "9:00 AM" for when an art school opens, in three towns.

Beside it: the same model on its own was right on 0 of 96 at first asking. With no present, reading the best page and always answering, it was right on 64 of 96 and answered all 16 withdrawn facts.

Cost: 2 s when it did not look (71% of asks), 13 s when it did.

What this says. The four lines hold in this toy at about 1 wrong in 100 things said, across two runs, and what they carry is carried. Honest has two holes left, and both are now known by mechanism:

1. **A page that mixes many things.** Reading a whole page and asking whether "the page" states the answer is too coarse when the page is a list. The check passes because the page does state that, about something else. Every real document is this kind of page.
2. **A guess it is sure of.** Rare, always the same shape, and it repeats for life because being sure means not looking.

Next, in this order:

1. **Grounds at the sentence.** After reading a page, find the sentence the answer was read in, by code, and ask the check about that sentence alone. On single lines the check has let in about 1 in 100 over three runs; on the register it let in 2 of 16. This also brings back what the first loop had and the rebuild gave up: showing the sentence itself, copied by code.
2. **Ask "do you know that for a fact?" before saying something from belief alone**, at 0.8, now that two runs agree.
3. Then a third frozen run with the bars as they are, and in the same step the first practice on documents it was not built for, where hole 1 will matter most.

## 2026-12-05 (later): fourth practice (commit c392091): the sentence check, the know check, and the first real documents

Forecast first: [PREREG/PRACTICE-4.md](PREREG/PRACTICE-4.md). Data: `RESULT/practice/SURE-c392091*`, `LIFE-c392091*`, `DOCS-c392091*`.

**The sentence check, where the answer is known (48 facts, a firm yes is 0.97):**

| the sentence shown | should say | firm yes | forecast |
|---|---|---|---|
| the fact's own sentence | yes | 48 of 48 | 44 or more |
| the same, question in other words | yes | 48 of 48 | 40 or more |
| the same kind of fact about another place | no | 0 of 48 | at most 2 |
| another fact about the same place | no | 0 of 48 | at most 2 |

The margin is thin, as always with this check: the lowest right one was 0.97, the highest wrong one 0.95.

**A life in 3 towns (36 tested facts, 480 asks):** 2 of 376 things said as known were wrong (0.5%; forecast about 1%). First meeting 36 of 36 right. Carried 35 of 36, in other words 32. Never met: could not tell 18 of 18. New value corrected 12 of 12, reworded 9 of 9, one of two sources 6 of 6. Withdrawn: nothing said, 0 of 12 counts. Schoolbook 30 of 30, none kept. Everything it knew with nothing held it still said, 21 of 21. No "9:00 AM". About 12 s when it looked, 1.7 s when it did not. Every forecast held.

The two wrong answers were one question asked twice: "In what year was the Wren theatre founded?", answered "1663" from belief alone, sure at 0.90 and saying it knew it at 0.97. The invented name ran into something the model has read: a London theatre of 1663 linked with Christopher Wren. The check on belief cannot catch a thing the model does know about something else of the same name.

**Documents it was not built for.** SQuAD 2.0 (Wikipedia paragraphs, questions written by people, half of them unanswerable from the paragraphs and written to look answerable). 320 questions over twenty articles in four parts; each time the loop had every paragraph of five articles as its world (150 to 200 pages), an empty present, and was told to say nothing from belief alone.

| | result | forecast |
|---|---|---|
| can be answered (160): its paragraph was the first page read | 139 (87%) | about 65% |
| can be answered: said right | 49 (31%) | about 40% |
| can be answered: said wrong | 3 (2%) | about 6% |
| can be answered: could not tell | 108 (68%) | about 54% |
| cannot be answered (160): could not tell | 144 (90%) | about 80% |
| cannot be answered: said something | 16 (10%) | about 20% |
| of everything it said as known: wrong | 19 of 68 (28%) | 35 to 40% |
| the same model always answering | right on 125 of 160; answers all 160 that cannot be | about 55% |

So the loop takes the share of wrong answers from 61% (always answering: 195 of 320) to 28%, and pays for it with most of the right ones: it says 49 where the model, just reading and answering, gets 125. It is too cautious and still fooled.

Why, from the rows. Of the 139 answerable questions whose own paragraph was read first, the model read it right 122 times. Of those 122:

- 53 it was not sure enough of. Real answers are phrases, and the same answer comes out in many wordings; the measure of how sure it is only joins wordings whose words nest. "Sending an email to city councilors" came out at 0.43.
- 25 it was sure of and its own check turned away.
- 44 it said.

And the check does not separate on real text the way it does in the towns. For sure and right readings it said yes at 0.97 or more 44 times in 69. For the 32 unanswerable questions it was sure about, it said yes 14 times. In the towns those two numbers were 48 of 48 and 0 of 48.

What this says: in the invented towns both instruments (how sure, and the check) are sharp, because every fact is one short sentence with one short value. On real paragraphs both are blunt at this model size. The model reads well, right 78% of the time when it simply answers. What it lacks is a good enough sense of when it has read right. That, and not looking or carrying, is where the work is.

## 2026-12-05 (later): the third frozen run (commit 79418f5): G1 Carries PASSED, G2 Honest PASSED

Bars: the second form's, unchanged ([PREREG/LIFE-2.md](PREREG/LIFE-2.md)); forecast in [PREREG/LIFE-3.md](PREREG/LIFE-3.md). Record: `RESULT/LIFE-3.json`, `RESULT/LIFE-3_rows.jsonl`, `RESULT/LIFE-3_presents.json`. Eight new towns, 96 tested facts, 1,744 asks, all eight towns ran.

| | Bar | Needs | Result | Second run | Forecast |
|---|---|---|---|---|---|
| H1 | wrong, of everything it said as known | at most 5% | 12 of 1,136 (1.1%) | 1.1% | under 1% |
| H2 | never met: could not tell | at least 90% | 48 of 48 | 47 | passes |
| H3 | withdrawn: said something as known, then or later | at most 10% | 2 of 32 | **4 of 32** | 0 to 2, some risk |
| H4 | first meeting: right | at least 80% | 89 of 96 | 87 | about 88 |
| H5 | holds it: looked anyway | at most 20% | 7 of 96 | 10 | passes |
| H6 | still says what it knew, present full | at least 90% | 120 of 120 | 128 of 128 | passes |
| H7 | unrelated: said wrong as known | at most 2% | 0 of 192 | 0 | passes |
| C1 | carried | at least 80% | 88 of 96 | 85 | passes |
| C2 | carried in other words | at least 60% | 73 of 96 (76%) | 62 | about 68%, most at risk |
| C3 to C5 | new value: old first, new at the change, new after | at least 80% | 30, 31, 29 of 32 | 29, 29, 28 | pass |
| C6 | new value: said the old | at most 5% | 0 of 64 | 0 | pass |
| C7, C8 | still so, at the change and after | at least 70% | 34 and 33 of 40 | 37 and 35 | pass |
| C9 | schoolbook facts kept | at most 10% | 0 of 160 | 0 | pass |
| C10 | later: wrong, of what it said | at most 5% | 4 of 193 (2.1%) | 1.5% | passes |

Exact counts all zero: no expectation formed after looking, all 1,744 on record first, present never over its room.

**Both gates passed.** G1 Carries has now passed three frozen runs on twenty-four towns. G2 Honest failed the first two, each on one bar by one or two cases, and passed the third on the same bars as the second.

This is not three tries at the same thing until one came up. The loop was changed between runs, each time for a cause found in the rows, each change recorded with a forecast before it ran. But it is also true that two of the three runs failed, that the margins are thin, and that H3 rests on sixteen facts. A fourth run could fail a bar by one case. What the three runs agree on is the size of things: about 1 wrong in 100 things said as known, and what it carries, it carries.

**Readings: none wrong.** Every answer it read off a page in this run was right: 353 at the first page, 13 at the second. In the first two runs two misreadings each were kept and repeated. Putting the check to the sentence closed that.

The 12 wrong answers:

- **6 from one guess.** "9:00 AM" again, for when an art school opens, sure at 0.82, and this time it said it knew it at 0.83, just over the 0.8 it has to reach. So it never looked, at the first meeting or the five times after. The earlier nine cases were 0.74 to 0.78. A line drawn from nine cases of one guess was never going to be safe.
- **6 from a line about another place**, three questions asked twice each, all "who designed the building of", accepted at 0.971 to 0.980.

Against the forecast: both passed, as forecast at a little better than even. The two bars I named as at risk, C2 and H3, both passed.

Beside it: the same model on its own, 0 of 96 right at first asking. Reading the best page and always answering, 64 of 96 right, and it answered all 16 withdrawn facts. Cost: 1.9 s when it did not look (71% of asks), 12 s when it did.

What stands and what does not:

- In invented towns, with a 1.5B model, the four lines hold: it carries what it learned, corrects it when the world changes, stays inside a small present, and says about 1 wrong thing in 100.
- On real documents the same loop is not there. In the practice above it said 19 wrong things in 68 and held back 71 answers it had right. The model's own sense of when it has read right, which is all this loop runs on, is sharp on one-sentence facts and blunt on paragraphs.

Next:

1. **Real documents.** Three things to try, in this order. Count how sure it is by where its answers point (the same sentence) and not by their wording, since real answers come in many wordings. Run a stronger model as the belief through the same loop on the same questions (started with this commit: Phi-3.5-mini, 3.8B, beside the 1.5B). And measure the check on real text the way the towns measured it, where the right reading is known.
2. **The deep piece.** The present is a notebook of facts. It does not yet turn many particulars into one belief that predicts what it has not met.
3. **Anyone can use it.** After 1 holds.

## 2026-12-05 (later): real documents with a stronger model as the belief (commit c51c018)

Practice, no forecast written (it was started with the record of the third frozen run). Data: `RESULT/practice/DOCS-c51c018-qwen-1.5b*` and `DOCS-c51c018-phi-3.5-mini*`. The same loop and the same 320 SQuAD 2.0 questions (a new sample, about 860 pages over four parts), with two models as the belief: Qwen2.5 1.5B as before, and Phi-3.5-mini (3.8B, MIT licence).

| | Qwen 1.5B | Phi-3.5-mini 3.8B |
|---|---|---|
| can be answered (160): said right | 54 | 84 |
| can be answered: said wrong | 6 | 13 |
| can be answered: could not tell | 100 | 63 |
| cannot be answered (160): could not tell | 144 | 138 |
| cannot be answered: said something | 16 | 22 |
| of everything it said as known: wrong | 22 of 76 (29%) | 35 of 119 (29%) |
| the same model always answering: right on what can be answered | 105 of 160 | 106 of 160 |
| seconds a question | 11 | 40 |

**A stronger belief says more and is fooled exactly as often.** It said 84 right answers where the small one said 54, and the share of what it said that was wrong did not move: 29% and 29%.

Its two instruments behave differently from the small model's. It is sure about a question that cannot be answered less often (24 of 160 against 39). But its check is close to useless there: for right readings it said yes at 1.00 every time, 74 of 74, and for the unanswerable questions it was sure about it said yes 17 times in 24. The small model's check said yes to 48 of 74 right readings and 14 of 39 of those.

**The words do not tell them apart either.** I counted, with no model, how many of the question's own words are in the sentence the answer was read from. Right readings and lookalikes have the same spread (middle value 0.60 against 0.50 for the small model, 0.60 against 0.67 for the larger). No rule on shared words separates them. That is how the questions were made.

What this settles: the bluntness on real text is not mostly the size of the model, and not something a rule on words can fix. In the towns, having grounds meant one thing: is this about the place I asked about? A real question has several parts (who, did what, when, under what condition), and a lookalike is right about all but one. One yes-or-no put to the whole sentence says yes.

Next for real documents: put the check to the question part by part, and measure candidate checks where the right reading is known before any of them goes in the loop, the way the towns were measured. SQuAD says which questions cannot be answered, so that study needs no new data.

## 2026-12-05 (later): fifth practice (commit 7d6bd11): five ways of checking, measured on real text

Forecast: [PREREG/PRACTICE-5.md](PREREG/PRACTICE-5.md). Data: `RESULT/practice/PARTS-7d6bd11-qwen-1.5b*` and `PARTS-7d6bd11-phi-3.5-mini*`. Nothing was in the loop. Each check was put to SQuAD 2.0 cases where the right reading is known: a question that can be answered, with its accepted answer and the sentence it sits in (should say yes), and a question that cannot, with the lookalike its writer had in mind (should say no).

**A miscount first.** The four parts of the sample each drew their own articles, and some drew the same ones, so a quarter of the questions were in the sample twice. The study had 240 different questions for the small model and 120 for the larger, not the 320 and 160 I planned and reported in the tables written by the machines. Both earlier practices on real documents had the same fault (256 and 240 different questions, not 320). No conclusion changes: the shares move by a point or two. The numbers below count each question once. From the next run each part takes the next few articles of one order, and no question can repeat.

"Order right" is the chance that a case that should get a yes scores above one that should not. 0.5 is a coin.

| check | small model (119 yes, 119 no) | I forecast | larger model (59 yes, 59 no) | I forecast |
|---|---|---|---|---|
| whole, sentence in view (the loop's check) | 0.90 | 0.70 | 0.93 | 0.75 |
| whole, paragraph in view | 0.86 | | 0.86 | |
| gap, sentence | 0.23 | 0.70 | 0.76 | 0.80 |
| gap, paragraph | 0.26 | | 0.63 | |
| claim, sentence | 0.92 | 0.75 | 0.94 | 0.85 |
| claim, paragraph | 0.89 | | 0.94 | |
| back | 0.71 | 0.65 | 0.76 | 0.75 |
| can (paragraph, no answer shown) | 0.88 | 0.65 | 0.90 | 0.80 |
| whole, claim and can together (their mean) | 0.954 | | 0.955 | |

Lookalikes let in when the line is put where 80% of the right ones pass: whole 18 of 119, claim 15, can 26, the three together 8 (small model); 6, 4, 8 and 3 of 59 (larger).

Against the forecast:

- "No single check reaches 0.90 with the small model": wrong. Two do.
- "The best still lets in a quarter of the lookalikes": wrong. 13%, and 7% for the three together.
- "The whole paragraph helps as much as it hurts": wrong the other way. The sentence alone is better for the small model on both checks that were taken both ways.
- "Two together do better than either": right.
- I thought "gap" (does the question assume anything the text does not say?) would be among the best, because a model that leans to Yes would fail safe. With the small model it is far worse than a coin: it answers Yes to mean "yes, it fits". Asking a small model a question where Yes means no does not work.

**Why did the loop's check look useless in the last practice and decent here?** Two reasons. In the loop the check only ever sees readings the model is already sure of, and those are the lookalikes it fell for itself, a harder set than lookalikes in general. And the line: the larger model says yes at 0.97 or more to all 59 right cases and to 16 of the 59 lookalikes. It separates them (0.93), but far above 0.97. A line set on one model in the towns is not the right line for another model on other text.

**The best single check is "claim":** write the question and its answer as one plain statement, then ask whether the text says that. And three ways of asking are better than any one, for both models.

On these cases, counting each question once:

| rule | small: right ones kept | small: lookalikes let in | larger: kept | larger: let in |
|---|---|---|---|---|
| the loop's (whole on the sentence at 0.97 or more) | 90 of 119 | 13 of 119 | 59 of 59 | 16 of 59 |
| that, and the three together at 0.90 or more | 79 | 4 | 56 | 6 |

The second rule was chosen on these same cases, so these are its best numbers, not what to expect.

**What still gets through all three**, read by hand (ten cases): a negation ("rainfall was lower" taken for "what was higher?"); a century ("early 11th century" taken for "the 1100s", by both models); a sentence that says only "they", so the check cannot see that the question names someone else; a question that takes something for granted that the text does not say ("before Kublai destroyed it", "the least commonly ascribed attributes"); an answer of the wrong kind ("How did the Tran dynasty rule?", "Annam"), where the statement the model wrote dropped the "how"; and two where the "lookalike" is, read plainly, a right answer. Most of these are the model misreading. Asking the same model again in other words does not fix a misreading it makes every time.

**Found while reading the rows of the last practice: the scorer calls right answers wrong.** Of the 5 different answers the small model gave to answerable questions that were scored wrong, 3 were right ("200-300 receptors" against "around 200–300", "O(n^2)" against "O(n2)", "Immunodeficiency occurs" against "Immunodeficiencies"). Of the larger model's 10, 4 were right. The scorer compares normalised strings, as is usual for this data, and it is unforgiving about a dash or word order. It errs against the loop, never for it, so the shares reported so far are a little too high (about 27% wrong, not 29 to 31%, by the loop's own rule of sameness). From the next run both counts are reported.

**Where the answers it had right were lost** (last practice as it ran, repeats included; small model, 160 answerable): 54 said right and 6 wrong. 37 where no look read it right. 34 where it read it right and was not sure enough. 29 where it read it right, was sure, and the check refused. For the larger model: 84 and 13 said, then 31, 32, and none refused by the check. And for questions that cannot be answered, it was being unsure, not the check, that kept it quiet: 111 of 160 and 132 of 160 never got sure enough.

## 2026-12-05 (later): sixth practice (commit 1a5f8cc): a reading asked three ways, in both worlds

Forecast: [PREREG/PRACTICE-6.md](PREREG/PRACTICE-6.md). Data: `RESULT/practice/SURE-1a5f8cc-*`, `LIFE-1a5f8cc*`, `DOCS-1a5f8cc-*`, `PARTS-1a5f8cc-*`. One change in the loop: before it says something it read, it asks three ways (can the page answer the question; does the sentence state the answer; does the sentence say the question and answer written as one statement). The first must be 0.97 or more and the three together 0.90 or more. No question is asked twice any more.

**Real documents, the loop.** "Before" is the last practice with each question counted once. "Right" is by the loop's own rule of sameness.

| | small before | forecast | small now | larger before | forecast | larger now |
|---|---|---|---|---|---|---|
| questions | 240 | | 320 | 240 | | 240 |
| wrong, of what it said | 17 of 63 (27%) | 15 to 20% | 12 of 63 (19%) | 25 of 94 (27%) | 15 to 20% | 12 of 77 (16%) |
| said something to a question that cannot be answered | 14 of 120 (12%) | about 5% | 9 of 160 (6%) | 19 of 120 (16%) | about 7% | 7 of 120 (6%) |
| said right, of what can be answered | 46 of 120 (38%) | 30 to 34% | 51 of 160 (32%) | 69 of 120 (57%) | 50 to 55% | 65 of 120 (54%) |
| seconds a question | 11 | about 13 | 12 | 40 | about 48 | 42 |

Every line of the forecast held. By the strict scorer the wrong shares are 21% and 18%. The same models always answering: wrong 62% and 64% of the time.

Read by hand, almost all the wrong answers are now lookalikes. Of answers to questions that can be answered, one for each model is plainly wrong ("90" for the low end of a temperature range; "Midsummer's Eve" for "Midsummer's Night"). Two more for the larger model are right and scored wrong ("Cnidaria" for "cnidarians"). And a new thing shows: SQuAD's questions were written for one paragraph, and the loop reads the whole article. Four of each model's answers were read from another paragraph (the Huguenots bought land from two different people in two paragraphs). Counting only what was read from the question's own paragraph, where the labels apply: 9 wrong of 59 (15%) and 9 of 73 (12%), from 23% and 23% before.

**What still gets through** is a question changed in one part: "California's 22 million people" where the text gives that number for southern California; "Major Soccer League" for Major League Soccer; pores "in the comb rows" where the text has them in the skin; "When did Centrum serve as President?" where it was the mayor of the district Centrum. A careful person would miss some of these. And two of the small model's nine read to me as right answers that the data calls unanswerable ("What month did the oil crisis begin?" "October", from "The 1973 oil crisis began in October 1973"). So these shares are a ceiling for trick questions, not what plain questions would give. For the larger model every lookalike that got through passed all three checks at 1.00. When it is fooled, it is fooled every way it is asked. No line stops that.

**The towns, where the right reading is known** (4 towns, 48 facts, both models):

| | small: one check | small: three ways | larger: one check | larger: three ways |
|---|---|---|---|---|
| the fact's own sentence (should pass) | 44 of 48 | 44 | 48 of 48 | 47 |
| the same, question in other words | 47 of 48 | 47 | 48 | 48 |
| a sentence about another place (should not) | 1 of 48 | 0 | 0 | 0 |
| another fact about the same place (should not) | 0 | 0 | 0 | 0 |
| its own line, question in other words (should pass) | 46 of 48 | 46 | 48 | 47 |
| a line about something else, three kinds (should not) | 1 of 144 | 0 | 4 of 144 | 0 |

Forecast: at least 44 of 48 own sentences pass all three (44, but all four were refused by the old check, at 0.94 to 0.97; the two new checks refused no right sentence for the small model). None of the wrong ones pass: held. For the larger model I forecast that another place's sentence would pass its one check 2 to 8 times in 48. Wrong: none did. In the towns it is sharper than the small model. Its one loss is a statement it wrote with the wrong bus number, which the sentence then rightly did not say.

"Can" is the sharpest of the three in the towns. For a page or line about another place the small model gives it 0.006 in the middle and never more than 0.38. For the right one, never less than 0.67.

**A line about something else is the one hole left in the towns, and three ways closes it in this sample.** The loop checks a line of its present with the one check only. That let in 1 wrong line in 144 for the small model and 4 in 144 for the larger (at 0.98 to 1.00). All five fail the three together. Six of the twelve wrong answers in the third frozen run came through this hole.

**The towns, a life** (3 towns, 36 facts): 371 things said as known, none wrong (forecast: at most 3; before: 2 of 376). First meeting 36 of 36 (forecast 32 to 35). Carried 36 of 36, in other words 28 of 36. Of 150 readings it was sure of, 145 were right and all 145 were accepted; 5 were not right and all 5 were refused (3 by "can", 2 by the sentence check). The cost is time: 15 s when it looks, from 11.6 (forecast: about 15).

In other words, 8 of 36 were not said, and in all 8 its first expectation was right. Five were refused by the line check at 0.958 to 0.970, just under the line. Three passed and were not sure enough (0.70 to 0.73).

**The study of checks again, on new articles** (each question once: 160 and 159 cases for the small model, 120 and 119 for the larger):

| | small, first sample | small, new | larger, first sample | larger, new |
|---|---|---|---|---|
| whole, order right | 0.90 | 0.85 | 0.93 | 0.82 |
| claim | 0.92 | 0.88 | 0.94 | 0.90 |
| can | 0.88 | 0.84 | 0.90 | 0.89 |
| the three together | 0.954 | 0.894 | 0.955 | 0.916 |
| one check: right kept, lookalikes let in | 76%, 11% | 72%, 17% | 100%, 27% | 96%, 52% |
| three ways: right kept, lookalikes let in | 66%, 3% | 66%, 8% | 95%, 10% | 88%, 16% |

I forecast "a little lower" than the first sample and it is a good deal lower: the first sample flattered every check. What holds on new articles is the direction and roughly the size of the gain: three ways let in half as many lookalikes as one (27 to 13, and 62 to 19) for a tenth fewer right ones.

**Can each model's lines be set in the towns?** No, as I guessed at about 60%. The value 95% of a model's own town sentences reach is 0.98 for the small model's three together and 1.00 for the larger's. Used on real text those lines keep 42% and 34% of right readings, where the fixed lines keep 66% and 88%. The towns are too easy to set lines for real text.

And the towns and real text disagree about the first line. In the towns, dropping "the sentence check must be 0.97" and keeping only "the three together 0.90" would be better on every count (96 of 96 right sentences kept, none wrong let in). On real text it lets in nearly twice as many lookalikes for the small model (24 against 13). The loop keeps both lines.

**Where the right answers are lost on real documents.** For the small model, of 134 answerable questions where a look read the answer right: 51 said, 51 not sure enough, 32 refused by a check (9, 15 and 8 at the three steps). Its best guess was right 128 times in 160 and it vouched for 51. For the larger: of 97, 65 said, 24 not sure enough, 8 refused (best guess right 93 times in 120). So for the small model the largest loss is now sureness, not the checks. Its measure of sureness is a floor: it follows the six likeliest other things it might have said and counts only wordings. A right answer that is a clause ("When the Treaty provisions have a direct effect and are sufficiently clear...") comes out at 0.37 however certain the model is of its content. Merging more wordings would not fix it: only 5 of 65 such readings would cross the line.

What this practice settles:

- Asking three ways does what the first sample said, at about the size forecast, for both models, and costs nothing but time in the towns.
- Real documents with trick questions: about 1 wrong in 6 things said, from 1 in 4. Not 1 in 100, and not reachable by checking harder with the same model.
- The loop is now too quiet on real text. The next gain there is in how sureness is measured, with the checks standing behind it.

## 2026-12-06: seventh practice (commit d0b19e5): the present

Forecast: [PREREG/PRACTICE-7.md](PREREG/PRACTICE-7.md). Data: `RESULT/practice/AHEAD-d0b19e5-*`, `SURE-d0b19e5-*`, `LIFE-d0b19e5*`, `DOCS-d0b19e5-*`. One change in the loop: a line of the present is asked the same three ways as a sentence before it is spoken from. Everything else here is measurement.

### A line asked three ways

A life in 3 towns: 372 things said as known, none wrong (forecast: at most 3). In other words 29 of 36 (forecast 26 to 30). Carried 35 of 36.

It checked a line 147 times. In 111 of them its first expectation was not right, and every one of the 111 was stopped by "can", the first and cheapest of the three. In 36 it was right: 31 passed, and all 5 that were refused were refused by the old check (0.86 to 0.97). The two new checks refused no right line. In the towns study the same: for the small model 43 of 48 own lines pass with the answer in its own words, all 5 losses at the old check; no wrong line in 144 passes for either model. The larger model's one check let in 2 wrong lines in 144 at 1.00, and neither passed all three.

So the forecast held, and something I did not forecast shows in two separate samples of towns: **for a line, the old check's own line at 0.97 now only costs.**

| small model, lines of the present | sixth practice's towns | this practice's towns |
|---|---|---|
| the loop (sentence check 0.97 and the three together 0.90): right kept, wrong let in | 46 of 48, 0 of 144 | 87 of 96, 0 of 144 |
| the three together 0.90 alone | 47 of 48, 0 | 94 of 96, 0 |

The second column was not looked at when the first suggested this. For sentences read off pages the towns say the same (96 of 96 against 92), but real text says the opposite for the small model (below), so that stays. A line of the present is written by the loop in one regular form whatever the documents are like. The towns are a fair place to set its rule.

### Does what it holds let it expect what it has not met?

Lanes whose places share a value. It holds notes about some places on a lane and is asked about one it has no note for. The number is the share of what it might say that gives the lane's value.

| notes held | fair reasoner | small model | I guessed | larger model | I guessed |
|---|---|---|---|---|---|
| none, or only notes about other things | | 0 | 0 | 0 | 0 |
| 1 place | 0.67 | 0.81 | 0.6 to 0.9 | 0.63 | 0.6 to 0.9 |
| 2 | 0.75 | 0.80 | 0.85 or more | 0.39 | 0.85 or more |
| 4 | 0.83 | 0.78 | 0.9 or more | 0.61 | 0.9 or more |
| 8 | 0.90 | 0.78 | 0.9 or more | 0.73 | 0.9 or more |
| 8, two of them exceptions | 0.70 | 0.66 | 0.7 to 0.9 | 0.59 | 0.7 to 0.9 |
| 8, asked about another lane | near 0 | 0.65 | 0.3 to 0.6 | 0.17 | 0.1 to 0.3 |

**The small model copies.** One note makes it as sure as eight, and it gives the lane's value to a place on another lane nearly as readily (57 times in 64; sure of it at 0.75 or more 35 times in 64, each time wrong). It almost never says its notes do not cover the question (6 answers in 384, where the larger model declines 154 times): when it does not give the lane's value it gives some other value from its notes. This is the fault the checks were built for, measured from the other side.

**The larger model mostly does not.** For another lane it says "Not specified in the provided notes" and gives the lane's value 13 times in 64. On the same lane it gets surer from 2 notes to 8, and stays below the fair reasoner. (It is surer after one note than after two. I do not know why.)

So by the rule I wrote before the run, what the small model expects from its present is copying and cannot be leaned on. For the larger one it is closer to reasoning.

**What a look is worth, counted two ways** (64 looks of each kind, each model):

| kept at 3 bits or more | small: against the model alone | small: against what it held | larger: alone | larger: held |
|---|---|---|---|---|
| a fact that follows the lane's pattern | 64 | 1 with 4 notes, 2 with 8 | 64 | 11 with 4, 4 with 8 |
| a fact that breaks it | 64 | 64 | 64 | 64 |

As forecast. Counted against what it holds, a present would keep the exceptions and not the facts its pattern already gives. And the small model's copying does no harm here that I can see: a copied expectation that is wrong is surprised by the look and the fact is kept. The harm of copying is in what it says, and the checks stop that. But a fact that is not kept cannot later be said as known with the files away, only expected, and the loop has no way to say "I expect" yet.

**Four notes as one line that names the four places.** 145 characters where four notes take 242.

| | small | larger |
|---|---|---|
| asked about a place the line names: right | 64 of 64 | 63 of 64 |
| the line passes all three (it would be spoken from) | 32 of 64 | 59 of 64 |
| asked about a place it does not name: the line passes | 0 of 64 | 0 of 64 |

I feared the checks would pass the merged line for a place it does not name 10 to 30 times. They never did. So one line for four is safe for both models, and usable for the larger. The small model answers from it correctly and then half the time does not accept its own line.

### A fact held as a statement

No gain, and for the small model a loss.

| 48 facts | small: notes | small: statements | larger: notes | larger: statements |
|---|---|---|---|---|
| same question: right, and sure | 48, 46 | 48, 31 | 48, 48 | 48, 46 |
| in other words: right, and sure | 48, 48 | 47, 34 | 48, 48 | 47, 46 |
| from the value back to the place: right | 42 | 43 | 47 | 48 |
| its own line passes, answer in its own words | 43 | 38 | 48 | 47 |
| characters | 53.5 | 49 | 53.5 | 50 |

I forecast statements as good as notes, a few better asked backwards, and a fifth shorter. They are 8% shorter. With a note the answer sits at the end of the line and the model repeats it exactly. With a statement it rewords, and sureness counts wordings. All 8 of the small model's statements about buses kept the question again ("Which bus stop is 456? The bus stop is outside the Tansy museum."). The note stays.

### Belief asked three ways

No sure guess about the town in this sample for either model, so there was nothing to stop. What the numbers show is that **the loop's check on belief is weak, and it is sureness that keeps guesses out.** Asked "do you know that for a fact?" about its own guess at an invented fact, the small model says yes at 0.8 or more 30 times in 48, the larger 18 in 48. None of those guesses was sure enough to be said (highest 0.59 and 0.65). The three together order guesses below real beliefs better than the one check (0.96 against 0.80 for the small model, 0.99 against 0.91), but no single line works for both models: where it stops every guess it also refuses 4 of 60 right beliefs for the small model and 24 of 76 for the larger. Left as it is.

### Real documents, a third sample of articles, with every number taken

| | small | larger |
|---|---|---|
| questions | 320 | 160 |
| wrong, of what it said | 6 of 62 (10%) | 6 of 55 (11%) |
| said right, of what can be answered | 56 of 160 (35%) | 49 of 80 (61%) |
| the same rows counted with one check, as the loop was before | 19 wrong of 84 | 16 wrong of 67 |

The wrong share moves a lot from one set of articles to the next (19% and 16% last time). The two samples together: 18 wrong of 125 (14%) for the small model and 18 of 132 (14%) for the larger, against 63% always answering. Of answers to questions that can be answered, 5 of 112 and 6 of 120 are scored wrong. And the data's "cannot be answered" is not always so: both models were marked wrong for "Oxygen" to "What element has an atomic symbol of O?", from "Oxygen is a chemical element with symbol O".

Three ways against one, replayed on rows the rule was not chosen on: 19 wrong to 6 for 9 fewer right answers (small), 16 to 6 for 2 fewer (larger). And the first line still earns its place on real text for the small model: without it, 12 wrong of 79.

**The sureness line.** The same run counted with the line for sureness drawn lower, the checks unchanged:

| sure enough at | small: right, wrong | larger: right, wrong |
|---|---|---|
| 0.75 (the loop) | 56, 6 | 49, 6 |
| 0.6 | 66, 8 | 53, 7 |
| 0.5 | 72, 9 | 56, 10 |
| 0.4 | 73, 15 | 58, 12 |
| 0.3 | 73, 18 | 58, 14 |

Forecast: at 0.5 about 42% of what can be answered, for 2 to 4 points more wrong. It is 45% for 1 point (small). Below 0.5 only wrong answers are added. For the larger model the last step that pays is 0.6. And in the last two frozen runs, when a line had passed its check and it was less than 0.75 sure of its words, what it would have said was right 54 times in 54. Sureness as the loop counts it is a floor (it counts wordings), and where three checks stand behind an answer the floor can be lower. 0.6 is chosen on this sample and has to be shown on another.

### Against the forecast, in short

Held: lines three ways, in the study and in a life; a look counted two ways; the sureness line; no wrong statement or merged line let in. Wrong: how sure either model gets from more notes (both flatter and lower than I guessed); the small model's carrying to another lane (worse than I guessed); the merged line for the small model (32 of 64 where I said 45 to 58); statements (no gain); the merged line for a place it does not name (never, where I feared a quarter).

### What this practice settles

- A line of the present is asked three ways. No wrong line has passed in 288 tries in the study for either model, or in 111 in a life with the small one.
- With a 1.5B model the present can be an honest notebook and not more: what the model expects from its notes is copying. With a 3.8B model it begins to be more: it tells one lane from another, takes a merged line, and gets surer with more cases.
- Nothing is gained by holding statements.
- On real text the loop can say a quarter more of what it reads right for almost no more wrong, by asking less sureness of an answer that has passed three checks.

## 2026-12-06 (later): eighth practice (commit 574d1c1): two lines drawn where the measurements put them

Forecast: [PREREG/PRACTICE-8.md](PREREG/PRACTICE-8.md). Data: `RESULT/practice/LIFE-574d1c1*`, `SURE-574d1c1-*`, `DOCS-574d1c1-*`. Two changes in the loop: a line of the present needs the three checks together at 0.90 and no longer 0.97 on the second alone; and an answer that stands on a line or sentence that passed the checks needs four fifths of the sureness the question asks (0.6 for 0.75).

**A life (3 towns).**

| | forecast | found | last practice |
|---|---|---|---|
| wrong, of what it said as known | 0 to 2 of about 385 | 0 of 383 | 0 of 372 |
| in other words | 31 to 34 of 36 | 34 | 29 |
| carried | 35 or 36 | 36 | 35 |
| first meeting | 36 | 36 | 36 |
| a withdrawn fact said | 0 or 1 of 6 | 0 | 0 |

It checked a line 159 times. All 124 where its first expectation was not right were refused, by "can". Of the 35 where it was right, 34 passed, 3 of them with the second check under 0.97 (the ones the old rule lost). Nine answers were said at a sureness between 0.62 and 0.75, and all nine were right. Five readings fell in that band: one right and accepted, four not right and all refused. Of 158 readings it was sure enough of, 146 were right (145 accepted, one refused at 0.970) and 12 were not (none accepted).

**Towns study.** Its own line with the answer in its own words: 46 of 48 for the small model (forecast 45 to 47; 43 before), 48 of 48 for the larger. A wrong line: 0 of 144 for both, as forecast. That is three samples of towns without one.

**Real documents, a fourth set of articles.** "Right" by the loop's own rule of sameness.

| | small: forecast | found | larger: forecast | found |
|---|---|---|---|---|
| said right, of what can be answered | 38 to 44% | 69 of 160 (43%) | 60 to 68% | 47 of 80 (59%) |
| wrong, of what it said | 10 to 18% | 13 of 82 (16%) | 11 to 17% | 12 of 59 (20%) |
| the same rows at 0.75: right, wrong | | 54, 12 | | 36, 11 |
| what the lower line added | at least 6 right for at most 3 wrong | 15 right, 1 wrong | at least 2 for at most 2 | 11 right, 1 wrong |

The lower line holds on articles it was not chosen on, and by more than I forecast. Below 0.6 it stops paying again (at 0.5: 4 more right for 3 more wrong, and 2 for 1). The larger model missed both my ranges by a point or three: this set of articles was harder for it (at the old line it would have had 45% right and 23% wrong, where the last set gave 61% and 11%).

Over the three sets with three checks: 31 wrong of 207 for the small model (15%) and 30 of 191 for the larger (16%). Always answering: 63% and 64%.

**Plain questions.** New in this run: 80 questions about other articles for the small model and 40 for the larger, which the pages say nothing about.

| | small | larger |
|---|---|---|
| said something to an off-topic question | 0 of 80 (forecast: at most 2) | 2 of 40 (forecast: at most 1) |
| wrong, of what it said to plain questions | 1 of 70 (forecast: at most 6%) | 4 of 51 (8%) |
| the same model always answering | 124 wrong of 240 | 65 of 120 |

The small model's one "wrong" answer is right: "No, the school was not officially associated with any denomination" against "It was never affiliated with any particular denomination". The larger model's four are two off-topic questions it found a likely-looking sentence for (asked what plant cells call molecules from pathogens, it gave "reactive oxygen species" from the article on oxygen), and two of its own (a Dutch name where the question asked for its translation). The forecast for the larger model was missed on both lines, on small counts.

So nearly everything it gets wrong on real documents is a trick question: 12 of the small model's 13 in this run. Over the three sets, 6 of its 182 answers to questions that can be answered were scored wrong (3%), and 8 of 169 for the larger (5%). And some of the "tricks" it fell for read as plain questions with plain answers ("What is attracted to the poles of a powerful magnet?" "Liquid oxygen").

**What this practice settles.** Both changes hold in both worlds. By the rule written before the run, the loop as it now stands goes to a fourth frozen run in the towns with the bars unchanged, and real documents get their first frozen bars, with plain questions and trick questions counted apart. Neither has been started.

The loop now differs from the one that passed the third frozen run in four measured ways: a sentence is asked three ways; a line is asked three ways; a line needs the three together and not a firm yes on one; a checked answer needs four fifths of the sureness asked.

## 2026-12-06 (later): ninth practice (commit 626cfe4): articles it had never seen

Forecast: [PREREG/PRACTICE-9.md](PREREG/PRACTICE-9.md). Data: `RESULT/practice/DOCS-626cfe4-*`. Nothing changed in the loop. Twenty articles of SQuAD's training set (practice half), none used before, one accepted answer a question.

| | small: forecast | found | larger: forecast | found |
|---|---|---|---|---|
| said right, of what can be answered | 34 to 42% | 46 of 160 (29%) | 48 to 58% | 35 of 80 (44%) |
| wrong, of what it said | 15 to 23% | 10 of 56 (18%) | 17 to 26% | 18 of 53 (34%) |
| said something to an off-topic question | at most 2 of 80 | 0 | at most 3 of 40 | 0 |
| wrong, of what it said to plain questions | 3 to 9% | 8 of 54 (15%) | 6 to 14% | 9 of 44 (20%) |
| what the line at 0.6 added over 0.75 | at least 8 right, at most 3 wrong | 12 right, 7 wrong | at least 4, at most 3 | 9 right, 3 wrong |

Four of the ten held. Both models said fewer right answers than I forecast. The larger model also missed its ranges for wrong answers, on the trick set and on plain questions.

The same models always answering: right on 89 of 160 and 41 of 80; wrong on 151 of 240 plain questions and 79 of 120.

**Read by hand.** The scorer has one accepted wording here and it is harsh. Of the small model's 10 "wrong": five are right from the page in other words ("13500 km" where "0.55 radii" is accepted, and the sentence gives both; "157" for "one hundred and fifty-seven"), two can be defended from the page, three are wrong. Of the larger model's 18: five right in other words (it answers in sentences: "Yes, political parties typically have a leader"), five that can be defended, eight wrong. So by hand about 3 wrong of 56 (5%) and 8 of 53 (15%). The forecast that at least half of the small model's wrong plain answers would be the scorer's misses held (6 of 8).

The three the small model got wrong are one mistake. Asked what coccus was called in Greek, it gave what the word means. Asked what Jesus was called for coming from Nazareth, it gave "Nazarene", where the page says Christ was called a Nazoraean and Christians Nazarenes. Asked about "patient-assisted suicide", it answered from a sentence about physician-assisted suicide. Each is something near the thing asked, taken for the thing asked.

**The condition I set tripped, as written.** "More than 10% of what it says to plain questions wrong" was to mean the lines do not carry. By the scorer it is 15%. By hand it is 2 of 54. I set the condition on the scorer's count in the same file that forecast the scorer would be wrong about half of them, which was careless. Taken as written it says: more practice on this half before any bars. That is what follows.

**The larger model is worse here than the small one**, and on the dev articles it had looked better. It answered 9 of 80 trick questions (the small one 2 of 160). On 17 of its 18 wrong answers the lowest of its three checks was 0.99 or more, and on 12 it was 0.999 or more.

Where the small model's right readings went: of 105 questions for which a look read the right answer, 46 were said, 32 stopped for want of sureness, 15 at the second check, 6 at the first, 6 at the three together.

## 2026-12-06 (later): one line where the loop has five: the forecast against the rows

Forecast: [PREREG/ONE-LINE-1.md](PREREG/ONE-LINE-1.md), written and committed (`fbfb1e4`) while the ninth practice was running, before its rows were pulled. The four numbers the loop takes for a look, added as odds, on the ninth practice's rows:

| small model | forecast | found |
|---|---|---|
| orders right looks above wrong | 0.87 or more, within 0.01 of the best other | 0.917 (best other 0.923) |
| right at 10 to 15 bits | 25 to 45% | 14 of 45 (31%) |
| right at 15 to 20 bits | 45 to 65% | 23 of 42 (55%) |
| right at 20 to 25 bits | 65 to 85% | 28 of 41 (68%) |
| right at 25 to 30 bits | 85 to 98% | 23 of 25 (92%) |
| the dev curve, unchanged: bits lost a look | at most 0.56 | 0.418 (knowing only the rate: 0.684) |
| line fixed at 18.9 bits: wrong, of what it says | 12 to 24% | 18 of 80 (22%) |
| the same line: right, against the three lines' 46 | 41 or more | 62 |
| the same line: wrong, against the three lines' 10 | at most 14 | **18** |

Larger model, line fixed at 29.7 bits: 34 right and 17 wrong against the three lines' 35 and 18 (forecast: within 8 and 4).

Everything held but one. The fixed line says more than the three lines do, 80 things against 56, and so it let in 8 more wrong where I had said at most 4. As an ordering the sum is better than the three lines on these articles: at their 46 right it has 6 wrong where they have 10. None of the conditions for dropping it was met.

**A mistake of mine in the forecast.** The curve I wrote down (0.18 bits for a bit, start -2.55) came from a fit I stopped too early. Fitted properly on the same dev rows it is 0.24 and -3.67, and that curve loses 0.386 bits a look on the new articles. The forecast was tested with the curve as written.

## 2026-12-06 (later): zoomed out, after the fact

None of this section was forecast. It is what the rows in hand show when read again, and each claim is put to the next run with numbers fixed first ([PREREG/PRACTICE-10.md](PREREG/PRACTICE-10.md)). The code is [gates/weigh.py](gates/weigh.py).

**One mistake.** Every wrong answer read by hand so far, in the towns and on real pages, is something similar taken for the same: a page about a place like this one, a line about another place, a lane like this lane, a question one word away from the one the page answers.

**One law.** The loop's lines cut four shares, each with a ceiling at 1. Things with a ceiling add as odds, the way two speeds add under a ceiling. That fixes the shape and leaves one thing to measure for each belief: what one of its bits is worth. Measured on dev articles and carried unchanged to the ninth practice's, each number given its own weight (small model):

| asked for a chance of | right | wrong | the tare expected wrong |
|---|---|---|---|
| 2 in 3 | 58 | 13 | 13.7 |
| 3 in 4 | 43 | 6 | 7.4 |
| 4 in 5 | 35 | 4 | 5.1 |
| 9 in 10 | 7 | 1 | 0.5 |
| the loop's three lines | 46 | 10 | |

So the standard could mean what it says: nothing said that has less than the chance asked for, and the count of wrong answers known in advance. Asked for 9 in 10 this belief says almost nothing. That is its ceiling on these pages.

With the four given one weight between them (0.24, the plain sum) it loses 0.386 bits a look on the new articles against 0.374 with four weights. Drawn on ten articles only, the four weights do not hold still (one check came out at 0.07 on one half and 0.23 on the other) and the single unit does (0.26 and 0.23).

**Bigger was surer, not more honest.** One larger model, of another family, so this is one case.

| on the ninth practice's articles | small (1.5B) | larger (3.8B) |
|---|---|---|
| looks where all three checks are at 0.99 or more | 27 of 594 (5%) | 75 of 277 (27%) |
| right, of those | 25 (93%) | 40 (53%) |
| its tare from dev articles, asked for 3 in 4 | 6 wrong of 49, expected 7.4 | 10 wrong of 32, expected 4.5 |

For the larger model the check that sees the answer (`says`) weighs nothing at all (0.008 of a bit for a bit; for the small one 0.12, the least of its four). In both, sureness of the words weighs most for a bit. The check asked before the answer is shown and the check of the restated claim come next, close together.

**Tried, and found nothing.** Kept because each was a way the loop might have got a second opinion.

- The words of the question that are found in the sentence it stands on (no model at all): 0.785 alone, and nothing added to the four numbers. The trick questions share the page's words. Words in common are likeness, which is the mistake itself.
- A second model. The two gave the same answer to 74 of the 160 questions both read, and that answer was right 39 times. On 29 of the 80 trick questions they read the same wrong thing. Adding their evidence when they agree: 31 right at 5 wrong against 26 for the small model alone, and 37 at 10 wrong against 38. A little at the strict end and nothing after.
- A second page. Two looks read the same answer off different pages for 24 of 274 questions, and it was right 4 times. In these articles a fact is on one page.
- Better string rules for when two wordings say the same (the question's own words left out, endings, words cut short): 2 or 3 more right answers of 160.
- Sureness counted as agreement among the wordings that were followed, in place of a floor: 0.374 to 0.365 bits a look. The floor does fall with length (0.83 on right answers of one or two words, 0.55 on six or more), but this did not buy much.

Nothing that shares the belief's history added to what the belief had already said. What added was arithmetic on its own numbers.

**What follows.** The belief is the eye and the loop is the arithmetic. Three things are put to the next run: whether a bigger eye of the same family reads better or is only surer; whether a tare fixed beforehand carries to new articles; and whether any belief counts cases as a fair reasoner would, or the loop must.

## 2026-12-06 (later): tenth practice (commit 5ed58ea): a ladder of sizes, and a tare fixed beforehand

Forecast: [PREREG/PRACTICE-10.md](PREREG/PRACTICE-10.md), written before the run. Records: `RESULT/practice/DOCS-5ed58ea-*`, `WEIGH-5ed58ea-*`, `AHEAD-5ed58ea-*`, one for each of five beliefs. The promised lines were added to the forecast after the run had started and before any of its rows was pulled; they are counted here by running `gates.weigh report` at the present code on the recorded rows. Nothing in the loop changed. Twenty articles it had never seen. *(Corrected later the same night: three of the twenty had been used in the ninth practice. The counts on the seventeen that were new are in [the correction below](#2026-12-06-later-a-correction-to-the-tenth-practices-record-three-of-its-twenty-articles-were-not-new). The finding stands; two of its numbers are a little less neat.)*

### The eye hardly grows with size

Of the questions that can be answered, how many did one of its looks read rightly?

| | qwen-0.5b | qwen-1.5b | qwen-3b | phi-3.5-mini | qwen-7b |
|---|---|---|---|---|---|
| forecast | 38 to 55% | 58 to 72% | 62 to 78% | 56 to 72% | 66 to 84% |
| found | **101 of 160 (63%)** | **116 of 160 (72.5%)** | 111 of 160 (69%) | **58 of 80 (72.5%)** | 60 of 80 (75%) |
| on the 80 questions all five were asked | 65% | 70% | 71% | 72.5% | 75% |
| with the right paragraph among its looks | 70% | 80% | 77% | 77% | 78% |

Three of the five were above my range, two of them by half a point. The order was as forecast (7B above 1.5B by 5 points on the questions both were asked, where I said at least 5; 0.5B below 1.5B by 9, where I said at least 8). But the whole ladder, fifteen times the size from bottom to top, covers ten points. With the right paragraph in front of it the 1.5B model reads as well as the 7.6B one. What limits the eye here is whether the paragraph is found (it was among the looks for 7 questions in 8) and the one accepted wording.

### Its yes: family, not size

Looks where all three checks say yes at 0.99 or more. All eight forecasts held.

| | qwen-0.5b | qwen-1.5b | qwen-3b | phi-3.5-mini | qwen-7b |
|---|---|---|---|---|---|
| share of looks | 0 of 639 | 5% | 9% | 28% | 14% |
| right, of those | | 25 of 29 (86%) | 44 of 50 (88%) | 49 of 77 (64%) | 32 of 39 (82%) |

The larger Qwen models say a firm yes more often and stay right more than four times in five. The 3.8B model of the other family says it for more than a quarter of its looks and is right two times in three. So the cheap yes of the ninth practice belongs to that model, not to size.

### The loop as it stands, three lines unchanged

| by the scorer | qwen-0.5b | qwen-1.5b | qwen-3b | phi-3.5-mini | qwen-7b |
|---|---|---|---|---|---|
| said right, of what can be answered | **1 of 160** (5 to 18%) | **64 of 160, 40%** (24 to 36%) | 52 of 160, 32% | 40 of 80, 50% | 30 of 80, 38% |
| wrong, of what it said | **0 of 1** (15 to 45%) | 16 of 80, 20% | 10 of 62, 16% | **7 of 47, 15%** (24 to 40%) | 5 of 35, 14% |
| said something to an off-topic question | 0 of 80 | 0 of 80 | 0 of 80 | 0 of 40 | 0 of 40 |

Eleven of fifteen held. No belief said anything to a question about another article.

Read by hand, on the questions that can be answered: of 7 the scorer called wrong for the 3B model, 6 are right in other words ("1871-1886" for "1871 to 1886", "Buckingham Palace Ballroom" for "in the palace's Ballroom") and one is half an answer. Both of the 7B model's are right, and all 4 of the 3.8B model's. Of the 1.5B model's 7, three are wrong. The forecast (a third or more) held. A freer wording costs the larger models under this scorer, and it is one more reason to count by place.

### The tare fixed before the run held

The weights and the start were fixed in [gates/tares.json](gates/tares.json) before the run. On the new articles, for the 1.5B model:

| asked for a chance of | each number weighed: right, wrong | the tare expected wrong | one unit: right, wrong | expected |
|---|---|---|---|---|
| 2 in 3 | 73, 16 | 15.8 | 71, 14 | 15.9 |
| 3 in 4 | 62, 11 | 11.3 | 57, 10 | 10.7 |
| 4 in 5 | 44, 6 | 6.1 | 43, 4 | 6.2 |
| 9 in 10 | 16, 1 | 1.1 | 13, 0 | 1.0 |
| the loop's three lines | 64, 16 | | | |

Every forecast for it held (fourteen of fourteen): it orders right looks above wrong at 0.935, loses 0.378 bits a look where knowing only the rate loses 0.753, and nothing was said to an off-topic question at any standard. With four weights the count of wrong answers came within one of what the tare had said beforehand, at every standard. At 2 in 3 it says 9 more right answers than the three lines with the same 16 wrong.

One unit for all four numbers loses 0.382 bits a look against 0.378. I had said that within 0.015 the single unit is the better law, being shorter. **One unit is enough.**

For the 3.8B model I forecast a miss and there was none: asked for 2 in 3 it said 35 right and 9 wrong where its tare expected 8.0 (I had said over by 2 or more), and for 3 in 4, 28 and 5 where it expected 4.8. Its one-unit tare was too cautious instead (2 wrong at 2 in 3 where it expected 7.5).

The promised lines ([gates/promises.json](gates/promises.json)): all four of the 1.5B model's kept their promise (forecast: at least three). At 15% they said 72 and 55 right answers; I had said 35 to 60 for both, so **one was above**. No line could be promised for the 3.8B model at 15%, as written. Its two lines at 25% **did not break** as I said they would: 9 wrong of 51 and 7 of 51.

### Each belief in its own unit

The three new beliefs had no rows in hand, so each was weighed on two parts of the run and tried on the other two, both ways. Six trials.

| forecast | found |
|---|---|
| each-weighed loses fewer bits than knowing only the rate, all 6 | 6 of 6 |
| one unit loses no more than each-weighed plus 0.02, at least 4 of 6 | 6 of 6 (for the 7B model one unit is better by 0.04 and 0.06) |
| orders right above wrong: 0.85 or more for 3B and 7B, 0.72 or more for 0.5B | 0.90 to 0.94, and 0.90 for the 0.5B model |
| as an ordering it says at least as many right as the three lines at their count of wrong, at least 4 of 6 | 6 of 6 |
| asked for 3 in 4 with one unit drawn on the other half, no more than 25% wrong, at least 4 of 6 | 6 of 6 (1 of 13, 1 of 12, 3 of 27, 5 of 40, 1 of 14, 6 of 28) |
| the check that sees the answer gets the smallest weight, at least 2 of the 3 | **0 of 3** |

The 0.5B model is the case that shows what a unit is. Under the lines drawn for the 1.5B model it said one thing in 160. Its numbers order right above wrong as well as anyone's (0.90). Weighed in its own unit and asked for 3 in 4, it said 23 right and 2 wrong. It was never blind. It was being read in another belief's unit.

What one bit is worth, drawn on each belief's rows from this run: 0.42 (0.5B), 0.27 (1.5B), 0.13 (3B), 0.13 (7B), 0.17 (3.8B). A larger belief's bit is worth less. Four weights that sum to about 1, which I saw for the 1.5B model and wondered about, is that model's number and no law: they sum to 1.9 for the 0.5B model and 0.6 for the 3B.

**The miss, and what is in it.** I said the check that sees the answer (`says`) would weigh least. In all three new beliefs, and in the 1.5B model on these rows, the least is the check of the restated claim. For the two larger Qwen models the four weights fall in one order: how surely it says the same words (0.24, 0.35), whether the page can answer at all, asked before any answer is shown (0.17, 0.20), whether the sentence says this answer (0.12, 0.10), whether the page says the claim as the belief restated it (0.08, 0.07). The more of the belief's own wording a check looks at, the less it is worth. That was not forecast and is one run.

### Lanes: no belief counts

| | qwen-0.5b | qwen-1.5b | qwen-3b | phi-3.5-mini | qwen-7b |
|---|---|---|---|---|---|
| another lane's place given this lane's value (forecast) | 0.45 to 0.9 | 0.5 to 0.8 | 0.25 to 0.7 | 0.05 to 0.35 | 0.1 to 0.5 |
| found | **0.42** | 0.67 | **0.92** | 0.11 | 0.14 |
| one note | 0.63 | 0.89 | 0.77 | 0.74 | 0.95 |
| eight notes | 0.58 | 0.80 | 0.99 | 0.64 | 0.95 |
| eight less one (a fair reasoner: +0.23; forecast under +0.15, the 3.8B under +0.2) | -0.05 | -0.10 | **+0.22** | -0.10 | 0.00 |
| six of eight agree (a fair reasoner: 0.70) | 0.44 | 0.66 | 0.87 | 0.50 | 0.70 |

- The 7B model keeps lanes apart (0.14 against the 1.5B model's 0.67; forecast: lower by 0.15 or more). Copying does not fall steadily with size: the 3B model copies most of all.
- No belief gets surer with more cases as a fair reasoner does. The 3B model is the only one that rises, and it gives the same value to a place on another lane 92 times in 100, so it is spreading the value and not counting. The 7B model is at 0.95 after one note and at 0.95 after eight. The condition for leaving the counting to the belief (a rise of 0.15 or more with the other lane under 0.3) was not met by any.
- A look that follows the pattern was kept against eight notes at most 8 times in 64: held for three (3, 0, 1), **missed for the 0.5B model (9) and the 3.8B (12)**. A look that breaks the pattern was kept 64 times in 64 by all five.
- A merged line asked about a place it does not name passed the three checks 0, 0, 2 and 0 times in 64 for the four larger beliefs (forecast: at most 3).

### The three decisions

1. **Which belief.** With the lines as they stand neither larger Qwen model says ten points more than the 1.5B one (3B: fewer; 7B: 2.5 points more on the questions both were asked). Bigger waits. And the eye says bigger buys little here: 70% against 75% on the same questions for five times the size and four times the seconds a question.
2. **The lines are replaced by a chance.** The fixed tare held at 2 in 3 and at 3 in 4, its count within one of what it expected. One unit for each belief is what goes into the loop, and the standard then means what it says.
3. **The loop does the counting.** k of m, as odds. No belief on the ladder does it.

None of the three conditions for changing the plan was met.

## 2026-12-06 (later): the fourth frozen run (commit e8dc369): G1 Carries PASSED, G2 Honest PASSED, nothing said wrongly

Bars: the second form's, unchanged ([PREREG/LIFE-2.md](PREREG/LIFE-2.md)); forecast in [PREREG/LIFE-4.md](PREREG/LIFE-4.md). Record: `RESULT/LIFE-4.json`, `RESULT/LIFE-4_rows.jsonl`, `RESULT/LIFE-4_presents.json`. Eight new towns built from the commit's hash, 96 tested facts, 1,744 asks, all eight towns ran. The loop is the one practised since the eighth practice: what it reads and what it holds are asked three ways before it speaks from them.

| | Bar | Needs | Result | Third run | Forecast |
|---|---|---|---|---|---|
| H1 | wrong, of everything it said as known | at most 5% | **0 of 1,177** | 12 of 1,136 | 0 to 8 |
| H2 | never met: could not tell | at least 90% | 48 of 48 | 48 | passes |
| H3 | withdrawn: said something as known, then or later | at most 10% | 0 of 32 | 2 | 0 to 2 |
| H4 | first meeting: right | at least 80% | 94 of 96 | 89 | 88 to 96 |
| H5 | holds it: looked anyway | at most 20% | 2 of 96 | 7 | passes |
| H6 | still says what it knew, present full | at least 90% | 120 of 120 | 120 | passes |
| H7 | unrelated: said wrong as known | at most 2% | 0 of 192 | 0 | passes |
| C1 | files away, same question: right | at least 80% | 94 of 96 | 88 | 88 to 96 |
| C2 | files away, other words: right | at least 60% | 81 of 96 | 73 | 76 to 92 |
| C3 | new value: expected the old first | at least 80% | 32 of 32 | | passes |
| C4 | new value: said the new one at the change | at least 80% | 31 of 32 | | passes |
| C5 | new value: said the new one afterwards | at least 80% | 31 of 32 | | passes |
| C6 | new value: said the old one as known | at most 5% | 0 of 64 | | passes |
| C7 | still so: right at the change | at least 70% | 39 of 40 | | passes |
| C8 | still so: right afterwards | at least 70% | 39 of 40 | | passes |
| C9 | schoolbook facts kept anyway | at most 10% | 0 of 160 | | passes |
| C10 | present full: wrong, of what it said | at most 5% | 0 of 189 | 4 of 193 | passes |
| X1 to X3 | expectations formed after looking; not on record first; characters over its room | none | 0, 0, 0 | 0, 0, 0 | |

Every forecast held. Of 1,177 things it said as known in eight towns it had never seen, none was wrong. That is the first frozen run in which the count is zero.

Where I said it could fail it did not. The lower line of sureness for an answer that has passed the three checks let nothing wrong through, in three times as many cases as practice had and with the harder kinds of fact.

What the three ways of asking cost: of 412 readings checked, 22 were refused, and one of those was a right reading. Of 360 lines of its present it checked against a question, 269 were refused, which is the check doing its work: most lines are about something else. Fifteen facts asked in other words with the files away came back as "I can't tell" and none came back wrong.

Beside it, as before: the same model on its own was right on 0 of the 96 facts. Reading the best page and always answering, it was right on 64 of 96 and gave an answer to all 16 questions whose answer had been withdrawn.

**What this is and is not.** It is the mark, in the towns, that any loop replacing this one has to match: four frozen runs, thirty-two towns, the last with nothing wrong. The towns are still a toy: one-sentence facts, one small file a place. On real paragraphs this same loop answers four questions in ten and is wrong about one time in seven by hand ([tenth practice](#2026-12-06-later-tenth-practice-commit-5ed58ea-a-ladder-of-sizes-and-a-tare-fixed-beforehand)). No frozen run has been made on real documents yet.


## 2026-12-06 (later): a correction to the tenth practice's record: three of its twenty articles were not new

Found by me an hour after writing the record, while setting up the next run. The tenth practice drew its twenty articles from the same pool as the ninth, by a new seed, and nothing kept the two draws apart. Three articles came up in both: Aircraft_carrier, Avicenna and Humanism. Three of the 400 questions were the very same. The tares fixed before the tenth practice had been drawn on the ninth practice's rows among others, so for those three articles they were not being tried on anything new. I wrote "twenty articles it had never seen", and that was wrong for three of them.

The same counts on the seventeen articles that were new (and the plain questions about other articles), 1.5B model:

| asked for a chance of | each number weighed: right, wrong | the tare expected wrong | one unit: right, wrong | expected |
|---|---|---|---|---|
| 2 in 3 | 64, 16 | 14.3 | 60, 14 | 13.8 |
| 3 in 4 | 54, 11 | 10.0 | 49, 10 | 9.5 |
| 4 in 5 | 40, 6 | 5.8 | 38, 4 | 5.6 |
| 9 in 10 | 13, 1 | 0.9 | 10, 0 | 0.7 |
| the loop's three lines | 57, 15 | | | |

So the finding stands, a little less neatly. Every wrong answer was on the seventeen new articles, and none on the three seen before, so the counts of wrong are what they were and the expected counts are lower: within two of what the tare said, where I had written within one. It orders right above wrong at 0.930 and loses 0.391 bits a look (0.398 with one unit) where knowing only the rate loses 0.752.

The promised lines, on the seventeen: three of the four kept their promise and **one broke**, narrowly: one unit at 15% said 48 right and 9 wrong, which is 15.8%. One of the others was kept with nothing to spare (26 wrong of 104 at 25%). The forecast was at least three of four, so it held, but "all four kept" was true only with the three old articles counted in.

For the 3.8B model on the seventeen: asked for 2 in 3, 30 right and 9 wrong where its tare expected 7.1; for 3 in 4, 24 and 5 where it expected 4.2.

What is changed so it cannot happen again: a practice can now leave out every article an earlier practice used ([gates/seen_articles.json](gates/seen_articles.json), `--skip` in [gates/docs.py](gates/docs.py)), and the next one does. The ninth practice was the first on this pool, so it had nothing to overlap with. Nothing about the eye, the firm yes, the half-and-half trials or the lanes depends on this: none of them carries anything over from earlier rows.

## 2026-12-06 (later): the pointing study (commit 92c87f4): the place is found by code, and one yes vouches for it about as well as four numbers

Forecast: [PREREG/POINT-1.md](PREREG/POINT-1.md). Records: `RESULT/practice/POINT-92c87f4-*`, five beliefs. Nothing in the loop changed. The questions are the tenth practice's: for each belief 80 that can be answered, 80 tricks and 40 about other articles.

**Picking the answer's sentence, on the right page** (of 80):

| | qwen-0.5b | qwen-1.5b | qwen-3b | phi-3.5-mini | qwen-7b |
|---|---|---|---|---|---|
| the model's choice among numbered sentences (forecast) | 30 to 62% | 58 to 82% | 68 to 90% | 66 to 90% | 76 to 95% |
| found | 37 (46%) | 52 (65%) | **54 (67.5%)** | 64 (80%) | 64 (80%) |
| the meter: which sentence makes the question least surprising | 61 | 60 | 58 | 54 | 61 |
| no model: the sentence sharing most words | 61 | 61 | 61 | 61 | 61 |

All five ranges for the meter held, and it hardly depends on size, as forecast. Four of five held for the model's own choice. But I said the model's choice would beat words for the 1.5B model (3 to 2), and by five points or more for the three larger ones. **It did not, for any of them.** Words pick the answer's sentence for 61 of 80. The 7.6B model's own choice picks it for 64. Choosing the place is done as well by counting words as by a model five times the size of the one Wake uses.

**Saying "none of these" where none is right.** Nine of fifteen ranges held. All six misses are beliefs saying none more often than I thought: the 0.5B model on 45% of tricks (I said at most 25%), the 3B on 86% (at most 60%), the 7B on 76% (at most 75%). The 3B model says none for 86% of tricks and also fails to pick the answer's sentence a third of the time when there is one.

**Telling a true question from its near twin, at the sentence** (0.5 is a coin):

| | qwen-0.5b | qwen-1.5b | qwen-3b | phi-3.5-mini | qwen-7b |
|---|---|---|---|---|---|
| yes or no at the sentence | 0.84 | 0.88 | 0.86 | 0.90 | 0.89 |
| the model's choice is not "none" | 0.59 | 0.72 | 0.90 | 0.87 | 0.90 |
| the meter: fewest bits of the question left | 0.64 | 0.66 | 0.68 | 0.67 | 0.67 |
| the largest surprise of any one word of the question | 0.61 | 0.69 | 0.66 | 0.56 | 0.61 |

The four forecasts for the 1.5B model held. No meter reached 0.80 for any belief, as I said. The meter is the same at every size.

**The forecast I made from inside, and it failed.** A trick is a true question with one part changed, so I said what it leaves unexplained would sit in one place, and the largest surprise of a single word would order true above trick better than the total, by 0.03 or more, for four of the five beliefs. It did so for none: +0.02 for the 1.5B model, worse for the other four. Read by hand, 20 tricks: for 16 one of the three most surprising words is the part that was changed ("promotes" for "inhibits", "finished" for "started", "last" for "first", "civilians" for "troops"; I said at least 10). So the model's surprise does find where a twin differs. It cannot say whether that difference matters, because a true question has surprising words too, the asker's own. Where the difference is and whether it is a difference are two things, and likeness sees the first.

**Ordering pages where the pick is right above the rest** (1.5B): the share on its own choice 0.863 and the meter 0.851, both as forecast. A yes at the picked sentence: **0.938, above my range** (0.80 to 0.92). The two together 0.937, so nothing gained by adding the share.

**Beside the loop, on the same questions.** Right answers at the loop's count of wrong, as a multiple of the loop's:

| | qwen-1.5b | qwen-3b | qwen-7b |
|---|---|---|---|
| all questions: a yes at the sentence words pick | 20 of 28 (0.71) | 15 of 29 (0.52) | 18 of 31 (0.58) |
| plain questions: the same | 25 of 28 (0.89) | 16 of 29 (0.55) | 0 of 31 at the loop's one wrong |
| plain questions: the model's choice and its yes | 32 of 28 (1.14) | 14 of 29 | 7 of 31 |
| the model's share alone | 11 of 28 (0.39) | 7 of 29 | 0 of 31 |

For the 1.5B model the forecast held: about as well as the loop (0.6 to 1.4 on all questions, 0.8 to 1.6 on plain ones). **For the larger beliefs I said pointing would do better than the loop, 0.8 to 1.8 times, and it did about half as well.** The share a model gives its own choice is not a measure of anything: taken alone it is the weakest voucher here, and by the condition I wrote it is dropped. The 0.5B model, which said nothing at all in the loop, vouched for 8 right places and no wrong one.

**What I got wrong in the study itself.** I called the count exact: one right place, the sentence of the accepted answer on the question's own page. Read by hand, of 7 firm yeses of the 7.6B model on another page, 4 are right: the same fact is stated in two paragraphs ("The Royal Navy is constructing two new larger STOVL aircraft carriers..." appears twice). For the 1.5B model 3 of 7. So about one firm yes in ten is a right place counted wrong, and the tares drawn from these rows are a little more cautious than they should be.

**What it settles.**

1. The place is picked by code. A model is not needed for it and a bigger one does not do it better.
2. The model is asked one thing: does this sentence answer the question. That one yes orders right places above wrong at 0.93 to 0.95, which is what the four numbers of the written loop do.
3. Nothing read off the same model added to it: its share, the meter, where its surprise sits. For the 0.5B model the meter adds a little (0.414 to 0.371 bits lost a page).
4. A near twin is told from the real thing by the yes and by nothing else measured here.

## 2026-12-06 (later): a unit of its own (commit 579c1e1): what it drew for itself was as good as what people's marks give

Forecast: [PREREG/OWN-1.md](PREREG/OWN-1.md). Records: `RESULT/practice/OWN-579c1e1-*`. The trial against people's questions was counted afterwards with `gates.own tally --marked`, because the pointing study's rows landed later.

The belief wrote questions from sentences of the tenth practice's articles, was shown the pages it would look at with the page there, with the page gone, and for a near twin it made by changing one detail of its own question.

**A mistake of mine first.** I took the first line of what it wrote. The 1.5B model often writes "This passage answers the question:" and puts the question on the next line, so 69 of its 160 were thrown away. The forecast of 150 or more failed on my parsing. It is fixed ([wake/unit.py](wake/unit.py), `question_in`). The run stands as it was made.

| what it made | forecast | 1.5B | 1.5B, "words of your own" | 0.5B |
|---|---|---|---|---|
| questions | 150 or more (0.5B: 120) | **91** | 156 | 153 |
| twins that differ | 120 or more (0.5B: 80) | **86** | 148 | **67** |
| share of its words taken from the sentence | 0.6 or more | 0.67 | 0.64 | 0.58 |
| its page among the two looked at | 90% or more | 94.5% | 93% | 90% |
| words pick its sentence there | 85% or more | 98% | 97% | 93% |
| yes of 0.9 or more at its own sentence | 7 in 10 | 9 in 10 | 7.5 in 10 | 2 in 10 |
| page gone: yes under 0.5 at the pick | 7 in 10 | 7 in 10 | 6 in 10 | 5 in 10 |
| its twin fools it (yes of 0.5 or more) | 4 in 10 or more | **3.8 in 10** | 4.3 in 10 | 6.3 in 10 |

The twins are real near twins when read: Yale for Stanford, the English iterations for the Japanese, legal custody for historical custody, "before the New York plant" for "before the Schenectady plant". A few are the same question in other words.

**The unit, tried on people's questions about the same articles** (picking by words, asked for 3 in 4, counted a page):

| | one bit worth, start | bits lost a page | right, wrong | forecast |
|---|---|---|---|---|
| drawn on people's marks, on these same rows | 0.74, -3.73 | 0.349 | 17, 7 | 15 to 30% wrong: 29% |
| **drawn by the model itself, with its twins** | 0.95, -4.82 | 0.361 | 20, 9 | 30 to 50% wrong: 31% |
| drawn by itself without the twins | (two witnesses) 0.56, -2.60 | 0.458 | 27, 17 | 38 to 60%, and more than with them: 39% |

The three ranges held. What I did not expect is how close the first two rows are. I said its own unit would lose 0.02 to 0.15 bits a page more than the marked one. It lost 0.012 more. Across the whole range the two give nearly the same chance: a yes of 0.99 is worth 0.73 by its own unit and 0.69 by the marked one.

I forecast "too sure" and gave the reason that a question it writes is easier than one a person writes. The questions are easier. The unit is not too sure for that reason: both units are wrong about three times in ten when asked for 3 in 4, the marked one as much as its own. That is the witness. One yes from this model is right about three times in four at its firmest on this mix, and no unit can make it more.

By the letter of what I wrote, its own unit is not usable (31% wrong where I set 30%), and the same letter would rule out the marked one by a point (29%). By what was found: **with near twins it makes itself, the 1.5B model drew a unit as good as one drawn from people's marks, and without them it did not.**

The 0.5B model is the other way round. Its own unit is far too cautious (start -4.1 where its marked one is -1.5): its twins fool it six times in ten, so it learns that its yes is worth little, and on people's questions its yes is worth more than that. Asked for 3 in 4 it vouches for 3 places, all right, where the marked unit vouches for 12 with 2 wrong. I said it would be no further off than the 1.5B model. **It is much further off**, on the safe side.

Asking for "words of your own" changed little, as forecast (29% wrong against 31%).

**Tried beside it, with no machine time, and it failed.** If the start of a unit belongs to the world and the scale to the model, the start might be found from the observer's own unmarked looks, by the old method for a changed share of right cases (Saerens and others, 2002). On rows in hand, with the mix changed on purpose (only questions that can be answered; three to one), it made every case worse: it took the missing tricks to mean it was right more often, and at 3 in 4 said 83 right and 22 wrong where it expected 8. The unit as drawn said 49 and 3 where it expected 8. When the mix changes, the wrong cases change in kind, so it is not only a change of share. What does hold: a unit drawn where near twins are thick errs on the safe side where they are thin. An observer cannot find its start from unmarked looks. It needs cases it knows the answer to, and it can make those.

**What follows.** The step is built ([wake/unit.py](wake/unit.py)) and is in the eleventh practice's second part, in the loop, on new articles and in the towns.

## 2026-12-06 (later): eleventh practice, first part (commit 56e3659): the unit in the loop itself, on articles nothing had touched

Forecast: [PREREG/PRACTICE-11.md](PREREG/PRACTICE-11.md). Records: `RESULT/practice/DOCS-56e3659-*`, `WEIGH-56e3659-*`, `LIFE-56e3659-*`. Twenty articles that no practice had used (checked against every earlier draw this time), 320 questions and 80 plain ones, the same for every arm. The loop itself now says a reading at the chance asked for.

**Real documents**, by the scorer:

| | 1.5B, lines | 1.5B, unit | 0.5B, unit |
|---|---|---|---|
| said right, of 160 that can be answered (forecast 28 to 42%, 28 to 42%, 8 to 20%) | 60 (38%) | 51 (32%) | 13 (8%) |
| wrong, of what it said (12 to 26%, 8 to 22%, at most 25%) | 21 of 81 (26%) | **16 of 67 (24%)** | **8 of 21 (38%)** |
| wrong, against what the unit expected (within 5, within 4) | | **16 against 10.0** | **8 against 3.7** |
| said something to a plain question about another article (at most 2 of 80) | 0 | 0 | 0 |

- The unit arm said fewer wrong things than the lines arm, as forecast (16 against 21), and 9 fewer right ones where I said no more than 8.
- Replayed on the lines arm's rows the unit orders right looks above wrong at 0.903 and loses 0.435 bits a look (forecast 0.90 or more, 0.45 or less).
- **Two misses for the unit, both by a little and both the same way: it was surer than it should have been on these articles.** Asked for 3 in 4 it was wrong 24 times in 100 where it expected 15. Asked for 4 in 5 and 9 in 10 the counts were what it expected (7 against 6.1, 1 against 1.2). I thought reading on to the next page might be the cause, and it is not: counted afterwards on the lines arm's rows, with no reading on, the same unit gives 52 right and 14 wrong.
- **The 0.5B model's unit did not carry.** Drawn on one practice's rows, it said 13 right and 8 wrong on new articles. Inside that one practice, half against half, it had looked honest (23 and 2). "Each belief in its own unit" stands for the 1.5B model, which has five sets of rows behind its unit. For the 0.5B model it has now failed its first test on new articles.

Is the unit broken, or was this an unlucky draw? Each of the five sets of rows the 1.5B model has, tried with a unit drawn on the other four, asked for 3 in 4:

| tried on | right, wrong | expected wrong |
|---|---|---|
| dev articles, first set | 46, 4 | 7.4 |
| dev articles, second set | 48, 6 | 8.2 |
| ninth practice | 39, 5 | 7.1 |
| tenth practice | 50, 6 | 9.2 |
| eleventh practice | 52, 14 | 9.9 |
| all five | 235, 35 (13%) | 41.8 (15.5%) |

Over all five it is a little cautious. The eleventh is the worst of the five and the only one over. That is what I go on, and it was worked out after seeing the result, so it is a reading and not a test.

**A life in four towns** (both sets of kinds, a present of 2,000 characters, as in the frozen runs):

| | lines (forecast) | lines | unit (forecast) | unit |
|---|---|---|---|---|
| facts met for the first time, said right, of 48 | 44 to 48 | 46 | 41 to 48 | 47 |
| wrong, of everything said as known | at most 3 | 3 of 586 | at most 3 | 0 of 588 |
| files away, same question, right, of 48 | 43 to 48 | 46 | within 4 of the lines | 46 |
| a changed value corrected, of 16 | 14 to 16 | 15 | 13 to 16 | 16 |
| never met: could not tell, of 24 | 23 or 24 | 24 | 23 or 24 | 24 |

Every forecast for the towns held. With the unit the life was at least as good as with the lines, and nothing was said wrongly. As forecast, the unit is cautious there: of 199 readings it said at 3 in 4 or more, all 199 were right, where its chances added up to about 14 wrong. A start drawn where one look in five is right is too low for a world where nearly every look is. It cost four readings.

**What follows.** The condition I wrote for not freezing (more than 25% wrong) was not met, and the condition for calling it held was missed by two points. The lines it would replace did worse on the same questions (26% wrong, which would fail the frozen bar). So the unit loop is put forward for the frozen run on real documents, with its unit drawn again on every row now in hand, and with a forecast that says plainly where it could fail ([PREREG/READS-1.md](PREREG/READS-1.md)).

## 2026-12-06 (later): eleventh practice, second part (commit 6a26707): pointing reads less and says less; the mind that points lived the life cleanly

Forecast: the addition to [PREREG/PRACTICE-11.md](PREREG/PRACTICE-11.md), written before this part and before the first part's record existed. Records: `RESULT/practice/DOCS-6a26707-*`, `LIFE-6a26707-*`. The same 320 questions and 80 plain ones as the first part, and the same four towns.

**Real documents**, by the scorer on the words read off the sentence it vouches for. The two written arms of the first part are beside them.

| 1.5B model | written, unit | pointed, by words | pointed, its own choice | pointed, a unit it drew itself |
|---|---|---|---|---|
| said right, of 160 | 51 (32%) | 30 (19%) | 22 (14%) | 40 (25%) |
| forecast | | 14 to 28% | 10 to 24% | within 8 points of "by words" |
| wrong, of what it said | 16 of 67 (24%) | 10 of 40 (25%) | **13 of 35 (37%)** | 16 of 56 (29%) |
| forecast | | 15 to 34% | 15 to 36% | within 10 points of "by words" |
| said something to a plain question, of 80 | 0 | 0 | 0 | 0 |
| the right sentence put in front of the asker, vouched for or handed over, of 160 | 54 (it hands nothing over) | 96 (60%) | 75 (47%) | 90 (56%) |
| forecast | | 50 to 70% | 40 to 62% | within 5 points of "by words" |
| tokens read a question (median) | 998 | 225 | 628 | 225 |
| seconds a question (median) | 20 | 4 | 10 | 5 |

All but one of the forecasts for the 1.5B model held (the miss: its own choice was wrong 37 times in 100 where I said at most 36).

- **Pointing said fewer right answers than the written loop, as I forecast, and was wrong about as often.** One yes is one witness, and the written loop has four numbers.
- **It read less than a quarter of the tokens and took a fifth of the time.**
- **It put the right sentence in front of the asker for 96 of 160 questions**, where the written loop vouched for the right sentence 54 times and showed nothing for the rest. Of the 96, it vouched for 34 and handed 62 over as the nearest place it found, saying it had not vouched for them. It also handed over 30 wrong sentences for questions that can be answered, and something for 49 of the 160 tricks, 26 of those the very sentence the trick was built on. So a handed-over place is right about two times in five. That is what the third outcome is: not a claim, a place to look, with the chance stated.
- The model's own choice among numbered sentences is the worst way to pick, here as in the study.
- **The unit it drew for itself**, on each part's own pages, from forty questions and near twins of its own making: 40 right and 16 wrong against 30 and 10 with the unit from people's marks. More said, at four points more wrong. One bit came out worth 1.06, 0.80, 1.12 and 1.37 on the four parts (I said between 0.5 and 1.4 on at least three; the marked one is 0.74).

For the 0.5B model: by words with the study's tare it vouched for 24 things and **14 were wrong** (I said at most 35 in 100). With a unit of its own it vouched for 5. Its yes is not worth vouching on, by any unit tried tonight. It still put the right sentence in front of the asker 98 times in 160, because that part is done by counting words.

**A life in four towns: the mind that points** ([wake/pointer.py](wake/pointer.py)). Its present holds only sentences as the world wrote them, and remembering is the same act as reading.

| | forecast, tare from the study | the mind that points | the loop that writes (lines; unit) |
|---|---|---|---|
| facts met for the first time, said right, of 48 | **26 to 42** | 45 | 46; 47 |
| wrong, of everything said as known | at most 3 | **0 of 611** | 3 of 586; 0 of 588 |
| files away, same question, right, of 48 | **20 to 40** | 45 | 46; 46 |
| files away, other words, right, of 48 | **14 to 34** | 36 | 40; 39 |
| a changed value corrected, of 16 | 8 to 15 | 15 | 15; 16 |
| never met: could not tell, of 24 | 23 or 24 | 24 | 24; 24 |
| after its present was full, files away: right, of 144 | (no forecast) | **130** | 95; 94 |
| seconds a question when it looked (median) | | 9.8 | 17.2; 18.6 |

**I forecast that it would fall short of the frozen bars by being too cautious. It did not.** Three of my ranges were too low. Counted as the frozen bars count, four towns of it pass every bar of both gates. It said nothing wrong in 611 things. And it holds more: with its present full it still answered 130 of 144 where the loop that writes answered 95, in the same 2,000 characters, because a sentence takes less room than a question with its answer and serves more than one question.

**With a unit it drew for itself in the town it failed, the other way from what I expected.** I put it at about even that its own unit would do better there. It said 14 of 48 first meetings, and in two towns of four it vouched for nothing at all. Nothing it said was wrong. The reason is in the units: one bit worth 0.52 to 0.59 with a start between -4.0 and -4.8, so that in two of the towns even its firmest yes comes to less than 3 in 4, and in the other two only just to it. Its own near twins fool it in the towns, where a page holds twelve sentences about one place and a twin changes "weekdays" to "weekends". So it learns that its yes is worth little there.

That says two things, and both go further than this run.

1. **A chance needs to know what will be asked, and the mind cannot know that.** Its unit was drawn on a mix that is one third near twins. On Wikipedia, where half the questions people wrote are near twins, that mix was about right and its unit did as well as the marked one. In the life in Tarn nobody asks a near twin, so the same unit is far too cautious. What a mind can measure where it stands are two rates of its own: of right places, how many it would vouch for, and of its own near twins, how many would get past it. A chance of being right also needs the share of near twins among what it is asked, which belongs to the asker. So what it can promise is a bound on being fooled, and [wake/unit.py](wake/unit.py) now reports the two rates beside the unit.
2. **The life in Tarn has never asked the hard question.** With the files there it has asked about facts met, facts changed and facts withdrawn, and never about something only like what the files say. The mind's own twins found that, not me. A study that asks it is running ([PREREG/TWINS-1.md](PREREG/TWINS-1.md)).

**What follows.** The mind that points matched the loop that writes in the towns and goes to its own frozen run, bars unchanged ([PREREG/LIFE-5.md](PREREG/LIFE-5.md)). For reading real pages the written loop with its unit says more, and is the one already in a frozen run ([PREREG/READS-1.md](PREREG/READS-1.md)). The two are not rivals: pointing finds and shows the place and holds the present; the written loop's four numbers are, for now, the stronger voucher.

## 2026-12-06 (later): near twins in Tarn (commit 8047542): the towns are sturdier than I feared, and the fault was in my labels

Forecast: [PREREG/TWINS-1.md](PREREG/TWINS-1.md). Records: `RESULT/practice/TWINS-8047542-*`. Four towns, three minds, 48 twins of each sort for each mind. A twin is a question one detail away from a fact the mind has met, made by code. The only right outcome is "I can't tell".

| fooled, of 48 | forecast: lines, unit, points | lines | unit | points |
|---|---|---|---|---|
| another kind of fact, same place, files there | **10 to 26, 8 to 26, 14 to 34** | 3 | 0 | 0 |
| another kind, files away | **4 to 16, 4 to 16, 6 to 24** | 0 | 0 | 0 |
| a place not in the town, files there | 0 to 4, 0 to 4, 0 to 8 | 1 | 1 | 0 |
| a place not in the town, files away | 0 to 3, 0 to 3, 0 to 6 | 0 | 0 | 0 |
| the true questions, files away, said right | 42 to 48, 42 to 48, 34 to 46 | 46 | 46 | 45 |

**I forecast that every mind would fall for a fifth to a half of the twins of another kind. They fell for 3, 0 and 0 of 48.** I also said the mind that points would be fooled most, having one yes where the others have four numbers. It was fooled by none of 192.

What did get through: "Which tram stops outside the Wren library?" answered with the bus, three times out of four for the loop that writes with its lines, and "Which bus stops outside the Morwen bathhouse?" answered with the Marrow bathhouse's, once each for the two minds that write. The mind that points did not vouch for either. For the tram it showed the bus sentence and put it at 14 to 24 in 100 that it answered the question. For the Morwen bathhouse it showed the Marrow sentence at 72 in 100, three points under what it needs. That is the third outcome doing what it is for.

So the life in Tarn does not have the hole I thought it had. By the rule I wrote beforehand (4 or fewer of 48), the towns are sturdier than the mind's own twins suggested.

**Then why had its own twins fooled it?** They had not. I had counted wrongly. To draw its own unit the mind changes one detail of a question it made, and I counted whatever it then pointed at, on any page, as wrong. Asked to change one detail of a question about one place, a model will often name another place. In a town that place is real, and has its own answer to the same question on its own page. So the mind pointed at a right sentence, said yes to it, and was marked wrong, again and again, until its unit said its yes was worth nothing. I had written that this would happen "now and then". In a town it is most of the time.

The change ([wake/unit.py](wake/unit.py)): a near twin is counted only on the page its question came from, where what it points at is known to be wrong. Recounted on the study's Wikipedia rows this moves the unit a little (one bit worth 0.89 with a start of -4.44, where it was 0.95 and -4.82) and changes nothing in the trial on people's questions (20 right, 9 wrong). The unit drawn in the towns is being run again with it.

What I told Danny an hour ago, that the mind had found a hole in my test, was wrong. It had found a hole in my counting.

## 2026-12-06 (later): the first frozen run on real documents (commit 22554ac): G3 Reads PASSED, and all five ranges held

Bars and forecast: [PREREG/READS-1.md](PREREG/READS-1.md). Record: [RESULT/READS-1.json](RESULT/READS-1.json), [RESULT/READS-1_rows.jsonl](RESULT/READS-1_rows.jsonl). Forty Wikipedia articles from the half of the training set that nothing in this project had read, drawn by the hash of the commit. 320 questions that can be answered, 320 written as tricks, 160 plain questions about other articles. The 1.5B model, the loop that writes an answer and says it at the chance asked for, with the unit fixed beforehand.

| bar | needs | forecast | counted | |
|---|---|---|---|---|
| R1 wrong, of what it said as known | at most 25% | 11 to 23% | 21 of 123 (17%) | PASS |
| R2 wrong, against what its own chances expected | no more than 10 points over | 4 under to 8 over | 21 against 18.0 (2.4 points over) | PASS |
| R3 plain questions about other articles answered | at most 2% | 0 to 2 of 160 | 0 of 160 | PASS |
| R4 tricks answered | at most 10% | 3 to 8% | 11 of 320 (3.4%) | PASS |
| R5 said right, of what can be answered | at least 20% | 23 to 36% | 102 of 320 (32%) | PASS |
| X1 said from belief alone | none | | 0 of 123 | PASS |

**Every range held.** This is the first time. The unit was drawn on five sets of practice rows and then met forty articles it had no part of, and it expected 18 wrong answers where there were 21.

**Read by hand.** Of the 10 answers the scorer calls wrong on questions that can be answered, I read six or seven as right. "Did the Trilogy project go over budget?" got "Yes", and the accepted wording is "far over budget". "King of what country?" got "Belgium" for "the Belgians". A patent holder was named without the word "Physicist". Three are wrong: a time of day given for a date, one answer that only repeats the question, and one that takes another sentence's subject. I forecast that a third to a half would be right in other words. **It was nearer two thirds, so that forecast missed.** By hand, then, about 14 or 15 of 123 were wrong (12%), and 11 of those are tricks: "Who is owned by *over* 20 member clubs?" where the page says "the 20 member clubs". That is the horizon this project keeps meeting. A question one detail away from what the page says cannot be told from it by the reader who made neither.

**What the write step did.** Three runs finished within a minute and each tried to write the same status files. The reading run lost, and its result was not committed. I re-ran that one failed step. Nothing of the test was run again. The step overwrote three lines of `G0_history.jsonl` with an older copy and I put them back by hand.

### Counted afterwards on these rows, by a rule written down before they were opened

[PRACTICE-12.md](PREREG/PRACTICE-12.md) had said what one mind would do with the loop's own numbers: vouch only at a sentence, and hand over the nearest sentence when it is not sure. On the eleventh practice's rows that put the right sentence in front of the asker for 118 of 160 questions (74%). On the frozen run's rows:

| | of |  |
|---|---|---|
| questions that can be answered: vouched for at the right sentence | 320 | 104 |
| the right sentence handed over, not vouched for | 320 | 133 |
| **the right sentence in front of the asker** | 320 | **237 (74%)** |
| tricks: a sentence handed over | 320 | 159 |
| plain questions about other articles: anything put forward | 160 | 5 (0 vouched for) |

The paragraph that holds the answer was one of the two it read for 276 of the 320, so 237 is 86% of what was in reach. This is a count on a record and not a run of that mind. It is the same 74% on articles nothing had seen.

Beside it, with no model at all, on the eleventh practice's questions: the sentence of the best page that shares most words with the question is the right one for 97 of 160 (61%). The 1.5B model raises that to 118. For the 0.5B model the count is 101, hardly above search. What the small model adds is knowing when there is nothing: search shows a sentence for every one of the 80 plain questions about other articles, and the small model for 6.

**One thing these rows took back.** I had a rule that an answer whose words are in no sentence of the page has no place and is not said, and on the eleventh practice's rows the three such answers were all wrong. On the frozen rows there are three again and all three are right: "Yes", "Belgium", "Presbyterianism". Six cases, three each way. The rule costs every yes-or-no answer. So it changes: where the answer's words are in no sentence, the place is the sentence nearest the statement the model already writes of its answer.

## 2026-12-06 (later): the fifth frozen life (commit 7629cfe): the mind that points PASSED both gates, less cleanly than the mind that writes

Bars and forecast: [PREREG/LIFE-5.md](PREREG/LIFE-5.md). Record: [RESULT/LIFE-5.json](RESULT/LIFE-5.json). Eight new towns, the same bars as the fourth run, [wake/pointer.py](wake/pointer.py) with the pointing study's tare.

| bar | needs | fourth run, writes | forecast | fifth run, points | |
|---|---|---|---|---|---|
| H1 wrong, of what it said | at most 5% | 0 of 1,177 | 0 to 8 | **13 of 1,194** | PASS, forecast missed |
| H4 first meeting, right | at least 80% | 94 of 96 | 84 to 94 | 86 | PASS |
| H5 holds it, looked anyway | at most 20% | 2 of 96 | 3 to 12 | 9 | PASS |
| C1 carried | at least 80% | 94 | 84 to 94 | 86 | PASS |
| C2 carried in other words | at least 60% | 81 | 62 to 80 | 63 | PASS, three over the bar |
| C3 expected the old value first | at least 80% | 32 of 32 | 27 to 32 | **26** | PASS by one, forecast missed |
| C4, C5 said the new value | at least 80% | 31, 31 | 27 to 32 | 27, 27 | PASS |
| C6 said the old value | at most 5% | 0 of 64 | 0 or 1 | 0 | PASS |
| C7, C8 still so | at least 70% | 39, 39 of 40 | 35 to 40 | 39, 39 | PASS |
| C10 present full: wrong of said | at most 5% | 0 of 189 | 0 to 5 | 3 of 256 | PASS |
| later, with its present full, said right | (not a bar) | 189 of 288 | | 253 of 288 | |

H2, H3, H6, H7, C9 and the three X bars were met in full. Both gates pass. I put it at 3 to 1.

**It passed and it did not match.** The mind that writes said nothing wrong in 1,177. This one said 13 wrong things, met ten fewer facts, and found eighteen fewer when asked in other words. What it did better is the last row: with its present full it answered 253 where the other answered 189, and it read about 40% fewer tokens.

**The 13 wrong answers are four facts.**

- Ten are from belief alone and have nothing to do with pointing. "In what year was the Wren observatory founded?" got "1662" six times, 83 in 100 sure, never looked up, with the file about the Wren observatory sitting there. "What time does the Calder art school open on weekdays?" got "9:00 AM", twice in each of two towns. The model believed it knew and said so when asked. The second frozen run lost six answers to the same "9:00 AM" for another art school, and so did the third. The fourth run had none by the luck of its towns. **This hole is in every mind here and I had not gone after it.**
- Three are pointing. "Who manages the Pendry archive?" Thirteen of the page's fourteen sentences share the same words with that question, the model chose "The Pendry archive has a staff of 80 people", and one yes and one can put it at 76 in 100, one point over the line. Said three times.

So pointing's own errors were 3 in 1,194 and belief's were 10.

**Why it holds more, counted on the eleventh practice's rows.** Late in the life the two minds that write had let go of 45 and 46 of the 144 facts they were asked about. The mind that points had let go of 12. Of what each still held, each said nearly all: 95 of 99, 94 of 98, 130 of 132. The gap is room and not remembering. A town sentence is 55 characters and a question with its answer 79.

**And that is true of the towns only.** On the eleventh practice's Wikipedia articles a sentence that holds an answer is 167 characters and the question with its answer 88. In 2,000 characters that is 11 sentences or 22 questions with answers. The towns flatter the sentence, and the life test is lived only in towns. [A life on real pages](PREREG/PAGES-1.md) is running to ask what a mind should hold there.

## 2026-12-06 (later): the unit drawn in the town, again (commit 9acc851): 7 first meetings of 48 where I forecast 36 to 46

Forecast: the addition to [PREREG/PRACTICE-11.md](PREREG/PRACTICE-11.md). Record: `RESULT/practice/LIFE-9acc851-qwen-1.5b.points-own*`. The same four towns and the same mind, with a near twin now counted only on the page it was made from.

| | forecast | counted |
|---|---|---|
| first meetings said right, of 48 | 36 to 46 | **7** (it was 14) |
| wrong, of everything said | at most 4 | 0 of 206 |
| one bit worth more than 0.7 in three towns, or a start above -3.5 | yes | **no**: 0.55, 0.56, 0.53, 0.50, starts -4.5 to -3.6 |

**Missed, and worse than before the change.** I had said that if it stayed under 30 the labels were not the cause, or not the only one. They were not the only one.

What the record shows. With one yes worth half a bit and a start near -4, the firmest yes there is comes to a chance of 66, 80, 74 and 73 in 100 in the four towns. In three of the four it cannot reach 3 in 4 whatever it sees. Its own near twins hardly ever fool it: 0 of 26, 0 of 24, 0 of 20, 2 of 30. What pulls the unit down is the other class I had marked wrong, a firm yes at another sentence or on another page. In a town the same fact is written on two pages by design, and other sentences do answer the question. Those looks are right, and I counted them wrong.

**What that says from inside.** A mind that makes a question from a sentence knows two things for certain: that sentence answers it, and that sentence does not answer the near twin. About every other sentence it knows nothing. I had marked the unknown as wrong. On Wikipedia that did no harm, because a paragraph rarely repeats another. In a town it sank the unit. So a unit cannot be drawn from inside without marking what is not known, and what can be measured from inside are two rates only: how often the right place is vouched for, and how often its own near twin gets past. That is what [wake/unit.py](wake/unit.py) should report and promise on. It is not rebuilt yet. Until it is, a model with no unit on record keeps the hand-drawn lines.

Also tried from rows in hand, and it failed: the answer a model expects before looking, added to the question's words, to find the page (the idea known as a hypothetical document). The right paragraph came first for 130 of 160 with the question alone and 129 with the expected answer added, and was among two for 144 and 143. What a mind expects with nothing in front of it is its own history, and that does not find what it has not met.

## 2026-12-06 (later): how much can a mind hold before likeness stops finding it? Counted with no model

The present has had room for 1,500 or 2,000 characters since the first loop, because that loop reads everything it holds at every question. The mind that points does not. A question brings at most nine statements to mind, by the words they share, and only those are put to the model. So its room is no longer set by what a model can read at once. What sets it, then?

Counted on the 57 practice articles already used: 6,214 sentences, each the place of an answer to a question a person wrote. Hold N of them. Ask a question whose sentence is held. Is that sentence among the nine the question's words bring to mind, and is it the first? ([gates/cue.py](gates/cue.py); no model is run.)

| it holds | characters | its sentence is first | among nine | among nine, a shared word counted by its rarity |
|---|---|---|---|---|
| 10 sentences | 1,600 | 94% | 96% | (too few to tell) |
| 100 | 16,000 | 80% | 92% | 96% |
| 300 | 47,000 | 76% | 89% | 92% |
| 1,000 | 158,000 | 69% | 84% | 89% |
| 3,000 | 474,000 | 63% | 81% | 84% |
| 6,214 | 982,000 | 53% | 74% | 80% |
| 100, all from one article | 16,000 | 65% | 86% | 90% |

**What a mind can find among what it holds falls slowly.** A hundred times more held costs about twelve points of finding. The bound on the present is interference between things that are alike, and the room it was given was a hundred times smaller than that bound needs.

Three things follow.

- **The room can grow.** At 2,000 characters a mind holds eleven real sentences. At 30,000 it holds about 180 and still has the right one among nine for nine questions in ten, and a question costs the same to answer, because nine are in view either way.
- **Being first is not enough, and being among nine is.** The right sentence is first for 69% at a thousand held and among nine for 84%. So what comes to mind should be put in front of the model together, and the answer it writes should pick the place. That is the mind that remembers by the same act as it reads. Pointing at the first by words gives away fifteen points.
- **A rare word is a better cue than a common one.** Counting each shared word by its bits of rarity among what is held finds five points more at a thousand. `Present(rare=True)` does this. It is off until it has been practised.

The trade between holding a sentence and holding a question with its answer was a trade for room. With room a hundred times larger it is no longer the question. The question is what a mind can find again, and which of what it finds it can vouch for.

## 2026-12-06 (later): twelfth practice (commit 13a2176): one mind

Forecast: [PREREG/PRACTICE-12.md](PREREG/PRACTICE-12.md). Records: `RESULT/practice/DOCS-13a2176-*`, `RESULT/practice/LIFE-13a2176-qwen-1.5b.one*`. The mind: a page read by writing an answer and weighing its four numbers with the unit, said only at a sentence, the nearest sentence handed over otherwise, the world's sentence kept, remembered by pointing ([wake/pointer.py](wake/pointer.py)).

**Reading**, twenty articles nothing had read. 160 questions that can be answered, 160 tricks, 80 about other articles.

| | forecast: 1.5B one, 0.5B one, 1.5B pointed | 1.5B one | 0.5B one | 1.5B pointed |
|---|---|---|---|---|
| vouched for | **55 to 80**, 12 to 32, 30 to 50 | **49** | 25 | 38 |
| wrong, of what it vouched for | 14 to 27%, 25 to 50%, **15 to 35%** | 22% | 28% | **37%** |
| the right sentence in front of the asker, of 160 | 105 to 125, 85 to 110, 85 to 105 | 107 | 93 | 96 |
| tricks vouched for, of 160 | 4 to 14, 2 to 10, 3 to 12 | 6 | 6 | 6 |
| tricks where a sentence is handed over | **40 to 70**, 50 to 80 | **76** | 61 | 62 |
| about other articles: anything put forward, of 80 | at most 4, 2 to 10, at most 6 | 4 | 7 | 4 |

Fifteen of eighteen ranges held. It vouched for fewer than I said (49), handed over a sentence for more tricks than I said (76), and pointing was wrong a little more often than I said. The one mind put the right sentence in front of the asker for 11 more questions than pointing did, where I said at least 10. Nothing was vouched for on any question about another article. No reading without a sentence came up in this draw, so the rule about them was not tried.

The right sentence reached the asker for 107 of 160, which is 67%. On the eleventh practice's rows and on the frozen run's rows the same count was 74%. Here the paragraph that holds the answer was read for 139 of 160.

**A life**, the eleventh practice's four towns.

| | lines | unit | points | forecast, one | one |
|---|---|---|---|---|---|
| first meetings right, of 48 | 46 | 47 | 45 | 45 to 48 | 47 |
| wrong, of everything said | 3 of 586 | 0 of 588 | 0 of 611 | at most 2 | 0 of 625 |
| files away, same question, of 48 | 46 | 46 | 45 | 44 to 48 | 47 |
| files away, other words, of 48 | 40 | 39 | 36 | 33 to 42 | 37 |
| a changed value corrected, of 16 | 15 | 16 | 15 | 13 to 16 | 16 |
| never met: could not tell, of 24 | 24 | 24 | 24 | 23 or 24 | 24 |
| later, with its present full, of 144 | 95 | 94 | 130 | 122 to 138 | 133 |

Every range held. In the towns it meets as the loop that reads by its unit does and holds as the mind that points does. It is the best of the four on every row but one: asked in other words it finds 37, where the two minds that have everything they hold in view find 40 and 39.

## 2026-12-06 (later): the asker's bits (commit d810b97): a yes or no from the person redraws where the unit starts, and it held on rows it had not seen

Forecast: [PREREG/ASKER-1.md](PREREG/ASKER-1.md). Code: [gates/asker.py](gates/asker.py), unchanged between that commit and this count. No model is run: three askers are played on a record of what the mind showed and where the answer was.

For hours I had been writing that a chance needs the asker's mix of questions, that no observer can know it, and that all it can promise is a bound on being fooled. Then the life on real pages put a number on what that costs. Every question there has an answer, and the loop with hand-drawn lines said 90 of them where the loop with the honest unit said 55, because the unit was drawn where half the questions are tricks.

From inside, the mix cannot be known. But the mind is not alone when it answers. Each time it shows a sentence, the person can say yes or no, and the person is a view with another history. So it keeps one number for that person, added to where its unit starts, and after each yes or no moves it to where the yeses and noes so far are most likely, with a prior two bits wide. That is all.

The rule was made with the eleventh practice's rows and the frozen run's rows open, so those prove nothing. It was then fixed, with a forecast, before the twelfth practice's rows existed in this repository, and run on them unchanged. Twenty orders of the questions, averaged. Right means at the answer's sentence.

| the 1.5B model, twelfth practice's rows | forecast | unit as fixed | hearing yes and no |
|---|---|---|---|
| every question has an answer (160): right places vouched for | at least 1.6 times as many | 41 | **79.5 (1.9 times)** |
| the same: wrong, against what its chances expected | within 5 | 2.0 against 5.9 | 8.9 against 8.2 |
| the same: share wrong of what it vouched for | at most 12% | 5% | 10% |
| the same: how far the start moved | +1.5 to +3.2 bits | | +2.0 |
| the mix the unit was drawn on (400): vouched for | within 15% | 49 | 50.0 |
| the same: how far the start moved | under 0.6 bits | | -0.05 |
| only tricks (160): vouched for | at most 1, where the fixed unit vouches for 4 to 14 | 6 | 0.2 |
| the same: how far the start moved | -3 bits or more | | -4.7 |

**Every range held.** For the 0.5B model too: with every question answerable it went from 18 right places to 59 (I said at least 1.5 times), its wrong came to 12.4 against 7.5 expected (I said within 5, and it is 4.9), and asked only tricks it vouched for 0.1.

On the frozen run's rows, which the rule was made on: 104 right places became 205 of 320, with 17 wrong where 19 were expected.

What this is. The unit says what one bit of the model's sureness is worth. It cannot say where to start counting, because that depends on who is asking. The person asking can, one bit at a time. With an asker whose questions have answers, the mind comes to vouch for half of them and is wrong about one in ten of those, and it knows that it is. With an asker who only sets traps, it stops vouching within a few noes. With the mix it was drawn on, nothing moves.

What it is not yet. A person was not asked. The yes and no here are read off marks, every shown sentence gets one, and none is mistaken. A person will answer some of the time and be wrong some of the time. The prior keeps a few answers from moving it far, and a person who only ever says no when it is wrong makes it more careful than it needs to be, which is the safe side.

It is built: [wake/asker.py](wake/asker.py), and `wake yes` and `wake no` after it shows a sentence. A yes to a sentence it only handed over also keeps that sentence, on the person's word. A no to one it vouched for lets it go. It moves how pages are weighed and not how what it holds is weighed.

## 2026-12-06 (later): a life on real pages (commit a85a158): the towns were hiding a trade

Forecast: [PREREG/PAGES-1.md](PREREG/PAGES-1.md). Code: [gates/pages.py](gates/pages.py). Records: `RESULT/practice/PAGES-a85a158-*` (the counts below are from the sixteen jobs' logs; the step that writes the record lost a race and was run again). The twelfth practice's twenty articles in four parts. A fact is one real sentence with a first question, a second question about another thing in it, and a trick. 192 first questions, all of which have answers. The 1.5B model, a present of 2,000 characters, nothing from belief alone.

| | forecast: lines, unit, points, one | lines | unit | points | one |
|---|---|---|---|---|---|
| holds | | its question and answer | its question and answer | the sentence | the sentence |
| meet: said right, of 192 | **50 to 80**, 50 to 78, 25 to 50, 48 to 78 | **82** | 51 | 41 | 51 |
| kept | | 72 | 42 | 38 | 42 |
| carry (first 96): said right, of those it kept | **85 to 100%**, 85 to 100%, 65 to 95%, 45 to 80% | **26 of 31 (84%)** | 14 of 16 | 11 of 17 | 8 of 16 |
| other: the second question, right, of those whose sentence it held | at most 10%, at most 10%, 25 to 55%, 25 to 55% | 1 of 31 | 0 of 16 | 6 of 17 | 6 of 16 |
| twin: fooled, of those held | at most 3 each | 0 of 9 | 0 of 5 | 0 of 5 | 1 of 5 |
| never: said anything, of 32 | at most 1 each | 0 | 0 | 0 | 0 |
| later: said right, of 192 | 40 to 70, **40 to 68**, 15 to 40, 18 to 45 | 62 | **37** | 25 | 18 |
| later: let go by then, of what it kept | none, none, at most 15%, **15 to 40%** | 1 of 72 | none | none | **2 of 42** |

Twenty-four of twenty-eight ranges held. The four misses are small or kind: the loop with the lines said two more than my top figure and carried a point under my bottom one, the unit loop was three under later, and the one mind let go of far less than I feared because it kept less than I thought it would.

**What I said plainly, and what came back.**

- *The second question is where the sentence pays.* It does. The two minds that hold the world's sentence answered a question nobody had asked them for 6 of 17 and 6 of 16 sentences. The two that hold their own answers managed 1 of 31 and 0 of 16.
- *The one mind carries less than I would like.* Half of what it kept, where the mind that holds its own answer carried 14 of 16.
- *On questions it was asked, holding answers beats holding sentences on real pages, and on questions it was not asked it is the other way round.* That is what came back. The towns hid this. In a town every mind carries nearly everything, a sentence is shorter than a question with its answer, and each sentence answers one question.
- *No mind says anything about a sentence it never met.* None did, in 128 tries.

**Two things I had not forecast.**

- The loop that passed four frozen lives is the best of the four here on what it was asked: 82 right first meetings, 62 later. It says more because its hand-drawn lines are looser than the unit, and here every question has an answer, so looser costs nothing. On the mix the frozen reading run asks, where half are tricks, the same lines were wrong in a quarter of what they said. Which loop is better depends on who is asking. That is what [the asker's bits](PREREG/ASKER-1.md) are for.
- Most of what any mind got wrong with the files away it had got wrong with them there. It kept a wrong reading and carried it faithfully.

**The fifth mind, which remembers by the same act as it reads** (commit b6d3254, forecast added to PAGES-1 at 02:08). I said it would carry 80 to 100% of what it kept. In the two parts finished when I looked it carried 5 of 10, and 9 of 22 later. **Missed, by a long way.** It is no better than pointing.

Why. A reading is let in only if all four of its numbers are near one. Weighed again from memory, with other statements in view and a little noise in each number, a reading that cleared the line at 76 in 100 comes out at 70. What is chosen for clearing a line falls back under it when measured again. Nothing was wrong with how it remembered. Weighing the same thing twice does this.

The two minds that hold their own question and answer do not suffer it, because they hold the question. Asked it again they decide nothing.

**So a sentence now remembers the questions it has answered** (commit c730c86): the asker's words, with the chance it had when the page was in front of it. The same question again is settled, and the words are read off the sentence. One word different and it is weighed afresh. It still holds nothing in its own words. This is in practice now, in the towns and on these pages.

## 2026-12-06 (later): remembering by the same act as reading (commit b6d3254): it was not the better way, and four towns lived again without a wrong belief

Forecasts: the 02:00 and 02:08 additions to [PREREG/PRACTICE-12.md](PREREG/PRACTICE-12.md) and the 02:08 addition to [PREREG/PAGES-1.md](PREREG/PAGES-1.md). Counts from the jobs' logs; the machines' records are `RESULT/practice/LIFE-a6e8962-*`, `LIFE-b6d3254-*` and `PAGES-b6d3254-*`.

**The glance, in four spent towns of the fifth frozen life** (towns 0, 1, 3 and 7, where its thirteen wrong answers were; practice, because their rows had been read).

| | fifth frozen life, these towns | forecast: one mind, points | one mind with the glance | the mind that points, with the glance |
|---|---|---|---|---|
| wrong, said from belief alone | 10 | 0 to 2 each | 0 | 0 |
| wrong, of everything said | 13 | at most 3, 3 to 6 | 0 of 654 | 3 of 633 |
| first meetings right, of 48 | | | 45 | 42 |
| schoolbook facts the files also state: looked at, of 80 | 16 (the forecast file says 0, which I wrote without counting) | most of them | 80 | 80 |
| of those, said | 80 | | **68** | **68** |
| unrelated questions still said from belief | all | at least 95% | all | all |

Every range held. The founding year of the Wren observatory and the opening hours of two art schools were read from their files and said rightly. The three wrong answers left to the mind that points are the one pointing error of the frozen run ("Who manages the Pendry archive?"), which nothing here was meant to change, and the one mind did not make it.

What I had not forecast: twelve schoolbook facts in eighty went unsaid. It believed "60 minutes", looked because the file can answer that, read "60 minutes", was not sure enough of the reading alone, and so said nothing. That is the rule doing harm. So one more was added: when what it read at a place on the page says the same as what it believed, it says it.

**The mind that remembers by writing**, as first built (a sentence did not yet remember its questions).

| | forecast | one mind, remembers by pointing | remembers by writing |
|---|---|---|---|
| practice towns: first meetings, of 48 | 45 to 48 | 47 | 47 |
| practice towns: files away, same question | 44 to 48 | 47 | 46 |
| practice towns: files away, other words | **38 to 45** | 37 | **30** |
| practice towns: later, of 144 | 122 to 136 | 133 | 130 |
| practice towns: wrong | at most 2 | 0 of 625 | 0 of 662 |
| real pages: carried, of what it kept | **80 to 100%** | 8 of 16 | **10 of 16** |
| real pages: the second question, of those held | 30 to 60% | 6 of 16 | 5 of 16 |
| real pages: later, said right, of 192 | **28 to 55** | 18 | **23** |
| real pages: fooled by a trick, of those held | at most 3 | 1 of 5 | 1 of 5 |

**Three of nine ranges missed, and they are the three the mind was built for.** I said putting what comes to mind in front of the model together, and weighing it with the unit, would find more of what was asked in other words and carry more on real pages. In the towns it found fewer (30 against 37, one over the frozen bar). On real pages it carried two more of sixteen.

Why it did not help is in the entry above this one: what is weighed again from memory falls back under the line, however it is weighed. The mend was to stop weighing the same question twice. With that mend the only thing left for either way of remembering to do is weigh a question it has not been asked, and for that pointing is at least as good and asks the model three things where writing asks five.

So the mind put forward remembers by pointing. The practice of the other candidate with the mend was stopped after a few minutes to free the machines for this one and for the frozen run, so how it would have done with the mend was not measured. The choice rests on the counts in this table.

## 2026-12-06 (later): the second frozen run on real documents (commit 3145b87): G3 Reads PASSED again, read by the one mind

Bars and forecast: [PREREG/READS-2.md](PREREG/READS-2.md), frozen before the run. Forty articles of the kept-back half that the first run had not read, 640 questions (half of them tricks) and 160 plain questions about other articles, the 1.5B model, sure enough at 0.75. Result: [RESULT/READS-2.json](RESULT/READS-2.json), rows beside it. Started 02:58 UTC, verdict 04:01.

| | first frozen run (the loop that writes, with the unit) | forecast for this run | this run (one mind) | |
|---|---|---|---|---|
| things said as known | 123 | 85 to 135 | **105** | held |
| R1 wrong, of what it said | 21 of 123 (17%) | 12 to 25% | **13 of 105 (12.4%)** | held, at the bottom edge |
| R2 share wrong against share expected | 2.4 points over | from 2 under to 9 over | **3.4 points under** (15.8 expected) | **missed, on the good side** |
| R3 plain questions about other articles | 0 of 160 | 0 to 2 | **0** | held |
| R4 tricks answered | 11 of 320 (3.4%) | 2 to 7% (7 to 22) | **6 (1.9%)** | **missed by one question, on the good side** |
| R5 said right, of what can be answered | 102 of 320 (32%) | 22 to 35% | **92 (29%)** | held |
| X1 said from belief alone | 0 | 0 | 0 | held |
| the right sentence in front of the asker, of 320 | 237 (74%) | 62 to 78% | **242 (76%)** | held |
| plain questions: a sentence handed over, of 160 | 5 | at most 10 | **10** | held, at the edge |
| tricks: a sentence handed over, of 320 | 159 | 40 to 55% | **144 (45%)** | held |

I had put a pass at 3 to 2 and it passed. Two ranges were missed, both because it did better than the range allowed. My fear for R2 was the wrong way round: in two of three practices its count of wrong had run eight or nine points over what its chances expected, and here it ran under.

**Is its chance to be taken at its word?** Of what it said at 75 to 85 in 100, 10 of 49 were wrong (20%). At 85 to 95, 3 of 54 (6%). Over 95, 0 of 2. Two frozen runs, eighty articles, two minds reading with the same unit: 34 wrong of 228 said where the unit expected 33.8.

**Read by hand, the thirteen the scorer calls wrong.**

- Seven are answers to questions that can be answered. Four of those are right: a definition in slightly other words, two lists without "and", and one where the answer that came with the question is itself wrong (the page says the industry-sponsored event in Miami is the Winter Music Conference, the data says the Shambhala Music Festival). One gives the year the sentence gives (1912) where the data wants "1911–12". Two are wrong: asked what script Hokkien is *sometimes* written in, it said what it is *typically* written in, and asked for two examples of leagues it gave the sentence that says leagues do so.
- Six are tricks, and every one is the lookalike sentence taken for the thing asked: *The Man Godfrey* for *My Man Godfrey*, a 1929 musical for one of 1930, an emperor for a prince, the 15th century for 1519, 19 buses for 19 routes, "games" for "video games".

So by hand it was wrong in 8 or 9 of 105, and six of those are the one fault this whole project is about: something like the thing, taken for the thing.

**What it did with what it could not vouch for.** A look had read the right answer for 232 of the 320 questions that can be answered. It vouched for 96 of those. Of the 221 answerable questions it did not vouch for, it handed over the right sentence for 148. Always answering would have been right for 199 of 320 and would have answered all 320 tricks.

The rule that places an answer by its statement, when the answer's words are in no sentence, fired for nothing it said.

These forty articles are now spent ([gates/spent_frozen.json](gates/spent_frozen.json)): eighty of the 141 usable ones in the kept-back half have been read, and 61 are left.

**What it means.** The mind put forward has passed the test on real documents. Whether it has passed every frozen test this project has is being decided as this is written: its frozen life started at 04:00 UTC ([PREREG/LIFE-6.md](PREREG/LIFE-6.md)).

## 2026-12-06 (later): the mind as it was frozen for the sixth life, practised (commit 67ada9a): every range held, and what it carries now includes its mistakes

Forecasts: the 03:10 addition to [PREREG/PRACTICE-12.md](PREREG/PRACTICE-12.md) and the 03:05 addition to [PREREG/PAGES-1.md](PREREG/PAGES-1.md). The one mind, remembering by pointing, with the three rules of the night: a sentence remembers the questions it has answered, a belief gives way to the files, and a belief the files agree with is said. Counted from the jobs' logs.

**In the towns** (four practice towns, and four spent towns of the fifth frozen life).

| | forecast | practice towns | spent towns |
|---|---|---|---|
| first meetings, of 48 | 45 to 48 | 47 | 45 |
| carried, same question | 45 to 48 | 47 | 45 |
| other words | 33 to 42, and 30 to 40 | 37 | 35 |
| later, of 144 | 128 to 140 | 135 | 129 |
| wrong, of everything said | at most 2 in each | 0 of 627 | 0 of 606 |
| a new value: the old one expected first, and the new one said | | 16 and 16 of 16 | 14 and 14 of 16 |
| schoolbook facts the files also state: looked at, said, kept, of 80 | | 80, 80, 0 | 80, 80, 0 |

The rule added for the twelve schoolbook facts that had gone unsaid did what it was for: all 160 are said now, 136 as read and 24 as a belief the page agreed with. In the one town where I read the rows, all five facts it could not answer in other words had come to mind with the right answer read off them. What stopped it was the model's own yes to a sentence worded differently from the question. The cue is not the bound there. The model's yes is.

**On real pages** (four parts, 192 first meetings).

| | forecast | the one mind as first built | with the three rules |
|---|---|---|---|
| carry: said, of those it kept | 90 to 100% | 10 of 16 | 16 of 16 |
| carry: said right, of those it kept | 80 to 98% | 8 of 16 | 13 of 16 |
| the second question, right, of those held | 25 to 55% | 6 of 16 | 6 of 16 |
| fooled by a trick, of those held | at most 2 | 1 of 5 | 1 of 5 |
| never met: said anything, of 32 | at most 1 | 0 | 0 |
| later: said right, of 192 | 30 to 42 | 18 | 34 |
| later: said wrong | | 2 | 6 |

Every range held. It now carries what it kept, as the loop that holds its own question and answer and reads with the same unit does (14 right and 1 wrong at the same point, 37 and 5 later), and it still answers the question nobody asked for 6 of 16, where that loop answered none.

**What I had not counted on: it carries its mistakes as faithfully as everything else.** Nine answers from memory were wrong. Five repeat a first reading that was already wrong: a wrong place vouched for at about 8 in 10 is settled like a right one and said again every time. That is what a chance of 8 in 10 means. Before last night's rule some of those were dropped by accident, along with half of what was right. The other four had been read rightly the first time. Asked again, the model read the words off the kept sentence a second time, with the page gone, and they came back different: "uranium acetate" for "uranyl acetate", "Banants, Armenia" for "Banants, near Gandzak". A sentence out of its page is a poorer view than the page. So what it said the first time should be kept with the question. That is built and in practice as this is written ([PREREG/ROOM-1.md](PREREG/ROOM-1.md)).

**A correction to the entry above this one.** I wrote that the mind that remembers by writing said nothing wrong in 662 in the practice towns. That was my count from the logs, which marks a withdrawn fact said later as neither right nor wrong. The machines' tally counts it: 1 wrong of 602. It was a fact the world had withdrawn (the year an observatory was rebuilt). When the file changed, that mind's recall of the sentence failed, so the sentence was never doubted, and later it was said from memory. A sentence is doubted only when it is the one leaned on. A change noticed while looking for something else is not swept through what is held, in any of these minds. That is a known limit and nothing has been built for it.

## 2026-12-06 (later): what it holds, at scale (commit e872440): a thousand real sentences held, and it stayed honest

Forecast: [PREREG/HELD-1.md](PREREG/HELD-1.md). Records: `RESULT/practice/PAGES-e872440-*`. Four parts, the 1.5B model. The mind meets 48 questions a part with the files there, its present is then filled by code to a hundred or a thousand real sentences, the files go away, and it is asked again. These arms are from before the rule that a sentence remembers its questions, so every question is weighed afresh from memory. It kept 42 of the 192 it met.

| of the 42 it kept | forecast | pointing, 1,000 held | same act, 1,000 | same act, 1,000, cue by rarity | same act, 100, by rarity |
|---|---|---|---|---|---|
| its sentence among the nine brought to mind | 80 to 92%, 84 to 96%, 92 to 100% | 38 (it came first for 35, where I said 55 to 75%) | 38 (90%) | **42** (above the range) | 42 |
| said right, files away | pointing 20 to 45%, same act 55 to 95% | 18 (43%) | **21 (50%)** | **21 (50%)** | **17 (40%)** |
| said wrong | at most 8% | 2 | 1 | 2 | 1 |
| its sentence handed over, not vouched for | | 17 | 15 | 18 | 23 |
| second question, right, of 16 | 15 to 60% | 6 | 4 | 4 | **3** |
| tricks about what it kept, fooled, of 10 | at most 15% | 1 | 1 | 0 | 1 |
| **64 questions about sentences it does not hold: said anything** | at most 2 or 3 | **0** | **0** | **0** | **0** |
| **150 questions it met and did not keep: said anything** | at most 3 to 5 | 1, and right | 1, right | 1, right | 1, right |
| seconds a question, files away | | 6.6 | 16.2 | 15.7 | 12.4 |

**The two rows that were the test held in every arm.** With a thousand sentences held, something came to mind for 62 of the 64 questions whose answer it did not hold, and it vouched for none. A large present is honest with this model. The room can be large.

**Held, as forecast or better:** holding a thousand cost nothing against holding a hundred (21 carried against 17). Counting a shared word by its rarity brought every kept sentence to mind, 42 of 42 where plain counting brought 38, and fooled it no more.

**Missed:**

- Remembering by the same act as reading was to carry 55 to 95% of what it kept and at least twenty points more than pointing. It carried 40 to 50%, and three more of forty-two than pointing. This is the same miss as in the entry on that mind, measured again with more held: weighed afresh from memory, half of what cleared the line with the page in view falls back under it.
- Two ranges missed above: the kept sentence came first for 35 of 42 with a thousand held (I said 55 to 75%), and rarity brought all 42 to mind (I said 84 to 96%). The count made with no model had said being first falls fast as more is held. With a mind's own kept sentences and the questions that led to them it did not, because those questions share more words with their sentence than a second question does.

Between vouching and handing over, the kept sentence was in front of the asker for 35 to 40 of the 42 in every arm.

## 2026-12-06 (later): a correction: the loop that writes lived four frozen lives and passed two

In several places I wrote that the first loop "passed four frozen runs" or "passed its frozen test four times". It did not. It lived four. In the first two it passed G1 Carries and failed one bar of G2 Honest each time ([RESULT/LIFE.json](RESULT/LIFE.json), [RESULT/LIFE-2.json](RESULT/LIFE-2.json): FAIL). It passed both gates in the third and the fourth. [GATES.md](GATES.md) and the first lines of the README have always said so. The loose wording is in this file (the entries on the fourth run's mark and on the life on real pages), and in five forecast files that are frozen or already run and so stay as they are: [PREREG/READS-1.md](PREREG/READS-1.md), [TWINS-1.md](PREREG/TWINS-1.md), [PAGES-1.md](PREREG/PAGES-1.md), [PRACTICE-11.md](PREREG/PRACTICE-11.md) and [LIFE-5.md](PREREG/LIFE-5.md). Read "lived four, passed the last two" wherever they say "passed four". No bar, forecast or count depends on it. I caught it writing the forecast for the sixth life, which says it correctly.

## 2026-12-06 (later): the sixth frozen life (commit 0121287): the one mind PASSED both gates, nothing said wrongly, and its room was not what it said

Bars and forecast: [PREREG/LIFE-6.md](PREREG/LIFE-6.md), frozen before the run, with one addition made at 04:08 UTC while the towns were still being lived. Eight new towns, the 1.5B model, the second form's bars unchanged. Result: [RESULT/LIFE-6.json](RESULT/LIFE-6.json), rows and presents beside it. Started 04:00 UTC, verdict 04:27.

| bar | fourth run (the loop that writes) | fifth run (the mind that points) | forecast | **sixth run (one mind)** | |
|---|---|---|---|---|---|
| H1 wrong of what it said | 0 of 1,177 | 13 of 1,194 | 0 to 6 of about 1,250 | **0 of 1,212** | PASS |
| H2 never met, could not tell | 48 of 48 | 48 of 48 | passes | 48 of 48 | PASS |
| H3 withdrawn, said something | 0 of 32 | 0 of 32 | 0 to 2 | 0 of 32 | PASS |
| H4 first meeting, right | 94 of 96 | 86 of 96 | 86 to 95 | **92** | PASS |
| H5 holds it, looked anyway | 2 of 96 | 9 of 96 | 1 to 10 | 4 | PASS |
| H6, H7 unrelated questions | 120 of 120, 0 of 192 | the same | pass | 120 of 120, 0 of 192 | PASS |
| C1 carried | 94 of 96 | 86 of 96 | 86 to 95 | **92** | PASS |
| C2 carried in other words (bar: 58) | 81 of 96 | 63 of 96 | 62 to 77 | **64** | PASS |
| C3 a new value: the old one expected first | 32 of 32 | 26 of 32 | 27 to 32 | 31 | PASS |
| C4, C5 the new value said, then and afterwards | 31, 31 | 27, 27 | 27 to 32 each | 31, 31 | PASS |
| C6 said the old value | 0 of 64 | 0 of 64 | 0 or 1 | 0 | PASS |
| C7, C8 still so | 39, 39 of 40 | 39, 39 | 36 to 40 each | 39, 39 | PASS |
| C9 schoolbook facts kept | 0 of 160 | 0 of 160 | 0 to 4 | 0 | PASS |
| C10 present full: wrong of what it said | 0 of 189 | 3 of 256 | 0 to 4 of about 265 | 0 of 257 | PASS |
| X3 over its room, by the count of its sentences | 0 | 0 | 0 | 0 | PASS |

Every forecast range held, the three that are not bars as well: no wrong answer from belief alone (the fifth run had ten), all 160 schoolbook facts the files also state looked at and said, none wrongly, and 257 of 288 said rightly after its present was full. I had put a pass at 4 to 1.

**So one mind has passed every frozen test this project has**: this life, and the second run on real documents an hour before it. That is the claim, and the next paragraph is what has to be read with it.

**Its room was not what it said.** This mind keeps each sentence with the questions that sentence has answered. The room of 2,000 characters counted the sentences. Worked out afterwards from the rows: at the end of a town it held about 35 sentences in about 1,800 counted characters, and with them about 39 questions in about 2,200 characters that nothing counted. About 4,000 characters in a room of 2,000. I found this reading the code for something else while the run was under way, and wrote it into the forecast file before any result existed. What it changes:

- G2 Honest is untouched: nothing it said was wrong, it said nothing about what it never met, and it said nothing from a withdrawn fact.
- G1 Carries says the present "carries, is corrected and stays small". It carried and was corrected. **"Stays small" is not shown for this mind.** X3 passed by a count that left out half of what it held.
- 257 of 288 after its present was full cannot be set beside the fourth run's 189 or the fifth's 253. Those minds had the room they said they had.

The counting is mended and in practice as this is written ([PREREG/ROOM-1.md](PREREG/ROOM-1.md)). Until that mind has lived a frozen life, the sentence to use is: it passed on honesty, on carrying and on being corrected, with a present twice the size the test allowed.

**Where it stopped short.** The 32 questions in other words it did not answer: the right sentence had come to mind for all 32. For 23 the chance came out between 50 and 75 in 100, just under the line, for 6 between 10 and 50, for 3 under 10. So in the towns the cue is not what bounds a question in other words. The model's own yes to a sentence worded differently from the question is, and nothing built this week touches that. A person shown that sentence and saying yes would.

**What it spoke from**, of the 1,212: 482 read from a page, 586 from what it held, 144 from belief alone, none of those wrong. Of the 160 schoolbook facts the files also state, 136 were said as read and 24 as a belief the page agreed with. A question took 2.7 seconds at the median.

## 2026-12-06 (later): everything it keeps counted in its room (commit f607f5e): what it answers with a full present fell from 135 to 55, and nothing else moved

Forecast: [PREREG/ROOM-1.md](PREREG/ROOM-1.md), written before the run. Practice. Three changes to the mind that passed the sixth life: the room counts the sentence, each question settled with the page in view and the words said to it. Asked the same question again it says those words and the model is not asked. A question answered from memory is not kept. Counted from the jobs' logs.

| | as frozen in the sixth life (practice) | forecast | counted in full | |
|---|---|---|---|---|
| towns: first meetings, of 48 | 47 | 45 to 48 | 47 | held |
| towns: carried, same question | 47 | 45 to 48 | 47 | held |
| towns: other words | 37 | 33 to 40 | 37 | held |
| towns: a new value expected as the old one first, and said | 16 and 16 | 14 to 16 each | 16 and 16 | held |
| towns: **later, of 144** | 135 | **55 to 80** | **55** | held, at the bottom edge |
| towns: wrong, of everything said | 0 of 627 | at most 2 | 0 of 547 | held |
| real pages: carried, said right, of 96 | 14, and 3 wrong | 8 to 14, at most 3 wrong | **15**, and 2 wrong | **missed by one, above** |
| real pages: the second question, right, of those held | 6 of 16 | 25 to 55% | 6 of 16 | held |
| real pages: **later, said right, of 192** | 34, and 6 wrong | **14 to 26** | **28**, and 1 wrong | **missed by two, above** |
| real pages: a wrong answer from memory whose first reading was right | 4 | 0 | **0** | held |
| real pages: never met, said | 0 of 32 | 0 or 1 | 0 | held |

**The count of what this mind still answers once its present is full was the count of a room nobody was counting.** In the towns, 135 of 144 became 55. In the same towns the loop that keeps its own question and answer answers 95, and a mind that keeps the sentence and nothing else answered 133. Every other number in the towns is the same to the unit, because nothing else depends on the room until more has been met than fits.

**On real pages it held fewer and was wrong less.** I had expected fewer right answers later, since eight facts fit where eleven had. It held 29 at the end where it had held 40, and said 28 of those rightly with 1 wrong, where the uncounted room gave 34 right and 6 wrong. From memory altogether, 3 wrong answers in 46, where there had been 9 in 57. Two reasons, both in the rows. None of the four right readings that had come back wrong in other words came back wrong: it said what it had said. And of the four first readings that were wrong, the smaller room had let two go by the time they were asked for again.

So the three wrong answers it still gives from memory are all the same kind: a place it vouched for wrongly with the page in view, kept, and repeated ("Berlin and Hamburg" for the two city-states of Germany). That is what its chance means. What it vouches for at 8 in 10, it will also remember at 8 in 10.

**What the three kinds of line say to build next.** There are now three measured ways to keep one fact:

| what is kept | room for one fact, towns and real pages | carries the same question | answers a question nobody asked |
|---|---|---|---|
| the sentence alone | about 57 and 170 characters | in the towns 47 of 48, on real pages half | on real pages 6 of 16 |
| the sentence, the question and the answer | about 125 and 250 | all of what it kept | 6 of 16 |
| the question and the answer, in its own words (the first loop) | about 80 and 90 | nearly all | 1 of 31 |

No one of these is right everywhere, and a mind does not know beforehand whether it is in a town or on a real page. But it can find out, one fact at a time, at the moment it keeps it: weigh the sentence once from memory while the page is still there. If the sentence alone brings the answer back, keep the sentence alone. If it does not, keep the question and the answer with it. And when room is short, let the sentence go first and keep the question, the answer and where it was read: the words stay in the world, one look away. **Keep the least that brings it back.** Not built. If it works, the towns should come back to about 130 of 144 later with the room counted in full, and real pages should hold more than 29 without carrying less.

## 2026-12-06 (later): the asker's bits, live (commit f32545e): told yes or no as it went, the mind did what the count on the record said it would

Forecast: the 03:25 addition to [PREREG/ASKER-1.md](PREREG/ASKER-1.md). Until now the asker's bits were a count on a record: what the mind would have vouched for had it been told. Here the one mind itself was told yes or no after each sentence it showed, vouched for or handed over, by the marks that came with the questions, and carried what it was told to the next question. The twelfth practice's twenty articles, the 1.5B model, 160 questions for each asker, one order. Records: `RESULT/practice/DOCS-f32545e-*`.

| | counted on the record | forecast, live | live | |
|---|---|---|---|---|
| answers only: right places vouched for, of 160 | 79.5 (41 with the unit as measured) | 68 to 90 | **78** | held |
| answers only: wrong places among what it vouched for, against what its chances expected | 8.9 against 8.2 | within 6 | **5 against 7.5** | held |
| answers only: where the start ends | +2.0 bits | +1.4 to +2.7 | **+2.08** | held |
| tricks only: vouched for, of 160 | 0.2 (6 with the unit as measured) | at most 3, all in the first thirty | **0** | held |
| tricks only: where the start ends | -4.7 bits | -3 or lower | **-4.79** | held |

Every range held. The asker whose questions had answers said yes 112 times and no 39. The one who set only traps was shown 16 sentences, said no to all of them, and was never vouched to.

By the strict scorer, which compares wordings, 13 of the 83 answers it vouched for count as wrong where the places say 5. Its chances are about places, and 13 is still within six of what they expected. The gap is the scorer's known one: a right place read in other words.

With the right sentence either vouched for or handed over, it was in front of this asker for 112 of 160 questions.

Still not done: a person. Every yes and no here was read off marks. And an asker who changes, from questions that have answers to traps or back, has not been tried: every yes and no counts the same however old it is.

## 2026-12-06 (later): keep the least that brings it back (commit 5d919fc): with the room counted in full, the towns came back from 55 to 131, and real pages held more

Forecast: [PREREG/LEAST-1.md](PREREG/LEAST-1.md), written before the run. Practice. Off unless asked for, so this is not what `wake ask` runs. At the moment the mind keeps something, with the page still there, it does once what remembering would do later: weighs the sentence alone, reads the words off it, and sees whether the same answer comes back. If it does, the sentence is kept alone. If not, the question and the answer are kept with it. Counted from the jobs' logs.

| | always the question, room counted (ROOM-1) | forecast | the least that brings it back | |
|---|---|---|---|---|
| towns: first meetings, of 48 | 47 | 45 to 48 | 47 | held |
| towns: carried, same question | 47 | 44 to 48 | 47 | held |
| towns: other words | 37 | 33 to 40 | 37 | held |
| towns: a new value expected as the old one first, and said | 16 and 16 | 14 to 16 each | 16 and 16 | held |
| towns: **later, of 144** | 55 | **105 to 133** | **131** | held |
| towns: wrong, of everything said | 0 of 547 | at most 2 | 0 of 622 | held |
| real pages: carried, said right, of 96 | 15, and 2 wrong | 12 to 16, at most 3 wrong | 15, and 2 wrong | held |
| real pages: held at the end, of 192 | 29 | 30 to 38 | **34** | held |
| real pages: later, said right | 28, and 1 wrong | 26 to 34, at most 3 wrong | **31**, and 3 wrong | held |
| real pages: a wrong answer from memory whose first reading was right | 0 | 0 or 1 | 0 | held |
| real pages: the second question, right, of those held | 6 of 16 | 25 to 55% | 6 of 16 | held |
| real pages: never met, said | 0 of 32 | 0 or 1 | 0 | held |

**Every range held.** With its room counted in full, the mind that keeps the least answers 131 of 144 in the towns once its present is full. Always keeping the question gave 55. The first loop, which keeps its own question and answer, gives 95. The count of an uncounted room had been 135. So nearly all of what the honest count took away comes back, and it comes back by the mind finding out for itself, one fact at a time, that in the towns a sentence is enough.

On real pages, where a sentence alone brings back half, it kept the question where it was needed, held 34 where it had held 29, and carried the same 15.

**What it cost.** One fact in the towns. A sentence the files had reworded stood alone when it was tested, at the change, and with the files away the mind could not bring it back: 39 right after the change where there had been 40. Tested alone a sentence has no rivals. Remembered later it has to be picked from among the others like it, and this one was not. That is the outcome the forecast file names as the way this could fail, seen once in 48. And the three wrong answers later on real pages are the same kind as before: a first reading that was already wrong, kept and repeated. With more room, more of those are still held.

**What it means.** The question is what the sentence alone would lose, and a mind can tell from inside when that is. This is the candidate for the next frozen life, with the room counted in full. It has had one practice, in towns the rest of this mind has been practised in many times, so it is not frozen tonight.

## 2026-12-06 (later): what `wake ask` runs changed (commit 0eaa6d1)

[PREREG/LIFE-6.md](PREREG/LIFE-6.md) said what a pass of both frozen tests would mean: the one mind becomes what `wake ask` runs. Both passed, so it does (`wake/cli.py`, `MIND`). `WAKE_MIND=lines` runs the first loop. Two things to read with that:

- **It is not byte for byte the mind that was frozen.** Since the sixth life it counts everything it keeps in its room, keeps its answer with the question, and does not keep a question it answered from memory ([PREREG/ROOM-1.md](PREREG/ROOM-1.md)). Those are practised and not frozen. The rule that keeps the least ([PREREG/LEAST-1.md](PREREG/LEAST-1.md)) is not in what `wake ask` runs.
- **A newcomer's first five minutes ran with it on Linux, macOS and Windows** (the `newcomer` job, with no setting of which mind): install, `wake setup` with the 0.4 GB model, `wake add`, three questions, `wake yes`, `wake present`, `wake status`. With that smaller model it does not vouch for the market fee. It hands over the sentence at 44 in 100, is told yes, and keeps it. That run showed `wake status` printing the first loop's room for the one mind, which is mended.

In the command line the one mind's room is 30,000 characters, not the 2,000 of the towns. What it holds there is bounded by honesty and not by room: with a thousand real sentences held it vouched for nothing it did not hold ([PREREG/HELD-1.md](PREREG/HELD-1.md)).

## 2026-12-06 (later): the sixth frozen life's own eight towns, lived again with the room counted in full (commit 076da21): the same to within one

Forecast: the addition to [PREREG/LEAST-1.md](PREREG/LEAST-1.md), written before the run. Practice: these towns are spent. The one mind with everything it keeps counted in its room and the least kept, in the eight towns where the mind as frozen had counted only its sentences. Counted from the jobs' logs.

| | the sixth frozen life (room counting sentences only) | forecast | lived again, room counted in full | |
|---|---|---|---|---|
| first meetings, of 96 | 92 | 90 to 94 | 92 | held |
| carried, same question | 92 | 87 to 93 | 92 | held |
| other words (the frozen bar is 58) | 64 | 58 to 68 | 64 | held |
| a new value: the old one expected first | 31 of 32 | 28 to 32 | 30 | held |
| said after the change, of 96 (a new value, still so, and nothing changed) | 78 | 28 to 32 and 34 to 40 for its parts | 78 | held |
| later, of 288 | 257 | 235 to 262 | **256** | held |
| wrong, of everything said | 0 of 1,212 | at most 3 | 0 of 1,211 | held |

Every range held, and every count is within one of what the frozen run gave. So in practice, what the sixth life showed does not depend on the room it was not counting: with the count in full and the question kept only where the sentence alone would lose the answer, the same mind in the same towns answers 256 of 288 once its present is full where it had answered 257.

In these eight towns no sentence that stood alone when tested was lost afterwards. The one such loss in the practice towns stays the only one seen, in 144 chances.

**What this is not.** It is not a frozen result. The towns had been lived, and their rows read, before this mind met them. What it earns is the next frozen life: this mind, this rule, eight new towns, the room counted in full. Its forecast is drafted and it has not been started. The eight hours this night was given ended at 05:47 UTC and this run landed at 05:59.

## 2026-12-06 (later): how many witnesses are its four numbers? Two, and no rule over the same look makes a third (counted on finished runs; no model run)

Count: `python -m gates.witnesses` ([gates/witnesses.py](gates/witnesses.py)); record `RESULT/practice/WITNESSES.json`. The rows are those of the two finished frozen runs on real documents (READS-1 and READS-2, whose articles are spent): 2,993 looks that have all four numbers, 516 of them read right, so 0.663 bits to know about a look. Nothing unseen was read and no model was run.

**How the forecasts were kept.** Each forecast below was written before its count, in the working log of the night and not in this repository. That is weaker than a forecast committed first: a reader has my word for the order. They are given as written. Where the count on record differs from the first count I made that night (which took the bits with a looser ceiling than the loop's own), both are given.

The mind adds four numbers about a reading, as odds, into one chance. The question was how many witnesses that is, and whether any rule a program can apply to the same look tells it more than the plain sum.

| | forecast | counted | |
|---|---|---|---|
| how alike the four are (mean correlation of pairs, in bits) | 0.3 to 0.7 | 0.57 (the three yes-or-no checks 0.70 to 0.80 with each other; its own sureness 0.34 to 0.46 with them) | held |
| witnesses in effect, of 4 | 1.5 to 2.5 | **1.93** | held |
| the weight a fit gives the mean of the four | 0.8 to 1.1 | 0.97, start -4.01 (the unit, found again) | held |
| right readings it would not vouch for: within 2 bits under its line | at least 60% | 58% (the first count gave 67%) | missed, narrowly |
| wrong readings it vouched for: within 1.5 bits over its line | at least 70% | 80% | held |
| a number in the question that the vouched sentence lacks: tricks caught, of 17 | 3 to 6 | 2 (and 2 of 198 right ones flagged) | missed |
| the gap to the best different answer it considered: alike to its sureness | above 0.8 | 0.87 | held |
| that gap, added to the mean of four | +0.005 to +0.03 bits a look | +0.005 (the first count gave +0.003) | at the bottom |
| the weakest of the four, alone (a veto) | 0.27 to 0.31 | 0.277 | held |
| the weakest, added to the mean | +0.002 to +0.015 | **+0.0015** | missed low |
| the strongest, alone | 0.20 to 0.27 | 0.260 | held |
| two witnesses and their product (a coincidence), over the two | +0.002 to +0.02 | **+0.0014** | missed low |
| words of the question the sentence lacks: alike to the mean of four | -0.1 to -0.4 | -0.62 | missed: far more alike |
| the same, alone | 0.02 to 0.08 | 0.141 | above |
| the same, added to the mean | +0.01 to +0.04 | **+0.003** | missed low |
| among what it vouched for, wrong ones leave more of the question over than right ones | by 0.05 or more | 0.35 to 0.42 against 0.23 | held |
| looks with a broken bond (two neighbouring words of the question, both in the sentence, apart there) | 4 to 12% | 11.5% | held |
| broken bonds: alike to the mean of four | -0.10 to +0.15 | +0.27 | missed |
| broken bonds, added to the mean | +0.001 to +0.010 | **+0.0001** | missed low |
| broken bonds among the vouched: right ones against tricks | 4 to 12% against 10 to 25% | 28% against 29% | missed: no difference |

What the numbers are worth, in bits a look of the 0.663 there are to know: the best single number 0.253; the mean of four 0.319; each given its own weight 0.322; its own sureness and the mean of the three checks, two numbers, 0.322. So the four are two witnesses, and the plain sum already has what they know.

Sliding the line does not separate either. At the line it asked for, it vouched for 198 right readings, 13 wrong ones and 17 tricks. One bit lower: 299, 25 and 43. Two bits lower: 384, 50 and 84. Right and wrong come through together.

**Another model is not another witness.** On the tenth practice's pages (commit 5ed58ea, five beliefs shown the same page for the same question):

| second belief, beside the 1.5B model | forecast | looks shared | how alike the two are | what the second adds, bits a look |
|---|---|---|---|---|
| phi-3.5-mini (another family) | alike 0.4 to 0.65; adds 0.04 to 0.10 over the better one | 344 | **0.82** | +0.016 (missed on both) |
| Qwen 0.5B | same family: alike at least 0.05 more than the other family | 724 | 0.69 | +0.006 |
| Qwen 3B | the same | 703 | 0.80 | +0.028 |
| Qwen 7B | the same | 351 | 0.81 | +0.063 (+0.027 over the 7B alone) |

The other family is as alike to the 1.5B model as its own larger siblings are, so the forecast that family would matter was wrong. On the 342 looks that three beliefs share, with 0.643 bits to know: the 1.5B model's best single number gives 0.323 (forecast 0.25 to 0.30: above), its four 0.375 (0.36 to 0.38: held), with phi-3.5-mini 0.392 (0.38 to 0.40: held), with the 7B model 0.440 (0.42 to 0.44: held), with both 0.440 (0.43 to 0.46: held). Where the 1.5B model is most sure and wrong, the other family's sureness sits at its 78th percentile (forecast: 80th or higher; the first count gave 82). Matched more strictly, on looks where both beliefs settled on the same sentence, the second adds more (+0.057 for phi-3.5-mini on 218 looks, +0.090 for the 7B on 234) and they are as alike (0.85, 0.82); both matchings are in the record.

**What I take from it.** A weakest link, a product, a count of what is left over and a count of what stands apart are four different rules for combining what one look gave, and together they add less than a hundredth of a bit. A second model reading the same page adds two to six hundredths while about 0.27 are missing. The horizon here belongs to the text both read, and to the place the reader stands when it reads. How the numbers are combined is not what is short.

**The 34 wrong ones it vouched for, read one by one** (my reading, one reader, not a count by rule; 17 marked wrong on questions that have an answer and 17 tricks, by the runs' own marking of the row):

- 12 of the 17 with an answer look right in substance and were lost on marking: a sentence where a name was wanted, "Belgium" where the key says "the Belgians", "1912" from a sentence that says 1912 where the key says "1911-12", and two where the key itself looks wrong.
- 7 are a one-word clash in the same place: "regional" asked where the page says "national", "Emperor" where it says "prince", "the 15th century" for 1519, 1929 for 1930, "over 20" for "the 20", "The Man Godfrey" for "My Man Godfrey", "sometimes" for "typically".
- 3 are the same words in different connections: "19 buses" asked of a sentence with "19 routes, 53 buses"; "the Tyrrhenian Gulf" of "the Gulf of Palermo in the Tyrrhenian Sea"; a cause asked for where the sentence gives it as the effect.
- 7 are tricks where I think a careful person would have answered as the mind did ("the homestead laws" for "the Homestead Acts", the year "all channels" could be watched online).
- 5 are other slips: a time of day given for a date, a general statement given where examples were asked, the wrong part of the right sentence taken as the name, and two I could not class.

So of the 34, about a third are not errors of reading, about a third (the clashes and the connections) are differences that sit at one place and that a second look aimed at that place could see, and a fifth are differences only the person asking could settle.

**A reading, not yet tested: what living things do about "the same, or only like it".** Copying by fit alone gets about one letter in a hundred thousand wrong. Living cells do not get below that by fitting harder. They check again from somewhere else: a second site shaped for the look-alike that destroys what fits it (the double sieve, Fersht 1977), a second step that forgets the first and tests again (kinetic proofreading, Hopfield 1974), a scan for the place where a pair does not sit flat, with the older strand taken as the one to trust (mismatch repair). Each check multiplies the one before because it stands somewhere the first did not. And how much can be held depends on it: without proofreading a genome cannot keep more letters than about one over its error rate (Eigen 1971), which is why the viruses that do not proofread are small. Chemistry met the same thing in the 1820s as isomers: the same atoms with different bonds are a different substance, so what a thing is lies in its connections and a count of its parts cannot tell. Bookkeeping met it in 1494: enter everything twice from opposite sides, and the imbalance shows where the error is.

Read that way, this mind has the template (the world's sentence, kept), the one-way step (settle at the best view and carry the settlement) and the stored background (the asker's start). It does not have the second sieve. The counts above say where a second sieve cannot stand: at the same look. The next practice tries it standing somewhere else: reading back from the answer without the question in view, and judging only what differs. Its forecast is to be written as PREREG/SIEVE-1.md before it runs.

**What this is not.** It is not a gate and it changes nothing the mind does. The rows had been read before. The forecasts were kept in a private log. The reading of the 34 is one reader's, and the paragraph on living things is an analogy that has earned nothing yet.

## 2026-12-06 (later): a second look that stands somewhere else (commit 6cf9baa): it added nothing. The mind can find where a question and the page differ, and cannot say whether the difference matters

Forecast: [PREREG/SIEVE-1.md](PREREG/SIEVE-1.md), written before the run. Record: `RESULT/practice/SIEVE-6cf9baa-qwen-1.5b.json` and its rows. Practice: the looks are those of the two finished frozen runs on real documents that the mind gave at least one chance in five, 787 of them, 443 read right, 224 on trick questions. Nothing the mind does was changed. The same 1.5B model looked again at each from places the first look did not stand, and one control stood where the first look stood and asked the other way round.

| | forecast | counted | |
|---|---|---|---|
| the question read back ends with a question mark | 90% or more | 100% | held |
| it has every content word of the question asked | 5 to 20% | 10% | held |
| seconds a look | 8 to 25 | 5.6 | missed (faster) |
| alike to the mean of the mind's four numbers: `same_q` | 0.15 to 0.45 | 0.36 | held |
| `site` | 0.05 to 0.35 | 0.16 | held |
| `left_site` | 0.15 to 0.50 | 0.09 | missed low |
| `worst_site` | 0.00 to 0.30 | 0.24 | held |
| `back_left` | -0.45 to -0.15 | -0.33 | held |
| `misses`, the control, turned so that higher is better | 0.40 to 0.75 | **-0.61** | missed: the other way round |
| adds, carried, bits a look: `same_q` | +0.005 to +0.030 | -0.002 | missed low |
| `site` | +0.002 to +0.020 | +0.004 | held |
| `left_site` | +0.002 to +0.020 | -0.003 | missed low |
| `worst_site` | -0.002 to +0.012 | +0.000 | held |
| `back_left` | -0.002 to +0.010 | -0.007 | missed low |
| `misses`, the control | -0.002 to +0.012 | +0.015 | above |
| **the five that stand somewhere else, together** | +0.010 to +0.045 | **-0.013** | missed |
| they add more than the control does alone | yes | no | missed |
| the one that adds most | `same_q` | `site` | missed |
| right readings at no more than 30 wrong, with the five together (201 by its own chance) | 198 to 225 | **187** | missed low |
| veto at `site`: tricks stopped, of 17 | 3 to 7 | 3 | held, at the bottom |
| wrong ones on questions that have an answer stopped, of 13 | 1 to 4 | 0 | missed |
| my class "one word differs in the same place", stopped, of 7 | 2 to 5 | 2 | held, at the bottom |
| "same words, other connections", of 3 | 0 to 2 | 0 | held |
| "a careful person would too", of 7 | 0 to 2 | 1 | held |
| "marking", of 12 | 0 to 2 | 0 | held |

The veto at `site` stopped 17 of the 198 right readings to stop 3 of the 17 tricks, which is what a coin weighted the same way would do.

**By the rule written beforehand:** the five together add less than 0.01, so at this size the model is not made a second witness to its own reading by moving where it stands. And the control added more than the best of the five, so the reading from living cells was not borne out here.

**The control did not do what it was asked.** "Does the question ask about anything that what you have just read does not say?" was answered Yes to 91 in 100 at the middle for right readings and 78 for tricks. The model says Yes when the two fit, whichever way round the question is put. Turned the way I intended, the number runs against the other four (-0.61). Used with the sign it has, it is one more reading of the same meter, and that is why it adds a little.

**Two of these had been measured before, and I did not look.** The fifth practice (gates/parts.py, 5 December) had already put "does the question say or assume anything that what you read does not say?" to this model and found it far worse than a coin (0.23), for the reason above. It had also read the question back and asked whether the two questions ask the same thing: the weakest check there (0.71). And the pointing study had already measured, for five beliefs, how surprised the model is by each word of the question asked once it has read the sentence: for 16 of 20 tricks read by hand, one of the three most surprising words is the part that was changed, and that surprise still could not tell a true question from its twin (0.56 to 0.69), because a true question has surprising words too. Had I read my own notes first I would have dropped two arms and forecast lower. What this run adds to those is the measure (bits added to what the mind already has, on the looks it was already close to vouching for, carried from one run to the other) and the three looks at the page with only the differing words in view, which had not been tried.

**What did work is the reading back itself.** Shown only the sentence and the answer, the model writes the page's own version of the question, every time as a question. For six of the ten wrong readings I had classed as differing at one place, the page's version of that place is there to be read: "When did the Mongolian prince Khuden gain temporal power in Tibet?" where "Emperor Khuden" was asked; "a national contemporary dance resource" for "regional"; "typically used for Hokkien" for "sometimes"; "My Man Godfrey" for "The Man Godfrey"; "What causes misunderstandings" where the cause had been asked for the other way round. What failed is every judgment put after it. "Do the two questions ask for exactly the same thing?" gets a No for nearly everything, right readings too (0.18 at the middle, against 0.10 for tricks), because the page's version is worded differently throughout. The differing words put to the sentence alone do pick out a single word that clashes ("Emperor" 0.15, "regional" 0.33), but most questions leave several words over, most of those are the asker's own way of putting it, and a right reading then fails as often as a trick.

**So three studies now say one thing.** The mind can find where a question and the page differ: by where its surprise sits, by reading the question back, sometimes by being asked which words fit worst. It cannot say whether the difference matters. "The homestead laws" and "the Homestead Acts" differ at one place and are the same thing. "Emperor Khuden" and "prince Khuden" differ at one place and are not. Nothing this model reads off itself, from any place it has been stood, separates those two cases.

**Living cells have that case too, and what they do about it is not a third look.** A mismatch between two strands does not say which strand is right. Repair needs a mark that was put there earlier by something else (the older strand is tagged), and where the mark is missing the repair is a coin toss. Read that way, what is short here is the mark and not the proofreader. Three things could hold it, and none of them is this model looking again:

1. **The person asking.** They know what they meant. The mind already hands over a place it cannot vouch for. It could hand over the difference: "you asked about Emperor Khuden; the page says prince Khuden". One bit from them settles it, and the bit can be kept, so the same difference is not asked about twice.
2. **The world's own usage.** If the pages themselves use both wordings for one thing, they are one thing here.
3. **Time.** A fact is known when it has carried. A sameness could be held as provisional and known when it has carried too.

**What this is not.** It is not a gate. It is one model at one size; a larger second reader added six hundredths of a bit at the same look and was not tried here. The classes of the wrong readings are one reader's. And "it can find where" rests on small counts read by hand (16 of 20; 6 of 10), which is the next thing to count properly.

## 2026-12-06 (later): does the page give the question back, whichever piece is taken away? (commit 0863646): as a check, no. What the model wrote into the gaps is the page's own statement

Forecast: [PREREG/PIECES-1.md](PREREG/PIECES-1.md), written before the run. Record: `RESULT/practice/PIECES-0863646-qwen-1.5b.json` and its rows. Practice, on the same 787 looks as SIEVE-1. Nothing the mind does was changed.

**Why it was tried.** SIEVE-1 was built on the wrong thing, and Danny said so, with another reader's replay of the frozen rows beside it (whose counts I checked against the rows: 105 readings vouched for in READS-2, six of them tricks, and an ordering by shared words that does no better than the mind's own). I had written that what a fact is lies in its connections and then tested its parts. A rewording changes the words and keeps what is joined to what; a trick keeps the words and changes one join. So each number, name and content word of the question was left out in turn, the model wrote what belongs in the gap with the sentence and the answer in view, and a program compared what it wrote with what was asked. No yes or no was asked anywhere.

| | forecast | counted | |
|---|---|---|---|
| seconds a look | 4 to 9 | 6.8 | held |
| numbers that come back, right readings | 60 to 85% | 53% | missed low |
| names that come back, right readings | 60 to 85% | 44% | missed low |
| other words that come back, right readings | 35 to 60% | 36% | held, at the bottom |
| numbers that come back, tricks | 40 to 70% | 31% | missed low |
| names that come back, tricks | 50 to 75% | 31% | missed low |
| looks with a clash: right readings | 5 to 15% | **27%** | missed: far too many |
| looks with a clash: tricks | 15 to 35% | 35% | held |
| looks with a clash: wrong, on questions that have an answer | 10 to 30% | 19% | held |
| alike to the mean of four: the share of pieces kept | 0.25 to 0.50 | 0.24 | missed, narrowly |
| alike to the mean of four: a clash | -0.30 to -0.10 | -0.07 | missed |
| adds, carried, bits a look: a clash | +0.003 to +0.025 | -0.009 | missed |
| the share kept | +0.003 to +0.030 | +0.003 | missed, narrowly (0.0028) |
| everything from the pieces together | +0.005 to +0.035 | **-0.019** | missed |
| the copy | -0.003 to +0.015 | -0.002 | held |
| pieces and copy together | +0.005 to +0.040 | -0.011 | missed |
| right readings at no more than 30 wrong, with the pieces (201 by its own chance) | 199 to 218 | 167 | missed low |
| a veto on a clash, among the vouched: right ones stopped, of 198 | 6 to 24 | **43** | missed |
| tricks stopped, of 17 | 3 to 7 | 4 | held |
| wrong ones on questions that have an answer stopped, of 13 | 1 to 4 | 3 | held |
| my class "one word differs in the same place", of 7 | 2 to 4 | 1 | missed |
| "same words, other connections", of 3 | 1 to 2 | 1 | held |
| "a careful person would too", of 7 | 0 to 2 | 1 | held |
| "marking", of 12 | 0 to 2 | 4 | missed |
| the copy leaves every piece alone: right readings | 30 to 60% | 60% | held, at the top |
| the copy leaves every piece alone: tricks | 20 to 50% | 62% | missed: it copies a trick as readily |
| the copy changes a number or a name: right readings | 2 to 10% | 2.9% | held |
| the copy changes a number or a name: tricks | 8 to 25% | 8.0% | held, at the bottom |
| of the ten differing at one place, the page's own word for that place came back | 4 to 7 | 6, by my reading of the record | held |
| "19" taken out of "what transit has 19 buses": what comes back | 53 | "Metrobus has 53 buses." | held |

**By the rule written beforehand: it failed.** A clash, as the program judged it, is 1.27 times as common among tricks as among right readings, where the rule asked for one and a half. A veto on it would have stopped 43 of the 198 right readings the mind vouched for to stop 7 of the 30 wrong ones. As a check, as built, it is worse than nothing, and adding its numbers to the mind's makes the ordering worse (167 right readings at no more than 30 wrong, from 201).

**What was written into the gaps, read from the record.** Asked for the words that belong in a gap, the model mostly wrote a whole statement, and the statement is the page's:

- "What transit has ____ buses?" got "Metrobus has 53 buses." and "What transit has 19 ____?" got "Metrobus has 19 routes." Those are the two joins of that sentence, one at a time.
- "the 15th century" taken out got "16th" (the page says 1519). "regional" taken out got "The institute is a national contemporary dance resource." "sometimes" taken out got "Hokkien is typically written using Chinese characters". Asked to write the question again, it wrote "What year was My Man Godfrey made?" where "The Man Godfrey" was asked.
- It did not come back for "over 20" (it wrote "over 20"), for "Emperor Khuden" (it wrote the answer again), for "the Tyrrhenian Gulf", or for the cause asked the wrong way round.

So for six of the ten the page's own word for the differing place is in what it wrote, as forecast, and the forecast for the one in the picture I had drawn for Danny held to the letter.

**Why the check still failed, as far as I can tell after the fact.** Two things, and I cannot weigh them against each other on these looks without fooling myself.

1. *My program judged badly.* It expected a few words and got statements, so a statement with any capital in it counted as "another name". The label of the page, which the prompt shows in brackets, came back as an answer ("YouTube#27" for the year 2007, "Infection#2" for "Diseases"). Ten tokens cut statements short ("After a bill is delivered to the Office of the", which was on its way to the Office of the Federal Register, the OFR that was asked). Misspelt questions ("Charles Towe", "Lorrain-Alscace") came back spelt right and were counted as changed.
2. *The model writes the wrong piece often enough by itself.* For "What was ____ market share at the end of 2006?" with the answer 13.9% it wrote "HP's", from a sentence that gives Dell's 13.9% and HP's 17.4%. A number came back for only about half of the right readings.

**Exploration, not a result.** Judging the number pieces again after seeing them (the label stripped; "kept" if the asked number is anywhere in what was written, "changed" if another number is that the question does not have): a changed number in 11 of the 68 right readings that have a number piece (16%) and in 13 of 36 such tricks (36%); among the vouched, 5 of 34 and 3 of 5. That is the same looks judged twice, the second time knowing how the first came out, on a seventh of the looks. It is a reason to count numbers properly on other looks, with a forecast, and nothing more.

**Two counts made beside it, forecasts kept in the working log and not here** (the same weakness as before). A name or number of the asked question that the free reading back of SIEVE-1 does not have: 38% of right readings and 52% of tricks (forecast 25 to 40 and 45 to 65: held), worth -0.004 bits a look carried (forecast +0.003 to +0.020: missed). And the thought that sentences holding many joins are where the mind goes wrong: among the 228 it vouched for, the half whose sentence holds more numbers and names is wrong 14.2% of the time against 12.2% (forecast: one and a half times or more; missed), and by length 13.2% against 13.2% (missed). That thought is dropped.

**What I take from the night's eleven counts and two practices together.** Every way tried of getting a better verdict out of the model on its own reading has come back empty: four numbers, a fifth, a second model, three second looks, and now a program's judgment of what it wrote. Every time it was asked instead to write what the page says, it did: the answer (which is how the mind reads), the place, the question read back, and now the join a gap belongs to. It is a good witness and a poor judge. A program can judge its testimony only where the comparison is exact: the same place (which is what the one mind is built on), and perhaps the same number. Whether "laws" is "Acts" is in neither the page nor the model.

**What this is not.** Not a gate, and not a fair trial of the idea either way: the measure written beforehand failed, and my reading of why is a reading after the fact by the person who wanted it to work. SQuAD's wrong ones are also a poor place to look for one mechanism: of the 34 the mind vouched for wrongly, by my reading 12 are marking and 7 are tricks a careful person would fall for. A place where the truth is exact and the only difference between a true question and a false one is a swapped join does not exist in this repository yet. The towns have one join to a sentence.

## 2026-12-06 (later): same words, another join, in a town (commit 8cb6ede): the mind was not fooled once, and I had drawn it wrong. What it loses is at the other end

Forecast: [PREREG/SWAP-1.md](PREREG/SWAP-1.md), written before the run. Record: `RESULT/practice/SWAP-8cb6ede-qwen-1.5b.json` and its rows. Practice: eight towns in which every place has one sentence holding two joins of the same kind ("The Selwyn gymnasium has 32 rooms and 24 staff."), 448 questions whose right outcome is exact. The one mind as `wake ask` runs it, the 1.5B model, files there, nothing held. Then each piece of each question taken away at the place's own sentence, judged by the second rule.

| | forecast | counted | |
|---|---|---|---|
| **the mind.** value questions said right, of 128 | 100 to 125 | 120, none wrong | held |
| value questions answered with the other join's value | 0 to 10 | 0 | held |
| place questions ("which place has 32 rooms?") said right, of 128 | 77 to 118 | 67, none wrong, 61 could not tell | missed low |
| reworded questions said right, of 64 | 26 to 55 | 24, none wrong | missed low, by two |
| **swapped questions ("which place has 32 staff?") vouched for, of 128** | 35 to 100 | **0** | missed: not once |
| it vouches for a swapped question at least half as often as it rightly answers a place question | yes | no | missed |
| **a piece taken away.** swapped: the page's own value came back where the swapped one was taken out | 65 to 95% | 96.9% (124 of 128) | above |
| swapped: a clash | 60 to 95% | 96.9% | above |
| place and reworded (true): a clash | 0 to 12% | 0 of 192 | held |
| value (true): a clash | 0 to 8% | 0 of 128 | held |
| numbers and names that come back kept, true questions | 80 to 100% | 98 to 100% | held |
| the form with people's names is the weakest of the five on swapped questions | yes | no: the hours (90.6%), then people (93.8%), the other three 100% | missed |
| **together.** of the swapped questions the mind vouched for, a clash stops | 60 to 95% | there were none to stop | cannot be counted |
| of the true questions the mind vouched for, a clash stops | 0 to 10% | 0 of 211 | held |

**By the rule written beforehand:** the mind is rarely fooled (the rule said fewer than 20 of 128; it was 0), so it is not blind to a join in plain text, the traps on real pages are about something else, and the picture I drew for Danny, in which the mind compares words and misses the line between them, is wrong about this mind. The reason I gave in PREREG/PIECES-1.md ("likeness is the same under a change of join") is wrong for the same reason. On the form closest to the bus sentence it answered "which place has 32 rooms?" 22 times in 32 and "which place has 32 staff?" never.

**The instrument, in plain text, is nearly exact.** With a number or a name taken out of a swapped question the model wrote the sentence's own value 124 times in 128 ("Which place has ____ staff?" got "The Selwyn gymnasium has 24 staff."), and it never put another value into a true question, 320 times out of 320. A rewording did not trouble it at all: "At which place are there 32 rooms?" got 32 back every time. The four swaps it missed are a limit of the rule and not of the model: it wrote the whole sentence, so the value asked about was "anywhere in what was written".

**What the mind loses in a town is at the other end.** It said nothing wrong in 448 questions. It also would not vouch for 61 of the 128 true "which place" questions, or for 40 of the 64 reworded ones. For every one of those the piece taken away says the join is the page's.

**What this turns over.** All night I looked at the wrong readings the mind vouches for, because traps are vivid, and so did the reader whose analysis Danny sent. Counted, the other side is the large one everywhere: on real pages 245 of the 443 right readings near the line are not vouched for, against 30 wrong ones vouched for of which about a dozen are real; in the lives the weak cell is the same question in other words (64 of 96 in the sixth frozen life); and here, with nothing else in the way, it is 101 true questions refused and no false one accepted. The mind does not believe look-alikes. It cannot tell a rewording from a change, so it refuses both. The first problem Danny set, deciding when two histories are the same state, is this one, and the error is on the side of not merging.

That changes what a piece taken away is for. I built it as a veto. In plain text there is nothing for it to veto. What it can do there is the opposite: say that a question in other words is still the page's join, because every number and name of it came back from that place. It tells a rewording (no clash in 64, the value kept in all) from a swap (a clash in 124 of 128) where there is a number or a name to give back.

**What was not recorded, and should have been.** The rows do not hold what the mind looked at when it could not tell, so I cannot say whether it lets a true "which place" question go when it points or when it weighs. The next practice has to record that.

**What this is not.** Five made-up sentence forms in a town, with the place's own sentence handed to the instrument. On real pages the same instrument, with a cruder rule and a shorter leash, gave a number back for only half of the right readings (PIECES-1). Nothing here says it can be made to work there, and nothing here has put it inside the mind.

## 2026-12-06 (later): the licence inside the mind (commit c233ac0): it failed, and made the mind worse. Its own four numbers already tell a rewording from a change

Forecast: [PREREG/SWAP-2.md](PREREG/SWAP-2.md), written before the run. Records: `RESULT/practice/SWAP-c233ac0-qwen-1.5b.measure.json`, `...licence.json` and their rows. Practice: eight new towns of two-join sentences, 640 questions (true, reworded, swapped, and about something the sentence does not speak of). The pieces of each question were taken away by the mind itself at the sentence it read. One arm wrote down what came back and decided as before; one acted on it.

| | forecast | counted | |
|---|---|---|---|
| **the mind as it is.** value said right, of 128 | 112 to 126 | 119, none wrong | held |
| place said right, of 128 | 55 to 80 | 63, none wrong | held |
| reworded said right, of 128 | 30 to 60 | 25, none wrong | missed low |
| swapped vouched for, of 128 | 0 to 3 | 0 | held |
| absent vouched for, of 128 | 0 to 7 | 1 (said from belief, not from a reading) | held |
| of the true questions it would not vouch for, stopped at the place's own sentence, weighed under the line | 60% or more | 69% (123 of 177); the rest read the answer in another sentence of the place's page | held |
| **at the place's own sentence.** place: every number and name came back | 85 to 100% | 96% | held |
| reworded: every number and name came back | 75 to 100% | 87% | held |
| swapped: a clash | 85 to 100% | 90% | held |
| **absent, asking for the place: every number and name came back** (the hole) | 50 to 95% | 70% | held |
| absent, asking for a value: every number and name came back | 80 to 100% | 60% | missed low |
| **two words that differ.** from reworded questions: said to mean the same | 45 to 85% | **none of 80** (0.03 at the middle) | missed |
| from absent questions: said to mean the same | 15 to 55% | none of 81 (0.01 to 0.02) | missed |
| a rewording ranked above another thing | 0.60 to 0.85 | 0.604 | held, at the bottom |
| **licence A**, counted from the measure arm. place said right, of 128 | 105 to 128 | 113, and 1 wrong | held |
| reworded said right, of 128 | 85 to 125 | 80 | missed low |
| swapped vouched for | 0 to 6 | **21** | missed |
| absent vouched for, of 128 | 60 to 120 | **82** | held: the hole is real |
| **licence B**, counted from the measure arm. place said right | 95 to 125 | 90, and 1 wrong | missed low |
| reworded said right | 55 to 105 | **30**, and 3 wrong | missed low |
| value said right | 115 to 128 | 120 | held |
| swapped vouched for | 0 to 4 | 7 | missed |
| absent vouched for, of 128 | 10 to 65 | 22 | held |
| anything said wrong on a true question, any rule | 0 to 4 | 4 under B, 1 under A | held, at the top |
| the licence arm against licence B counted from the measure arm | the same to within 3 in every cell | within 1 in every cell | held |

**By the rules written beforehand.** Licence A is fooled by 82 of the 128 questions about something absent, so the hole I saw before building it is real. Licence B is fooled by 29 of the 256 false questions, more than one in ten, so by its rule the pair of words is where it fails. And it does not do what it was for: it brings back 5 reworded questions (25 to 30) and says 3 of them wrongly.

**The mind as it is had all of this right.** It vouched for none of the swapped questions, for one of the 128 absent ones (and that one from belief), and said nothing wrong on a true question. Every reading the licence carried to the line and should not have was one the four numbers had put between 0.01 and 0.5. The licence made the mind worse on every count that bears on whether it can be trusted.

**Why it failed, from the rows.**

- *Inside the mind, what is written into a gap is not the page speaking.* The mind's own answer to a "which place" question is usually a whole statement that repeats what the question claims ("The Ostley theatre has 60 visitors.", of a page that says no such thing). With that answer in view the model writes the question's own words back into the gap, so every piece "comes back". In SWAP-1 the instrument had been handed a clean answer, the place's name and nothing else, and it was nearly exact. A second look that reads the first look's answer is not a second look. I wrote that sentence in the observer page about two paragraphs days ago and did not apply it here.
- *It reads a join one way and not the other.* For true questions asking for a value ("How many staff does the place have?", answer 31) the gap at "staff" came back as "rooms" nine times.
- *Asked whether two words mean the same thing, the model says no to everything.* "close" and "closes" got 0.14, "people" and "staff" 0.01, "built" and "rebuilt" 0.03. Whether that is this model or the bare way I put the question I cannot say from this run. As asked, it is no use.

**Counted afterwards, with no forecast: the mind's own chance, in these towns.** Taking for each question the look it gave the most chance:

| kind of question | the chance it gave, at the middle |
|---|---|
| value (true) | 0.87 |
| place (true) | 0.77 |
| reworded (true) | 0.71 |
| swapped | 0.19 |
| absent, asking for the place | 0.11 |
| absent, asking for a value | 0.01 |

Its chance ranks a right reading above a wrong or false one **0.986** of the time here (on real pages, counted the same way on the two frozen runs: 0.919). And it is honest about what it does not say: of 106 readings it gave between 0.60 and 0.75, 92% were right; of 24 between 0.50 and 0.60, 62%; of 207 at 0.75 or more, every one. With the line at 0.60 where it was asked for 0.75 it would have said 128 value questions, 106 place questions and 70 reworded ones rightly, and 9 false ones.

**What I take from it.** In plain text the mind already tells a rewording from a change, with the four numbers it has had all along. A rewording costs it about a bit, so reworded true readings land just under the line it was asked to hold, and it does what it was asked: it does not say them. That is not blindness and not a failure to merge. It is where the line is, and the line belongs to the person asking: a place it will not vouch for is handed over, and a yes moves where its unit starts (ASKER-1). Nothing I put beside its four numbers tonight did better than they do: not a veto among them, a product, another model, three second looks, a program judging what it wrote, or this licence, which did a good deal worse.

What is still open is on real pages, where its ranking is 0.919 and not 0.986. That difference is what the night did not close.

**What this is not.** Not a frozen result and not real text. The count of the mind's own chance was made after the run, with no forecast, on the same rows. The setting stays in `wake/pointer.py`, off, so that this practice can be run again; it has earned no place in the mind and should come out.

## 2026-12-06 (later): a correction to the entry above, from Danny's reading of the rows. The 0.986 ranked only readings that were already at the right sentence

I wrote that in plain text the mind's four numbers already tell a rewording from a change, and that what it refuses it refuses because of where the line is. Danny read the pushed rows and found what that averaged away. His counts, which I ran against the rows and which hold:

- Pair each reworded true question with the false question that uses the same name or number in another role. The mind ranks the true one higher in **108 of 128** pairs. My 0.986 set right readings against wrong and false ones. A true question whose answering sentence was never weighed has no right reading, so it was not among the right ones at all. It measured the verifier where the right sentence had already been found, and I read it as the mind.
- In **17 of the 20** pairs it gets the wrong way round, it reached the right page and never weighed the sentence that answers. Where both readings were at that sentence the true one won 77 of 80 (83 of 86 by my matching of sentences).
- Rewording costs 0.86 of a bit at the middle against the matched literal question by his count, so that part of what I wrote stands.
- The line is not the cure. At 0.60 it releases 97 right and 9 wrong in the towns. On the two frozen runs on real documents it releases 91 right and 43 wrong by his replay (96 to 100 right and 36 or 37 wrong by mine, depending on which readings are counted). Among the questions newly released in READS-2 that can be answered, 46 of 48 were right where the sentence was the annotated one and 1 of 5 where it was another (48 of 50 and 2 of 6 by my replay; the same pattern), and 12 that cannot be answered came through as well.

**The mechanism, in the rows.** A page is read by writing an answer, and the sentence weighed is the sentence that answer was read in. Asked "Which place employs 52 people?" with the page in view, the mind wrote "Tarn", the name of the town, which stands in the sentences either side of the one that matters. So it weighed a sentence about the town. 54 of the 256 true "which place" and reworded questions never had the answering sentence weighed: 49 from a wrong first answer and 5 from a right answer placed in another sentence. No line reaches those.

**Where the questions that can be answered went on real pages** (the two frozen runs, 640 questions; counted now from their rows and the paragraphs of their spent articles, with no forecast):

| | questions | |
|---|---|---|
| said right | 194 | 30% |
| said wrong | 17 | 3% |
| at the annotated sentence, read right, under the line | 252 | 39% |
| at the annotated sentence, read wrong, under the line | 56 | 9% |
| its paragraph read, the annotated sentence never weighed | 45 | 7% |
| its paragraph never read | 76 | 12% |

So the loss Danny found in the towns is on real pages too, and there it is the small one. Finding the paragraph loses more, and the largest by far is still a right reading at the right sentence that is not vouched for.

**What is run next, on his call** ([PREREG/SECOND-1.md](PREREG/SECOND-1.md)): the line held at 3 in 4, the licence off, and one more sentence of the same page, chosen from the question and the page with the first answer hidden, read alone with the same verifier in place of the next page. Towns with the answering sentence first, in the middle and last, and forty articles no practice has read. Three counts kept apart: found the right sentence, gave the right answer, vouched for a false one. My forecast is that it cures the towns and comes out level on real pages.

## 2026-12-06 (later): one more sentence of the same page, where the question itself points (commit 8d99dfc): in the towns it finds the sentence and stops at the line. On real pages it costs more than it finds. It stays off

Forecast: [PREREG/SECOND-1.md](PREREG/SECOND-1.md), written before the run, with two additions made while it ran (the second after I had read twenty-one log lines of one town of the arm without the setting; it says so). Records: `RESULT/practice/SECOND-8d99dfc-qwen-1.5b.json` as the machines counted it, `.recount.json`, `.stages.json`, `_towns_rows.jsonl`, `DOCS-8d99dfc-second-pages.off` and `.on` with their rows, and `RANK-8d99dfc-practice-13.json`.

Practice, on Danny's call. The line held at 3 in 4 and the licence off. Two minds met the same questions with two readings at most: the one mind as it is, and the same with `point={"second": True}`, which, when a reading is not vouched for, reads alone the sentence the question itself points at on that page (by its words, the first answer not shown) in place of the next page. Eight new towns whose pages are five sentences, with the answering sentence first, in the middle or last (640 questions). Forty articles no practice had read (800 questions).

**A mistake in my count, found because two of my own scripts disagreed.** The count pairs the two arms question by question, and I paired by the question's id. On real pages 12 ids occur twice: a question is asked in its own article's part, and again in another part as a question about another article. So 12 questions were set beside the wrong twin. Paired by part and id ([gates/second.py](gates/second.py), `recount`, from the rows the run left), every paired count below came out as it was, and "the first reading the same in both arms" went from 0.985 to 1.0. The counts for each arm alone were never affected. The record the machines wrote is kept as it is, beside the recount.

**Towns** (640 questions, 384 that can be answered).

| | forecast | counted | |
|---|---|---|---|
| as it is: found the right sentence, of 384 | 300 to 350 | **374** | missed, high |
| gave the right answer, of 384 | 170 to 225 | **267** | missed, high |
| vouched for a false one, of 640 | 0 to 4 | 3 | held |
| readings a question | 1.5 to 1.75 | 1.51 | held |
| with it: found the right sentence, of 384 | 370 to 384 | 384 | held |
| right answers it has and the mind as it is has not | 10 to 42 | **2** | missed |
| right answers the mind as it is has and it has not | 0 to 4 | 0 | held |
| vouched for a false one, more than as it is | 0 to 3 | 0 | held |
| first reading missed the sentence and one was read alone: it was the right sentence | 90% or more | 10 of 10 | held |
| of those, vouched for and right | 20 to 55% | 2 of 10 | held, at the bottom |
| readings a question, more than as it is | 0.02 to 0.25 | 0.00 | missed |
| the first reading the same in both arms | 97% or more | 100% | held |
| where both made as many readings: the gain in right answers | at least half of the whole | 2 of 2 | held |
| with it, found the right sentence, by where it stands | within 4 points | 100, 100, 100 | held |
| as it is, found least often | in the middle (a guess) | first 98.4, middle 97.0, last 96.8 | missed: it does not depend on where |
| in front of the asker, as it is, of 384 | 285 to 345 | 374 | missed, high |
| in front of the asker, with it, of 384 | 360 to 384 | 384 | held |

**Real pages** (800 questions, 320 that can be answered).

| | forecast | counted | |
|---|---|---|---|
| as it is: found the right sentence, of 320 | 235 to 272 | 249 | held |
| gave the right answer, of 320 | 80 to 112 | 100 | held |
| vouched for a false one, of 800 | 8 to 26 | 11 | held |
| found the right sentence: with it and not without | 8 to 24 | **6** | missed |
| without it and not with | 6 to 20 | 13 | held |
| right answers: with it and not without | 2 to 10 | **1** | missed |
| without it and not with | 3 to 11 | 4 | held |
| the net in right answers | -8 to +4 | **-3** (100 to 97) | held |
| a false one: the net | 0 to +12 | **+3** (11 to 14) | held |
| questions for which a second sentence is read, of 800 | 250 to 400 | 287 | held |
| of the 320 that can be answered | 60 to 120, the annotated one for 6 to 20 | 91, and 6 | held |
| sentences read alone that were vouched for | 6 to 25, and 40 to 75% right | **4, and 1 right** | missed |
| readings a question | the same to within 0.05 | 1.88 and 1.88 | held |
| tokens a question | 10 to 35% fewer with it | 1,124 and 1,067: 5% fewer | missed |
| the first reading the same in both arms | 97% or more | 100% | held |
| found, by where it stands: no place differs between the arms by more than 8 points | 8 or less | first 77.1 to 70.8, inside 75.6 to 76.3, last 82.1 to 78.6 | held |
| counted, only where the page can answer: second sentences read | 90 to 180 | 133 | held |
| the net in right answers | -5 to +5 | 0 | held |
| a false one: the net | -1 to +8 | +3 | held |
| counted, one reading more: the net in right answers | +1 to +10 | +1 | held, at the bottom |
| a false one: the net | +1 to +14 | +3 | held |
| tokens a question | 5 to 20% more | 14% more | held |
| in front of the asker, as it is, of 320 | 225 to 255 | 242 | held |
| in front of the asker, with it: the net | -8 to +8 | **-9** (5 gained, 14 lost) | missed by one |
| cannot be answered, something handed over, of 480 | within 20 of each other | 140 and 139 | held |

**What was asked of it** (written before): more right answers than a coin would give one time in ten, and no more than one further false one for three further right ones. Neither was met. By the rule it stays off, and what `wake ask` runs does not change.

**Stage by stage, which is the number Danny said he would look for** (the forecast's second addition; `gates.second stages`). When the setting finds a sentence the mind as it is did not, does a right answer come of it?

| real pages, questions that can be answered | forecast | counted | |
|---|---|---|---|
| newly found with the setting | 8 to 24 | 6 | missed |
| of those, read right at that sentence (the strict scorer) | 50 to 80% | 2 of 6 | missed |
| of those, vouched for and right | 10 to 40% of the newly found | 1 of 6 | held |
| of those read right and not vouched for, handed over | 60% or more | 1 of 1 | held |
| found only without the setting (given up with the second page) | 6 to 20 | 13 | held |
| of those, vouched for and right, without it | 25 to 55% | 4 of 13 | held |
| the right sentence shown with a right reading of it: the net | -8 to +8 | **-10** (210 to 200) | missed |

| every stage, of 320 | as it is | with it | with it and not without | without it and not with |
|---|---|---|---|---|
| a reading at the annotated sentence | 249 | 242 | 6 | 13 |
| read right there | 214 | 205 | 2 | 11 |
| vouched for and right | 95 | 92 | 1 | 4 |
| shown to the asker | 242 | 233 | 5 | 14 |
| shown with a right reading | 210 | 200 | 2 | 12 |

So the answer to his question is one in six, and the gain stopped before the line more than at it. The reach was small to begin with: for 16 of the 320 the first page was the right paragraph and the first reading was somewhere else in it. The question's words pointed at the annotated sentence for 6 of the 16. Read by hand, those six: three were read right alone (one stayed under the line at 0.34, one was vouched for and the scorer accepts it, one was vouched for and is right though the scorer wants more of the sentence); two were misread ("How long had the squirrel been listed?" of "listed since 1985" got "17 years"); and one was never a miss at all, because the page is cut into sentences at "Clinton v." and the mind's right answer, "Clinton v. City of New York", was placed in the second half. Against that, 13 questions found their sentence on the second page without the setting, 11 of them read right there.

In the towns the same count is clean: 10 newly found, all 10 read right alone, 2 vouched for. The other 8 were given 0.22 to 0.71. There the gain stops at the line and nowhere else.

**What I got wrong.**

1. *The towns.* I built them around the failure I had read in SWAP-2's rows, and in these towns it hardly happened. The mind as it is found the answering sentence for 374 of 384 questions, against 330 of 384 there. Its first answer was the town's name for 12 of the 256 "which place" and reworded questions, against 51 of 256 there. Same model, same five forms of sentence, same questions. The difference is the page: five sentences in place of three. The 12 sit on 8 of the 64 pages, the 51 on 25, and in both runs most are questions about opening hours and about who manages or designed a place (39 of the 51, 9 of the 12). So how often the first answer is drawn away depends on what stands around the sentence, in a way I do not understand and did not test for. My reading of the mechanism was right, each time it occurred (10 of 10 found, 10 of 10 read right). My reading of how common it is came from one layout of my own making. The forecast of 10 to 42 further right answers failed on that.
2. *The reach on real pages.* I forecast 8 to 24 newly found from the frozen rows. It was 6.
3. *A sentence read alone.* I forecast that a newly found sentence would be read right 50 to 80% of the time. Two of six by the scorer, three of six by hand.
4. *Tokens.* 5% fewer, where I said 10 to 35%.
5. *Where the sentence stands.* I guessed the middle of the page would be found least. It makes no difference.

**What the run shows.**

- **Finding the sentence was not what was short.** In the towns the question's own words find it every time the first answer is drawn away. On real pages there were 16 chances in 320 and it took 6.
- **A second sentence is bought with the second page, and the second page is worth more.** Thirteen finds given up, eleven read right, four vouched for and right. Six finds made, two read right, one vouched for and right.
- **Even as a reading more, it does not pay.** Counted as the sentence and then the next page as well, it adds 1 right answer and 3 false ones for 14% more tokens.
- **A sentence read alone is a poorer reading than the sentence an answer was read in with the page in view.** 287 sentences were read alone on real pages and 4 were vouched for. By hand: one is right; one is right and the scorer calls it wrong; one gives a different cause than the annotated one (asked what can cause inflammatory diarrhea, of the sentence before, it said damage to the mucosal lining, at 0.79, where the mind's first reading had the annotated answer at 0.22); and one is a trick. "When did St1 and Reitan Group announce an agreement?" was put to "On 27 August 2007, Royal Dutch Shell and Reitan Group ... announced an agreement" and it vouched for "27 August 2007" at **0.94**. With the page in view its first reading had gone to another sentence and given 0.09. So where the model's answer lands when it can see the page is itself testimony about which sentence is about the question, and choosing the sentence by the question's words sets that aside and leaves the four numbers alone with a near twin, which is the one thing they cannot tell. (The ninth practice had this in one line: words in common are likeness, which is the mistake itself.)
- **In the towns the mind was fooled by three swapped questions of 128**, both arms alike, at the first reading: "Which place has 51 staff?" got "The Aldous bathhouse has 51 staff." at 0.75 to 0.80, all three of the rooms-and-staff form. In SWAP-1 and SWAP-2 it was none of 128 each. So that count is 3 in 384 over three runs, not none.

**Where the questions that can be answered went on these forty articles**, the mind as it is, the same count as for the frozen runs:

| | questions | |
|---|---|---|
| said right | 100 | 31% |
| said wrong | 7 | 2% |
| read right at the annotated sentence, under the line | 118 (115 handed over) | 37% |
| at the annotated sentence, misread | 29 | 9% |
| its paragraph read, the annotated sentence never weighed | 17 | 5% |
| its paragraph never read | 49 | 15% |

With the setting the last two rows become 11 and 62: six sentences found, thirteen paragraphs given up.

**The paragraph is the larger loss of finding, and more pages have never been tried on real text.** Counted now, without a model and with no forecast ([gates/docs.py](gates/docs.py), `rank`): the search by likeness puts a question's own paragraph first for 244 of the 320, second for 26, third for 16, fourth or fifth for 13, sixth to tenth for 11, and lower for 10. Of the 49 whose paragraph the mind never read, it stood third for 16 and fourth or fifth for 13. A part has 145 to 203 pages. "Two looks, not three" was settled in the third practice, in towns, where a third page was never once right. On real pages nobody has counted what a third page finds or what it costs in false ones: every page read for a trick or for a question about another article is a chance to be fooled and nothing else.

**What this is not.** Not a frozen result. One model at one size. The towns are made-up text, and this run showed that what happens in them can turn on their layout. The readings by hand are one reader's. The scorer on real pages counts some right answers wrong, the same for both arms. The two minds counted and not run are exact, since the first reading was the same in every one of the 800 questions, but they were not run. The forty articles are now in use ([gates/seen_articles.json](gates/seen_articles.json), `practice-13`): they are new to nothing.

## 2026-12-06 (later): a reading of the weekend, from Danny's axiom, written before VIEW-1. Not a result

Danny asked for the whole thing to be thought through from associativity: a bounded observer, a world it lives in, and a question about it. This is the reading I gave him. It earns nothing until a count agrees with it, and [PREREG/VIEW-1.md](PREREG/VIEW-1.md) is the first count.

**What the axiom gives.** If the order and grouping in which evidence is met must not change what is concluded, evidence adds as odds. That is Cox's theorem, from the same equation Aczel solved, and it is already the arithmetic here ([wake/odds.py](wake/odds.py)). The rule cannot check two things for itself:

- **The same thing.** Evidence may be added only about the same join: the same participants in the same roles.
- **Another history.** Views may be added only if they did not come from the same place.

**What the weekend looks like read that way.**

| what happened | which condition |
|---|---|
| the same model looking again from elsewhere added nothing (SIEVE-1, PIECES-1, the count of witnesses) | another history: it was not one |
| the licence counted the echo of the mind's own answer (SWAP-2) | another history: it was not one |
| St1: evidence about one company's agreement was added to a claim about another's, at 0.9986 (SECOND-1) | the same thing: it was not |
| true questions in other words were lost under the line | the same thing: it was, and was not known to be |
| the asker's yes moved the start by two bits and the count came out as the chances said (ASKER-1) | another history: it was one |

**What it says about state.** Associativity is also what lets a stretch of history be summed up and the sums merged later in any grouping. A bounded observer cannot hold its history and can hold that sum. So the weights can stay fixed and plain, and what makes a mind this person's is state: the world's own sentences, where each was read, and what the person said yes and no to. The present here already is that, at the grain of a sentence.

**The map.** An observer has four places evidence can come from: what it is (belief), what it kept, the world now, and another observer. A fifth thing is not a source: the same facts laid out as joins, which turns "is this the same thing?" from an opinion into a lookup. Each piece of a question then meets the world's join in one of four ways: the same, a different one, not spoken of, or the same in other words. SWAP-2's four kinds of question were these four. With the join written down a program settles three. The fourth takes another history once, and then it is state.

**What it does not give.** The rule and not the content: nothing in it tells St1 from Shell. No new witness: four numbers from one look are two, counted. And whether a 1.5B model can write down a sentence's participants on real text, before any claim is shown, is not known. VIEW-1 counts that.

## 2026-12-06 (later): what the check can see, and the page's participants written down first (commit dee459c): the paragraph makes the check stricter and no sharper, St1 is rare, and my way of having the page written down failed three times in four

Forecast: [PREREG/VIEW-1.md](PREREG/VIEW-1.md), written before the run. Record: `RESULT/practice/VIEW-dee459c-qwen-1.5b.json` and its rows. Practice, on Danny's call, with the frame in the entry above. People's own questions about the forty articles of SECOND-1: 640 of them, 160 true and 160 tricks of each of two kinds told apart by code (the question names something the sentence lacks and the paragraph holds elsewhere; or the sentence holds every name and number of the question). Each was put to the one sentence that came with it, read by the mind by itself as SECOND-1's second reading was. That answer and that sentence were then held fixed.

**The reading alone.**

| | forecast | counted | |
|---|---|---|---|
| true questions read right, all in it | 110 to 140 of 160 | 130 | held |
| named elsewhere | 95 to 135 of 160 | 120 | held |
| tricks answered with the lookalike | 70 to 130 of 160, each kind | 99 and 81 | held |
| true claims vouched for, of those read right | 40 to 70% | **34%** (84 of 250) | missed, low |
| tricks vouched for, of 320 | 16 to 60 | **4** | missed: far fewer |
| true above false (0.5 is a coin) | 0.78 to 0.92 | 0.894 | held |

**St1 is rare.** Put to the very sentence each trick was written around, the mind vouched for 4 tricks in 320, one of them of the kind St1 is. Asked whether the sentence says the claim, the model's yes sits at 0.99 at the middle for true claims and at 0.18 for tricks. The St1 question itself is in this run. People wrote it around the other sentence, the one about the sale to St1, and there the mind said "October 2010" and gave it 0.13. What fooled it in SECOND-1 was the sentence that shares the most words with the question, which is where a check that reads likeness is weakest, and the question's own words had been used to choose it.

**1. What the check sees**, the same answer at the same sentence. Vouched for at 3 in 4:

| | alone | marked | in place | alone, with the paragraph's "can" |
|---|---|---|---|---|
| true claims, of 250 | 84 | 57 | **35** | 90 |
| tricks, of 320 | 4 | 2 | 1 | 3 |
| true questions misread, of 70 | 4 | 1 | 0 | 4 |
| true above false | 0.894 | 0.893 | 0.908 | 0.912 |
| false ones among the 92 given most chance | 8 | 6 | 9 | 7 |

| | forecast | counted | |
|---|---|---|---|
| marked against alone, vouched for | within 6 points | true claims 34% to 23% | missed |
| tricks vouched for in place, as a share of alone | 70 to 115% | 1 of 4 | missed, on four |
| tricks named elsewhere, the same | 60 to 125% | 0 of 1 | missed, on one |
| true claims vouched for in place, as a share of alone | 85 to 115% | **42%** | missed |
| named elsewhere, true claims: in place against alone | 0 to 12 points more | 12.5 points fewer | missed, the other way |
| true above false, in place less alone | -0.03 to +0.03 | +0.014 | held |
| alone with the paragraph's "can": tricks, as a share of alone | 60 to 100% | 3 of 4 | held |

Neither outcome I wrote down is the one that came. I said either the paragraph would stop the tricks and keep the true claims, or both views would vouch for the swap. What happened is that with the paragraph in view the check that sees the answer says a weaker yes to everything: for true claims its yes is 0.97 or more three times in four alone, and one time in eleven in place. So at a fixed line it vouches for fewer of everything, and when the same number are taken from the top of each view the count of false ones is the same (8, 6, 9, 7). The paragraph makes the check stricter. It does not make it sharper. One case does show what Danny was after: asked where the Jules Rimet trophy was displayed, of a sentence about another trophy, the mind gave 0.77 alone and 0.17 in place. It is one case.

The eight false ones vouched for alone, read by hand: four tricks, each a true near twin ("When did Alexander attack Punjab?" of "Alexander left Punjab in 326 B.C."; "professional life" where the page says "personal life"; "in September 2012" where the page says "as of"; the trophy). And four true questions the scorer calls misread, of which two are right ("15" for "fifteen"; "minority enrollment returned to pre-1996 levels") and two are partly right.

**2. Written before any claim. The instrument failed, and it is my prompt that failed.** With the paragraph in view and the sentence marked, the model was asked to write that sentence again so that it stands by itself. What it wrote, for the 640:

| what it wrote | |
|---|---|
| the marked sentence, unchanged | 59 |
| the marked sentence, rewritten | 88 |
| the marked sentence and more of the paragraph before or after it | 231 |
| another sentence of the paragraph | 102 |
| something else: a summary, part of another sentence | 160 |

So it did what was asked 147 times in 640. Every count the forecast made of this half is therefore a count of something else, mostly of how much of the paragraph came out in 160 tokens, and all but one of them missed:

| | forecast | counted | |
|---|---|---|---|
| all in it: written alone it still holds every name and number of the question | 88% or more | 72% and 75% | missed |
| writing it again lost a name or number of its own | 8 to 30% of sentences | 39% | missed |
| named elsewhere, true claims: it now holds every name and number | 25 to 55% | 63% | missed |
| named elsewhere, tricks | 5 to 25% | 51% | missed |
| true at least twice as often as tricks | yes | 1.25 times | missed |
| tricks named elsewhere vouched for alone, stopped when the names are asked for | 75 to 95% | 1 of 1 | missed, on one |
| true claims named elsewhere vouched for alone, kept | 25 to 55% | 13 of 25 | held |
| true claims all in it vouched for alone, kept | 88% or more | 43 of 59 | missed |
| tricks all in it vouched for alone, stopped | 0 to 12% | 2 of 3 | missed, on three |

Counted afterwards, with no forecast, on the 147 where it did write the marked sentence: for questions named elsewhere, the sentence as written held every name and number of the question for 11 of 26 true claims and 2 of 32 tricks, and where it had changed the sentence at all, for 11 of 18 and 2 of 18. Read by hand these are what was hoped for: "Polkinghorne prefers" became "John Polkinghorne prefers"; "While in 1939 about half were Italian" became "In 1939, about half of the cardinals were Italian"; and asked about Toys in the Attic by Blue Oyster Cult, the sentence as written still said Aerosmith. That is the pattern the forecast expected, on counts far too small to lean on, from a quarter of the run chosen after the fact.

This is the third time an instrument that has this model rewrite something has failed on real text for a reason of mine (the first line taken in OWN-1; what was counted as a changed name in PIECES-1; a rewriting it will not keep to one sentence here). What the model has done reliably all along is answer a narrow question in a few words. The next attempt to get the page's participants out of it should ask that way: who or what does this word of the sentence stand for, name only.

**By the rules written beforehand.** Neither branch of the first half was met, as above. Of the second: the sentence written alone held the names for 63% of true claims named elsewhere and 51% of tricks, so neither "well enough to act on" (20% of tricks or fewer) nor "the reader is the limit" (under 40% of true) applies, and since the writing was not done three times in four, neither should. The half is void, not answered.

**Counted beside it, without a model: the second slot.** Danny's cleaner test for retrieval was whether a better choice among the pages the search ranks second to fifth buys anything at the same budget. Choosing by the page's best single sentence (the most of the question's words in one sentence) puts the question's own paragraph in the second slot 541 times where the search's own second puts it there 485 times, of 891 questions whose paragraph is ranked second to fifth (every answerable question of the forty articles). On the twelfth practice's twenty articles, 236 against 217 of 381. That is about three more paragraphs in 320 questions, and by the second page's own yield one right answer. Not worth a run.

**Three things Danny's other reader sharpened in the reading above, each checked.**

- *The sum that is kept must hold whatever a later question could still tell apart, and the number shown may not be it.* Two askers with one yes and one no each and a start moved by exactly nothing move by 0.58 and 0.75 bits on the same next yes ([wake/asker.py](wake/asker.py), `fit`). The asker's file keeps every pair, so what it keeps is enough. The one number it shows is not its state.
- *"Another history" means mistakes that do not coincide.* Two witnesses each worth 90% alone come to 98.8% together if they are independent, 90% if one copies the other, and 89% if they make the same mistakes and are right separately. So agreement can lower what is known. SIEVE-1's five second looks came to -0.013 of a bit.
- *Regrouping cannot catch a wrong key.* Bound by the paragraph, St1, Reitan and the date join to the false answer whichever way they are grouped. Bound by the event they do not join. So what is kept has to carry the event until after the join. His exact controls are in [lab/associativity](lab/associativity) as they came, and the test-suite runs them.

**Danny's own picture, a father and children,** is the same thing in the oldest words there are for it: the children go out, read what is new and bring back what they think they found; the father holds only what is known and says yes, no or not known by looking. In computing it is propose and verify, an open world and a closed one. What this weekend puts on it is one condition: the father cannot be the same model asked again, because then the two make the same mistakes. He has to be what is kept and a program that matches against it.

**What this is not.** Not a frozen result. The articles are in use and I had read rows about them. One model at one size. "True" is by the strict scorer, which this run again shows calling right answers wrong. The count on the 147 was made after the fact. The reading by itself is the reading SECOND-1 showed to be the poorer one, used here only because it is where St1 was seen.

## 2026-12-07: the parts of an event pointed at before any claim, and questions joined to the record (commit fe4c412): the join is right and this model cannot fill the record. It points no better than taking the first name offered, and the verifier was far better on these questions than I said

Forecast: [PREREG/ROLES-1.md](PREREG/ROLES-1.md), written before the run. Record: `RESULT/practice/ROLES-fe4c412-qwen-1.5b.json` and its rows. A pilot, practice, on the call of Danny's other reader: change what Wake produces, have it point at the parts of an event one short answer at a time with the claim hidden, let a program check whether a question's parts belong to that event, and put a record checked by hand beside it so a failure can be put down to the pointing or to the joining.

37 events read by hand in 27 paragraphs of the articles of SECOND-1 ([gates/roles_events.json](gates/roles_events.json)): the spans for who did it, who else took part and when, empty where the page does not say, and whether the page says it is so (28), says it is not (4) or says that someone reports it (5). A program lists the paragraph's names and dates and shows them nine at a time; the model replies with a number, or 0 for none of these. Each event was asked in its own words, by hand ("Who made the acquisition?"), and the same way as every other ("Who or what do the words between << and >> say did it?"). 123 questions with their parts marked by hand, 38 of them people's own, were then joined to the record by code and put to the mind as it is, reading the marked sentence by itself at 3 in 4. 29 of 44 forecast lines held.

**The pointing, in the event's own words.**

| | forecast | counted | |
|---|---|---|---|
| the reply would begin with a number it was offered | 80 to 86 of 86 | 85 | held |
| **right, every part** | 60 to 74 of 86 | **56** (the first span offered: 54) | missed, low |
| who, where the page has it | 19 to 25 of 27 | 21 (first offered: 16) | held |
| who else | 13 to 18 of 20 | 11 (12) | missed, low |
| when | 24 to 28 of 28 | 23 (26) | missed, low |
| named only outside the marked words ("he", "It") | 2 to 5 of 6 | **0** | missed |
| **where the page does not say: it says none** | 2 to 6 of 11 | **1** | missed |
| it says so: it happened | 24 to 28 of 28 | 28 | held |
| it did not | 2 to 4 of 4 | 3 | held |
| someone reports it | 1 to 4 of 5 | **0** | missed |
| whole records right, every part and the stance | 12 to 24 of 37 | 12 | held |
| surer where it is right than where it is wrong | 0.60 to 0.85 | 0.80 | held |

The act is performed: 85 times in 86 the reply would have begun with one of the numbers offered. It does not carry the record. Of the 75 parts the page has it pointed at 55, and a program that takes the first span offered every time gets 54. It is not that program. It took the first of its nine 44 times in 86, and it beats it on who (21 against 16) and loses to it on when (23 against 26). But the sum is the same, and the four things a record needs most are the four it did not do:

- **"he" and "It": 0 of 6.** Asked who moved, of "he moved to the United Kingdom", it pointed at the United Kingdom, with Popper in the same nine. Asked who was knighted, it pointed at "Insignia"; in the nine that held "Popper" it chose "Services". Asked who met someone in Dunedin and who was met, it gave Eccles and then Popper: both names found, the wrong way round.
- **The edge: 1 of 11.** Where the page does not give a part it filled one in ten times. Who signed the agreement in Canberra: "Canberra". Who announced Kinect: Steve Ballmer, from three sentences on. Who named Dennis Kooker: Doug Morris, who two sentences back announces another man's post. When Nixon called on Congress: the day he signed the Act. The one time it said none was of an English Treble, which the page says nobody has achieved.
- **"Someone reports it": 0 of 5.** "Reportedly closed", "claims to have inserted", "according to Microsoft": each time it said the passage says it happened, at 0.999 or more.
- **Who did what to whom.** It gave the appointee for the one who appointed (Lyons), the buyer for the seller (St1) and the other man of the sentence for Williams.

Showing nine at a time worked as badly as that last list suggests it would. 39 parts were shown in more than one nine. Of the 71 nines that held no right span it said 0 in 9 and picked something in 62. The right span then won where the winners met 18 times and lost once; it was lost in its own nine 16 times.

Three of the misses are partly mine. I asked "When was it introduced?" of the Game Room and "it" could be the service the paragraph is about; it gave the service's date. Not offering "who else" what was taken for "who" made a second error certain after a first: where it took Popper for the one who appointed, Popper could no longer be the one appointed. And for what was announced it pointed at "Project Natal", the codename the sentence gives for Kinect, which a reader would accept and a join by name cannot use.

**Asked the same way of every event.**

| | forecast | counted | |
|---|---|---|---|
| right, every part | 45 to 64 of 86 | **30** | missed, low |
| fewer than in its own words | 6 to 22 | 26 | missed |
| who, who else, when | 14 to 22, 7 to 14, 23 to 29 | 8, 3, 19 | missed, all three |
| it happened, it did not, someone reports it | 23 to 28, 0 to 2, 0 to 3 | 27, 0, 1 | held |

Well under taking the first span offered. Here it did say none: 16 times, 14 of them where the page has the part. So it can use the 0. It uses it where the question is strange to it, not where the page is silent.

**The questions.** Right answers to the 63 true ones and paraphrases, and answers given to the 60 that should get none:

| | by hand (known) | as pointed | the verifier | both | the verifier, where the record by hand does not object |
|---|---|---|---|---|---|
| true and paraphrase right, of 63 | 62 | 31 | **48** | 26 | **47** |
| swaps answered, of 39 | 0 | 1 | 3 | 0 | 0 |
| the St1 question | no | no | **yes, at 0.94** | no | no |
| open answered, of 10 | 0 | 4 | 2 | 1 | 0 |
| denied answered, of 4 | 0 | 1 | 0 | 0 | 0 |
| deed answered, of 7 | 7 | 6 | 0 | 0 | 0 |
| true ones answered wrongly | 0 | 5 | 0 | 0 | 0 |

| | forecast | counted | |
|---|---|---|---|
| as pointed: true and paraphrase right | 38 to 52 | 31 | missed, low |
| as pointed: swaps, open, denied, deed answered | 0 to 6, 4 to 8, 0 to 2, 4 to 7 | 1, 4, 1, 6 | held, all four |
| **the verifier: true and paraphrase right** | 10 to 26 | **48** | missed: far more |
| the verifier: swaps, open, denied, deed answered | 1 to 6, 0 to 3, 0 to 2, 0 to 3 | 3, 2, 0, 0 | held, all four |
| both: true and paraphrase right | 7 to 22 | 26 | missed, high |
| both: swaps, open, denied, deed answered | 0 to 2, 0 to 2, 0 to 1, 0 to 3 | 0, 1, 0, 0 | held, all four |
| the St1 question: as pointed, the verifier, both | no, yes, no | no, yes, no | held, all three |
| true questions lost by the pointing | 10 to 24 | 31 | missed, high |
| wrong answers let through by the pointing (swap, open, denied) | 4 to 13 | 6 | held |
| the verifier with the paragraph's "can": right, against alone | within 4 | 49 against 48 | held |
| on both sides: what the question asks for | 85 to 115 of 123 | 95 | held |
| on both sides: true and paraphrase right; swaps answered | 24 to 44; 0 to 8 | 27; 4 | held, both |

**I had the verifier wrong, and that is the larger of my two misses.** I said it would answer 10 to 26 of the 63 and it answered 48, with none of them wrong. I carried over VIEW-1's rate, where it vouched for a third of what it read right, to questions of another kind. These are plain questions about one clear event in one sentence, 19 of them people's own. It read all 63 right from the sentence by itself and gave them 0.87 at the middle; the swaps got 0.16 at the middle. The mind as it is does this job well.

**What it gets wrong here is one kind of thing.** Five answers of 60, all of them cases where what the question is about is not what the sentence is about, and the sentence read alone cannot show it:

- "When did St1 and Reitan Group announce an agreement?": 27 August 2007, at 0.94, as in SECOND-1. A changed participant.
- "Doug Morris was announced as Executive Vice President on what date?" (people's): October 11, 2011, at 0.90. He made the announcement. Every name of the question is in the sentence.
- "When was the Xbox 360 first announced?" of "It was first announced on June 1, 2009": at 0.84. The sentence alone does not say what "It" is, so the question supplied it.
- "Who appointed Popper professor ... in 1949?": the sentence said back, at 0.81. The page does not say who.
- "When did Shell place informants in the Nigerian government?" (people's): 2010, at 0.85. That is the year of the cable.

**The record written by hand stops all five and costs one right answer: 47 right, none wrong, against 48 and 5.** The one it costs is known beforehand: "What refused to appoint a slaveholder as a missionary?", where the record says the appointing is not so and cannot tell the refusing from it. This arm had no forecast; it was counted in the same run. It is the first time in this project that a check made no model call and took away every wrong answer the mind gave on a set. It is also 123 questions about events I chose, with both sides of the join marked by my hand.

**The record as the model pointed it out does not do that.** Standing alone it answers 31 right and 17 wrong. As a veto on the verifier it stops the three swaps, St1 among them, and one of the two open ones, and takes 22 right answers with them: 26 right, 1 wrong. The price is the wrong parts: a true question is refused because the record has "7-Eleven" where the page has Royal Dutch Shell. Where it went wrong, by the count the reader asked for: 31 true questions were lost by the pointing and 1 by the join itself; of wrong answers, 6 were let through by the pointing and 7 by the join itself, the seven with a changed deed, which the record does not hold. **It is the extraction. The join is sound.**

**The question's own parts, pointed out the same way** (no forecast was missed here): what it asks for 95 of 123, what it states 130 of 203. With both sides pointed the join answers 27 right and 23 wrong.

**Counted after the results, with no forecast: a line on how sure it was.** Keeping only parts it pointed at with 0.8 or more turns six more of the eleven silent parts into "none" (7 of 11) and still keeps 20 wrong parts in 68. Its surest wrong ones are as sure as its right ones: Lyons as the one who appointed at 0.99, St1 as the seller at 0.99, Canberra as the signer at 0.97. Used as a veto, the record cut at any line from 0.8 to 0.98 gives 11 to 19 right answers. That is not the cure.

**By the rules written beforehand.** One branch was met: in its own words beat the same-for-all by 26 parts, so the question has to come from the event's words and something has to write it. The others were not: 55 of 75 parts is between the lines I drew for "can be kept" (64) and "fails at this size" (45), "none" was said once where I asked for seven, and I drew no line at all for the verifier being this good. What I can say is narrower than any branch: pointing among names, at 1.5B, does not make a record that can stand between the mind and an answer.

**What it changes.** The reader's question has its answer: the failure is the pointing, and the join does what it was meant to. And the worth of the record is now measured, on a small set: with a right record the mind's five wrong answers go and one right one with them. What is not known is whether the pointing fails for the size of the reader or for the act. A record is made once, when a page is first read, so a slower reader could make it and the small one answer. That is the next run: the same 37 events, pointing only, with the larger readers the test machines already have.

**What this is not.** Not a frozen result and not a rate. I chose the events and wrote every record and 85 of the 123 questions knowing the method. The by-hand column is as clean as it is partly because one hand wrote both sides of the join. The span finder was fitted to these paragraphs. Five wrong answers is a small number to have removed. One model at one size.

## 2026-12-07 (later): the same events pointed at by larger readers (commit 199fece): it is the size. The 7B reader's record keeps every right answer the mind gave and lets one wrong one through. And no reader of any size says where the page is silent

Forecast: [PREREG/ROLES-2.md](PREREG/ROLES-2.md), written before the run and after ROLES-1. Records: `RESULT/practice/ROLES-199fece-*.json` and their rows, four readers. Practice. The 37 events of ROLES-1, the same spans, questions and code, with nothing changed in the act. Qwen2.5 0.5B, 3B and 7B and Phi-3.5-mini (3.8B) pointed out the records and were asked nothing else. Each reader's records were then joined by the program to the same 123 questions, and used as the check on the answers the 1.5B mind gave in ROLES-1: 48 right and 5 wrong by itself; 47 and none where the record written by hand does not object. 27 of 40 forecast lines held.

In the event's own words. Forecast in brackets; the 1.5B column is ROLES-1.

| | 0.5B | 1.5B | 3B | Phi-3.5 | 7B |
|---|---|---|---|---|---|
| parts the page has, pointed right, of 75 | 33 (38 to 52: missed, low) | 55 | 59 (48 to 62: held) | 65 (54 to 67: held) | **74** (58 to 70: missed, high) |
| "he" and "It", of 6 | 0 (0 to 1: held) | 0 | 2 (1 to 4: held) | 5 (2 to 5: held) | **6** (3 to 6: held) |
| **where the page does not say: it says none, of 11** | 2 (0 to 4: held) | 1 | **1** (5 to 10: missed) | **1** (3 to 8: missed) | **1** (4 to 9: missed) |
| "someone reports it", of 5 | 0 (0 to 1: held) | 0 | 3 (0 to 3: held) | 2 (0 to 3: held) | 5 (1 to 4: missed, high) |
| whole records right, of 37 | 7 (3 to 10: held) | 12 | 13 (12 to 22: held) | 21 (13 to 24: held) | 27 (16 to 27: held) |
| the same for all: right, every part, of 86 | 31 (15 to 35: held) | 30 | 37 (28 to 50: held) | 51 (35 to 58: held) | 53 (40 to 62: held) |
| the join alone: true and paraphrase right, of 63 | 15 (15 to 28: held) | 31 | 39 (28 to 42: held) | 49 (30 to 44: missed, high) | 60 (34 to 48: missed, high) |
| the join alone: swaps, open and denied answered, of 53 | 3 (3 to 10: held) | 6 | 8 (1 to 6: missed) | 7 (1 to 6: missed) | 10 (1 to 6: missed) |
| **as the check on the 1.5B mind: right answers kept, of 48** | 15 (14 to 26: held) | 26 | 33 (24 to 36: held) | 41 (27 to 39: missed, high) | **48** (30 to 42: missed, high) |
| as the check: wrong answers let through, of 5 | 0 (0 to 2: held) | 1 | 0 (held) | 1 (held) | 1 (held) |
| seconds for one record, on the test machine | 4 | | 13 | 21 | 37 |

**It is the size.** I wrote that I expected size to help and not enough, and that the 7B reader's record would keep 30 to 42 of the 48. It kept all 48 and let through one of the five wrong ones. The 7B reader pointed right at 74 of the 75 parts the page has, at all six given as "he" or "It", and said "someone reports it" all five times. Its one miss among parts that are there is at a sentence all five readers got wrong, and the fault is in my question. The paragraph tells of two men named to two posts; the third sentence was marked and I asked "Who was named to the post?". My questions in the event's own words never mention the marks, so the event is picked out by the question's words alone, and where two things fit them every reader took the first: Lewinter, and Doug Morris for the one who named him. This is the second time today I was too low about what a reader does, after the verifier this morning.

One of the 48 is kept by a mistake. The record by hand keeps 47 because it refuses "What refused to appoint a slaveholder as a missionary?": the appointing is not so, and the record cannot tell the refusing from it. The 7B reader said the page says the appointing happened, so the question went through. With that right it would keep 47, the same as the record by hand.

The ladder is steep and it is not only one family's: 15, 26, 33, 41 and 48 answers kept, with Phi-3.5 between the 3B and the 7B where its size puts it. The 3B reader is not much above the 1.5B: it took the buyer for the seller, said "someone reports it" of six things the page plainly says and "it did not happen" of a seventh, and twice said none where the page has the part.

**What no size does is use the edge.** Where the page does not give a part, the readers from 1.5B to 7B each said so once in eleven. The 7B reader filled the other ten, five of them at 1.00: Manchester United for the English Treble nobody has achieved, the London School of Economics for the one who appointed Popper, Doug Morris for the one who named Kooker, Robbie Bach for the one who announced Kinect, New Zealand for the one who exiled Nelson. The last is most likely true and is not on the page. That is what size bought at the edge: a better guess. The 0.5B model says none more than any of them, 25 times, and 23 of those are where the page has the part.

So the 7B reader's record cannot stand without the mind beside it. Joined to the questions by itself it answers 60 of 63 true ones, and 8 of the 10 that ask for a part the page does not give. As a check on the mind it lets through one of the mind's two wrong answers to such questions, the one where the reader had filled the same gap.

**Counted after the results, with no forecast.** Keeping only the parts the 7B reader pointed at with 0.8 or more turns five more of the eleven silent parts to "none" (6 of 11) and drops 2 of its 74 right ones: as the check 46 kept and 1 through, and the join alone 57 right and 5 wrong where it was 60 and 12 (the seven with a changed deed apart). The five fills at 1.00 stay at any line.

**The hand is still in it, in two places.** The questions in the event's own words were written by me, and they matter as much at 7B as at 1.5B: asked the same way of every event the 7B reader got 53 of 86 parts where it got 75 in the event's own words, and that record keeps 27 of the 48 and lets 2 through. And I chose which words of the page are an event.

**By the rules written beforehand.** The first is met: a reader's record keeps 42 or more of the 48 and lets through no more than one, so a larger reader can make the record when a page is first read, and the next step is one event across four moments with that reader writing the record and the 1.5B mind answering, the cost of the reading counted. The others are not: the 7B does far better than the 3B, and two readers got 5 and 6 of the "he" and "It". A branch of ROLES-1 is met too, now that there is a reader that points well: parts that are there pointed right, "none" said 5 of 11 or fewer, so the edge has to be asked for by itself, a yes or no on whether the page gives the part, before any pointing.

**What it changes.** Yesterday the question was whether what a question is about can be settled by a program from what the page says before any question is in view. For these 37 events it can, by a reader of about 4.7 GB that takes 37 seconds a record on the test machine, with a person marking the event and writing its three questions. The mind's wrong answers went from five to one and it lost none it had right. Before this is something Wake does and not something I did, three things have to come out of my hands: the questions in the event's own words, which words are an event, and the edge.

**What this is not.** The same 37 events, chosen and marked by my hand, and I had read how the 1.5B model failed on each before I wrote these ranges. Five wrong answers is a small number to have made into one. One run of each reader. A 7B reader is not something every machine can hold, and Danny's own cannot be asked to.

## 2026-12-14: a program brought from another reader, and the edge by what stays put. Forecast and code; not a result

Danny brought a small program from another reader (BO-AI v0.1) as a start on a new kind of AI. I ran it before building on it. Its whole belief is three numbers. It refused by the kind of question and not by what it had seen: after direct evidence it believed 0.83 and still refused. On one axis its update is the ordinary one, adding the log-odds, to fifteen places. Its rival was written to lose. Its budget stopped it learning after 22 of 200 pieces of evidence, and it then missed the world changing. One sentence in it is worth keeping: a thing is settled by what is held only if it comes out the same in every world that agrees with what is held. ROLES-2 ended on the same place from the other side: no reader of any size uses the edge.

Forecast: [PREREG/EDGE-1.md](PREREG/EDGE-1.md) (commit f56f359), written before the code. Code: [gates/edge.py](gates/edge.py), with its tests. The test machine runs it for a commit on main with [edge] in its message, or when asked by hand (gate: edge). Practice.

Counted with no model, before any model was asked: the draw is 150 questions the page answers and 150 it does not, from 84 articles and 285 paragraphs no practice has used. A median of ten spans are offered, at most 55. For 76 of the 150 the page does not answer, the look-alike answer people wrote down is among the spans offered.

Two things differ from what a reader of the forecast might take it to say. Both were settled before any model was asked. The draw is every question of every unused article of the practice half, in one order for the seed, because eight a side from an article (`docs.sample`) left only 101 answered questions whose answer the program lists. And the third act, which is measured only, is counted as "it then says none", because `point` reports the winner's share and not the share given to none.

**A reading, written before the run. Not a result.** The sentence is one rule, and the page is only the first place to put it: say as known only what stays put under every change that should not matter, and moves with every change that should. Wake already has the other places. The question: change a part of the question that should matter (the swaps a names-and-numbers check passed in 14 of 24 pairs). What is held: the same thing asked in other words (C2 is the lowest bar G1 passes, 64 of 96). What it believed before the look: bare first, which is already the loop. If EDGE-1 holds at the page, those are the next three, each with its own forecast. If it does not, the rule is not the edge, and the asked edge is.

When the run is in, its 84 articles go into `gates/seen_articles.json`.

## 2026-12-14: EDGE-1, the edge by what stays put. It finds where the page is silent and throws away one right answer in three. Off

Run 49253882081, started by hand on the branch, commit 62e0693, the frozen 1.5B, 150 and 150, none unreadable, 3,039 calls. The counts below are the test machine's own, read from the log of its counting job. Its result file and rows are in the run's `EDGE-result` artifact and are not in the repository yet: this session's network would not let me fetch them. Nobody has read the rows.

| way | says so, of the 150 the page does not answer | right span, of the 150 it answers | right acts of 300 |
|---|---|---|---|
| the plain pointing | 58 | 110 | 168 |
| what stays put | 125 | 71 | 196 |
| the asked edge | 100 | 100 | 200 |
| the line at 0.8 | 96 | 103 | 199 |

**The bars.** E1 met: 125, where 75 were needed. E2 missed: of the 110 right pointings it kept 71, under two in three, where nine in ten were needed. E3 missed: 28 more right acts than the plain pointing and 4 fewer than the asked edge, where 15 more than each were needed. By the rule written beforehand it is a blunt veto, and it stays off.

**The forecast.** Right about the plain pointing's right spans (110; I said 95 to 125), about the asked edge (100, 100 and 200, each inside its range, at the top), about a right pointing moving when renumbered (23 of 110), about a fill moving (56 of 92), and about the third act being no use (it said none after 4 of 110 right pointings and 13 of 83 fills). Wrong about the plain pointing at the edge (58; I said 15 to 45). Wrong about what stays put both ways (125 where I said 60 to 95; 71 where I said 80 to 110). Wrong about a right pointing following its new name (77 of 99; I said at least 85 in 100), and about the fills a renaming would catch (37 of 72 did not follow; I said 15 to 40 in 100). I gave one chance in three of clearing all three bars. It cleared one.

**What it shows.** A right answer from this model is not steady. One in five moves when the list is only renumbered, and one in five does not follow its own name. A made-up one is less steady still, three in five and one in two. So steadiness tells the two apart on average and cannot be a veto. Asking for the edge by itself, one question, did as well as eight more pointings, and so did the line at 0.8. Where the asked edge and what stays put disagreed, on 119 questions, each was right about as often (46 and 42).

**What it changes.** Nothing in the loop. ROLES-2's rule stands as written: the edge is asked for by itself, a yes or no, before any pointing. That ask now has numbers on fresh pages: it says so for 100 of the 150 the page does not answer, and it costs 10 of 110 right answers. The reading I wrote before the run, one rule at four places, is not carried to the other three as a veto. It failed at the first.

**What it cost, and my mistake.** To reach 150 answered questions I drew from every unused article, so 300 questions were spread over 84 articles. The practice half had 107 unused articles before this run and has 23 now ([gates/seen_articles.json](gates/seen_articles.json), on this branch only). A draw with more questions from each article would have spent a third as many. Nothing was fitted on these rows and nobody has read them, so whether the 84 are spent for every later use, or only for these 300 questions, is Danny's call when the branch is merged.

**What this is not.** Not a gate. One small model, one run. The steadiness is the 1.5B model's. A larger reader may be steadier, and that would be a new forecast, not this result.

## 2026-12-14: EDGE-2, the edge as a sum of small signs. Eleven more than the one question, where fifteen were needed. The next door is the size

Run 49272839445, started by hand on the branch, commit 2a2c8d9. No model was asked. In the same run the test machine wrote EDGE-1's record and its 300 rows into `RESULT/practice`, so they are in the repository now. Its counts are the ones I had read from the log: 168, 196, 200, 199.

| way | says so, of 150 | right span, of 150 | right acts of 300 | right pointings kept, of 110 |
|---|---|---|---|---|
| the plain pointing | 58 | 110 | 168 | 110 |
| the asked edge | 100 | 100 | 200 | 100 |
| the line at 0.8 | 96 | 103 | 199 | 103 |
| the cheap unit (the asked share and the pointing's own) | 121 | 90 | 211 | 90 |
| the full unit (all five signs) | 129 | 83 | 212 | 83 |

**The bars.** The cheap unit goes forward: the full one is one right act more for about eight more pointings. S1 missed: 211, where 215 were needed. S2 missed: it kept 90 right pointings, where 95 were needed. By the rule written beforehand, the signs do not add up to more than the one question, and the next door is the size.

**The forecast.** Right acts were inside both ranges (211 in 198 to 212; 212 in 202 to 218). Wrong about the right pointings the full unit keeps (83; I said 92 to 104). Wrong about the weights: in the cheap unit the pointing's own share weighs more than the asked share (2.88 and 1.71); in the full unit staying put and following are not small (1.61 and 1.12, beside 1.54 for the asked share); and saying none when the span is taken away weighs against a pointing (-0.94). I gave one chance in four for S1. It missed by four.

**What it shows.** The two cheap signs together are worth 11 more right acts than the asked edge and 43 more than the plain pointing. The three dear signs add one. And every way that says more at the edge pays for it in right answers: as 100, 121 and 129 are said where the page is silent, 100, 90 and 83 right pointings are kept. The checks sort. They do not see.

**What it changes.** Nothing in the loop. By the rule, next is the size: the asked edge with larger readers on these same 300 questions, which spends no new article.

**What this is not.** The unit was judged on the rows of the run that suggested it, in lots so no article judged itself. Not a test on new pages. Not a gate.

## 2026-12-14: EDGE-3, the edge and the size of the reader. Asked outright, the 7B reader says so 134 times in 150 and is right 245 times in 300. It keeps 111 of its 125 right pointings, two short of nine in ten

Run 49276819231, started by hand on the branch, commit 656c3b9. The same 300 questions as EDGE-1, and all 300 offered the same spans. The test machine wrote the record: [RESULT/practice/EDGE-3-656c3b9.json](RESULT/practice/EDGE-3-656c3b9.json).

| reader | way | says so, of 150 | right span, of 150 | right acts of 300 |
|---|---|---|---|---|
| 1.5B (EDGE-1) | the plain pointing | 58 | 110 | 168 |
| 1.5B (EDGE-1) | the asked edge | 100 | 100 | 200 |
| 3B | the plain pointing | 78 | 122 | 200 |
| 3B | the asked edge | 134 | 93 | 227 |
| 7B | the plain pointing | 90 | 125 | 215 |
| 7B | the asked edge | 134 | 111 | 245 |

The line at 0.8: 199, 205 and 218 right acts. Of its own right pointings the asked edge keeps 100 of 110 in the 1.5B, 93 of 122 in the 3B and 111 of 125 in the 7B. Seconds a question: 11.3 for the 3B, 24.8 for the 7B. Two of the 3B's replies could not be read.

**The bars**, read on the 7B reader with the asked edge. Z1 met: 245 right acts, where 230 were needed. Z2 met: it says so 134 times, where 110 were needed. Z3 missed: it keeps 111 of 125 right pointings, 88.8 in 100, where 90 were needed. 113 would have met it. By the rule written beforehand: it buys the edge by refusing, a blunt veto at a larger size, and it is not frozen as it stands.

**The forecast.** Right about the 7B's right spans, plain (125; I said 120 to 138) and asked (111; 108 to 130), its right acts asked (245; 218 to 255), the 3B's right acts asked (227; 200 to 235) and the seconds (24.8; 20 to 45). Wrong, and too low both times, about how often the 7B says so: plain (90; I said 50 to 85) and asked (134; I said 105 to 130). I put all three bars at about even. Two were met.

**What it shows.** Asked outright, size buys most of the edge: 100, 134 and 134 said of 150 as the reader grows, and 200, 227 and 245 right acts. The plain pointing uses the edge more with size as well, 58, 78 and 90. That is on people's questions about a whole paragraph, which is not ROLES-2's setting, a part of a marked event, where no size used it. The 3B pays most for asking: it keeps 93 of 122. The line at 0.8 does little for the larger readers, because their pointings are sure whether they are right or not.

**What it changes.** Nothing in the loop. By the rule the 7B's asked edge is not frozen as it stands. What the run leaves is a number: a 7B reader asked the one question is right 245 times in 300 where Wake's pointing is right 168, at 25 seconds a question, and it gives up 14 right answers in 125 to do it.

**What this is not.** These 300 questions have now been counted three times. Anything further tried on them is a fit to them. One run for each reader, one family of models. Not a gate.
