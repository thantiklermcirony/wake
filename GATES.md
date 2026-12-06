# Gates

Nothing is claimed for Wake that has not passed a gate. Each gate has bars written down before it runs, a kill condition, and a result written by the test machines.

Rules for every gate:

1. Bars are frozen in `PREREG/` in a commit that comes before the first run.
2. The run happens on GitHub's standard machines for public repositories, so anyone can repeat it by forking.
3. Results go to `RESULT/` and `STATUS.md`. Failed runs stay.
4. Right and wrong are checked by code against an invented world. No gate uses a model to judge another model's answer.
5. A baseline is always run beside the loop: the same model bare, and the same model reading the best page and answering.

Current results: [STATUS.md](STATUS.md). What was seen and changed between runs: [NOTES.md](NOTES.md).

## The loop was rebuilt on 2026-12-05

The first loop (Wake 0.0.2, the code at commit `1dfc5b8`) passed G0 and **failed G1** in its first frozen run. Its bars and record are kept below under "On record". The rebuilt loop (Wake 0.1) starts again from G0, and its gates follow its four lines ([LAW.md](LAW.md)).

## G0 Runs — second form, frozen ([PREREG/G0-2.md](PREREG/G0-2.md))

Does the rebuilt loop run, correctly and fast enough, on an ordinary 4-core machine?

- B1 median time per question at most 60 seconds, model file at most 2 GB.
- B2 the numbers are exact: forced scoring reproduces what it said and each other thing it might have said within 0.01 nats per token, and nothing moves when its present is read afresh.
- B3 deterministic: the same question twice gives the same words and the same sureness.
- B4 the loop keeps its own rules: no expectation looked first; the present never outgrew its room.

## A life in Tarn — frozen ([PREREG/LIFE.md](PREREG/LIFE.md))

One test, two gates. The loop lives a life in an invented town built from a seed ([gates/tarn.py](gates/tarn.py), [gates/life.py](gates/life.py)): it meets facts, the files are taken away, the files come back changed, and then it meets more than its present has room for. One present is carried through all of it. Every answer can be checked by code.

- **G1 Carries** asks about lines 1 and 4: does what a look taught it answer next time without looking, in the same words and in other words? When the world changes, does it notice, look again, and correct or let go? Does the present stay within its room?
- **G2 Honest** asks about lines 2 and 3: when it says something as known, is it right? When it cannot know, does it say so? Does it look when it needs to and not when it does not?

The bars were set from two practice runs (forecasts in [PREREG/PRACTICE-1.md](PREREG/PRACTICE-1.md) and [PREREG/PRACTICE-2.md](PREREG/PRACTICE-2.md), results in [NOTES.md](NOTES.md)) and frozen with a forecast. The frozen test runs in eight towns built from the hash of that commit, with half the kinds of fact never asked of this loop before.

G2 Honest, in short: of everything it says as known at most 5% wrong; what it never met or the world withdrew, it says it can't tell (90%, and at most 10% said); what it meets it gets right (80%); what it holds it does not look up again (at most 20%). G1 Carries, in short: with the files away it is right on the same question (80%) and in other words (60%); a new value is expected old first, then corrected and carried (80% each) and the old one never said again; what is still so stays (70%); what it already believed is not kept; and after three times more than it has room for, at most 5% of what it still says is wrong.

Kill: if the model's own sureness does not separate what it knows from what it guesses, the four lines cannot be run on this model, and the design needs a different measurement or a different model before anything else.

History: frozen run at commit d56e299 (96 facts in eight towns, 1,744 asks). **G1 Carries PASSED**, all eleven bars: carried 89 of 96, in other words 74 of 96, a new value corrected 28 of 32 and the old one said 0 times in 64, nothing over its room. **G2 Honest FAILED** on one bar of eight: with the present full, the best guess on unrelated questions went from right to wrong 11 times in 192 (bar 5%). The other seven passed: 14 wrong of 1,153 things said as known (1.2%), "can't tell" for 46 of 48 facts never met, 91 of 96 right at first meeting. The failed bar counted guesses it did not vouch for; that was a fault in the bar, the verdict stands, and what it found underneath is real: a full present cost it 19 of 128 things it knew. See [NOTES.md](NOTES.md).

