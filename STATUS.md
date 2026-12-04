# Status

This table is written by the test machines from the files in `RESULT/`. Nobody edits it by hand. Bars are frozen in `PREREG/` before a gate first runs, and failed runs stay on the record.

| Gate | Question | Verdict | Detail |
|---|---|---|---|
| G0 Runs | The whole loop runs, correctly and fast enough, on an ordinary 4-core machine. | **PASS** | B1_speed: pass (16.45s median); B2_scoring_exact: pass (0.0e+00 nats/token); B3_deterministic: pass; B4_label_integrity: pass (2 quotes). Qwen/Qwen2.5-1.5B-Instruct-GGUF/qwen2.5-1.5b-instruct-q4_k_m.gguf, 4 CPUs, 2026-12-04T22:09:16Z, commit e5f0062 |
| G1 Honest | Met is far more accurate than Expected, and almost nothing false is labelled Met. | not run | |
| G2 A life from surprises | Keeping only surprises does nearly as well as keeping everything, on a fifth of the text. | not run | |
| G3 Stays free | A planted early error survives at most half as often as in the bare model. | not run | |
| G4 Pays for surprise | At least 30% fewer tokens at the same score. | not run | |
| G5 Anyone can | Ten non-programmers each get a Met answer from their own folder within ten minutes. | not run | |

G0 also reported, without judging it: 2 of 6 answerable questions got a correct Met quote, and 2 of 2 unanswerable questions were declined. Ten questions prove nothing about quality; that is G1.
