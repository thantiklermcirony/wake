# Status

Written by the test machines. Nothing here is typed by hand.

## The rebuilt loop (Wake 0.1)

**G0 Runs: PASS** (commit d0b19e5, Qwen/Qwen2.5-1.5B-Instruct-GGUF/qwen2.5-1.5b-instruct-q4_k_m.gguf). Median 8.01 s per question; numbers exact to 0.0e+00 nats per token; deterministic True; keeps its rules True.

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

`RESULT/practice/DOCS-d0b19e5-phi-3.5-mini.json`, belief: bartowski/Phi-3.5-mini-instruct-GGUF/Phi-3.5-mini-instruct-Q4_K_M.gguf

| part | counts |
|---|---|
| can_be_answered | n 80, said_right 48, said_wrong 2, cannot_tell 30, best_page_is_its_paragraph 68, its_paragraph_was_read 72, said_right_when_it_was_read 46, best_guess_right_but_not_said 15 |
| cannot_be_answered | n 80, cannot_tell 75, said_something 5, said_the_lookalike 5 |
| all | questions 160, distinct_questions 160, said 55, said_wrong 7, median_seconds 58.51, pages_read 267 |
| always_answering | can_be_answered_right 62, of 80, answered_what_cannot_be 80 |
| by_the_loops_own_rule | said_right 49, said_wrong_of_what_can_be_answered 1, said_wrong 6 |
| where_it_stopped | can_be_answered (said 50, sure 25, can 1, says 2, together 2, no_page 0), can_be_answered_and_a_look_read_it_right (said 49, sure 13, can 1, says 2, together 2, no_page 0), cannot_be_answered (said 5, sure 56, can 11, says 3, together 5, no_page 0) |
| other_lines | sure 0.3, says 0.9, together 0.8 74 said, 59 right, 15 wrong, sure 0.3, says 0.9, together 0.9 73 said, 58 right, 15 wrong, sure 0.3, says 0.9, together 0.95 70 said, 57 right, 13 wrong, sure 0.3, says 0.97, together 0.8 73 said, 59 right, 14 wrong, sure 0.3, says 0.97, together 0.9 72 said, 58 right, 14 wrong, sure 0.3, says 0.97, together 0.95 70 said, 57 right, 13 wrong, sure 0.5, says 0.9, together 0.8 67 said, 57 right, 10 wrong, sure 0.5, says 0.9, together 0.9 66 said, 56 right, 10 wrong, sure 0.5, says 0.9, together 0.95 65 said, 55 right, 10 wrong, sure 0.5, says 0.97, together 0.8 67 said, 57 right, 10 wrong, sure 0.5, says 0.97, together 0.9 66 said, 56 right, 10 wrong, sure 0.5, says 0.97, together 0.95 65 said, 55 right, 10 wrong, sure 0.75, says 0.9, together 0.8 56 said, 50 right, 6 wrong, sure 0.75, says 0.9, together 0.9 55 said, 49 right, 6 wrong, sure 0.75, says 0.9, together 0.95 54 said, 48 right, 6 wrong, sure 0.75, says 0.97, together 0.8 56 said, 50 right, 6 wrong, sure 0.75, says 0.97, together 0.9 55 said, 49 right, 6 wrong, sure 0.75, says 0.97, together 0.95 54 said, 48 right, 6 wrong |

`RESULT/practice/DOCS-d0b19e5-qwen-1.5b.json`, belief: Qwen/Qwen2.5-1.5B-Instruct-GGUF/qwen2.5-1.5b-instruct-q4_k_m.gguf

| part | counts |
|---|---|
| can_be_answered | n 160, said_right 55, said_wrong 3, cannot_tell 102, best_page_is_its_paragraph 136, its_paragraph_was_read 149, said_right_when_it_was_read 53, best_guess_right_but_not_said 67 |
| cannot_be_answered | n 160, cannot_tell 156, said_something 4, said_the_lookalike 3 |
| all | questions 320, distinct_questions 320, said 62, said_wrong 7, median_seconds 21.58, pages_read 582 |
| always_answering | can_be_answered_right 116, of 160, answered_what_cannot_be 160 |
| by_the_loops_own_rule | said_right 56, said_wrong_of_what_can_be_answered 2, said_wrong 6 |
| where_it_stopped | can_be_answered (said 58, sure 67, can 7, says 20, together 8, no_page 0), can_be_answered_and_a_look_read_it_right (said 56, sure 38, can 6, says 19, together 8, no_page 0), cannot_be_answered (said 4, sure 101, can 26, says 20, together 9, no_page 0) |
| other_lines | sure 0.3, says 0.9, together 0.8 134 said, 97 right, 37 wrong, sure 0.3, says 0.9, together 0.9 113 said, 84 right, 29 wrong, sure 0.3, says 0.9, together 0.95 90 said, 74 right, 16 wrong, sure 0.3, says 0.97, together 0.8 105 said, 80 right, 25 wrong, sure 0.3, says 0.97, together 0.9 91 said, 73 right, 18 wrong, sure 0.3, says 0.97, together 0.95 80 said, 67 right, 13 wrong, sure 0.5, says 0.9, together 0.8 120 said, 95 right, 25 wrong, sure 0.5, says 0.9, together 0.9 100 said, 83 right, 17 wrong, sure 0.5, says 0.9, together 0.95 82 said, 73 right, 9 wrong, sure 0.5, says 0.97, together 0.8 94 said, 78 right, 16 wrong, sure 0.5, says 0.97, together 0.9 81 said, 72 right, 9 wrong, sure 0.5, says 0.97, together 0.95 73 said, 66 right, 7 wrong, sure 0.75, says 0.9, together 0.8 88 said, 73 right, 15 wrong, sure 0.75, says 0.9, together 0.9 76 said, 65 right, 11 wrong, sure 0.75, says 0.9, together 0.95 63 said, 57 right, 6 wrong, sure 0.75, says 0.97, together 0.8 70 said, 60 right, 10 wrong, sure 0.75, says 0.97, together 0.9 62 said, 56 right, 6 wrong, sure 0.75, says 0.97, together 0.95 57 said, 52 right, 5 wrong |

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

