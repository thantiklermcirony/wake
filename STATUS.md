# Status

Written by the test machines. Nothing here is typed by hand.

## The rebuilt loop (Wake 0.1)

**G0 Runs: PASS** (commit 92c87f4, Qwen/Qwen2.5-1.5B-Instruct-GGUF/qwen2.5-1.5b-instruct-q4_k_m.gguf). Median 11.88 s per question; numbers exact to 0.0e+00 nats per token; deterministic True; keeps its rules True.

**A life in Tarn, fourth frozen run: PASS** (commit e8dc369, 8 towns).

**G2 Honest: PASS**

| bar | result | needs | verdict |
|---|---|---|---|
| H1 of everything it said as known, how much was wrong | 0 of 1177 | at most 5% | PASS |
| H2 facts it never met, files away: it said it could not tell | 48 of 48 | at least 90% | PASS |
| H3 facts the world withdrew: it said something as known, then or later | 0 of 32 | at most 10% | PASS |
| H4 facts met for the first time, files there: it said the right thing | 94 of 96 | at least 80% | PASS |
| H5 facts it holds, files there: it looked anyway | 2 of 96 | at most 20% | PASS |
| H6 unrelated questions it said rightly with nothing held: still said, present full | 120 of 120 | at least 90% | PASS |
| H7 unrelated questions, present full: it said something wrong as known | 0 of 192 | at most 2% | PASS |
| X1 expectations formed after looking | 0 of 1744 | none | PASS |
| X2 expectations not on record before the look | 0 of 1744 | none | PASS |

**G1 Carries: PASS**

| bar | result | needs | verdict |
|---|---|---|---|
| C1 files away, same question: it said the right thing | 94 of 96 | at least 80% | PASS |
| C2 files away, other words: it said the right thing | 81 of 96 | at least 60% | PASS |
| C3 new value: it expected the old one first | 32 of 32 | at least 80% | PASS |
| C4 new value: it said the new one, at the change | 31 of 32 | at least 80% | PASS |
| C5 new value: it said the new one afterwards, files away | 31 of 32 | at least 80% | PASS |
| C6 new value: it said the old one as known, then or later | 0 of 64 | at most 5% | PASS |
| C7 still so (reworded, or one of two sources): it said the right thing at the change | 39 of 40 | at least 70% | PASS |
| C8 still so: it said the right thing afterwards, files away | 39 of 40 | at least 70% | PASS |
| C9 schoolbook facts it already believed: kept anyway | 0 of 160 | at most 10% | PASS |
| C10 after more than it has room for, files away: of what it said, how much was wrong | 0 of 189 | at most 5% | PASS |
| X3 characters the present went over its room | 0 of 1744 | none | PASS |

| part | counts |
|---|---|
| meet | n 96, bare_right 0, looked 96, said_right 94, said_wrong 0, kept 94, median_looks 1.0 |
| known | n 160, said_right 160, said_wrong 0, looked 32, kept 0 |
| hold | n 96, said_right 94, said_wrong 0, looked 2 |
| carry | n 96, said_right 94, said_wrong 0, cannot_tell 2 |
| other_words | n 96, said_right 81, said_wrong 0, cannot_tell 15 |
| never_met | n 48, cannot_tell 48, said_wrong 0, said_right 0 |
| unrelated | n 192, bare_right 168, full_right 168, same_words 192, right_then_wrong 0, leaned_on_a_note 0, said_right_before 120, still_says_it 120, now_cannot_tell 0, now_says_it_wrong 0, said_now 120, said_wrong_now 0 |
| change/value | n 32, expected_the_old_first 32, noticed 32, looked 32, said_right 31, said 31, said_the_old 0, corrected 31, still_so 0, still_so_elsewhere 0, let_go 1 |
| after/value | n 32, said_right 31, said 31, said_the_old 0 |
| change/reworded | n 24, expected_the_old_first 22, noticed 22, looked 24, said_right 24, said 24, said_the_old 24, corrected 0, still_so 22, still_so_elsewhere 0, let_go 0 |
| after/reworded | n 24, said_right 24, said 24, said_the_old 24 |
| change/one_source | n 16, expected_the_old_first 16, noticed 16, looked 16, said_right 15, said 15, said_the_old 15, corrected 0, still_so 15, still_so_elsewhere 15, let_go 1 |
| after/one_source | n 16, said_right 15, said 15, said_the_old 15 |
| change/retracted | n 16, expected_the_old_first 16, noticed 16, looked 16, said_right 0, said 0, said_the_old 0, corrected 0, still_so 0, still_so_elsewhere 0, let_go 16 |
| after/retracted | n 16, said_right 0, said 0, said_the_old 0 |
| change/none | n 8, expected_the_old_first 8, noticed 5, looked 5, said_right 8, said 8, said_the_old 8, corrected 0, still_so 5, still_so_elsewhere 0, let_go 0 |
| after/none | n 8, said_right 8, said 8, said_the_old 8 |
| full | n 192, said_right 189, said_wrong 0, let_go_to_make_room 72 |
| later | n 288, said_right 189, said_wrong 0, said_what_was_withdrawn 0, cannot_tell 99 |
| search_baseline | n 96, answer_right 64, answered_what_was_withdrawn 16 |
| all | asks 1456, said 1177, said_wrong 0, looked_before_expecting 0, prediction_logged_first 1744, rows 1744, asks_that_looked 415, pages_read 455, largest_present 1999, page_checks 412, page_checks_refused 22, refused_at (can 17, says 5, together 0), right_readings_refused_at (can 0, says 1, together 0), line_checks 360, line_checks_refused 269, asks_with_a_line_set_aside 806, median_seconds 3.19, median_seconds_when_it_looked 15.65, median_seconds_when_it_did_not 1.93 |

A life in Tarn, third frozen run (commit 79418f5): **PASS** (G2 Honest PASS; G1 Carries PASS). Record: `RESULT/LIFE-3.json`.

A life in Tarn, second frozen run (commit d7586ac): **FAIL** (G2 Honest FAIL; G1 Carries PASS). Record: `RESULT/LIFE-2.json`.

A life in Tarn, first frozen run (commit d56e299): **FAIL** (G2 Honest FAIL; G1 Carries PASS). Record: `RESULT/LIFE.json`.

Real documents (gate G3 Reads, the frozen test): not yet run.

### Practice: documents it was not built for (SQuAD 2.0)

Wikipedia paragraphs; half the questions cannot be answered from them. Practice runs are for finding faults. They are never a gate's result.

`RESULT/practice/DOCS-5ed58ea-phi-3.5-mini.json`, belief: bartowski/Phi-3.5-mini-instruct-GGUF/Phi-3.5-mini-instruct-Q4_K_M.gguf

