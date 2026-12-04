"""TAO: which observation to make, and when to stop.

A separate experiment from the gates. It is scored by its own oracle and its
result is never part of a gate's verdict.

The setting is as small as the question allows. A hidden world is a few
bits. Looking at a bit costs something. A question names a target, a
required standard of confidence and a budget. A policy can only learn about
the world by looking, and every look is written to a trace. The policy then
reports an answer with its confidence, or UNRESOLVED.

The point: the same target under a different required standard calls for a
different first observation, and for stopping at a different moment. A rule
that looks at whatever is most surprising, or at whatever is most related to
the target, cannot see that. Only the question as a whole (target, standard,
budget, costs) can.

    model.py       worlds, targets, question contracts
    interface.py   the only door between a policy and the hidden world
    oracle.py      the scorer: it uses the contract and the trace, nothing else
    policies.py    the rules compared
    fixture.py     the eight-world case, exhausted
    heldout.py     selector trees and unequal costs not used in development
    run.py         runs either and writes the result files
"""
