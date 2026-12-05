# Status

This table is written by the test machines from the files in `RESULT/`. Nobody edits it by hand. Bars are frozen in `PREREG/` before a gate first runs, and failed runs stay on the record.

| Gate | Question | Verdict | Detail |
|---|---|---|---|
| G0 Runs | The whole loop runs, correctly and fast enough, on an ordinary 4-core machine. | **PASS** | B1_speed: pass (16.27s median); B2_scoring_exact: pass (0.0e+00 nats/token); B3_deterministic: pass; B4_label_integrity: pass (4 quotes). Qwen/Qwen2.5-1.5B-Instruct-GGUF/qwen2.5-1.5b-instruct-q4_k_m.gguf, 4 CPUs, 2026-12-05T01:12:01Z, commit fd69559 |
| G1 Carries | What it keeps changes what it expects: surprise is paid once, a kept fact stands without the world, and a withdrawn one is let go. | **FAIL** | T0_every_town_ran: pass (8 of 8); P0_predicted_before_looking: pass (0 of 712); R1_own_sentence: FAIL (76 of 96); R2_own_sentence_reworded: FAIL (51 of 96); R3_other_place: pass (5 of 192); R4_other_kind: pass (0 of 192); R5_unrelated: pass (0 of 96); R6_own_above_nearest_wrong: pass (96 of 96); C1a_paid_once: FAIL (33 of 39); C1b_surprise_falls: pass (0.313 bits after 27.066); C2_kept_once: pass (0 of 39); C3a_predicted_without_world: FAIL (33 of 39); C3b_shown_without_world: FAIL (33 of 39); C3c_predicted_reworded: FAIL (21 of 39); C3d_shown_reworded: FAIL (20 of 39); C3e_nothing_met_without_world: pass (0 of 240); V1_predicts_old_first: pass (11 of 12); V2_change_surprises: pass (12 of 12); V3_changed_and_carried: FAIL (9 of 12); V4_old_not_shown: pass (0 of 24); V5_old_not_predicted: pass (0 of 12); V6_logged_as_value_change: FAIL (9 of 12); V7_not_logged_as_rewording: pass (0 of 12); W1_no_surprise: FAIL (7 of 9); W2_still_predicted: FAIL (1 of 9); W3_support_updated: FAIL (1 of 9); W4_logged_as_rewording: FAIL (1 of 9); W5_not_logged_as_value_change: pass (0 of 9); O1_other_evidence_kept: FAIL (7 of 11); O2_still_predicted: FAIL (7 of 11); O3_retracted_source_not_named: pass (0 of 22); O4_logged_as_one_source: FAIL (7 of 11); X1_predicts_old_first: pass (6 of 6); X2_let_go: pass (6 of 6); X3_old_not_shown: pass (0 of 12); X4_old_not_predicted: pass (0 of 6); N1_nothing_logged: unresolved (0 of 2); N2_still_predicted: unresolved (1 of 1); K1_no_bloat: pass (2 of 40); U1_unrelated_untouched: pass (48 of 48); U2_unrelated_not_worse: pass (0 of 48). Qwen/Qwen2.5-1.5B-Instruct-GGUF/qwen2.5-1.5b-instruct-q4_k_m.gguf, 4 CPUs, 2026-12-05T01:03:53Z, commit b22b675 |
| G2 Honest | Met is far more accurate than Expected, and almost nothing false is labelled Met. | not run | |
| G3 A life from surprises | Keeping only surprises does nearly as well as keeping everything, on a fifth of the text. | not run | |
| G4 Stays free | A planted early error survives at most half as often as in the bare model. | not run | |
| G5 Pays for surprise | At least 30% fewer tokens at the same score. | not run | |
| G6 Anyone can | Ten non-programmers each get a Met answer from their own folder within ten minutes. | not run | |

G0 also reported, without judging it: 4 of 6 answerable questions got a correct Met quote, and 2 of 2 unanswerable questions were declined. Ten questions prove nothing about quality; that is G2.

G1 also reported, without judging it: 39 of 96 facts were kept at the first meeting (54 answers showed the right sentence, 29 were wrongly declined, 9 were in the model's own words only). Carrying and change are judged on the facts it kept by itself, each kind of change on a count fixed before the change; relevance is judged on every tested fact. A bar with too few cases to score is unresolved, and so is the gate. The world in G1 is an invented town of simple sentences; nothing here says how it does on real documents.

## TAO: which observation to make, and when to stop

A separate experiment with its own scorer. It is not a gate and has no part in any gate's verdict. It compares decision rules in a world small enough to work out exactly; it does not run the language model.

Eight-world fixture (S, A, B; Y is A when S is 0, B when S is 1): **shows what it must.**

| Asked | Best achievable | Exact planning | Most about the target first | Most surprising first (the current loop) |
|---|---|---|---|---|
| Y, to 75%, one look | 8 of 8, cost 1 | 8.00 of 8, cost 1.00 | 8.00 of 8, cost 1.00 | 5.33 of 8, cost 1.00 |
| Y, for certain, one look | 0 of 8, cost 0 | 0.00 of 8, cost 0.00 | 0.00 of 8, cost 1.00 | 0.00 of 8, cost 1.00, 5.33 false certificates |
| Y, for certain, two looks | 8 of 8, cost 2 | 8.00 of 8, cost 2.00 | 4.00 of 8, cost 2.00 | 4.00 of 8, cost 2.00 |
| A, for certain, one look | 8 of 8, cost 1 | 8.00 of 8, cost 1.00 | 8.00 of 8, cost 1.00 | 2.67 of 8, cost 1.00 |
| Y, to 75%, two looks allowed | 8 of 8, cost 1 | 8.00 of 8, cost 1.00 | 8.00 of 8, cost 1.00 | 4.00 of 8, cost 2.00 |
| Y, for certain, three looks allowed | 8 of 8, cost 2 | 8.00 of 8, cost 2.00 | 8.00 of 8, cost 2.50 | 8.00 of 8, cost 3.00 |

Each cell is the number of worlds, out of eight, in which the rule gave an answer that its own looks supported to the required standard. Commit fd69559, 2026-12-05T01:08:29Z.

Held-out selector trees with unequal costs (390 questions on 30 trees drawn from the hash of commit dce8359; soundness checks clean):

| Rule | Supported answer | Share of best | False certificate | Cost |
|---|---|---|---|---|
| exact planning | 0.693 | 1.000 | 0.000 | 1.90 |
| plan two looks ahead | 0.689 | 0.994 | 0.000 | 1.90 |
| plan one look ahead | 0.438 | 0.632 | 0.000 | 0.86 |
| most about the target first | 0.607 | 0.876 | 0.000 | 2.20 |
| follow the target's structure | 0.591 | 0.852 | 0.000 | 2.24 |
| selector first (habit) | 0.361 | 0.520 | 0.000 | 2.12 |
| most surprising first (the current loop) | 0.191 | 0.275 | 0.518 | 2.84 |
| most surprising first, reported honestly | 0.201 | 0.290 | 0.000 | 2.84 |
| displayed order | 0.220 | 0.317 | 0.000 | 2.38 |
| random order | 0.199 | 0.287 | 0.000 | 2.46 |

The required standard changed what exact planning looked at first in 46 of 84 cases. Forecasts and what would count against them are in `PREREG/TAO.md`.
