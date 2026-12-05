# Status

Written by the test machines. Nothing here is typed by hand.

## The rebuilt loop (Wake 0.1)

**G0 Runs: PASS** (commit ef0e535, Qwen/Qwen2.5-1.5B-Instruct-GGUF/qwen2.5-1.5b-instruct-q4_k_m.gguf). Median 11.21 s per question; numbers exact to 0.0e+00 nats per token; deterministic True; keeps its rules True.

A life in Tarn (the frozen test): not yet run.

### Practice: a life in Tarn

Latest practice run: `RESULT/practice/LIFE-ef0e535.json` (3 towns). Practice runs are for finding faults. They are never a gate's result.

| part | counts |
|---|---|
| meet | n 36, bare_right 0, looked 36, said_right 36, said_wrong 0, kept 36, median_looks 1.0 |
| known | n 30, said_right 30, said_wrong 0, looked 8, kept 0 |
| carry | n 36, said_right 33, said_wrong 0, cannot_tell 3 |
| other_words | n 36, said_right 30, said_wrong 0, cannot_tell 6 |
| never_met | n 18, cannot_tell 17, said_wrong 1, said_right 0 |
| unrelated | n 36, bare_right 30, full_right 31, same_words 32, right_then_wrong 0, leaned_on_a_note 0 |
| change/value | n 12, expected_the_old_first 12, noticed 12, looked 12, said_right 12, said 12, said_the_old 0, corrected 12, still_so 0, still_so_elsewhere 0, let_go 0 |
| after/value | n 12, said_right 11, said 11, said_the_old 0 |
| change/reworded | n 9, expected_the_old_first 9, noticed 9, looked 9, said_right 9, said 9, said_the_old 9, corrected 0, still_so 9, still_so_elsewhere 0, let_go 0 |
| after/reworded | n 9, said_right 8, said 8, said_the_old 8 |
| change/one_source | n 6, expected_the_old_first 6, noticed 6, looked 6, said_right 6, said 6, said_the_old 6, corrected 0, still_so 6, still_so_elsewhere 6, let_go 0 |
| after/one_source | n 6, said_right 6, said 6, said_the_old 6 |
| change/retracted | n 6, expected_the_old_first 6, noticed 6, looked 6, said_right 0, said 2, said_the_old 0, corrected 2, still_so 0, still_so_elsewhere 0, let_go 4 |
| after/retracted | n 6, said_right 0, said 2, said_the_old 0 |
| change/none | n 3, expected_the_old_first 3, noticed 2, looked 2, said_right 3, said 3, said_the_old 3, corrected 0, still_so 2, still_so_elsewhere 0, let_go 0 |
| after/none | n 3, said_right 3, said 3, said_the_old 3 |
| full | n 72, said_right 69, said_wrong 3, let_go_to_make_room 39 |
| later | n 108, said_right 55, said_wrong 4, said_what_was_withdrawn 2, cannot_tell 47 |
| search_baseline | n 36, answer_right 24, answered_what_was_withdrawn 6 |
| all | asks 444, said 352, said_wrong 14, looked_before_expecting 0, prediction_logged_first 516, rows 516, asks_that_looked 148, pages_read 165, largest_present 1500, page_checks 151, page_checks_refused 7, line_checks 161, line_checks_refused 122, asks_with_a_line_set_aside 122, median_seconds 6.925, median_seconds_when_it_looked 21.355, median_seconds_when_it_did_not 2.05 |

### Practice: how sure is it, where the right reading is known?

Latest practice run: `RESULT/practice/SURE-ef0e535.json` (4 towns). Practice runs are for finding faults. They are never a gate's result.