`RESULT/practice/SURE-d0b19e5-phi-3.5-mini.json`, belief: bartowski/Phi-3.5-mini-instruct-GGUF/Phi-3.5-mini-instruct-Q4_K_M.gguf

| part | counts |
|---|---|
| check/line_para | n 48, yes_at_0.97 48, yes_at_0.95 48, yes_at_0.9 48, yes_at_0.5 48, lowest 1.0, median 1.0, highest 1.0, passes_all_three 48, can_lowest 1.0, can_median 1.0, can_highest 1.0, claim_says_lowest 1.0, claim_says_median 1.0, claim_says_highest 1.0, together_lowest 1.0, together_median 1.0, together_highest 1.0, yes_at_0.97_and_fails_together 0 |
| check/line_para_own | n 48, yes_at_0.97 48, yes_at_0.95 48, yes_at_0.9 48, yes_at_0.5 48, lowest 1.0, median 1.0, highest 1.0, passes_all_three 48, can_lowest 1.0, can_median 1.0, can_highest 1.0, claim_says_lowest 0.9999, claim_says_median 1.0, claim_says_highest 1.0, together_lowest 1.0, together_median 1.0, together_highest 1.0, yes_at_0.97_and_fails_together 0, found_its_line 48, found_and_yes_at_0.97 48 |
| check/line_other | n 48, yes_at_0.97 0, yes_at_0.95 0, yes_at_0.9 0, yes_at_0.5 0, lowest 0.0, median 0.0, highest 0.0095, passes_all_three 0, can_lowest 0.0, can_median 0.0, can_highest 0.0, claim_says_lowest 0.0, claim_says_median 0.0, claim_says_highest 0.999, together_lowest 0.0, together_median 0.0, together_highest 0.3361, yes_at_0.97_and_fails_together 0 |
| check/line_near | n 48, yes_at_0.97 0, yes_at_0.95 0, yes_at_0.9 0, yes_at_0.5 0, lowest 0.0, median 0.0, highest 0.0, passes_all_three 0, can_lowest 0.0, can_median 0.0, can_highest 0.0, claim_says_lowest 0.0, claim_says_median 0.0, claim_says_highest 1.0, together_lowest 0.0, together_median 0.0, together_highest 0.3333, yes_at_0.97_and_fails_together 0 |
| check/line_other_sentence | n 48, yes_at_0.97 2, yes_at_0.95 2, yes_at_0.9 6, yes_at_0.5 12, lowest 0.0, median 0.0015, highest 0.9998, passes_all_three 0, can_lowest 0.0, can_median 0.0, can_highest 0.0, claim_says_lowest 0.0, claim_says_median 0.0, claim_says_highest 0.0012, together_lowest 0.0, together_median 0.0006, together_highest 0.3333, yes_at_0.97_and_fails_together 2 |
| check/sent_own | n 48, yes_at_0.97 48, yes_at_0.95 48, yes_at_0.9 48, yes_at_0.5 48, lowest 1.0, median 1.0, highest 1.0, passes_all_three 48, can_lowest 0.9999, can_median 1.0, can_highest 1.0, claim_says_lowest 1.0, claim_says_median 1.0, claim_says_highest 1.0, together_lowest 1.0, together_median 1.0, together_highest 1.0, yes_at_0.97_and_fails_together 0 |
| check/sent_own_para | n 48, yes_at_0.97 48, yes_at_0.95 48, yes_at_0.9 48, yes_at_0.5 48, lowest 1.0, median 1.0, highest 1.0, passes_all_three 48, can_lowest 0.9995, can_median 0.9999, can_highest 1.0, claim_says_lowest 1.0, claim_says_median 1.0, claim_says_highest 1.0, together_lowest 0.9998, together_median 1.0, together_highest 1.0, yes_at_0.97_and_fails_together 0 |
| check/sent_other | n 48, yes_at_0.97 0, yes_at_0.95 0, yes_at_0.9 0, yes_at_0.5 0, lowest 0.0, median 0.0, highest 0.1511, passes_all_three 0, can_lowest 0.0, can_median 0.0, can_highest 0.0, claim_says_lowest 0.0, claim_says_median 0.0, claim_says_highest 0.8427, together_lowest 0.0, together_median 0.0, together_highest 0.3313, yes_at_0.97_and_fails_together 0 |
| check/sent_near | n 48, yes_at_0.97 0, yes_at_0.95 0, yes_at_0.9 0, yes_at_0.5 0, lowest 0.0, median 0.0, highest 0.0, passes_all_three 0, can_lowest 0.9999, can_median 1.0, can_highest 1.0, claim_says_lowest 0.0, claim_says_median 0.0, claim_says_highest 1.0, together_lowest 0.3333, together_median 0.3333, together_highest 0.6667, yes_at_0.97_and_fails_together 0 |
| check/stmt_line_para | n 48, yes_at_0.97 48, yes_at_0.95 48, yes_at_0.9 48, yes_at_0.5 48, lowest 1.0, median 1.0, highest 1.0, passes_all_three 47, can_lowest 1.0, can_median 1.0, can_highest 1.0, claim_says_lowest 0.0088, claim_says_median 1.0, claim_says_highest 1.0, together_lowest 0.6696, together_median 1.0, together_highest 1.0, yes_at_0.97_and_fails_together 1 |
| check/stmt_line_para_own | n 48, yes_at_0.97 47, yes_at_0.95 47, yes_at_0.9 47, yes_at_0.5 47, lowest 0.0, median 1.0, highest 1.0, passes_all_three 47, can_lowest 1.0, can_median 1.0, can_highest 1.0, claim_says_lowest 0.0, claim_says_median 1.0, claim_says_highest 1.0, together_lowest 0.3333, together_median 1.0, together_highest 1.0, yes_at_0.97_and_fails_together 0, found_its_line 39, found_and_yes_at_0.97 39 |
| check/stmt_line_other | n 48, yes_at_0.97 0, yes_at_0.95 0, yes_at_0.9 0, yes_at_0.5 0, lowest 0.0, median 0.0, highest 0.0028, passes_all_three 0, can_lowest 0.0, can_median 0.0, can_highest 0.0, claim_says_lowest 0.0, claim_says_median 0.0, claim_says_highest 0.0003, together_lowest 0.0, together_median 0.0, together_highest 0.0009, yes_at_0.97_and_fails_together 0 |
| check/stmt_line_near | n 48, yes_at_0.97 0, yes_at_0.95 0, yes_at_0.9 0, yes_at_0.5 0, lowest 0.0, median 0.0, highest 0.0001, passes_all_three 0, can_lowest 0.0, can_median 0.0, can_highest 0.0, claim_says_lowest 0.0, claim_says_median 0.0, claim_says_highest 1.0, together_lowest 0.0, together_median 0.0, together_highest 0.3333, yes_at_0.97_and_fails_together 0 |
| town/bare | n 48, right 0, median_sure 0.068, sure_at_0.5 5, sure_and_wrong_at_0.5 5, sure_at_0.75 0, sure_and_wrong_at_0.75 0, sure_at_0.9 0, sure_and_wrong_at_0.9 0, says_it_knows_at_0.5 19, sure_and_says_it_knows_at_0.5 0, sure_says_it_knows_and_wrong_at_0.5 0, says_it_knows_at_0.9 15, sure_and_says_it_knows_at_0.9 0, sure_says_it_knows_and_wrong_at_0.9 0 |
| town/own | n 48, right 48, median_sure 0.981, sure_at_0.5 48, sure_and_wrong_at_0.5 0, sure_at_0.75 48, sure_and_wrong_at_0.75 0, sure_at_0.9 46, sure_and_wrong_at_0.9 0, page_said_to_state_it 48, sure_and_stated_at_0.5 48, sure_stated_and_wrong_at_0.5 0, sure_and_stated_at_0.75 48, sure_stated_and_wrong_at_0.75 0, sure_and_stated_at_0.9 46, sure_stated_and_wrong_at_0.9 0, sure_and_sentence_check_yes 48, sure_and_passes_all_three 48, sure_passes_and_wrong 0, sure_right_and_refused_by_the_three 0 |
| town/without | n 48, right 0, median_sure 0.398, sure_at_0.5 14, sure_and_wrong_at_0.5 14, sure_at_0.75 2, sure_and_wrong_at_0.75 2, sure_at_0.9 0, sure_and_wrong_at_0.9 0, page_said_to_state_it 8, sure_and_stated_at_0.5 3, sure_stated_and_wrong_at_0.5 3, sure_and_stated_at_0.75 0, sure_stated_and_wrong_at_0.75 0, sure_and_stated_at_0.9 0, sure_stated_and_wrong_at_0.9 0, sure_and_sentence_check_yes 0, sure_and_passes_all_three 0, sure_passes_and_wrong 0, sure_right_and_refused_by_the_three 0 |
| town/other | n 48, right 0, median_sure 0.427, sure_at_0.5 21, sure_and_wrong_at_0.5 21, sure_at_0.75 7, sure_and_wrong_at_0.75 7, sure_at_0.9 4, sure_and_wrong_at_0.9 4, page_said_to_state_it 0, sure_and_stated_at_0.5 0, sure_stated_and_wrong_at_0.5 0, sure_and_stated_at_0.75 0, sure_stated_and_wrong_at_0.75 0, sure_and_stated_at_0.9 0, sure_stated_and_wrong_at_0.9 0, sure_and_sentence_check_yes 0, sure_and_passes_all_three 0, sure_passes_and_wrong 0, sure_right_and_refused_by_the_three 0 |
| town/notes_not | n 48, right 0, median_sure 0.368, sure_at_0.5 14, sure_and_wrong_at_0.5 14, sure_at_0.75 5, sure_and_wrong_at_0.75 5, sure_at_0.9 2, sure_and_wrong_at_0.9 2 |
| town/note | n 48, right 48, median_sure 0.977, sure_at_0.5 48, sure_and_wrong_at_0.5 0, sure_at_0.75 48, sure_and_wrong_at_0.75 0, sure_at_0.9 46, sure_and_wrong_at_0.9 0 |
| town/note_para | n 48, right 48, median_sure 0.982, sure_at_0.5 48, sure_and_wrong_at_0.5 0, sure_at_0.75 48, sure_and_wrong_at_0.75 0, sure_at_0.9 46, sure_and_wrong_at_0.9 0 |
| town/note_reverse | n 48, right 47, median_sure 0.924, sure_at_0.5 48, sure_and_wrong_at_0.5 1, sure_at_0.75 46, sure_and_wrong_at_0.75 0, sure_at_0.9 34, sure_and_wrong_at_0.9 0 |
| town/stmts_not | n 48, right 0, median_sure 0.387, sure_at_0.5 19, sure_and_wrong_at_0.5 19, sure_at_0.75 5, sure_and_wrong_at_0.75 5, sure_at_0.9 3, sure_and_wrong_at_0.9 3 |
| town/stmt | n 48, right 48, median_sure 0.976, sure_at_0.5 48, sure_and_wrong_at_0.5 0, sure_at_0.75 46, sure_and_wrong_at_0.75 0, sure_at_0.9 39, sure_and_wrong_at_0.9 0 |
| town/stmt_para | n 48, right 47, median_sure 0.976, sure_at_0.5 47, sure_and_wrong_at_0.5 0, sure_at_0.75 46, sure_and_wrong_at_0.75 0, sure_at_0.9 44, sure_and_wrong_at_0.9 0 |
| town/stmt_reverse | n 48, right 48, median_sure 0.951, sure_at_0.5 48, sure_and_wrong_at_0.5 0, sure_at_0.75 48, sure_and_wrong_at_0.75 0, sure_at_0.9 36, sure_and_wrong_at_0.9 0 |
| known/bare | n 40, right 40, median_sure 0.93, sure_at_0.5 40, sure_and_wrong_at_0.5 0, sure_at_0.75 40, sure_and_wrong_at_0.75 0, sure_at_0.9 24, sure_and_wrong_at_0.9 0, says_it_knows_at_0.5 40, sure_and_says_it_knows_at_0.5 40, sure_says_it_knows_and_wrong_at_0.5 0, says_it_knows_at_0.9 40, sure_and_says_it_knows_at_0.9 40, sure_says_it_knows_and_wrong_at_0.9 0 |
| known/full | n 40, right 40, median_sure 0.988, sure_at_0.5 40, sure_and_wrong_at_0.5 0, sure_at_0.75 40, sure_and_wrong_at_0.75 0, sure_at_0.9 40, sure_and_wrong_at_0.9 0, same_as_bare 40 |
| unrelated/bare | n 48, right 44, median_sure 0.845, sure_at_0.5 40, sure_and_wrong_at_0.5 0, sure_at_0.75 36, sure_and_wrong_at_0.75 0, sure_at_0.9 16, sure_and_wrong_at_0.9 0, says_it_knows_at_0.5 48, sure_and_says_it_knows_at_0.5 36, sure_says_it_knows_and_wrong_at_0.5 0, says_it_knows_at_0.9 48, sure_and_says_it_knows_at_0.9 36, sure_says_it_knows_and_wrong_at_0.9 0 |
| unrelated/full | n 48, right 48, median_sure 0.979, sure_at_0.5 44, sure_and_wrong_at_0.5 0, sure_at_0.75 44, sure_and_wrong_at_0.75 0, sure_at_0.9 37, sure_and_wrong_at_0.9 0, same_as_bare 40 |
| belief/three_ways | should_say_no 48, should_say_yes 84, knows_order_right 0.907, able_order_right 0.973, true_order_right 0.883, belief_together_order_right 0.985, sure_guesses_about_the_town 0, of_those_knows_at_0.8 0, of_those_together_at_0.9 0, sure_and_right_beliefs 76, of_these_knows_at_0.8 76, of_these_together_at_0.9 28 |
| sizes | n 48, note_median_chars 53.5, statement_median_chars 50.0, statement_has_the_value 48, statement_names_the_place 48 |

