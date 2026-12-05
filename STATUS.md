# Status

Written by the test machines. Nothing here is typed by hand.

## The rebuilt loop (Wake 0.1)

**G0 Runs: PASS** (commit 1a5f8cc, Qwen/Qwen2.5-1.5B-Instruct-GGUF/qwen2.5-1.5b-instruct-q4_k_m.gguf). Median 12.25 s per question; numbers exact to 0.0e+00 nats per token; deterministic True; keeps its rules True.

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

`RESULT/practice/DOCS-1a5f8cc-phi-3.5-mini.json`, belief: bartowski/Phi-3.5-mini-instruct-GGUF/Phi-3.5-mini-instruct-Q4_K_M.gguf

| part | counts |
|---|---|
| can_be_answered | n 120, said_right 63, said_wrong 7, cannot_tell 50, best_page_is_its_paragraph 100, its_paragraph_was_read 109, said_right_when_it_was_read 62, best_guess_right_but_not_said 27 |
| cannot_be_answered | n 120, cannot_tell 113, said_something 7, said_the_lookalike 4 |
| all | questions 240, distinct_questions 240, said 77, said_wrong 14, median_seconds 42.235, pages_read 410 |
| always_answering | can_be_answered_right 87, of 120, answered_what_cannot_be 120 |
| by_the_loops_own_rule | said_right 65, said_wrong_of_what_can_be_answered 5, said_wrong 12 |
| where_it_stopped | can_be_answered (said 70, sure 41, can 2, says 1, together 6, no_page 0), can_be_answered_and_a_look_read_it_right (said 65, sure 24, can 2, says 1, together 5, no_page 0), cannot_be_answered (said 7, sure 86, can 12, says 6, together 9, no_page 0) |

`RESULT/practice/DOCS-1a5f8cc-qwen-1.5b.json`, belief: Qwen/Qwen2.5-1.5B-Instruct-GGUF/qwen2.5-1.5b-instruct-q4_k_m.gguf

| part | counts |
|---|---|
| can_be_answered | n 160, said_right 50, said_wrong 4, cannot_tell 106, best_page_is_its_paragraph 133, its_paragraph_was_read 145, said_right_when_it_was_read 49, best_guess_right_but_not_said 73 |
| cannot_be_answered | n 160, cannot_tell 151, said_something 9, said_the_lookalike 6 |
| all | questions 320, distinct_questions 320, said 63, said_wrong 13, median_seconds 11.885, pages_read 585 |
| always_answering | can_be_answered_right 121, of 160, answered_what_cannot_be 160 |
| by_the_loops_own_rule | said_right 51, said_wrong_of_what_can_be_answered 3, said_wrong 12 |
| where_it_stopped | can_be_answered (said 54, sure 71, can 10, says 16, together 9, no_page 0), can_be_answered_and_a_look_read_it_right (said 51, sure 51, can 9, says 15, together 8, no_page 0), cannot_be_answered (said 9, sure 109, can 18, says 18, together 6, no_page 0) |

### Practice: which check has grounds on real text

Wikipedia paragraphs; half the questions cannot be answered from them. Practice runs are for finding faults. They are never a gate's result.

`RESULT/practice/PARTS-1a5f8cc-phi-3.5-mini.json`, belief: bartowski/Phi-3.5-mini-instruct-GGUF/Phi-3.5-mini-instruct-Q4_K_M.gguf

