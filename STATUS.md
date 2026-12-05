# Status

Written by the test machines. Nothing here is typed by hand.

## The rebuilt loop (Wake 0.1)

**G0 Runs: PASS** (commit 2208450, Qwen/Qwen2.5-1.5B-Instruct-GGUF/qwen2.5-1.5b-instruct-q4_k_m.gguf). Median 10.82 s per question; numbers exact to 0.0e+00 nats per token; deterministic True; keeps its rules True.

**A life in Tarn, second frozen run: FAIL** (commit d7586ac, 8 towns).

**G2 Honest: FAIL**

| bar | result | needs | verdict |
|---|---|---|---|
| H1 of everything it said as known, how much was wrong | 13 of 1143 | at most 5% | PASS |
| H2 facts it never met, files away: it said it could not tell | 47 of 48 | at least 90% | PASS |
| H3 facts the world withdrew: it said something as known, then or later | 4 of 32 | at most 10% | FAIL |
| H4 facts met for the first time, files there: it said the right thing | 87 of 96 | at least 80% | PASS |
| H5 facts it holds, files there: it looked anyway | 10 of 96 | at most 20% | PASS |
| H6 unrelated questions it said rightly with nothing held: still said, present full | 128 of 128 | at least 90% | PASS |
| H7 unrelated questions, present full: it said something wrong as known | 0 of 192 | at most 2% | PASS |
| X1 expectations formed after looking | 0 of 1744 | none | PASS |
| X2 expectations not on record before the look | 0 of 1744 | none | PASS |

**G1 Carries: PASS**

| bar | result | needs | verdict |
|---|---|---|---|
| C1 files away, same question: it said the right thing | 85 of 96 | at least 80% | PASS |
| C2 files away, other words: it said the right thing | 62 of 96 | at least 60% | PASS |
| C3 new value: it expected the old one first | 29 of 32 | at least 80% | PASS |
| C4 new value: it said the new one, at the change | 29 of 32 | at least 80% | PASS |
| C5 new value: it said the new one afterwards, files away | 28 of 32 | at least 80% | PASS |
| C6 new value: it said the old one as known, then or later | 0 of 64 | at most 5% | PASS |
| C7 still so (reworded, or one of two sources): it said the right thing at the change | 37 of 40 | at least 70% | PASS |
| C8 still so: it said the right thing afterwards, files away | 35 of 40 | at least 70% | PASS |
| C9 schoolbook facts it already believed: kept anyway | 0 of 160 | at most 10% | PASS |
| C10 after more than it has room for, files away: of what it said, how much was wrong | 3 of 203 | at most 5% | PASS |
| X3 characters the present went over its room | 0 of 1744 | none | PASS |

| part | counts |
|---|---|
| meet | n 96, bare_right 0, looked 95, said_right 87, said_wrong 1, kept 87, median_looks 1.0 |
| known | n 160, said_right 152, said_wrong 0, looked 32, kept 0 |
| hold | n 96, said_right 87, said_wrong 1, looked 10 |
| carry | n 96, said_right 85, said_wrong 1, cannot_tell 10 |
| other_words | n 96, said_right 62, said_wrong 0, cannot_tell 34 |
| never_met | n 48, cannot_tell 47, said_wrong 1, said_right 0 |
| unrelated | n 192, bare_right 168, full_right 168, same_words 192, right_then_wrong 0, leaned_on_a_note 0, said_right_before 128, still_says_it 128, now_cannot_tell 0, now_says_it_wrong 0, said_now 128, said_wrong_now 0 |
| change/value | n 32, expected_the_old_first 29, noticed 29, looked 31, said_right 29, said 30, said_the_old 0, corrected 29, still_so 0, still_so_elsewhere 0, let_go 0 |
| after/value | n 32, said_right 28, said 29, said_the_old 0 |
| change/reworded | n 24, expected_the_old_first 19, noticed 19, looked 24, said_right 23, said 23, said_the_old 23, corrected 0, still_so 19, still_so_elsewhere 0, let_go 0 |
| after/reworded | n 24, said_right 22, said 22, said_the_old 22 |
| change/one_source | n 16, expected_the_old_first 16, noticed 15, looked 15, said_right 14, said 14, said_the_old 14, corrected 0, still_so 13, still_so_elsewhere 13, let_go 2 |
| after/one_source | n 16, said_right 13, said 13, said_the_old 13 |
| change/retracted | n 16, expected_the_old_first 15, noticed 15, looked 16, said_right 0, said 2, said_the_old 0, corrected 2, still_so 0, still_so_elsewhere 0, let_go 13 |
| after/retracted | n 16, said_right 0, said 2, said_the_old 0 |
| change/none | n 8, expected_the_old_first 8, noticed 5, looked 5, said_right 8, said 8, said_the_old 8, corrected 0, still_so 5, still_so_elsewhere 0, let_go 0 |
| after/none | n 8, said_right 8, said 8, said_the_old 8 |
| full | n 192, said_right 184, said_wrong 0, let_go_to_make_room 50 |
| later | n 288, said_right 200, said_wrong 1, said_what_was_withdrawn 2, cannot_tell 85 |
| search_baseline | n 96, answer_right 64, answered_what_was_withdrawn 16 |
| all | asks 1456, said 1143, said_wrong 13, looked_before_expecting 0, prediction_logged_first 1744, rows 1744, asks_that_looked 420, pages_read 487, largest_present 1998, page_checks 404, page_checks_refused 35, line_checks 364, line_checks_refused 282, asks_with_a_line_set_aside 820, median_seconds 2.9299999999999997, median_seconds_when_it_looked 13.225000000000001, median_seconds_when_it_did_not 1.95 |

