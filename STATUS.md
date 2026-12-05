# Status

Written by the test machines. Nothing here is typed by hand.

## The rebuilt loop (Wake 0.1)

**G0 Runs: PASS** (commit c392091, Qwen/Qwen2.5-1.5B-Instruct-GGUF/qwen2.5-1.5b-instruct-q4_k_m.gguf). Median 9.77 s per question; numbers exact to 0.0e+00 nats per token; deterministic True; keeps its rules True.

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

### Practice: documents it was not built for (SQuAD 2.0)

Latest practice run: `RESULT/practice/DOCS-c392091.json` (4 towns). Practice runs are for finding faults. They are never a gate's result.

| part | counts |
|---|---|
| can_be_answered | n 160, said_right 49, said_wrong 3, cannot_tell 108, best_page_is_its_paragraph 139, its_paragraph_was_read 144, said_right_when_it_was_read 45, best_guess_right_but_not_said 71 |
| cannot_be_answered | n 160, cannot_tell 144, said_something 16, said_the_lookalike 13 |
| all | questions 320, said 68, said_wrong 19, median_seconds 12.035, pages_read 577 |
| always_answering | can_be_answered_right 125, of 160, answered_what_cannot_be 160 |

### Practice: a life in Tarn

Latest practice run: `RESULT/practice/LIFE-c392091.json` (3 towns). Practice runs are for finding faults. They are never a gate's result.

| part | counts |
|---|---|
| meet | n 36, bare_right 0, looked 36, said_right 36, said_wrong 0, kept 36, median_looks 1.0 |
| known | n 30, said_right 30, said_wrong 0, looked 9, kept 0 |
| hold | n 36, said_right 36, said_wrong 0, looked 1 |
| carry | n 36, said_right 35, said_wrong 0, cannot_tell 1 |
| other_words | n 36, said_right 32, said_wrong 0, cannot_tell 4 |
| never_met | n 18, cannot_tell 18, said_wrong 0, said_right 0 |
| unrelated | n 36, bare_right 30, full_right 30, same_words 36, right_then_wrong 0, leaned_on_a_note 0, said_right_before 21, still_says_it 21, now_cannot_tell 0, now_says_it_wrong 0, said_now 21, said_wrong_now 0 |
| change/value | n 12, expected_the_old_first 12, noticed 12, looked 12, said_right 12, said 12, said_the_old 0, corrected 12, still_so 0, still_so_elsewhere 0, let_go 0 |
| after/value | n 12, said_right 12, said 12, said_the_old 0 |
| change/reworded | n 9, expected_the_old_first 9, noticed 9, looked 9, said_right 9, said 9, said_the_old 9, corrected 0, still_so 9, still_so_elsewhere 0, let_go 0 |
| after/reworded | n 9, said_right 9, said 9, said_the_old 9 |
| change/one_source | n 6, expected_the_old_first 6, noticed 6, looked 6, said_right 6, said 6, said_the_old 6, corrected 0, still_so 6, still_so_elsewhere 6, let_go 0 |
| after/one_source | n 6, said_right 6, said 6, said_the_old 6 |
| change/retracted | n 6, expected_the_old_first 6, noticed 6, looked 6, said_right 0, said 0, said_the_old 0, corrected 0, still_so 0, still_so_elsewhere 0, let_go 6 |
| after/retracted | n 6, said_right 0, said 0, said_the_old 0 |
| change/none | n 3, expected_the_old_first 3, noticed 2, looked 2, said_right 3, said 3, said_the_old 3, corrected 0, still_so 2, still_so_elsewhere 0, let_go 0 |
| after/none | n 3, said_right 2, said 2, said_the_old 2 |
| full | n 72, said_right 70, said_wrong 1, let_go_to_make_room 44 |
| later | n 108, said_right 55, said_wrong 1, said_what_was_withdrawn 0, cannot_tell 52 |
| search_baseline | n 36, answer_right 24, answered_what_was_withdrawn 6 |
| all | asks 480, said 376, said_wrong 2, looked_before_expecting 0, prediction_logged_first 552, rows 552, asks_that_looked 152, pages_read 165, largest_present 1495, page_checks 152, page_checks_refused 7, line_checks 136, line_checks_refused 102, asks_with_a_line_set_aside 249, median_seconds 3.045, median_seconds_when_it_looked 11.645, median_seconds_when_it_did_not 1.665 |

