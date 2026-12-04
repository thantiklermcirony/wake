# Wake

**A small local AI that expects first, lets the world answer, and keeps only the difference.**

> **Status: early. The loop runs and is tested (gate G0). Nothing about its quality is proven yet.**
> What has and has not been shown is in [STATUS.md](STATUS.md), a table written by the test machines.
> The plan and its pass/fail bars are in [GATES.md](GATES.md). What failed along the way is in [NOTES.md](NOTES.md).

## The idea

A language model on its own generates what it expects and nothing answers back, so its expectation goes out as fact. Wake puts the model in a loop with something outside it.

Three parts, all on your own machine:

- **Belief**: an open-weight model file. Used as it is, never retrained.
- **World**: the folders you point it at.
- **Present**: one plain text file of the surprises it has kept. It is part of what expects next time, not a second place to search. You can read it, edit it and move it.

Seven steps:

1. **Recall.** Kept sentences are proposed by shared words. Each is first put to its file again: if the file no longer says it, it is let go.
2. **Expect.** It writes its answer before looking, first from the model alone, then with the kept sentences that bear on the question in view. A kept sentence bears on a question when it moves that first answer by at least 3 bits.
3. **Meet.** It searches the world using that expectation and reads what comes back.
4. **Measure.** Surprise is how much probability its own expected answer loses once the world has spoken, in bits. The model computes this itself. No second model judges it. Because what it kept is already part of the expectation, the same world does not surprise it twice.
5. **Answer in three labels.** The model points and the record speaks: where the model's answer repeats a source word for word (three or more words in quote marks, or any run of five or more), that part is *Met*, and what you are shown is the complete sentence from the source, copied by code. *Kept* is the same for its present. *Expected* is everything else: the model's own words, unverified. Labels are assigned by string match, never by a model's opinion.
6. **Keep the difference.** Only a large enough surprise is written to the present. What matched was already expected. Kept items fade unless they are met again.
7. **No self-feeding.** Its own unverified words never come back to it as facts.

The one-page statement is in [LAW.md](LAW.md).

## What an answer looks like

Recorded by the test machines in the G0 run at commit `0731eae` (model: `qwen2.5-1.5b-instruct-q4_k_m.gguf`; the world is the invented town in `gates/data/harrow`):

```
$ wake ask "What time does the morning ferry to Harrow's Ford leave?"
Expected (before looking): The morning ferry to Harrow's Ford departs at 8:00 AM.

Met: "The ferry to Harrow's Ford leaves the east landing at 8:05 each morning and returns at 5:30 in the evening."  (ferry.txt)

Surprise: +20.5 bits (kept).  13.0s
```

This is a first meeting. The model guessed 8:00. The record said 8:05. The sentence shown is copied from the file by code, and the 20.5 bits are how far the record moved the model off its guess. In the same run the model wrongly declined two questions the files could answer, and answered two others correctly in its own words, which stay labelled Expected. See [NOTES.md](NOTES.md).

## Try it

Today this is for people comfortable with Python. One-click installers are gate G6.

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
wake present                              # what it has kept so far
```

State lives in `./.wake`. Nothing leaves your machine.

## What is and is not claimed

- Every move here has precedents: answering before retrieving, gating memory by surprise, quote-grounded answers, local document chat. Wake's bet is the loop as the whole design, labels checked by string match, and a public pass/fail record.
- Whether that bet is worth anything is decided by the gates, not by this page. G1 asks whether what it keeps changes what it expects. G2 and G3 ask whether that is any use on real documents. If G2 fails, this is ordinary local document chat and the project stops.
- *Met* means "this sentence is in that source" and nothing more. A Met sentence can be real and still beside the point, and anything in an *Expected* span can be wrong.

## How it is tested

Every change runs on GitHub's machines:

- unit tests on Linux, Windows and macOS, with a scripted stand-in for the model;
- the real llama.cpp path, on a tiny random model built on the spot;
- gate G0, with a real model;
- later gates when their bars have been frozen. G1 runs in an invented town built from the hash of the commit under test, so the town cannot have been seen before its bars were fixed.

Bars are written down in `PREREG/` before a gate first runs. Results go to `RESULT/` and `STATUS.md`, failures included.

## Layout

```
wake/      the core: belief, world, present, labels, loop, cli (under 1,000 lines)
gates/     the gates and their data
tests/     unit tests
PREREG/    bars, frozen before each gate runs
RESULT/    what the machines found
```

## Origin

Wake comes out of the bounded-observer research programme: a mind expects first, the world answers, and it lives on the difference. See [LAW.md](LAW.md).

## Licence

Apache-2.0. See [LICENSE](LICENSE).
