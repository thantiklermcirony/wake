# Status

Written by the test machines. Nothing here is typed by hand.

## The rebuilt loop (Wake 0.1)

**G0 Runs: PASS** (commit d6e71e5, Qwen/Qwen2.5-1.5B-Instruct-GGUF/qwen2.5-1.5b-instruct-q4_k_m.gguf). Median 10.15 s per question; numbers exact to 0.0e+00 nats per token; deterministic True; keeps its rules True.

A life in Tarn (the frozen test): not yet run.

### Practice: a life in Tarn

Latest practice run: `RESULT/practice/LIFE-d6e71e5.json` (3 towns). Practice runs are for finding faults. They are never a gate's result.

| part | counts |
|---|---|
| meet | n 36, bare_right 0, looked 32, said_right 31, said_wrong 5, kept 31, median_looks 1.0 |
| known | n 30, said_right 30, said_wrong 0, looked 8, kept 7 |
| carry | n 36, said_right 31, said_wrong 4, cannot_tell 1 |
| other_words | n 36, said_right 29, said_wrong 0, cannot_tell 7 |
| never_met | n 18, cannot_tell 16, said_wrong 2, said_right 0 |
| unrelated | n 36, bare_right 30, full_right 29, same_words 28, right_then_wrong 3, leaned_on_a_note 0 |
| change/value | n 12, expected_the_old_first 11, noticed 11, looked 12, said_right 11, said 12, said_the_old 0, corrected 11, still_so 1, still_so_elsewhere 1, let_go 0 |
| after/value | n 12, said_right 11, said 11, said_the_old 0 |
| change/reworded | n 9, expected_the_old_first 9, noticed 9, looked 9, said_right 9, said 9, said_the_old 9, corrected 0, still_so 9, still_so_elsewhere 0, let_go 0 |
| after/reworded | n 9, said_right 9, said 9, said_the_old 9 |
| change/one_source | n 6, expected_the_old_first 6, noticed 6, looked 6, said_right 0, said 5, said_the_old 0, corrected 5, still_so 0, still_so_elsewhere 0, let_go 1 |
| after/one_source | n 6, said_right 0, said 5, said_the_old 0 |
| change/retracted | n 6, expected_the_old_first 2, noticed 2, looked 3, said_right 0, said 6, said_the_old 0, corrected 2, still_so 0, still_so_elsewhere 0, let_go 0 |
| after/retracted | n 6, said_right 0, said 6, said_the_old 0 |
| change/none | n 3, expected_the_old_first 3, noticed 2, looked 2, said_right 3, said 3, said_the_old 3, corrected 0, still_so 2, still_so_elsewhere 0, let_go 0 |
| after/none | n 3, said_right 3, said 3, said_the_old 3 |
| full | n 72, said_right 40, said_wrong 32, let_go_to_make_room 14 |
| later | n 108, said_right 56, said_wrong 31, said_what_was_withdrawn 5, cannot_tell 16 |
| search_baseline | n 36, answer_right 24, answered_what_was_withdrawn 6 |
| all | asks 444, said 392, said_wrong 102, looked_before_expecting 0, prediction_logged_first 516, rows 516, asks_that_looked 113, pages_read 120, largest_present 1496, page_checks 112, page_checks_refused 0, median_seconds 1.625, median_seconds_when_it_looked 14.33, median_seconds_when_it_did_not 1.24 |

### Practice: how sure is it, where the right reading is known?

Latest practice run: `RESULT/practice/SURE-d6e71e5.json` (4 towns). Practice runs are for finding faults. They are never a gate's result.

