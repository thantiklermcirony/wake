# Wake

**A small local AI that expects first, knows how sure it is, looks only when it needs to, and keeps what the look taught it.**

> **Status, 6 December 2026: early, and tested in public.** A frozen test here means the bars and a forecast are written down first, and the run then meets things nothing in this project had seen.
>
> **One mind has now passed every frozen test this project has, and it is what `wake ask` runs.** Both passes were on 6 December, with a 1.5B model (a 1.1 GB file).
>
> **1. A life in invented towns** (the sixth run, eight new towns). Meet a fact, carry it with the files away, correct it when the world changes, say "I can't tell" for what it never met. Of 1,212 things it said as known, none was wrong. 92 of 96 facts met rightly, 92 carried, 64 of 96 found when asked in other words, a changed value corrected 31 times in 32.
>
> **2. Reading real documents** (the second run, forty Wikipedia articles kept unread for this, half the questions written as traps). Of 105 things it vouched for, 13 were wrong (12%), where its own count of its chances expected 16. It said nothing to any of 160 questions the pages have no answer to. 6 of 320 traps fooled it.
>
> **What those passes do not show.**
> - **A small memory.** In the towns its memory was to be 2,000 characters. It keeps each sentence with the question that led to it, and the test counted only the sentences, so it held about twice that. I found this while the run was under way and wrote it into the forecast file before any result existed. Nothing it said was wrong, so the pass on honesty stands. Counted in full, in practice afterwards, what it still answers once its memory is full fell from 135 of 144 to 55. The first loop answers 95. A rule built the same night brought it back to 131 with the count still in full: the mind keeps the question only where the sentence alone would lose the answer, and finds that out for itself ([PREREG/LEAST-1.md](PREREG/LEAST-1.md)). One practice, not frozen, and not what `wake ask` runs.
> - **A life on real pages.** On real pages everything about its memory is practice and no frozen test of it exists yet. There it said again all 16 things it had kept, 14 rightly and 2 wrongly, and gave 3 wrong answers in 46 from memory altogether, each one repeating a first reading that was already wrong. What it vouches for wrongly it remembers as faithfully as what it got right.
> - **Anything outside these tests.** The towns are a toy world: one-sentence facts, one small file a place. The real pages are Wikipedia, with questions people wrote. One size of model.
>
> **Earlier runs, other minds**, all on record. The first loop, with lines drawn by hand, lived four frozen lives, failed one bar of honesty in each of the first two and passed the next two, the fourth with nothing wrong in 1,177. A mind holding only the world's sentences passed the fifth less cleanly: 13 wrong of 1,194. The first run on real documents was passed by the first loop with a measured unit in place of its lines: 21 wrong of 123.
>
> **The mind** ([wake/pointer.py](wake/pointer.py)):
> - It writes the answer it expects with the page in view, finds by code the sentence that answer was read in, and weighs four numbers about the reading into one chance, using one number measured for the model.
> - It has three outcomes. It vouches. Or it shows you the nearest sentence and says it has not vouched for it. Or it says there is nothing.
> - It keeps the world's sentence, the question you asked and what it answered. Asked the same again, it says the same.
> - It glances at your files before it says something it merely believes.
> - It asks "was that it?", and your yes or no moves how far it trusts itself with you.
>
> What `wake ask` runs is that mind as it passed, with three changes made since, practised and not frozen ([PREREG/ROOM-1.md](PREREG/ROOM-1.md)): everything it keeps is now counted in its memory, its answer is kept with the question so that it is not read a second time, and a question it answered from memory is not kept. `WAKE_MIND=lines` runs the first loop.
>
> **What it does on real pages**, in the frozen run:
> - It vouches for about three in ten questions that have an answer (92 of 320). Of what it vouches for, one in eight is wrong by a strict scorer and about one in twelve read by hand, most of those answers to traps.
> - Vouched for or handed over, the right sentence is in front of you for three quarters of such questions (242 of 320). Word search alone manages about six in ten, and shows a sentence for every question that has no answer.
> - Of 160 questions the pages say nothing about, it vouched for none and showed a sentence for 10.
> - Told yes or no each time, on a record it had not met, it came to vouch for twice as many right places for an asker whose questions have answers (80 where it had vouched for 41), and its count of its own errors stayed true (8.9 wrong, 8.2 expected). For an asker who set only traps it stopped vouching. Then the mind itself was told as it went, in practice: 78 right places vouched for with 5 wrong where its chances expected 7.5, and for the trap-setter none of 160. A person has not been that asker yet: the yeses and noes were read off marks.
>
> **What this week's tests took back**, all in [NOTES.md](NOTES.md):
> - *Holding the world's sentences holds more.* True in my towns, where a sentence is shorter than a question with its answer. On real pages it is twice as long. What a held sentence does buy there is the question nobody asked: 6 of 16 answered, against 0 of 16 for a mind that kept its own answer.
> - *What it is sure of, it can say.* Ten of the thirteen wrong answers in the fifth life were things the model merely believed, said with the file about the very thing unread. With a glance at the files first, the sixth life had none.
> - *It can draw its own unit with nobody's marks.* On Wikipedia, yes. In the towns it failed twice: I had marked what it could not know as wrong.
> - *Remembering by the same act as reading will carry what it kept.* It carried half. A reading that cleared the line with the page in front of it falls back under when weighed again from memory. So a kept sentence now remembers the question it answered.
> - *It does this with a small memory.* It did it with twice the memory it was given. See above.
>
> The full record is in [STATUS.md](STATUS.md), written by the test machines. Bars: [GATES.md](GATES.md). Why the loop has to be this way, with each claim marked seen, forecast or struck: [OBSERVER.md](OBSERVER.md).