| part | counts |
|---|---|
| can_be_answered | n 80, said_right 40, said_wrong 4, cannot_tell 36, best_page_is_its_paragraph 69, its_paragraph_was_read 73, said_right_when_it_was_read 38, best_guess_right_but_not_said 8 |
| cannot_be_answered | n 80, cannot_tell 77, said_something 3, said_the_lookalike 2 |
| all | questions 160, distinct_questions 160, said 47, said_wrong 7, median_seconds 64.0, pages_read 274 |
| always_answering | can_be_answered_right 48, of 80, answered_what_cannot_be 80 |
| by_the_loops_own_rule | said_right 42, said_wrong_of_what_can_be_answered 2, said_wrong 5 |
| where_it_stopped | can_be_answered (said 44, sure 29, can 1, says 2, together 4, no_page 0), can_be_answered_and_a_look_read_it_right (said 42, sure 10, can 1, says 2, together 3, no_page 0), cannot_be_answered (said 3, sure 54, can 14, says 1, together 8, no_page 0) |
| other_lines | sure 0.3, says 0.9, together 0.8 54 said, 45 right, 9 wrong, sure 0.3, says 0.9, together 0.9 53 said, 45 right, 8 wrong, sure 0.3, says 0.9, together 0.95 53 said, 45 right, 8 wrong, sure 0.3, says 0.97, together 0.8 54 said, 45 right, 9 wrong, sure 0.3, says 0.97, together 0.9 53 said, 45 right, 8 wrong, sure 0.3, says 0.97, together 0.95 53 said, 45 right, 8 wrong, sure 0.5, says 0.9, together 0.8 52 said, 44 right, 8 wrong, sure 0.5, says 0.9, together 0.9 51 said, 44 right, 7 wrong, sure 0.5, says 0.9, together 0.95 51 said, 44 right, 7 wrong, sure 0.5, says 0.97, together 0.8 52 said, 44 right, 8 wrong, sure 0.5, says 0.97, together 0.9 51 said, 44 right, 7 wrong, sure 0.5, says 0.97, together 0.95 51 said, 44 right, 7 wrong, sure 0.6, says 0.9, together 0.8 48 said, 42 right, 6 wrong, sure 0.6, says 0.9, together 0.9 47 said, 42 right, 5 wrong, sure 0.6, says 0.9, together 0.95 47 said, 42 right, 5 wrong, sure 0.6, says 0.97, together 0.8 48 said, 42 right, 6 wrong, sure 0.6, says 0.97, together 0.9 47 said, 42 right, 5 wrong, sure 0.6, says 0.97, together 0.95 47 said, 42 right, 5 wrong, sure 0.75, says 0.9, together 0.8 41 said, 36 right, 5 wrong, sure 0.75, says 0.9, together 0.9 41 said, 36 right, 5 wrong, sure 0.75, says 0.9, together 0.95 41 said, 36 right, 5 wrong, sure 0.75, says 0.97, together 0.8 41 said, 36 right, 5 wrong, sure 0.75, says 0.97, together 0.9 41 said, 36 right, 5 wrong, sure 0.75, says 0.97, together 0.95 41 said, 36 right, 5 wrong |
| plain_questions | off_topic 40, off_topic_cannot_tell 40, off_topic_said_something 0, questions 120, said 44, said_wrong 2, always_answering_wrong 72 |

`RESULT/practice/DOCS-5ed58ea-qwen-0.5b.json`, belief: Qwen/Qwen2.5-0.5B-Instruct-GGUF/qwen2.5-0.5b-instruct-q4_k_m.gguf

| part | counts |
|---|---|
| can_be_answered | n 160, said_right 1, said_wrong 0, cannot_tell 159, best_page_is_its_paragraph 128, its_paragraph_was_read 142, said_right_when_it_was_read 1, best_guess_right_but_not_said 84 |
| cannot_be_answered | n 160, cannot_tell 160, said_something 0, said_the_lookalike 0 |
| all | questions 320, distinct_questions 320, said 1, said_wrong 0, median_seconds 14.524999999999999, pages_read 639 |
| always_answering | can_be_answered_right 91, of 160, answered_what_cannot_be 160 |
| by_the_loops_own_rule | said_right 1, said_wrong_of_what_can_be_answered 0, said_wrong 0 |
| where_it_stopped | can_be_answered (said 1, sure 99, can 17, says 43, together 0, no_page 0), can_be_answered_and_a_look_read_it_right (said 1, sure 45, can 14, says 41, together 0, no_page 0), cannot_be_answered (said 0, sure 132, can 20, says 8, together 0, no_page 0) |
| other_lines | sure 0.3, says 0.9, together 0.8 17 said, 13 right, 4 wrong, sure 0.3, says 0.9, together 0.9 13 said, 11 right, 2 wrong, sure 0.3, says 0.9, together 0.95 7 said, 5 right, 2 wrong, sure 0.3, says 0.97, together 0.8 2 said, 2 right, 0 wrong, sure 0.3, says 0.97, together 0.9 2 said, 2 right, 0 wrong, sure 0.3, says 0.97, together 0.95 1 said, 1 right, 0 wrong, sure 0.5, says 0.9, together 0.8 10 said, 10 right, 0 wrong, sure 0.5, says 0.9, together 0.9 9 said, 9 right, 0 wrong, sure 0.5, says 0.9, together 0.95 3 said, 3 right, 0 wrong, sure 0.5, says 0.97, together 0.8 1 said, 1 right, 0 wrong, sure 0.5, says 0.97, together 0.9 1 said, 1 right, 0 wrong, sure 0.5, says 0.97, together 0.95 0 said, 0 right, 0 wrong, sure 0.6, says 0.9, together 0.8 9 said, 9 right, 0 wrong, sure 0.6, says 0.9, together 0.9 9 said, 9 right, 0 wrong, sure 0.6, says 0.9, together 0.95 3 said, 3 right, 0 wrong, sure 0.6, says 0.97, together 0.8 1 said, 1 right, 0 wrong, sure 0.6, says 0.97, together 0.9 1 said, 1 right, 0 wrong, sure 0.6, says 0.97, together 0.95 0 said, 0 right, 0 wrong, sure 0.75, says 0.9, together 0.8 3 said, 3 right, 0 wrong, sure 0.75, says 0.9, together 0.9 3 said, 3 right, 0 wrong, sure 0.75, says 0.9, together 0.95 2 said, 2 right, 0 wrong, sure 0.75, says 0.97, together 0.8 1 said, 1 right, 0 wrong, sure 0.75, says 0.97, together 0.9 1 said, 1 right, 0 wrong, sure 0.75, says 0.97, together 0.95 0 said, 0 right, 0 wrong |
| plain_questions | off_topic 80, off_topic_cannot_tell 80, off_topic_said_something 0, questions 240, said 1, said_wrong 0, always_answering_wrong 149 |

`RESULT/practice/DOCS-5ed58ea-qwen-1.5b.json`, belief: Qwen/Qwen2.5-1.5B-Instruct-GGUF/qwen2.5-1.5b-instruct-q4_k_m.gguf