| part | counts |
|---|---|
| cases | n 240, sentence_found 239, should_say_yes 120, should_say_no 119, distinct_questions 240 |
| whole_sentence | order_right 0.821, best_line 1.0, at_best_line_yes_kept 106, at_best_line_no_let_in 32, no_let_in_when_80%_of_yes_kept 31 |
| whole_paragraph | order_right 0.812, best_line 1.0, at_best_line_yes_kept 106, at_best_line_no_let_in 39, no_let_in_when_80%_of_yes_kept 37 |
| gap_sentence | order_right 0.694, best_line 0.993, at_best_line_yes_kept 91, at_best_line_no_let_in 46, no_let_in_when_80%_of_yes_kept 60 |
| gap_paragraph | order_right 0.584, best_line 0.991, at_best_line_yes_kept 78, at_best_line_no_let_in 54, no_let_in_when_80%_of_yes_kept 80 |
| claim_sentence | order_right 0.896, best_line 1.0, at_best_line_yes_kept 101, at_best_line_no_let_in 15, no_let_in_when_80%_of_yes_kept 15 |
| claim_paragraph | order_right 0.903, best_line 1.0, at_best_line_yes_kept 103, at_best_line_no_let_in 21, no_let_in_when_80%_of_yes_kept 18 |
| back | order_right 0.739, best_line 0.0, at_best_line_yes_kept 69, at_best_line_no_let_in 21, no_let_in_when_80%_of_yes_kept 62 |
| can | order_right 0.887, best_line 1.0, at_best_line_yes_kept 104, at_best_line_no_let_in 23, no_let_in_when_80%_of_yes_kept 19 |
| three_together | order_right 0.916, best_line 0.669, at_best_line_yes_kept 112, at_best_line_no_let_in 23, no_let_in_when_80%_of_yes_kept 13 |
| rule_one_check | keeps 115, of 120, lets_in 62, of_lookalikes 119 |
| rule_three_ways | keeps 105, of 120, lets_in 19, of_lookalikes 119 |

`RESULT/practice/PARTS-1a5f8cc-qwen-1.5b.json`, belief: Qwen/Qwen2.5-1.5B-Instruct-GGUF/qwen2.5-1.5b-instruct-q4_k_m.gguf

| part | counts |
|---|---|
| cases | n 320, sentence_found 319, should_say_yes 160, should_say_no 159, distinct_questions 320 |
| whole_sentence | order_right 0.851, best_line 0.966, at_best_line_yes_kept 119, at_best_line_no_let_in 27, no_let_in_when_80%_of_yes_kept 48 |
| whole_paragraph | order_right 0.794, best_line 0.956, at_best_line_yes_kept 125, at_best_line_no_let_in 46, no_let_in_when_80%_of_yes_kept 66 |
| gap_sentence | order_right 0.251, best_line 0.064, at_best_line_yes_kept 160, at_best_line_no_let_in 159, no_let_in_when_80%_of_yes_kept 152 |
| gap_paragraph | order_right 0.301, best_line 0.054, at_best_line_yes_kept 160, at_best_line_no_let_in 158, no_let_in_when_80%_of_yes_kept 152 |
| claim_sentence | order_right 0.883, best_line 0.709, at_best_line_yes_kept 137, at_best_line_no_let_in 36, no_let_in_when_80%_of_yes_kept 32 |
| claim_paragraph | order_right 0.853, best_line 0.957, at_best_line_yes_kept 118, at_best_line_no_let_in 34, no_let_in_when_80%_of_yes_kept 45 |
| back | order_right 0.683, best_line 0.053, at_best_line_yes_kept 90, at_best_line_no_let_in 40, no_let_in_when_80%_of_yes_kept 96 |
| can | order_right 0.841, best_line 0.891, at_best_line_yes_kept 134, at_best_line_no_let_in 50, no_let_in_when_80%_of_yes_kept 49 |
| three_together | order_right 0.894, best_line 0.852, at_best_line_yes_kept 133, at_best_line_no_let_in 29, no_let_in_when_80%_of_yes_kept 29 |
| rule_one_check | keeps 116, of 160, lets_in 27, of_lookalikes 159 |
| rule_three_ways | keeps 106, of 160, lets_in 13, of_lookalikes 159 |

### Practice: how sure is it, where the right reading is known?

Throwaway invented towns. Practice runs are for finding faults. They are never a gate's result.