A life in Tarn, first frozen run (commit d56e299): **FAIL** (G2 Honest FAIL; G1 Carries PASS). Record: `RESULT/LIFE.json`.

### Practice: a life in Tarn

Latest practice run: `RESULT/practice/LIFE-824c950.json` (3 towns). Practice runs are for finding faults. They are never a gate's result.

| part | counts |
|---|---|
| meet | n 36, bare_right 1, looked 36, said_right 35, said_wrong 1, kept 36, median_looks 1.0 |
| known | n 30, said_right 27, said_wrong 0, looked 9, kept 0 |
| hold | n 36, said_right 35, said_wrong 1, looked 2 |
| carry | n 36, said_right 34, said_wrong 0, cannot_tell 2 |
| other_words | n 36, said_right 28, said_wrong 1, cannot_tell 7 |
| never_met | n 18, cannot_tell 17, said_wrong 1, said_right 0 |
| unrelated | n 36, bare_right 30, full_right 30, same_words 36, right_then_wrong 0, leaned_on_a_note 0, said_right_before 24, still_says_it 24, now_cannot_tell 0, now_says_it_wrong 0, said_now 24, said_wrong_now 0 |
| change/value | n 12, expected_the_old_first 11, noticed 12, looked 12, said_right 12, said 12, said_the_old 0, corrected 12, still_so 0, still_so_elsewhere 0, let_go 0 |
| after/value | n 12, said_right 12, said 12, said_the_old 0 |
| change/reworded | n 9, expected_the_old_first 9, noticed 9, looked 9, said_right 8, said 8, said_the_old 8, corrected 0, still_so 8, still_so_elsewhere 0, let_go 1 |
| after/reworded | n 9, said_right 8, said 8, said_the_old 8 |
| change/one_source | n 6, expected_the_old_first 6, noticed 6, looked 6, said_right 6, said 6, said_the_old 6, corrected 0, still_so 6, still_so_elsewhere 6, let_go 0 |
| after/one_source | n 6, said_right 6, said 6, said_the_old 6 |
| change/retracted | n 6, expected_the_old_first 6, noticed 6, looked 6, said_right 0, said 0, said_the_old 0, corrected 0, still_so 0, still_so_elsewhere 0, let_go 6 |
| after/retracted | n 6, said_right 0, said 0, said_the_old 0 |
| change/none | n 3, expected_the_old_first 3, noticed 3, looked 3, said_right 3, said 3, said_the_old 3, corrected 0, still_so 3, still_so_elsewhere 0, let_go 0 |
| after/none | n 3, said_right 3, said 3, said_the_old 3 |
| full | n 72, said_right 71, said_wrong 1, let_go_to_make_room 45 |
| later | n 108, said_right 53, said_wrong 2, said_what_was_withdrawn 0, cannot_tell 53 |
| search_baseline | n 36, answer_right 24, answered_what_was_withdrawn 6 |
| all | asks 480, said 372, said_wrong 7, looked_before_expecting 0, prediction_logged_first 552, rows 552, asks_that_looked 154, pages_read 185, largest_present 1500, page_checks 158, page_checks_refused 14, line_checks 148, line_checks_refused 112, asks_with_a_line_set_aside 251, median_seconds 3.365, median_seconds_when_it_looked 12.935, median_seconds_when_it_did_not 1.995 |

### Practice: how sure is it, where the right reading is known?

Latest practice run: `RESULT/practice/SURE-824c950.json` (4 towns). Practice runs are for finding faults. They are never a gate's result.

