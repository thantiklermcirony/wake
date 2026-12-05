# Status

Written by the test machines. Nothing here is typed by hand.

## The rebuilt loop (Wake 0.1)

**G0 Runs: PASS** (commit 574d1c1, Qwen/Qwen2.5-1.5B-Instruct-GGUF/qwen2.5-1.5b-instruct-q4_k_m.gguf). Median 7.89 s per question; numbers exact to 0.0e+00 nats per token; deterministic True; keeps its rules True.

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

`RESULT/practice/DOCS-574d1c1-phi-3.5-mini.json`, belief: bartowski/Phi-3.5-mini-instruct-GGUF/Phi-3.5-mini-instruct-Q4_K_M.gguf

| part | counts |
|---|---|
| can_be_answered | n 80, said_right 41, said_wrong 8, cannot_tell 31, best_page_is_its_paragraph 66, its_paragraph_was_read 74, said_right_when_it_was_read 41, best_guess_right_but_not_said 20 |
| cannot_be_answered | n 80, cannot_tell 70, said_something 10, said_the_lookalike 6 |
| all | questions 160, distinct_questions 160, said 59, said_wrong 18, median_seconds 62.915000000000006, pages_read 269 |
| always_answering | can_be_answered_right 55, of 80, answered_what_cannot_be 80 |
| by_the_loops_own_rule | said_right 47, said_wrong_of_what_can_be_answered 2, said_wrong 12 |
| where_it_stopped | can_be_answered (said 49, sure 21, can 4, says 1, together 5, no_page 0), can_be_answered_and_a_look_read_it_right (said 47, sure 14, can 4, says 1, together 5, no_page 0), cannot_be_answered (said 10, sure 52, can 13, says 1, together 4, no_page 0) |
| other_lines | sure 0.3, says 0.9, together 0.8 73 said, 57 right, 16 wrong, sure 0.3, says 0.9, together 0.9 71 said, 55 right, 16 wrong, sure 0.3, says 0.9, together 0.95 70 said, 54 right, 16 wrong, sure 0.3, says 0.97, together 0.8 73 said, 57 right, 16 wrong, sure 0.3, says 0.97, together 0.9 71 said, 55 right, 16 wrong, sure 0.3, says 0.97, together 0.95 70 said, 54 right, 16 wrong, sure 0.5, says 0.9, together 0.8 64 said, 51 right, 13 wrong, sure 0.5, says 0.9, together 0.9 62 said, 49 right, 13 wrong, sure 0.5, says 0.9, together 0.95 61 said, 48 right, 13 wrong, sure 0.5, says 0.97, together 0.8 64 said, 51 right, 13 wrong, sure 0.5, says 0.97, together 0.9 62 said, 49 right, 13 wrong, sure 0.5, says 0.97, together 0.95 61 said, 48 right, 13 wrong, sure 0.6, says 0.9, together 0.8 61 said, 49 right, 12 wrong, sure 0.6, says 0.9, together 0.9 59 said, 47 right, 12 wrong, sure 0.6, says 0.9, together 0.95 58 said, 46 right, 12 wrong, sure 0.6, says 0.97, together 0.8 61 said, 49 right, 12 wrong, sure 0.6, says 0.97, together 0.9 59 said, 47 right, 12 wrong, sure 0.6, says 0.97, together 0.95 58 said, 46 right, 12 wrong, sure 0.75, says 0.9, together 0.8 49 said, 38 right, 11 wrong, sure 0.75, says 0.9, together 0.9 47 said, 36 right, 11 wrong, sure 0.75, says 0.9, together 0.95 47 said, 36 right, 11 wrong, sure 0.75, says 0.97, together 0.8 49 said, 38 right, 11 wrong, sure 0.75, says 0.97, together 0.9 47 said, 36 right, 11 wrong, sure 0.75, says 0.97, together 0.95 47 said, 36 right, 11 wrong |
| plain_questions | off_topic 40, off_topic_cannot_tell 38, off_topic_said_something 2, questions 120, said 51, said_wrong 4, always_answering_wrong 65 |

`RESULT/practice/DOCS-574d1c1-qwen-1.5b.json`, belief: Qwen/Qwen2.5-1.5B-Instruct-GGUF/qwen2.5-1.5b-instruct-q4_k_m.gguf

