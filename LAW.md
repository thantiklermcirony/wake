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

1. **Expect.** Say what you think you will find, before looking. The expectation comes from belief and present together.
2. **Meet.** Let something outside you answer: a record, a tool, a person, another model.
3. **Keep the difference.** Write only the surprise into the present. What matched was already expected.

## What carries

State that does not carry through time is not state. A kept surprise that never changes a later expectation was never kept. It is a diary entry.

So the present is not a second place to search. It is part of the one who expects. Before looking, Wake recalls what it has kept, puts in view the kept sentences that bear on the question, and expects from belief and present together. The world is then measured against that expectation.

Four things follow. Gate G1 tests each of them by changing the world and watching the expectation.

- **Surprise is paid once.** The same world does not surprise twice.
- **A kept fact stands without the world.** Take the files away and the expectation still holds it.
- **What the record withdraws is let go.** When a file no longer says a kept sentence, the kept sentence goes.
- **Only the difference is kept.** What belief already expected is not stored, and what was kept does not bend expectations it has nothing to do with.

Two definitions make this exact.

*Bears on.* A kept sentence bears on a question when putting it in view moves the model's own bare answer by at least 3 bits, in either direction. This is the same measure as surprise, pointed at the present. Shared words only propose a kept sentence. The measure decides.

*Withdrawn.* When the file a kept sentence came from is at hand and no longer contains that sentence word for word, the record has withdrawn it. A file that is merely absent has withdrawn nothing. The check is a string match.

## Two rules

1. **Nothing generated counts as known until something outside has answered it.**
   In Wake this is the label. The model points and the record speaks: where the model repeats a source word for word, that part is *Met*, and the text shown is the complete sentence copied from the source by code. The check is a string match. A model's opinion of its own output is never used. The present is answered too: a kept sentence is put to its file again whenever the file is at hand.
2. **Alone it locks; answered, it stays free.**
   In Wake this is the ban on self-feeding: the model's unverified words are shown to the person and then dropped. Only verified quotes re-enter a later turn, and only when they bear on the new question.

## Surprise, exactly

Let E be the answer given before looking, with the kept sentences that bear on the question in view. Let p(E | question, present) be the probability the model gave those words, and p(E | question, present, world) the probability it gives the same words once the sources are in view as well. Then

    surprise = log2 p(E | question, present) - log2 p(E | question, present, world)     (bits)

A large positive number means the world argued against the expectation. A negative number means the world agreed. The model computes both terms itself, so no second model has to judge anything. Because the present is in both terms, something already kept does not count as a surprise again.

## What would show the reading is wrong

- **G1 fails.** If what is kept does not change what is expected, Wake has no state. It is a search tool with a diary, and nothing after it means what it says.
- **G2 fails.** If *Met* is not far more accurate than *Expected*, the loop adds nothing over ordinary document search.
- **G3 fails.** If keeping only surprises loses much against keeping everything, a life cannot be held as its surprises.
- **G4 fails.** If a planted error survives as often with the loop as without it, answering does not keep it free.

Each of these is a real possibility. [STATUS.md](STATUS.md) says which have been run.
