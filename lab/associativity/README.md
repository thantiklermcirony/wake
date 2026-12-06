# Associativity in Wake

7 December 2026 · Australian Eastern Daylight Time

Wake earns a direct answer when all situations compatible with its observations agree on the answer under the user's intended question. The amount of the world it needs to represent is set by that question and by what it may still have to do. A summary can look sufficient now and lose the distinction a later question or revision needs.

## Three meanings of sameness

| Equality | What it permits | What to check |
|---|---|---|
| Two wordings ask for the same thing | Use the same answer contract | Entity, role, constraints, time and the authority the asker means |
| Two histories give the same answer now | Answer the current question from either | The answer that every compatible situation supports now |
| Two histories stay equivalent in every allowed future | Store them as the same observer state | Future answers, observations, costs and which actions remain available |

The third equality is the rule for forgetting. In the St1 example, reading the right date and reading the right relation are different. The first two verified words can be present even though the relation fails.

## What associativity forces

For an exact deterministic contract, let `h` be an observation history. Let `D(h,u)` describe the effects relevant to Wake when it continues `h` by `u`. Include outputs and which continuations are admissible under the remaining budget. An inadmissible continuation gets a distinguished value. Define `h ~ h′` when `D(h,u) = D(h′,u)` for every continuation `u`, including the empty one.

If `h ~ h′`, appending the same admissible step `a` leaves them equivalent. Each test `u` of their successor histories is already the test `au` of the originals. Conversely, equal states in any exact implementation that updates from its current state must exhibit the same behavior under every continuation. Therefore every such state representation refines these classes, and the classes themselves supply the coarsest exact state. The quotient is unique up to relabeling for the declared contract. A richer set of questions or tools can split it. A fixed-length encoding of `N` distinguishable classes needs at least `ceil(log2(N))` bits. This bound counts retained state under fixed transition and decoding rules.

To compose two independently stored blocks, use the stronger test. For every admissible prefix `l` and suffix `r`, `lar` and `lbr` must agree before blocks `a` and `b` are merged. This gives the well-defined associative product `[a][b] = [ab]`. The forward-state theorem only requires suffixes because the block's entering history has already occurred. The finite bit fixture has two classes for an observer starting from zero, and four for reusable blocks. Starting from zero, identity and reset-to-zero both return zero. Put set-to-one before them and they diverge.

This is the difference between storing an answer to one question and storing a reusable operation. The result can be a value, a relation on its inputs, or a state transition. Which of these Wake needs depends on what the observer will be allowed to do with it. For nondeterministic or stochastic observations, compare the relevant sets or distributions of future transcripts. If actions are adaptive, include the policies in the continuation contract. Typed state transitions compose associatively. An observer may safely compress that composition only if its contract survives the compression.

## Where the law touches Wake

| Operation | What may associate | What needs to remain distinguishable |
|---|---|---|
| Joining evidence | Groupings of the same keyed relations | The binding of an entity to its role in the same event, with compatible source scope |
| Changing source state | Groupings of the same ordered steps | Reading before and after a revision leaves different receipts |
| Combining evidence | The sum of exact conditional log-likelihood ratios | A copy's lineage and the dependence between witnesses |
| Choosing a view | The sequence of observations and state updates | Book, search and overview can reveal different distinctions at different costs |
| Compressing under a budget | Groupings whose summaries preserve the declared continuations | A low-ranked candidate may be the only one compatible with a later observation |

St1 is a semantic test. The paragraph joins Shell and Reitan to the 2007 agreement, and St1 to a different transaction. A natural join on paragraph alone is associative and produces the false date. The event-keyed join is also associative, resolves the Shell–Reitan question and leaves the St1–Reitan question unresolved on that source. In the general fixture, every pair of the proposed participants and date occurs somewhere, yet no event contains all three. Retain the shared event key until the join is complete, then project down to the requested answer.

The pruning fixture isolates a distinct failure. If Wake retains the highest-scoring `k` candidates before considering a continuation, the continuation can select only the discarded candidate. Exact intersection agrees in both groupings. The pruned groupings can disagree for any finite `k` once the candidate set is larger. This is a limit of that pruning rule. A structured summary can retain more possibilities in fewer bits when the possibilities share a known structure.

For two independent fair bits with target `A XOR B`, either view alone supplies zero bits about the answer and the two together supply one. A cheap intermediate observation can be worth making before its effect on the final answer is visible. In the separate copy control, the first observation gives a posterior of `9/10`; a deterministic copy leaves it there. Two independent positive observations give `81/82`. Grouping likelihood terms preserves the calculation only when they describe the actual joint evidence.

## A test on Wake

Freeze one model and the 0.75 line. Give two verifiers the same raw sources and reading budget. The first uses the existing witnesses. The second extracts the event, role bindings and source span before seeing the proposed answer, then checks that the question and answer join through that event. The source annotation can independently supply exact bindings in a separate control to measure the ceiling of the join. Use matched valid paraphrases, single role swaps, mentions of the same entities in different events, revisions, and genuinely unresolved questions. Grade value correctness, current warrant, false vouches, unresolved answers, and actual reading cost.

Run equivalent groupings with the same information and source contract. When Wake gives different answers, inspect which distinction was lost in the intermediate representation. When both groupings give the same wrong answer, inspect the types and keys. The first test diagnoses premature compression. The second diagnoses a faulty model of the relation.

## Reproduce the exact controls

Run `python associativity_lab.py` with Python 3.11 or later. The fixtures execute from the standard library. They check the algebra, not language-model performance. The St1 event bindings are a hand transcription of the public example. Nothing here modifies Wake's runtime.

- [Wake's St1/Reitan trace](https://github.com/thantiklermcirony/wake/blob/c9e4e1b/RESULT/practice/DOCS-8d99dfc-second-pages.on_rows.jsonl#L309)
- [Shalizi and Crutchfield, Computational Mechanics](https://csc.ucdavis.edu/~cmg/compmech/pubs/cmppss.html)
- [Littman, Sutton and Singh, Predictive Representations of State](https://proceedings.neurips.cc/paper_files/paper/2001/hash/1e4d36177d71bbb3558e43af9577d70e-Abstract.html)
- [Green, Karvounarakis and Tannen, Provenance Semirings](https://web.cs.ucdavis.edu/~green/papers/pods07.pdf)