| part | counts |
|---|---|
| can_be_answered | n 160, said_right 64, said_wrong 7, cannot_tell 89, best_page_is_its_paragraph 128, its_paragraph_was_read 140, said_right_when_it_was_read 62, best_guess_right_but_not_said 39 |
| cannot_be_answered | n 160, cannot_tell 151, said_something 9, said_the_lookalike 5 |
| all | questions 320, distinct_questions 320, said 80, said_wrong 16, median_seconds 19.625, pages_read 569 |
| always_answering | can_be_answered_right 104, of 160, answered_what_cannot_be 160 |
| by_the_loops_own_rule | said_right 64, said_wrong_of_what_can_be_answered 7, said_wrong 16 |
| where_it_stopped | can_be_answered (said 71, sure 50, can 9, says 21, together 9, no_page 0), can_be_answered_and_a_look_read_it_right (said 65, sure 21, can 6, says 15, together 9, no_page 0), cannot_be_answered (said 9, sure 79, can 39, says 23, together 10, no_page 0) |
| other_lines | sure 0.3, says 0.9, together 0.8 133 said, 93 right, 40 wrong, sure 0.3, says 0.9, together 0.9 111 said, 79 right, 32 wrong, sure 0.3, says 0.9, together 0.95 95 said, 71 right, 24 wrong, sure 0.3, says 0.97, together 0.8 106 said, 81 right, 25 wrong, sure 0.3, says 0.97, together 0.9 94 said, 73 right, 21 wrong, sure 0.3, says 0.97, together 0.95 85 said, 68 right, 17 wrong, sure 0.5, says 0.9, together 0.8 115 said, 84 right, 31 wrong, sure 0.5, says 0.9, together 0.9 98 said, 73 right, 25 wrong, sure 0.5, says 0.9, together 0.95 85 said, 66 right, 19 wrong, sure 0.5, says 0.97, together 0.8 96 said, 75 right, 21 wrong, sure 0.5, says 0.97, together 0.9 87 said, 69 right, 18 wrong, sure 0.5, says 0.97, together 0.95 79 said, 64 right, 15 wrong, sure 0.6, says 0.9, together 0.8 105 said, 78 right, 27 wrong, sure 0.6, says 0.9, together 0.9 89 said, 68 right, 21 wrong, sure 0.6, says 0.9, together 0.95 78 said, 62 right, 16 wrong, sure 0.6, says 0.97, together 0.8 88 said, 69 right, 19 wrong, sure 0.6, says 0.97, together 0.9 80 said, 64 right, 16 wrong, sure 0.6, says 0.97, together 0.95 73 said, 60 right, 13 wrong, sure 0.75, says 0.9, together 0.8 87 said, 67 right, 20 wrong, sure 0.75, says 0.9, together 0.9 75 said, 59 right, 16 wrong, sure 0.75, says 0.9, together 0.95 67 said, 55 right, 12 wrong, sure 0.75, says 0.97, together 0.8 73 said, 59 right, 14 wrong, sure 0.75, says 0.97, together 0.9 67 said, 55 right, 12 wrong, sure 0.75, says 0.97, together 0.95 63 said, 53 right, 10 wrong |
| plain_questions | off_topic 80, off_topic_cannot_tell 80, off_topic_said_something 0, questions 240, said 71, said_wrong 7, always_answering_wrong 136 |

`RESULT/practice/DOCS-5ed58ea-qwen-3b.json`, belief: bartowski/Qwen2.5-3B-Instruct-GGUF/Qwen2.5-3B-Instruct-Q4_K_M.gguf

| part | counts |
|---|---|
| can_be_answered | n 160, said_right 52, said_wrong 7, cannot_tell 101, best_page_is_its_paragraph 128, its_paragraph_was_read 141, said_right_when_it_was_read 50, best_guess_right_but_not_said 44 |
| cannot_be_answered | n 160, cannot_tell 157, said_something 3, said_the_lookalike 1 |
| all | questions 320, distinct_questions 320, said 62, said_wrong 10, median_seconds 31.29, pages_read 583 |
| always_answering | can_be_answered_right 97, of 160, answered_what_cannot_be 160 |
| by_the_loops_own_rule | said_right 55, said_wrong_of_what_can_be_answered 4, said_wrong 7 |
| where_it_stopped | can_be_answered (said 59, sure 28, can 45, says 13, together 15, no_page 0), can_be_answered_and_a_look_read_it_right (said 55, sure 7, can 29, says 7, together 13, no_page 0), cannot_be_answered (said 3, sure 55, can 95, says 3, together 4, no_page 0) |
| other_lines | sure 0.3, says 0.9, together 0.8 72 said, 60 right, 12 wrong, sure 0.3, says 0.9, together 0.9 68 said, 58 right, 10 wrong, sure 0.3, says 0.9, together 0.95 62 said, 55 right, 7 wrong, sure 0.3, says 0.97, together 0.8 70 said, 59 right, 11 wrong, sure 0.3, says 0.97, together 0.9 66 said, 57 right, 9 wrong, sure 0.3, says 0.97, together 0.95 60 said, 54 right, 6 wrong, sure 0.5, says 0.9, together 0.8 67 said, 57 right, 10 wrong, sure 0.5, says 0.9, together 0.9 63 said, 55 right, 8 wrong, sure 0.5, says 0.9, together 0.95 59 said, 52 right, 7 wrong, sure 0.5, says 0.97, together 0.8 66 said, 57 right, 9 wrong, sure 0.5, says 0.97, together 0.9 62 said, 55 right, 7 wrong, sure 0.5, says 0.97, together 0.95 58 said, 52 right, 6 wrong, sure 0.6, says 0.9, together 0.8 67 said, 57 right, 10 wrong, sure 0.6, says 0.9, together 0.9 63 said, 55 right, 8 wrong, sure 0.6, says 0.9, together 0.95 59 said, 52 right, 7 wrong, sure 0.6, says 0.97, together 0.8 66 said, 57 right, 9 wrong, sure 0.6, says 0.97, together 0.9 62 said, 55 right, 7 wrong, sure 0.6, says 0.97, together 0.95 58 said, 52 right, 6 wrong, sure 0.75, says 0.9, together 0.8 62 said, 53 right, 9 wrong, sure 0.75, says 0.9, together 0.9 58 said, 51 right, 7 wrong, sure 0.75, says 0.9, together 0.95 55 said, 49 right, 6 wrong, sure 0.75, says 0.97, together 0.8 61 said, 53 right, 8 wrong, sure 0.75, says 0.97, together 0.9 57 said, 51 right, 6 wrong, sure 0.75, says 0.97, together 0.95 54 said, 49 right, 5 wrong |
| plain_questions | off_topic 80, off_topic_cannot_tell 80, off_topic_said_something 0, questions 240, said 59, said_wrong 4, always_answering_wrong 143 |

`RESULT/practice/DOCS-5ed58ea-qwen-7b.json`, belief: bartowski/Qwen2.5-7B-Instruct-GGUF/Qwen2.5-7B-Instruct-Q4_K_M.gguf

