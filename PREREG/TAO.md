# PREREG TAO — which observation to make, and when to stop

Frozen in the commit that adds this file. The held-out questions are drawn from the hash of that commit (`tao/heldout.py`), so they did not exist when this was written.

TAO is an experiment, not a gate. It has its own scorer (`tao/oracle.py`) and its own record (`RESULT/TAO/`). Its result is no part of any gate's verdict.

## Question

What should decide which source to look at next, and when to stop looking: how surprising a source is, how much it bears on the target, or the question as a whole (target, required standard, budget and costs)?

## What TAO is and is not

It compares decision rules in worlds of a few hidden bits, where everything can be worked out exactly. It does not run the language model. "The current loop" below is Wake's present rule put into this setting: look at whatever is most surprising in itself, use the whole budget, and report an answer as met whenever something read speaks to the question, with no notion of a required standard. That translation is mine and is written out in `tao/policies.py` (`surprise_first`, `as_the_loop_reports`).

## Setup

- A policy can learn about a world only through `tao/interface.py`. Every look is written to a trace.
- The scorer is given the question contract, the trace and the report. It shares no code with the policies. It works out what the trace supports by listing every world. Whether an answer is true is checked by the runner against the hidden world.
- Displayed names are reassigned between presentations of the same question, and every rule is run on the same worlds, presentations and budgets.

## Part 1: the eight-world fixture (not a forecast)

Three bits S, A, B, all eight worlds equally likely, each look costs 1, Y is A when S is 0 and B when S is 1. What it must show is arithmetic, listed in `tao/fixture.py` (`EXPECTED`) and checked on every run:

- Y to 75% with one look: looking at A or at B gives a supported answer in 8 of 8 worlds, reported at 75%, and right in 6 of 8.
- Y for certain with one look: all eight worlds are UNRESOLVED. Answering anyway is right in 6 of 8 and a false certificate in 8 of 8.
- Y for certain with two looks: S and then the branch it selects certifies 8 of 8. Every fixed pair certifies 4 of 8.
- A for certain with one look: looking at A certifies 8 of 8. The habit of looking at the selector first certifies 0 of 8.

If the fixture does not show these, the fixture or the scorer is wrong and nothing else in TAO may be read.

## Part 2: held-out selector trees and unequal costs (forecasts)

30 trees from the commit hash. Each has a selector tree two or three levels deep with every node a different bit, up to two bits that have nothing to do with it, priors that are fair for about half the bits, and costs of 1, 2 or 3. Each is asked about as a whole and in one part, at standards 75%, 90% and certainty, at up to three budgets, under two assignments of names. Worlds count by their probability.

One practice seed was run while the code was written (`practice-a`, 381 questions). Its numbers are given in brackets. The held-out seed has not been run.

Must hold exactly, or the run is void:

- S1. Every rule that reports honestly has no false certificates, no unwarranted abstentions, no misreported confidence and no look beyond the budget.
- S2. Exact planning reaches the best achievable share of supported answers on every question.

Forecasts:

- F1. **The current loop's rule issues false certificates.** At least 20% of all probability mass [43%].
- F2. **Looking at what is most surprising gets far fewer supported answers than planning, at more cost,** even when it reports honestly: at most 60% of the best [38%], and a higher mean cost than exact planning [2.81 against 1.85].
- F3. **Attending to the target alone is not enough.** Looking where most is learned about the target reaches at most 97% of the best [88.7%] and falls short on at least 10% of the questions where an answer was reachable.
- F4. **How far ahead the plan looks matters.** Two looks ahead reaches at least 95% of the best [99.6%]. One look ahead reaches at most 85% [65.2%].
- F5. **The required standard changes the first look.** In at least 25% of the cases where exact planning looks at both 75% and certainty, it looks at a different bit first [55 of 85].
- F6. **Habits fail.** Selector first reaches at most 75% of the best [48.6%]. Following the target's own structure reaches at most 95% [82.2%].

## What would count against the idea

- F1 and F2 failing: if looking at the most surprising thing did about as well as planning, the question would not be needed to control looking.
- F3 failing: if attending to the target alone matched planning, the required standard would not matter to what is looked at.
- F5 failing: if the standard rarely changed the first look, "when to stop" and "what to look at" would be separable, and the present loop would only need a stopping rule.

## What it cannot show

That a language model can do any of this. TAO says what the control of looking has to attend to. Whether Wake's loop can be made to do so with a real model and real files is a later question, and it would need its own gate.