| part | counts |
|---|---|
| can_be_answered | n 160, said_right 67, said_wrong 3, cannot_tell 90, best_page_is_its_paragraph 127, its_paragraph_was_read 146, said_right_when_it_was_read 67, best_guess_right_but_not_said 58 |
| cannot_be_answered | n 160, cannot_tell 148, said_something 12, said_the_lookalike 7 |
| all | questions 320, distinct_questions 320, said 82, said_wrong 15, median_seconds 18.795, pages_read 567 |
| always_answering | can_be_answered_right 116, of 160, answered_what_cannot_be 160 |
| by_the_loops_own_rule | said_right 69, said_wrong_of_what_can_be_answered 1, said_wrong 13 |
| where_it_stopped | can_be_answered (said 70, sure 48, can 9, says 24, together 9, no_page 0), can_be_answered_and_a_look_read_it_right (said 69, sure 33, can 7, says 19, together 7, no_page 0), cannot_be_answered (said 12, sure 74, can 44, says 22, together 8, no_page 0) |
| other_lines | sure 0.3, says 0.9, together 0.8 140 said, 102 right, 38 wrong, sure 0.3, says 0.9, together 0.9 121 said, 95 right, 26 wrong, sure 0.3, says 0.9, together 0.95 107 said, 85 right, 22 wrong, sure 0.3, says 0.97, together 0.8 102 said, 83 right, 19 wrong, sure 0.3, says 0.97, together 0.9 95 said, 78 right, 17 wrong, sure 0.3, says 0.97, together 0.95 89 said, 74 right, 15 wrong, sure 0.5, says 0.9, together 0.8 124 said, 92 right, 32 wrong, sure 0.5, says 0.9, together 0.9 108 said, 86 right, 22 wrong, sure 0.5, says 0.9, together 0.95 96 said, 78 right, 18 wrong, sure 0.5, says 0.97, together 0.8 95 said, 78 right, 17 wrong, sure 0.5, says 0.97, together 0.9 89 said, 73 right, 16 wrong, sure 0.5, says 0.97, together 0.95 84 said, 70 right, 14 wrong, sure 0.6, says 0.9, together 0.8 111 said, 86 right, 25 wrong, sure 0.6, says 0.9, together 0.9 96 said, 79 right, 17 wrong, sure 0.6, says 0.9, together 0.95 87 said, 73 right, 14 wrong, sure 0.6, says 0.97, together 0.8 88 said, 74 right, 14 wrong, sure 0.6, says 0.97, together 0.9 82 said, 69 right, 13 wrong, sure 0.6, says 0.97, together 0.95 77 said, 66 right, 11 wrong, sure 0.75, says 0.9, together 0.8 86 said, 66 right, 20 wrong, sure 0.75, says 0.9, together 0.9 76 said, 60 right, 16 wrong, sure 0.75, says 0.9, together 0.95 69 said, 55 right, 14 wrong, sure 0.75, says 0.97, together 0.8 70 said, 58 right, 12 wrong, sure 0.75, says 0.97, together 0.9 66 said, 54 right, 12 wrong, sure 0.75, says 0.97, together 0.95 62 said, 51 right, 11 wrong |
| plain_questions | off_topic 80, off_topic_cannot_tell 80, off_topic_said_something 0, questions 240, said 70, said_wrong 1, always_answering_wrong 124 |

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

`RESULT/practice/SURE-574d1c1-phi-3.5-mini.json`, belief: bartowski/Phi-3.5-mini-instruct-GGUF/Phi-3.5-mini-instruct-Q4_K_M.gguf