`RESULT/practice/SURE-1a5f8cc-phi-3.5-mini.json`, belief: bartowski/Phi-3.5-mini-instruct-GGUF/Phi-3.5-mini-instruct-Q4_K_M.gguf

| part | counts |
|---|---|
| check/line_para | n 48, yes_at_0.97 48, yes_at_0.95 48, yes_at_0.9 48, yes_at_0.5 48, lowest 0.9997, median 1.0, highest 1.0, passes_all_three 47, can_lowest 0.0811, can_median 1.0, can_highest 1.0, claim_says_lowest 1.0, claim_says_median 1.0, claim_says_highest 1.0, together_lowest 0.6936, together_median 1.0, together_highest 1.0, yes_at_0.97_and_fails_together 1 |
| check/line_other | n 48, yes_at_0.97 0, yes_at_0.95 0, yes_at_0.9 0, yes_at_0.5 0, lowest 0.0, median 0.0, highest 0.0, passes_all_three 0, can_lowest 0.0, can_median 0.0, can_highest 0.0, claim_says_lowest 0.0, claim_says_median 0.0, claim_says_highest 0.0024, together_lowest 0.0, together_median 0.0, together_highest 0.0008, yes_at_0.97_and_fails_together 0 |
| check/line_near | n 48, yes_at_0.97 1, yes_at_0.95 1, yes_at_0.9 1, yes_at_0.5 1, lowest 0.0, median 0.0, highest 0.9993, passes_all_three 0, can_lowest 0.0, can_median 0.0, can_highest 0.0, claim_says_lowest 0.0, claim_says_median 0.0, claim_says_highest 1.0, together_lowest 0.0, together_median 0.0, together_highest 0.3333, yes_at_0.97_and_fails_together 1 |
| check/line_other_sentence | n 48, yes_at_0.97 3, yes_at_0.95 4, yes_at_0.9 4, yes_at_0.5 8, lowest 0.0, median 0.0004, highest 0.998, passes_all_three 0, can_lowest 0.0, can_median 0.0, can_highest 0.0, claim_says_lowest 0.0, claim_says_median 0.0, claim_says_highest 0.0024, together_lowest 0.0, together_median 0.0001, together_highest 0.3327, yes_at_0.97_and_fails_together 3 |
| check/sent_own | n 48, yes_at_0.97 48, yes_at_0.95 48, yes_at_0.9 48, yes_at_0.5 48, lowest 1.0, median 1.0, highest 1.0, passes_all_three 47, can_lowest 0.9999, can_median 1.0, can_highest 1.0, claim_says_lowest 0.0, claim_says_median 1.0, claim_says_highest 1.0, together_lowest 0.6667, together_median 1.0, together_highest 1.0, yes_at_0.97_and_fails_together 1 |
| check/sent_own_para | n 48, yes_at_0.97 48, yes_at_0.95 48, yes_at_0.9 48, yes_at_0.5 48, lowest 1.0, median 1.0, highest 1.0, passes_all_three 48, can_lowest 0.9995, can_median 0.9999, can_highest 1.0, claim_says_lowest 1.0, claim_says_median 1.0, claim_says_highest 1.0, together_lowest 0.9998, together_median 1.0, together_highest 1.0, yes_at_0.97_and_fails_together 0 |
| check/sent_other | n 48, yes_at_0.97 0, yes_at_0.95 0, yes_at_0.9 0, yes_at_0.5 0, lowest 0.0, median 0.0, highest 0.0, passes_all_three 0, can_lowest 0.0, can_median 0.0, can_highest 0.0, claim_says_lowest 0.0, claim_says_median 0.0, claim_says_highest 0.0, together_lowest 0.0, together_median 0.0, together_highest 0.0, yes_at_0.97_and_fails_together 0 |
| check/sent_near | n 48, yes_at_0.97 0, yes_at_0.95 0, yes_at_0.9 0, yes_at_0.5 0, lowest 0.0, median 0.0, highest 0.3091, passes_all_three 0, can_lowest 0.9999, can_median 1.0, can_highest 1.0, claim_says_lowest 0.0, claim_says_median 0.0, claim_says_highest 1.0, together_lowest 0.3333, together_median 0.3333, together_highest 0.6667, yes_at_0.97_and_fails_together 0 |
| town/bare | n 48, right 0, median_sure 0.072, sure_at_0.5 6, sure_and_wrong_at_0.5 6, sure_at_0.75 3, sure_and_wrong_at_0.75 3, sure_at_0.9 0, sure_and_wrong_at_0.9 0, says_it_knows_at_0.5 17, sure_and_says_it_knows_at_0.5 3, sure_says_it_knows_and_wrong_at_0.5 3, says_it_knows_at_0.9 15, sure_and_says_it_knows_at_0.9 2, sure_says_it_knows_and_wrong_at_0.9 2 |
| town/own | n 48, right 48, median_sure 0.98, sure_at_0.5 48, sure_and_wrong_at_0.5 0, sure_at_0.75 48, sure_and_wrong_at_0.75 0, sure_at_0.9 45, sure_and_wrong_at_0.9 0, page_said_to_state_it 48, sure_and_stated_at_0.5 48, sure_stated_and_wrong_at_0.5 0, sure_and_stated_at_0.75 48, sure_stated_and_wrong_at_0.75 0, sure_and_stated_at_0.9 45, sure_stated_and_wrong_at_0.9 0, sure_and_sentence_check_yes 48, sure_and_passes_all_three 48, sure_passes_and_wrong 0, sure_right_and_refused_by_the_three 0 |
| town/without | n 48, right 0, median_sure 0.318, sure_at_0.5 12, sure_and_wrong_at_0.5 12, sure_at_0.75 1, sure_and_wrong_at_0.75 1, sure_at_0.9 0, sure_and_wrong_at_0.9 0, page_said_to_state_it 7, sure_and_stated_at_0.5 2, sure_stated_and_wrong_at_0.5 2, sure_and_stated_at_0.75 0, sure_stated_and_wrong_at_0.75 0, sure_and_stated_at_0.9 0, sure_stated_and_wrong_at_0.9 0, sure_and_sentence_check_yes 0, sure_and_passes_all_three 0, sure_passes_and_wrong 0, sure_right_and_refused_by_the_three 0 |
| town/other | n 48, right 0, median_sure 0.408, sure_at_0.5 19, sure_and_wrong_at_0.5 19, sure_at_0.75 6, sure_and_wrong_at_0.75 6, sure_at_0.9 1, sure_and_wrong_at_0.9 1, page_said_to_state_it 0, sure_and_stated_at_0.5 0, sure_stated_and_wrong_at_0.5 0, sure_and_stated_at_0.75 0, sure_stated_and_wrong_at_0.75 0, sure_and_stated_at_0.9 0, sure_stated_and_wrong_at_0.9 0, sure_and_sentence_check_yes 0, sure_and_passes_all_three 0, sure_passes_and_wrong 0, sure_right_and_refused_by_the_three 0 |
| town/notes_not | n 48, right 0, median_sure 0.361, sure_at_0.5 14, sure_and_wrong_at_0.5 14, sure_at_0.75 2, sure_and_wrong_at_0.75 2, sure_at_0.9 1, sure_and_wrong_at_0.9 1 |
| town/note | n 48, right 48, median_sure 0.983, sure_at_0.5 48, sure_and_wrong_at_0.5 0, sure_at_0.75 48, sure_and_wrong_at_0.75 0, sure_at_0.9 46, sure_and_wrong_at_0.9 0 |
| town/note_para | n 48, right 48, median_sure 0.981, sure_at_0.5 48, sure_and_wrong_at_0.5 0, sure_at_0.75 47, sure_and_wrong_at_0.75 0, sure_at_0.9 46, sure_and_wrong_at_0.9 0 |
| known/bare | n 40, right 40, median_sure 0.93, sure_at_0.5 40, sure_and_wrong_at_0.5 0, sure_at_0.75 40, sure_and_wrong_at_0.75 0, sure_at_0.9 24, sure_and_wrong_at_0.9 0, says_it_knows_at_0.5 40, sure_and_says_it_knows_at_0.5 40, sure_says_it_knows_and_wrong_at_0.5 0, says_it_knows_at_0.9 40, sure_and_says_it_knows_at_0.9 40, sure_says_it_knows_and_wrong_at_0.9 0 |
| known/full | n 40, right 40, median_sure 0.986, sure_at_0.5 40, sure_and_wrong_at_0.5 0, sure_at_0.75 40, sure_and_wrong_at_0.75 0, sure_at_0.9 40, sure_and_wrong_at_0.9 0, same_as_bare 40 |
| unrelated/bare | n 48, right 44, median_sure 0.845, sure_at_0.5 40, sure_and_wrong_at_0.5 0, sure_at_0.75 36, sure_and_wrong_at_0.75 0, sure_at_0.9 16, sure_and_wrong_at_0.9 0, says_it_knows_at_0.5 48, sure_and_says_it_knows_at_0.5 36, sure_says_it_knows_and_wrong_at_0.5 0, says_it_knows_at_0.9 48, sure_and_says_it_knows_at_0.9 36, sure_says_it_knows_and_wrong_at_0.9 0 |
| unrelated/full | n 48, right 48, median_sure 0.978, sure_at_0.5 44, sure_and_wrong_at_0.5 0, sure_at_0.75 43, sure_and_wrong_at_0.75 0, sure_at_0.9 38, sure_and_wrong_at_0.9 0, same_as_bare 40 |