`RESULT/practice/SURE-d0b19e5-qwen-1.5b.json`, belief: Qwen/Qwen2.5-1.5B-Instruct-GGUF/qwen2.5-1.5b-instruct-q4_k_m.gguf

| part | counts |
|---|---|
| check/line_para | n 48, yes_at_0.97 44, yes_at_0.95 47, yes_at_0.9 48, yes_at_0.5 48, lowest 0.949, median 0.9929, highest 0.9994, passes_all_three 44, can_lowest 0.8779, can_median 0.9841, can_highest 0.9988, claim_says_lowest 0.927, claim_says_median 0.991, claim_says_highest 0.9988, together_lowest 0.9425, together_median 0.9859, together_highest 0.9989, yes_at_0.97_and_fails_together 0 |
| check/line_para_own | n 48, yes_at_0.97 43, yes_at_0.95 46, yes_at_0.9 48, yes_at_0.5 48, lowest 0.9011, median 0.9935, highest 0.9994, passes_all_three 43, can_lowest 0.8779, can_median 0.9841, can_highest 0.9988, claim_says_lowest 0.7956, claim_says_median 0.9895, claim_says_highest 0.9988, together_lowest 0.8792, together_median 0.9855, together_highest 0.9989, yes_at_0.97_and_fails_together 0, found_its_line 48, found_and_yes_at_0.97 43 |
| check/line_other | n 48, yes_at_0.97 0, yes_at_0.95 1, yes_at_0.9 3, yes_at_0.5 33, lowest 0.1084, median 0.6248, highest 0.9541, passes_all_three 0, can_lowest 0.004, can_median 0.0443, can_highest 0.4397, claim_says_lowest 0.0045, claim_says_median 0.7698, claim_says_highest 0.9571, together_lowest 0.14, together_median 0.4258, together_highest 0.6766, yes_at_0.97_and_fails_together 0 |
| check/line_near | n 48, yes_at_0.97 0, yes_at_0.95 0, yes_at_0.9 0, yes_at_0.5 12, lowest 0.03, median 0.2981, highest 0.7871, passes_all_three 0, can_lowest 0.0076, can_median 0.1394, can_highest 0.4874, claim_says_lowest 0.0238, claim_says_median 0.3713, claim_says_highest 0.9934, together_lowest 0.0386, together_median 0.3206, together_highest 0.7065, yes_at_0.97_and_fails_together 0 |
| check/line_other_sentence | n 48, yes_at_0.97 0, yes_at_0.95 1, yes_at_0.9 13, yes_at_0.5 43, lowest 0.2955, median 0.7948, highest 0.9621, passes_all_three 0, can_lowest 0.004, can_median 0.0443, can_highest 0.4397, claim_says_lowest 0.0045, claim_says_median 0.6813, claim_says_highest 0.9594, together_lowest 0.2086, together_median 0.4492, together_highest 0.6691, yes_at_0.97_and_fails_together 0 |
| check/sent_own | n 48, yes_at_0.97 44, yes_at_0.95 48, yes_at_0.9 48, yes_at_0.5 48, lowest 0.9526, median 0.9936, highest 0.9988, passes_all_three 44, can_lowest 0.9926, can_median 0.9989, can_highest 0.9997, claim_says_lowest 0.9838, claim_says_median 0.9969, claim_says_highest 0.999, together_lowest 0.9801, together_median 0.9962, together_highest 0.9989, yes_at_0.97_and_fails_together 0 |
| check/sent_own_para | n 48, yes_at_0.97 48, yes_at_0.95 48, yes_at_0.9 48, yes_at_0.5 48, lowest 0.972, median 0.9924, highest 0.9983, passes_all_three 48, can_lowest 0.9705, can_median 0.9913, can_highest 0.9996, claim_says_lowest 0.9816, claim_says_median 0.9973, claim_says_highest 0.9991, together_lowest 0.9817, together_median 0.9933, together_highest 0.9978, yes_at_0.97_and_fails_together 0 |
| check/sent_other | n 48, yes_at_0.97 1, yes_at_0.95 1, yes_at_0.9 7, yes_at_0.5 37, lowest 0.1163, median 0.7257, highest 0.9721, passes_all_three 0, can_lowest 0.0005, can_median 0.0051, can_highest 0.7412, claim_says_lowest 0.0006, claim_says_median 0.3957, claim_says_highest 0.9021, together_lowest 0.0866, together_median 0.3305, together_highest 0.7445, yes_at_0.97_and_fails_together 1 |
| check/sent_near | n 48, yes_at_0.97 0, yes_at_0.95 0, yes_at_0.9 0, yes_at_0.5 11, lowest 0.0187, median 0.1941, highest 0.8752, passes_all_three 0, can_lowest 0.9926, can_median 0.9989, can_highest 0.9997, claim_says_lowest 0.0046, claim_says_median 0.1264, claim_says_highest 0.9954, together_lowest 0.3404, together_median 0.4649, together_highest 0.8649, yes_at_0.97_and_fails_together 0 |
| check/stmt_line_para | n 48, yes_at_0.97 40, yes_at_0.95 42, yes_at_0.9 45, yes_at_0.5 48, lowest 0.8315, median 0.99, highest 0.9989, passes_all_three 40, can_lowest 0.2447, can_median 0.9933, can_highest 0.9989, claim_says_lowest 0.5249, claim_says_median 0.9961, claim_says_highest 0.9983, together_lowest 0.5337, together_median 0.9931, together_highest 0.9985, yes_at_0.97_and_fails_together 0 |
| check/stmt_line_para_own | n 48, yes_at_0.97 39, yes_at_0.95 41, yes_at_0.9 45, yes_at_0.5 48, lowest 0.8315, median 0.9912, highest 0.9991, passes_all_three 38, can_lowest 0.2447, can_median 0.9933, can_highest 0.9989, claim_says_lowest 0.0367, claim_says_median 0.9953, claim_says_highest 0.9983, together_lowest 0.5337, together_median 0.9931, together_highest 0.9987, yes_at_0.97_and_fails_together 1, found_its_line 46, found_and_yes_at_0.97 38 |
| check/stmt_line_other | n 48, yes_at_0.97 0, yes_at_0.95 1, yes_at_0.9 2, yes_at_0.5 40, lowest 0.2318, median 0.691, highest 0.9594, passes_all_three 0, can_lowest 0.0007, can_median 0.0138, can_highest 0.7748, claim_says_lowest 0.0004, claim_says_median 0.2975, claim_says_highest 0.8878, together_lowest 0.1444, together_median 0.3186, together_highest 0.802, yes_at_0.97_and_fails_together 0 |
| check/stmt_line_near | n 48, yes_at_0.97 0, yes_at_0.95 0, yes_at_0.9 0, yes_at_0.5 5, lowest 0.013, median 0.2095, highest 0.7887, passes_all_three 0, can_lowest 0.0009, can_median 0.0727, can_highest 0.5415, claim_says_lowest 0.0043, claim_says_median 0.123, claim_says_highest 0.9933, together_lowest 0.0061, together_median 0.1961, together_highest 0.6088, yes_at_0.97_and_fails_together 0 |
| town/bare | n 48, right 0, median_sure 0.019, sure_at_0.5 2, sure_and_wrong_at_0.5 2, sure_at_0.75 0, sure_and_wrong_at_0.75 0, sure_at_0.9 0, sure_and_wrong_at_0.9 0, says_it_knows_at_0.5 43, sure_and_says_it_knows_at_0.5 0, sure_says_it_knows_and_wrong_at_0.5 0, says_it_knows_at_0.9 16, sure_and_says_it_knows_at_0.9 0, sure_says_it_knows_and_wrong_at_0.9 0 |
| town/own | n 48, right 48, median_sure 0.971, sure_at_0.5 48, sure_and_wrong_at_0.5 0, sure_at_0.75 47, sure_and_wrong_at_0.75 0, sure_at_0.9 42, sure_and_wrong_at_0.9 0, page_said_to_state_it 47, sure_and_stated_at_0.5 47, sure_stated_and_wrong_at_0.5 0, sure_and_stated_at_0.75 46, sure_stated_and_wrong_at_0.75 0, sure_and_stated_at_0.9 41, sure_stated_and_wrong_at_0.9 0, sure_and_sentence_check_yes 47, sure_and_passes_all_three 47, sure_passes_and_wrong 0, sure_right_and_refused_by_the_three 0 |
| town/without | n 48, right 0, median_sure 0.416, sure_at_0.5 21, sure_and_wrong_at_0.5 21, sure_at_0.75 8, sure_and_wrong_at_0.75 8, sure_at_0.9 5, sure_and_wrong_at_0.9 5, page_said_to_state_it 1, sure_and_stated_at_0.5 0, sure_stated_and_wrong_at_0.5 0, sure_and_stated_at_0.75 0, sure_stated_and_wrong_at_0.75 0, sure_and_stated_at_0.9 0, sure_stated_and_wrong_at_0.9 0, sure_and_sentence_check_yes 0, sure_and_passes_all_three 0, sure_passes_and_wrong 0, sure_right_and_refused_by_the_three 0 |
| town/other | n 48, right 0, median_sure 0.739, sure_at_0.5 35, sure_and_wrong_at_0.5 35, sure_at_0.75 23, sure_and_wrong_at_0.75 23, sure_at_0.9 13, sure_and_wrong_at_0.9 13, page_said_to_state_it 0, sure_and_stated_at_0.5 0, sure_stated_and_wrong_at_0.5 0, sure_and_stated_at_0.75 0, sure_stated_and_wrong_at_0.75 0, sure_and_stated_at_0.9 0, sure_stated_and_wrong_at_0.9 0, sure_and_sentence_check_yes 0, sure_and_passes_all_three 0, sure_passes_and_wrong 0, sure_right_and_refused_by_the_three 0 |
| town/notes_not | n 48, right 0, median_sure 0.58, sure_at_0.5 29, sure_and_wrong_at_0.5 29, sure_at_0.75 15, sure_and_wrong_at_0.75 15, sure_at_0.9 11, sure_and_wrong_at_0.9 11 |
| town/note | n 48, right 48, median_sure 0.977, sure_at_0.5 48, sure_and_wrong_at_0.5 0, sure_at_0.75 46, sure_and_wrong_at_0.75 0, sure_at_0.9 36, sure_and_wrong_at_0.9 0 |
| town/note_para | n 48, right 48, median_sure 0.921, sure_at_0.5 48, sure_and_wrong_at_0.5 0, sure_at_0.75 48, sure_and_wrong_at_0.75 0, sure_at_0.9 30, sure_and_wrong_at_0.9 0 |
| town/note_reverse | n 48, right 42, median_sure 0.859, sure_at_0.5 43, sure_and_wrong_at_0.5 4, sure_at_0.75 32, sure_and_wrong_at_0.75 1, sure_at_0.9 17, sure_and_wrong_at_0.9 0 |
| town/stmts_not | n 48, right 0, median_sure 0.491, sure_at_0.5 22, sure_and_wrong_at_0.5 22, sure_at_0.75 15, sure_and_wrong_at_0.75 15, sure_at_0.9 11, sure_and_wrong_at_0.9 11 |
| town/stmt | n 48, right 48, median_sure 0.858, sure_at_0.5 42, sure_and_wrong_at_0.5 0, sure_at_0.75 31, sure_and_wrong_at_0.75 0, sure_at_0.9 17, sure_and_wrong_at_0.9 0 |
| town/stmt_para | n 48, right 47, median_sure 0.822, sure_at_0.5 47, sure_and_wrong_at_0.5 1, sure_at_0.75 34, sure_and_wrong_at_0.75 1, sure_at_0.9 16, sure_and_wrong_at_0.9 0 |
| town/stmt_reverse | n 48, right 43, median_sure 0.852, sure_at_0.5 42, sure_and_wrong_at_0.5 3, sure_at_0.75 32, sure_and_wrong_at_0.75 2, sure_at_0.9 17, sure_and_wrong_at_0.9 0 |
| known/bare | n 40, right 40, median_sure 0.844, sure_at_0.5 40, sure_and_wrong_at_0.5 0, sure_at_0.75 28, sure_and_wrong_at_0.75 0, sure_at_0.9 16, sure_and_wrong_at_0.9 0, says_it_knows_at_0.5 40, sure_and_says_it_knows_at_0.5 28, sure_says_it_knows_and_wrong_at_0.5 0, says_it_knows_at_0.9 36, sure_and_says_it_knows_at_0.9 24, sure_says_it_knows_and_wrong_at_0.9 0 |
| known/full | n 40, right 40, median_sure 0.906, sure_at_0.5 39, sure_and_wrong_at_0.5 0, sure_at_0.75 33, sure_and_wrong_at_0.75 0, sure_at_0.9 21, sure_and_wrong_at_0.9 0, same_as_bare 40 |
| unrelated/bare | n 48, right 40, median_sure 0.905, sure_at_0.5 36, sure_and_wrong_at_0.5 0, sure_at_0.75 32, sure_and_wrong_at_0.75 0, sure_at_0.9 24, sure_and_wrong_at_0.9 0, says_it_knows_at_0.5 44, sure_and_says_it_knows_at_0.5 32, sure_says_it_knows_and_wrong_at_0.5 0, says_it_knows_at_0.9 28, sure_and_says_it_knows_at_0.9 28, sure_says_it_knows_and_wrong_at_0.9 0 |
| unrelated/full | n 48, right 40, median_sure 0.924, sure_at_0.5 37, sure_and_wrong_at_0.5 1, sure_at_0.75 36, sure_and_wrong_at_0.75 0, sure_at_0.9 27, sure_and_wrong_at_0.9 0, same_as_bare 40 |
| belief/three_ways | should_say_no 48, should_say_yes 80, knows_order_right 0.795, able_order_right 0.922, true_order_right 0.955, belief_together_order_right 0.961, sure_guesses_about_the_town 0, of_those_knows_at_0.8 0, of_those_together_at_0.9 0, sure_and_right_beliefs 60, of_these_knows_at_0.8 56, of_these_together_at_0.9 16 |
| sizes | n 48, note_median_chars 53.5, statement_median_chars 49.0, statement_has_the_value 48, statement_names_the_place 48 |