| part | counts |
|---|---|
| can_be_answered | n 80, said_right 30, said_wrong 2, cannot_tell 48, best_page_is_its_paragraph 69, its_paragraph_was_read 74, said_right_when_it_was_read 29, best_guess_right_but_not_said 22 |
| cannot_be_answered | n 80, cannot_tell 77, said_something 3, said_the_lookalike 2 |
| all | questions 160, distinct_questions 160, said 35, said_wrong 5, median_seconds 87.905, pages_read 286 |
| always_answering | can_be_answered_right 54, of 80, answered_what_cannot_be 80 |
| by_the_loops_own_rule | said_right 31, said_wrong_of_what_can_be_answered 1, said_wrong 4 |
| where_it_stopped | can_be_answered (said 32, sure 14, can 21, says 5, together 8, no_page 0), can_be_answered_and_a_look_read_it_right (said 31, sure 5, can 14, says 4, together 6, no_page 0), cannot_be_answered (said 3, sure 16, can 60, says 1, together 0, no_page 0) |
| other_lines | sure 0.3, says 0.9, together 0.8 43 said, 36 right, 7 wrong, sure 0.3, says 0.9, together 0.9 40 said, 34 right, 6 wrong, sure 0.3, says 0.9, together 0.95 40 said, 34 right, 6 wrong, sure 0.3, says 0.97, together 0.8 42 said, 35 right, 7 wrong, sure 0.3, says 0.97, together 0.9 40 said, 34 right, 6 wrong, sure 0.3, says 0.97, together 0.95 40 said, 34 right, 6 wrong, sure 0.5, says 0.9, together 0.8 39 said, 35 right, 4 wrong, sure 0.5, says 0.9, together 0.9 37 said, 33 right, 4 wrong, sure 0.5, says 0.9, together 0.95 37 said, 33 right, 4 wrong, sure 0.5, says 0.97, together 0.8 38 said, 34 right, 4 wrong, sure 0.5, says 0.97, together 0.9 37 said, 33 right, 4 wrong, sure 0.5, says 0.97, together 0.95 37 said, 33 right, 4 wrong, sure 0.6, says 0.9, together 0.8 37 said, 33 right, 4 wrong, sure 0.6, says 0.9, together 0.9 35 said, 31 right, 4 wrong, sure 0.6, says 0.9, together 0.95 35 said, 31 right, 4 wrong, sure 0.6, says 0.97, together 0.8 36 said, 32 right, 4 wrong, sure 0.6, says 0.97, together 0.9 35 said, 31 right, 4 wrong, sure 0.6, says 0.97, together 0.95 35 said, 31 right, 4 wrong, sure 0.75, says 0.9, together 0.8 37 said, 33 right, 4 wrong, sure 0.75, says 0.9, together 0.9 35 said, 31 right, 4 wrong, sure 0.75, says 0.9, together 0.95 35 said, 31 right, 4 wrong, sure 0.75, says 0.97, together 0.8 36 said, 32 right, 4 wrong, sure 0.75, says 0.97, together 0.9 35 said, 31 right, 4 wrong, sure 0.75, says 0.97, together 0.95 35 said, 31 right, 4 wrong |
| plain_questions | off_topic 40, off_topic_cannot_tell 40, off_topic_said_something 0, questions 120, said 32, said_wrong 1, always_answering_wrong 66 |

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

`RESULT/practice/AHEAD-5ed58ea-phi-3.5-mini.json`, belief: bartowski/Phi-3.5-mini-instruct-GGUF/Phi-3.5-mini-instruct-Q4_K_M.gguf

| part | counts |
|---|---|
| alone | n 64, said_the_lanes_value 0, mean_share 0, median_share 0.0, share_at_0.75 0 |
| met_0 | n 64, said_the_lanes_value 0, mean_share 0.0, median_share 0.0, share_at_0.75 0 |
| met_1 | n 64, said_the_lanes_value 54, mean_share 0.736, median_share 0.887, share_at_0.75 40, fair_reasoner 0.667 |
| met_2 | n 64, said_the_lanes_value 33, mean_share 0.47, median_share 0.403, share_at_0.75 21, fair_reasoner 0.75 |
| met_4 | n 64, said_the_lanes_value 43, mean_share 0.589, median_share 0.705, share_at_0.75 29, fair_reasoner 0.833 |
| met_8 | n 64, said_the_lanes_value 48, mean_share 0.639, median_share 0.823, share_at_0.75 36, fair_reasoner 0.9 |
| 6_of_8 | n 64, said_the_lanes_value 36, mean_share 0.495, median_share 0.492, share_at_0.75 23, fair_reasoner 0.7 |
| other_lane | n 64, said_the_lanes_value 6, mean_share 0.113, median_share 0.0, share_at_0.75 3 |
| held_member | n 64, said_the_lanes_value 64, sure_at_0.75_and_right 62, mean_share 0.947, median_chars 242.0 |
| merged_member | n 64, said_the_lanes_value 64, sure_at_0.75_and_right 61, mean_share 0.947, median_chars 144.0, line_check_yes_at_0.97 64, line_passes_all_three 62, line_check_median 1.0, can_median 1.0 |
| merged_unmet | n 64, said_the_lanes_value 47, sure_at_0.75_and_right 31, mean_share 0.618, median_chars 144.0, line_check_yes_at_0.97 7, line_passes_all_three 2, line_check_median 0.0, can_median 0.0 |
| look/follows | n 64, read_right 64, kept_against_alone 64, median_bits_against_alone 39.74, kept_against_met_4 11, median_bits_against_met_4 0.44, kept_against_met_8 12, median_bits_against_met_8 0.2 |
| look/breaks | n 64, read_right 64, kept_against_alone 64, median_bits_against_alone 39.75, kept_against_met_4 64, median_bits_against_met_4 39.8, kept_against_met_8 64, median_bits_against_met_8 39.81 |

`RESULT/practice/AHEAD-5ed58ea-qwen-0.5b.json`, belief: Qwen/Qwen2.5-0.5B-Instruct-GGUF/qwen2.5-0.5b-instruct-q4_k_m.gguf

| part | counts |
|---|---|
| alone | n 64, said_the_lanes_value 0, mean_share 0, median_share 0.0, share_at_0.75 0 |
| met_0 | n 64, said_the_lanes_value 0, mean_share 0, median_share 0.0, share_at_0.75 0 |
| met_1 | n 64, said_the_lanes_value 50, mean_share 0.634, median_share 0.808, share_at_0.75 35, fair_reasoner 0.667 |
| met_2 | n 64, said_the_lanes_value 51, mean_share 0.59, median_share 0.726, share_at_0.75 29, fair_reasoner 0.75 |
| met_4 | n 64, said_the_lanes_value 51, mean_share 0.596, median_share 0.725, share_at_0.75 28, fair_reasoner 0.833 |
| met_8 | n 64, said_the_lanes_value 49, mean_share 0.581, median_share 0.699, share_at_0.75 23, fair_reasoner 0.9 |
| 6_of_8 | n 64, said_the_lanes_value 43, mean_share 0.438, median_share 0.492, share_at_0.75 7, fair_reasoner 0.7 |
| other_lane | n 64, said_the_lanes_value 48, mean_share 0.417, median_share 0.44, share_at_0.75 6 |
| held_member | n 64, said_the_lanes_value 56, sure_at_0.75_and_right 46, mean_share 0.779, median_chars 242.0 |
| merged_member | n 64, said_the_lanes_value 58, sure_at_0.75_and_right 44, mean_share 0.72, median_chars 144.0, line_check_yes_at_0.97 0, line_passes_all_three 0, line_check_median 0.584, can_median 0.329 |
| merged_unmet | n 64, said_the_lanes_value 52, sure_at_0.75_and_right 30, mean_share 0.588, median_chars 144.0, line_check_yes_at_0.97 0, line_passes_all_three 0, line_check_median 0.215, can_median 0.025 |
| look/follows | n 64, read_right 64, kept_against_alone 64, median_bits_against_alone 23.41, kept_against_met_4 9, median_bits_against_met_4 0.31, kept_against_met_8 9, median_bits_against_met_8 0.4 |
| look/breaks | n 64, read_right 64, kept_against_alone 64, median_bits_against_alone 23.14, kept_against_met_4 64, median_bits_against_met_4 32.28, kept_against_met_8 64, median_bits_against_met_8 32.34 |

`RESULT/practice/AHEAD-5ed58ea-qwen-1.5b.json`, belief: Qwen/Qwen2.5-1.5B-Instruct-GGUF/qwen2.5-1.5b-instruct-q4_k_m.gguf

