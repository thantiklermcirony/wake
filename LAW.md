# The law

Wake is built on one reading of what a mind is. It is a reading, not a result. The gates exist to test what follows from it.

## The reading

**A mind builds its world from belief.** It expects first, the world answers, and it lives on the difference.

A language model has the first half only. It generates what it expects, nothing answers back, and the expectation goes out as fact. That is a dream, and a dreamer cannot tell. Hallucination is the symptom. The open loop is the cause.

The waste has the same root. A mind that expects pays only for surprise. A model pays full price for every word, surprising or not.

So Wake does not train a new model. The open weights are already the belief: a compression of what people have written. Wake adds the loop and a small present.

## Three parts

| Part | What it is | Who owns it |
|---|---|---|
| Belief | an open-weight model file, never retrained | whoever published the weights |
| World | the folders the person points it at | the person |
| Present | one plain text file of kept surprises, and part of what expects | the person |

## Three moves

1. **Expect.** Say what you think you will find, before looking. The expectation comes from belief and the saved present, and from nothing else. It is put on record before anything outside is consulted.
2. **Meet.** Let something outside you answer: a record, a tool, a person, another model.
3. **Keep the difference.** Bring the present into line with what was met. What matched was already expected.

## Three measurements

They are different questions and one number cannot answer all three. An early version used one (how far a source moved the model's own words) for all of them, and it failed on the second and third. See [NOTES.md](NOTES.md), 2026-12-05.

| | The question | How it is measured | What it decides |
|---|---|---|---|
| **Surprise** | Did the world move the expectation? | The probability the model's own prediction loses once what was met is in view, in bits. | What is new. |
| **Relevance** | Does this sentence speak to this question? | The model is shown the one sentence as a record and asked to quote what answers the question or decline. Relevance is how many bits it would cost to decline. | What is recalled into an expectation. |
| **Warrant** | Is the answer shown backed by evidence? | For each sentence shown: which standing sources say it word for word (a string match), and whether it speaks to the question (relevance). | What is shown as known, and what may be kept. |

A sentence can be in the record and beside the point. It is then shown as in the record, with no warrant, and it is not kept. Two sources that say the same thing are independent evidence, and are counted.

## What carries

State that does not carry through time is not state. A kept surprise that never changes a later expectation was never kept. It is a diary entry.

So the present is not a second place to search. It is part of the one who expects. Before looking, Wake recalls what it has kept, puts in view the kept sentences that are relevant to the question, and expects from belief and present together. The world is then measured against that expectation.

What follows, and gate G1 tests each of them by changing the world and watching the prediction:

- **Surprise is paid once.** The same world does not surprise twice.
- **A kept fact stands without the world.** Take the files away and the prediction still holds it.
- **The prediction is a real one.** When the world has changed, the first prediction afterwards is still the old value, because the prediction is made before looking.
- **What the record does to a kept fact is told apart.** A new value replaces it. The same value in new words keeps it, with its support updated. One of two sources retracting leaves it standing on the other. A retraction with nothing in its place lets it go.
- **Only the difference is kept.** What belief already expected is not stored, and what was kept does not bend predictions it has nothing to do with.

A kept sentence is put to its source again when a prediction has relied on it and the source is at hand. A source that is merely absent has withdrawn nothing.

## Two rules

1. **Nothing generated counts as known until something outside has answered it.**
   In Wake this is the label and the warrant. The model points and the record speaks: where the model repeats a source word for word, that part is *Met*, and the text shown is the complete sentence copied from the source by code. A model's opinion of its own output is never used.
2. **Alone it locks; answered, it stays free.**
   In Wake this is the ban on self-feeding: the model's unverified words are shown to the person and then dropped. Only verified quotes re-enter a later turn, and only when they are relevant to the new question.

## Surprise, exactly

Let E be the prediction: the answer given before looking, with the relevant kept sentences in view. Let p(E | question, present) be the probability the model gave those words, and p(E | question, what stands, world) the probability it gives the same words once the sources are in view, together with whatever of the present the record has not withdrawn. Then

    surprise = log2 p(E | question, present) - log2 p(E | question, what stands, world)     (bits)

A large positive number means the world argued against the prediction. A negative number means the world agreed. The model computes both terms itself, so no second model has to judge anything. Because the present is in both terms, something already kept does not count as a surprise again.

E is the fact itself in as few words as possible. With a sentence around it, a change of wording counts as surprise.

## What the question fixes

Not settled, and not part of any gate yet. The loop has no place for how sure an answer has to be or for how much looking is allowed: it reads a fixed amount and labels what it found. The TAO experiment ([tao/](tao/)) asks, in a world small enough to work out exactly, what should decide which source to look at and when to stop. There the same target under a different required standard calls for a different first look. Its results are in [STATUS.md](STATUS.md), apart from the gates.

## What would show the reading is wrong

- **G1 fails.** If what is kept does not change what is expected, or bends what it has nothing to do with, Wake has no state worth the name. It is a search tool with a diary.
- **G2 fails.** If *Met* is not far more accurate than *Expected*, the loop adds nothing over ordinary document search.
- **G3 fails.** If keeping only surprises loses much against keeping everything, a life cannot be held as its surprises.
- **G4 fails.** If a planted error survives as often with the loop as without it, answering does not keep it free.

Each of these is a real possibility. [STATUS.md](STATUS.md) says which have been run.