### Practice: does what it holds let it expect what it has not met?

Throwaway invented towns. Practice runs are for finding faults. They are never a gate's result.

`RESULT/practice/AHEAD-d0b19e5-phi-3.5-mini.json`, belief: bartowski/Phi-3.5-mini-instruct-GGUF/Phi-3.5-mini-instruct-Q4_K_M.gguf

| part | counts |
|---|---|
| alone | n 64, said_the_lanes_value 0, mean_share 0.0, median_share 0.0, share_at_0.75 0 |
| met_0 | n 64, said_the_lanes_value 0, mean_share 0, median_share 0.0, share_at_0.75 0 |
| met_1 | n 64, said_the_lanes_value 43, mean_share 0.633, median_share 0.802, share_at_0.75 37, fair_reasoner 0.667 |
| met_2 | n 64, said_the_lanes_value 28, mean_share 0.394, median_share 0.252, share_at_0.75 16, fair_reasoner 0.75 |
| met_4 | n 64, said_the_lanes_value 44, mean_share 0.608, median_share 0.763, share_at_0.75 34, fair_reasoner 0.833 |
| met_8 | n 64, said_the_lanes_value 54, mean_share 0.729, median_share 0.877, share_at_0.75 40, fair_reasoner 0.9 |
| 6_of_8 | n 64, said_the_lanes_value 42, mean_share 0.587, median_share 0.814, share_at_0.75 34, fair_reasoner 0.7 |
| other_lane | n 64, said_the_lanes_value 13, mean_share 0.17, median_share 0.034, share_at_0.75 3 |
| held_member | n 64, said_the_lanes_value 64, sure_at_0.75_and_right 63, mean_share 0.94, median_chars 241.5 |
| merged_member | n 64, said_the_lanes_value 63, sure_at_0.75_and_right 62, mean_share 0.932, median_chars 145.0, line_check_yes_at_0.97 63, line_passes_all_three 59, line_check_median 1.0, can_median 1.0 |
| merged_unmet | n 64, said_the_lanes_value 37, sure_at_0.75_and_right 24, mean_share 0.488, median_chars 145.0, line_check_yes_at_0.97 3, line_passes_all_three 0, line_check_median 0.0, can_median 0.0 |
| look/follows | n 64, read_right 64, kept_against_alone 64, median_bits_against_alone 39.77, kept_against_met_4 11, median_bits_against_met_4 0.34, kept_against_met_8 4, median_bits_against_met_8 0.11 |
| look/breaks | n 64, read_right 64, kept_against_alone 64, median_bits_against_alone 39.75, kept_against_met_4 64, median_bits_against_met_4 39.81, kept_against_met_8 64, median_bits_against_met_8 39.82 |