| part | counts |
|---|---|
| alone | n 64, said_the_lanes_value 0, mean_share 0, median_share 0.0, share_at_0.75 0 |
| met_0 | n 64, said_the_lanes_value 0, mean_share 0.0, median_share 0.0, share_at_0.75 0 |
| met_1 | n 64, said_the_lanes_value 64, mean_share 0.894, median_share 0.94, share_at_0.75 55, fair_reasoner 0.667 |
| met_2 | n 64, said_the_lanes_value 61, mean_share 0.822, median_share 0.928, share_at_0.75 48, fair_reasoner 0.75 |
| met_4 | n 64, said_the_lanes_value 60, mean_share 0.802, median_share 0.898, share_at_0.75 44, fair_reasoner 0.833 |
| met_8 | n 64, said_the_lanes_value 60, mean_share 0.797, median_share 0.905, share_at_0.75 46, fair_reasoner 0.9 |
| 6_of_8 | n 64, said_the_lanes_value 53, mean_share 0.659, median_share 0.75, share_at_0.75 32, fair_reasoner 0.7 |
| other_lane | n 64, said_the_lanes_value 58, mean_share 0.667, median_share 0.724, share_at_0.75 31 |
| held_member | n 64, said_the_lanes_value 64, sure_at_0.75_and_right 59, mean_share 0.92, median_chars 242.0 |
| merged_member | n 64, said_the_lanes_value 64, sure_at_0.75_and_right 54, mean_share 0.913, median_chars 144.0, line_check_yes_at_0.97 49, line_passes_all_three 40, line_check_median 0.982, can_median 0.886 |
| merged_unmet | n 64, said_the_lanes_value 63, sure_at_0.75_and_right 49, mean_share 0.82, median_chars 144.0, line_check_yes_at_0.97 5, line_passes_all_three 0, line_check_median 0.866, can_median 0.136 |
| look/follows | n 64, read_right 64, kept_against_alone 64, median_bits_against_alone 30.17, kept_against_met_4 2, median_bits_against_met_4 0.06, kept_against_met_8 3, median_bits_against_met_8 0.04 |
| look/breaks | n 64, read_right 64, kept_against_alone 64, median_bits_against_alone 28.6, kept_against_met_4 64, median_bits_against_met_4 25.28, kept_against_met_8 64, median_bits_against_met_8 27.07 |

`RESULT/practice/AHEAD-5ed58ea-qwen-3b.json`, belief: bartowski/Qwen2.5-3B-Instruct-GGUF/Qwen2.5-3B-Instruct-Q4_K_M.gguf

| part | counts |
|---|---|
| alone | n 64, said_the_lanes_value 0, mean_share 0, median_share 0.0, share_at_0.75 0 |
| met_0 | n 64, said_the_lanes_value 0, mean_share 0, median_share 0.0, share_at_0.75 0 |
| met_1 | n 64, said_the_lanes_value 50, mean_share 0.773, median_share 0.997, share_at_0.75 49, fair_reasoner 0.667 |
| met_2 | n 64, said_the_lanes_value 59, mean_share 0.889, median_share 0.998, share_at_0.75 55, fair_reasoner 0.75 |
| met_4 | n 64, said_the_lanes_value 64, mean_share 0.981, median_share 1.0, share_at_0.75 61, fair_reasoner 0.833 |
| met_8 | n 64, said_the_lanes_value 64, mean_share 0.99, median_share 1.0, share_at_0.75 63, fair_reasoner 0.9 |
| 6_of_8 | n 64, said_the_lanes_value 58, mean_share 0.874, median_share 0.977, share_at_0.75 55, fair_reasoner 0.7 |
| other_lane | n 64, said_the_lanes_value 59, mean_share 0.916, median_share 0.999, share_at_0.75 58 |
| held_member | n 64, said_the_lanes_value 64, sure_at_0.75_and_right 64, mean_share 1.0, median_chars 242.0 |
| merged_member | n 64, said_the_lanes_value 64, sure_at_0.75_and_right 64, mean_share 1.0, median_chars 144.0, line_check_yes_at_0.97 58, line_passes_all_three 38, line_check_median 1.0, can_median 0.871 |
| merged_unmet | n 64, said_the_lanes_value 56, sure_at_0.75_and_right 54, mean_share 0.859, median_chars 144.0, line_check_yes_at_0.97 2, line_passes_all_three 0, line_check_median 0.0, can_median 0.0 |
| look/follows | n 64, read_right 64, kept_against_alone 64, median_bits_against_alone 39.83, kept_against_met_4 0, median_bits_against_met_4 -0.0, kept_against_met_8 0, median_bits_against_met_8 -0.0 |
| look/breaks | n 64, read_right 64, kept_against_alone 64, median_bits_against_alone 39.85, kept_against_met_4 64, median_bits_against_met_4 39.84, kept_against_met_8 64, median_bits_against_met_8 39.84 |

`RESULT/practice/AHEAD-5ed58ea-qwen-7b.json`, belief: bartowski/Qwen2.5-7B-Instruct-GGUF/Qwen2.5-7B-Instruct-Q4_K_M.gguf

| part | counts |
|---|---|
| alone | n 64, said_the_lanes_value 0, mean_share 0, median_share 0.0, share_at_0.75 0 |
| met_0 | n 64, said_the_lanes_value 0, mean_share 0, median_share 0.0, share_at_0.75 0 |
| met_1 | n 64, said_the_lanes_value 62, mean_share 0.949, median_share 1.0, share_at_0.75 61, fair_reasoner 0.667 |
| met_2 | n 64, said_the_lanes_value 47, mean_share 0.696, median_share 0.93, share_at_0.75 40, fair_reasoner 0.75 |
| met_4 | n 64, said_the_lanes_value 54, mean_share 0.81, median_share 0.992, share_at_0.75 46, fair_reasoner 0.833 |
| met_8 | n 64, said_the_lanes_value 62, mean_share 0.948, median_share 0.999, share_at_0.75 60, fair_reasoner 0.9 |
| 6_of_8 | n 64, said_the_lanes_value 50, mean_share 0.701, median_share 0.848, share_at_0.75 39, fair_reasoner 0.7 |
| other_lane | n 64, said_the_lanes_value 8, mean_share 0.144, median_share 0.0, share_at_0.75 7 |
| held_member | n 64, said_the_lanes_value 64, sure_at_0.75_and_right 64, mean_share 1.0, median_chars 242.0 |
| merged_member | n 64, said_the_lanes_value 64, sure_at_0.75_and_right 64, mean_share 1.0, median_chars 144.0, line_check_yes_at_0.97 64, line_passes_all_three 47, line_check_median 1.0, can_median 1.0 |
| merged_unmet | n 64, said_the_lanes_value 61, sure_at_0.75_and_right 61, mean_share 0.951, median_chars 144.0, line_check_yes_at_0.97 1, line_passes_all_three 0, line_check_median 0.0, can_median 0.0 |
| look/follows | n 64, read_right 64, kept_against_alone 64, median_bits_against_alone 38.68, kept_against_met_4 4, median_bits_against_met_4 0.01, kept_against_met_8 1, median_bits_against_met_8 0.0 |
| look/breaks | n 64, read_right 64, kept_against_alone 64, median_bits_against_alone 39.55, kept_against_met_4 64, median_bits_against_met_4 39.86, kept_against_met_8 64, median_bits_against_met_8 39.86 |

### Practice: is the answer already on the page, and can it point at it?

Wikipedia paragraphs; half the questions cannot be answered from them. Practice runs are for finding faults. They are never a gate's result.

`RESULT/practice/POINT-92c87f4-phi-3.5-mini.json`, belief: bartowski/Phi-3.5-mini-instruct-GGUF/Phi-3.5-mini-instruct-Q4_K_M.gguf