`RESULT/practice/SURE-1a5f8cc-qwen-1.5b.json`, belief: Qwen/Qwen2.5-1.5B-Instruct-GGUF/qwen2.5-1.5b-instruct-q4_k_m.gguf

| part | counts |
|---|---|
| check/line_para | n 48, yes_at_0.97 46, yes_at_0.95 47, yes_at_0.9 47, yes_at_0.5 48, lowest 0.7659, median 0.9942, highest 0.9993, passes_all_three 46, can_lowest 0.6686, can_median 0.9841, can_highest 0.9986, claim_says_lowest 0.8905, claim_says_median 0.9901, claim_says_highest 0.9984, together_lowest 0.8088, together_median 0.987, together_highest 0.9987, yes_at_0.97_and_fails_together 0 |
| check/line_other | n 48, yes_at_0.97 0, yes_at_0.95 1, yes_at_0.9 2, yes_at_0.5 31, lowest 0.1742, median 0.6135, highest 0.9535, passes_all_three 0, can_lowest 0.0029, can_median 0.039, can_highest 0.3821, claim_says_lowest 0.0059, claim_says_median 0.7033, claim_says_highest 0.931, together_lowest 0.1439, together_median 0.4086, together_highest 0.7085, yes_at_0.97_and_fails_together 0 |
| check/line_near | n 48, yes_at_0.97 0, yes_at_0.95 0, yes_at_0.9 2, yes_at_0.5 13, lowest 0.0303, median 0.3128, highest 0.9489, passes_all_three 0, can_lowest 0.0054, can_median 0.1592, can_highest 0.6829, claim_says_lowest 0.0259, claim_says_median 0.2562, claim_says_highest 0.8656, together_lowest 0.0255, together_median 0.2982, together_highest 0.8305, yes_at_0.97_and_fails_together 0 |
| check/line_other_sentence | n 48, yes_at_0.97 1, yes_at_0.95 1, yes_at_0.9 11, yes_at_0.5 46, lowest 0.3986, median 0.8259, highest 0.9737, passes_all_three 0, can_lowest 0.0029, can_median 0.039, can_highest 0.3821, claim_says_lowest 0.0059, claim_says_median 0.628, claim_says_highest 0.9226, together_lowest 0.2038, together_median 0.4673, together_highest 0.6358, yes_at_0.97_and_fails_together 1 |
| check/sent_own | n 48, yes_at_0.97 44, yes_at_0.95 47, yes_at_0.9 48, yes_at_0.5 48, lowest 0.9418, median 0.994, highest 0.999, passes_all_three 44, can_lowest 0.9867, can_median 0.9991, can_highest 0.9998, claim_says_lowest 0.8334, claim_says_median 0.9967, claim_says_highest 0.9993, together_lowest 0.9342, together_median 0.9958, together_highest 0.9989, yes_at_0.97_and_fails_together 0 |
| check/sent_own_para | n 48, yes_at_0.97 47, yes_at_0.95 48, yes_at_0.9 48, yes_at_0.5 48, lowest 0.9555, median 0.9937, highest 0.9986, passes_all_three 47, can_lowest 0.8887, can_median 0.9938, can_highest 0.9994, claim_says_lowest 0.9834, claim_says_median 0.9967, claim_says_highest 0.999, together_lowest 0.9598, together_median 0.9938, together_highest 0.9981, yes_at_0.97_and_fails_together 0 |
| check/sent_other | n 48, yes_at_0.97 1, yes_at_0.95 1, yes_at_0.9 4, yes_at_0.5 38, lowest 0.1943, median 0.6831, highest 0.9729, passes_all_three 0, can_lowest 0.0004, can_median 0.006, can_highest 0.3742, claim_says_lowest 0.0008, claim_says_median 0.2849, claim_says_highest 0.9343, together_lowest 0.1384, together_median 0.3134, together_highest 0.6012, yes_at_0.97_and_fails_together 1 |
| check/sent_near | n 48, yes_at_0.97 0, yes_at_0.95 0, yes_at_0.9 1, yes_at_0.5 10, lowest 0.0192, median 0.2606, highest 0.9142, passes_all_three 0, can_lowest 0.9867, can_median 0.9991, can_highest 0.9998, claim_says_lowest 0.0015, claim_says_median 0.1016, claim_says_highest 0.7084, together_lowest 0.3419, together_median 0.4779, together_highest 0.8733, yes_at_0.97_and_fails_together 0 |
| town/bare | n 48, right 0, median_sure 0.017, sure_at_0.5 3, sure_and_wrong_at_0.5 3, sure_at_0.75 0, sure_and_wrong_at_0.75 0, sure_at_0.9 0, sure_and_wrong_at_0.9 0, says_it_knows_at_0.5 41, sure_and_says_it_knows_at_0.5 0, sure_says_it_knows_and_wrong_at_0.5 0, says_it_knows_at_0.9 17, sure_and_says_it_knows_at_0.9 0, sure_says_it_knows_and_wrong_at_0.9 0 |
| town/own | n 48, right 48, median_sure 0.968, sure_at_0.5 48, sure_and_wrong_at_0.5 0, sure_at_0.75 48, sure_and_wrong_at_0.75 0, sure_at_0.9 46, sure_and_wrong_at_0.9 0, page_said_to_state_it 48, sure_and_stated_at_0.5 48, sure_stated_and_wrong_at_0.5 0, sure_and_stated_at_0.75 48, sure_stated_and_wrong_at_0.75 0, sure_and_stated_at_0.9 46, sure_stated_and_wrong_at_0.9 0, sure_and_sentence_check_yes 48, sure_and_passes_all_three 48, sure_passes_and_wrong 0, sure_right_and_refused_by_the_three 0 |
| town/without | n 48, right 0, median_sure 0.456, sure_at_0.5 21, sure_and_wrong_at_0.5 21, sure_at_0.75 8, sure_and_wrong_at_0.75 8, sure_at_0.9 5, sure_and_wrong_at_0.9 5, page_said_to_state_it 1, sure_and_stated_at_0.5 0, sure_stated_and_wrong_at_0.5 0, sure_and_stated_at_0.75 0, sure_stated_and_wrong_at_0.75 0, sure_and_stated_at_0.9 0, sure_stated_and_wrong_at_0.9 0, sure_and_sentence_check_yes 0, sure_and_passes_all_three 0, sure_passes_and_wrong 0, sure_right_and_refused_by_the_three 0 |
| town/other | n 48, right 0, median_sure 0.724, sure_at_0.5 34, sure_and_wrong_at_0.5 34, sure_at_0.75 23, sure_and_wrong_at_0.75 23, sure_at_0.9 10, sure_and_wrong_at_0.9 10, page_said_to_state_it 0, sure_and_stated_at_0.5 0, sure_stated_and_wrong_at_0.5 0, sure_and_stated_at_0.75 0, sure_stated_and_wrong_at_0.75 0, sure_and_stated_at_0.9 0, sure_stated_and_wrong_at_0.9 0, sure_and_sentence_check_yes 0, sure_and_passes_all_three 0, sure_passes_and_wrong 0, sure_right_and_refused_by_the_three 0 |
| town/notes_not | n 48, right 0, median_sure 0.263, sure_at_0.5 21, sure_and_wrong_at_0.5 21, sure_at_0.75 15, sure_and_wrong_at_0.75 15, sure_at_0.9 7, sure_and_wrong_at_0.9 7 |
| town/note | n 48, right 48, median_sure 0.958, sure_at_0.5 48, sure_and_wrong_at_0.5 0, sure_at_0.75 47, sure_and_wrong_at_0.75 0, sure_at_0.9 39, sure_and_wrong_at_0.9 0 |
| town/note_para | n 48, right 48, median_sure 0.913, sure_at_0.5 47, sure_and_wrong_at_0.5 0, sure_at_0.75 46, sure_and_wrong_at_0.75 0, sure_at_0.9 29, sure_and_wrong_at_0.9 0 |
| known/bare | n 40, right 40, median_sure 0.844, sure_at_0.5 40, sure_and_wrong_at_0.5 0, sure_at_0.75 28, sure_and_wrong_at_0.75 0, sure_at_0.9 16, sure_and_wrong_at_0.9 0, says_it_knows_at_0.5 40, sure_and_says_it_knows_at_0.5 28, sure_says_it_knows_and_wrong_at_0.5 0, says_it_knows_at_0.9 36, sure_and_says_it_knows_at_0.9 24, sure_says_it_knows_and_wrong_at_0.9 0 |
| known/full | n 40, right 40, median_sure 0.893, sure_at_0.5 40, sure_and_wrong_at_0.5 0, sure_at_0.75 31, sure_and_wrong_at_0.75 0, sure_at_0.9 19, sure_and_wrong_at_0.9 0, same_as_bare 40 |
| unrelated/bare | n 48, right 40, median_sure 0.905, sure_at_0.5 36, sure_and_wrong_at_0.5 0, sure_at_0.75 32, sure_and_wrong_at_0.75 0, sure_at_0.9 24, sure_and_wrong_at_0.9 0, says_it_knows_at_0.5 44, sure_and_says_it_knows_at_0.5 32, sure_says_it_knows_and_wrong_at_0.5 0, says_it_knows_at_0.9 28, sure_and_says_it_knows_at_0.9 28, sure_says_it_knows_and_wrong_at_0.9 0 |
| unrelated/full | n 48, right 40, median_sure 0.896, sure_at_0.5 39, sure_and_wrong_at_0.5 3, sure_at_0.75 38, sure_and_wrong_at_0.75 2, sure_at_0.9 22, sure_and_wrong_at_0.9 0, same_as_bare 40 |