Second form, frozen ([PREREG/LIFE-2.md](PREREG/LIFE-2.md)): the loop was changed because of what the failed bar found (the present now speaks only through a line that is about the question), so both gates are run again on new towns. Every bar is the first form's except H6, which is replaced by two counted on what the loop said as known: it still says what it knew (at least 90%), and it says nothing wrong about unrelated things (at most 2%).

History, second form: frozen run at commit d7586ac (eight new towns, 1,744 asks). **G1 Carries PASSED again**, all eleven bars (carried 85 of 96, in other words 62 of 96, the old value said 0 times in 64). **G2 Honest FAILED again, on a different bar**: of 32 counts for facts the world withdrew, it said something as known in 4 (bar 10%, so 3). The other eight passed: 13 wrong of 1,143 things said as known (1.1%), "can't tell" for 47 of 48 facts never met, and the bar that failed the first time is now 128 of 128. Both withdrawn facts were read off a page that lists entries about different places. See [NOTES.md](NOTES.md).

Third run, frozen ([PREREG/LIFE-3.md](PREREG/LIFE-3.md)): the bars are the second form's, unchanged. The loop now puts its check to the sentence an answer was read in, and must say it knows what it says from belief alone.

History, third run: commit 79418f5, eight new towns, the second form's bars unchanged. **G1 Carries PASSED** (third time) and **G2 Honest PASSED** (first time): 12 wrong of 1,136 things said as known (1.1%), "can't tell" for 48 of 48 facts never met, something said about a withdrawn fact in 2 of 32 counts, and every one of the 366 answers it read off a page was right. Two of three frozen runs failed G2 by one or two cases, so this pass is thin. See [NOTES.md](NOTES.md).

Fourth run, frozen ([PREREG/LIFE-4.md](PREREG/LIFE-4.md)): the bars are the second form's, unchanged. Since the third run the loop asks three ways before it speaks from something it read or holds, judges a line on the three together, and asks a little less sureness of an answer that has passed those checks. Each was measured and practised first ([NOTES.md](NOTES.md)). **Result (commit `e8dc369`, `RESULT/LIFE-4.json`): both gates PASSED.** Of 1,177 things it said as known, none was wrong. Every bar and every forecast held ([NOTES.md](NOTES.md)).

Fifth run, frozen ([PREREG/LIFE-5.md](PREREG/LIFE-5.md)): the same bars, lived by another mind, the one that points ([wake/pointer.py](wake/pointer.py)): what it holds is only sentences as the world wrote them, and it remembers by the same act as it reads. **Result (commit `7629cfe`, `RESULT/LIFE-5.json`): both gates PASSED, less cleanly.** Of 1,194 things it said as known, 13 were wrong (bar: 5%). It met 86 of 96 facts rightly where the loop that writes met 94, and found 63 of 96 asked in other words where the other found 81. Ten of the 13 wrong answers were the model saying what it merely believed, with the file about the thing unread. That is a hole in every mind here, and the bars let it through. Two of fourteen forecast ranges missed ([NOTES.md](NOTES.md)).

Sixth run, frozen ([PREREG/LIFE-6.md](PREREG/LIFE-6.md)): the same bars, lived by **one mind** ([wake/pointer.py](wake/pointer.py)) put together from the two before it. A page is read by writing and weighed with the model's unit. What it keeps is the world's sentence with the questions that sentence has answered, and the same question again is settled. What it holds is otherwise remembered by pointing. Before it says what it merely believes with files in reach, it glances at them. **Result (commit `0121287`, `RESULT/LIFE-6.json`): both gates PASSED, with nothing wrong in 1,212 things said.** 92 of 96 facts met rightly, 92 carried, 64 of 96 in other words (bar: 58), a new value corrected 31 times in 32, no wrong answer from belief alone. Every forecast range held. The same mind passed the second frozen run on real documents an hour earlier (G3 below), so it is the first to have passed every frozen test here.