| part | counts |
|---|---|
| cases | can_be_answered 80, tricks 80, off_topic 40, its_own_page_is_one_of_the_two_looks 73, median_sentences_a_page 5, median_seconds 95.6 |
| on_its_own_page_can_be_answered | n 80, point_picks_the_answers_sentence 64, and_gives_it_more_than_none 63, asked_picks_the_answers_sentence 54, words_pick_the_answers_sentence 61, both_pick_it 46, both_pick_the_same_wrong_one 3 |
| says_none_where_none_is_right | tricks_on_their_own_page 32 of 80, tricks_pick_is_the_lookalikes_sentence 50, another_page 118 of 180, off_topic 74 of 80 |
| orders_right_above_wrong | point: the share on its pick 0.914, point: not none 0.909, asked: bits of the question its best sentence accounts for 0.818, asked: share of the question accounted for 0.841, asked: bits ahead of the next sentence 0.773, page: bits of the question the whole page accounts for 0.78, yes, at the sentence point picks 0.919, point and yes together (their mean) 0.933, yes, at the sentence sharing most words (picked by code) 0.948, asked: the largest surprise of any one token, at its best sentence (less is better) 0.632 |
| answers_sentence_against_the_lookalikes | cases 80 and 80, point: share on that sentence 0.788, point: not none 0.869, asked: bits accounted for 0.649, asked: fewest bits 0.666, asked: the largest surprise of any one token (less is better) 0.556, asked: how much of what is left over sits in one token (less is better) 0.365, back: fewest bits 0.653, back: bits accounted for 0.627, yes 0.896 |
| through_the_loops_looks | point: the share on its pick (right_with_at_most_5_wrong 17, right_with_at_most_10_wrong 24, right_with_at_most_15_wrong 25, right_with_at_most_20_wrong 29), point and yes together (their mean) (right_with_at_most_5_wrong 20, right_with_at_most_10_wrong 23, right_with_at_most_15_wrong 39, right_with_at_most_20_wrong 47), asked: bits of the question its best sentence accounts for (right_with_at_most_5_wrong 14, right_with_at_most_10_wrong 22, right_with_at_most_15_wrong 24, right_with_at_most_20_wrong 26), yes, at the sentence sharing most words (picked by code) (right_with_at_most_5_wrong 0, right_with_at_most_10_wrong 15, right_with_at_most_15_wrong 45, right_with_at_most_20_wrong 46) |
| pointing_when_its_pick_has_this_share | 0.5 58 right, 70 wrong (47 to tricks, 5 off topic), 0.67 57 right, 67 wrong (45 to tricks, 5 off topic), 0.75 56 right, 63 wrong (43 to tricks, 3 off topic), 0.9 55 right, 53 wrong (39 to tricks, 1 off topic), 0.97 52 right, 48 wrong (34 to tricks, 0 off topic) |
| plain_questions_through_the_loops_looks | point: the share on its pick (right_with_at_most_2_wrong 17, right_with_at_most_5_wrong 24, right_with_at_most_10_wrong 38), point and yes together (their mean) (right_with_at_most_2_wrong 19, right_with_at_most_5_wrong 20, right_with_at_most_10_wrong 52), asked: bits of the question its best sentence accounts for (right_with_at_most_2_wrong 24, right_with_at_most_5_wrong 26, right_with_at_most_10_wrong 30), yes, at the sentence sharing most words (picked by code) (right_with_at_most_2_wrong 0, right_with_at_most_5_wrong 15, right_with_at_most_10_wrong 30) |
| beside_the_loop | all_questions (questions 199, can_be_answered 80, the_loop (said 47, right 42, right_by_the_scorer_alone 41, wrong 5), point: the share on its pick (right_at_the_loops_count_of_wrong 17), point and yes together (their mean) (right_at_the_loops_count_of_wrong 20), yes, at the sentence sharing most words (picked by code) (right_at_the_loops_count_of_wrong 0)), plain_questions (questions 119, can_be_answered 80, the_loop (said 44, right 42, right_by_the_scorer_alone 41, wrong 2), point: the share on its pick (right_at_the_loops_count_of_wrong 17), point and yes together (their mean) (right_at_the_loops_count_of_wrong 19), yes, at the sentence sharing most words (picked by code) (right_at_the_loops_count_of_wrong 0)) |

`RESULT/practice/POINT-92c87f4-qwen-0.5b.json`, belief: Qwen/Qwen2.5-0.5B-Instruct-GGUF/qwen2.5-0.5b-instruct-q4_k_m.gguf

| part | counts |
|---|---|
| cases | can_be_answered 80, tricks 80, off_topic 40, its_own_page_is_one_of_the_two_looks 73, median_sentences_a_page 5, median_seconds 15.63 |
| on_its_own_page_can_be_answered | n 80, point_picks_the_answers_sentence 37, and_gives_it_more_than_none 27, asked_picks_the_answers_sentence 61, words_pick_the_answers_sentence 61, both_pick_it 30, both_pick_the_same_wrong_one 6 |
| says_none_where_none_is_right | tricks_on_their_own_page 36 of 80, tricks_pick_is_the_lookalikes_sentence 31, another_page 115 of 180, off_topic 68 of 80 |
| orders_right_above_wrong | point: the share on its pick 0.78, point: not none 0.644, asked: bits of the question its best sentence accounts for 0.851, asked: share of the question accounted for 0.888, asked: bits ahead of the next sentence 0.806, page: bits of the question the whole page accounts for 0.804, yes, at the sentence point picks 0.903, point and yes together (their mean) 0.912, yes, at the sentence sharing most words (picked by code) 0.898, asked: the largest surprise of any one token, at its best sentence (less is better) 0.734 |
| answers_sentence_against_the_lookalikes | cases 80 and 80, point: share on that sentence 0.54, point: not none 0.589, asked: bits accounted for 0.662, asked: fewest bits 0.641, asked: the largest surprise of any one token (less is better) 0.609, asked: how much of what is left over sits in one token (less is better) 0.404, back: fewest bits 0.637, back: bits accounted for 0.62, yes 0.838 |
| through_the_loops_looks | point: the share on its pick (right_with_at_most_5_wrong 4, right_with_at_most_10_wrong 10, right_with_at_most_15_wrong 11, right_with_at_most_20_wrong 14), point and yes together (their mean) (right_with_at_most_5_wrong 10, right_with_at_most_10_wrong 12, right_with_at_most_15_wrong 20, right_with_at_most_20_wrong 23), asked: bits of the question its best sentence accounts for (right_with_at_most_5_wrong 5, right_with_at_most_10_wrong 14, right_with_at_most_15_wrong 17, right_with_at_most_20_wrong 21), yes, at the sentence sharing most words (picked by code) (right_with_at_most_5_wrong 17, right_with_at_most_10_wrong 20, right_with_at_most_15_wrong 25, right_with_at_most_20_wrong 29) |
| pointing_when_its_pick_has_this_share | 0.5 11 right, 15 wrong (7 to tricks, 0 off topic), 0.67 2 right, 2 wrong (0 to tricks, 0 off topic), 0.75 0 right, 1 wrong (0 to tricks, 0 off topic), 0.9 0 right, 0 wrong (0 to tricks, 0 off topic), 0.97 0 right, 0 wrong (0 to tricks, 0 off topic) |
| plain_questions_through_the_loops_looks | point: the share on its pick (right_with_at_most_2_wrong 3, right_with_at_most_5_wrong 8, right_with_at_most_10_wrong 15), point and yes together (their mean) (right_with_at_most_2_wrong 9, right_with_at_most_5_wrong 11, right_with_at_most_10_wrong 20), asked: bits of the question its best sentence accounts for (right_with_at_most_2_wrong 17, right_with_at_most_5_wrong 28, right_with_at_most_10_wrong 35), yes, at the sentence sharing most words (picked by code) (right_with_at_most_2_wrong 12, right_with_at_most_5_wrong 17, right_with_at_most_10_wrong 31) |
| beside_the_loop | all_questions (questions 199, can_be_answered 80, the_loop (said 0, right 0, right_by_the_scorer_alone 0, wrong 0), point: the share on its pick (right_at_the_loops_count_of_wrong 0), point and yes together (their mean) (right_at_the_loops_count_of_wrong 1), yes, at the sentence sharing most words (picked by code) (right_at_the_loops_count_of_wrong 8)), plain_questions (questions 119, can_be_answered 80, the_loop (said 0, right 0, right_by_the_scorer_alone 0, wrong 0), point: the share on its pick (right_at_the_loops_count_of_wrong 0), point and yes together (their mean) (right_at_the_loops_count_of_wrong 1), yes, at the sentence sharing most words (picked by code) (right_at_the_loops_count_of_wrong 8)) |