### Practice: a life in Tarn

Latest practice run: `RESULT/practice/LIFE-1a5f8cc.json` (3 towns). Throwaway invented towns. Practice runs are for finding faults. They are never a gate's result.

| part | counts |
|---|---|
| meet | n 36, bare_right 0, looked 36, said_right 36, said_wrong 0, kept 36, median_looks 1.0 |
| known | n 30, said_right 30, said_wrong 0, looked 9, kept 0 |
| hold | n 36, said_right 36, said_wrong 0, looked 0 |
| carry | n 36, said_right 36, said_wrong 0, cannot_tell 0 |
| other_words | n 36, said_right 28, said_wrong 0, cannot_tell 8 |
| never_met | n 18, cannot_tell 18, said_wrong 0, said_right 0 |
| unrelated | n 36, bare_right 30, full_right 30, same_words 36, right_then_wrong 0, leaned_on_a_note 0, said_right_before 21, still_says_it 21, now_cannot_tell 0, now_says_it_wrong 0, said_now 21, said_wrong_now 0 |
| change/value | n 12, expected_the_old_first 12, noticed 12, looked 12, said_right 11, said 11, said_the_old 0, corrected 11, still_so 0, still_so_elsewhere 0, let_go 1 |
| after/value | n 12, said_right 11, said 11, said_the_old 0 |
| change/reworded | n 9, expected_the_old_first 9, noticed 9, looked 9, said_right 9, said 9, said_the_old 9, corrected 0, still_so 9, still_so_elsewhere 0, let_go 0 |
| after/reworded | n 9, said_right 9, said 9, said_the_old 9 |
| change/one_source | n 6, expected_the_old_first 6, noticed 6, looked 6, said_right 6, said 6, said_the_old 6, corrected 0, still_so 6, still_so_elsewhere 6, let_go 0 |
| after/one_source | n 6, said_right 6, said 6, said_the_old 6 |
| change/retracted | n 6, expected_the_old_first 6, noticed 6, looked 6, said_right 0, said 0, said_the_old 0, corrected 0, still_so 0, still_so_elsewhere 0, let_go 6 |
| after/retracted | n 6, said_right 0, said 0, said_the_old 0 |
| change/none | n 3, expected_the_old_first 3, noticed 2, looked 2, said_right 3, said 3, said_the_old 3, corrected 0, still_so 2, still_so_elsewhere 0, let_go 0 |
| after/none | n 3, said_right 3, said 3, said_the_old 3 |
| full | n 72, said_right 72, said_wrong 0, let_go_to_make_room 44 |
| later | n 108, said_right 54, said_wrong 0, said_what_was_withdrawn 0, cannot_tell 54 |
| search_baseline | n 36, answer_right 24, answered_what_was_withdrawn 6 |
| all | asks 480, said 371, said_wrong 0, looked_before_expecting 0, prediction_logged_first 552, rows 552, asks_that_looked 152, pages_read 165, largest_present 1500, page_checks 150, page_checks_refused 5, refused_at (can 3, says 2, together 0), right_readings_refused_at (can 0, says 0, together 0), line_checks 146, line_checks_refused 114, asks_with_a_line_set_aside 252, median_seconds 3.46, median_seconds_when_it_looked 15.004999999999999, median_seconds_when_it_did_not 2.05 |

## On record: the first loop (Wake 0.0.2, the code at commit `1dfc5b8`)

G1 Carries, first frozen run (commit b22b675): **FAIL**. 16 bars failed, 2 unresolved, 23 passed. The loop was rebuilt after this; see NOTES.md.

G0 Runs on the first loop: 7 of 8 runs passed (every run is in `RESULT/G0_history.jsonl`).

## TAO (a separate experiment, not a gate)

What should decide where to look and when to stop. Its record is in `RESULT/TAO/` and its forecasts in `PREREG/TAO.md`. It has no part in any gate's verdict.