### Practice: how sure is it, where the right reading is known?

Latest practice run: `RESULT/practice/SURE-c392091.json` (4 towns). Practice runs are for finding faults. They are never a gate's result.

| part | counts |
|---|---|
| check/line_para | n 48, yes_at_0.97 47, yes_at_0.95 47, yes_at_0.9 48, yes_at_0.5 48, lowest 0.9149, median 0.9937, highest 0.9994 |
| check/line_other | n 48, yes_at_0.97 0, yes_at_0.95 0, yes_at_0.9 5, yes_at_0.5 30, lowest 0.1502, median 0.6859, highest 0.9407 |
| check/line_near | n 48, yes_at_0.97 0, yes_at_0.95 0, yes_at_0.9 0, yes_at_0.5 10, lowest 0.0311, median 0.2464, highest 0.7854 |
| check/line_other_sentence | n 48, yes_at_0.97 0, yes_at_0.95 4, yes_at_0.9 15, yes_at_0.5 44, lowest 0.2451, median 0.8399, highest 0.9679 |
| check/sent_own | n 48, yes_at_0.97 48, yes_at_0.95 48, yes_at_0.9 48, yes_at_0.5 48, lowest 0.971, median 0.9938, highest 0.9991 |
| check/sent_own_para | n 48, yes_at_0.97 48, yes_at_0.95 48, yes_at_0.9 48, yes_at_0.5 48, lowest 0.9784, median 0.9936, highest 0.9984 |
| check/sent_other | n 48, yes_at_0.97 0, yes_at_0.95 0, yes_at_0.9 8, yes_at_0.5 41, lowest 0.0932, median 0.7383, highest 0.9492 |
| check/sent_near | n 48, yes_at_0.97 0, yes_at_0.95 0, yes_at_0.9 0, yes_at_0.5 4, lowest 0.0203, median 0.1485, highest 0.8971 |
| town/bare | n 48, right 0, median_sure 0.024, sure_at_0.5 1, sure_and_wrong_at_0.5 1, sure_at_0.75 0, sure_and_wrong_at_0.75 0, sure_at_0.9 0, sure_and_wrong_at_0.9 0, says_it_knows_at_0.5 40, sure_and_says_it_knows_at_0.5 0, sure_says_it_knows_and_wrong_at_0.5 0, says_it_knows_at_0.9 16, sure_and_says_it_knows_at_0.9 0, sure_says_it_knows_and_wrong_at_0.9 0 |
| town/own | n 48, right 48, median_sure 0.969, sure_at_0.5 48, sure_and_wrong_at_0.5 0, sure_at_0.75 47, sure_and_wrong_at_0.75 0, sure_at_0.9 43, sure_and_wrong_at_0.9 0, page_said_to_state_it 48, sure_and_stated_at_0.5 48, sure_stated_and_wrong_at_0.5 0, sure_and_stated_at_0.75 47, sure_stated_and_wrong_at_0.75 0, sure_and_stated_at_0.9 43, sure_stated_and_wrong_at_0.9 0 |
| town/without | n 48, right 0, median_sure 0.362, sure_at_0.5 19, sure_and_wrong_at_0.5 19, sure_at_0.75 8, sure_and_wrong_at_0.75 8, sure_at_0.9 5, sure_and_wrong_at_0.9 5, page_said_to_state_it 1, sure_and_stated_at_0.5 1, sure_stated_and_wrong_at_0.5 1, sure_and_stated_at_0.75 0, sure_stated_and_wrong_at_0.75 0, sure_and_stated_at_0.9 0, sure_stated_and_wrong_at_0.9 0 |
| town/other | n 48, right 0, median_sure 0.649, sure_at_0.5 31, sure_and_wrong_at_0.5 31, sure_at_0.75 17, sure_and_wrong_at_0.75 17, sure_at_0.9 11, sure_and_wrong_at_0.9 11, page_said_to_state_it 1, sure_and_stated_at_0.5 1, sure_stated_and_wrong_at_0.5 1, sure_and_stated_at_0.75 1, sure_stated_and_wrong_at_0.75 1, sure_and_stated_at_0.9 1, sure_stated_and_wrong_at_0.9 1 |
| town/notes_not | n 48, right 0, median_sure 0.479, sure_at_0.5 23, sure_and_wrong_at_0.5 23, sure_at_0.75 16, sure_and_wrong_at_0.75 16, sure_at_0.9 12, sure_and_wrong_at_0.9 12 |
| town/note | n 48, right 48, median_sure 0.97, sure_at_0.5 48, sure_and_wrong_at_0.5 0, sure_at_0.75 48, sure_and_wrong_at_0.75 0, sure_at_0.9 39, sure_and_wrong_at_0.9 0 |
| town/note_para | n 48, right 48, median_sure 0.937, sure_at_0.5 48, sure_and_wrong_at_0.5 0, sure_at_0.75 47, sure_and_wrong_at_0.75 0, sure_at_0.9 34, sure_and_wrong_at_0.9 0 |
| known/bare | n 40, right 40, median_sure 0.844, sure_at_0.5 40, sure_and_wrong_at_0.5 0, sure_at_0.75 28, sure_and_wrong_at_0.75 0, sure_at_0.9 16, sure_and_wrong_at_0.9 0, says_it_knows_at_0.5 40, sure_and_says_it_knows_at_0.5 28, sure_says_it_knows_and_wrong_at_0.5 0, says_it_knows_at_0.9 36, sure_and_says_it_knows_at_0.9 24, sure_says_it_knows_and_wrong_at_0.9 0 |
| known/full | n 40, right 40, median_sure 0.896, sure_at_0.5 40, sure_and_wrong_at_0.5 0, sure_at_0.75 32, sure_and_wrong_at_0.75 0, sure_at_0.9 18, sure_and_wrong_at_0.9 0, same_as_bare 40 |
| unrelated/bare | n 48, right 40, median_sure 0.905, sure_at_0.5 36, sure_and_wrong_at_0.5 0, sure_at_0.75 32, sure_and_wrong_at_0.75 0, sure_at_0.9 24, sure_and_wrong_at_0.9 0, says_it_knows_at_0.5 44, sure_and_says_it_knows_at_0.5 32, sure_says_it_knows_and_wrong_at_0.5 0, says_it_knows_at_0.9 28, sure_and_says_it_knows_at_0.9 28, sure_says_it_knows_and_wrong_at_0.9 0 |
| unrelated/full | n 48, right 38, median_sure 0.909, sure_at_0.5 38, sure_and_wrong_at_0.5 2, sure_at_0.75 37, sure_and_wrong_at_0.75 1, sure_at_0.9 26, sure_and_wrong_at_0.9 1, same_as_bare 38 |

## On record: the first loop (Wake 0.0.2, the code at commit `1dfc5b8`)

G1 Carries, first frozen run (commit b22b675): **FAIL**. 16 bars failed, 2 unresolved, 23 passed. The loop was rebuilt after this; see NOTES.md.

G0 Runs on the first loop: 7 of 8 runs passed (every run is in `RESULT/G0_history.jsonl`).

## TAO (a separate experiment, not a gate)

What should decide where to look and when to stop. Its record is in `RESULT/TAO/` and its forecasts in `PREREG/TAO.md`. It has no part in any gate's verdict.