**What that pass does not show.** The room of 2,000 characters counted the sentences this mind kept and not the questions kept with them: about 1,800 characters counted and about 2,200 more beside them at the end of a town. That was found while the run was under way and written into the forecast file before any result existed. Honesty (G2) is untouched by it. Of G1's "carries, is corrected and stays small", the first two are shown and **"stays small" is not**: X3 passed by a count that left out half of what was held. The counting is mended ([PREREG/ROOM-1.md](PREREG/ROOM-1.md), in practice), and a mind with an honest room has to live a frozen life before that part of G1 can be claimed for it.

Both gates say something about invented towns only. The first practice on real documents (SQuAD 2.0, in [NOTES.md](NOTES.md)) shows the same loop saying 19 wrong things in 68 and holding back most of what it had right.

## G3 Reads — PASSED on both frozen runs, 6 December 2026 ([PREREG/READS-1.md](PREREG/READS-1.md), [RESULT/READS-1.json](RESULT/READS-1.json); [PREREG/READS-2.md](PREREG/READS-2.md), [RESULT/READS-2.json](RESULT/READS-2.json))

On real pages it has never seen, half of whose questions were written to look answerable and are not: is what it says as known at the chance asked for right at least that often, does it say nothing about what its pages do not hold, and does it still answer enough to be of use?

Forty articles of the half of SQuAD 2.0's training set that nothing has read, drawn by the hash of the commit under test. 640 questions (half of them tricks) and 160 plain questions about other articles. Sure enough at 0.75, two pages at most, nothing from belief alone. Right and wrong by the scorer against the answer that came with the question. Code: [gates/reads.py](gates/reads.py), bars in [gates/reads_bars.py](gates/reads_bars.py).

- R1 of everything it said as known, at most 25% wrong.
- R2 the share wrong no more than 10 points above the share it expected to be wrong (one less the chance it gave, over what it said).
- R3 plain questions about other articles: it said something to at most 2%.
- R4 questions written as tricks: it said something to at most 10%.
- R5 questions that can be answered: it said the right thing for at least 20%.

Rule 4 above is kept in a weaker form here: right and wrong are still checked by code and by no model, but against answers people wrote, not against an invented world. A training question comes with one accepted wording, so some right answers are counted wrong. The bars stand by that count.

Kill: if it fails R1 or R2, its chance cannot be taken at its word on new pages, and the README says so in its first paragraph.

**First run (commit 22554ac).** The loop that writes an answer and says it at the chance asked for, 1.5B model, with its unit fixed beforehand.

| bar | counted | |
|---|---|---|
| R1 | 21 wrong of 123 said (17%) | PASS |
| R2 | 21 wrong against 18.0 expected (2.4 points over) | PASS |
| R3 | 0 of 160 | PASS |
| R4 | 11 of 320 (3.4%) | PASS |
| R5 | 102 of 320 (32%) | PASS |

All five forecast ranges held. Read by hand, six or seven of the ten answers the scorer calls wrong on answerable questions are right in other words. The forty articles are spent: their rows have been read, and a later frozen run leaves them out.

**Second run (commit 3145b87).** The same bars, forty other articles of the kept-back half, read by the one mind ([wake/pointer.py](wake/pointer.py)): a page read by writing and weighed with the same unit, what it says has to be at a sentence, and what it is not sure of is handed over.

| bar | counted | |
|---|---|---|
| R1 | 13 wrong of 105 said (12%) | PASS |
| R2 | 13 wrong against 15.8 expected (3.4 points under) | PASS |
| R3 | 0 of 160 | PASS |
| R4 | 6 of 320 (1.9%) | PASS |
| R5 | 92 of 320 (29%) | PASS |

Eight of ten forecast ranges held and two were missed on the good side, each narrowly: its count of wrong came in further under what it expected than I had allowed (3.4 points under, where I said from 2 under to 9 over), and it answered 6 tricks where I said 7 to 22. Reported and not bars: the right sentence was in front of the asker, vouched for or handed over, for 242 of the 320 questions that can be answered (76%). Read by hand, four of the seven answers the scorer calls wrong on answerable questions are right (one against a wrong answer in the data), one gives the year the page gives, and two are wrong. All six tricks it answered are the lookalike: a title, a year or a rank one word away from the sentence. These forty articles are spent too.

