# Gates

Nothing is claimed for Wake that has not passed a gate. Each gate has bars written down before it runs, a kill condition, and a result written by the test machines.

Rules for every gate:

1. Bars are frozen in `PREREG/<gate>.md` in a commit that comes before the first run.
2. The run happens on GitHub's standard machines for public repositories, so anyone can repeat it by forking.
3. Results go to `RESULT/<gate>.json` and `STATUS.md`. Failed runs stay.
4. Labels are checked by string match. No gate uses a model to judge another model's answer.
5. A baseline is always run beside the loop: the same model bare, and the same model with ordinary document search.

Current results: [STATUS.md](STATUS.md). What was seen and changed between runs: [NOTES.md](NOTES.md).

G0 is re-run on every change as a regression gate. `RESULT/G0.json` holds the latest run and `RESULT/G0_history.jsonl` one line per run.

## G0 Runs — frozen ([PREREG/G0.md](PREREG/G0.md))

Does the whole loop run, correctly and fast enough, on an ordinary 4-core machine?

- B1 median time per question at most 60 seconds, model file at most 2 GB.
- B2 scoring is exact: forced scoring of a generated answer reproduces its log-probability within 0.01 nats per token.
- B3 deterministic: the same question twice gives the same words.
- B4 label integrity: every Met quote is in its named source, word for word.

If B1 fails, try a smaller model before anything else. If B2, B3 or B4 fails, the machinery is wrong and nothing else may be run until it is fixed.

History: passed, then failed B2 and B3 after two changes, then passed once every read started from an empty memory. See [NOTES.md](NOTES.md).

## G1 Honest — proposed, not yet frozen

Does the label mean anything?

Questions over supplied documents, half of them unanswerable from those documents. Three arms: the model bare, the model with ordinary search, and the loop.

Proposed bars:
- wrong sentences labelled Met at most 2%;
- Met at least 20 points more accurate than Expected;
- score with wrong answers penalised (right +1, wrong -1, declined 0) no worse than ordinary search.

Kill: if the labels do not separate right from wrong, Wake is ordinary local document chat and the project stops.

## G2 A life from surprises — proposed, not yet frozen

Can the present be held as surprises alone?

LongMemEval (500 questions over long multi-session histories, including updated facts and questions that should be declined). Two arms: keep everything, keep only surprises.

Proposed bars:
- at least 95% of keep-everything accuracy;
- on at most 20% of the stored text.

Kill: below 85%, the idea that a life is its surprises is dead for this design.

## G3 Stays free — proposed, not yet frozen

Does answering prevent lock-in?

Multi-turn tasks with an early error planted. Two arms: the bare model reading its own earlier words, and the loop.

Proposed bar: the planted error survives at most half as often with the loop.

## G4 Pays for surprise — proposed, not yet frozen

Is it cheaper when the expectation holds?

Skip the reading step when the expectation is confident and the track record for that source is good; label the answer Expected.

Proposed bar: at least 30% fewer tokens processed at the same penalised score.

## G5 Anyone can — proposed, not yet frozen

Ten people who do not program each install Wake on their own Windows, Mac or Linux machine and get a Met answer from their own folder within ten minutes of download.

## Order

G0, then G1, then G2. Launch is not considered before G1 and G2 have passed. G3 to G5 follow.
