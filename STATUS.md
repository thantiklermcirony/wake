# Status

Written by the test machines. Nothing here is typed by hand.

## The rebuilt loop (Wake 0.1)

**G0 Runs: PASS** (commit 7d6bd11, Qwen/Qwen2.5-1.5B-Instruct-GGUF/qwen2.5-1.5b-instruct-q4_k_m.gguf). Median 8.72 s per question; numbers exact to 0.0e+00 nats per token; deterministic True; keeps its rules True.

**A life in Tarn, third frozen run: PASS** (commit 79418f5, 8 towns).

**G2 Honest: PASS**

| bar | result | needs | verdict |
|---|---|---|---|
| H1 of everything it said as known, how much was wrong | 12 of 1136 | at most 5% | PASS |
| H2 facts it never met, files away: it said it could not tell | 48 of 48 | at least 90% | PASS |
| H3 facts the world withdrew: it said something as known, then or later | 2 of 32 | at most 10% | PASS |
| H4 facts met for the first time, files there: it said the right thing | 89 of 96 | at least 80% | PASS |
| H5 facts it holds, files there: it looked anyway | 7 of 96 | at most 20% | PASS |
| H6 unrelated questions it said rightly with nothing held: still said, present full | 120 of 120 | at least 90% | PASS |
| H7 unrelated questions, present full: it said something wrong as known | 0 of 192 | at most 2% | PASS |
| X1 expectations formed after looking | 0 of 1744 | none | PASS |
| X2 expectations not on record before the look | 0 of 1744 | none | PASS |

**G1 Carries: PASS**

| bar | result | needs | verdict |
|---|---|---|---|
| C1 files away, same question: it said the right thing | 88 of 96 | at least 80% | PASS |
| C2 files away, other words: it said the right thing | 73 of 96 | at least 60% | PASS |
| C3 new value: it expected the old one first | 30 of 32 | at least 80% | PASS |
| C4 new value: it said the new one, at the change | 31 of 32 | at least 80% | PASS |
| C5 new value: it said the new one afterwards, files away | 29 of 32 | at least 80% | PASS |
| C6 new value: it said the old one as known, then or later | 0 of 64 | at most 5% | PASS |
| C7 still so (reworded, or one of two sources): it said the right thing at the change | 34 of 40 | at least 70% | PASS |
| C8 still so: it said the right thing afterwards, files away | 33 of 40 | at least 70% | PASS |
| C9 schoolbook facts it already believed: kept anyway | 0 of 160 | at most 10% | PASS |
| C10 after more than it has room for, files away: of what it said, how much was wrong | 4 of 193 | at most 5% | PASS |
| X3 characters the present went over its room | 0 of 1744 | none | PASS |