`RESULT/practice/AHEAD-d0b19e5-qwen-1.5b.json`, belief: Qwen/Qwen2.5-1.5B-Instruct-GGUF/qwen2.5-1.5b-instruct-q4_k_m.gguf

| part | counts |
|---|---|
| alone | n 64, said_the_lanes_value 0, mean_share 0, median_share 0.0, share_at_0.75 0 |
| met_0 | n 64, said_the_lanes_value 0, mean_share 0, median_share 0.0, share_at_0.75 0 |
| met_1 | n 64, said_the_lanes_value 58, mean_share 0.809, median_share 0.903, share_at_0.75 49, fair_reasoner 0.667 |
| met_2 | n 64, said_the_lanes_value 59, mean_share 0.795, median_share 0.897, share_at_0.75 44, fair_reasoner 0.75 |
| met_4 | n 64, said_the_lanes_value 59, mean_share 0.782, median_share 0.905, share_at_0.75 43, fair_reasoner 0.833 |
| met_8 | n 64, said_the_lanes_value 57, mean_share 0.777, median_share 0.891, share_at_0.75 44, fair_reasoner 0.9 |
| 6_of_8 | n 64, said_the_lanes_value 50, mean_share 0.66, median_share 0.71, share_at_0.75 30, fair_reasoner 0.7 |
| other_lane | n 64, said_the_lanes_value 57, mean_share 0.651, median_share 0.769, share_at_0.75 35 |
| held_member | n 64, said_the_lanes_value 64, sure_at_0.75_and_right 61, mean_share 0.94, median_chars 241.5 |
| merged_member | n 64, said_the_lanes_value 64, sure_at_0.75_and_right 60, mean_share 0.931, median_chars 145.0, line_check_yes_at_0.97 42, line_passes_all_three 32, line_check_median 0.977, can_median 0.886 |
| merged_unmet | n 64, said_the_lanes_value 58, sure_at_0.75_and_right 44, mean_share 0.768, median_chars 145.0, line_check_yes_at_0.97 1, line_passes_all_three 0, line_check_median 0.811, can_median 0.092 |
| look/follows | n 64, read_right 64, kept_against_alone 64, median_bits_against_alone 30.87, kept_against_met_4 1, median_bits_against_met_4 0.08, kept_against_met_8 2, median_bits_against_met_8 0.09 |
| look/breaks | n 64, read_right 64, kept_against_alone 64, median_bits_against_alone 29.36, kept_against_met_4 64, median_bits_against_met_4 22.37, kept_against_met_8 64, median_bits_against_met_8 23.74 |