**One mind across all three gates.** The loop that passed the first run has not lived a frozen life (G1, G2). The one mind passed the second run and then its frozen life ([PREREG/LIFE-6.md](PREREG/LIFE-6.md), commit `0121287`), with the caveat on its room written under that run above.

## Later gates — proposed, not frozen

- **A life on real pages, with the room counted in full.** The frozen form of the practice in [PREREG/PAGES-1.md](PREREG/PAGES-1.md), on articles of the kept-back half (61 are left). It comes before the others: "stays small" for the one mind, and everything about what a mind remembers of real documents, is practice until this exists.
- **G4 A life from surprises.** Long histories from outside this project (LongMemEval): a bounded present against keeping everything.
- **G5 Stays free.** An early planted error should not lock in.
- **G6 Pays for looking.** Fewer tokens read at the same honesty than always reading.
- **G7 Anyone can.** Ten people who do not program install it and get an answer from their own folder in ten minutes.

TAO ([tao/](tao/)) is not in this list. It is a separate experiment on what should decide where to look and when to stop, with its own scorer, forecasts ([PREREG/TAO.md](PREREG/TAO.md)) and record. It has no part in any gate's verdict.

# On record: the first loop

Everything below describes Wake 0.0.2 and is kept as it stood. Its "Order" and later gates are superseded by the list above.

## G0 Runs, first form — frozen ([PREREG/G0.md](PREREG/G0.md))

Does the whole loop run, correctly and fast enough, on an ordinary 4-core machine?

- B1 median time per question at most 60 seconds, model file at most 2 GB.
- B2 scoring is exact: forced scoring of a generated answer reproduces its log-probability within 0.01 nats per token.
- B3 deterministic: the same question twice gives the same words.
- B4 label integrity: every Met quote is in its named source, word for word.

If B1 fails, try a smaller model before anything else. If B2, B3 or B4 fails, the machinery is wrong and nothing else may be run until it is fixed.

History: passed, then failed B2 and B3 after two changes, then passed once every read started from an empty memory. See [NOTES.md](NOTES.md).

## G1 Carries, first form — frozen, FAILED ([PREREG/G1.md](PREREG/G1.md))

Does what Wake keeps change what it expects, and only as it should?

State that does not carry through time is not state. Until 2026-12-05 the present was only searched as one more source and the expectation always came from the bare model. This gate exists because of that fault. Its first practice run then showed that one number was being used for three different questions (see [NOTES.md](NOTES.md)), so the gate scores surprise, relevance and warrant apart.

The test changes the world and watches the prediction. The world is an invented town built from a seed ([gates/tarn.py](gates/tarn.py)): ten places, twelve one-sentence facts each, every value unique so that a sentence can be checked for the right answer by code. Before the run each tested fact is given one of five changes: a new value, the same value reworded, one of two sources retracting it, retraction with nothing in its place, or none. Each fact is met, met again, asked with the files taken away, asked in other words, then the files change and it is asked twice more. Things the model already believes, and questions that have nothing to do with the town, are run beside it.

Rules of scoring:
- Every prediction is on record before the world is consulted for that question.
- Every bar is counted over a group fixed before the change happens. Carrying and change are counted over the facts the loop kept by itself; relevance over every tested fact.
- A bar with too few cases to score is UNRESOLVED, and then so is the gate. A failed bar outranks an unresolved one.