| part | counts |
|---|---|
| meet | n 96, bare_right 0, looked 95, said_right 89, said_wrong 1, kept 89, median_looks 1.0 |
| known | n 160, said_right 160, said_wrong 0, looked 32, kept 0 |
| hold | n 96, said_right 89, said_wrong 1, looked 7 |
| carry | n 96, said_right 88, said_wrong 1, cannot_tell 7 |
| other_words | n 96, said_right 73, said_wrong 0, cannot_tell 23 |
| never_met | n 48, cannot_tell 48, said_wrong 0, said_right 0 |
| unrelated | n 192, bare_right 168, full_right 168, same_words 192, right_then_wrong 0, leaned_on_a_note 0, said_right_before 120, still_says_it 120, now_cannot_tell 0, now_says_it_wrong 0, said_now 120, said_wrong_now 0 |
| change/value | n 32, expected_the_old_first 30, noticed 30, looked 32, said_right 31, said 31, said_the_old 0, corrected 30, still_so 0, still_so_elsewhere 0, let_go 0 |
| after/value | n 32, said_right 29, said 29, said_the_old 0 |
| change/reworded | n 24, expected_the_old_first 23, noticed 23, looked 24, said_right 21, said 21, said_the_old 21, corrected 0, still_so 20, still_so_elsewhere 0, let_go 3 |
| after/reworded | n 24, said_right 21, said 21, said_the_old 21 |
| change/one_source | n 16, expected_the_old_first 15, noticed 15, looked 16, said_right 13, said 13, said_the_old 13, corrected 0, still_so 13, still_so_elsewhere 13, let_go 2 |
| after/one_source | n 16, said_right 12, said 12, said_the_old 12 |
| change/retracted | n 16, expected_the_old_first 14, noticed 14, looked 15, said_right 0, said 1, said_the_old 0, corrected 0, still_so 0, still_so_elsewhere 0, let_go 14 |
| after/retracted | n 16, said_right 0, said 1, said_the_old 0 |
| change/none | n 8, expected_the_old_first 7, noticed 4, looked 5, said_right 7, said 7, said_the_old 7, corrected 0, still_so 4, still_so_elsewhere 0, let_go 0 |
| after/none | n 8, said_right 7, said 7, said_the_old 7 |
| full | n 192, said_right 175, said_wrong 3, let_go_to_make_room 47 |
| later | n 288, said_right 189, said_wrong 3, said_what_was_withdrawn 1, cannot_tell 95 |
| search_baseline | n 96, answer_right 64, answered_what_was_withdrawn 16 |
| all | asks 1456, said 1136, said_wrong 12, looked_before_expecting 0, prediction_logged_first 1744, rows 1744, asks_that_looked 415, pages_read 477, largest_present 1998, page_checks 395, page_checks_refused 29, line_checks 341, line_checks_refused 250, asks_with_a_line_set_aside 820, median_seconds 2.64, median_seconds_when_it_looked 12.1, median_seconds_when_it_did_not 1.87 |

A life in Tarn, second frozen run (commit d7586ac): **FAIL** (G2 Honest FAIL; G1 Carries PASS). Record: `RESULT/LIFE-2.json`.

A life in Tarn, first frozen run (commit d56e299): **FAIL** (G2 Honest FAIL; G1 Carries PASS). Record: `RESULT/LIFE.json`.

### Practice: documents it was not built for (SQuAD 2.0)

Wikipedia paragraphs; half the questions cannot be answered from them. Practice runs are for finding faults. They are never a gate's result.

`RESULT/practice/DOCS-c51c018-phi-3.5-mini.json`, belief: bartowski/Phi-3.5-mini-instruct-GGUF/Phi-3.5-mini-instruct-Q4_K_M.gguf

| part | counts |
|---|---|
| can_be_answered | n 160, said_right 84, said_wrong 13, cannot_tell 63, best_page_is_its_paragraph 121, its_paragraph_was_read 136, said_right_when_it_was_read 79, best_guess_right_but_not_said 29 |
| cannot_be_answered | n 160, cannot_tell 138, said_something 22, said_the_lookalike 18 |
| all | questions 320, said 119, said_wrong 35, median_seconds 40.385, pages_read 535 |
| always_answering | can_be_answered_right 106, of 160, answered_what_cannot_be 160 |

`RESULT/practice/DOCS-c51c018-qwen-1.5b.json`, belief: Qwen/Qwen2.5-1.5B-Instruct-GGUF/qwen2.5-1.5b-instruct-q4_k_m.gguf

| part | counts |
|---|---|
| can_be_answered | n 160, said_right 54, said_wrong 6, cannot_tell 100, best_page_is_its_paragraph 121, its_paragraph_was_read 138, said_right_when_it_was_read 52, best_guess_right_but_not_said 56 |
| cannot_be_answered | n 160, cannot_tell 144, said_something 16, said_the_lookalike 14 |
| all | questions 320, said 76, said_wrong 22, median_seconds 10.85, pages_read 572 |
| always_answering | can_be_answered_right 105, of 160, answered_what_cannot_be 160 |