## The idea

A language model on its own says what it expects, and nothing answers back, so its expectation goes out as fact. It does not know how sure it is, so it cannot tell when to say so, when to look, and when to say it can't tell.

Wake puts the model in a loop with something outside it. Three parts, all on your own machine:

- **Belief**: an open-weight model file. Used as it is, never retrained.
- **World**: the folders you point it at.
- **Present**: the small part of its history it still holds. It speaks only through a line that is about the question. It is one plain file you can read, edit and move. (The first loop holds its own question and answer. The mind `wake ask` runs holds the sentence as the file wrote it, with the question you asked and what it answered.)

The loop is four lines, written from the inside:

1. I hold a small present, in my own words.
2. I want to know something. I say what I expect, and I know how sure I am.
3. If I am sure enough for the question, I say so. If not, I look where I expect the answer, and stop when I am sure enough, or say I can't tell.
4. What a look taught me I fold into my present. When it is full, I let go of what I would miss least.

Three things are measured, all from the model's own probabilities, and kept apart. **Sure**: the share of what it might say that says the same thing. **Bits**: how much a look changed its mind. **Grounds**: whether what it is speaking from is about what was asked (a line of its present, the sentence it read, or something it says it knows for a fact), because a small model is just as sure when something merely similar is in view. No second model judges anything. The one-page statement is in [LAW.md](LAW.md).

## What an answer looks like

**The first loop** (`WAKE_MIND=lines`), which is what the examples below show. Recorded by the test machines in the G0 run at commit `d56e299` (model: `qwen2.5-1.5b-instruct-q4_k_m.gguf`; the world is the invented town in `gates/data/harrow`; printed here from `RESULT/G0.json`):

```
$ wake ask "How much does a market pitch cost in Harrow's Ford?"
Twelve dollars.   (sure: 92%)
Read in market.txt. Before looking I expected: $1000 (1% sure).
Kept. It changed my mind by 18.9 bits.
8.4s

$ wake ask "Who is the mayor of Harrow's Ford?"
I can't tell.   (best guess: The information provided does not mention who the mayor of Harrow's Ford is., 6% sure; I only say so at 75%)
Looked in: market.txt, library.txt, bridge.txt.
28.3s

$ wake ask "What is the capital of France?"
Paris   (sure: 100%)
From belief alone. Nothing was read.
1.1s
```

The first was read: it expected a guess, looked, and the page changed its mind. The second is not in the files, and it says so after three pages. The third it knew, and it did not look. In the same run it could not tell on two questions the files do answer: once it had the right answer and was not sure enough of it, and once its own check on the page was not firm enough.