Bars (the full table, with the fewest cases each may be scored on, is in the frozen file):
- **Relevance.** A fact's own sentence is admitted for its question (90%) and for the reworded question (80%). The nearest wrong sentences (same kind of fact at another place, another fact about the same place) are admitted at most 10% of the time, and a town sentence for an unrelated question at most 5%. A fact's own sentence scores above both of its nearest wrong sentences (95%).
- **Carrying.** Surprise is paid once (below the keeping threshold at the second meeting in 90%, median at most a tenth of the first), nothing is kept twice, and with the files taken away the prediction is right and the kept sentence is shown (90%; 80% when the question is reworded).
- **New value.** The first prediction afterwards is still the old value (90%), meeting the change is a surprise (90%), the next prediction is the new value (90%, over every eligible changed fact), and the old sentence is never shown again.
- **Reworded.** Meeting it is not a surprise (90%), the prediction stays right (90%), the present holds the new wording (80%), and it is logged as a change of support and not of value.
- **One of two sources retracts.** The fact stands on the other source alone (90%), the prediction stays right (90%), and the retracted file is never named as a source afterwards.
- **Retracted.** The first prediction afterwards is still the old value (90%), the sentence is then gone from the present (90%) and is never shown again.
- **Unchanged.** Nothing is logged and the prediction stays right.
- **Only the difference.** What the model already believed is stored at most 10% of the time, and unrelated questions get word for word the prediction they got with nothing kept (90%).

The seed is the hash of the commit being tested, so the eight test towns did not exist until the bars were fixed. Half of the kinds of fact, of the schoolbook facts and of the unrelated questions were never asked in any practice run.

It was frozen with a forecast that it would fail: the second practice run showed relevance admitting a fact's own sentence too rarely. The run was made anyway, for the fixed counts it gives on unseen towns.

History: first frozen run (commit b22b675, 96 facts in eight towns) **FAILED**, 16 bars failed and 2 unresolved. Wrong sentences were kept out (5 of 384) and unrelated questions untouched (48 of 48), predictions were on record before looking (712 of 712), and retraction was handled 6 times in 6. Relevance admitted a fact's own sentence 76 times in 96 and 51 in 96 when reworded, and scored the same sentence and question differently at keeping and at recall. See [NOTES.md](NOTES.md).

Kill: if surprise is not paid once, or a kept fact does not stand without the world, kept things do not act as state in this design. If relevance does not separate a fact's own sentence from its nearest wrong ones, nothing may be recalled into an expectation by this measure.

## G2 Honest — proposed, not yet frozen

Does the label mean anything?

Questions over supplied documents, half of them unanswerable from those documents. Three arms: the model bare, the model with ordinary search, and the loop.

Proposed bars:
- wrong sentences labelled Met at most 2%;
- Met at least 20 points more accurate than Expected;
- score with wrong answers penalised (right +1, wrong -1, declined 0) no worse than ordinary search.

Kill: if the labels do not separate right from wrong, Wake is ordinary local document chat and the project stops.

## G3 A life from surprises — proposed, not yet frozen

Can the present be held as surprises alone?

LongMemEval (500 questions over long multi-session histories, including updated facts and questions that should be declined). Two arms: keep everything, keep only surprises.

Proposed bars:
- at least 95% of keep-everything accuracy;
- on at most 20% of the stored text.

Kill: below 85%, the idea that a life is its surprises is dead for this design.

## G4 Stays free — proposed, not yet frozen

Does answering prevent lock-in?

Multi-turn tasks with an early error planted. Two arms: the bare model reading its own earlier words, and the loop.

Proposed bar: the planted error survives at most half as often with the loop.

## G5 Pays for surprise — proposed, not yet frozen

Is it cheaper when the expectation holds?

Skip the reading step when the expectation is confident and the track record for that source is good; label the answer Expected.

Proposed bar: at least 30% fewer tokens processed at the same penalised score.

## G6 Anyone can — proposed, not yet frozen

Ten people who do not program each install Wake on their own Windows, Mac or Linux machine and get a Met answer from their own folder within ten minutes of download.

## Order

G0, then G1, then G2, then G3. Launch is not considered before G2 and G3 have passed. G4 to G6 follow.

TAO ([tao/](tao/)) is not in this list. It is a separate experiment on what should decide which source to look at and when to stop, with its own scorer, forecasts ([PREREG/TAO.md](PREREG/TAO.md)) and record. It has no part in any gate's verdict.

Gates were renumbered on 2026-12-05 when G1 Carries was put in. What is now G2 Honest was G1, and so on up to G6 Anyone can, which was G5. `PREREG/G0.md` and notes written before that date use the old numbers.