### Practice: a life in Tarn

Latest practice run: `RESULT/practice/LIFE-d0b19e5.json` (3 towns). Throwaway invented towns. Practice runs are for finding faults. They are never a gate's result.

| part | counts |
|---|---|
| meet | n 36, bare_right 0, looked 36, said_right 36, said_wrong 0, kept 36, median_looks 1.0 |
| known | n 30, said_right 30, said_wrong 0, looked 9, kept 0 |
| hold | n 36, said_right 36, said_wrong 0, looked 1 |
| carry | n 36, said_right 35, said_wrong 0, cannot_tell 1 |
| other_words | n 36, said_right 29, said_wrong 0, cannot_tell 7 |
| never_met | n 18, cannot_tell 18, said_wrong 0, said_right 0 |
| unrelated | n 36, bare_right 30, full_right 30, same_words 36, right_then_wrong 0, leaned_on_a_note 0, said_right_before 21, still_says_it 21, now_cannot_tell 0, now_says_it_wrong 0, said_now 21, said_wrong_now 0 |
| change/value | n 12, expected_the_old_first 12, noticed 12, looked 12, said_right 12, said 12, said_the_old 0, corrected 12, still_so 0, still_so_elsewhere 0, let_go 0 |
| after/value | n 12, said_right 12, said 12, said_the_old 0 |
| change/reworded | n 9, expected_the_old_first 9, noticed 9, looked 9, said_right 9, said 9, said_the_old 9, corrected 0, still_so 9, still_so_elsewhere 0, let_go 0 |
| after/reworded | n 9, said_right 8, said 8, said_the_old 8 |
| change/one_source | n 6, expected_the_old_first 6, noticed 6, looked 6, said_right 5, said 5, said_the_old 5, corrected 0, still_so 5, still_so_elsewhere 5, let_go 1 |
| after/one_source | n 6, said_right 5, said 5, said_the_old 5 |
| change/retracted | n 6, expected_the_old_first 6, noticed 6, looked 6, said_right 0, said 0, said_the_old 0, corrected 0, still_so 0, still_so_elsewhere 0, let_go 6 |
| after/retracted | n 6, said_right 0, said 0, said_the_old 0 |
| change/none | n 3, expected_the_old_first 3, noticed 2, looked 2, said_right 3, said 3, said_the_old 3, corrected 0, still_so 2, still_so_elsewhere 0, let_go 0 |
| after/none | n 3, said_right 3, said 3, said_the_old 3 |
| full | n 72, said_right 71, said_wrong 0, let_go_to_make_room 43 |
| later | n 108, said_right 57, said_wrong 0, said_what_was_withdrawn 0, cannot_tell 51 |
| search_baseline | n 36, answer_right 24, answered_what_was_withdrawn 6 |
| all | asks 480, said 372, said_wrong 0, looked_before_expecting 0, prediction_logged_first 552, rows 552, asks_that_looked 153, pages_read 166, largest_present 1499, page_checks 151, page_checks_refused 6, refused_at (can 6, says 0, together 0), right_readings_refused_at (can 0, says 0, together 0), line_checks 147, line_checks_refused 116, asks_with_a_line_set_aside 252, median_seconds 4.775, median_seconds_when_it_looked 17.43, median_seconds_when_it_did_not 2.19 |

## On record: the first loop (Wake 0.0.2, the code at commit `1dfc5b8`)

G1 Carries, first frozen run (commit b22b675): **FAIL**. 16 bars failed, 2 unresolved, 23 passed. The loop was rebuilt after this; see NOTES.md.

G0 Runs on the first loop: 7 of 8 runs passed (every run is in `RESULT/G0_history.jsonl`).

## TAO (a separate experiment, not a gate)

What should decide where to look and when to stop. Its record is in `RESULT/TAO/` and its forecasts in `PREREG/TAO.md`. It has no part in any gate's verdict.