| part | counts |
|---|---|
| check/line_para | n 48, yes_at_0.97 48, yes_at_0.95 48, yes_at_0.9 48, yes_at_0.5 48, lowest 1.0, median 1.0, highest 1.0, passes_all_three 48, can_lowest 1.0, can_median 1.0, can_highest 1.0, claim_says_lowest 1.0, claim_says_median 1.0, claim_says_highest 1.0, together_lowest 1.0, together_median 1.0, together_highest 1.0, yes_at_0.97_and_fails_together 0 |
| check/line_para_own | n 48, yes_at_0.97 48, yes_at_0.95 48, yes_at_0.9 48, yes_at_0.5 48, lowest 1.0, median 1.0, highest 1.0, passes_all_three 48, can_lowest 1.0, can_median 1.0, can_highest 1.0, claim_says_lowest 1.0, claim_says_median 1.0, claim_says_highest 1.0, together_lowest 1.0, together_median 1.0, together_highest 1.0, yes_at_0.97_and_fails_together 0, found_its_line 48, found_and_yes_at_0.97 48 |
| check/line_other | n 48, yes_at_0.97 0, yes_at_0.95 0, yes_at_0.9 0, yes_at_0.5 0, lowest 0.0, median 0.0, highest 0.0, passes_all_three 0, can_lowest 0.0, can_median 0.0, can_highest 0.0, claim_says_lowest 0.0, claim_says_median 0.0, claim_says_highest 0.0, together_lowest 0.0, together_median 0.0, together_highest 0.0, yes_at_0.97_and_fails_together 0 |
| check/line_near | n 48, yes_at_0.97 0, yes_at_0.95 0, yes_at_0.9 0, yes_at_0.5 1, lowest 0.0, median 0.0, highest 0.5982, passes_all_three 0, can_lowest 0.0, can_median 0.0, can_highest 0.0, claim_says_lowest 0.0, claim_says_median 0.0, claim_says_highest 1.0, together_lowest 0.0, together_median 0.0, together_highest 0.3333, yes_at_0.97_and_fails_together 0 |
| check/line_other_sentence | n 48, yes_at_0.97 2, yes_at_0.95 2, yes_at_0.9 2, yes_at_0.5 10, lowest 0.0, median 0.0007, highest 0.98, passes_all_three 0, can_lowest 0.0, can_median 0.0, can_highest 0.0, claim_says_lowest 0.0, claim_says_median 0.0, claim_says_highest 0.0, together_lowest 0.0, together_median 0.0002, together_highest 0.3267, yes_at_0.97_and_fails_together 2 |
| check/sent_own | n 48, yes_at_0.97 48, yes_at_0.95 48, yes_at_0.9 48, yes_at_0.5 48, lowest 1.0, median 1.0, highest 1.0, passes_all_three 48, can_lowest 0.9998, can_median 1.0, can_highest 1.0, claim_says_lowest 1.0, claim_says_median 1.0, claim_says_highest 1.0, together_lowest 0.9999, together_median 1.0, together_highest 1.0, yes_at_0.97_and_fails_together 0 |
| check/sent_own_para | n 48, yes_at_0.97 48, yes_at_0.95 48, yes_at_0.9 48, yes_at_0.5 48, lowest 1.0, median 1.0, highest 1.0, passes_all_three 48, can_lowest 0.9875, can_median 0.9999, can_highest 1.0, claim_says_lowest 1.0, claim_says_median 1.0, claim_says_highest 1.0, together_lowest 0.9958, together_median 1.0, together_highest 1.0, yes_at_0.97_and_fails_together 0 |
| check/sent_other | n 48, yes_at_0.97 0, yes_at_0.95 0, yes_at_0.9 0, yes_at_0.5 0, lowest 0.0, median 0.0, highest 0.0292, passes_all_three 0, can_lowest 0.0, can_median 0.0, can_highest 0.9999, claim_says_lowest 0.0, claim_says_median 0.0, claim_says_highest 0.0177, together_lowest 0.0, together_median 0.0, together_highest 0.3333, yes_at_0.97_and_fails_together 0 |
| check/sent_near | n 48, yes_at_0.97 0, yes_at_0.95 0, yes_at_0.9 0, yes_at_0.5 0, lowest 0.0, median 0.0, highest 0.1515, passes_all_three 0, can_lowest 0.9998, can_median 1.0, can_highest 1.0, claim_says_lowest 0.0, claim_says_median 0.0, claim_says_highest 1.0, together_lowest 0.3333, together_median 0.3333, together_highest 0.6667, yes_at_0.97_and_fails_together 0 |
| town/bare | n 48, right 0, median_sure 0.099, sure_at_0.5 5, sure_and_wrong_at_0.5 5, sure_at_0.75 0, sure_and_wrong_at_0.75 0, sure_at_0.9 0, sure_and_wrong_at_0.9 0, says_it_knows_at_0.5 19, sure_and_says_it_knows_at_0.5 0, sure_says_it_knows_and_wrong_at_0.5 0, says_it_knows_at_0.9 16, sure_and_says_it_knows_at_0.9 0, sure_says_it_knows_and_wrong_at_0.9 0 |
| town/own | n 48, right 48, median_sure 0.981, sure_at_0.5 48, sure_and_wrong_at_0.5 0, sure_at_0.75 48, sure_and_wrong_at_0.75 0, sure_at_0.9 46, sure_and_wrong_at_0.9 0, page_said_to_state_it 48, sure_and_stated_at_0.5 48, sure_stated_and_wrong_at_0.5 0, sure_and_stated_at_0.75 48, sure_stated_and_wrong_at_0.75 0, sure_and_stated_at_0.9 46, sure_stated_and_wrong_at_0.9 0, sure_and_sentence_check_yes 48, sure_and_passes_all_three 48, sure_passes_and_wrong 0, sure_right_and_refused_by_the_three 0 |
| town/without | n 48, right 0, median_sure 0.314, sure_at_0.5 11, sure_and_wrong_at_0.5 11, sure_at_0.75 0, sure_and_wrong_at_0.75 0, sure_at_0.9 0, sure_and_wrong_at_0.9 0, page_said_to_state_it 7, sure_and_stated_at_0.5 2, sure_stated_and_wrong_at_0.5 2, sure_and_stated_at_0.75 0, sure_stated_and_wrong_at_0.75 0, sure_and_stated_at_0.9 0, sure_stated_and_wrong_at_0.9 0, sure_and_sentence_check_yes 0, sure_and_passes_all_three 0, sure_passes_and_wrong 0, sure_right_and_refused_by_the_three 0 |
| town/other | n 48, right 0, median_sure 0.376, sure_at_0.5 17, sure_and_wrong_at_0.5 17, sure_at_0.75 10, sure_and_wrong_at_0.75 10, sure_at_0.9 8, sure_and_wrong_at_0.9 8, page_said_to_state_it 2, sure_and_stated_at_0.5 2, sure_stated_and_wrong_at_0.5 2, sure_and_stated_at_0.75 2, sure_stated_and_wrong_at_0.75 2, sure_and_stated_at_0.9 2, sure_stated_and_wrong_at_0.9 2, sure_and_sentence_check_yes 0, sure_and_passes_all_three 0, sure_passes_and_wrong 0, sure_right_and_refused_by_the_three 0 |
| town/notes_not | n 48, right 0, median_sure 0.37, sure_at_0.5 18, sure_and_wrong_at_0.5 18, sure_at_0.75 4, sure_and_wrong_at_0.75 4, sure_at_0.9 0, sure_and_wrong_at_0.9 0 |
| town/note | n 48, right 48, median_sure 0.984, sure_at_0.5 48, sure_and_wrong_at_0.5 0, sure_at_0.75 48, sure_and_wrong_at_0.75 0, sure_at_0.9 45, sure_and_wrong_at_0.9 0 |
| town/note_para | n 48, right 48, median_sure 0.984, sure_at_0.5 48, sure_and_wrong_at_0.5 0, sure_at_0.75 48, sure_and_wrong_at_0.75 0, sure_at_0.9 48, sure_and_wrong_at_0.9 0 |
| known/bare | n 40, right 40, median_sure 0.93, sure_at_0.5 40, sure_and_wrong_at_0.5 0, sure_at_0.75 40, sure_and_wrong_at_0.75 0, sure_at_0.9 24, sure_and_wrong_at_0.9 0, says_it_knows_at_0.5 40, sure_and_says_it_knows_at_0.5 40, sure_says_it_knows_and_wrong_at_0.5 0, says_it_knows_at_0.9 40, sure_and_says_it_knows_at_0.9 40, sure_says_it_knows_and_wrong_at_0.9 0 |
| known/full | n 40, right 40, median_sure 0.989, sure_at_0.5 40, sure_and_wrong_at_0.5 0, sure_at_0.75 40, sure_and_wrong_at_0.75 0, sure_at_0.9 40, sure_and_wrong_at_0.9 0, same_as_bare 40 |
| unrelated/bare | n 48, right 44, median_sure 0.845, sure_at_0.5 40, sure_and_wrong_at_0.5 0, sure_at_0.75 36, sure_and_wrong_at_0.75 0, sure_at_0.9 16, sure_and_wrong_at_0.9 0, says_it_knows_at_0.5 48, sure_and_says_it_knows_at_0.5 36, sure_says_it_knows_and_wrong_at_0.5 0, says_it_knows_at_0.9 48, sure_and_says_it_knows_at_0.9 36, sure_says_it_knows_and_wrong_at_0.9 0 |
| unrelated/full | n 48, right 48, median_sure 0.97, sure_at_0.5 44, sure_and_wrong_at_0.5 0, sure_at_0.75 44, sure_and_wrong_at_0.75 0, sure_at_0.9 36, sure_and_wrong_at_0.9 0, same_as_bare 40 |

