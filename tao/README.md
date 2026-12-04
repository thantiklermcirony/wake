# TAO

**Which observation to make, and when to stop.**

A separate experiment from Wake's gates. It has its own scorer and its own record, and its result is no part of any gate's verdict.

A hidden world is a few bits. Looking at a bit costs something. A question fixes a target, a required standard of confidence and a budget. A policy can learn about the world only by looking, and every look is written to a trace. It then reports an answer with its confidence, or UNRESOLVED. An independent oracle scores the report from the question and the trace alone.

The fixture: three bits S, A, B, all eight worlds equally likely, each look costs 1. Y is A when S is 0 and B when S is 1.

- Asked for Y to 75% with one look, the right look is A or B. It gives 75%, honestly reported, and is right in 6 of 8 worlds.
- Asked for Y for certain with one look, nothing can be certified. All eight worlds are UNRESOLVED.
- Asked for Y for certain with two looks, the right first look is S, which by itself says nothing about Y. S and then the branch it selects certifies all eight. Every fixed pair certifies four.
- Asked for A, the right look is A. The habit of looking at the selector first certifies nothing.

The target is the same in the first three. What changes is how sure the answer has to be, and that changes what should be looked at first.

```
python -m tao.run fixture                      # the eight worlds, exhausted
python -m tao.run heldout --seed anything      # selector trees and unequal costs from a seed
```

Results are in `RESULT/TAO/` and in the TAO section of `STATUS.md`. Forecasts for the held-out run, and what would count against them, are in `PREREG/TAO.md`.

TAO does not run the language model. "The current loop" in its tables is Wake's present rule (look at what is most surprising; report whatever was found as met) written as a decision rule in this setting.
