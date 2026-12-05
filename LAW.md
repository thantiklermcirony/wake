# The law Wake is built on

Wake is not a new model. It is a loop around a model that already exists, and the loop is written from the inside: as what a mind with limits does, not as a machine that manages a model from outside.

## A mind with limits

A mind cannot hold its whole history. What it holds is its present: a small account of what its history taught it, in its own terms. That present is not a store it searches. It is the mind, all of it, all the time. Whatever is not in it is still in the world, one look away.

From there the loop is four lines.

1. **I hold a small present, in my own words.**
2. **I want to know something. I say what I expect, and I know how sure I am.**
3. **If I am sure enough for the question, I say so. If not, I look where I expect the answer, and stop when I am sure enough, or say I can't tell.**
4. **What a look taught me I fold into my present. When it is full, I let go of what I would miss least.**

The two faults this is meant to remove are the same fault seen twice. Saying something as known without being sure enough is a hallucination. Looking when the question did not need it is waste. Both come from not asking how sure the question needs you to be.

## What is measured

Three things, all in the model's own probabilities, and they are not the same thing. No second model judges anything.

**Sure.** The model says what it expects, in as few words as it can. Wake follows the other things it gave real weight to saying, and adds up the share that says the same thing. "Bus 512" and "512" say the same thing; "512" and "612" do not. That share, from 0 to 1, is how sure it is.

**Bits.** When it has looked, Wake asks how much of its first expectation already said what it ended up saying, and how sure it is of that now. The difference, in bits, is how much the look changed its mind. Something it already expected costs nothing and is not kept. Something that changed its mind by 3 bits or more is kept.

**Grounds.** Being sure is not the same as having grounds. A small model holding "who manages the boathouse" will answer "who manages the theatre" with the same name, and be sure. A full present makes it less sure of things it knows that have nothing to do with it. A page that lists several things states the answer, about something else. So everything it says as known has to rest on something that is about what was asked:

- **A line of its present.** The mind forms its first expectation with everything it holds in view, sees which line it is speaking from, and checks that the line is about the question. If no line is, it answers from belief alone, as if it held nothing.
- **A sentence it read.** A page is read on its own, with nothing else in view. The sentence the answer came from is then found by code, and the check is put to that sentence alone. That sentence is what the person is shown.
- **Or its own knowledge.** What it says from belief alone it must also say it knows for a fact. Otherwise a guess it happens to be sure of is never looked up.

The check on a line or a sentence is asked three ways, because on real text one yes-or-no is right about all but one part of a question, and a different one each way it is asked. Can this answer the question at all? Does it state this answer to this question? And, with the question and its answer written as one plain statement: does it say that? The three together must be close to one. For a sentence read off a page the second must also be a firm yes by itself.

How sure it is counts wordings: the share of what it might say that says the same thing. That is a floor. So an answer that stands on a line or a sentence that passed the three checks needs four fifths of the sureness the question asks, and an answer from belief alone needs all of it.

(Each of these was measured before it went in: [NOTES.md](NOTES.md), fifth to seventh practice. They are in practice runs since the third frozen run and have not yet been through a frozen one.)

## What the question fixes

How sure is sure enough is not a property of the loop. It comes with the question. The same answer can be good enough for one purpose and not for another, and the mind should look in one case and not in the other. Wake takes the standard as a number with each question (0.75 unless told otherwise) and a limit on how many pages it may read (2, one at a time; in the three runs before this was set, the first page read was right 614 times in 614 when it settled a question, the second 30 in 34, and a third 0 in 2).

The separate TAO experiment ([tao/](tao/)) showed why this has to come first. With every world counted exactly, looking wherever is most surprising found 27.5% of what could be found. Picking at random found 28.7%. What you want to know, and how sure you need to be, is what decides where to look and when to stop. Surprise is what is left afterwards.

## The present

Each line of the present is a question the mind had and the answer it ended on, with where it read it. The whole present is in view when the mind forms its first expectation. It has a fixed size. When a new line does not fit, the line that would be missed least goes: the one that changed its mind least, fading while it is unused.

A line stands for as long as somewhere it was read still stands unchanged. Wake notices when a file has changed without reading it. If the mind then leans on a line whose source has changed, it must look again before it can be sure. Three things can happen: the world still says so (the line stays), the world says otherwise (the line is corrected), or the world no longer says it (the line is let go, and the mind says it can't tell).

## What is not claimed

That a small model's probabilities are a good enough measure of how sure it is has to be shown, not assumed. Whether they are is the first thing tested, and the result is in [STATUS.md](STATUS.md) whichever way it comes out.

The first loop built here (Wake 0.0.2) managed the model from outside: it searched its own memory, judged relevance with a separate measurement, and had the model quote its sources. It failed its gate on 2026-12-05 and that record stays ([NOTES.md](NOTES.md)). Its definition of surprise was how much the first prediction lost once the world had spoken. The definition above replaces it: how much the answer it ended on gained.