**The mind `wake ask` runs, with a 0.4 GB model.** Recorded by the test machines at commit `90749bd`, on Linux, macOS and Windows alike, straight after `wake setup --which qwen-0.5b` and `wake add` on the same four files:

```
$ wake ask "How much does a market pitch cost in Harrow's Ford?"
I can't tell.   (I only say so at 75%)
The nearest I found, in market.txt: "Stallholders pay a fee of twelve dollars for a pitch."
I put it at 47% that this answers it. Look for yourself.
Was that it? Tell me: wake yes, or wake no.

$ wake yes
Kept, on your word. Of 1 sentences I have shown you, you said yes to 1.

$ wake ask "Who is the mayor of Harrow's Ford?"
I can't tell.   (I only say so at 75%)
Looked in: market.txt, library.txt.

$ wake ask "What is the capital of France?"
Paris   (sure: 85%)
From belief alone. I glanced at market.txt, bridge.txt: nothing there answers it.
```

A model a third the size of the one above is not sure enough to vouch, so it shows the sentence and asks. The person's yes is what keeps it. In the second answer the run also printed a guess it gave no chance at all ("0% sure"). That line has since been taken out: a guess printed beside "I can't tell" reads like an answer.

## Try it

Today this is for people comfortable with Python. One-click installers are a later gate.

```
git clone https://github.com/thantiklermcirony/wake
cd wake
pip install -e ".[llama]"        # builds llama.cpp: needs a C/C++ compiler and CMake
wake setup                        # fetches the model the tests use, once (1.1 GB, Apache-2.0)
wake add ./my-notes               # a folder of .txt or .md files
wake ask "a question your notes can answer"
```

`wake setup` downloads `qwen2.5-1.5b-instruct-q4_k_m.gguf` from `Qwen/Qwen2.5-1.5B-Instruct-GGUF` on Hugging Face into `~/.wake` and remembers where it is. `wake setup --which qwen-0.5b` fetches a 0.4 GB model instead. Any other chat model in GGUF format works with `--model /path/to/model.gguf` or the `WAKE_MODEL` variable, but only the models this project has measured have a unit on record.

```
wake ask "the same question" --sure 0.95  # ask it to be surer before it says so
wake present                              # what it holds
wake status                               # which model, which mind, and what you have told it

WAKE_MIND=lines wake ask "a question"     # the first loop, with lines drawn by hand (Windows: set WAKE_MIND=lines)
wake yes                                  # the sentence it just showed you was the answer
wake no                                   # it was not
```

State lives in `./.wake`. Nothing leaves your machine.

## What is and is not claimed