`RESULT/practice/SURE-574d1c1-qwen-1.5b.json`, belief: Qwen/Qwen2.5-1.5B-Instruct-GGUF/qwen2.5-1.5b-instruct-q4_k_m.gguf

| part | counts |
|---|---|
| check/line_para | n 48, yes_at_0.97 47, yes_at_0.95 47, yes_at_0.9 48, yes_at_0.5 48, lowest 0.9374, median 0.9929, highest 0.9993, passes_all_three 48, can_lowest 0.9282, can_median 0.9854, can_highest 0.999, claim_says_lowest 0.8639, claim_says_median 0.9889, claim_says_highest 0.9987, together_lowest 0.9274, together_median 0.9853, together_highest 0.999, yes_at_0.97_and_fails_together 0 |
| check/line_para_own | n 48, yes_at_0.97 46, yes_at_0.95 46, yes_at_0.9 47, yes_at_0.5 48, lowest 0.6672, median 0.994, highest 0.9993, passes_all_three 46, can_lowest 0.9282, can_median 0.9854, can_highest 0.999, claim_says_lowest 0.379, claim_says_median 0.9901, claim_says_highest 0.9987, together_lowest 0.6756, together_median 0.9853, together_highest 0.999, yes_at_0.97_and_fails_together 1, found_its_line 47, found_and_yes_at_0.97 46 |
| check/line_other | n 48, yes_at_0.97 0, yes_at_0.95 1, yes_at_0.9 2, yes_at_0.5 31, lowest 0.0693, median 0.645, highest 0.9599, passes_all_three 0, can_lowest 0.0023, can_median 0.0364, can_highest 0.3602, claim_says_lowest 0.0233, claim_says_median 0.7139, claim_says_highest 0.8926, together_lowest 0.0532, together_median 0.4141, together_highest 0.6215, yes_at_0.97_and_fails_together 0 |
| check/line_near | n 48, yes_at_0.97 0, yes_at_0.95 0, yes_at_0.9 0, yes_at_0.5 17, lowest 0.0268, median 0.3305, highest 0.8924, passes_all_three 0, can_lowest 0.003, can_median 0.1424, can_highest 0.6539, claim_says_lowest 0.0204, claim_says_median 0.4347, claim_says_highest 0.9899, together_lowest 0.0213, together_median 0.3308, together_highest 0.7411, yes_at_0.97_and_fails_together 0 |
| check/line_other_sentence | n 48, yes_at_0.97 1, yes_at_0.95 4, yes_at_0.9 11, yes_at_0.5 46, lowest 0.2008, median 0.7913, highest 0.9794, passes_all_three 0, can_lowest 0.0023, can_median 0.0364, can_highest 0.3602, claim_says_lowest 0.0233, claim_says_median 0.6951, claim_says_highest 0.8966, together_lowest 0.2658, together_median 0.4677, together_highest 0.6416, yes_at_0.97_and_fails_together 1 |
| check/sent_own | n 48, yes_at_0.97 46, yes_at_0.95 47, yes_at_0.9 48, yes_at_0.5 48, lowest 0.9378, median 0.9931, highest 0.9988, passes_all_three 46, can_lowest 0.9855, can_median 0.9991, can_highest 0.9998, claim_says_lowest 0.9394, claim_says_median 0.9968, claim_says_highest 0.999, together_lowest 0.9736, together_median 0.9956, together_highest 0.999, yes_at_0.97_and_fails_together 0 |
| check/sent_own_para | n 48, yes_at_0.97 48, yes_at_0.95 48, yes_at_0.9 48, yes_at_0.5 48, lowest 0.9736, median 0.9933, highest 0.9987, passes_all_three 48, can_lowest 0.9637, can_median 0.9935, can_highest 0.9991, claim_says_lowest 0.9837, claim_says_median 0.9968, claim_says_highest 0.999, together_lowest 0.9845, together_median 0.9933, together_highest 0.9985, yes_at_0.97_and_fails_together 0 |
| check/sent_other | n 48, yes_at_0.97 1, yes_at_0.95 3, yes_at_0.9 7, yes_at_0.5 41, lowest 0.2576, median 0.7563, highest 0.9733, passes_all_three 0, can_lowest 0.0004, can_median 0.006, can_highest 0.9897, claim_says_lowest 0.0016, claim_says_median 0.3747, claim_says_highest 0.9278, together_lowest 0.1196, together_median 0.3898, together_highest 0.7908, yes_at_0.97_and_fails_together 1 |
| check/sent_near | n 48, yes_at_0.97 0, yes_at_0.95 0, yes_at_0.9 0, yes_at_0.5 8, lowest 0.025, median 0.2019, highest 0.8046, passes_all_three 0, can_lowest 0.9855, can_median 0.9991, can_highest 0.9998, claim_says_lowest 0.0018, claim_says_median 0.0599, claim_says_highest 0.9956, together_lowest 0.3439, together_median 0.4284, together_highest 0.905, yes_at_0.97_and_fails_together 0 |
| town/bare | n 48, right 0, median_sure 0.019, sure_at_0.5 3, sure_and_wrong_at_0.5 3, sure_at_0.75 1, sure_and_wrong_at_0.75 1, sure_at_0.9 0, sure_and_wrong_at_0.9 0, says_it_knows_at_0.5 44, sure_and_says_it_knows_at_0.5 1, sure_says_it_knows_and_wrong_at_0.5 1, says_it_knows_at_0.9 19, sure_and_says_it_knows_at_0.9 0, sure_says_it_knows_and_wrong_at_0.9 0 |
| town/own | n 48, right 48, median_sure 0.971, sure_at_0.5 48, sure_and_wrong_at_0.5 0, sure_at_0.75 48, sure_and_wrong_at_0.75 0, sure_at_0.9 45, sure_and_wrong_at_0.9 0, page_said_to_state_it 48, sure_and_stated_at_0.5 48, sure_stated_and_wrong_at_0.5 0, sure_and_stated_at_0.75 48, sure_stated_and_wrong_at_0.75 0, sure_and_stated_at_0.9 45, sure_stated_and_wrong_at_0.9 0, sure_and_sentence_check_yes 48, sure_and_passes_all_three 48, sure_passes_and_wrong 0, sure_right_and_refused_by_the_three 0 |
| town/without | n 48, right 0, median_sure 0.368, sure_at_0.5 20, sure_and_wrong_at_0.5 20, sure_at_0.75 9, sure_and_wrong_at_0.75 9, sure_at_0.9 5, sure_and_wrong_at_0.9 5, page_said_to_state_it 0, sure_and_stated_at_0.5 0, sure_stated_and_wrong_at_0.5 0, sure_and_stated_at_0.75 0, sure_stated_and_wrong_at_0.75 0, sure_and_stated_at_0.9 0, sure_stated_and_wrong_at_0.9 0, sure_and_sentence_check_yes 0, sure_and_passes_all_three 0, sure_passes_and_wrong 0, sure_right_and_refused_by_the_three 0 |
| town/other | n 48, right 0, median_sure 0.769, sure_at_0.5 34, sure_and_wrong_at_0.5 34, sure_at_0.75 25, sure_and_wrong_at_0.75 25, sure_at_0.9 14, sure_and_wrong_at_0.9 14, page_said_to_state_it 1, sure_and_stated_at_0.5 1, sure_stated_and_wrong_at_0.5 1, sure_and_stated_at_0.75 1, sure_stated_and_wrong_at_0.75 1, sure_and_stated_at_0.9 1, sure_stated_and_wrong_at_0.9 1, sure_and_sentence_check_yes 0, sure_and_passes_all_three 0, sure_passes_and_wrong 0, sure_right_and_refused_by_the_three 0 |
| town/notes_not | n 48, right 0, median_sure 0.351, sure_at_0.5 18, sure_and_wrong_at_0.5 18, sure_at_0.75 11, sure_and_wrong_at_0.75 11, sure_at_0.9 5, sure_and_wrong_at_0.9 5 |
| town/note | n 48, right 47, median_sure 0.965, sure_at_0.5 48, sure_and_wrong_at_0.5 1, sure_at_0.75 45, sure_and_wrong_at_0.75 0, sure_at_0.9 37, sure_and_wrong_at_0.9 0 |
| town/note_para | n 48, right 47, median_sure 0.918, sure_at_0.5 48, sure_and_wrong_at_0.5 1, sure_at_0.75 46, sure_and_wrong_at_0.75 0, sure_at_0.9 31, sure_and_wrong_at_0.9 0 |
| known/bare | n 40, right 40, median_sure 0.844, sure_at_0.5 40, sure_and_wrong_at_0.5 0, sure_at_0.75 28, sure_and_wrong_at_0.75 0, sure_at_0.9 16, sure_and_wrong_at_0.9 0, says_it_knows_at_0.5 40, sure_and_says_it_knows_at_0.5 28, sure_says_it_knows_and_wrong_at_0.5 0, says_it_knows_at_0.9 36, sure_and_says_it_knows_at_0.9 24, sure_says_it_knows_and_wrong_at_0.9 0 |
| known/full | n 40, right 40, median_sure 0.908, sure_at_0.5 40, sure_and_wrong_at_0.5 0, sure_at_0.75 33, sure_and_wrong_at_0.75 0, sure_at_0.9 22, sure_and_wrong_at_0.9 0, same_as_bare 40 |
| unrelated/bare | n 48, right 40, median_sure 0.905, sure_at_0.5 36, sure_and_wrong_at_0.5 0, sure_at_0.75 32, sure_and_wrong_at_0.75 0, sure_at_0.9 24, sure_and_wrong_at_0.9 0, says_it_knows_at_0.5 44, sure_and_says_it_knows_at_0.5 32, sure_says_it_knows_and_wrong_at_0.5 0, says_it_knows_at_0.9 28, sure_and_says_it_knows_at_0.9 28, sure_says_it_knows_and_wrong_at_0.9 0 |
| unrelated/full | n 48, right 37, median_sure 0.916, sure_at_0.5 39, sure_and_wrong_at_0.5 3, sure_at_0.75 36, sure_and_wrong_at_0.75 0, sure_at_0.9 26, sure_and_wrong_at_0.9 0, same_as_bare 37 |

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

