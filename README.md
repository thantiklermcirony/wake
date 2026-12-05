# Wake

**A small local AI that expects first, knows how sure it is, looks only when it needs to, and keeps what the look taught it.**

> **Status: early. It passes its own test in an invented world and is not yet good on real documents.** The loop was rebuilt on 2026-12-05 after the first one failed (see [NOTES.md](NOTES.md)). The frozen test is a life in eight invented towns it has never seen. It has been run three times, on twenty-four towns, with the loop changed in between for causes found in the rows:
> - **G1 Carries: passed all three times.** In the third run, with the files taken away, it was right on 88 of 96 facts it had met, and on 73 of 96 asked in other words. A changed value was corrected 31 times in 32 and the old one never said again.
> - **G2 Honest: failed twice, each time on one bar by one or two cases, then passed.** In the third run, of 1,136 things it said as known, 12 were wrong (1.1%). It said "I can't tell" for all 48 facts it had never met. Every one of the 366 answers it read off a page was right.
> - The same model on its own was right on 0 of 96 of these facts. Reading the best page and always answering, it was right on 64 of 96 and answered all 16 questions that had no answer.
> - **Real documents, practice only:** on Wikipedia paragraphs with questions written to look answerable when they are not (SQuAD 2.0), about 1 in 6 of the things it says as known is wrong (19% with a 1.5B model, 16% with a 3.8B one), from 1 in 4 before it asked three ways. It answers a third to a half of what can be answered and holds back many answers it has right. The same models always answering are wrong about 63% of the time.
> - **The loop has changed since the third run.** Before it says something it read, it now asks three ways whether the page says so, where it asked once. In practice towns that cost nothing but time (371 things said, none wrong; 145 of 145 right readings accepted). A line it holds is now asked the same three ways, and that is in its first practice. Neither change has been through a frozen run. The loop that passed is the one at commit `79418f5`.
>
> The towns are a toy world: one-sentence facts, one small file a place, a 1.5B model. Nothing is claimed beyond what is written here. The full record is in [STATUS.md](STATUS.md), written by the test machines. Bars: [GATES.md](GATES.md). What failed along the way, and why: [NOTES.md](NOTES.md).

## The idea

A language model on its own says what it expects, and nothing answers back, so its expectation goes out as fact. It does not know how sure it is, so it cannot tell when to say so, when to look, and when to say it can't tell.

Wake puts the model in a loop with something outside it. Three parts, all on your own machine:

- **Belief**: an open-weight model file. Used as it is, never retrained.
- **World**: the folders you point it at.
- **Present**: the small part of its history it still holds, in its own words. It speaks only through a line that is about the question. It is one plain file you can read, edit and move.

The loop is four lines, written from the inside:

1. I hold a small present, in my own words.
2. I want to know something. I say what I expect, and I know how sure I am.
3. If I am sure enough for the question, I say so. If not, I look where I expect the answer, and stop when I am sure enough, or say I can't tell.
4. What a look taught me I fold into my present. When it is full, I let go of what I would miss least.

Three things are measured, all from the model's own probabilities, and kept apart. **Sure**: the share of what it might say that says the same thing. **Bits**: how much a look changed its mind. **Grounds**: whether what it is speaking from is about what was asked (a line of its present, the sentence it read, or something it says it knows for a fact), because a small model is just as sure when something merely similar is in view. No second model judges anything. The one-page statement is in [LAW.md](LAW.md).

## What an answer looks like

Recorded by the test machines in the G0 run at commit `d56e299` (model: `qwen2.5-1.5b-instruct-q4_k_m.gguf`; the world is the invented town in `gates/data/harrow`; printed here from `RESULT/G0.json`):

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

## Try it

Today this is for people comfortable with Python. One-click installers are a later gate.

```
git clone https://github.com/thantiklermcirony/wake
cd wake
pip install -e ".[llama]"        # builds llama.cpp: needs a C/C++ compiler and CMake
```

Download any chat model in GGUF format. The tests use `qwen2.5-1.5b-instruct-q4_k_m.gguf` (1.1 GB, Apache-2.0) from `Qwen/Qwen2.5-1.5B-Instruct-GGUF` on Hugging Face. Then:

```
export WAKE_MODEL=/path/to/model.gguf    # Windows: set WAKE_MODEL=C:\path\to\model.gguf
wake add ./my-notes                       # a folder of .txt or .md files
wake ask "a question your notes can answer"
wake ask "the same question" --sure 0.95  # ask it to be surer before it says so
wake present                              # what it holds
```

State lives in `./.wake`. Nothing leaves your machine.

## What is and is not claimed

- Every move here has precedents: answering before retrieving, confidence from token probabilities, stopping rules, memory gated by surprise, local document chat. Wake's bet is that the four lines are the whole design, that the model's own probabilities are enough to run them, and that this is shown or refuted in public.
- Whether a 1.5B model knows how sure it is well enough for this is the first thing tested. If it does not, the loop as built says things it has no grounds for, and that will be in the record.
- When Wake says it read something in a file, it shows the sentence, and that sentence is copied from the page by code. That the sentence answers the question rests on the model's own check, which is right most of the time and not all of it.
- In the towns the rebuilt loop first said 26% of things wrongly as known, nearly all from a note about something similar, then 4% once it checked its grounds, then about 1% in each of the three frozen runs ([NOTES.md](NOTES.md)).
- Two things still get through there. A line about another place is sometimes taken for a line about this one. And when the model alone is sure of a guess and says it knows it, nothing else checks it, and it never looks.
- On real paragraphs the model's own sense of when it has read right is much blunter than in the towns. Asking three ways halves the lookalikes that get through. What is left is mostly the model misreading in a way it repeats however it is asked, and no check by the same model fixes that.
- Every value in the test towns appears once, so nothing Wake holds there can tell it anything about a thing it has not met. Whether its present can stand for more than a list of things it was asked is being measured now ([PREREG/PRACTICE-7.md](PREREG/PRACTICE-7.md)).
- The TAO experiment ([tao/](tao/)) is about what should decide where to look and when to stop. It does not run the language model, and its results are reported apart from the gates.

## How it is tested

Every change runs on GitHub's machines:

- unit tests on Linux, Windows and macOS, with a scripted stand-in for the model;
- the real llama.cpp path, on a tiny random model built on the spot;
- gate G0, with a real model;
- practice runs in throwaway invented towns, to find faults and set bars;
- the frozen test: a life in eight invented towns built from the hash of the commit under test, so the towns cannot have been seen before the bars were fixed.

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

Wake comes out of the bounded-observer research programme: an observer is the present compression of its own history. It expects first, the world answers, and it lives on the difference. See [LAW.md](LAW.md).

## Licence

Apache-2.0. See [LICENSE](LICENSE).