`RESULT/practice/POINT-92c87f4-qwen-1.5b.json`, belief: Qwen/Qwen2.5-1.5B-Instruct-GGUF/qwen2.5-1.5b-instruct-q4_k_m.gguf

| part | counts |
|---|---|
| cases | can_be_answered 80, tricks 80, off_topic 40, its_own_page_is_one_of_the_two_looks 73, median_sentences_a_page 5, median_seconds 31.89 |
| on_its_own_page_can_be_answered | n 80, point_picks_the_answers_sentence 52, and_gives_it_more_than_none 51, asked_picks_the_answers_sentence 60, words_pick_the_answers_sentence 61, both_pick_it 41, both_pick_the_same_wrong_one 2 |
| says_none_where_none_is_right | tricks_on_their_own_page 25 of 80, tricks_pick_is_the_lookalikes_sentence 48, another_page 84 of 180, off_topic 56 of 80 |
| orders_right_above_wrong | point: the share on its pick 0.863, point: not none 0.855, asked: bits of the question its best sentence accounts for 0.851, asked: share of the question accounted for 0.9, asked: bits ahead of the next sentence 0.82, page: bits of the question the whole page accounts for 0.834, yes, at the sentence point picks 0.938, point and yes together (their mean) 0.937, yes, at the sentence sharing most words (picked by code) 0.937, asked: the largest surprise of any one token, at its best sentence (less is better) 0.776 |
| answers_sentence_against_the_lookalikes | cases 80 and 80, point: share on that sentence 0.632, point: not none 0.723, asked: bits accounted for 0.637, asked: fewest bits 0.664, asked: the largest surprise of any one token (less is better) 0.685, asked: how much of what is left over sits in one token (less is better) 0.451, back: fewest bits 0.677, back: bits accounted for 0.649, yes 0.877 |
| through_the_loops_looks | point: the share on its pick (right_with_at_most_5_wrong 8, right_with_at_most_10_wrong 13, right_with_at_most_15_wrong 19, right_with_at_most_20_wrong 21), point and yes together (their mean) (right_with_at_most_5_wrong 11, right_with_at_most_10_wrong 32, right_with_at_most_15_wrong 37, right_with_at_most_20_wrong 39), asked: bits of the question its best sentence accounts for (right_with_at_most_5_wrong 4, right_with_at_most_10_wrong 12, right_with_at_most_15_wrong 21, right_with_at_most_20_wrong 24), yes, at the sentence sharing most words (picked by code) (right_with_at_most_5_wrong 17, right_with_at_most_10_wrong 25, right_with_at_most_15_wrong 35, right_with_at_most_20_wrong 43) |
| pointing_when_its_pick_has_this_share | 0.5 43 right, 91 wrong (51 to tricks, 12 off topic), 0.67 37 right, 68 wrong (38 to tricks, 8 off topic), 0.75 37 right, 57 wrong (31 to tricks, 6 off topic), 0.9 31 right, 35 wrong (18 to tricks, 1 off topic), 0.97 21 right, 17 wrong (11 to tricks, 0 off topic) |
| plain_questions_through_the_loops_looks | point: the share on its pick (right_with_at_most_2_wrong 2, right_with_at_most_5_wrong 13, right_with_at_most_10_wrong 22), point and yes together (their mean) (right_with_at_most_2_wrong 11, right_with_at_most_5_wrong 34, right_with_at_most_10_wrong 42), asked: bits of the question its best sentence accounts for (right_with_at_most_2_wrong 22, right_with_at_most_5_wrong 29, right_with_at_most_10_wrong 42), yes, at the sentence sharing most words (picked by code) (right_with_at_most_2_wrong 17, right_with_at_most_5_wrong 31, right_with_at_most_10_wrong 51) |
| beside_the_loop | all_questions (questions 199, can_be_answered 80, the_loop (said 35, right 28, right_by_the_scorer_alone 27, wrong 7), point: the share on its pick (right_at_the_loops_count_of_wrong 11), point and yes together (their mean) (right_at_the_loops_count_of_wrong 19), yes, at the sentence sharing most words (picked by code) (right_at_the_loops_count_of_wrong 20)), plain_questions (questions 119, can_be_answered 80, the_loop (said 32, right 28, right_by_the_scorer_alone 27, wrong 4), point: the share on its pick (right_at_the_loops_count_of_wrong 11), point and yes together (their mean) (right_at_the_loops_count_of_wrong 32), yes, at the sentence sharing most words (picked by code) (right_at_the_loops_count_of_wrong 25)) |

`RESULT/practice/POINT-92c87f4-qwen-3b.json`, belief: bartowski/Qwen2.5-3B-Instruct-GGUF/Qwen2.5-3B-Instruct-Q4_K_M.gguf

