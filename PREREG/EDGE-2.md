# PREREG — The edge as a sum of small signs: do the checks EDGE-1 already paid for add up to more than the one question? (a pilot; practice; no model is asked)

Written 14 December 2026, after EDGE-1's counts and before this code. I have read EDGE-1's counts and none of its rows. Practice. Nothing `wake ask` runs is changed.

## Why

[EDGE-1](EDGE-1.md) failed as a veto: what stays put kept 71 of 110 right pointings. Two things in its counts point at another door.

The signs do tell a right pointing from a fill on average. Renumbered, 23 of 110 right pointings moved and 56 of 92 fills. Renamed, 77 of 99 right pointings followed and 35 of 72 fills.

And where the asked edge and what stays put disagreed, on 119 questions, each was right about as often (46 and 42). They are not seeing the same thing.

A veto throws a pointing away on one bad sign. A sum weighs the signs. Wake already works this way elsewhere: a unit is a few measured signs, a weight for each, and a line.

## What is tried

No model is asked. The rows are EDGE-1's 300 (run 49253882081), which the test machine writes into `RESULT/practice` in the same run.

**Five signs** for each pointing that was not 0, all measured in EDGE-1: the share the asked edge gave to yes; the pointing's own share; whether it stayed put when renumbered; whether it followed when renamed (a half where the renaming was not applied); whether it said none when the span was taken away (a half where that was not applied).

**A unit**: a weight for each sign and a start, fitted by one fixed recipe (a logistic fit with the same penalty and the same steps every time; [gates/edge_sum.py](../gates/edge_sum.py)) to say whether a pointing is right, which is that the page answers and the span is right. A pointing is kept when the unit gives it a half or more. Where the plain pointing said 0, it stays 0.

**Ten lots.** The articles are dealt into ten lots by a fixed hash of their titles. Each lot is judged by a unit fitted on the other nine. No question is judged by a unit that saw its article.

**Two units.** The cheap one has the asked share and the pointing's share, which costs one question more than the plain pointing. The full one has all five, which costs about eight more pointings.

**Beside them**, on the same rows: the plain pointing (168 right acts), the asked edge (200), the line at 0.8 (199).

## What is counted

As in EDGE-1: right acts of 300 (saying so where the page does not answer, a right span where it does), and how many of the 110 right pointings are kept.

## Forecast

| | of | forecast |
|---|---|---|
| the cheap unit: right acts | 300 | 198 to 212 |
| the full unit: right acts | 300 | 202 to 218 |
| the full unit: right pointings kept | 110 | 92 to 104 |

The weights: the asked share the largest, then the pointing's own share; staying put and following small and above nothing; taken away near nothing. I put the chance that S1 is met at about one in four.

## The bars

- **Which unit goes forward.** The cheap one, if it is within 5 right acts of the full one: eight more pointings are not worth five questions in three hundred. Otherwise the full one. S1 and S2 are read on the unit that goes forward.
- **S1.** At least 215 right acts of 300, which is 15 more than the asked edge alone.
- **S2.** It keeps at least 95 of the 110 right pointings.

## By the rules written beforehand

- **S1 and S2 met.** The unit that goes forward is fitted once on all 300 rows, frozen as it stands, and tried on pages it has not seen. Which pages to spend is Danny's call.
- **S1 missed.** The signs do not add up to more than the one question. The edge is not in the checks. The next door is the size: the asked edge with larger readers on these same 300 questions, which spends no new article.
- **S1 met and S2 missed.** Another blunt veto. Off.

## What this is not

- Not a test on new pages. The unit is judged on the rows of the run that suggested it, in lots so that no article judges itself. A fit can still flatter itself, which is why met bars lead to a frozen run and not to a claim.
- The fitting recipe is mine and is not Wake's own unit fitter.
- Not a gate.