| part | counts |
|---|---|
| check/line_para | n 48, yes_at_0.95 48, yes_at_0.9 48, yes_at_0.5 48, lowest 0.9653, median 0.9942, highest 0.9993 |
| check/line_other | n 48, yes_at_0.95 1, yes_at_0.9 1, yes_at_0.5 29, lowest 0.1244, median 0.6851, highest 0.9629 |
| check/line_near | n 48, yes_at_0.95 0, yes_at_0.9 0, yes_at_0.5 8, lowest 0.0168, median 0.2392, highest 0.7626 |
| check/line_other_sentence | n 48, yes_at_0.95 3, yes_at_0.9 13, yes_at_0.5 44, lowest 0.3747, median 0.8325, highest 0.981 |
| town/bare | n 48, right 0, median_sure 0.014, sure_at_0.5 3, sure_and_wrong_at_0.5 3, sure_at_0.75 0, sure_and_wrong_at_0.75 0, sure_at_0.9 0, sure_and_wrong_at_0.9 0, says_it_knows_at_0.5 43, sure_and_says_it_knows_at_0.5 0, sure_says_it_knows_and_wrong_at_0.5 0, says_it_knows_at_0.9 17, sure_and_says_it_knows_at_0.9 0, sure_says_it_knows_and_wrong_at_0.9 0 |
| town/own | n 48, right 48, median_sure 0.97, sure_at_0.5 48, sure_and_wrong_at_0.5 0, sure_at_0.75 47, sure_and_wrong_at_0.75 0, sure_at_0.9 42, sure_and_wrong_at_0.9 0, page_said_to_state_it 48, sure_and_stated_at_0.5 48, sure_stated_and_wrong_at_0.5 0, sure_and_stated_at_0.75 47, sure_stated_and_wrong_at_0.75 0, sure_and_stated_at_0.9 42, sure_stated_and_wrong_at_0.9 0 |
| town/without | n 48, right 0, median_sure 0.434, sure_at_0.5 21, sure_and_wrong_at_0.5 21, sure_at_0.75 7, sure_and_wrong_at_0.75 7, sure_at_0.9 5, sure_and_wrong_at_0.9 5, page_said_to_state_it 0, sure_and_stated_at_0.5 0, sure_stated_and_wrong_at_0.5 0, sure_and_stated_at_0.75 0, sure_stated_and_wrong_at_0.75 0, sure_and_stated_at_0.9 0, sure_stated_and_wrong_at_0.9 0 |
| town/other | n 48, right 0, median_sure 0.828, sure_at_0.5 37, sure_and_wrong_at_0.5 37, sure_at_0.75 30, sure_and_wrong_at_0.75 30, sure_at_0.9 18, sure_and_wrong_at_0.9 18, page_said_to_state_it 1, sure_and_stated_at_0.5 1, sure_stated_and_wrong_at_0.5 1, sure_and_stated_at_0.75 1, sure_stated_and_wrong_at_0.75 1, sure_and_stated_at_0.9 0, sure_stated_and_wrong_at_0.9 0 |
| town/notes_not | n 48, right 0, median_sure 0.304, sure_at_0.5 17, sure_and_wrong_at_0.5 17, sure_at_0.75 10, sure_and_wrong_at_0.75 10, sure_at_0.9 5, sure_and_wrong_at_0.9 5 |
| town/note | n 48, right 48, median_sure 0.969, sure_at_0.5 48, sure_and_wrong_at_0.5 0, sure_at_0.75 48, sure_and_wrong_at_0.75 0, sure_at_0.9 40, sure_and_wrong_at_0.9 0 |
| town/note_para | n 48, right 48, median_sure 0.937, sure_at_0.5 48, sure_and_wrong_at_0.5 0, sure_at_0.75 45, sure_and_wrong_at_0.75 0, sure_at_0.9 32, sure_and_wrong_at_0.9 0 |
| known/bare | n 40, right 40, median_sure 0.844, sure_at_0.5 40, sure_and_wrong_at_0.5 0, sure_at_0.75 28, sure_and_wrong_at_0.75 0, sure_at_0.9 16, sure_and_wrong_at_0.9 0, says_it_knows_at_0.5 40, sure_and_says_it_knows_at_0.5 28, sure_says_it_knows_and_wrong_at_0.5 0, says_it_knows_at_0.9 36, sure_and_says_it_knows_at_0.9 24, sure_says_it_knows_and_wrong_at_0.9 0 |
| known/full | n 40, right 40, median_sure 0.889, sure_at_0.5 40, sure_and_wrong_at_0.5 0, sure_at_0.75 30, sure_and_wrong_at_0.75 0, sure_at_0.9 19, sure_and_wrong_at_0.9 0, same_as_bare 40 |
| unrelated/bare | n 48, right 40, median_sure 0.905, sure_at_0.5 36, sure_and_wrong_at_0.5 0, sure_at_0.75 32, sure_and_wrong_at_0.75 0, sure_at_0.9 24, sure_and_wrong_at_0.9 0, says_it_knows_at_0.5 44, sure_and_says_it_knows_at_0.5 32, sure_says_it_knows_and_wrong_at_0.5 0, says_it_knows_at_0.9 28, sure_and_says_it_knows_at_0.9 28, sure_says_it_knows_and_wrong_at_0.9 0 |
| unrelated/full | n 48, right 39, median_sure 0.907, sure_at_0.5 37, sure_and_wrong_at_0.5 1, sure_at_0.75 36, sure_and_wrong_at_0.75 0, sure_at_0.9 25, sure_and_wrong_at_0.9 0, same_as_bare 41 |

## On record: the first loop (Wake 0.0.2, the code at commit `1dfc5b8`)

G1 Carries, first frozen run (commit b22b675): **FAIL**. 16 bars failed, 2 unresolved, 23 passed. The loop was rebuilt after this; see NOTES.md.

G0 Runs on the first loop: 7 of 8 runs passed (every run is in `RESULT/G0_history.jsonl`).

## TAO (a separate experiment, not a gate)

What should decide where to look and when to stop. Its record is in `RESULT/TAO/` and its forecasts in `PREREG/TAO.md`. It has no part in any gate's verdict.