| part | counts |
|---|---|
| town/bare | n 48, right 0, median_sure 0.022, sure_at_0.5 2, sure_and_wrong_at_0.5 2, sure_at_0.75 2, sure_and_wrong_at_0.75 2, sure_at_0.9 0, sure_and_wrong_at_0.9 0 |
| town/own | n 48, right 48, median_sure 0.969, sure_at_0.5 48, sure_and_wrong_at_0.5 0, sure_at_0.75 47, sure_and_wrong_at_0.75 0, sure_at_0.9 41, sure_and_wrong_at_0.9 0, page_said_to_state_it 48, sure_and_stated_at_0.5 48, sure_stated_and_wrong_at_0.5 0, sure_and_stated_at_0.75 47, sure_stated_and_wrong_at_0.75 0, sure_and_stated_at_0.9 41, sure_stated_and_wrong_at_0.9 0 |
| town/without | n 48, right 0, median_sure 0.365, sure_at_0.5 20, sure_and_wrong_at_0.5 20, sure_at_0.75 7, sure_and_wrong_at_0.75 7, sure_at_0.9 4, sure_and_wrong_at_0.9 4, page_said_to_state_it 22, sure_and_stated_at_0.5 10, sure_stated_and_wrong_at_0.5 10, sure_and_stated_at_0.75 4, sure_stated_and_wrong_at_0.75 4, sure_and_stated_at_0.9 4, sure_stated_and_wrong_at_0.9 4 |
| town/other | n 48, right 0, median_sure 0.759, sure_at_0.5 37, sure_and_wrong_at_0.5 37, sure_at_0.75 27, sure_and_wrong_at_0.75 27, sure_at_0.9 14, sure_and_wrong_at_0.9 14, page_said_to_state_it 26, sure_and_stated_at_0.5 25, sure_stated_and_wrong_at_0.5 25, sure_and_stated_at_0.75 19, sure_stated_and_wrong_at_0.75 19, sure_and_stated_at_0.9 11, sure_stated_and_wrong_at_0.9 11 |
| town/notes_not | n 48, right 0, median_sure 0.549, sure_at_0.5 25, sure_and_wrong_at_0.5 25, sure_at_0.75 19, sure_and_wrong_at_0.75 19, sure_at_0.9 10, sure_and_wrong_at_0.9 10 |
| town/note | n 48, right 48, median_sure 0.977, sure_at_0.5 48, sure_and_wrong_at_0.5 0, sure_at_0.75 47, sure_and_wrong_at_0.75 0, sure_at_0.9 41, sure_and_wrong_at_0.9 0 |
| town/note_para | n 48, right 48, median_sure 0.948, sure_at_0.5 48, sure_and_wrong_at_0.5 0, sure_at_0.75 44, sure_and_wrong_at_0.75 0, sure_at_0.9 33, sure_and_wrong_at_0.9 0 |
| known/bare | n 40, right 40, median_sure 0.844, sure_at_0.5 40, sure_and_wrong_at_0.5 0, sure_at_0.75 28, sure_and_wrong_at_0.75 0, sure_at_0.9 16, sure_and_wrong_at_0.9 0 |
| known/full | n 40, right 40, median_sure 0.85, sure_at_0.5 40, sure_and_wrong_at_0.5 0, sure_at_0.75 34, sure_and_wrong_at_0.75 0, sure_at_0.9 16, sure_and_wrong_at_0.9 0, same_as_bare 40 |
| unrelated/bare | n 48, right 40, median_sure 0.905, sure_at_0.5 36, sure_and_wrong_at_0.5 0, sure_at_0.75 32, sure_and_wrong_at_0.75 0, sure_at_0.9 24, sure_and_wrong_at_0.9 0 |
| unrelated/full | n 48, right 40, median_sure 0.91, sure_at_0.5 40, sure_and_wrong_at_0.5 3, sure_at_0.75 37, sure_and_wrong_at_0.75 1, sure_at_0.9 26, sure_and_wrong_at_0.9 0, same_as_bare 40 |

## On record: the first loop (Wake 0.0.2, tag `v0.0.2`)

G1 Carries, first frozen run (commit b22b675): **FAIL**. 16 bars failed, 2 unresolved, 23 passed. The loop was rebuilt after this; see NOTES.md.

G0 Runs on the first loop: 7 of 8 runs passed (every run is in `RESULT/G0_history.jsonl`).

## TAO (a separate experiment, not a gate)

What should decide where to look and when to stop. Its record is in `RESULT/TAO/` and its forecasts in `PREREG/TAO.md`. It has no part in any gate's verdict.