- Every move here has precedents: answering before retrieving, confidence from token probabilities, stopping rules, memory gated by surprise, local document chat. Wake's bet is that the four lines are the whole design, that the model's own probabilities are enough to run them, and that this is shown or refuted in public.
- Whether a 1.5B model knows how sure it is well enough for this is the first thing tested. If it does not, the loop as built says things it has no grounds for, and that will be in the record.
- When Wake says it read something in a file, it shows the sentence, and that sentence is copied from the page by code. That the sentence answers the question rests on the model's own check, which is right most of the time and not all of it.
- In the towns the rebuilt loop first said 26% of things wrongly as known, nearly all from a note about something similar, then 4% once it checked its grounds, then about 1% in each of the first three frozen runs, then none of 1,177 in the fourth ([NOTES.md](NOTES.md)).
- Two things got through there in the third frozen run. A line about another place was sometimes taken for a line about this one: since a line is asked three ways, no wrong line has passed in 288 tries. And when the model alone is sure of a guess, its own "do I know this for a fact?" does not stop it: asked that about 48 pure guesses, it said yes to 30 (a 3.8B model to 18). It is being unsure that keeps guesses out.
- On real paragraphs the model's own sense of when it has read right is much blunter than in the towns. Asking three ways cut the wrong answers by two thirds on the same questions (19 to 6, and 16 to 6). What is left is mostly the model misreading in a way it repeats however it is asked, and no check by the same model fixes that.
- Its present is a notebook, not a model of the world. Measured in lanes whose places share a value, for five models from 0.5B to 7.6B: none gets surer with more cases the way a fair reasoner does. One note makes the largest as sure as eight. The one that does rise with more notes gives the same value to a place on another lane nine times in ten. So what a model expects from its present cannot be leaned on, and counting cases is left to the loop ([NOTES.md](NOTES.md), tenth practice). The loop does not do it yet.
- The loop's lines were drawn by hand, for one model. Read again, the numbers they cut are shares with a ceiling, and such things add as odds. Weighed once for a belief (one number: what one of its bits is worth), they give each look a chance of being right. That was first seen after the fact. It was then tested with the weights fixed before the run, and on seventeen new articles the count of wrong answers came within two of what was expected at each of four standards ([PREREG/PRACTICE-10.md](PREREG/PRACTICE-10.md), [gates/weigh.py](gates/weigh.py)). The idea is an old one (Platt scaling; pooling opinions as log-odds). With the unit fixed beforehand it then passed the frozen test on real documents, where it expected 18 wrong answers among 123 and there were 21. The loop that passed the frozen lives still uses the hand-drawn lines.
- A bigger model was not a much better reader here. From 0.5B to 7.6B in one family the share of questions read rightly went from 65% to 75%, and with the right paragraph in front of it the 1.5B model read as well as the 7.6B one. What differs between models is the unit their sureness comes in. A firm yes from the Qwen models was right more than four times in five at every size; from the one model of another family, two times in three.
- A mind whose present holds only sentences as the world wrote them, and which remembers by the same act as it reads (which of these few sentences answers this, or none), is written ([wake/pointer.py](wake/pointer.py)). It passed the fifth frozen life, less cleanly than the loop that writes. The mind `wake ask` runs is built from it and from the loop that writes.
- What `wake ask` runs is the mind that passed both frozen tests on 6 December: the sixth life in the towns and the second run on real documents. Three things have changed in it since, practised and not frozen: everything it keeps is counted in its memory, it keeps its answer with the question, and a question it answered from memory is not kept. The first loop, which lived four frozen lives and passed the last two, is still there as `WAKE_MIND=lines`. On real pages its hand-drawn lines were wrong in a quarter of what they said, in practice.
- When the model alone is sure of something, nothing in the first loop stops it saying so with the file that says otherwise in reach. That cost ten answers in the fifth frozen life and six in each of the second and third. The mind `wake ask` runs glances at the files first. In its frozen life it said 144 things from belief alone and none was wrong.
- A chance of being right depends on who is asking: how many of their questions have answers. The unit was measured where half are traps, so for someone whose questions do have answers it is more careful than it needs to be. The yes or no you give it moves that, one bit at a time. This was tested on records and not yet with people.
- The TAO experiment ([tao/](tao/)) is about what should decide where to look and when to stop. It does not run the language model, and its results are reported apart from the gates.

## How it is tested

Every change runs on GitHub's machines:

- unit tests on Linux, Windows and macOS, with a scripted stand-in for the model;
- the real llama.cpp path, on a tiny random model built on the spot;
- gate G0, with a real model;
- practice runs in throwaway invented towns, to find faults and set bars;
- the frozen tests: a life in eight invented towns built from the hash of the commit under test, so the towns cannot have been seen before the bars were fixed, and forty real articles drawn by that hash from a half of the data that nothing else here reads.

Bars and forecasts are written down in `PREREG/` before a run. Results go to `RESULT/` and `STATUS.md`, failures included.

## Layout

```
wake/      the core: belief, world, present, mind (the loop), cli
gates/     the tests and their data
tao/       TAO: a separate experiment on where to look and when to stop
tests/     unit tests
PREREG/    bars and forecasts, written before each run
RESULT/    what the machines found (practice runs and TAO kept apart from gate results)
```

## Origin

Wake comes out of the bounded-observer research programme: an observer is the present compression of its own history. It expects first, the world answers, and it lives on the difference. See [LAW.md](LAW.md) for what the loop does, and [OBSERVER.md](OBSERVER.md) for why it has to and where it goes next, with each claim marked as seen, forecast or untested.

## Licence

Apache-2.0. See [LICENSE](LICENSE).
