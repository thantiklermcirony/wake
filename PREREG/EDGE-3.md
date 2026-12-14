# PREREG — The edge and the size of the reader: does a larger reader, asked the one question, know where the page is silent? (a pilot; practice)

Written 14 December 2026, after EDGE-1 and EDGE-2 and before this code. Practice. Nothing `wake ask` runs is changed.

## Why

[EDGE-2](EDGE-2.md) ended on its rule: the signs do not add up to more than the one question, and the next door is the size.

[ROLES-2](ROLES-2.md) found that no reader from 1.5B to 7B uses the edge when the edge is one of the numbers it may point at. It never asked a larger reader for the edge by itself. [EDGE-1](EDGE-1.md) did ask, of the 1.5B model only: it said so for 100 of the 150 questions the page does not answer and kept 100 of its 110 right pointings.

## What is tried

**The same 300 questions as EDGE-1**, by id and in its order ([RESULT/practice/EDGE-62e0693_rows.jsonl](../RESULT/practice/EDGE-62e0693_rows.jsonl)), with their paragraphs taken from SQuAD 2.0 by id. No new article is spent.

**Two larger readers**: the 3B and the 7B, the builds Wake has used before (`bartowski/Qwen2.5-3B-Instruct-GGUF` and `bartowski/Qwen2.5-7B-Instruct-GGUF`, q4_k_m).

**Two acts for each question**, as [gates/edge.py](../gates/edge.py) wrote them for EDGE-1: the plain pointing, and the asked edge. Three ways are read from them: the plain pointing, the asked edge, the line at 0.8. The 1.5B model's numbers are EDGE-1's.

## What is counted

As in EDGE-1, for each reader: of the 150 questions the page does not answer, how often it says so; of the 150 it answers, how often it ends at a right span; right acts of 300. Of its own right pointings, how many the asked edge keeps. Seconds a question. Fixed denominators: a reply that cannot be read is wrong for every way.

## Forecast

| | of | forecast |
|---|---|---|
| 7B, plain pointing: says so | 150 | 50 to 85 |
| 7B, plain pointing: right span | 150 | 120 to 138 |
| 7B, asked edge: says so | 150 | 105 to 130 |
| 7B, asked edge: right span | 150 | 108 to 130 |
| 7B, asked edge: right acts | 300 | 218 to 255 |
| 3B, asked edge: right acts | 300 | 200 to 235 |
| 7B: seconds a question | | 20 to 45 |

I put the chance that all three bars are met at about even.

## The bars

Read on the 7B reader with the asked edge.

- **Z1.** At least 230 right acts of 300, which is 30 more than the 1.5B model's 200.
- **Z2.** It says so for at least 110 of the 150 questions the page does not answer.
- **Z3.** It keeps at least 9 in 10 of its own right pointings.

## By the rules written beforehand

- **All three met.** The edge is mostly a matter of size. The asked edge in the 7B reader is frozen as it stands and tried on pages it has not seen. Which pages to spend is Danny's call. Wake's reader for the edge is then the larger model, at its cost in seconds.
- **Z1 or Z2 missed.** Size does not buy the edge either. Asked outright, a 7B reader still fills where the page is silent. The edge is then not something these readers have to give, by pointing, by checks or by asking, and it stays the open problem.
- **Z1 and Z2 met, Z3 missed.** It buys the edge by refusing. A blunt veto at a larger size.

## What this is not

- Not a test on new pages. These 300 questions have been counted twice already. Nothing is fitted in this run.
- Two models of one family, one run each.
- Not a gate.