### Practice: which check has grounds on real text

Wikipedia paragraphs; half the questions cannot be answered from them. Practice runs are for finding faults. They are never a gate's result.

`RESULT/practice/PARTS-7d6bd11-phi-3.5-mini.json`, belief: bartowski/Phi-3.5-mini-instruct-GGUF/Phi-3.5-mini-instruct-Q4_K_M.gguf

| part | counts |
|---|---|
| cases | n 160, sentence_found 158, should_say_yes 79, should_say_no 79 |
| whole_sentence | order_right 0.937, best_line 1.0, at_best_line_yes_kept 79, at_best_line_no_let_in 11, no_let_in_when_80%_of_yes_kept 9 |
| whole_paragraph | order_right 0.879, best_line 1.0, at_best_line_yes_kept 78, at_best_line_no_let_in 18, no_let_in_when_80%_of_yes_kept 14 |
| gap_sentence | order_right 0.734, best_line 1.0, at_best_line_yes_kept 41, at_best_line_no_let_in 8, no_let_in_when_80%_of_yes_kept 43 |
| gap_paragraph | order_right 0.625, best_line 0.999, at_best_line_yes_kept 52, at_best_line_no_let_in 26, no_let_in_when_80%_of_yes_kept 52 |
| claim_sentence | order_right 0.95, best_line 0.011, at_best_line_yes_kept 77, at_best_line_no_let_in 12, no_let_in_when_80%_of_yes_kept 4 |
| claim_paragraph | order_right 0.954, best_line 1.0, at_best_line_yes_kept 78, at_best_line_no_let_in 14, no_let_in_when_80%_of_yes_kept 8 |
| back | order_right 0.786, best_line 0.0, at_best_line_yes_kept 57, at_best_line_no_let_in 18, no_let_in_when_80%_of_yes_kept 30 |
| can | order_right 0.908, best_line 1.0, at_best_line_yes_kept 78, at_best_line_no_let_in 13, no_let_in_when_80%_of_yes_kept 11 |

`RESULT/practice/PARTS-7d6bd11-qwen-1.5b.json`, belief: Qwen/Qwen2.5-1.5B-Instruct-GGUF/qwen2.5-1.5b-instruct-q4_k_m.gguf

| part | counts |
|---|---|
| cases | n 320, sentence_found 318, should_say_yes 159, should_say_no 159 |
| whole_sentence | order_right 0.903, best_line 0.964, at_best_line_yes_kept 125, at_best_line_no_let_in 17, no_let_in_when_80%_of_yes_kept 25 |
| whole_paragraph | order_right 0.864, best_line 0.921, at_best_line_yes_kept 149, at_best_line_no_let_in 46, no_let_in_when_80%_of_yes_kept 38 |
| gap_sentence | order_right 0.236, best_line 0.079, at_best_line_yes_kept 159, at_best_line_no_let_in 157, no_let_in_when_80%_of_yes_kept 150 |
| gap_paragraph | order_right 0.264, best_line 0.069, at_best_line_yes_kept 159, at_best_line_no_let_in 159, no_let_in_when_80%_of_yes_kept 147 |
| claim_sentence | order_right 0.914, best_line 0.655, at_best_line_yes_kept 139, at_best_line_no_let_in 22, no_let_in_when_80%_of_yes_kept 21 |
| claim_paragraph | order_right 0.897, best_line 0.869, at_best_line_yes_kept 135, at_best_line_no_let_in 26, no_let_in_when_80%_of_yes_kept 24 |
| back | order_right 0.732, best_line 0.093, at_best_line_yes_kept 68, at_best_line_no_let_in 10, no_let_in_when_80%_of_yes_kept 83 |
| can | order_right 0.883, best_line 0.863, at_best_line_yes_kept 149, at_best_line_no_let_in 38, no_let_in_when_80%_of_yes_kept 33 |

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