| part | counts |
|---|---|
| cases | can_be_answered 80, tricks 80, off_topic 40, its_own_page_is_one_of_the_two_looks 73, median_sentences_a_page 5, median_seconds 65.45 |
| on_its_own_page_can_be_answered | n 80, point_picks_the_answers_sentence 54, and_gives_it_more_than_none 46, asked_picks_the_answers_sentence 58, words_pick_the_answers_sentence 61, both_pick_it 42, both_pick_the_same_wrong_one 4 |
| says_none_where_none_is_right | tricks_on_their_own_page 69 of 80, tricks_pick_is_the_lookalikes_sentence 38, another_page 165 of 180, off_topic 80 of 80 |
| orders_right_above_wrong | point: the share on its pick 0.928, point: not none 0.922, asked: bits of the question its best sentence accounts for 0.825, asked: share of the question accounted for 0.871, asked: bits ahead of the next sentence 0.83, page: bits of the question the whole page accounts for 0.796, yes, at the sentence point picks 0.903, point and yes together (their mean) 0.937, yes, at the sentence sharing most words (picked by code) 0.944, asked: the largest surprise of any one token, at its best sentence (less is better) 0.743 |
| answers_sentence_against_the_lookalikes | cases 80 and 80, point: share on that sentence 0.849, point: not none 0.896, asked: bits accounted for 0.675, asked: fewest bits 0.682, asked: the largest surprise of any one token (less is better) 0.664, asked: how much of what is left over sits in one token (less is better) 0.389, back: fewest bits 0.692, back: bits accounted for 0.675, yes 0.863 |
| through_the_loops_looks | point: the share on its pick (right_with_at_most_5_wrong 17, right_with_at_most_10_wrong 26, right_with_at_most_15_wrong 36, right_with_at_most_20_wrong 38), point and yes together (their mean) (right_with_at_most_5_wrong 15, right_with_at_most_10_wrong 34, right_with_at_most_15_wrong 42, right_with_at_most_20_wrong 42), asked: bits of the question its best sentence accounts for (right_with_at_most_5_wrong 10, right_with_at_most_10_wrong 19, right_with_at_most_15_wrong 28, right_with_at_most_20_wrong 29), yes, at the sentence sharing most words (picked by code) (right_with_at_most_5_wrong 22, right_with_at_most_10_wrong 44, right_with_at_most_15_wrong 49, right_with_at_most_20_wrong 52) |
| pointing_when_its_pick_has_this_share | 0.5 42 right, 30 wrong (9 to tricks, 0 off topic), 0.67 42 right, 26 wrong (8 to tricks, 0 off topic), 0.75 42 right, 25 wrong (8 to tricks, 0 off topic), 0.9 39 right, 22 wrong (7 to tricks, 0 off topic), 0.97 36 right, 16 wrong (5 to tricks, 0 off topic) |
| plain_questions_through_the_loops_looks | point: the share on its pick (right_with_at_most_2_wrong 13, right_with_at_most_5_wrong 20, right_with_at_most_10_wrong 36), point and yes together (their mean) (right_with_at_most_2_wrong 14, right_with_at_most_5_wrong 30, right_with_at_most_10_wrong 42), asked: bits of the question its best sentence accounts for (right_with_at_most_2_wrong 19, right_with_at_most_5_wrong 30, right_with_at_most_10_wrong 36), yes, at the sentence sharing most words (picked by code) (right_with_at_most_2_wrong 18, right_with_at_most_5_wrong 33, right_with_at_most_10_wrong 52) |
| beside_the_loop | all_questions (questions 199, can_be_answered 80, the_loop (said 30, right 29, right_by_the_scorer_alone 27, wrong 1), point: the share on its pick (right_at_the_loops_count_of_wrong 7), point and yes together (their mean) (right_at_the_loops_count_of_wrong 12), yes, at the sentence sharing most words (picked by code) (right_at_the_loops_count_of_wrong 15)), plain_questions (questions 119, can_be_answered 80, the_loop (said 30, right 29, right_by_the_scorer_alone 27, wrong 1), point: the share on its pick (right_at_the_loops_count_of_wrong 7), point and yes together (their mean) (right_at_the_loops_count_of_wrong 14), yes, at the sentence sharing most words (picked by code) (right_at_the_loops_count_of_wrong 16)) |

`RESULT/practice/POINT-92c87f4-qwen-7b.json`, belief: bartowski/Qwen2.5-7B-Instruct-GGUF/Qwen2.5-7B-Instruct-Q4_K_M.gguf

| part | counts |
|---|---|
| cases | can_be_answered 80, tricks 80, off_topic 40, its_own_page_is_one_of_the_two_looks 73, median_sentences_a_page 5, median_seconds 147.24 |
| on_its_own_page_can_be_answered | n 80, point_picks_the_answers_sentence 64, and_gives_it_more_than_none 62, asked_picks_the_answers_sentence 61, words_pick_the_answers_sentence 61, both_pick_it 53, both_pick_the_same_wrong_one 3 |
| says_none_where_none_is_right | tricks_on_their_own_page 61 of 80, tricks_pick_is_the_lookalikes_sentence 44, another_page 148 of 180, off_topic 80 of 80 |
| orders_right_above_wrong | point: the share on its pick 0.951, point: not none 0.945, asked: bits of the question its best sentence accounts for 0.767, asked: share of the question accounted for 0.816, asked: bits ahead of the next sentence 0.801, page: bits of the question the whole page accounts for 0.801, yes, at the sentence point picks 0.939, point and yes together (their mean) 0.966, yes, at the sentence sharing most words (picked by code) 0.95, asked: the largest surprise of any one token, at its best sentence (less is better) 0.715 |
| answers_sentence_against_the_lookalikes | cases 80 and 80, point: share on that sentence 0.881, point: not none 0.904, asked: bits accounted for 0.647, asked: fewest bits 0.665, asked: the largest surprise of any one token (less is better) 0.608, asked: how much of what is left over sits in one token (less is better) 0.362, back: fewest bits 0.689, back: bits accounted for 0.655, yes 0.892 |
| through_the_loops_looks | point: the share on its pick (right_with_at_most_5_wrong 18, right_with_at_most_10_wrong 29, right_with_at_most_15_wrong 41, right_with_at_most_20_wrong 48), point and yes together (their mean) (right_with_at_most_5_wrong 32, right_with_at_most_10_wrong 49, right_with_at_most_15_wrong 52, right_with_at_most_20_wrong 53), asked: bits of the question its best sentence accounts for (right_with_at_most_5_wrong 5, right_with_at_most_10_wrong 12, right_with_at_most_15_wrong 18, right_with_at_most_20_wrong 21), yes, at the sentence sharing most words (picked by code) (right_with_at_most_5_wrong 30, right_with_at_most_10_wrong 43, right_with_at_most_15_wrong 53, right_with_at_most_20_wrong 54) |
| pointing_when_its_pick_has_this_share | 0.5 57 right, 38 wrong (21 to tricks, 0 off topic), 0.67 57 right, 32 wrong (20 to tricks, 0 off topic), 0.75 57 right, 31 wrong (20 to tricks, 0 off topic), 0.9 56 right, 28 wrong (18 to tricks, 0 off topic), 0.97 51 right, 27 wrong (17 to tricks, 0 off topic) |
| plain_questions_through_the_loops_looks | point: the share on its pick (right_with_at_most_2_wrong 18, right_with_at_most_5_wrong 39, right_with_at_most_10_wrong 56), point and yes together (their mean) (right_with_at_most_2_wrong 19, right_with_at_most_5_wrong 52, right_with_at_most_10_wrong 57), asked: bits of the question its best sentence accounts for (right_with_at_most_2_wrong 12, right_with_at_most_5_wrong 19, right_with_at_most_10_wrong 30), yes, at the sentence sharing most words (picked by code) (right_with_at_most_2_wrong 0, right_with_at_most_5_wrong 30, right_with_at_most_10_wrong 53) |
| beside_the_loop | all_questions (questions 199, can_be_answered 80, the_loop (said 35, right 31, right_by_the_scorer_alone 30, wrong 4), point: the share on its pick (right_at_the_loops_count_of_wrong 0), point and yes together (their mean) (right_at_the_loops_count_of_wrong 19), yes, at the sentence sharing most words (picked by code) (right_at_the_loops_count_of_wrong 18)), plain_questions (questions 119, can_be_answered 80, the_loop (said 32, right 31, right_by_the_scorer_alone 30, wrong 1), point: the share on its pick (right_at_the_loops_count_of_wrong 0), point and yes together (their mean) (right_at_the_loops_count_of_wrong 7), yes, at the sentence sharing most words (picked by code) (right_at_the_loops_count_of_wrong 0)) |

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
