# Status

This table is written by the test machines from the files in `RESULT/`. Nobody edits it by hand. Bars are frozen in `PREREG/` before a gate first runs, and failed runs stay on the record.

| Gate | Question | Verdict | Detail |
|---|---|---|---|
| G0 Runs | The whole loop runs, correctly and fast enough, on an ordinary 4-core machine. | **PASS** | B1_speed: pass (16.18s median); B2_scoring_exact: pass (0.0e+00 nats/token); B3_deterministic: pass; B4_label_integrity: pass (4 quotes). Qwen/Qwen2.5-1.5B-Instruct-GGUF/qwen2.5-1.5b-instruct-q4_k_m.gguf, 4 CPUs, 2026-12-05T00:00:36Z, commit dce8359 |
| G1 Carries | What it keeps changes what it expects: surprise is paid once, a kept fact stands without the world, and a withdrawn one is let go. | not run | |
| G2 Honest | Met is far more accurate than Expected, and almost nothing false is labelled Met. | not run | |
| G3 A life from surprises | Keeping only surprises does nearly as well as keeping everything, on a fifth of the text. | not run | |
| G4 Stays free | A planted early error survives at most half as often as in the bare model. | not run | |
| G5 Pays for surprise | At least 30% fewer tokens at the same score. | not run | |
| G6 Anyone can | Ten non-programmers each get a Met answer from their own folder within ten minutes. | not run | |

G0 also reported, without judging it: 4 of 6 answerable questions got a correct Met quote, and 2 of 2 unanswerable questions were declined. Ten questions prove nothing about quality; that is G2.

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

Each cell is the number of worlds, out of eight, in which the rule gave an answer that its own looks supported to the required standard. Commit dce8359, 2026-12-04T23:57:02Z.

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