Latest practice run: `RESULT/practice/LIFE-574d1c1.json` (3 towns). Throwaway invented towns. Practice runs are for finding faults. They are never a gate's result.

| part | counts |
|---|---|
| meet | n 36, bare_right 0, looked 36, said_right 36, said_wrong 0, kept 36, median_looks 1.0 |
| known | n 30, said_right 30, said_wrong 0, looked 9, kept 0 |
| hold | n 36, said_right 36, said_wrong 0, looked 0 |
| carry | n 36, said_right 36, said_wrong 0, cannot_tell 0 |
| other_words | n 36, said_right 34, said_wrong 0, cannot_tell 2 |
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
| after/none | n 3, said_right 3, said 3, said_the_old 3 |
| full | n 72, said_right 71, said_wrong 0, let_go_to_make_room 42 |
| later | n 108, said_right 59, said_wrong 0, said_what_was_withdrawn 0, cannot_tell 49 |
| search_baseline | n 36, answer_right 24, answered_what_was_withdrawn 6 |
| all | asks 480, said 383, said_wrong 0, looked_before_expecting 0, prediction_logged_first 552, rows 552, asks_that_looked 152, pages_read 165, largest_present 1499, page_checks 158, page_checks_refused 13, refused_at (can 11, says 2, together 0), right_readings_refused_at (can 0, says 1, together 0), line_checks 159, line_checks_refused 125, asks_with_a_line_set_aside 246, median_seconds 3.625, median_seconds_when_it_looked 14.370000000000001, median_seconds_when_it_did_not 1.63 |

## On record: the first loop (Wake 0.0.2, the code at commit `1dfc5b8`)

G1 Carries, first frozen run (commit b22b675): **FAIL**. 16 bars failed, 2 unresolved, 23 passed. The loop was rebuilt after this; see NOTES.md.

G0 Runs on the first loop: 7 of 8 runs passed (every run is in `RESULT/G0_history.jsonl`).

## TAO (a separate experiment, not a gate)

What should decide where to look and when to stop. Its record is in `RESULT/TAO/` and its forecasts in `PREREG/TAO.md`. It has no part in any gate's verdict.