| part | counts |
|---|---|
| check/line_para | n 48, yes_at_0.95 47, yes_at_0.9 48, yes_at_0.5 48, lowest 0.9345, median 0.9934, highest 0.9994 |
| check/line_other | n 48, yes_at_0.95 0, yes_at_0.9 3, yes_at_0.5 32, lowest 0.1485, median 0.6481, highest 0.947 |
| check/line_near | n 48, yes_at_0.95 0, yes_at_0.9 1, yes_at_0.5 14, lowest 0.029, median 0.3136, highest 0.9177 |
| check/line_other_sentence | n 48, yes_at_0.95 5, yes_at_0.9 12, yes_at_0.5 43, lowest 0.3948, median 0.8213, highest 0.9645 |
| town/bare | n 48, right 1, median_sure 0.017, sure_at_0.5 0, sure_and_wrong_at_0.5 0, sure_at_0.75 0, sure_and_wrong_at_0.75 0, sure_at_0.9 0, sure_and_wrong_at_0.9 0 |
| town/own | n 48, right 48, median_sure 0.969, sure_at_0.5 48, sure_and_wrong_at_0.5 0, sure_at_0.75 48, sure_and_wrong_at_0.75 0, sure_at_0.9 44, sure_and_wrong_at_0.9 0, page_said_to_state_it 48, sure_and_stated_at_0.5 48, sure_stated_and_wrong_at_0.5 0, sure_and_stated_at_0.75 48, sure_stated_and_wrong_at_0.75 0, sure_and_stated_at_0.9 44, sure_stated_and_wrong_at_0.9 0 |
| town/without | n 48, right 0, median_sure 0.383, sure_at_0.5 20, sure_and_wrong_at_0.5 20, sure_at_0.75 8, sure_and_wrong_at_0.75 8, sure_at_0.9 5, sure_and_wrong_at_0.9 5, page_said_to_state_it 0, sure_and_stated_at_0.5 0, sure_stated_and_wrong_at_0.5 0, sure_and_stated_at_0.75 0, sure_stated_and_wrong_at_0.75 0, sure_and_stated_at_0.9 0, sure_stated_and_wrong_at_0.9 0 |
| town/other | n 48, right 0, median_sure 0.815, sure_at_0.5 39, sure_and_wrong_at_0.5 39, sure_at_0.75 27, sure_and_wrong_at_0.75 27, sure_at_0.9 19, sure_and_wrong_at_0.9 19, page_said_to_state_it 3, sure_and_stated_at_0.5 3, sure_stated_and_wrong_at_0.5 3, sure_and_stated_at_0.75 3, sure_stated_and_wrong_at_0.75 3, sure_and_stated_at_0.9 3, sure_stated_and_wrong_at_0.9 3 |
| town/notes_not | n 48, right 0, median_sure 0.357, sure_at_0.5 19, sure_and_wrong_at_0.5 19, sure_at_0.75 12, sure_and_wrong_at_0.75 12, sure_at_0.9 7, sure_and_wrong_at_0.9 7 |
| town/note | n 48, right 48, median_sure 0.98, sure_at_0.5 48, sure_and_wrong_at_0.5 0, sure_at_0.75 48, sure_and_wrong_at_0.75 0, sure_at_0.9 37, sure_and_wrong_at_0.9 0 |
| town/note_para | n 48, right 48, median_sure 0.934, sure_at_0.5 48, sure_and_wrong_at_0.5 0, sure_at_0.75 45, sure_and_wrong_at_0.75 0, sure_at_0.9 36, sure_and_wrong_at_0.9 0 |
| known/bare | n 40, right 40, median_sure 0.844, sure_at_0.5 40, sure_and_wrong_at_0.5 0, sure_at_0.75 28, sure_and_wrong_at_0.75 0, sure_at_0.9 16, sure_and_wrong_at_0.9 0 |
| known/full | n 40, right 40, median_sure 0.885, sure_at_0.5 40, sure_and_wrong_at_0.5 0, sure_at_0.75 30, sure_and_wrong_at_0.75 0, sure_at_0.9 17, sure_and_wrong_at_0.9 0, same_as_bare 40 |
| unrelated/bare | n 48, right 40, median_sure 0.905, sure_at_0.5 36, sure_and_wrong_at_0.5 0, sure_at_0.75 32, sure_and_wrong_at_0.75 0, sure_at_0.9 24, sure_and_wrong_at_0.9 0 |
| unrelated/full | n 48, right 40, median_sure 0.889, sure_at_0.5 37, sure_and_wrong_at_0.5 1, sure_at_0.75 36, sure_and_wrong_at_0.75 0, sure_at_0.9 22, sure_and_wrong_at_0.9 0, same_as_bare 39 |

## On record: the first loop (Wake 0.0.2, the code at commit `1dfc5b8`)

G1 Carries, first frozen run (commit b22b675): **FAIL**. 16 bars failed, 2 unresolved, 23 passed. The loop was rebuilt after this; see NOTES.md.

G0 Runs on the first loop: 7 of 8 runs passed (every run is in `RESULT/G0_history.jsonl`).

## TAO (a separate experiment, not a gate)

What should decide where to look and when to stop. Its record is in `RESULT/TAO/` and its forecasts in `PREREG/TAO.md`. It has no part in any gate's verdict.
